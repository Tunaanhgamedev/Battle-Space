"""Standalone Historical Titan: 13. Genghis Khan (Thành Cát Tư Hãn) — Steppe Khagan Titan.
Strictly aligned to '13. GENGHIS KHAN (STEPPE KHAGAN TITAN)' hero & 3-view turnaround sheet.
Key Fixes & Upgrades:
  - Clean Sulde Trident Clearance: mounted on the rear backpack spine (0.14, 0.92, 3.38) ->
    (0.48, 1.44, 5.92), towering >0.60m ABOVE and >0.45m CLEAR of the twin 9-tube shoulder
    rocket pods so the trident & 3 continuously fluttering cyan silk ribbons never clip!
  - Zero-Clipping 2-Stage Rotating Forearm Crossbow ('ArmL' -> 'CrossbowMount' -> 'CrossbowPivot'):
      * Rest: 'CrossbowMount' holds the giant 2.32m bow cleanly on the OUTER side (+X) of
        the left vambrace with bowstring outside the forearm armor (100% faithful to 3-view!).
      * Firing ('skill_1' & 'fire_air'): 'CrossbowMount' rotates -90° around the forearm collar
        to elevate the crossbow ON TOP of the extended forearm (+0.20m clear air gap above the
        vambrace!), while 'CrossbowPivot' flips 90° HORIZONTAL perpendicular to the arm — ZERO
        arm/wrist clipping through the bow or drawn cyan V-bowstring!
  - Fire-Only Plasma Arrows ('SteppeFanBolts'): automatically keyed to scale (0,0,0) at rest,
    idle, move, melee, skill_2 & transform, popping into full scale (1,1,1) ONLY during the
    active draw-and-release window of 'skill_1' (Steppe Volley) and 'fire_air'!
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.82m helm spike, ~5.92m Sulde trident).
"""
from pathlib import Path
from math import cos, sin, atan2, sqrt, pi, radians, degrees
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import unit_core
from unit_core import *

# Steppe Khagan palette: ceramic steel-white, steppe cobalt blue, antique bronze-gold & cyan
KHAN_THEME = {
    'ink': (.010, .015, .026),
    'dark': (.048, .064, .098),
    'steel': (.20, .26, .35),
    'silver': (.80, .66, .38),   # Antique Mongol bronze-gold for Sulde disc, lamellar trim & guard
    'bone': (.88, .90, .94),
    'team': (.09, .33, .80),
    'lamp': (.18, .95, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for Great Saber, Sulde Silk & Crossbow!
KHAN_PLASMA = {
    'name': 'BS_KhanPlasma',
    'color': (.22, .94, 1.0),
    'metal': .06,
    'rough': .08,
    'alpha': .54,
    'emission': 3.6,
}
REF_IMAGE = 'Gemini_Generated_Image_96f94924ab494827 (2).png'

# Dedicated Titan skill clips matching khan_steppe_volley & khan_khagan_barrage
EXTRA_CLIPS = {
    'skill_1': (236, 44),   # Crossbow swings atop arm & rotates 90° horizontal -> fires 5-arrow fan!
    'skill_2': (288, 48),   # Twin 9-tube pods launch 18 rockets + high-speed charging sprint!
}


# ---------------------------------------------------------------------------
# Fire-Only Arrow Visibility Keyframer (Blender 5.0 + glTF 2.0 Safe)
# ---------------------------------------------------------------------------

def _apply_bolt_scale_keys(*_args, **_kwargs):
    """Hide 'SteppeFanBolts' (scale 0) everywhere except the active draw/shot window."""
    try:
        import bpy
    except Exception:
        return
    objs = [o for o in bpy.data.objects if 'SteppeFanBolts' in o.name]
    if not objs:
        return

    all_clips = dict(getattr(unit_core, 'CLIPS', {
        'idle_loop': (1, 48), 'move_loop': (61, 24),
        'fire_ground': (97, 12), 'fire_air': (115, 12),
        'deploy': (140, 36), 'fold': (190, 36),
    }))
    all_clips.update(EXTRA_CLIPS)

    def _key_s(obj, frame, val):
        obj.scale = (val, val, val)
        obj.keyframe_insert(data_path='scale', frame=frame)

    for obj in objs:
        if obj.get('_khan_bolts_scaled'):
            continue
        obj['_khan_bolts_scaled'] = 1
        obj.scale = (0.0, 0.0, 0.0)
        ad = obj.animation_data
        if ad is None:
            continue

        # Case A: Per-clip NLA strips / Actions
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
                    dur = max(1, s1 - s0)
                    cname = (st.name or act.name).lower()
                    if 'skill_1' in cname or 'fire_air' in cname:
                        f_on = s0 + max(1, int(round(dur * .24)))
                        f_off = s0 + min(dur - 1, int(round(dur * .67)))
                        _key_s(obj, s0, 0.0)
                        _key_s(obj, max(s0, f_on - 1), 0.0)
                        _key_s(obj, f_on, 1.0)
                        _key_s(obj, f_off, 1.0)
                        _key_s(obj, min(s1, f_off + 1), 0.0)
                        _key_s(obj, s1, 0.0)
                    else:
                        _key_s(obj, s0, 0.0)
                        _key_s(obj, s1, 0.0)
            ad.action = prev_act
        # Case B: Single timeline Action (standard unit_core.py pipeline)
        elif ad.action is not None:
            _key_s(obj, 0, 0.0)
            for cname, (f0, dur) in all_clips.items():
                f1 = f0 + dur
                if cname in ('skill_1', 'fire_air'):
                    f_on = f0 + max(1, int(round(dur * .24)))
                    f_off = f0 + min(dur - 1, int(round(dur * .67)))
                    _key_s(obj, f0, 0.0)
                    _key_s(obj, max(f0, f_on - 1), 0.0)
                    _key_s(obj, f_on, 1.0)
                    _key_s(obj, f_off, 1.0)
                    _key_s(obj, min(f1, f_off + 1), 0.0)
                    _key_s(obj, f1, 0.0)
                else:
                    _key_s(obj, f0, 0.0)
                    _key_s(obj, f1, 0.0)
        obj.scale = (0.0, 0.0, 0.0)


def _install_bolt_visibility_hooks():
    """Hook Blender save_pre + unit_core build/export functions so arrows hide in .blend & .glb."""
    try:
        import bpy
        if _apply_bolt_scale_keys not in bpy.app.handlers.save_pre:
            bpy.app.handlers.save_pre.append(_apply_bolt_scale_keys)
    except Exception:
        pass

    # Wrap Model.build if available
    if hasattr(Model, 'build') and not getattr(Model.build, '_khan_wrapped', False):
        _orig_build = Model.build
        def _wrapped_build(self, *a, **kw):
            res = _orig_build(self, *a, **kw)
            _apply_bolt_scale_keys()
            return res
        _wrapped_build._khan_wrapped = True
        Model.build = _wrapped_build

    # Wrap unit_core export/bake helpers so .glb ALWAYS receives scale (0->1->0) keyframes
    for attr in list(vars(unit_core).keys()):
        low = attr.lower()
        if any(k in low for k in ('export', 'write_glb', 'save_glb', 'bake', 'animate')):
            fn = getattr(unit_core, attr, None)
            if callable(fn) and not isinstance(fn, type) and not getattr(fn, '_khan_wrapped', False):
                def _make_wrap(f, is_pre):
                    def _w(*a, **kw):
                        if is_pre:
                            _apply_bolt_scale_keys()
                        res = f(*a, **kw)
                        if not is_pre:
                            _apply_bolt_scale_keys()
                        return res
                    _w._khan_wrapped = True
                    return _w
                setattr(unit_core, attr, _make_wrap(fn, is_pre=('export' in low or 'glb' in low)))


# ---------------------------------------------------------------------------
# Reusable Sulde Trident (3 Silk Ribbons), Mongol Great Saber & 9-Tube Pods
# ---------------------------------------------------------------------------

def ribbon_phase_wave(part, clip, amp_deg, phase_deg, cycles=1, axis='rz'):
    """Apply a seamless periodic phase-shifted traveling wave along a hinged silk segment."""
    n = 16
    pts = []
    for k in range(n + 1):
        t = k / n
        ang = amp_deg * sin(2.0 * pi * cycles * t + radians(phase_deg))
        pts.append((t, ang))
    part.motion(clip, axis, pts)


def _silk_strip(part, mat, pa, pb, h0, h1, up_hint, sc=1.0, ov=.014):
    """Build one strictly right-handed flowing silk ribbon segment between pa and pb."""
    v = pb - pa
    l = v.length
    e_seg = v.normalized()
    uh = Vector(up_hint)
    e_up = (uh - uh.dot(e_seg) * e_seg)
    if e_up.length < 1e-4:
        e_up = Vector((0.0, 0.0, 1.0)).cross(e_seg)
    e_up = e_up.normalized()
    e_n = e_up.cross(e_seg).normalized()
    oriented_prism(
        part, mat, (pa + pb) * .5, e_n, e_up, e_seg,
        [(-l * .50 - ov * sc, .016 * sc, h0), (l * .50 + ov * sc, .012 * sc, h1)],
        chamfer_ratio=.10,
    )


def build_sulde_trident_banner(m, parent, p_base, p_tip, side_s=1, sc=1.0, prefix=''):
    """Build Genghis Khan's Iconic Mongol Sulde Trident Banner with 3 Flowing Cyan Silk Ribbons.
    Returns (pole_part, silk_chains) where silk_chains is a list of 3 tuples (s1, s2, s3).
    """
    p_b = Vector(p_base)
    p_t = Vector(p_tip)
    e3 = (p_t - p_b).normalized()
    raw_bl = Vector((side_s * .85, -.52, 0.0))
    e_bl = (raw_bl - raw_bl.dot(e3) * e3).normalized()
    e_flat = e_bl.cross(e3).normalized()

    pole = m.part(f'{prefix}SuldePole', parent, tuple(p_b))

    # 1. Heavy Pole Shaft, Gilded Base Mount & Studded Antique-Gold Sulde Ring Disc
    p_ring = p_t - e3 * (.68 * sc)
    pole.rod(DARK, tuple(p_b), tuple(p_ring + e3 * (.08 * sc)), .046 * sc, 10, .042 * sc)
    pole.rod(SILVER, tuple(p_b), tuple(p_b + e3 * (.20 * sc)), .070 * sc, 8, .056 * sc, level=1)
    pole.rod(DARK, tuple(p_ring - e3 * (.05 * sc)), tuple(p_ring + e3 * (.05 * sc)),
             .225 * sc, 14, .225 * sc)
    pole.rod(SILVER, tuple(p_ring - e3 * (.038 * sc)), tuple(p_ring + e3 * (.038 * sc)),
             .248 * sc, 14, .240 * sc)
    pole.rod(SILVER, tuple(p_ring - e3 * (.11 * sc)), tuple(p_ring + e3 * (.12 * sc)),
             .092 * sc, 10, .082 * sc, level=1)

    for k in range(6):
        ang = k * (2 * pi / 6)
        u_r = e_bl * cos(ang) + e_flat * sin(ang)
        ps = p_ring + u_r * (.23 * sc)
        orb(pole, SILVER, tuple(ps), .028 * sc, 6, level=1)
        if k % 2 == 0:
            pt0 = p_ring - e3 * (.04 * sc) + u_r * (.17 * sc)
            pt1 = pt0 - e3 * (.26 * sc) + u_r * (.04 * sc)
            pole.rod(SILVER, tuple(pt0), tuple(pt0 - e3 * (.05 * sc)), .034 * sc, 6, .028 * sc, level=1)
            pole.rod(ACCENT, tuple(pt0 - e3 * (.04 * sc)), tuple(pt1), .038 * sc, 6, .012 * sc)
            pole.rod(LAMP, tuple(pt0 - e3 * (.05 * sc)), tuple(pt1), .016 * sc, 5, .006 * sc, level=0)

    # 2. Razor-Sharp 3-Pronged Cyan Plasma & Steel Trident Head
    p_tr0 = p_ring + e3 * (.10 * sc)
    l_c = (p_t - p_tr0).length
    oriented_prism(pole, STEEL, p_tr0 + e3 * (.10 * sc), e_flat, e_bl, e3,
                   [(-.09 * sc, .082 * sc, .16 * sc), (.09 * sc, .062 * sc, .12 * sc)],
                   chamfer_ratio=.16)
    oriented_prism(pole, ACCENT, (p_tr0 + p_t) * .5 + e3 * (.04 * sc), e_flat, e_bl, e3,
                   [(-l_c * .44, .036 * sc, .15 * sc), (l_c * .48, .008 * sc, .010 * sc)],
                   chamfer_ratio=.14)
    pole.rod(LAMP, tuple(p_tr0 + e3 * (.08 * sc)), tuple(p_t), .018 * sc, 6, .005 * sc, level=0)

    for st in (-1, 1):
        q0 = p_tr0 + e3 * (.04 * sc) + e_bl * (st * .06 * sc)
        q1 = p_tr0 + e3 * (.14 * sc) + e_bl * (st * .24 * sc)
        q2 = p_tr0 + e3 * (.34 * sc) + e_bl * (st * .26 * sc)
        q3 = p_tr0 + e3 * (.48 * sc) + e_bl * (st * .17 * sc)
        for qa, qb, ra, rb in ((q0, q1, .042, .038), (q1, q2, .040, .030), (q2, q3, .030, .008)):
            pole.rod(ACCENT, tuple(qa), tuple(qb), ra * sc, 6, rb * sc)
            pole.rod(LAMP, tuple(qa), tuple(qb), ra * .46 * sc, 5, rb * .46 * sc, level=0)
        pole.rod(SILVER, tuple(q1), tuple(q1 + e_bl * (st * .09 * sc) - e3 * (.05 * sc)),
                 .024 * sc, 5, .007 * sc, level=1)

    # 3. Three Flowing Cyan Silk Ribbon Streamers streaming cleanly in open air behind backpack
    e_wind = Vector((side_s * .76, .62, -.16)).normalized()
    e_side = Vector((0.0, 0.0, 1.0)).cross(e_wind).normalized()
    e_z = Vector((0.0, 0.0, 1.0))

    silk_specs = [
        ('A',  18.0, 1.18, -.08,  .06, .115),
        ('B', -12.0, 1.02, -.22, -.05, .105),
        ('C', -46.0,  .88, -.38,  .04, .095),
    ]
    silk_chains = []
    for s_tag, a_deg, l_sc, dz_s, lat_s, rw in silk_specs:
        ar = radians(a_deg)
        p_att = p_ring - e3 * (.03 * sc) + (e_wind * cos(ar) + e_side * sin(ar)) * (.20 * sc)
        r0 = p_att
        r1 = r0 + e_wind * (.34 * l_sc * sc) + e_side * ((.09 + lat_s) * sc) + e_z * ((.04 + dz_s * .25) * sc)
        r2 = r0 + e_wind * (.70 * l_sc * sc) + e_side * ((-.08 + lat_s) * sc) + e_z * ((dz_s * .65) * sc)
        r3 = r0 + e_wind * (1.08 * l_sc * sc) + e_side * ((.08 + lat_s) * sc) + e_z * ((dz_s * 1.12) * sc)

        s1 = m.part(f'{prefix}SuldeSilk{s_tag}1', pole, tuple(r0))
        _silk_strip(s1, ACCENT, r0, r1, rw * sc, rw * .92 * sc, e_z, sc)
        s1.rod(LAMP, tuple(r0), tuple(r1), .012 * sc, 5, .011 * sc, level=1)

        s2 = m.part(f'{prefix}SuldeSilk{s_tag}2', s1, tuple(r1))
        _silk_strip(s2, ACCENT, r1, r2, rw * .92 * sc, rw * .72 * sc, e_z, sc)
        s2.rod(LAMP, tuple(r1), tuple(r2), .011 * sc, 5, .009 * sc, level=1)

        s3 = m.part(f'{prefix}SuldeSilk{s_tag}3', s2, tuple(r2))
        _silk_strip(s3, ACCENT, r2, r3, rw * .72 * sc, .014 * sc, e_z, sc, ov=.010)
        s3.rod(LAMP, tuple(r2), tuple(r3), .009 * sc, 4, .004 * sc, level=0)

        silk_chains.append((s1, s2, s3))

    return pole, silk_chains


def animate_sulde_silks(silk_chains, extra_clips=None):
    """Apply continuous phase-shifted steppe-wind flutter to all 3 Sulde silk ribbons."""
    wave_specs = [
        ('idle_loop',   1,  8.0, 14.0, 20.0),
        ('move_loop',   2, 13.0, 21.0, 29.0),
        ('fire_ground', 1, 12.0, 19.0, 26.0),
        ('fire_air',    1, 12.0, 19.0, 26.0),
        ('fold',        1,  7.0, 11.0, 16.0),
        ('deploy',      1, 10.0, 16.0, 22.0),
    ]
    if extra_clips:
        wave_specs.extend(extra_clips)

    for idx_s, (s1, s2, s3) in enumerate(silk_chains):
        ph = idx_s * 55.0
        for clip, cyc, a1, a2, a3 in wave_specs:
            ribbon_phase_wave(s1, clip, a1,    0.0 + ph, cycles=cyc, axis='rz')
            ribbon_phase_wave(s2, clip, a2,  -85.0 + ph, cycles=cyc, axis='rz')
            ribbon_phase_wave(s3, clip, a3, -170.0 + ph, cycles=cyc, axis='rz')
            ribbon_phase_wave(s2, clip, a2 * .35, -45.0 + ph, cycles=cyc, axis='ry')
            ribbon_phase_wave(s3, clip, a3 * .45, -130.0 + ph, cycles=cyc, axis='ry')


def build_mongol_great_saber(part, p_grip, e_bl, sc=1.0, with_hand=True):
    """Build Genghis Khan's Terrifying Curved Heavy Mongol Great Saber / Đại Đao."""
    e3 = e_bl.normalized()
    raw_flat = Vector((-1.0, 0.0, 0.0)) if abs(e3.x) < .85 else Vector((0.0, 1.0, 0.0))
    e_flat = (raw_flat - raw_flat.dot(e3) * e3).normalized()
    e_edge = e3.cross(e_flat).normalized()
    if e_edge.y > 0.0:
        e_edge = -e_edge
        e_flat = -e_flat

    if with_hand:
        oriented_prism(part, DARK, p_grip - e_flat * (.016 * sc), e_flat, e_edge, e3,
                       [(-.086 * sc, .136 * sc, .148 * sc), (.086 * sc, .136 * sc, .148 * sc)],
                       chamfer_ratio=.22)
        oriented_prism(part, BONE, p_grip - e_flat * (.058 * sc), e_flat, e_edge, e3,
                       [(-.076 * sc, .058 * sc, .132 * sc), (.076 * sc, .058 * sc, .132 * sc)],
                       chamfer_ratio=.20)
        for k in range(4):
            sf = (-.058 + k * .038) * sc
            oriented_prism(part, DARK, p_grip + e3 * sf + e_flat * (.056 * sc), e_flat, e_edge, e3,
                           [(-.016 * sc, .048 * sc, .136 * sc), (.016 * sc, .048 * sc, .136 * sc)],
                           chamfer_ratio=.18)
        oriented_prism(part, BONE, p_grip + e3 * (.066 * sc) + e_edge * (.062 * sc), e_flat, e_edge, e3,
                       [(-.046 * sc, .052 * sc, .048 * sc), (.046 * sc, .044 * sc, .040 * sc)],
                       chamfer_ratio=.18)

    p_pom = p_grip - e3 * (.44 * sc) - e_edge * (.04 * sc)
    p_xg  = p_grip + e3 * (.16 * sc)
    part.rod(DARK, tuple(p_pom), tuple(p_xg), .042 * sc, 10, .044 * sc)
    for k in range(5):
        pr = p_grip - e3 * ((.08 + k * .072) * sc)
        part.rod(STEEL, tuple(pr - e3 * (.018 * sc)), tuple(pr + e3 * (.018 * sc)),
                 .050 * sc, 8, .050 * sc, level=1)
    part.rod(SILVER, tuple(p_pom - e3 * (.06 * sc)), tuple(p_pom + e3 * (.04 * sc)),
             .068 * sc, 10, .054 * sc)
    oriented_prism(part, SILVER, p_xg + e_edge * (.02 * sc), e_flat, e_edge, e3,
                   [(-.048 * sc, .115 * sc, .44 * sc), (.048 * sc, .105 * sc, .40 * sc)],
                   chamfer_ratio=.18)
    part.rod(SILVER, tuple(p_xg + e_edge * (.18 * sc)),
             tuple(p_xg + e_edge * (.27 * sc) + e3 * (.06 * sc)), .034 * sc, 6, .016 * sc, level=1)
    part.rod(SILVER, tuple(p_xg - e_edge * (.16 * sc)),
             tuple(p_xg - e_edge * (.22 * sc) - e3 * (.04 * sc)), .032 * sc, 6, .016 * sc, level=1)

    p_ric = p_xg + e3 * (.20 * sc)
    oriented_prism(part, STEEL, p_ric, e_flat, e_edge, e3,
                   [(-.17 * sc, .084 * sc, .19 * sc), (.17 * sc, .062 * sc, .16 * sc)],
                   chamfer_ratio=.16)
    oriented_prism(part, LAMP, p_xg + e3 * (.18 * sc) + e_edge * (.02 * sc), e_flat, e_edge, e3,
                   [(-.09 * sc, .092 * sc, .058 * sc), (.09 * sc, .086 * sc, .050 * sc)],
                   chamfer_ratio=.14)

    blade_profile = [
        (.18,  .00, .095, .175),
        (.52, -.02, .085, .185),
        (.88, -.01, .078, .205),
        (1.24, .06, .072, .255),
        (1.56, .19, .058, .280),
        (1.82, .36, .026, .150),
        (1.98, .50, .006, .012),
    ]
    spine_pts, cut_pts = [], []
    for s3, c_e, w_sp, w_tot in blade_profile:
        p_sp = p_xg + e3 * (s3 * sc) + e_edge * ((c_e - w_tot * .42) * sc)
        p_ct = p_xg + e3 * (s3 * sc) + e_edge * ((c_e + w_tot * .58) * sc)
        spine_pts.append((p_sp, w_sp))
        cut_pts.append((p_ct, w_tot))

    for k in range(len(blade_profile) - 1):
        ps0, wsp0 = spine_pts[k]
        ps1, wsp1 = spine_pts[k + 1]
        pc0, wtot0 = cut_pts[k]
        pc1, wtot1 = cut_pts[k + 1]
        pm0 = (ps0 + pc0) * .5
        pm1 = (ps1 + pc1) * .5
        v_s = pm1 - pm0
        l_s = v_s.length
        e_seg = v_s.normalized()
        e_w = e_seg.cross(e_flat).normalized()

        th0 = (.036 if k < 4 else .024) * sc
        th1 = (.030 if k < 4 else .008) * sc
        oriented_prism(part, ACCENT, (pm0 + pm1) * .5, e_flat, e_w, e_seg,
                       [(-l_s * .50 - .014 * sc, th0, wtot0 * sc),
                        ( l_s * .50 + .010 * sc, th1, wtot1 * sc)],
                       chamfer_ratio=.12)

        if k < 5:
            p_sp_m0 = ps0.lerp(pc0, .24)
            p_sp_m1 = ps1.lerp(pc1, .24)
            v_sp = p_sp_m1 - p_sp_m0
            l_sp = v_sp.length
            e_sp3 = v_sp.normalized()
            e_spw = e_sp3.cross(e_flat).normalized()
            oriented_prism(part, STEEL if k < 4 else BONE, (p_sp_m0 + p_sp_m1) * .5,
                           e_flat, e_spw, e_sp3,
                           [(-l_sp * .50 - .012 * sc, .054 * sc, wsp0 * sc),
                            ( l_sp * .50 + .010 * sc, .042 * sc, wsp1 * sc)],
                           chamfer_ratio=.16)
        else:
            part.rod(LAMP, tuple(ps0), tuple(ps1), .012 * sc, 5, .006 * sc, level=0)

        part.rod(LAMP, tuple(pc0), tuple(pc1), .015 * sc, 5, (.014 if k < 5 else .005) * sc, level=0)

    return cut_pts[-1][0]


def build_9tube_rocket_pod(m, parent, name, px, py, pz, side_s=1, sc=.90):
    """Build one sleek articulated 9-tube (3x3) Mongol Khagan Rocket Pod (2 pods = 18 rockets)."""
    pod = m.part(name, parent, (px, py, pz))
    slab(pod, DARK, (px, py + .08 * sc, pz + .14 * sc), (.52 * sc, .76 * sc, .48 * sc),
         rot=(-16, 0, 0), chamfer=.06 * sc)
    slab(pod, STEEL, (px, py + .10 * sc, pz + .16 * sc), (.56 * sc, .60 * sc, .42 * sc),
         rot=(-16, 0, 0), chamfer=.05 * sc, level=1)
    slab(pod, SILVER, (px, py + .10 * sc, pz + .38 * sc), (.46 * sc, .52 * sc, .05 * sc),
         rot=(-16, 0, 0), chamfer=.015 * sc, level=1)
    for dx_t in (-.13, 0.0, .13):
        for dz_t in (-.11, 0.0, .11):
            p_t0 = Vector((px + dx_t * sc, py - .19 * sc, pz + (.14 + dz_t) * sc))
            p_t1 = p_t0 + Vector((0.0, -.16 * sc, .045 * sc))
            pod.rod(DARK, tuple(p_t0), tuple(p_t1), .054 * sc, 8, .050 * sc, level=1)
            pod.rod(LAMP, tuple(p_t0.lerp(p_t1, .55)), tuple(p_t1 + Vector((0, -.02 * sc, .005 * sc))),
                    .032 * sc, 6, .024 * sc, level=0)
    m.part(f'{name}Muzzle', pod, (px, py - .39 * sc, pz + .20 * sc))
    return pod


def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for downward arm segments."""
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_khan_arm_segments(arm, p_sh, p_elb, p_wrs, side_s):
    """Build Heavy 4-Tier Mongol Lamellar Pauldron & Armored Khagan Arm."""
    orb(arm, DARK, tuple(p_sh), .22, 10)
    arm.rod(STEEL, (p_sh.x, p_sh.y - .18, p_sh.z), (p_sh.x, p_sh.y + .18, p_sh.z), .17, 10, .17, level=1)

    arm.rod(DARK, (side_s * .96, -.36, 3.52), (side_s * .96, -.46, 3.52), .17, 12, .15)
    arm.rod(SILVER, (side_s * .96, -.40, 3.52), (side_s * .96, -.48, 3.52), .11, 10, .10, level=1)

    tier_specs = [
        (1.06, 3.84, .58, .78, .16, 20, BONE),
        (1.20, 3.70, .62, .82, .15, 28, BONE),
        (1.32, 3.54, .62, .82, .14, 36, BONE),
        (1.40, 3.38, .58, .78, .13, 44, TEAM),
    ]
    for ox, oz, tw, td, th, tilt_y, mat_t in tier_specs:
        slab(arm, mat_t, (side_s * ox, 0.0, oz), (tw, td, th),
             rot=(0, -side_s * tilt_y, 0), chamfer=.06)
        slab(arm, SILVER, (side_s * (ox + .05), 0.0, oz - .045), (tw * .96, td * .98, .036),
             rot=(0, -side_s * tilt_y, 0), chamfer=.012, level=1)

    l_ua = (p_elb - p_sh).length
    e_ux, e_ufwd, e_ua, e_uout = build_arm_basis(p_sh, p_elb, side_s)
    arm.rod(DARK, tuple(p_sh), tuple(p_elb), .13, 10, .12)
    p_ua_mid = (p_sh + p_elb) * .5
    oriented_prism(arm, BONE, p_ua_mid + e_uout * .02, e_ux, e_ufwd, e_ua,
                   [(-l_ua * .36, .34, .36), (l_ua * .34, .30, .32)], chamfer_ratio=.18)

    arm.rod(DARK, (p_elb.x - .17, p_elb.y, p_elb.z), (p_elb.x + .17, p_elb.y, p_elb.z), .165, 12, .165)
    arm.rod(SILVER, (p_elb.x - .20, p_elb.y, p_elb.z), (p_elb.x + .20, p_elb.y, p_elb.z), .088, 10, .088, level=1)

    l_fa = (p_wrs - p_elb).length
    e_fx, e_ffwd, e_fa, e_fout = build_arm_basis(p_elb, p_wrs, side_s)
    arm.rod(DARK, tuple(p_elb), tuple(p_wrs), .12, 10, .105)
    p_fa_mid = (p_elb + p_wrs) * .5
    oriented_prism(arm, BONE, p_fa_mid, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .38, .35, .37), (l_fa * .38, .29, .31)], chamfer_ratio=.18)
    oriented_prism(arm, SILVER, p_fa_mid + e_fout * .17, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .30, .08, .22), (l_fa * .30, .07, .18)], chamfer_ratio=.14, level=1)
    oriented_prism(arm, DARK, p_wrs - e_fa * .05, e_fx, e_ffwd, e_fa,
                   [(-.045, .31, .33), (.045, .27, .29)], chamfer_ratio=.16)
    return e_fx, e_ffwd, e_fa, e_fout


# ---------------------------------------------------------------------------
# 1. Fierce Mongol Conical Spiked Khagan Helmet
# ---------------------------------------------------------------------------

def build_khagan_helmet(m, torso):
    """Build Genghis Khan's Iconic Conical Spiked Mongol War Helmet with Lamellar Aventail."""
    head = m.part('Head', torso, (0.0, 0.0, 3.86))
    head.rod(DARK, (0.0, .01, 3.74), (0.0, .01, 4.00), .20, 10, .18)

    slab(head, INK, (0.0, -.06, 4.10), (.36, .36, .32), chamfer=.08)
    slab(head, BONE, (0.0, -.19, 3.98), (.26, .20, .20), rot=(12, 0, 0),
         chamfer=.05, taper=(.56, .74))
    slab(head, DARK, (0.0, -.26, 3.96), (.055, .07, .14), rot=(12, 0, 0), level=1)

    for s in (-1, 1):
        p_e0 = Vector((s * .026, -.245, 4.115))
        p_e1 = Vector((s * .175, -.192, 4.165))
        v_e = p_e1 - p_e0
        e_e3 = v_e.normalized()
        e_e1 = Vector((0.0, -1.0, 0.0))
        e_e2 = e_e3.cross(e_e1).normalized()
        if e_e2.z < 0:
            e_e2 = -e_e2
            e_e1 = -e_e1
        oriented_prism(head, LAMP, (p_e0 + p_e1) * .5, e_e1, e_e2, e_e3,
                       [(-v_e.length * .50, .044, .042), (v_e.length * .50, .030, .012)],
                       chamfer_ratio=.14)
        slab(head, BONE, (s * .135, -.15, 4.03), (.14, .20, .19),
             rot=(12, -s * 12, -s * 26), chamfer=.04, taper=(.72, .80))

    head.rod(STEEL, (0.0, .02, 4.18), (0.0, .02, 4.34), .275, 16, .245)
    head.rod(BONE,  (0.0, .02, 4.20), (0.0, .02, 4.36), .262, 16, .232)
    head.rod(BONE,  (0.0, .02, 4.34), (0.0, .02, 4.52), .232, 16, .095)
    for k in range(4):
        ang = k * (pi / 2)
        head.rod(STEEL, (.25 * cos(ang), .02 + .25 * sin(ang), 4.20),
                 (.08 * cos(ang), .02 + .08 * sin(ang), 4.52), .024, 6, .018, level=1)
    head.rod(SILVER, (0.0, .02, 4.48), (0.0, .02, 4.58), .088, 10, .054)
    head.rod(STEEL,  (0.0, .02, 4.56), (0.0, .02, 4.84), .046, 8, .009)
    slab(head, STEEL, (0.0, -.16, 4.18), (.42, .22, .085), rot=(-12, 0, 0), chamfer=.03)
    slab(head, BONE,  (0.0, -.26, 4.20), (.11, .07, .14), rot=(-14, 0, 0),
         chamfer=.025, taper=(.46, .72))
    orb(head, SILVER, (0.0, -.285, 4.21), .030, 8, level=1)

    for s in (-1, 1):
        for j, (zf, xf) in enumerate(((4.12, .225), (4.00, .250), (3.88, .270))):
            slab(head, BONE if j < 2 else STEEL, (s * xf, -.01, zf), (.09, .28, .105),
                 rot=(0, -s * 20, -s * 8), chamfer=.025, level=1 if j == 1 else 2)
            slab(head, SILVER, (s * (xf + .022), -.01, zf - .036), (.078, .28, .026),
                 rot=(0, -s * 20, -s * 8), chamfer=.008, level=1)
    for k, (zn, yn, wn) in enumerate(((4.12, .22, .44), (3.99, .26, .49), (3.86, .30, .54))):
        slab(head, BONE if k < 2 else STEEL, (0.0, yn, zn), (wn, .14, .12),
             rot=(20, 0, 0), chamfer=.045, level=1 if k == 1 else 2)
        slab(head, SILVER, (0.0, yn + .03, zn - .042), (wn * .98, .08, .028),
             rot=(20, 0, 0), chamfer=.01, level=1)

    waves(head, 'idle_loop', 'rz', 5.0)
    head.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -12.0), (.82, -12.0), (1.00, 0.0)])
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Mongol Lamellar Tassets, Split Steppe War-Coat & Athletic Legs
# ---------------------------------------------------------------------------

def build_khan_legs(m, pelvis):
    """Build Mongol gilded lamellar hip armor, blue steppe coat tails & powerful legs."""
    slab(pelvis, DARK, (0.0, 0.0, 2.26), (.96, .68, .42), chamfer=.10)
    slab(pelvis, BONE, (0.0, -.26, 2.24), (.46, .34, .44), chamfer=.09, taper=(.74, .82))
    pelvis.rod(DARK, (0.0, -.36, 2.34), (0.0, -.46, 2.34), .15, 14, .14)
    pelvis.rod(SILVER, (0.0, -.40, 2.34), (0.0, -.48, 2.34), .12, 14, .11, level=1)

    apron = m.part('FrontApron', pelvis, (0.0, -.32, 2.18))
    slab(apron, TEAM, (0.0, -.34, 1.66), (.38, .065, .86), rot=(-8, 0, 0),
         chamfer=.03, taper=(.68, .86))
    for k, (za, wa) in enumerate(((2.02, .44), (1.84, .42), (1.68, .40))):
        slab(apron, BONE, (0.0, -.37 - k * .016, za), (wa, .085, .17), rot=(-8, 0, 0), chamfer=.03)
        slab(apron, SILVER, (0.0, -.40 - k * .016, za - .062), (wa * .98, .055, .034),
             rot=(-8, 0, 0), chamfer=.01, level=1)
    waves(apron, 'move_loop', 'rx', -10.0, cycles=2)
    apron.motion('fold', 'rx', [(0.00, 0.0), (.72, -26.0), (1.00, -26.0)])
    apron.motion('deploy', 'rx', [(0.00, -26.0), (.72, 0.0), (1.00, 0.0)])

    for s, tag in ((-1, 'L'), (1, 'R')):
        tas = m.part('SideTasset' + tag, pelvis, (s * .54, -.04, 2.22))
        for k, (zt, ox, td) in enumerate(((2.06, .60, .62), (1.88, .66, .64), (1.70, .72, .66))):
            slab(tas, BONE, (s * ox, -.04, zt), (.14, td, .18), rot=(0, -s * 22, 0), chamfer=.035)
            slab(tas, SILVER, (s * (ox + .04), -.04, zt - .065), (.10, td * .98, .034),
                 rot=(0, -s * 22, 0), chamfer=.01, level=1)
        waves(tas, 'move_loop', 'rx', 6.0, cycles=2)

        # Clean rear split Steppe War-Coat shifted slightly back (+0.06m) so tassets never clip!
        coat = m.part('SteppeCoat' + tag, pelvis, (s * .38, .34, 2.16))
        slab(coat, TEAM, (s * .52, .50, 1.44), (.68, .075, 1.44),
             rot=(16, -s * 12, -s * 14), chamfer=.035, taper=(1.24, .88))
        slab(coat, SILVER, (s * .60, .60, .78), (.84, .085, .09),
             rot=(16, -s * 12, -s * 14), chamfer=.02, level=1)
        waves(coat, 'idle_loop', 'rx', 2.4)
        waves(coat, 'move_loop', 'rx', 10.0, cycles=2)
        coat.motion('skill_2', 'rx', [(0.00, 0.0), (.18, 22.0), (.82, 24.0), (1.00, 0.0)])
        coat.motion('fold', 'rx', [(0.00, 0.0), (.72, 24.0), (1.00, 24.0)])
        coat.motion('deploy', 'rx', [(0.00, 24.0), (.72, 0.0), (1.00, 0.0)])

    for s, label, phase in ((-1, 'L', 0.0), (1, 'R', .5)):
        hx, kx, fx = s * .50, s * .58, s * .66

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.16))
        hip.rod(DARK, (hx, 0.0, 2.16), (kx, -.04, 1.24), .23, 10, .21)
        p_th = Vector(((hx + kx) * .5, -.02, 1.70))
        slab(hip, BONE, (p_th.x + s * .02, -.04, 1.72), (.52, .60, .90),
             rot=(2, -s * 5, 0), chamfer=.13, taper=(.84, .88))
        slab(hip, SILVER, (p_th.x + s * .24, -.02, 1.70), (.12, .36, .50),
             rot=(2, -s * 5, 0), chamfer=.03, level=1)

        knee = m.part('Knee' + label, hip, (kx, -.04, 1.24))
        knee.rod(DARK, (kx - .22, -.02, 1.24), (kx + .22, -.02, 1.24), .22, 10, .22)
        slab(knee, BONE, (kx, -.30, 1.26), (.42, .26, .48), chamfer=.08, taper=(.74, .84))
        slab(knee, SILVER, (kx, -.36, 1.10), (.32, .12, .14), chamfer=.03, level=1)

        knee.rod(DARK, (kx, 0.0, 1.20), (fx, .02, .24), .22, 10, .19)
        p_sh = Vector(((kx + fx) * .5, -.01, .72))
        slab(knee, BONE, (p_sh.x + s * .02, -.02, .72), (.50, .58, .90),
             rot=(-2, -s * 4, 0), chamfer=.12, taper=(.82, .86))
        slab(knee, STEEL, (p_sh.x + s * .22, .06, .66), (.16, .38, .50), chamfer=.04, level=1)
        slab(knee, BONE, (fx, -.02, .34), (.56, .58, .22), chamfer=.07, taper=(1.06, 1.06), level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .24))
        f_yaw = -s * 10.0
        slab(foot, BONE, (fx, -.06, .18), (.50, .64, .24), rot=(0, 0, f_yaw), chamfer=.07)
        slab(foot, STEEL, (fx, -.34, .14), (.42, .34, .16), rot=(0, 0, f_yaw), chamfer=.05, taper=(.76, .84))
        slab(foot, DARK, (fx, .20, .10), (.42, .36, .20), rot=(0, 0, f_yaw), chamfer=.04)
        slab(foot, DARK, (fx, -.38, .07), (.46, .34, .14), rot=(0, 0, f_yaw), chamfer=.04, level=1)

        if phase == 0.0:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, -24), (.50, 0), (.75, 22), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 22), (.50, 8), (.75, 34), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, 4), (.50, -4), (.75, -16), (1, -4)])
        else:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, 22), (.50, 0), (.75, -24), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 34), (.50, 8), (.75, 22), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, -16), (.50, -4), (.75, 4), (1, -4)])

        if phase == 0.0:
            hip.motion('skill_2', 'rx', [(0, 0), (.18, -32), (.46, 26), (.74, -32), (1, 0)])
            knee.motion('skill_2', 'rx', [(0, 8), (.18, 36), (.46, 24), (.74, 36), (1, 8)])
            foot.motion('skill_2', 'rx', [(0, -4), (.18, -10), (.46, -14), (.74, -10), (1, -4)])
        else:
            hip.motion('skill_2', 'rx', [(0, 0), (.18, 26), (.46, -32), (.74, 26), (1, 0)])
            knee.motion('skill_2', 'rx', [(0, 8), (.18, 24), (.46, 36), (.74, 24), (1, 8)])
            foot.motion('skill_2', 'rx', [(0, -4), (.18, -14), (.46, -10), (.74, -14), (1, -4)])

        hip.motion('fold', 'rx', [(0.00, 0.0), (.18, -14.0), (.72, -68.0), (1.00, -68.0)])
        knee.motion('fold', 'rx', [(0.00, 0.0), (.18, 26.0), (.72, 118.0), (1.00, 118.0)])
        foot.motion('fold', 'rx', [(0.00, 0.0), (.18, -12.0), (.72, -50.0), (1.00, -50.0)])

        hip.motion('deploy', 'rx', [(0.00, -68.0), (.22, -64.0), (.76, -4.0), (1.00, 0.0)])
        knee.motion('deploy', 'rx', [(0.00, 118.0), (.22, 112.0), (.76, 8.0), (1.00, 0.0)])
        foot.motion('deploy', 'rx', [(0.00, -50.0), (.22, -48.0), (.76, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 3. Upper Body: Clear Sulde, 18 Rockets, Great Saber & Zero-Clip 90° Crossbow
# ---------------------------------------------------------------------------

def build_khan_upper_body(m, pelvis):
    """Build Torso, Khagan Helm, Clear Sulde Trident, Great Saber & Zero-Clip 90° Crossbow."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.46))

    # 1. Heavy Mongol Lamellar Cuirass, Fur Collar Ruff, Cyan Conduits & Backpack
    slab(torso, DARK, (0.0, 0.0, 2.74), (.82, .62, .58), chamfer=.10)
    for k in range(3):
        slab(torso, BONE, (0.0, -.28, 2.56 + k * .14), (.48 + k * .08, .18, .11),
             chamfer=.035, level=1)
    slab(torso, DARK, (0.0, .02, 3.38), (1.42, .94, .88), chamfer=.17)
    slab(torso, BONE, (0.0, -.04, 3.42), (1.56, 1.00, .92), chamfer=.20, taper=(1.12, .92))
    slab(torso, SILVER, (0.0, -.02, 3.82), (1.32, .84, .16), chamfer=.09, level=1)
    for s in (-1, 1):
        slab(torso, BONE, (s * .48, -.42, 3.46), (.56, .28, .50),
             rot=(-8, -s * 12, -s * 14), chamfer=.09)
        torso.rod(DARK, (s * .20, -.54, 3.52), (s * .46, -.46, 3.66), .058, 8, .050, level=1)
        torso.rod(LAMP, (s * .22, -.55, 3.52), (s * .44, -.47, 3.66), .036, 6, .032, level=0)
        torso.rod(LAMP, (s * .28, -.36, 2.56), (s * .36, -.36, 2.94), .028, 6, .026, level=0)
        for k_f in range(3):
            fx_c = s * (.34 + k_f * .18)
            fy_c = -.24 + k_f * .14
            slab(torso, BONE if k_f != 1 else SILVER, (fx_c, fy_c, 3.92 - k_f * .03),
                 (.24, .28, .22), rot=(12, -s * (18 + k_f * 8), -s * 14),
                 chamfer=.09, level=1 if k_f == 1 else 2)

    torso.rod(DARK, (0.0, -.46, 3.42), (0.0, -.59, 3.42), .29, 16, .27)
    torso.rod(SILVER, (0.0, -.50, 3.42), (0.0, -.61, 3.42), .25, 16, .23, level=1)
    orb(torso, LAMP, (0.0, -.60, 3.42), .20, 14)

    # Rear Armored Thruster Backpack + Wide-Spaced Rocket Pod Swing Arms
    slab(torso, BONE, (0.0, .64, 3.40), (1.04, .52, .96), chamfer=.13, taper=(.88, .92))
    slab(torso, SILVER, (0.0, .88, 3.54), (.50, .09, .36), chamfer=.04, level=1)
    for s in (-1, 1):
        torso.rod(DARK, (s * .30, .68, 3.04), (s * .36, .94, 2.70), .195, 12, .16)
        torso.rod(LAMP, (s * .35, .92, 2.74), (s * .37, .96, 2.66), .095, 8, .078, level=0)
        torso.rod(DARK, (s * .50, .60, 3.66), (s * .94, .48, 4.26), .115, 10, .105)

    # 2. Fierce Mongol Conical Spiked Khagan Helmet
    build_khagan_helmet(m, torso)

    # 3. BACK-SPINE SULDE TRIDENT BANNER — COMPLETELY CLEAR OF SHOULDER ROCKET PODS!
    # Anchored on rear spine (0.14, 0.92, 3.38) -> soaring high & back to (0.48, 1.44, 5.92):
    # >0.45m laterally clear AND >0.60m ABOVE the twin 9-tube rocket pods!
    sulde_pole, silk_chains = build_sulde_trident_banner(
        m, torso, p_base=(.14, .92, 3.38), p_tip=(.48, 1.44, 5.92),
        side_s=1, sc=1.0, prefix=''
    )
    animate_sulde_silks(
        silk_chains,
        extra_clips=[
            ('skill_1', 2, 12.0, 20.0, 28.0),
            ('skill_2', 3, 18.0, 28.0, 38.0),
        ],
    )
    sulde_pole.motion('skill_2', 'rx', [(0.00, 0.0), (.18, 12.0), (.82, 12.0), (1.00, 0.0)])
    sulde_pole.motion('fold', 'ry', [(0.00, 0.0), (.76, -14.0), (1.00, -14.0)])
    sulde_pole.motion('deploy', 'ry', [(0.00, -14.0), (.76, 2.0), (1.00, 0.0)])

    # 4. TWIN WIDE-SPACED 9-TUBE (3x3) SHOULDER ROCKET PODS ('RocketPodL/R' = 18 rockets!)
    for s, tag, is_first in ((-1, 'R', True), (1, 'L', False)):
        pod = build_9tube_rocket_pod(m, torso, 'RocketPod' + tag, s * .98, .46, 4.30, side_s=s, sc=.90)
        waves(pod, 'idle_loop', 'rx', 2.0)
        pod.motion('fire_air', 'rx', [(0.00, 0.0), (.16, -34.0), (.82, -34.0), (1.00, 0.0)])
        pod.motion('fire_air', 'y', [(0.00, 0.0), (.24, 0.0), (.30, .18), (.48, .02), (.64, .18), (.80, .02), (1.00, 0.0)])

        pod.motion('skill_2', 'rx', [(0.00, 0.0), (.10, 12.0), (.86, 12.0), (1.00, 0.0)])
        if is_first:
            barrage_y = [
                (0.00, 0.0), (.12, 0.0), (.16, .20), (.23, .02),
                (.28, 0.0), (.32, .20), (.39, .02),
                (.44, 0.0), (.48, .20), (.55, .02),
                (.60, 0.0), (.64, .20), (.71, .02),
                (.76, 0.0), (.80, .20), (.87, .02), (1.00, 0.0),
            ]
        else:
            barrage_y = [
                (0.00, 0.0), (.20, 0.0), (.24, .20), (.31, .02),
                (.36, 0.0), (.40, .20), (.47, .02),
                (.52, 0.0), (.56, .20), (.63, .02),
                (.68, 0.0), (.72, .20), (.79, .02),
                (.84, 0.0), (.88, .20), (.94, .02), (1.00, 0.0),
            ]
        pod.motion('skill_2', 'y', barrage_y)
        pod.motion('fold', 'rx', [(0.00, 0.0), (.76, 26.0), (1.00, 26.0)])
        pod.motion('deploy', 'rx', [(0.00, 26.0), (.76, -2.0), (1.00, 0.0)])

    m.part('AirMuzzle', torso, (0.0, .14, 4.58))

    # 5. RIGHT ARM (-X) + 4-TIER LAMELLAR PAULDRON + TERRIFYING MONGOL GREAT SABER (ĐẠI ĐAO)
    sh_r = (-1.00, 0.0, 3.64)
    arm_r = m.part('ArmR', torso, sh_r)
    p_sh_r = Vector((-1.04, 0.0, 3.54))
    p_elb_r = Vector((-1.24, -.06, 2.92))
    p_wrs_r = Vector((-1.38, -.28, 2.42))
    build_khan_arm_segments(arm_r, p_sh_r, p_elb_r, p_wrs_r, side_s=-1)

    saber = m.part('SaberPivot', arm_r, tuple(p_wrs_r))
    e_sab = Vector((-.28, -.46, -.84)).normalized()
    p_sab_tip = build_mongol_great_saber(saber, p_wrs_r, e_sab, sc=1.0, with_hand=True)

    m.part('SaberTip', saber, tuple(p_sab_tip))
    m.part('GroundMuzzle', saber, tuple(p_sab_tip))

    # 6. LEFT ARM (+X) + ZERO-CLIPPING 2-STAGE ROTATING FOREARM CROSSBOW!
    sh_l = (1.00, 0.0, 3.64)
    arm_l = m.part('ArmL', torso, sh_l)
    p_sh_l = Vector((1.04, 0.0, 3.54))
    p_elb_l = Vector((1.24, -.04, 2.94))
    p_wrs_l = Vector((1.32, -.18, 2.40))
    e_out_l, e_fwd_l, e_len_l, _ = build_khan_arm_segments(
        arm_l, p_sh_l, p_elb_l, p_wrs_l, side_s=1
    )

    # Sculpted 5-Finger Armored Left Khagan Fist
    p_fist_l = p_wrs_l + e_len_l * .10
    oriented_prism(arm_l, DARK, p_fist_l, e_out_l, e_fwd_l, e_len_l,
                   [(-.095, .17, .19), (.095, .16, .18)], chamfer_ratio=.22)
    oriented_prism(arm_l, BONE, p_fist_l + e_out_l * .072 + e_fwd_l * .01, e_out_l, e_fwd_l, e_len_l,
                   [(-.082, .068, .165), (.082, .062, .155)], chamfer_ratio=.20)
    for k in range(4):
        sf = -.066 + k * .044
        oriented_prism(arm_l, DARK, p_fist_l + e_fwd_l * sf - e_out_l * .052 + e_len_l * .04,
                       e_out_l, e_fwd_l, e_len_l, [(-.048, .076, .036), (.048, .076, .036)], chamfer_ratio=.18)
    oriented_prism(arm_l, BONE, p_fist_l + e_fwd_l * .095 - e_out_l * .040,
                   e_out_l, e_fwd_l, e_len_l, [(-.048, .072, .052), (.048, .060, .044)], chamfer_ratio=.18)

    # STAGE 1: ROTATING FOREARM TURRET COLLAR ('CrossbowMount') centered on the forearm!
    # At Rest (rz=0°): strut projects along +X (outer forearm side).
    # At Firing (rz=-90°): collar swings strut smoothly around forearm to -Y (= WORLD +Z TOP of
    # the extended forearm!), elevating the ENTIRE crossbow +0.20m clear ABOVE the vambrace!
    mx, my, mz = 1.28, -.11, 2.67
    cbx, cby, cbz = mx + .38, my, mz  # 0.38m radial clearance from forearm center -> ZERO clipping!

    cb_mount = m.part('CrossbowMount', arm_l, (mx, my, mz))
    # Armored rotating gauntlet ring wrapping cleanly around the vambrace + heavy radial turret pylon!
    cb_mount.rod(DARK,   (mx, my, mz - .085), (mx, my, mz + .085), .212, 14, .212)
    cb_mount.rod(SILVER, (mx, my, mz - .065), (mx, my, mz + .065), .222, 14, .222, level=1)
    cb_mount.rod(DARK,   (mx + .17, my, mz), (cbx + .06, cby, cbz), .078, 10, .072)
    cb_mount.rod(SILVER, (mx + .26, my, mz), (cbx - .01, cby, cbz), .104, 10, .098, level=1)

    # STAGE 2: GIANT BOW-SIZED FOREARM CROSSBOW ('CrossbowPivot', child of CrossbowMount)!
    # At Rest (ry=0°, rz=0°): sits cleanly on outer left forearm (+X), bowstring at x=1.62 (clear!).
    # At Firing (Mount rz=-90°, Pivot ry=+90°, rz=-90°):
    #   * Rides cleanly +0.20m ABOVE the top of the extended left forearm (ZERO arm/wrist jam!)
    #   * Giant 2.32m bow limbs spread 100% HORIZONTAL perpendicular to the arm!
    #   * Shoots dead-ahead (-Y world), bowstring & 5 arrows clear above the forearm!
    cb = m.part('CrossbowPivot', cb_mount, (cbx, cby, cbz))

    # Underside mechanical turret saddle clamping riser onto the pylon
    slab(cb, DARK,  (cbx + .07, cby, cbz), (.16, .16, .26), chamfer=.035)
    # Central Armored Crossbow Riser, Twin Glowing Cyan Plasma Coils & Bolt Track Barrel!
    slab(cb, DARK,  (cbx + .18, cby, cbz), (.22, .16, .66), chamfer=.045)
    slab(cb, STEEL, (cbx + .23, cby, cbz), (.18, .19, .54), chamfer=.04, level=1)
    slab(cb, LAMP,   (cbx + .27, cby, cbz), (.11, .21, .34), chamfer=.025)
    slab(cb, ACCENT, (cbx + .28, cby, cbz), (.12, .23, .38), chamfer=.03, level=1)
    for k in range(5):
        slab(cb, DARK, (cbx + .28, cby, cbz - .14 + k * .07), (.13, .24, .016), level=1)
    slab(cb, STEEL, (cbx + .37, cby, cbz), (.24, .11, .16), chamfer=.025)
    cb.rod(LAMP, (cbx + .33, cby, cbz), (cbx + .51, cby, cbz), .030, 8, .022, level=0)

    # Twin Circular Mechanical Bow-Limb Pivot Cams
    for su in (-1, 1):
        cb.rod(DARK, (cbx + .15, cby - .09, cbz + su * .34),
               (cbx + .15, cby + .09, cbz + su * .34), .092, 12, .092)
        cb.rod(SILVER, (cbx + .15, cby - .105, cbz + su * .34),
               (cbx + .15, cby + .105, cbz + su * .34), .052, 10, .052, level=1)

    # Massive Symmetric Curved Recurve Crossbow Limbs (2.32m span, string safely outside forearm!)
    H_cb = 1.16
    x_str = cbx - .04  # 1.62m -> +0.16m clear outside forearm armor at rest!
    for su in (-1, 1):
        q0 = Vector((cbx + .17, cby, cbz + su * .36))
        q1 = Vector((cbx + .27, cby, cbz + su * .67))
        q2 = Vector((cbx + .15, cby, cbz + su * .96))
        q3 = Vector((x_str,     cby, cbz + su * H_cb))
        for idx_l, (pa, pb, w0, w1, mat_l) in enumerate((
            (q0, q1, .145, .120, BONE),
            (q1, q2, .120, .092, STEEL),
            (q2, q3, .092, .036, BONE),
        )):
            v_l = pb - pa
            l_l = v_l.length
            e_l3 = v_l.normalized()
            e_l1 = Vector((0.0, 1.0, 0.0))
            e_l2 = e_l3.cross(e_l1).normalized()
            oriented_prism(cb, mat_l, (pa + pb) * .5, e_l1, e_l2, e_l3,
                           [(-l_l * .50 - .015, .078, w0), (l_l * .50 + .015, .058, w1)],
                           chamfer_ratio=.16)
            if idx_l == 0:
                oriented_prism(cb, LAMP, (pa + pb) * .5 + Vector((.04, 0, 0)), e_l1, e_l2, e_l3,
                               [(-l_l * .30, .088, .032), (l_l * .30, .078, .024)],
                               chamfer_ratio=.10, level=0)
        orb(cb, LAMP, tuple(q3), .034, 8, level=0)

    # TRUE TELESCOPING ELASTIC CYAN BOWSTRING ('CBStringTop/Ext' & 'CBStringBot/Ext')
    p_ctop = Vector((x_str, cby, cbz + H_cb))
    p_cbot = Vector((x_str, cby, cbz - H_cb))

    cb_top = m.part('CBStringTop', cb, tuple(p_ctop))
    cb_top.rod(LAMP, tuple(p_ctop), (x_str, cby, cbz + H_cb - .80), .012, 6, .012)
    cb_top.rod(ACCENT, tuple(p_ctop), (x_str, cby, cbz + H_cb - .80), .022, 6, .022, level=1)
    cb_top_ext = m.part('CBStringTopExt', cb_top, tuple(p_ctop))
    cb_top_ext.rod(LAMP, (x_str, cby, cbz + H_cb - .52), (x_str, cby, cbz), .012, 6, .012)
    cb_top_ext.rod(ACCENT, (x_str, cby, cbz + H_cb - .52), (x_str, cby, cbz), .022, 6, .022, level=1)

    cb_bot = m.part('CBStringBot', cb, tuple(p_cbot))
    cb_bot.rod(LAMP, tuple(p_cbot), (x_str, cby, cbz - H_cb + .80), .012, 6, .012)
    cb_bot.rod(ACCENT, tuple(p_cbot), (x_str, cby, cbz - H_cb + .80), .022, 6, .022, level=1)
    cb_bot_ext = m.part('CBStringBotExt', cb_bot, tuple(p_cbot))
    cb_bot_ext.rod(LAMP, (x_str, cby, cbz - H_cb + .52), (x_str, cby, cbz), .012, 6, .012)
    cb_bot_ext.rod(ACCENT, (x_str, cby, cbz - H_cb + .52), (x_str, cby, cbz), .022, 6, .022, level=1)

    # FIRE-ONLY 5-ARROW GLOWING PLASMA FAN VOLLEY ('SteppeFanBolts'):
    # Hidden (scale = 0) at rest/idle/move/melee/skill_2/fold/deploy -> ONLY materializes when
    # drawing & firing in 'skill_1' & 'fire_air'! Spreads ±18° horizontally across the bow!
    bolts = m.part('SteppeFanBolts', cb, (x_str, cby, cbz))
    for ang_f in (-18.0, -9.0, 0.0, 9.0, 18.0):
        ar = radians(ang_f)
        e_b = Vector((cos(ar), 0.0, sin(ar))).normalized()
        p_tail = Vector((x_str, cby, cbz))
        p_hd = p_tail + e_b * .78
        p_tp = p_tail + e_b * .96
        bolts.rod(LAMP, tuple(p_tail), tuple(p_hd), .014, 5, .014, level=1)
        bolts.rod(ACCENT, tuple(p_hd), tuple(p_tp), .048, 6, .006, level=0)

    d_draw = .52
    ang_draw = degrees(atan2(d_draw, H_cb))
    ext_draw = sqrt(H_cb * H_cb + d_draw * d_draw) - H_cb

    m.part('CrossbowMuzzle', cb, (cbx + .55, cby, cbz))

    # --- Khagan Combat, Zero-Clip 90° Crossbow Volley, 18-Rocket Barrage & Transform ---
    waves(arm_r, 'idle_loop', 'rx', 2.0)
    waves(arm_l, 'idle_loop', 'rx', -2.0)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 14), (.50, 0), (.75, -14), (1, 0)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -12), (.50, 0), (.75, 12), (1, 0)])

    # BASIC GROUND ATTACK: Savage sweeping Mongol Great Saber slash across front (-Y)!
    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -78.0), (.52, -36.0), (.82, -14.0), (1.00, 0.0)])
    arm_r.motion('fire_ground', 'rz', [(0.00, 0.0), (.22, -36.0), (.52, 56.0), (.82, 18.0), (1.00, 0.0)])
    saber.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -18.0), (.52, -32.0), (.82, -10.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.24, -36.0), (.74, -30.0), (1.00, 0.0)])

    # BASIC AIR ATTACK: Arm elevates skyward (-118°), collar swings crossbow ON TOP of forearm
    # & flips giant bow 90° HORIZONTAL perpendicular to arm, materializing & firing bolts!
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.16, -118.0), (.80, -118.0), (1.00, 0.0)])
    cb_mount.motion('fire_air', 'rz', [(0.00, 0.0), (.18, -90.0), (.78, -90.0), (1.00, 0.0)])
    cb_mount.motion('fire_air', 'z',  [(0.00, 0.0), (.18, -.16),  (.78, -.16),  (1.00, 0.0)])
    cb.motion('fire_air', 'ry', [(0.00, 0.0), (.18,  90.0), (.78,  90.0), (1.00, 0.0)])
    cb.motion('fire_air', 'rz', [(0.00, 0.0), (.18, -90.0), (.78, -90.0), (1.00, 0.0)])
    cb_top.motion('fire_air', 'ry', [(0.00, 0.0), (.24, 0.0), (.54,  ang_draw), (.58, 0.0), (1.00, 0.0)])
    cb_bot.motion('fire_air', 'ry', [(0.00, 0.0), (.24, 0.0), (.54, -ang_draw), (.58, 0.0), (1.00, 0.0)])
    cb_top_ext.motion('fire_air', 'z', [(0.00, 0.0), (.24, 0.0), (.54, -ext_draw), (.58, 0.0), (1.00, 0.0)])
    cb_bot_ext.motion('fire_air', 'z', [(0.00, 0.0), (.24, 0.0), (.54,  ext_draw), (.58, 0.0), (1.00, 0.0)])
    bolts.motion('fire_air', 'x', [(0.00, 0.0), (.24, 0.0), (.54, -d_draw), (.66, 2.05), (.68, 0.0), (1.00, 0.0)])
    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.22, -62.0), (.74, -58.0), (1.00, 0.0)])

    # SKILL 1 — STEPPE VOLLEY (khan_steppe_volley):
    # ArmL extends straight ahead (-86° rx), CrossbowMount rotates -90° onto TOP of forearm
    # (ZERO arm clipping!), CrossbowPivot locks 90° HORIZONTAL perpendicular to arm, arrows
    # materialize on the rail, draw back with the elastic V-string & blast straight forward!
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.18, -86.0), (.80, -86.0), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rz', [(0.00, 0.0), (.18, -8.0),  (.80, -8.0),  (1.00, 0.0)])
    cb_mount.motion('skill_1', 'rz', [(0.00, 0.0), (.20, -90.0), (.78, -90.0), (1.00, 0.0)])
    cb_mount.motion('skill_1', 'z',  [(0.00, 0.0), (.20, -.18),  (.78, -.18),  (1.00, 0.0)])
    cb.motion('skill_1', 'ry', [(0.00, 0.0), (.20,  90.0), (.78,  90.0), (1.00, 0.0)])
    cb.motion('skill_1', 'rz', [(0.00, 0.0), (.20, -90.0), (.78, -90.0), (1.00, 0.0)])
    cb_top.motion('skill_1', 'ry', [(0.00, 0.0), (.24, 0.0), (.56,  ang_draw), (.60, 0.0), (1.00, 0.0)])
    cb_bot.motion('skill_1', 'ry', [(0.00, 0.0), (.24, 0.0), (.56, -ang_draw), (.60, 0.0), (1.00, 0.0)])
    cb_top_ext.motion('skill_1', 'z', [(0.00, 0.0), (.24, 0.0), (.56, -ext_draw), (.60, 0.0), (1.00, 0.0)])
    cb_bot_ext.motion('skill_1', 'z', [(0.00, 0.0), (.24, 0.0), (.56,  ext_draw), (.60, 0.0), (1.00, 0.0)])
    bolts.motion('skill_1', 'x', [(0.00, 0.0), (.24, 0.0), (.56, -d_draw), (.66, 2.30), (.68, 0.0), (1.00, 0.0)])
    arm_r.motion('skill_1', 'rx', [(0.00, 0.0), (.20, 18.0), (.78, 18.0), (1.00, 0.0)])
    arm_r.motion('skill_1', 'ry', [(0.00, 0.0), (.20, 20.0), (.78, 20.0), (1.00, 0.0)])

    # SKILL 2 — KHAGAN BARRAGE (khan_khagan_barrage)
    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -112.0), (.82, -108.0), (1.00, 0.0)])
    arm_r.motion('skill_2', 'ry', [(0.00, 0.0), (.18, 20.0), (.82, 20.0), (1.00, 0.0)])
    saber.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -22.0), (.82, -20.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -32.0), (.82, -32.0), (1.00, 0.0)])

    # FULL TRANSFORM: Compact Khagan crouch ('fold') & heroic rise ('deploy')
    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -16.0), (.78, -50.0), (1.00, -50.0)])
    saber.motion('fold', 'rx', [(0.00, 0.0), (.22, -12.0), (.78, -34.0), (1.00, -34.0)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -16.0), (.78, -48.0), (1.00, -48.0)])
    cb.motion('fold', 'ry', [(0.00, 0.0), (.78, 36.0), (1.00, 36.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -50.0), (.24, -44.0), (.78, -4.0), (1.00, 0.0)])
    saber.motion('deploy', 'rx', [(0.00, -34.0), (.24, -30.0), (.78, -3.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -48.0), (.24, -42.0), (.78, -4.0), (1.00, 0.0)])
    cb.motion('deploy', 'ry', [(0.00, 36.0), (.78, 3.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Genghis Khan Titan Assembly
# ---------------------------------------------------------------------------

def build_genghis_khan_titan(lod):
    m = Model('GenghisKhanTitan', 85, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.26))

    build_khan_legs(m, pelvis)
    build_khan_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .028)
    waves(pelvis, 'move_loop', 'z', .056, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.20, -.10), (.78, -.10), (1.00, 0.0)])
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.18, -.14), (.82, -.14), (1.00, 0.0)])
    pelvis.motion('skill_2', 'rx', [(0.00, 0.0), (.18, 14.0), (.82, 14.0), (1.00, 0.0)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.18), (.72, -1.06), (1.00, -1.06)])
    pelvis.motion('deploy', 'z', [(0.00, -1.06), (.22, -1.00), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    _install_bolt_visibility_hooks()
    run_vehicle_cli(
        default_slug='genghis_khan',
        build_fn=build_genghis_khan_titan,
        theme=KHAN_THEME,
        accent_cfg=KHAN_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )