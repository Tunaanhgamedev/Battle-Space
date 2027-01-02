"""Standalone Legendary Titan: 23. Miyamoto Musashi — Dual-Blade Ronin Titan.
Strictly aligned to '23. MUSASHI (DUAL-BLADE RONIN TITAN)' hero & 3-view turnaround sheet.
Signature Niten Ichi-ryū Dual-Blade Craft, True Iaijutsu Unsheathing & Wind-Flowing Hachimaki:
  - Ronin Samurai Helmet ('Head'): sleek pearl-white kabuto dome, royal-blue Hachimaki
    forehead band, dark visor with fierce cyan V-eyes, angular white Menpo cheek-jaw mask,
    flared Shikoro neck guards, messy dark Ronin hair topknot ('Chonmage'), and 2 long
    3-segment royal-blue Hachimaki headband tails ('HachimakiTailA/B') fluttering smoothly
    like wind across ALL animation clips!
  - Authentic Asymmetric Samurai Armor:
      * Left Shoulder (+X): grand 4-tier curved royal-blue & antique-gold O-Sode shield!
      * Right Shoulder (-X): agile white layered ronin pauldron for lightning Katana draws!
      * Waist: knotted royal-blue Obi sash, layered white Kusazuri front apron, blue/gold
        hip tassets, sweeping split white-and-blue Ronin Haori coattails, and calf fins.
  - Matched Daisho Dual Blades (Katana & Wakizashi) + Twin Hip Scabbards ('SayaGroup'):
      * Curved single-edged beveled 6-point 'part.solid' Katana (1.72m, Right Hand) &
        Wakizashi (1.22m, Left Hand) with steel spines & blazing translucent cyan edges!
      * Twin parallel curved dark-steel & bronze scabbards slung diagonally at the left hip.
  - True Empty-Hand-to-Scabbard Iaijutsu Draw System (Exact 2-Bone IK + CONSTANT Scale Swap):
      * 'unsheathe' clip : Stands with EMPTY HANDS (both hilts seated in hip scabbards) ->
        reaches both arms smoothly to the scabbard hilts -> slides BOTH glowing blades out!
      * 'skill_2' (Void Stance): Sheathes BOTH blades into hip scabbards for the defensive
        Iaijutsu guard crouch -> EXPLOSIVELY DRAWS BOTH BLADES in a lethal counter-slash!
      * 'deploy' / 'fold': Draws blades upon rising / sheathes both blades upon kneeling!
  - Dedicated Skill Clips:
      * 'skill_1' (musashi_niten_cross_slash): Blistering X-Cross dual Katana/Wakizashi slash!
      * 'skill_2' (musashi_void_stance)      : Sheathed Iaijutsu guard -> explosive void dash!
      * 'unsheathe'                          : Pure empty-hand Iaijutsu dual-blade draw!
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.64m Ronin topknot apex).
"""
from pathlib import Path
from math import cos, sin, sqrt, pi, radians, degrees
import sys
from mathutils import Vector, Matrix, Euler

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import unit_core
from unit_core import *

# Dual-Blade Ronin palette: ceramic white, indigo-royal blue, antique brass-gold & cyan plasma
MUSASHI_THEME = {
    'ink': (.010, .015, .026),
    'dark': (.046, .062, .094),
    'steel': (.20, .26, .35),
    'silver': (.80, .65, .36),   # Antique samurai brass-gold for O-Sode rims, Tsuba & scabbards
    'bone': (.91, .93, .96),
    'team': (.09, .34, .82),     # Ronin indigo-royal blue for Hachimaki, Obi, O-Sode & Haori
    'lamp': (.18, .96, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for Katana, Wakizashi & Five Rings!
MUSASHI_PLASMA = {
    'name': 'BS_MusashiPlasma',
    'color': (.20, .95, 1.0),
    'metal': .05,
    'rough': .06,
    'alpha': .54,
    'emission': 3.8,
}
REF_IMAGE = 'Gemini_Generated_Image_fc7872c1d0779294 (3).png'

# Dedicated Titan skill clips matching musashi_niten_cross_slash, musashi_void_stance & draw!
EXTRA_CLIPS = {
    'skill_1':   (236, 44),   # Niten Cross-Slash: blazing X-cross dual-blade cleave!
    'skill_2':   (288, 52),   # Void Stance: sheathed Iaijutsu guard -> explosive draw dash!
    'unsheathe': (348, 48),   # Pure Empty-Hand -> Dual-Blade Iaijutsu Unsheathe Showcase!
}


# ---------------------------------------------------------------------------
# Bulletproof Blender 5.0 + glTF 2.0 Sheathed/Drawn Visibility Swapper
# ---------------------------------------------------------------------------

def _set_scale_constant_interp(action):
    """Force CONSTANT interpolation on scale F-curves (Blender 4.x & Blender 5.0 safe)."""
    if action is None:
        return
    fcurves = []
    try:
        if hasattr(action, 'fcurves') and action.fcurves:
            fcurves.extend(action.fcurves)
    except Exception:
        pass
    try:
        if hasattr(action, 'layers'):
            for lyr in action.layers:
                for st in getattr(lyr, 'strips', []):
                    for bag in getattr(st, 'channelbags', []):
                        fcurves.extend(getattr(bag, 'fcurves', []))
    except Exception:
        pass
    for fc in fcurves:
        if getattr(fc, 'data_path', '') == 'scale':
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'


def _apply_sword_sheath_keys(*_args, **_kwargs):
    """Synchronize 'SheathedKatanaHilt'/'SheathedWakizashiHilt' (in scabbards) with
    'KatanaSlide'/'WakizashiSlide' (in hands) using crisp CONSTANT scale swaps (0.0001 <-> 1.0)!
      - idle_loop / move_loop / fire_ground / fire_air / skill_1: DRAWN in hands!
      - unsheathe: SHEATHED empty-handed (0.00..0.38) -> DRAWN smoothly out (0.40..1.00)!
      - skill_2 (Void Stance): drawn (0.00..0.14) -> SHEATHED Iaijutsu guard (0.16..0.54) ->
        EXPLOSIVELY DRAWN counter-slash (0.56..1.00)!
      - deploy: SHEATHED (0.00..0.44) -> DRAWN on rise (0.46..1.00)!
      - fold  : drawn (0.00..0.42) -> SHEATHED on crouch (0.44..1.00)!
    """
    try:
        import bpy
    except Exception:
        return

    all_clips = dict(getattr(unit_core, 'CLIPS', {
        'idle_loop': (1, 48), 'move_loop': (61, 24),
        'fire_ground': (97, 12), 'fire_air': (115, 12),
        'deploy': (140, 36), 'fold': (190, 36),
    }))
    all_clips.update(EXTRA_CLIPS)

    eps = 0.0001

    def _key_s(obj, frame, val):
        obj.scale = (val, val, val)
        obj.keyframe_insert(data_path='scale', frame=frame)

    def _sheathed_segments(cname, s0, s1):
        """Return list of (frame_start, frame_end, is_sheathed) breakpoints for clip."""
        dur = max(1, s1 - s0)
        low = cname.lower()
        if 'unsheathe' in low:
            f_sw = s0 + max(2, int(round(dur * .40)))
            return [(s0, True), (f_sw - 1, True), (f_sw, False), (s1, False)]
        if 'skill_2' in low:
            f_in  = s0 + max(2, int(round(dur * .16)))
            f_out = s0 + max(f_in - s0 + 4, int(round(dur * .56)))
            return [(s0, False), (f_in - 1, False), (f_in, True),
                    (f_out - 1, True), (f_out, False), (s1, False)]
        if 'deploy' in low:
            f_sw = s0 + max(2, int(round(dur * .46)))
            return [(s0, True), (f_sw - 1, True), (f_sw, False), (s1, False)]
        if 'fold' in low:
            f_sw = s0 + max(2, int(round(dur * .44)))
            return [(s0, False), (f_sw - 1, False), (f_sw, True), (s1, True)]
        return [(s0, False), (s1, False)]

    for obj in bpy.data.objects:
        if 'SheathedKatanaHilt' in obj.name or 'SheathedWakizashiHilt' in obj.name:
            is_sheath_obj = True
        elif 'KatanaSlide' in obj.name or 'WakizashiSlide' in obj.name:
            is_sheath_obj = False
        else:
            continue

        rest_val = eps if is_sheath_obj else 1.0
        obj.scale = (rest_val, rest_val, rest_val)
        ad = obj.animation_data
        if ad is None:
            continue

        if ad.nla_tracks:
            prev_act = ad.action
            for tr in ad.nla_tracks:
                for st in tr.strips:
                    act = st.action
                    if act is None:
                        continue
                    ad.action = act
                    s0 = int(round(st.action_frame_start))
                    s1 = int(round(st.action_frame_end))
                    for fr, is_sh in _sheathed_segments(st.name or act.name, s0, s1):
                        v = (1.0 if is_sh else eps) if is_sheath_obj else (eps if is_sh else 1.0)
                        _key_s(obj, fr, v)
                    _set_scale_constant_interp(act)
            ad.action = prev_act
        elif ad.action is not None:
            _key_s(obj, 0, rest_val)
            for cname, (f0, dur) in all_clips.items():
                f1 = f0 + dur
                for fr, is_sh in _sheathed_segments(cname, f0, f1):
                    v = (1.0 if is_sh else eps) if is_sheath_obj else (eps if is_sh else 1.0)
                    _key_s(obj, fr, v)
            _set_scale_constant_interp(ad.action)

        obj.scale = (rest_val, rest_val, rest_val)


def _install_sheath_hooks():
    """Hook Blender save_pre + unit_core export/bake/render helpers for guaranteed swaps."""
    try:
        import bpy
        if _apply_sword_sheath_keys not in bpy.app.handlers.save_pre:
            bpy.app.handlers.save_pre.append(_apply_sword_sheath_keys)
    except Exception:
        pass

    keys = ('export', 'glb', 'save', 'render', 'bake', 'clip', 'anim', 'build', 'emit')
    for attr in list(vars(unit_core).keys()):
        low = attr.lower()
        if any(k in low for k in keys):
            fn = getattr(unit_core, attr, None)
            if callable(fn) and not isinstance(fn, type) and not getattr(fn, '_musashi_wrapped', False):
                def _make_wrap(f, is_pre):
                    def _w(*a, **kw):
                        if is_pre:
                            _apply_sword_sheath_keys()
                        res = f(*a, **kw)
                        _apply_sword_sheath_keys()
                        return res
                    _w._musashi_wrapped = True
                    return _w
                is_pre = any(p in low for p in ('export', 'glb', 'save', 'render'))
                setattr(unit_core, attr, _make_wrap(fn, is_pre=is_pre))


# ---------------------------------------------------------------------------
# Exact Analytic 2-Bone IK Solver (Silky-Smooth Samurai Swordsmanship!)
# ---------------------------------------------------------------------------

def _basis_mat(e_z, hint_x):
    ez = e_z.normalized()
    hx = hint_x - hint_x.dot(ez) * ez
    if hx.length < 1e-5:
        alt = Vector((1.0, 0.0, 0.0)) if abs(ez.x) < .8 else Vector((0.0, 1.0, 0.0))
        hx = alt - alt.dot(ez) * ez
    ex = hx.normalized()
    ey = ez.cross(ex).normalized()
    return Matrix(((ex.x, ey.x, ez.x), (ex.y, ey.y, ez.y), (ex.z, ey.z, ez.z)))


def solve_2bone_arm(p_sh, p_elb_rest, p_wrs_rest, p_target, p_pole,
                    prev_e1=None, prev_e2=None):
    """Compute exact (Euler_Arm, Euler_Forearm, Mat_Forearm) placing p_wrs onto p_target."""
    v1_r = p_elb_rest - p_sh
    v2_r = p_wrs_rest - p_elb_rest
    l1, l2 = v1_r.length, v2_r.length
    u1_r, u2_r = v1_r / l1, v2_r / l2

    v_t = p_target - p_sh
    d = max(abs(l1 - l2) + .02, min(l1 + l2 - .015, v_t.length))
    u_t = v_t.normalized()

    v_p = p_pole - p_sh
    u_p = v_p - v_p.dot(u_t) * u_t
    if u_p.length < 1e-4:
        u_p = Vector((1.0, 0.0, 0.0)) - Vector((1.0, 0.0, 0.0)).dot(u_t) * u_t
    u_p = u_p.normalized()

    cos_a = max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d)))
    sin_a = sqrt(max(0.0, 1.0 - cos_a * cos_a))
    p_elb_t = p_sh + u_t * (l1 * cos_a) + u_p * (l1 * sin_a)

    u1_t = (p_elb_t - p_sh).normalized()
    u2_t = (p_target - p_elb_t).normalized()

    n_rest = u1_r.cross(u2_r)
    n_rest = n_rest.normalized() if n_rest.length > 1e-4 else Vector((1.0, 0.0, 0.0))
    n_tgt = u1_t.cross(u2_t)
    n_tgt = n_tgt.normalized() if n_tgt.length > 1e-4 else Vector((1.0, 0.0, 0.0))

    r1 = _basis_mat(u1_t, n_tgt) @ _basis_mat(u1_r, n_rest).transposed()
    u2_loc = r1.transposed() @ u2_t
    n_loc  = r1.transposed() @ n_tgt
    r2 = _basis_mat(u2_loc, n_loc) @ _basis_mat(u2_r, n_rest).transposed()

    e1 = r1.to_euler('XYZ')
    e2 = r2.to_euler('XYZ')
    if prev_e1 is not None:
        e1.make_compatible(prev_e1)
    if prev_e2 is not None:
        e2.make_compatible(prev_e2)
    return e1, e2, (r1 @ r2)


# ---------------------------------------------------------------------------
# Reusable Japanese Katana/Wakizashi, Scabbard (Saya) & Wind-Ribbon Helpers
# ---------------------------------------------------------------------------

def ribbon_wave(part, clip, amp_deg, phase_deg, cycles=1, axis='rz'):
    """Apply seamless periodic traveling-wave wind flutter along a Hachimaki ribbon segment."""
    n = 16
    part.motion(clip, axis, [
        (k / n, amp_deg * sin(2.0 * pi * cycles * (k / n) + radians(phase_deg)))
        for k in range(n + 1)
    ])


def _ribbon_strip(part, mat, pa, pb, w0, w1, up_hint, sc=1.0, ov=.014):
    v = pb - pa
    l = v.length
    e_seg = v.normalized()
    uh = Vector(up_hint)
    e_up = uh - uh.dot(e_seg) * e_seg
    if e_up.length < 1e-4:
        e_up = Vector((0.0, 0.0, 1.0)).cross(e_seg)
    e_up = e_up.normalized()
    e_n = e_up.cross(e_seg).normalized()
    oriented_prism(
        part, mat, (pa + pb) * .5, e_n, e_up, e_seg,
        [(-l * .50 - ov * sc, .014 * sc, w0), (l * .50 + ov * sc, .010 * sc, w1)],
        chamfer_ratio=.10,
    )


def build_katana_hilt_only(part, p_grip, e_bl, edge_hint, hilt_len=.42, sc=1.0):
    """Build wrapped diamond-cord Tsuka hilt, brass Kashira pommel, Habaki & oval Tsuba guard.
    Used BOTH on the drawn swords AND on 'SheathedKatanaHilt'/'SheathedWakizashiHilt' inside scabbards!
    """
    e3 = e_bl.normalized()
    raw_ed = Vector(edge_hint)
    e_edge = (raw_ed - raw_ed.dot(e3) * e3).normalized()
    e_flat = e_edge.cross(e3).normalized()  # Strictly right-handed: e_flat × e_edge == +e3!

    def _pt(s_v, b_v=0.0, f_v=0.0):
        return p_grip + e3 * (s_v * sc) + e_edge * (b_v * sc) + e_flat * (f_v * sc)

    s_pom = -(hilt_len - .15)
    s_ts  = .15
    # Wrapped dark-cord Tsuka oval hilt + alternating diamond wrap ribs + brass Kashira cap
    oriented_prism(part, DARK, _pt((s_pom + s_ts) * .5), e_flat, e_edge, e3,
                   [(-hilt_len * .50 * sc, .042 * sc, .062 * sc),
                    ( hilt_len * .50 * sc, .044 * sc, .066 * sc)], chamfer_ratio=.22)
    n_wr = 5 if hilt_len > .36 else 4
    for k in range(n_wr):
        sw = s_pom + .05 + k * ((hilt_len - .10) / max(1, n_wr - 1))
        oriented_prism(part, STEEL, _pt(sw), e_flat, e_edge, e3,
                       [(-.015 * sc, .048 * sc, .070 * sc), (.015 * sc, .048 * sc, .070 * sc)],
                       chamfer_ratio=.20, level=1)
    part.rod(SILVER, tuple(_pt(s_pom - .03)), tuple(_pt(s_pom + .04)), .042 * sc, 8, .038 * sc)

    # Classic Rounded Japanese Brass Tsuba Guard + Habaki Blade Collar!
    part.rod(SILVER, tuple(_pt(s_ts - .015)), tuple(_pt(s_ts + .018)), .105 * sc, 12, .105 * sc)
    part.rod(DARK,   tuple(_pt(s_ts - .018)), tuple(_pt(s_ts + .020)), .068 * sc, 10, .068 * sc, level=1)
    oriented_prism(part, SILVER, _pt(s_ts + .055), e_flat, e_edge, e3,
                   [(-.042 * sc, .038 * sc, .082 * sc), (.042 * sc, .034 * sc, .074 * sc)],
                   chamfer_ratio=.16)


def build_katana_blade(part, p_grip, e_bl, edge_hint=(0.0, -1.0, 0.0),
                       blade_len=1.72, hilt_len=.42, sc=1.0, include_hilt=True):
    """Build a sleek, razor-sharp curved Japanese Plasma Katana or Wakizashi (Shared w/ HQ!).
    Uses a continuous 8-station beveled 6-point single-edged 'part.solid' mesh curving gently
    with authentic Japanese Sori curvature, forged steel back spine & blazing cyan edge!
    Returns p_tip world Vector.
    """
    e3 = e_bl.normalized()
    raw_ed = Vector(edge_hint)
    e_edge = (raw_ed - raw_ed.dot(e3) * e3).normalized()  # Convex cutting edge (+e_edge)
    e_flat = e_edge.cross(e3).normalized()                # Strictly right-handed: e_flat × e_edge == +e3!

    def _pt(s_v, b_v=0.0, f_v=0.0):
        return p_grip + e3 * (s_v * sc) + e_edge * (b_v * sc) + e_flat * (f_v * sc)

    if include_hilt:
        build_katana_hilt_only(part, p_grip, e_bl, edge_hint, hilt_len=hilt_len, sc=sc)

    # Smooth 8-station authentic curved Japanese Katana/Wakizashi blade ('part.solid')!
    # Gentle authentic Sori curve bending back (-e_edge) toward the razor Kissaki tip!
    s0 = .22
    L  = blade_len
    prof = [
        (0.00,  .000, -.036, .048, .015, .018),
        (0.18, -.005, -.036, .048, .015, .018),
        (0.38, -.018, -.035, .047, .014, .017),
        (0.58, -.042, -.034, .046, .014, .016),
        (0.76, -.074, -.032, .045, .013, .015),
        (0.89, -.106, -.030, .042, .011, .013),   # Yokote Kissaki shoulder
        (0.96, -.126, -.024, .022, .007, .009),
        (1.00, -.140, -.014, -.010, .003, .004),  # Razor Kissaki point!
    ]

    def _ring(frac, curv, b_sp, b_ct, t_sp, t_rg, t_ct=.003):
        sv = s0 + frac * L
        c_off = curv * (L / 1.72)
        bs = c_off + b_sp
        bc = c_off + b_ct
        br = bs + .52 * (bc - bs)
        pts_2d = [(-t_sp, bs), (t_sp, bs), (t_rg, br), (t_ct, bc), (-t_ct, bc), (-t_rg, br)]
        return [tuple(_pt(sv, b_v, a_v)) for a_v, b_v in pts_2d]

    # A) Outer Translucent Cyan Plasma Blade Shell (ACCENT)
    part.solid([_ring(*row, .003 if row[0] < .96 else .002) for row in prof], ACCENT)

    # B) Forged Steel Mune Back Spine covering back 44% of blade!
    if part.lod <= 1:
        part.solid([
            _ring(fr, cv, bsp - .003, bsp + .44 * (bct - bsp), tsp * 1.12, trg * 1.06, .006)
            for fr, cv, bsp, bct, tsp, trg in prof[:-1]
        ], STEEL)

    # C) Blazing Continuous Cyan Plasma Razor Cutting Edge (Hamon glow!)
    ct_pts = [_pt(s0 + fr * L, cv * (L / 1.72) + bct) for fr, cv, _, bct, _, _ in prof]
    for k in range(len(ct_pts) - 1):
        part.rod(LAMP, tuple(ct_pts[k]), tuple(ct_pts[k + 1]),
                 (.011 if k < len(ct_pts) - 2 else .007) * sc, 5,
                 (.010 if k < len(ct_pts) - 2 else .003) * sc, level=0)

    return ct_pts[-1]


def build_samurai_scabbard(part, p_mouth, e_mouth_dir, edge_hint, length=1.56, sc=1.0):
    """Build ONE curved Japanese lacquered Saya scabbard extending backward from p_mouth."""
    e_m = Vector(e_mouth_dir).normalized()
    e_bk = -e_m  # Points backward from mouth -> end cap (kojiri)
    raw_ed = Vector(edge_hint)
    e_edge = (raw_ed - raw_ed.dot(e_m) * e_m).normalized()
    e_flat = e_edge.cross(e_m).normalized()

    def _pt(s_bk, b_v=0.0):
        return Vector(p_mouth) + e_bk * (s_bk * sc) + e_edge * (b_v * sc)

    # 5-station subtly curved lacquered dark-steel Saya scabbard matching the Katana curve!
    saya_pts = [
        (0.00,  .000),
        (0.28, -.008),
        (0.56, -.026),
        (0.82, -.054),
        (1.00, -.080),
    ]
    w_pts = [_pt(fr * length, cv * (length / 1.56)) for fr, cv in saya_pts]
    for k in range(len(w_pts) - 1):
        pa, pb = w_pts[k], w_pts[k + 1]
        v = pb - pa
        l = v.length
        e3 = v.normalized()
        ew = e3.cross(e_flat).normalized()
        oriented_prism(part, DARK, (pa + pb) * .5, e_flat, ew, e3,
                       [(-l * .50 - .01 * sc, .062 * sc, .105 * sc),
                        ( l * .50 + .01 * sc, .058 * sc, .098 * sc)], chamfer_ratio=.22)

    # Brass Koiguchi scabbard mouth collar, wrapped bronze Sageo cord bands & Kojiri end cap!
    part.rod(SILVER, tuple(_pt(-.02)), tuple(_pt(.08)), .064 * sc, 10, .060 * sc)
    part.rod(SILVER, tuple(_pt(.18)),  tuple(_pt(.32)), .064 * sc, 10, .064 * sc, level=1)
    part.rod(SILVER, tuple(w_pts[-1] - e_bk * (.10 * sc)), tuple(w_pts[-1] + e_bk * (.04 * sc)),
             .058 * sc, 10, .052 * sc)


def build_arm_basis(p_start, p_end, side_s):
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_sculpted_fist(part, hx, hy, hz, side_s=-1):
    """Build a sculpted heavy armored samurai fist gripping Katana or Wakizashi."""
    slab(part, DARK, (hx + side_s * .036, hy + .014, hz), (.072, .128, .146), chamfer=.024)
    slab(part, BONE, (hx + side_s * .062, hy + .016, hz + .01), (.044, .114, .128), chamfer=.018)
    for k in range(4):
        fz = hz - .048 + k * .032
        slab(part, DARK, (hx, hy - .052, fz), (.122, .044, .027), chamfer=.007)
        slab(part, STEEL, (hx - side_s * .044, hy - .012, fz), (.038, .078, .023), chamfer=.005, level=1)
    slab(part, DARK, (hx - side_s * .032, hy - .034, hz + .064), (.088, .052, .032),
         rot=(0, side_s * 16, 0), chamfer=.008)
    slab(part, BONE, (hx + side_s * .014, hy - .046, hz + .068), (.046, .030, .026),
         rot=(0, side_s * 16, 0), chamfer=.006, level=1)


# ---------------------------------------------------------------------------
# 1. Ronin Samurai Helmet, Messy Topknot & Continuously Waving Hachimaki Tails
# ---------------------------------------------------------------------------

def build_musashi_helmet(m, torso):
    """Build Musashi's Ronin Samurai Helmet, Chonmage Topknot & Wind-Blown Hachimaki Ribbons."""
    head = m.part('Head', torso, (0.0, 0.0, 3.84))
    head.rod(DARK, (0.0, .01, 3.70), (0.0, .01, 4.00), .185, 10, .165)

    # 1. Recessed Dark Visor Cavity, Sleek Domed White Kabuto & Angular Menpo Jaw Mask!
    slab(head, INK,  (0.0, -.06, 4.12), (.35, .34, .32), chamfer=.08)
    orb(head, BONE,  (0.0,  .03, 4.24), .248, 16)
    slab(head, BONE, (0.0, -.19, 3.99), (.22, .19, .19), rot=(14, 0, 0),
         chamfer=.045, taper=(.50, .74))
    slab(head, DARK, (0.0, -.252, 3.97), (.044, .055, .12), rot=(14, 0, 0), level=1)

    # Fierce Glowing Cyan Samurai Eyes + Flared White Shikoro Ear & Rear Neck Guards!
    for s in (-1, 1):
        p_e0 = Vector((s * .018, -.240, 4.120))
        p_e1 = Vector((s * .172, -.188, 4.172))
        v_e = p_e1 - p_e0
        e_e3 = v_e.normalized()
        e_e1 = Vector((0.0, -1.0, 0.0))
        e_e2 = e_e3.cross(e_e1).normalized()
        if e_e2.z < 0:
            e_e2 = -e_e2
            e_e1 = -e_e1
        oriented_prism(head, LAMP, (p_e0 + p_e1) * .5, e_e1, e_e2, e_e3,
                       [(-v_e.length * .50, .044, .042), (v_e.length * .50, .028, .014)],
                       chamfer_ratio=.14)
        slab(head, BONE, (s * .145, -.135, 4.04), (.135, .21, .19),
             rot=(12, -s * 12, -s * 24), chamfer=.04, taper=(.72, .82))
        # Iconic flared Samurai Shikoro cheek/ear wings!
        slab(head, BONE, (s * .23, .06, 4.02), (.085, .28, .26),
             rot=(10, -s * 26, -s * 8), chamfer=.03, taper=(1.12, .88))
    # Rear layered white Shikoro samurai neck skirt (Back & Side Views!)
    slab(head, BONE, (0.0, .24, 4.00), (.50, .20, .28), rot=(22, 0, 0),
         chamfer=.07, taper=(1.14, .88))

    # 2. ROYAL-BLUE HACHIMAKI HEADBAND + MESSY DARK RONIN HAIR TOPKNOT (CHONMAGE)!
    # Fitted royal-blue Hachimaki wrapping cleanly around brow & crown + armored front brow peak
    head.rod(TEAM,  (0.0, .02, 4.21), (0.0, .02, 4.31), .258, 16, .258)
    slab(head, TEAM,  (0.0, -.18, 4.20), (.36, .18, .12), rot=(-14, 0, 0),
         chamfer=.04, taper=(.68, .82))
    slab(head, STEEL, (0.0, -.235, 4.24), (.085, .065, .14), rot=(-14, 0, 0), chamfer=.02, level=1)

    # Iconic Wild Swept-Back Dark Ronin Hair Topknot ('Chonmage') tied with blue band at crown!
    head.rod(TEAM, (0.0, .09, 4.42), (0.0, .14, 4.48), .078, 10, .072)
    kn_specs = [
        ((0.00, .14, 4.46), ( 0.00, .38, 4.72), .085, .016),  # Main high central hair plume
        ((-.05, .15, 4.46), (-.16, .34, 4.66), .068, .014),  # Left wild hair spike
        (( .05, .15, 4.46), ( .16, .34, 4.66), .068, .014),  # Right wild hair spike
        ((0.00, .15, 4.44), ( 0.00, .44, 4.56), .072, .014),  # Swept lower rear lock
    ]
    for ka, kb, ra, rb in kn_specs:
        head.rod(DARK, ka, kb, ra, 7, rb)

    # 3. TWO CONTINUOUSLY WIND-BLOWN ROYAL-BLUE HACHIMAKI HEADBAND TAILS ('HachimakiTailA/B')!
    # Flutter gracefully like wind across EVERY animation clip (idle, move, skills, unsheathe, fold)!
    e_z = Vector((0.0, 0.0, 1.0))
    # Knot anchor on back-left of Hachimaki headband (matches Hero & Side Views!)
    orb(head, TEAM, (.12, .22, 4.26), .065, 8)
    rib_clips = [
        ('idle_loop',   1,  9.0, 16.0, 24.0),
        ('move_loop',   2, 14.0, 24.0, 34.0),
        ('fire_ground', 1, 13.0, 22.0, 30.0),
        ('fire_air',    1, 13.0, 22.0, 30.0),
        ('skill_1',     2, 18.0, 28.0, 40.0),
        ('skill_2',     2, 16.0, 26.0, 36.0),
        ('unsheathe',   1, 10.0, 18.0, 26.0),
        ('fold',        1,  7.0, 12.0, 18.0),
        ('deploy',      1, 11.0, 18.0, 26.0),
    ]
    for idx_r, (r_tag, dz1, dz2, lat, l_sc) in enumerate((
        ('A',  .14,  .06,  .18, 1.12),   # Longer upper fluttering Hachimaki tail
        ('B', -.08, -.22,  .12,  .96),   # Lower cascading fluttering Hachimaki tail
    )):
        r0 = Vector((.12, .23, 4.26))
        r1 = r0 + Vector((lat * .65, .30 * l_sc, dz1 * .50))
        r2 = r0 + Vector((lat * 1.15, .62 * l_sc, dz2 * .65))
        r3 = r0 + Vector((lat * 1.55, .96 * l_sc, dz2 - .08))

        s1 = m.part(f'HachimakiTail{r_tag}1', head, tuple(r0))
        _ribbon_strip(s1, TEAM, r0, r1, .088, .082, e_z)
        s2 = m.part(f'HachimakiTail{r_tag}2', s1, tuple(r1))
        _ribbon_strip(s2, TEAM, r1, r2, .082, .068, e_z)
        s3 = m.part(f'HachimakiTail{r_tag}3', s2, tuple(r2))
        _ribbon_strip(s3, TEAM, r2, r3, .068, .014, e_z, ov=.010)

        ph = idx_r * 70.0
        for clip, cyc, a1, a2, a3 in rib_clips:
            ribbon_wave(s1, clip, a1,       0.0 + ph, cycles=cyc, axis='rz')
            ribbon_wave(s2, clip, a2,     -85.0 + ph, cycles=cyc, axis='rz')
            ribbon_wave(s3, clip, a3,    -170.0 + ph, cycles=cyc, axis='rz')
            ribbon_wave(s2, clip, a2 * .35, -40.0 + ph, cycles=cyc, axis='rx')
            ribbon_wave(s3, clip, a3 * .45, -125.0 + ph, cycles=cyc, axis='rx')

    waves(head, 'idle_loop', 'rz', 4.5)
    head.motion('skill_2', 'rx', [(0.00, 0.0), (.20, 14.0), (.52, 14.0), (.70, -8.0), (1.00, 0.0)])
    head.motion('fold',    'z',  [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy',  'z',  [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Samurai Kusazuri Apron, Flowing Ronin Haori Coattails & Nimble Legs
# ---------------------------------------------------------------------------

def build_musashi_legs(m, pelvis):
    """Build Samurai Kusazuri armor, sweeping split Haori coattails & agile ronin greaves."""
    slab(pelvis, DARK, (0.0, 0.0, 2.26), (.88, .62, .40), chamfer=.09)
    slab(pelvis, BONE, (0.0, -.24, 2.24), (.42, .32, .42), chamfer=.08, taper=(.72, .80))

    # 1. Layered 4-Tier White & Brass Samurai Kusazuri Front Apron ('FrontKusazuri')
    apron = m.part('FrontKusazuri', pelvis, (0.0, -.32, 2.18))
    for k, (za, wa) in enumerate(((2.06, .42), (1.88, .40), (1.70, .38), (1.52, .36))):
        slab(apron, BONE,   (0.0, -.34 - k * .014, za), (wa, .078, .17), rot=(-8, 0, 0), chamfer=.028)
        slab(apron, SILVER, (0.0, -.365 - k * .014, za - .065), (wa * .98, .052, .030),
             rot=(-8, 0, 0), chamfer=.01, level=1)
    waves(apron, 'move_loop', 'rx', -10.0, cycles=2)
    apron.motion('fold',   'rx', [(0.00, 0.0), (.72, -26.0), (1.00, -26.0)])
    apron.motion('deploy', 'rx', [(0.00, -26.0), (.72, 0.0), (1.00, 0.0)])

    # 2. Flowing Split White-and-Blue Ronin Haori Coattails ('HaoriBack', 'HaoriSideL/R')!
    hb = m.part('HaoriBack', pelvis, (0.0, .30, 2.24))
    slab(hb, BONE,   (0.0, .54, 1.44), (1.14, .070, 1.66), rot=(15, 0, 0),
         chamfer=.035, taper=(1.44, .88))
    slab(hb, TEAM,   (0.0, .50, 1.50), (1.06, .054, 1.52), rot=(15, 0, 0),
         chamfer=.03, taper=(1.40, .88), level=1)
    slab(hb, TEAM,   (0.0, .74, .68),  (1.56, .076, .11), rot=(15, 0, 0), chamfer=.02, level=1)
    waves(hb, 'idle_loop', 'rx', 2.4)
    waves(hb, 'move_loop', 'rx', 10.5, cycles=2)
    hb.motion('skill_2', 'rx', [(0.00, 0.0), (.22, 10.0), (.66, 30.0), (1.00, 0.0)])
    hb.motion('fold',    'rx', [(0.00, 0.0), (.72, 24.0), (1.00, 24.0)])
    hb.motion('deploy',  'rx', [(0.00, 24.0), (.72, 0.0), (1.00, 0.0)])

    for s, tag in ((-1, 'R'), (1, 'L')):
        # Layered royal-blue & brass samurai hip Kusazuri tassets!
        for k_t, (zt, ox, td) in enumerate(((2.10, .56, .62), (1.92, .62, .60))):
            slab(pelvis, TEAM,   (s * ox, -.02, zt), (.13, td, .17), rot=(0, -s * 22, 0), chamfer=.03)
            slab(pelvis, SILVER, (s * (ox + .035), -.02, zt - .062), (.09, td * .98, .034),
                 rot=(0, -s * 22, 0), level=1)

        hs = m.part('HaoriSide' + tag, pelvis, (s * .44, -.08, 2.22))
        slab(hs, BONE, (s * .74, .08, 1.44), (.070, .84, 1.66),
             rot=(10, -s * 22, -s * 22), chamfer=.035, taper=(.94, 1.28))
        slab(hs, TEAM, (s * .70, .06, 1.46), (.054, .76, 1.56),
             rot=(10, -s * 22, -s * 22), chamfer=.025, taper=(.94, 1.24), level=1)
        slab(hs, TEAM, (s * .94, .12, .70),  (.078, 1.02, .10),
             rot=(10, -s * 22, -s * 22), chamfer=.02, level=1)
        waves(hs, 'idle_loop', 'ry', -s * 2.2)
        waves(hs, 'move_loop', 'rx', 9.5, cycles=2)
        hs.motion('skill_2', 'ry', [(0.00, 0.0), (.66, -s * 18.0), (1.00, 0.0)])
        hs.motion('fold',    'ry', [(0.00, 0.0), (.72, -s * 18.0), (1.00, -s * 18.0)])
        hs.motion('deploy',  'ry', [(0.00, -s * 18.0), (.72, 0.0), (1.00, 0.0)])

    # 3. Agile Samurai Legs with Rear Calf Thruster Fins planted flush at z = 0.00m
    for s, label, phase in ((-1, 'R', 0.0), (1, 'L', .5)):
        hx, kx, fx = s * .46, s * .54, s * .62

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.16))
        hip.rod(DARK, (hx, 0.0, 2.16), (kx, -.04, 1.24), .21, 10, .19)
        p_th = Vector(((hx + kx) * .5, -.02, 1.70))
        slab(hip, BONE, (p_th.x + s * .02, -.04, 1.72), (.48, .56, .90),
             rot=(2, -s * 5, 0), chamfer=.13, taper=(.84, .88))

        knee = m.part('Knee' + label, hip, (kx, -.04, 1.24))
        knee.rod(DARK, (kx - .20, -.02, 1.24), (kx + .20, -.02, 1.24), .20, 10, .20)
        slab(knee, BONE,   (kx, -.30, 1.26), (.40, .24, .46), chamfer=.08, taper=(.72, .84))
        slab(knee, SILVER, (kx, -.34, 1.08), (.30, .10, .11), chamfer=.025, level=1)

        knee.rod(DARK, (kx, 0.0, 1.20), (fx, .02, .24), .20, 10, .175)
        p_sh = Vector(((kx + fx) * .5, -.01, .72))
        slab(knee, BONE, (p_sh.x + s * .02, -.02, .72), (.46, .54, .90),
             rot=(-2, -s * 4, 0), chamfer=.12, taper=(.82, .86))
        # Sleek Ronin calf thruster fin matching Side View!
        slab(knee, BONE, (p_sh.x, .32, .86), (.10, .24, .34), rot=(-24, 0, 0),
             chamfer=.03, taper=(.46, .74), level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .24))
        f_yaw = -s * 10.0
        slab(foot, BONE, (fx, -.06, .18), (.46, .64, .23), rot=(0, 0, f_yaw), chamfer=.07)
        slab(foot, TEAM, (fx, -.34, .14), (.38, .34, .16), rot=(0, 0, f_yaw), chamfer=.05, taper=(.76, .84))
        slab(foot, DARK, (fx, .20, .10),  (.38, .36, .20), rot=(0, 0, f_yaw), chamfer=.04)
        slab(foot, DARK, (fx, -.38, .07), (.42, .34, .14), rot=(0, 0, f_yaw), chamfer=.04, level=1)

        if phase == 0.0:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, -28), (.50, 0), (.75, 24), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 26), (.50, 8), (.75, 38), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, 4), (.50, -4), (.75, -18), (1, -4)])
        else:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, 24), (.50, 0), (.75, -28), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 38), (.50, 8), (.75, 26), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, -18), (.50, -4), (.75, 4), (1, -4)])

        # SKILL 2 (Void Stance Iaijutsu): Deep coiled defensive crouch -> explosive dash lunge!
        hip.motion('skill_2',  'rx', [(0.00, 0.0), (.18, -28.0), (.52, -28.0), (.68, -14.0), (1.00, 0.0)])
        knee.motion('skill_2', 'rx', [(0.00, 0.0), (.18,  52.0), (.52,  52.0), (.68,  26.0), (1.00, 0.0)])
        foot.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -24.0), (.52, -24.0), (.68, -12.0), (1.00, 0.0)])

        hip.motion('fold', 'rx', [(0.00, 0.0), (.18, -14.0), (.72, -68.0), (1.00, -68.0)])
        knee.motion('fold', 'rx', [(0.00, 0.0), (.18, 26.0), (.72, 118.0), (1.00, 118.0)])
        foot.motion('fold', 'rx', [(0.00, 0.0), (.18, -12.0), (.72, -50.0), (1.00, -50.0)])

        hip.motion('deploy', 'rx', [(0.00, -68.0), (.22, -64.0), (.76, -4.0), (1.00, 0.0)])
        knee.motion('deploy', 'rx', [(0.00, 118.0), (.22, 112.0), (.76, 8.0), (1.00, 0.0)])
        foot.motion('deploy', 'rx', [(0.00, -50.0), (.22, -48.0), (.76, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 3. Upper Body: O-Sode Armor, Twin Scabbards, 2-Bone IK Iaijutsu & Dual Blades
# ---------------------------------------------------------------------------

def build_musashi_upper_body(m, pelvis):
    """Build Torso, Twin Hip Scabbards, O-Sode Asymmetric Arms & Exact 2-Bone IK Dual Blades."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.46))

    # 1. SLEEK RONIN SAMURAI CUIRASS, KNOTTED BLUE OBI SASH & THRUSTER BACKPACK!
    slab(torso, DARK, (0.0, 0.0, 2.74), (.74, .54, .56), chamfer=.09)
    for k in range(3):
        slab(torso, BONE, (0.0, -.25, 2.58 + k * .14), (.42 + k * .07, .16, .11),
             chamfer=.035, level=1)
    slab(torso, DARK, (0.0, .02, 3.38), (1.24, .80, .84), chamfer=.16)
    slab(torso, BONE, (0.0, -.03, 3.40), (1.36, .86, .88), chamfer=.19, taper=(1.12, .92))
    slab(torso, BONE, (0.0, -.02, 3.88), (.70, .58, .16), chamfer=.09, taper=(.84, .88))

    for s in (-1, 1):
        slab(torso, BONE, (s * .44, -.38, 3.44), (.50, .26, .48),
             rot=(-8, -s * 12, -s * 14), chamfer=.08)
        torso.rod(DARK, (s * .48, 0.0, 3.54), (s * .76, 0.0, 3.54), .18, 12, .16)

    # Central Glowing Cyan Samurai Chest Reactor
    torso.rod(DARK,   (0.0, -.39, 3.40), (0.0, -.50, 3.40), .26, 16, .24)
    torso.rod(STEEL,  (0.0, -.43, 3.40), (0.0, -.52, 3.40), .22, 16, .20, level=1)
    orb(torso, LAMP,  (0.0, -.51, 3.40), .17, 14)

    # Iconic Knotted Royal-Blue Samurai Obi Waist Sash wrapping tightly at z = 2.42m!
    slab(torso, TEAM, (0.0, .00, 2.42), (.92, .66, .18), chamfer=.07)
    orb(torso, TEAM,  (0.0, -.34, 2.42), .115, 10)
    for s in (-1, 1):
        torso.rod(TEAM, (0.0, -.34, 2.42), (s * .28, -.35, 2.34), .055, 8, .042, level=1)

    # Rear Armored Ronin Thruster Backpack (Back View!)
    slab(torso, BONE,   (0.0, .58, 3.38), (.94, .46, .90), chamfer=.12, taper=(.88, .92))
    slab(torso, SILVER, (0.0, .80, 3.52), (.46, .08, .32), chamfer=.04, level=1)
    for s in (-1, 1):
        torso.rod(DARK, (s * .26, .62, 3.04), (s * .32, .86, 2.72), .18, 10, .145)
        torso.rod(LAMP, (s * .31, .84, 2.76), (s * .33, .88, 2.68), .085, 8, .068, level=0)

    # 2. TWIN MATCHED DAISHO SCABBARDS ('SayaGroup') + SHEATHED HILTS ON LEFT HIP (+X)!
    # Parented to 'torso' so scabbard mouths stay at exact IK targets during every draw!
    p_kat_m = Vector((.18, -.36, 2.64))
    e_kat_m = Vector((-.44, -.68, .58)).normalized()
    p_wak_m = Vector((.40, -.24, 2.38))
    e_wak_m = Vector((-.38, -.72, .58)).normalized()

    saya_grp = m.part('SayaGroup', torso, (.36, -.28, 2.46))
    build_samurai_scabbard(saya_grp, p_kat_m, e_kat_m, edge_hint=(0.0, 0.0, 1.0), length=1.56, sc=1.0)
    build_samurai_scabbard(saya_grp, p_wak_m, e_wak_m, edge_hint=(0.0, 0.0, 1.0), length=1.18, sc=1.0)

    # Sheathed Hilts protruding cleanly out of the scabbard mouths (VISIBLE ONLY when sheathed!)
    p_kat_hilt = p_kat_m + e_kat_m * .24
    sh_kat = m.part('SheathedKatanaHilt', saya_grp, tuple(p_kat_m))
    build_katana_hilt_only(sh_kat, p_kat_hilt, -e_kat_m, edge_hint=(0.0, 0.0, 1.0), hilt_len=.42, sc=1.0)

    p_wak_hilt = p_wak_m + e_wak_m * .20
    sh_wak = m.part('SheathedWakizashiHilt', saya_grp, tuple(p_wak_m))
    build_katana_hilt_only(sh_wak, p_wak_hilt, -e_wak_m, edge_hint=(0.0, 0.0, 1.0), hilt_len=.32, sc=1.0)

    # 3. RONIN SAMURAI HELMET, TOPKNOT & CONTINUOUSLY WAVING HACHIMAKI HEADBAND TAILS!
    build_musashi_helmet(m, torso)

    # 4. ARTICULATED 2-BONE RIGHT KATANA ARM ('ArmR' -> 'ForearmR' -> 'KatanaPivot' -> 'KatanaSlide')!
    sh_r    = Vector((-.74,  .00, 3.54))
    p_elb_r = Vector((-.98, -.06, 2.94))   # l1_r = 0.649m
    p_wrs_r = Vector((-1.12, -.26, 2.30))  # l2_r = 0.685m (total reach = 1.334m -> reaches left hip cleanly!)

    arm_r = m.part('ArmR', torso, tuple(sh_r))
    orb(arm_r, DARK, tuple(sh_r), .19, 12)
    # Sleek agile layered white Ronin Right Pauldron (Hero & Front Views!)
    slab(arm_r, BONE,   (-.94, 0.0, 3.62), (.48, .64, .30), rot=(0, 24, 0), chamfer=.11)
    slab(arm_r, BONE,   (-1.04, 0.0, 3.44), (.42, .56, .16), rot=(0, 34, 0), chamfer=.06)
    slab(arm_r, SILVER, (-1.08, 0.0, 3.36), (.42, .58, .04), rot=(0, 34, 0), level=1)

    l_ua_r = (p_elb_r - sh_r).length
    e_ux, e_uf, e_ul, _ = build_arm_basis(sh_r, p_elb_r, side_s=-1)
    arm_r.rod(DARK, tuple(sh_r), tuple(p_elb_r), .118, 10, .108)
    oriented_prism(arm_r, BONE, (sh_r + p_elb_r) * .5, e_ux, e_uf, e_ul,
                   [(-l_ua_r * .36, .29, .31), (l_ua_r * .34, .26, .28)], chamfer_ratio=.18)

    fa_r = m.part('ForearmR', arm_r, tuple(p_elb_r))
    orb(fa_r, DARK, tuple(p_elb_r), .148, 10)
    l_fa_r = (p_wrs_r - p_elb_r).length
    e_fx, e_ff, e_fl, _ = build_arm_basis(p_elb_r, p_wrs_r, side_s=-1)
    fa_r.rod(DARK, tuple(p_elb_r), tuple(p_wrs_r), .108, 10, .096)
    oriented_prism(fa_r, BONE, (p_elb_r + p_wrs_r) * .5, e_fx, e_ff, e_fl,
                   [(-l_fa_r * .36, .29, .31), (l_fa_r * .36, .25, .27)], chamfer_ratio=.18)
    oriented_prism(fa_r, SILVER, p_wrs_r - e_fl * .05, e_fx, e_ff, e_fl,
                   [(-.042, .27, .29), (.042, .24, .26)], chamfer_ratio=.16)
    build_sculpted_fist(fa_r, p_wrs_r.x, p_wrs_r.y, p_wrs_r.z, side_s=-1)

    # RIGHT LONG CURVED PLASMA KATANA ('KatanaPivot' -> 'KatanaSlide' — slides out of scabbard!)
    e_kat_r = Vector((-.26, -.74, -.62)).normalized()
    kat_piv = m.part('KatanaPivot', fa_r, tuple(p_wrs_r))
    kat_sld = m.part('KatanaSlide', kat_piv, tuple(p_wrs_r))
    p_kat_tip = build_katana_blade(kat_sld, p_wrs_r, e_kat_r, edge_hint=(-.18, -.58, -.79),
                                   blade_len=1.72, hilt_len=.42, sc=1.0, include_hilt=True)
    m.part('KatanaTip',    kat_sld, tuple(p_kat_tip))
    m.part('GroundMuzzle', kat_sld, tuple(p_kat_tip))

    # 5. ARTICULATED 2-BONE LEFT WAKIZASHI ARM ('ArmL' -> 'ForearmL') + GRAND 4-TIER O-SODE SHIELD!
    sh_l    = Vector((.74,  .00, 3.54))
    p_elb_l = Vector((.98, -.06, 2.94))   # l1_l = 0.649m
    p_wrs_l = Vector((1.08, -.24, 2.30))  # l2_l = 0.672m (total reach = 1.321m!)

    arm_l = m.part('ArmL', torso, tuple(sh_l))
    orb(arm_l, DARK, tuple(sh_l), .20, 12)
    # ICONIC 4-TIER CURVED ROYAL-BLUE & ANTIQUE-GOLD SAMURAI O-SODE SHOULDER SHIELD (Hero Art!)
    slab(arm_l, SILVER, (.88, 0.0, 3.84), (.18, .78, .12), rot=(0, -18, 0), chamfer=.04)
    for ox, oz, tw, td, th, ty in (
        (1.04, 3.74, .58, .80, .17, -26),
        (1.16, 3.56, .60, .82, .16, -34),
        (1.24, 3.38, .58, .80, .15, -42),
        (1.28, 3.20, .54, .76, .14, -50),
    ):
        slab(arm_l, TEAM,   (ox, 0.0, oz), (tw, td, th), rot=(0, ty, 0), chamfer=.05)
        slab(arm_l, SILVER, (ox + .045, 0.0, oz - .046), (tw * .96, td * .98, .038),
             rot=(0, ty, 0), chamfer=.012, level=1)
        for dy_l in (-.22, .22):
            slab(arm_l, SILVER, (ox + .04, dy_l, oz), (.08, .04, th * .92),
                 rot=(0, ty, 0), level=1)

    l_ua_l = (p_elb_l - sh_l).length
    e_ux, e_uf, e_ul, _ = build_arm_basis(sh_l, p_elb_l, side_s=1)
    arm_l.rod(DARK, tuple(sh_l), tuple(p_elb_l), .118, 10, .108)
    oriented_prism(arm_l, BONE, (sh_l + p_elb_l) * .5, e_ux, e_uf, e_ul,
                   [(-l_ua_l * .36, .29, .31), (l_ua_l * .34, .26, .28)], chamfer_ratio=.18)

    fa_l = m.part('ForearmL', arm_l, tuple(p_elb_l))
    orb(fa_l, DARK, tuple(p_elb_l), .148, 10)
    l_fa_l = (p_wrs_l - p_elb_l).length
    e_fx, e_ff, e_fl, _ = build_arm_basis(p_elb_l, p_wrs_l, side_s=1)
    fa_l.rod(DARK, tuple(p_elb_l), tuple(p_wrs_l), .108, 10, .096)
    oriented_prism(fa_l, BONE, (p_elb_l + p_wrs_l) * .5, e_fx, e_ff, e_fl,
                   [(-l_fa_l * .36, .29, .31), (l_fa_l * .36, .25, .27)], chamfer_ratio=.18)
    oriented_prism(fa_l, SILVER, p_wrs_l - e_fl * .05, e_fx, e_ff, e_fl,
                   [(-.042, .27, .29), (.042, .24, .26)], chamfer_ratio=.16)
    build_sculpted_fist(fa_l, p_wrs_l.x, p_wrs_l.y, p_wrs_l.z, side_s=1)

    # LEFT CURVED PLASMA WAKIZASHI ('WakizashiPivot' -> 'WakizashiSlide' — poised sleek & lethal!)
    e_wak_l = Vector((.38, -.68, -.62)).normalized()
    wak_piv = m.part('WakizashiPivot', fa_l, tuple(p_wrs_l))
    wak_sld = m.part('WakizashiSlide', wak_piv, tuple(p_wrs_l))
    p_wak_tip = build_katana_blade(wak_sld, p_wrs_l, e_wak_l, edge_hint=(.22, -.56, -.80),
                                   blade_len=1.22, hilt_len=.32, sc=1.0, include_hilt=True)
    m.part('WakizashiTip',     wak_sld, tuple(p_wak_tip))
    m.part('CrossSlashOrigin', torso,   (0.0, -1.25, 3.15))
    m.part('VoidDashOrigin',   torso,   (0.0, -1.00, 3.00))
    m.part('AirMuzzle',        torso,   (0.0, -1.25, 3.60))

    # --- EXACT 2-BONE IK HELPER FOR FLUID SAMURAI SWORDSMANSHIP & IAIJUTSU UNSHEATHING ---
    def _apply_ik_clip(clip, r_stations, l_stations, r_slide=None, l_slide=None):
        """Animate ArmR/ForearmR and ArmL/ForearmL cleanly via exact 2-bone IK!
        Each station: (t, p_target_or_None_for_rest, p_pole)
        """
        e0 = Euler((0.0, 0.0, 0.0), 'XYZ')
        for arm_p, fa_p, sh_p, elb_r, wrs_r, stats in (
            (arm_r, fa_r, sh_r, p_elb_r, p_wrs_r, r_stations),
            (arm_l, fa_l, sh_l, p_elb_l, p_wrs_l, l_stations),
        ):
            p1, p2 = e0, e0
            tr1, tr2 = {0: [], 1: [], 2: []}, {0: [], 1: [], 2: []}
            for t, pt_t, pol in stats:
                if pt_t is None:
                    e1, e2 = e0.copy(), e0.copy()
                    e1.make_compatible(p1); e2.make_compatible(p2)
                else:
                    e1, e2, _ = solve_2bone_arm(sh_p, elb_r, wrs_r, pt_t, pol, p1, p2)
                p1, p2 = e1, e2
                for i in (0, 1, 2):
                    tr1[i].append((t, degrees(e1[i])))
                    tr2[i].append((t, degrees(e2[i])))
            for i, ax in ((0, 'rx'), (1, 'ry'), (2, 'rz')):
                arm_p.motion(clip, ax, tr1[i])
                fa_p.motion(clip,  ax, tr2[i])

        # Collinear blade slide out of / into scabbards!
        if r_slide:
            for ax, comp in (('x', e_kat_r.x), ('y', e_kat_r.y), ('z', e_kat_r.z)):
                kat_sld.motion(clip, ax, [(t, s_val * comp) for t, s_val in r_slide])
        if l_slide:
            for ax, comp in (('x', e_wak_l.x), ('y', e_wak_l.y), ('z', e_wak_l.z)):
                wak_sld.motion(clip, ax, [(t, s_val * comp) for t, s_val in l_slide])

    pol_r_out = Vector((-1.65, -.10, 3.10))
    pol_r_hi  = Vector((-1.45, -.35, 3.85))
    pol_l_out = Vector(( 1.65, -.10, 3.10))
    pol_l_hi  = Vector(( 1.45, -.35, 3.85))

    # 1) PURE EMPTY-HAND IAIJUTSU UNSHEATHE CLIP ('unsheathe' [348..396])!
    #    0.00..0.18: Stands calmly with empty hands at sides (both swords inside scabbards!).
    #    0.18..0.38: Right hand reaches cleanly across to Katana hilt & Left hand to Wakizashi hilt!
    #    0.40..0.64: BOTH glowing blades slide smoothly out of scabbards into sweeping wide arcs!
    #    0.64..1.00: Settles gracefully into Musashi's iconic dual-blade combat ready stance!
    _apply_ik_clip(
        'unsheathe',
        r_stations=[
            (0.00, None,                        pol_r_out),
            (0.14, None,                        pol_r_out),
            (0.36, p_kat_hilt,                  Vector((-.55, -.85, 3.15))),  # Grips Katana hilt on left hip!
            (0.42, p_kat_hilt + Vector((-.16, -.22, .20)), pol_r_hi),         # Draws clear of mouth!
            (0.62, Vector((-1.32, -.68, 3.24)), pol_r_hi),                    # Sweeping wide draw flourish!
            (0.84, Vector((-1.18, -.42, 2.58)), pol_r_out),
            (1.00, None,                        pol_r_out),
        ],
        l_stations=[
            (0.00, None,                        pol_l_out),
            (0.14, None,                        pol_l_out),
            (0.36, p_wak_hilt,                  Vector((1.35, -.35, 2.95))),  # Grips Wakizashi hilt!
            (0.42, p_wak_hilt + Vector((.12, -.20, .18)), pol_l_out),         # Pulls Wakizashi clear!
            (0.62, Vector(( 1.28, -.60, 2.98)), pol_l_out),                   # Flourishes outward!
            (0.84, Vector(( 1.12, -.36, 2.52)), pol_l_out),
            (1.00, None,                        pol_l_out),
        ],
        r_slide=[(0.00, 0.0), (0.38, -.82), (0.58, 0.0), (1.00, 0.0)],
        l_slide=[(0.00, 0.0), (0.38, -.62), (0.58, 0.0), (1.00, 0.0)],
    )
    torso.motion('unsheathe', 'rz', [(0.00, 0.0), (.36, 18.0), (.62, -14.0), (1.00, 0.0)])

    # 2) SKILL 1 — NITEN CROSS-SLASH (musashi_niten_cross_slash):
    #    Coils BOTH blades high-wide (t=0.22) -> BLISTERING X-CROSS SLASH right across center (-Y)!
    _apply_ik_clip(
        'skill_1',
        r_stations=[
            (0.00, None,                        pol_r_out),
            (0.22, Vector((-1.26, -.52, 3.84)), pol_r_hi),    # High-right windup
            (0.44, Vector(( .16, -.82, 2.66)),  pol_r_out),   # Diagonal X-slash to bottom-left!
            (0.56, Vector((-1.14, -.64, 2.92)), pol_r_out),   # Rip back outward
            (0.74, Vector(( .08, -.86, 3.46)),  pol_r_hi),    # Second rising cross-cut!
            (1.00, None,                        pol_r_out),
        ],
        l_stations=[
            (0.00, None,                        pol_l_out),
            (0.22, Vector(( 1.24, -.52, 3.80)), pol_l_hi),    # High-left windup
            (0.44, Vector((-.16, -.78, 2.74)),  pol_l_out),   # Simultaneous X-slash to bottom-right!
            (0.56, Vector(( 1.12, -.62, 2.92)), pol_l_out),
            (0.74, Vector((-.08, -.82, 3.42)),  pol_l_hi),    # Second rising cross-cut!
            (1.00, None,                        pol_l_out),
        ],
    )
    torso.motion('skill_1', 'rz', [(0.00, 0.0), (.22, -24.0), (.44, 28.0), (.58, -18.0), (.74, 22.0), (1.00, 0.0)])

    # 3) SKILL 2 — VOID STANCE (musashi_void_stance — Iaijutsu Guard -> Explosive Draw Dash!):
    #    0.16..0.54: Both blades SHEATHED inside hip scabbards while Musashi crouches coiled with
    #    hands gripping the hilts in impenetrable 90% frontal guard -> 0.56..0.80: EXPLOSIVE
    #    DUAL-BLADE IAIJUTSU DRAW DASH sweeping both blades wide across the target!
    _apply_ik_clip(
        'skill_2',
        r_stations=[
            (0.00, None,                        pol_r_out),
            (0.18, p_kat_hilt,                  Vector((-.55, -.85, 3.15))),  # Sheathes & holds Void Guard!
            (0.52, p_kat_hilt,                  Vector((-.55, -.85, 3.15))),  # Coiled tension...
            (0.64, Vector((-1.34, -.72, 3.38)), pol_r_hi),                    # LIGHTNING IAIJUTSU DRAW!
            (0.80, Vector((-1.30, -.64, 3.24)), pol_r_hi),                    # Follow-through hold!
            (1.00, None,                        pol_r_out),
        ],
        l_stations=[
            (0.00, None,                        pol_l_out),
            (0.18, p_wak_hilt,                  Vector((1.35, -.35, 2.95))),  # Holds Wakizashi guard!
            (0.52, p_wak_hilt,                  Vector((1.35, -.35, 2.95))),
            (0.64, Vector(( 1.30, -.66, 3.16)), pol_l_out),                   # LIGHTNING COUNTER-DRAW!
            (0.80, Vector(( 1.24, -.58, 3.04)), pol_l_out),
            (1.00, None,                        pol_l_out),
        ],
        r_slide=[(0.00, 0.0), (0.54, -.86), (0.64, 0.0), (1.00, 0.0)],
        l_slide=[(0.00, 0.0), (0.54, -.64), (0.64, 0.0), (1.00, 0.0)],
    )
    torso.motion('skill_2', 'rz', [(0.00, 0.0), (.18, 28.0), (.52, 30.0), (.64, -34.0), (.82, -22.0), (1.00, 0.0)])

    # 4) BASIC GROUND & AIR ATTACKS (Fluid Alternating Samurai Slashes!)
    _apply_ik_clip(
        'fire_ground',
        r_stations=[
            (0.00, None,                        pol_r_out),
            (0.24, Vector((-1.18, -.54, 3.74)), pol_r_hi),
            (0.54, Vector(( .08, -.82, 2.74)),  pol_r_out),
            (1.00, None,                        pol_r_out),
        ],
        l_stations=[
            (0.00, None,                        pol_l_out),
            (0.32, Vector(( 1.16, -.54, 3.62)), pol_l_hi),
            (0.66, Vector((-.10, -.78, 2.82)),  pol_l_out),
            (1.00, None,                        pol_l_out),
        ],
    )
    _apply_ik_clip(
        'fire_air',
        r_stations=[
            (0.00, None,                        pol_r_out),
            (0.24, Vector((-1.12, -.72, 3.98)), pol_r_hi),
            (0.66, Vector((-.42, -.88, 4.18)),  pol_r_hi),
            (1.00, None,                        pol_r_out),
        ],
        l_stations=[
            (0.00, None,                        pol_l_out),
            (0.28, Vector(( 1.12, -.70, 3.92)), pol_l_hi),
            (0.70, Vector(( .42, -.84, 4.12)),  pol_l_hi),
            (1.00, None,                        pol_l_out),
        ],
    )

    # 5) IDLE & MOVE (Graceful Ronin Breathing & Nimble Dual-Blade Sprint!)
    waves(arm_r, 'idle_loop', 'rx', 2.0)
    waves(arm_l, 'idle_loop', 'rx', -2.0)
    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 16), (.50, 0), (.75, -16), (1, 0)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -16), (.50, 0), (.75, 16), (1, 0)])
    fa_r.motion('move_loop',  'rx', [(0, -10), (.25, -16), (.50, -10), (.75, -4), (1, -10)])
    fa_l.motion('move_loop',  'rx', [(0, -10), (.25, -4),  (.50, -10), (.75, -16), (1, -10)])

    # 6) FULL TRANSFORM ('deploy' draws from empty hands / 'fold' sheathes cleanly into scabbards!)
    _apply_ik_clip(
        'deploy',
        r_stations=[
            (0.00, p_kat_hilt,                  Vector((-.55, -.85, 3.15))),
            (0.42, p_kat_hilt,                  Vector((-.55, -.85, 3.15))),
            (0.68, Vector((-1.26, -.60, 3.14)), pol_r_hi),
            (1.00, None,                        pol_r_out),
        ],
        l_stations=[
            (0.00, p_wak_hilt,                  Vector((1.35, -.35, 2.95))),
            (0.42, p_wak_hilt,                  Vector((1.35, -.35, 2.95))),
            (0.68, Vector(( 1.22, -.54, 2.94)), pol_l_out),
            (1.00, None,                        pol_l_out),
        ],
        r_slide=[(0.00, -.80), (0.44, -.80), (0.68, 0.0), (1.00, 0.0)],
        l_slide=[(0.00, -.60), (0.44, -.60), (0.68, 0.0), (1.00, 0.0)],
    )
    _apply_ik_clip(
        'fold',
        r_stations=[
            (0.00, None,                        pol_r_out),
            (0.28, Vector((-1.20, -.56, 3.04)), pol_r_hi),
            (0.46, p_kat_hilt,                  Vector((-.55, -.85, 3.15))),
            (1.00, p_kat_hilt,                  Vector((-.55, -.85, 3.15))),
        ],
        l_stations=[
            (0.00, None,                        pol_l_out),
            (0.28, Vector(( 1.18, -.52, 2.92)), pol_l_out),
            (0.46, p_wak_hilt,                  Vector((1.35, -.35, 2.95))),
            (1.00, p_wak_hilt,                  Vector((1.35, -.35, 2.95))),
        ],
        r_slide=[(0.00, 0.0), (0.30, 0.0), (0.44, -.80), (1.00, -.80)],
        l_slide=[(0.00, 0.0), (0.30, 0.0), (0.44, -.60), (1.00, -.60)],
    )


# ---------------------------------------------------------------------------
# Main Miyamoto Musashi Titan Assembly
# ---------------------------------------------------------------------------

def build_miyamoto_musashi_titan(lod):
    m = Model('MiyamotoMusashiTitan', 108, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.26))

    build_musashi_legs(m, pelvis)
    build_musashi_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .026)
    waves(pelvis, 'move_loop', 'z', .056, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.22, .05), (.44, -.16), (.74, -.12), (1.00, 0.0)])
    # Skill 2 (Void Stance): Deep defensive Iaijutsu crouch (-0.28m) -> explosive forward dash!
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.18, -.28), (.52, -.28), (.68, -.10), (1.00, 0.0)])
    pelvis.motion('skill_2', 'y', [(0.00, 0.0), (.52, 0.0), (.66, -.56), (.84, -.32), (1.00, 0.0)])
    pelvis.motion('unsheathe', 'z', [(0.00, 0.0), (.36, -.10), (.62, .02), (1.00, 0.0)])

    pelvis.motion('fold',   'z', [(0.00, 0.0), (.18, -.18), (.72, -1.06), (1.00, -1.06)])
    pelvis.motion('deploy', 'z', [(0.00, -1.06), (.22, -1.00), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    _install_sheath_hooks()
    run_vehicle_cli(
        default_slug='miyamoto_musashi',
        build_fn=build_miyamoto_musashi_titan,
        theme=MUSASHI_THEME,
        accent_cfg=MUSASHI_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )