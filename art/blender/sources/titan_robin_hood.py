"""Standalone Legendary Titan: 22. Robin Hood — Sherwood Ranger Titan (Wide Archer Stance Fix).
Strictly aligned to '22. ROBIN HOOD (SHERWOOD RANGER TITAN)' hero & 3-view turnaround sheet.
Key Fix:
  - Corrected hip 'ry' signs during 90° sideways archery clips ('fire_ground', 'fire_air',
    'skill_1'): HipR ('-X') uses ry = +17° (steps forward toward target) and HipL ('+X')
    uses ry = -17° (braces backward), paired with counter-rotating FootR/L ('ry = -17°/+17°')
    and Pelvis drop ('z = -0.13m') so BOTH armored boots plant wide & flush on z = 0.00m!
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.68m ranger feather, ~4.28m top bow cam).
"""
from pathlib import Path
from math import cos, sin, atan2, sqrt, pi, radians, degrees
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

# Sherwood Ranger palette: ceramic white, Sherwood royal blue, antique bronze-leather & cyan
ROBIN_THEME = {
    'ink': (.010, .015, .026),
    'dark': (.046, .062, .096),
    'steel': (.20, .26, .35),
    'silver': (.74, .56, .34),   # Warm Sherwood bronze-leather for straps, pouches & bow grip
    'bone': (.90, .92, .96),
    'team': (.09, .34, .82),     # Sherwood cobalt-blue ranger cloak, scarf & feather
    'lamp': (.18, .96, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for Bowstring, Piercing Rail-Arrow & Quiver!
ROBIN_PLASMA = {
    'name': 'BS_RobinPlasma',
    'color': (.20, .95, 1.0),
    'metal': .05,
    'rough': .06,
    'alpha': .54,
    'emission': 3.8,
}
REF_IMAGE = 'Gemini_Generated_Image_fc7872c1d0779294 (2)_2.png'

# Dedicated Titan skill clips matching robin_piercing_rail_arrow & robin_sherwood_camouflage
EXTRA_CLIPS = {
    'skill_1': (236, 44),   # Piercing Rail-Arrow: 90° sideways quiver pull -> full draw -> fire!
    'skill_2': (288, 48),   # Sherwood Camouflage: low stealth crouch + optical cloak sweep!
}


# ---------------------------------------------------------------------------
# Bulletproof Blender 5.0 + glTF 2.0 Arrow Visibility Keyframer (ZERO Glitch!)
# ---------------------------------------------------------------------------

def _set_scale_constant_interp(action):
    """Force CONSTANT interpolation on scale F-curves (supports Blender 4.x & Blender 5.0!)."""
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


def _apply_arrow_scale_keys(*_args, **_kwargs):
    """Ensure 'HandArrow' (quiver->nock) and 'BowArrow' (nock->release) are hidden (0.0001)
    everywhere outside their exact active firing frames in BOTH .blend and .glb!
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

    def _active_window(role, cname, s0, s1):
        dur = max(1, s1 - s0)
        low = cname.lower()
        if not any(k in low for k in ('fire_ground', 'fire_air', 'skill_1')):
            return None
        f_h_on  = s0 + max(1, int(round(dur * .16)))
        f_b_on  = s0 + max(f_h_on - s0 + 2, int(round(dur * .34)))
        f_b_off = s0 + min(dur - 1, int(round(dur * .78)))
        if role == 'hand':
            return (f_h_on, max(f_h_on, f_b_on - 1))
        return (f_b_on, max(f_b_on, f_b_off))

    for obj in bpy.data.objects:
        if 'HandArrow' in obj.name:
            role = 'hand'
        elif 'BowArrow' in obj.name:
            role = 'bow'
        else:
            continue

        obj.scale = (eps, eps, eps)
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
                    win = _active_window(role, st.name or act.name, s0, s1)
                    if win:
                        fa, fb = win
                        _key_s(obj, s0, eps)
                        if fa - 1 > s0:
                            _key_s(obj, fa - 1, eps)
                        _key_s(obj, fa, 1.0)
                        _key_s(obj, fb, 1.0)
                        if fb + 1 < s1:
                            _key_s(obj, fb + 1, eps)
                        _key_s(obj, s1, eps)
                    else:
                        _key_s(obj, s0, eps)
                        _key_s(obj, s1, eps)
                    _set_scale_constant_interp(act)
            ad.action = prev_act
        elif ad.action is not None:
            _key_s(obj, 0, eps)
            for cname, (f0, dur) in all_clips.items():
                f1 = f0 + dur
                win = _active_window(role, cname, f0, f1)
                if win:
                    fa, fb = win
                    _key_s(obj, f0, eps)
                    if fa - 1 > f0:
                        _key_s(obj, fa - 1, eps)
                    _key_s(obj, fa, 1.0)
                    _key_s(obj, fb, 1.0)
                    if fb + 1 < f1:
                        _key_s(obj, fb + 1, eps)
                    _key_s(obj, f1, eps)
                else:
                    _key_s(obj, f0, eps)
                    _key_s(obj, f1, eps)
            _set_scale_constant_interp(ad.action)

        obj.scale = (eps, eps, eps)


def _install_arrow_visibility_hooks():
    """Hook Blender save_pre + unit_core build/export/render helpers for guaranteed visibility."""
    try:
        import bpy
        if _apply_arrow_scale_keys not in bpy.app.handlers.save_pre:
            bpy.app.handlers.save_pre.append(_apply_arrow_scale_keys)
    except Exception:
        pass

    keys = ('export', 'glb', 'save', 'render', 'bake', 'clip', 'anim', 'build', 'emit')
    for attr in list(vars(unit_core).keys()):
        low = attr.lower()
        if any(k in low for k in keys):
            fn = getattr(unit_core, attr, None)
            if callable(fn) and not isinstance(fn, type) and not getattr(fn, '_robin_wrapped', False):
                def _make_wrap(f, is_pre):
                    def _w(*a, **kw):
                        if is_pre:
                            _apply_arrow_scale_keys()
                        res = f(*a, **kw)
                        _apply_arrow_scale_keys()
                        return res
                    _w._robin_wrapped = True
                    return _w
                is_pre = any(p in low for p in ('export', 'glb', 'save', 'render'))
                setattr(unit_core, attr, _make_wrap(fn, is_pre=is_pre))


# ---------------------------------------------------------------------------
# Exact Analytic 2-Bone IK Solver (Zero-Bug Right Bow & Left Draw Arm IK!)
# ---------------------------------------------------------------------------

def _basis_mat(e_z, hint_x):
    """Build a right-handed 3x3 rotation matrix with col 2 = e_z and col 0 aligned with hint_x."""
    ez = e_z.normalized()
    hx = hint_x - hint_x.dot(ez) * ez
    if hx.length < 1e-5:
        alt = Vector((1.0, 0.0, 0.0)) if abs(ez.x) < .8 else Vector((0.0, 1.0, 0.0))
        hx = alt - alt.dot(ez) * ez
    ex = hx.normalized()
    ey = ez.cross(ex).normalized()
    return Matrix((
        (ex.x, ey.x, ez.x),
        (ex.y, ey.y, ez.y),
        (ex.z, ey.z, ez.z),
    ))


def solve_2bone_arm(p_sh, p_elb_rest, p_wrs_rest, p_target, p_pole,
                    prev_e1=None, prev_e2=None):
    """Compute exact (Euler_Arm, Euler_Forearm, Mat_Forearm_In_Torso) placing p_wrs onto p_target
    with elbow steered smoothly toward p_pole (ZERO elbow fold glitch or overstretch!).
    """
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
# Reusable Compound Rail-Bow, Plasma Rail-Arrow & Archer Fist (Shared w/ HQ!)
# ---------------------------------------------------------------------------

def build_plasma_rail_arrow(part, p_nock, dir_fwd=(0.0, -1.0, 0.0), length=1.64, sc=1.0):
    """Build ONE sleek glowing cyan Piercing Rail-Arrow along `dir_fwd` from `p_nock`."""
    pn = Vector(p_nock)
    ef = Vector(dir_fwd).normalized()
    uh = Vector((0.0, 0.0, 1.0)) if abs(ef.z) < .9 else Vector((1.0, 0.0, 0.0))
    es = uh.cross(ef).normalized()
    eu = ef.cross(es).normalized()

    p_hd = pn + ef * ((length - .30) * sc)
    p_tp = pn + ef * (length * sc)

    part.rod(DARK,   tuple(pn - ef * (.03 * sc)), tuple(pn + ef * (.05 * sc)), .020 * sc, 6, .018 * sc)
    part.rod(LAMP,   tuple(pn + ef * (.03 * sc)), tuple(p_hd), .015 * sc, 6, .015 * sc)
    part.rod(ACCENT, tuple(pn + ef * (.04 * sc)), tuple(p_hd), .024 * sc, 6, .024 * sc, level=1)

    for k in range(3):
        ang = k * (2.0 * pi / 3.0) + pi / 6.0
        u_v = es * cos(ang) + eu * sin(ang)
        f0 = pn + ef * (.05 * sc)
        f1 = pn + ef * (.28 * sc)
        f2 = pn + ef * (.13 * sc) + u_v * (.078 * sc)
        part.rod(ACCENT, tuple(f0), tuple(f2), .016 * sc, 5, .008 * sc, level=1)
        part.rod(LAMP,   tuple(f2), tuple(f1), .010 * sc, 4, .006 * sc, level=0)

    oriented_prism(part, ACCENT, (p_hd + p_tp) * .5, eu, es, ef,
                   [(-.15 * sc, .028 * sc, .026 * sc), (-.08 * sc, .038 * sc, .155 * sc),
                    ( .15 * sc, .006 * sc, .008 * sc)], chamfer_ratio=.14)
    part.rod(LAMP, tuple(p_hd), tuple(p_tp), .015 * sc, 5, .005 * sc, level=0)


def build_sculpted_fist(part, hx, hy, hz, side_s=-1):
    """Build a sculpted heavy armored archer fist gripping the vertical bow handle or bowstring."""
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


def build_compound_rail_bow(m, parent, p_grip, H_bow=1.26, sc=1.0, prefix='', with_fist=True):
    """Build Robin Hood's Vertical Mechanical Compound Rail-Bow ('BowRoot') facing DEAD-AHEAD (-Y)!"""
    pg = Vector(p_grip)
    bow = m.part(f'{prefix}BowRoot', parent, tuple(pg))

    gx, gy, gz = pg.x, pg.y, pg.z
    H = H_bow * sc
    y_str_off = .24 * sc

    if with_fist:
        build_sculpted_fist(bow, gx, gy, gz, side_s=-1)

    bow.rod(SILVER, (gx, gy, gz - .16 * sc), (gx, gy, gz + .16 * sc), .046 * sc, 10, .046 * sc)
    for su in (-1, 1):
        p0 = Vector((gx, gy, gz + su * .14 * sc))
        p1 = Vector((gx, gy - .14 * sc, gz + su * .36 * sc))
        p2 = Vector((gx, gy - .08 * sc, gz + su * .64 * sc))
        for pa, pb, w0, w1, mat_r in ((p0, p1, .11, .13, DARK), (p1, p2, .13, .10, BONE)):
            v = pb - pa
            l = v.length
            e3 = v.normalized()
            e1 = Vector((1.0, 0.0, 0.0))
            e2 = e3.cross(e1).normalized()
            oriented_prism(bow, mat_r, (pa + pb) * .5, e1, e2, e3,
                           [(-l * .50 - .015 * sc, .082 * sc, w0 * sc),
                            ( l * .50 + .015 * sc, .072 * sc, w1 * sc)], chamfer_ratio=.18)
        slab(bow, TEAM, (gx, gy - .16 * sc, gz + su * .44 * sc),
             (.095 * sc, .12 * sc, .24 * sc), chamfer=.025 * sc, level=1)
        bow.rod(SILVER, (gx - .055 * sc, gy - .10 * sc, gz + su * .36 * sc),
                (gx + .055 * sc, gy - .10 * sc, gz + su * .36 * sc), .052 * sc, 10, .052 * sc, level=1)

        q0 = Vector((gx, gy - .08 * sc, gz + su * .62 * sc))
        q1 = Vector((gx, gy - .02 * sc, gz + su * .96 * sc))
        q2 = Vector((gx, gy + y_str_off, gz + su * H))
        for qa, qb, wa, wb in ((q0, q1, .105, .082), (q1, q2, .082, .048)):
            v = qb - qa
            l = v.length
            e3 = v.normalized()
            e1 = Vector((1.0, 0.0, 0.0))
            e2 = e3.cross(e1).normalized()
            oriented_prism(bow, BONE, (qa + qb) * .5, e1, e2, e3,
                           [(-l * .50 - .015 * sc, .070 * sc, wa * sc),
                            ( l * .50 + .015 * sc, .054 * sc, wb * sc)], chamfer_ratio=.16)
        bow.rod(DARK,   (gx - .042 * sc, gy + y_str_off, gz + su * H),
                (gx + .042 * sc, gy + y_str_off, gz + su * H), .125 * sc, 12, .125 * sc)
        bow.rod(SILVER, (gx - .052 * sc, gy + y_str_off, gz + su * H),
                (gx + .052 * sc, gy + y_str_off, gz + su * H), .068 * sc, 10, .068 * sc, level=1)
        orb(bow, LAMP,  (gx, gy + y_str_off, gz + su * H), .036 * sc, 6, level=0)

    slab(bow, LAMP, (gx, gy - .10 * sc, gz + .08 * sc), (.095 * sc, .06 * sc, .035 * sc), level=0)

    y_str = gy + y_str_off
    p_top = Vector((gx, y_str, gz + H))
    p_bot = Vector((gx, y_str, gz - H))

    st_top = m.part(f'{prefix}BowStringTop', bow, tuple(p_top))
    st_top.rod(LAMP,   tuple(p_top), (gx, y_str, gz + H - .96 * sc), .012 * sc, 6, .012 * sc)
    st_top.rod(ACCENT, tuple(p_top), (gx, y_str, gz + H - .96 * sc), .022 * sc, 6, .022 * sc, level=1)
    st_top_ext = m.part(f'{prefix}BowStringTopExt', st_top, tuple(p_top))
    st_top_ext.rod(LAMP,   (gx, y_str, gz + H - .38 * sc), (gx, y_str, gz + .06 * sc), .012 * sc, 6, .012 * sc)
    st_top_ext.rod(ACCENT, (gx, y_str, gz + H - .38 * sc), (gx, y_str, gz + .06 * sc), .022 * sc, 6, .022 * sc, level=1)

    st_bot = m.part(f'{prefix}BowStringBot', bow, tuple(p_bot))
    st_bot.rod(LAMP,   tuple(p_bot), (gx, y_str, gz - H + .96 * sc), .012 * sc, 6, .012 * sc)
    st_bot.rod(ACCENT, tuple(p_bot), (gx, y_str, gz - H + .96 * sc), .022 * sc, 6, .022 * sc, level=1)
    st_bot_ext = m.part(f'{prefix}BowStringBotExt', st_bot, tuple(p_bot))
    st_bot_ext.rod(LAMP,   (gx, y_str, gz - H + .38 * sc), (gx, y_str, gz + .06 * sc), .012 * sc, 6, .012 * sc)
    st_bot_ext.rod(ACCENT, (gx, y_str, gz - H + .38 * sc), (gx, y_str, gz + .06 * sc), .022 * sc, 6, .022 * sc, level=1)

    p_nock0 = Vector((gx, y_str, gz + .06 * sc))
    arrow = m.part(f'{prefix}BowArrow', bow, tuple(p_nock0))
    build_plasma_rail_arrow(arrow, p_nock0, dir_fwd=(0.0, -1.0, 0.0), length=1.64, sc=sc)

    return bow, st_top, st_top_ext, st_bot, st_bot_ext, arrow, y_str_off


def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for arm segments."""
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


# ---------------------------------------------------------------------------
# 1. Robin Hood Pointed Ranger Helmet & Iconic Tilted Royal-Blue Feather
# ---------------------------------------------------------------------------

def build_robin_hood_helmet(m, torso):
    """Build Robin Hood's Sleek Pointed Sherwood Ranger Cap Helmet & Swept Blue Feather."""
    head = m.part('Head', torso, (0.0, 0.0, 3.84))
    head.rod(DARK, (0.0, .01, 3.70), (0.0, .01, 4.00), .18, 10, .16)

    slab(head, INK,  (0.0, -.06, 4.12), (.34, .34, .30), chamfer=.08)
    slab(head, BONE, (0.0, -.18, 4.00), (.22, .18, .18), rot=(16, 0, 0),
         chamfer=.045, taper=(.48, .72))
    slab(head, DARK, (0.0, -.245, 3.98), (.042, .055, .11), rot=(16, 0, 0), level=1)
    for s in (-1, 1):
        p_e0 = Vector((s * .016, -.236, 4.120))
        p_e1 = Vector((s * .168, -.185, 4.172))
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
        slab(head, BONE, (s * .14, -.13, 4.04), (.13, .20, .18),
             rot=(12, -s * 12, -s * 24), chamfer=.04, taper=(.72, .82))
        head.rod(DARK,   (s * .20, .02, 4.15), (s * .248, .02, 4.15), .078, 10, .072)
        head.rod(SILVER, (s * .23, .02, 4.15), (s * .260, .02, 4.15), .048, 8, .044, level=1)

    slab(head, BONE,   (0.0,  .04, 4.28), (.42, .56, .28), rot=(-12, 0, 0),
         chamfer=.11, taper=(.76, .82))
    slab(head, BONE,   (0.0, -.20, 4.23), (.34, .32, .10), rot=(-16, 0, 0),
         chamfer=.05, taper=(.30, .74))
    slab(head, SILVER, (0.0, -.12, 4.24), (.43, .44, .052), rot=(-12, 0, 0),
         chamfer=.02, level=1)
    slab(head, BONE,   (0.0,  .22, 4.06), (.40, .22, .26), rot=(18, 0, 0),
         chamfer=.08, taper=(1.04, .88))

    feath = m.part('RangerFeather', head, (.16, .04, 4.34))
    f_pts = [
        (Vector((.16, .04, 4.34)), .06, .028),
        (Vector((.24, .12, 4.52)), .13, .032),
        (Vector((.32, .24, 4.70)), .14, .026),
        (Vector((.38, .36, 4.82)), .02, .010),
    ]
    for k in range(len(f_pts) - 1):
        pa, wa, ta = f_pts[k]
        pb, wb, tb = f_pts[k + 1]
        v = pb - pa
        l = v.length
        e3 = v.normalized()
        e1 = Vector((1.0, 0.0, 0.0))
        e2 = e3.cross(e1).normalized()
        e1 = e2.cross(e3).normalized()
        oriented_prism(feath, TEAM, (pa + pb) * .5, e1, e2, e3,
                       [(-l * .50 - .01, ta, wa), (l * .50 + .01, tb, wb)], chamfer_ratio=.18)
    feath.rod(SILVER, (.16, .04, 4.34), (.34, .28, 4.74), .014, 5, .006, level=1)

    waves(head, 'idle_loop', 'rz', 4.5)
    waves(feath, 'idle_loop', 'rx', 3.5)
    waves(feath, 'move_loop', 'rx', 10.0, cycles=2)
    for clip, rx_aim in (('fire_ground', 0.0), ('fire_air', -18.0), ('skill_1', 0.0)):
        head.motion(clip, 'rz', [(0.00, 0.0), (.14, -86.0), (.84, -86.0), (1.00, 0.0)])
        if abs(rx_aim) > .1:
            head.motion(clip, 'rx', [(0.00, 0.0), (.14, rx_aim), (.84, rx_aim), (1.00, 0.0)])
    head.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -14.0), (.82, -14.0), (1.00, 0.0)])
    head.motion('fold',    'z',  [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy',  'z',  [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Nimble Sherwood Ranger Legs & Wide Braced Sideways Archer Stance
# ---------------------------------------------------------------------------

def build_robin_legs(m, pelvis):
    """Build Robin Hood's agile ranger waist pouches, hip tassets & wide archer-stance legs."""
    slab(pelvis, DARK,   (0.0, 0.0, 2.26), (.84, .60, .40), chamfer=.09)
    slab(pelvis, BONE,   (0.0, -.24, 2.24), (.40, .30, .42), chamfer=.08, taper=(.72, .80))
    slab(pelvis, SILVER, (0.0, -.34, 2.36), (.34, .12, .12), chamfer=.03, level=1)

    tab_b = m.part('BackTabard', pelvis, (0.0, .30, 2.18))
    slab(tab_b, TEAM,   (0.0, .38, 1.76), (.58, .08, .82), rot=(12, 0, 0),
         chamfer=.04, taper=(1.10, .88))
    slab(tab_b, SILVER, (0.0, .42, 1.38), (.62, .085, .065), rot=(12, 0, 0), chamfer=.02, level=1)
    waves(tab_b, 'move_loop', 'rx', 9.0, cycles=2)

    for s in (-1, 1):
        slab(pelvis, SILVER, (s * .52, -.08, 2.30), (.18, .32, .26), rot=(0, -s * 16, 0), chamfer=.04, level=1)
        slab(pelvis, TEAM,   (s * .58, -.02, 1.94), (.14, .58, .54), rot=(0, -s * 22, 0), chamfer=.04)
        slab(pelvis, BONE,   (s * .61, -.02, 1.98), (.10, .46, .42), rot=(0, -s * 22, 0), chamfer=.03, level=1)
        slab(pelvis, SILVER, (s * .64, -.02, 1.70), (.11, .56, .048), rot=(0, -s * 22, 0), level=1)

    for s, label, phase in ((-1, 'R', 0.0), (1, 'L', .5)):
        hx, kx, fx = s * .44, s * .52, s * .58

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.16))
        hip.rod(DARK, (hx, 0.0, 2.16), (kx, -.04, 1.24), .20, 10, .18)
        p_th = Vector(((hx + kx) * .5, -.02, 1.70))
        slab(hip, BONE, (p_th.x + s * .02, -.04, 1.72), (.44, .52, .90),
             rot=(2, -s * 5, 0), chamfer=.12, taper=(.84, .88))

        knee = m.part('Knee' + label, hip, (kx, -.04, 1.24))
        knee.rod(DARK, (kx - .19, -.02, 1.24), (kx + .19, -.02, 1.24), .19, 10, .19)
        slab(knee, BONE,   (kx, -.28, 1.26), (.36, .24, .44), chamfer=.08, taper=(.72, .84))
        slab(knee, SILVER, (kx, -.32, 1.10), (.28, .10, .12), chamfer=.03, level=1)

        knee.rod(DARK, (kx, 0.0, 1.20), (fx, .02, .24), .19, 10, .165)
        p_sh = Vector(((kx + fx) * .5, -.01, .72))
        slab(knee, BONE, (p_sh.x + s * .02, -.02, .72), (.42, .50, .90),
             rot=(-2, -s * 4, 0), chamfer=.12, taper=(.82, .86))
        slab(knee, BONE, (p_sh.x, .32, .88), (.10, .24, .34), rot=(-24, 0, 0),
             chamfer=.03, taper=(.46, .74), level=1)
        slab(knee, LAMP, (p_sh.x, .24, .68), (.12, .05, .14), level=0)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .24))
        f_yaw = -s * 10.0
        slab(foot, BONE, (fx, -.06, .18), (.42, .62, .22), rot=(0, 0, f_yaw), chamfer=.07)
        slab(foot, TEAM, (fx, -.34, .14), (.36, .32, .15), rot=(0, 0, f_yaw), chamfer=.05, taper=(.76, .84))
        slab(foot, DARK, (fx, .20, .10),  (.36, .34, .19), rot=(0, 0, f_yaw), chamfer=.04)
        slab(foot, DARK, (fx, -.38, .07), (.40, .32, .13), rot=(0, 0, f_yaw), chamfer=.04, level=1)

        if phase == 0.0:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, -28), (.50, 0), (.75, 24), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 26), (.50, 8), (.75, 38), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, 4), (.50, -4), (.75, -18), (1, -4)])
        else:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, 24), (.50, 0), (.75, -28), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 38), (.50, 8), (.75, 26), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, -18), (.50, -4), (.75, 4), (1, -4)])

        # WIDE HEROIC SIDEWAYS ARCHER LUNGE STANCE (CORRECTED RY SIGNS -> SPREADS OUTWARD!):
        # For a downward leg (0,0,-L), R_y(ry) shifts X by -L*sin(ry):
        #   * Right leg (s=-1, at -X): ry = +17° pushes foot OUTWARD to -X (toward target!)
        #   * Left leg  (s=+1, at +X): ry = -17° pushes foot OUTWARD to +X (bracing behind!)
        #   * Both feet counter-rotate 'ry' by -ry_hip so soles stay 100% flat on z = 0.00m!
        spread_ry = -s * 17.0
        for clip in ('fire_ground', 'fire_air', 'skill_1'):
            hip.motion(clip,  'ry', [(0.00, 0.0), (.14,  spread_ry), (.84,  spread_ry), (1.00, 0.0)])
            hip.motion(clip,  'rx', [(0.00, 0.0), (.14, -12.0),      (.84, -12.0),      (1.00, 0.0)])
            knee.motion(clip, 'rx', [(0.00, 0.0), (.14,  24.0),      (.84,  24.0),      (1.00, 0.0)])
            foot.motion(clip, 'rx', [(0.00, 0.0), (.14, -12.0),      (.84, -12.0),      (1.00, 0.0)])
            foot.motion(clip, 'ry', [(0.00, 0.0), (.14, -spread_ry), (.84, -spread_ry), (1.00, 0.0)])

        if phase == 0.0:
            hip.motion('skill_2', 'rx', [(0, 0), (.20, -38), (.50, 18), (.80, -38), (1, 0)])
            knee.motion('skill_2', 'rx', [(0, 8), (.20, 56), (.50, 26), (.80, 56), (1, 8)])
            foot.motion('skill_2', 'rx', [(0, -4), (.20, -18), (.50, -14), (.80, -18), (1, -4)])
        else:
            hip.motion('skill_2', 'rx', [(0, 0), (.20, 18), (.50, -38), (.80, 18), (1, 0)])
            knee.motion('skill_2', 'rx', [(0, 8), (.20, 26), (.50, 56), (.80, 26), (1, 8)])
            foot.motion('skill_2', 'rx', [(0, -4), (.20, -14), (.50, -18), (.80, -14), (1, -4)])

        hip.motion('fold', 'rx', [(0.00, 0.0), (.18, -14.0), (.72, -68.0), (1.00, -68.0)])
        knee.motion('fold', 'rx', [(0.00, 0.0), (.18, 26.0), (.72, 118.0), (1.00, 118.0)])
        foot.motion('fold', 'rx', [(0.00, 0.0), (.18, -12.0), (.72, -50.0), (1.00, -50.0)])

        hip.motion('deploy', 'rx', [(0.00, -68.0), (.22, -64.0), (.76, -4.0), (1.00, 0.0)])
        knee.motion('deploy', 'rx', [(0.00, 118.0), (.22, 112.0), (.76, 8.0), (1.00, 0.0)])
        foot.motion('deploy', 'rx', [(0.00, -50.0), (.22, -48.0), (.76, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 3. Upper Body: 90° Sideways Dual-IK Archery (Right Bow Arm + Left Quiver Draw!)
# ---------------------------------------------------------------------------

def build_robin_upper_body(m, pelvis):
    """Build Ranger Torso, Quiver, 2-Bone Right Bow Arm & 2-Bone Quiver-Drawing Left Arm."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.46))

    slab(torso, DARK, (0.0, 0.0, 2.74), (.68, .50, .56), chamfer=.09)
    for k in range(3):
        slab(torso, BONE, (0.0, -.24, 2.56 + k * .14), (.38 + k * .07, .16, .11),
             chamfer=.035, level=1)
    slab(torso, DARK, (0.0, .02, 3.38), (1.08, .72, .82), chamfer=.15)
    slab(torso, BONE, (0.0, -.02, 3.40), (1.16, .76, .86), chamfer=.18, taper=(1.10, .92))
    slab(torso, TEAM, (0.0, .00, 3.80), (1.08, .74, .24), chamfer=.12)
    torso.rod(SILVER, (-.32, -.35, 3.74), (-.32, -.43, 3.74), .092, 10, .086, level=1)

    for s in (-1, 1):
        p_s0 = Vector((s * .44, -.35, 3.72))
        p_s1 = Vector((-s * .40, -.36, 2.86))
        v_s = p_s1 - p_s0
        es3 = v_s.normalized()
        es1 = Vector((0.0, -1.0, 0.0))
        es2 = es3.cross(es1).normalized()
        oriented_prism(torso, SILVER, (p_s0 + p_s1) * .5, es1, es2, es3,
                       [(-v_s.length * .50, .06, .105), (v_s.length * .50, .06, .105)],
                       chamfer_ratio=.14, level=1)
        torso.rod(DARK, (s * .42, 0.0, 3.54), (s * .68, 0.0, 3.54), .170, 12, .155)

    torso.rod(DARK,   (0.0, -.35, 3.40), (0.0, -.45, 3.40), .24, 16, .22)
    torso.rod(SILVER, (0.0, -.38, 3.40), (0.0, -.47, 3.40), .20, 16, .18)
    orb(torso, LAMP,  (0.0, -.46, 3.40), .155, 14)

    cape = m.part('RangerCape', torso, (.44, .34, 3.70))
    slab(cape, TEAM, (.74, .66, 2.48), (1.02, .065, 2.16), rot=(16, -24, -18),
         chamfer=.04, taper=(1.40, .88))
    slab(cape, BONE, (1.12, .84, 1.48), (1.32, .072, .11), rot=(16, -24, -18),
         chamfer=.02, level=1)
    waves(cape, 'idle_loop', 'rx', 3.5)
    waves(cape, 'move_loop', 'rx', 14.0, cycles=2)
    cape.motion('skill_2', 'rx', [(0.00, 0.0), (.18, 28.0), (.82, 32.0), (1.00, 0.0)])
    cape.motion('fold',    'rx', [(0.00, 0.0), (.72, 26.0), (1.00, 26.0)])
    cape.motion('deploy',  'rx', [(0.00, 26.0), (.72, 0.0), (1.00, 0.0)])

    q0 = Vector((-.24, .48, 2.86))
    q1 = Vector(( .34, .46, 3.96))
    vq = q1 - q0
    eq3 = vq.normalized()
    eq1 = Vector((0.0, 1.0, 0.0))
    eq2 = eq3.cross(eq1).normalized()
    oriented_prism(torso, BONE, (q0 + q1) * .5, eq1, eq2, eq3,
                   [(-vq.length * .50, .28, .26), (vq.length * .50, .34, .32)], chamfer_ratio=.18)
    oriented_prism(torso, DARK, q1 - eq3 * .04, eq1, eq2, eq3,
                   [(-.04, .30, .28), (.04, .30, .28)], chamfer_ratio=.16, level=1)
    for da, db in ((0.0, 0.0), (.08, .06), (-.08, .06), (.08, -.06), (-.08, -.06)):
        pa0 = q1 + eq1 * da + eq2 * db - eq3 * .06
        pa1 = pa0 + eq3 * .50
        torso.rod(LAMP,   tuple(pa0), tuple(pa1), .015, 5, .015)
        torso.rod(ACCENT, tuple(pa0 + eq3 * .24), tuple(pa1), .048, 5, .036, level=1)

    build_robin_hood_helmet(m, torso)

    # 5. ARTICULATED 2-BONE RIGHT BOW ARM ('ArmR' -> 'ForearmR' -> 'BowRoot')
    sh_r    = Vector((-.68,  .00, 3.54))
    p_elb_r = Vector((-.98, -.34, 3.16))
    p_wrs_r = Vector((-.96, -.86, 3.00))

    arm_r = m.part('ArmR', torso, tuple(sh_r))
    orb(arm_r, DARK, tuple(sh_r), .185, 12)
    slab(arm_r, BONE, (-.84, 0.0, 3.60), (.46, .58, .28), rot=(0, 22, 0), chamfer=.11)
    slab(arm_r, TEAM, (-.90, 0.0, 3.49), (.44, .56, .085), rot=(0, 26, 0), chamfer=.03)

    v_ua_r = p_elb_r - sh_r
    l_ua_r = v_ua_r.length
    e_u3 = v_ua_r.normalized()
    e_u1 = (Vector((-1, 0, 0)) - Vector((-1, 0, 0)).dot(e_u3) * e_u3).normalized()
    e_u2 = e_u3.cross(e_u1).normalized()
    arm_r.rod(DARK, tuple(sh_r), tuple(p_elb_r), .112, 10, .102)
    oriented_prism(arm_r, BONE, (sh_r + p_elb_r) * .5, e_u1, e_u2, e_u3,
                   [(-l_ua_r * .36, .27, .29), (l_ua_r * .34, .24, .26)], chamfer_ratio=.18)

    fa_r = m.part('ForearmR', arm_r, tuple(p_elb_r))
    orb(fa_r, DARK, tuple(p_elb_r), .142, 10)
    v_fa_r = p_wrs_r - p_elb_r
    l_fa_r = v_fa_r.length
    e_f3 = v_fa_r.normalized()
    e_f1 = (Vector((0, 0, 1)) - Vector((0, 0, 1)).dot(e_f3) * e_f3).normalized()
    e_f2 = e_f3.cross(e_f1).normalized()
    fa_r.rod(DARK, tuple(p_elb_r), tuple(p_wrs_r), .102, 10, .092)
    oriented_prism(fa_r, BONE, (p_elb_r + p_wrs_r) * .5, e_f1, e_f2, e_f3,
                   [(-l_fa_r * .36, .27, .29), (l_fa_r * .36, .23, .25)], chamfer_ratio=.18)
    oriented_prism(fa_r, TEAM, (p_elb_r + p_wrs_r) * .5 - e_f2 * .125, e_f1, e_f2, e_f3,
                   [(-l_fa_r * .26, .17, .08), (l_fa_r * .26, .15, .07)], chamfer_ratio=.14, level=1)
    oriented_prism(fa_r, SILVER, p_wrs_r - e_f3 * .05, e_f1, e_f2, e_f3,
                   [(-.042, .25, .27), (.042, .22, .24)], chamfer_ratio=.16)
    orb(fa_r, DARK, tuple(p_wrs_r), .092, 8)

    H_bow = 1.26
    bow, st_top, st_top_ext, st_bot, st_bot_ext, arrow, y_str_off = build_compound_rail_bow(
        m, fa_r, p_wrs_r, H_bow=H_bow, sc=1.0, with_fist=True
    )
    m.part('BowArrowMuzzle', bow, (p_wrs_r.x, p_wrs_r.y - .38, p_wrs_r.z + .06))
    m.part('GroundMuzzle',   bow, (p_wrs_r.x, p_wrs_r.y - .38, p_wrs_r.z + .06))
    m.part('AirMuzzle',      bow, (p_wrs_r.x, p_wrs_r.y - .38, p_wrs_r.z + .06))

    # 6. ARTICULATED 2-BONE LEFT DRAW ARM ('ArmL' -> 'ForearmL' -> 'HandArrow')
    sh_l    = Vector((.68,  .00, 3.54))
    p_elb_l = Vector((.98, -.06, 2.98))
    p_wrs_l = Vector((.96, -.26, 2.38))

    arm_l = m.part('ArmL', torso, tuple(sh_l))
    orb(arm_l, DARK, tuple(sh_l), .185, 12)
    slab(arm_l, BONE, (.84, 0.0, 3.60), (.46, .58, .28), rot=(0, -22, 0), chamfer=.11)
    slab(arm_l, TEAM, (.90, 0.0, 3.49), (.44, .56, .085), rot=(0, -26, 0), chamfer=.03)

    l_ua_l = (p_elb_l - sh_l).length
    e_ux, e_uf, e_ul, _ = build_arm_basis(sh_l, p_elb_l, side_s=1)
    arm_l.rod(DARK, tuple(sh_l), tuple(p_elb_l), .112, 10, .102)
    oriented_prism(arm_l, BONE, (sh_l + p_elb_l) * .5, e_ux, e_uf, e_ul,
                   [(-l_ua_l * .36, .27, .29), (l_ua_l * .34, .24, .26)], chamfer_ratio=.18)

    fa_l = m.part('ForearmL', arm_l, tuple(p_elb_l))
    orb(fa_l, DARK, tuple(p_elb_l), .142, 10)
    l_fa_l = (p_wrs_l - p_elb_l).length
    e_fx, e_ff, e_fl, e_fo = build_arm_basis(p_elb_l, p_wrs_l, side_s=1)
    fa_l.rod(DARK, tuple(p_elb_l), tuple(p_wrs_l), .102, 10, .092)
    oriented_prism(fa_l, BONE, (p_elb_l + p_wrs_l) * .5, e_fx, e_ff, e_fl,
                   [(-l_fa_l * .36, .27, .29), (l_fa_l * .36, .23, .25)], chamfer_ratio=.18)
    oriented_prism(fa_l, TEAM, (p_elb_l + p_wrs_l) * .5 + e_fo * .125, e_fx, e_ff, e_fl,
                   [(-l_fa_l * .26, .08, .19), (l_fa_l * .26, .07, .16)], chamfer_ratio=.14, level=1)
    oriented_prism(fa_l, SILVER, p_wrs_l - e_fl * .05, e_fx, e_ff, e_fl,
                   [(-.042, .25, .27), (.042, .22, .24)], chamfer_ratio=.16)
    build_sculpted_fist(fa_l, p_wrs_l.x, p_wrs_l.y, p_wrs_l.z, side_s=1)

    h_arr = m.part('HandArrow', fa_l, tuple(p_wrs_l))
    build_plasma_rail_arrow(h_arr, p_wrs_l, dir_fwd=(-.42, -.84, -.34), length=1.58, sc=1.0)

    m.part('StealthCloakOrigin', torso, (0.0, 0.0, 3.20))

    # --- EXACT 90° SIDEWAYS QUIVER-DRAW -> NOCK -> FULL-DRAW -> RELEASE CHOREOGRAPHY ---
    def _animate_sideways_archery(clip, elev_deg=0.0):
        torso.motion(clip, 'rz', [(0.00, 0.0), (.14, 30.0), (.84, 30.0), (1.00, 0.0)])

        r_bow_des = (Euler((0.0, radians(-elev_deg), 0.0), 'XYZ').to_matrix()
                     @ Euler((0.0, 0.0, radians(-90.0)), 'XYZ').to_matrix())
        u_pull = (r_bow_des @ Vector((0.0, 1.0, 0.0))).normalized()
        u_up   = (r_bow_des @ Vector((0.0, 0.0, 1.0))).normalized()

        z_air = .38 if elev_deg > 5.0 else 0.0
        p_bow_wait = Vector((-.84, -.64, 3.38 + z_air * .4))
        p_bow_nock = Vector((-.64, -.58, 3.42 + z_air * .5))
        p_bow_mid  = Vector((-1.10, -.48, 3.46 + z_air * .8))
        p_bow_full = Vector((-1.56, -.40, 3.48 + z_air))

        p_quiv = Vector((.34, .46, 3.96))
        p_arc  = Vector((.38, -.46, 3.68))
        p_nock = p_bow_nock + u_pull * y_str_off + u_up * .06
        p_dmid = Vector((-.34, -.48, 3.52 + z_air * .6))
        p_dfull = p_bow_full + u_pull * (y_str_off + 1.04) + u_up * .06
        p_recoil = p_dfull + Vector((.24, .06, .04))

        d_mid  = max(0.0, (p_dmid - (p_bow_mid + u_pull * y_str_off)).dot(u_pull))
        d_full = 1.04

        pole_r = Vector((-1.26, .28, 3.22))
        pole_l_quiv = Vector((1.38, .28, 4.18))
        pole_l_draw = Vector((1.55, .14, 3.88))

        stations = [
            (0.00, p_wrs_r,    p_wrs_l,  pole_l_draw, 0.0,    True),
            (0.16, p_bow_wait, p_quiv,   pole_l_quiv, 0.0,    False),
            (0.25, p_bow_nock, p_arc,    pole_l_draw, 0.0,    False),
            (0.34, p_bow_nock, p_nock,   pole_l_draw, 0.0,    False),
            (0.49, p_bow_mid,  p_dmid,   pole_l_draw, d_mid,  False),
            (0.64, p_bow_full, p_dfull,  pole_l_draw, d_full, False),
            (0.70, p_bow_full, p_recoil, pole_l_draw, 0.0,    False),
            (0.84, p_bow_full, p_recoil, pole_l_draw, 0.0,    False),
            (1.00, p_wrs_r,    p_wrs_l,  pole_l_draw, 0.0,    True),
        ]

        e0 = Euler((0.0, 0.0, 0.0), 'XYZ')
        pr1, pr2, pbw, pl1, pl2 = e0, e0, e0, e0, e0

        tr_arm_r = {0: [], 1: [], 2: []}
        tr_fa_r  = {0: [], 1: [], 2: []}
        tr_bow   = {0: [], 1: [], 2: []}
        tr_arm_l = {0: [], 1: [], 2: []}
        tr_fa_l  = {0: [], 1: [], 2: []}
        tr_st_t, tr_st_b, tr_ext_t, tr_ext_b = [], [], [], []

        for t, pb, pl, pol_l, d_dr, is_rest in stations:
            if is_rest:
                er1, er2, ebw = e0.copy(), e0.copy(), e0.copy()
                el1, el2 = e0.copy(), e0.copy()
                er1.make_compatible(pr1); er2.make_compatible(pr2); ebw.make_compatible(pbw)
                el1.make_compatible(pl1); el2.make_compatible(pl2)
            else:
                er1, er2, r_far = solve_2bone_arm(sh_r, p_elb_r, p_wrs_r, pb, pole_r, pr1, pr2)
                ebw = (r_far.transposed() @ r_bow_des).to_euler('XYZ')
                ebw.make_compatible(pbw)
                el1, el2, _ = solve_2bone_arm(sh_l, p_elb_l, p_wrs_l, pl, pol_l, pl1, pl2)

            pr1, pr2, pbw, pl1, pl2 = er1, er2, ebw, el1, el2

            for i in (0, 1, 2):
                tr_arm_r[i].append((t, degrees(er1[i])))
                tr_fa_r[i].append((t,  degrees(er2[i])))
                tr_bow[i].append((t,   degrees(ebw[i])))
                tr_arm_l[i].append((t, degrees(el1[i])))
                tr_fa_l[i].append((t,  degrees(el2[i])))

            ang_d = degrees(atan2(d_dr, H_bow))
            ext_d = sqrt(H_bow * H_bow + d_dr * d_dr) - H_bow
            tr_st_t.append((t,  ang_d))
            tr_st_b.append((t, -ang_d))
            tr_ext_t.append((t, -ext_d))
            tr_ext_b.append((t,  ext_d))

        for i, ax in ((0, 'rx'), (1, 'ry'), (2, 'rz')):
            arm_r.motion(clip, ax, tr_arm_r[i])
            fa_r.motion(clip,  ax, tr_fa_r[i])
            bow.motion(clip,   ax, tr_bow[i])
            arm_l.motion(clip, ax, tr_arm_l[i])
            fa_l.motion(clip,  ax, tr_fa_l[i])

        st_top.motion(clip,     'rx', tr_st_t)
        st_bot.motion(clip,     'rx', tr_st_b)
        st_top_ext.motion(clip, 'z',  tr_ext_t)
        st_bot_ext.motion(clip, 'z',  tr_ext_b)

        arrow.motion(clip, 'y', [
            (0.00, 0.0), (0.34, 0.0), (0.49, d_mid), (0.64, d_full),
            (0.76, -2.80), (0.80, 0.0), (1.00, 0.0),
        ])

    _animate_sideways_archery('fire_ground', elev_deg=0.0)
    _animate_sideways_archery('fire_air',    elev_deg=24.0)
    _animate_sideways_archery('skill_1',     elev_deg=0.0)

    waves(arm_r, 'idle_loop', 'rx', 1.6)
    waves(bow,   'idle_loop', 'rx', -1.6)
    waves(arm_l, 'idle_loop', 'rx', -2.0)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 6), (.50, 0), (.75, -6), (1, 0)])
    bow.motion('move_loop',   'rx', [(0, 0), (.25, -6), (.50, 0), (.75, 6), (1, 0)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -18), (.50, 0), (.75, 18), (1, 0)])
    fa_l.motion('move_loop',  'rx', [(0, -14), (.25, -24), (.50, -14), (.75, -8), (1, -14)])

    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -14.0), (.82, -14.0), (1.00, 0.0)])
    bow.motion('skill_2',   'rx', [(0.00, 0.0), (.18,  14.0), (.82,  14.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -42.0), (.82, -42.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'rz', [(0.00, 0.0), (.18, -32.0), (.82, -32.0), (1.00, 0.0)])
    fa_l.motion('skill_2',  'rx', [(0.00, 0.0), (.18, -36.0), (.82, -36.0), (1.00, 0.0)])

    arm_r.motion('fold',   'rx', [(0.00, 0.0), (.76, -12.0), (1.00, -12.0)])
    bow.motion('fold',     'rx', [(0.00, 0.0), (.76,  12.0), (1.00,  12.0)])
    arm_l.motion('fold',   'rx', [(0.00, 0.0), (.76, -34.0), (1.00, -34.0)])
    fa_l.motion('fold',    'rx', [(0.00, 0.0), (.76, -42.0), (1.00, -42.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -12.0), (.76, 0.0), (1.00, 0.0)])
    bow.motion('deploy',   'rx', [(0.00,  12.0), (.76, 0.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -34.0), (.76, 0.0), (1.00, 0.0)])
    fa_l.motion('deploy',  'rx', [(0.00, -42.0), (.76, 0.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Robin Hood Titan Assembly
# ---------------------------------------------------------------------------

def build_robin_hood_titan(lod):
    m = Model('RobinHoodTitan', 106, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.26))

    build_robin_legs(m, pelvis)
    build_robin_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .026)
    waves(pelvis, 'move_loop', 'z', .058, cycles=2)

    # 90° Sideways Shooting Stance: Pelvis drops -0.13m matching exact 17° wide lunge + 24° knee flex!
    for clip in ('fire_ground', 'fire_air', 'skill_1'):
        pelvis.motion(clip, 'rz', [(0.00, 0.0), (.14, 60.0), (.84, 60.0), (1.00, 0.0)])
        pelvis.motion(clip, 'z',  [(0.00, 0.0), (.14, -.13), (.84, -.13), (1.00, 0.0)])

    pelvis.motion('skill_2', 'z',  [(0.00, 0.0), (.18, -.28), (.82, -.28), (1.00, 0.0)])
    pelvis.motion('skill_2', 'rx', [(0.00, 0.0), (.18, 14.0), (.82, 14.0), (1.00, 0.0)])

    pelvis.motion('fold',   'z', [(0.00, 0.0), (.18, -.18), (.72, -1.06), (1.00, -1.06)])
    pelvis.motion('deploy', 'z', [(0.00, -1.06), (.22, -1.00), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    _install_arrow_visibility_hooks()
    run_vehicle_cli(
        default_slug='robin_hood',
        build_fn=build_robin_hood_titan,
        theme=ROBIN_THEME,
        accent_cfg=ROBIN_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )