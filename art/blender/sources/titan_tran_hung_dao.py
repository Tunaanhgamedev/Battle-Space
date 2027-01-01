"""Standalone Historical Titan: 11. Trần Hưng Đạo — Supreme Strategist Titan.
Strictly aligned to '11. TRAN HUNG DAO (SUPREME STRATEGIST TITAN)' hero & 3-view turnaround sheet.
Signature Vietnamese Tran-Dynasty Strategist Craft & Continuous Flag Animation:
  - Noble, Handsome Strategist Helm ('Head' + 'PlumeTail'): smooth white ovoid dome, golden
    V-diadem with glowing cyan brow gem, twin swept-upward crest wings, crisp curved cyan
    V-visor eyes, sleek refined V-tapered jaw guard, 3-tier gilded lamellar cheek plates, and
    a fluid 6-segment sweeping cobalt horsehair ponytail plume.
  - Tran Dynasty Layered Lamellar Armor: 4-tier gilded lamellar pauldrons, Đông Sơn sunburst
    cyan chest reactor, 4-tier lamellar front & hip tassets, and flowing white-cobalt admiral
    coat tails ('CoatTailL/R').
  - Razor-Sharp Vertical-Edge Bạch Đằng Plasma Sword ('ArmR' -> 'SwordPivot'): ornate Jian
    crossguard with central cyan gem, sculpted 5-finger fist locked tightly to the hilt, and
    a thin razor-sharp translucent cyan plasma blade with bright cutting edges & spear tip.
  - Twin Continuously Waving Holographic Command Flags ('FlagPoleL/R' -> 'FlagL/R1..3'):
    3-segment S-curved cyan holographic Đại Việt banners with central diamond emblem,
    corner fretwork & 5 fluttering ribbon tails animated with seamless phase-shifted traveling
    waves across ALL clips (idle, move, combat, skills & transform)!
  - Left Forearm Holographic Tactical Grid ('HoloTacticalBoard'): glowing cyan radar map
    projector that sweeps forward in 'skill_1' (Bạch Đằng Grid) to deploy energy stakes!
  - Dedicated Skill Clips:
      * 'skill_1' (thd_bach_dang_grid) : Projects Left Tactical Grid forward to summon stakes.
      * 'skill_2' (thd_hich_tuong_si)  : Heroic skyward sword salute + twin flags flare & whip!
      * 'fold' / 'deploy'              : Compact strategist crouch transform (zero floor clip).
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.58m plume arch, ~5.18m twin flag tips).
"""
from pathlib import Path
from math import cos, sin, pi, radians
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *

# Đại Việt Supreme Strategist palette: pearl white, royal blue, warm antique gold (silver) & cyan
TRAN_THEME = {
    'ink': (.010, .015, .026),
    'dark': (.048, .064, .100),
    'steel': (.21, .26, .35),
    'silver': (.82, .68, .38),   # Warm gilded bronze-gold for lamellar rims, diadem & sword guard
    'bone': (.90, .92, .96),
    'team': (.09, .34, .82),
    'lamp': (.18, .95, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for Twin Command Flags, Grid & Sword Blade!
TRAN_PLASMA = {
    'name': 'BS_TranPlasma',
    'color': (.22, .94, 1.0),
    'metal': .06,
    'rough': .08,
    'alpha': .54,
    'emission': 3.6,
}
REF_IMAGE = 'Gemini_Generated_Image_96f94924ab494827.png'

# Dedicated Titan skill clips matching thd_bach_dang_grid & thd_hich_tuong_si
EXTRA_CLIPS = {
    'skill_1': (236, 44),   # Left wrist tactical grid projection -> Bạch Đằng energy stakes!
    'skill_2': (288, 48),   # Skyward sword salute + heroic twin holographic banner overdrive!
}


# ---------------------------------------------------------------------------
# Reusable Continuously Waving Command Flag, Tactical Grid & Sword (Shared w/ HQ)
# ---------------------------------------------------------------------------

def banner_phase_wave(part, clip, amp_deg, phase_deg, cycles=1, axis='rz'):
    """Apply a seamless periodic phase-shifted traveling wave along a hinged flag segment."""
    n = 16
    pts = []
    for k in range(n + 1):
        t = k / n
        ang = amp_deg * sin(2.0 * pi * cycles * t + radians(phase_deg))
        pts.append((t, ang))
    part.motion(clip, axis, pts)


def _flag_strip(part, mat, pa, pb, h0, h1, e_pole, sc=1.0, ov=.016):
    """Build one strictly right-handed curved holographic cloth strip between pa and pb."""
    v = pb - pa
    l = v.length
    e_seg = v.normalized()
    e_up = (e_pole - e_pole.dot(e_seg) * e_seg).normalized()
    e_n = e_up.cross(e_seg).normalized()  # Strictly right-handed: e_n × e_up == +e_seg!
    oriented_prism(
        part, mat, (pa + pb) * .5, e_n, e_up, e_seg,
        [(-l * .50 - ov * sc, .022 * sc, h0), (l * .50 + ov * sc, .018 * sc, h1)],
        chamfer_ratio=.08,
    )


def build_tran_command_flag(m, parent, p_base, p_tip, side_s=1, sc=1.0, prefix=''):
    """Build ONE angled Đại Việt Command Flagpole + 3-Segment Continuously Waving Holo Banner!
    Features central diamond/Đông Sơn emblem, corner fretwork & 5 fluttering ribbon tails!
    Returns (pole_part, f1, f2, f3).
    """
    p_b = Vector(p_base)
    p_t = Vector(p_tip)
    e_pole = (p_t - p_b).normalized()
    pole_len = (p_t - p_b).length

    pole = m.part(f'{prefix}FlagPole', parent, tuple(p_b))
    # Armored dark-steel flagpole shaft, gold mounting socket, flag collar rings & spear finial
    pole.rod(DARK, tuple(p_b), tuple(p_t - e_pole * (.10 * sc)), .040 * sc, 8, .034 * sc)
    pole.rod(SILVER, tuple(p_b), tuple(p_b + e_pole * (.16 * sc)), .062 * sc, 8, .052 * sc, level=1)
    pole.rod(SILVER, tuple(p_t - e_pole * (.14 * sc)), tuple(p_t + e_pole * (.06 * sc)),
             .054 * sc, 8, .012 * sc)

    # Hoist region along upper pole (from 34% to 88% of pole length)
    p_h_mid = p_b.lerp(p_t, .61)
    h_f = pole_len * .52
    for su in (-1, 1):
        p_col = p_h_mid + e_pole * (su * h_f * .50)
        pole.rod(SILVER, tuple(p_col - e_pole * (.04 * sc)), tuple(p_col + e_pole * (.04 * sc)),
                 .052 * sc, 8, .052 * sc, level=1)
        pole.rod(LAMP, tuple(p_col - e_pole * (.018 * sc)), tuple(p_col + e_pole * (.018 * sc)),
                 .056 * sc, 6, .056 * sc, level=0)

    # Orthonormal flag plane: e_wind sweeps outward & slightly backward perp to e_pole
    raw_wind = Vector((side_s * .86, .51, 0.0))
    e_wind = (raw_wind - raw_wind.dot(e_pole) * e_pole).normalized()
    e_wave = e_pole.cross(e_wind).normalized()

    def fp(w_d, lat_d, z_d=0.0):
        return p_h_mid + e_wind * (w_d * sc) + e_wave * (lat_d * sc) + e_pole * (z_d * sc)

    # Graceful S-curved holographic banner centerline (total fly length ~1.48m * sc)
    p0 = fp(.03,  .00,  .00)
    p1 = fp(.24,  .09, -.01)
    p2 = fp(.46,  .05, -.03)  # Hinge for Segment 2
    p3 = fp(.70, -.08, -.05)  # Center of glowing Đại Việt diamond emblem
    p4 = fp(.95, -.05, -.07)  # Hinge for Segment 3 (5 fluttering ribbon tails!)
    p5 = fp(1.20, .07, -.09)
    p6 = fp(1.46, .14, -.11)

    h0, h1, h2, h3, h4 = h_f, h_f * .99, h_f * .98, h_f * .97, h_f * .96

    # Segment 1: Hoist panel attached directly to flagpole collars + inner corner fretwork
    f1 = m.part(f'{prefix}Flag1', pole, tuple(p0))
    _flag_strip(f1, ACCENT, p0, p1, h0, h1, e_pole, sc)
    _flag_strip(f1, ACCENT, p1, p2, h1, h2, e_pole, sc)
    for st in (-1, 1):
        f1.rod(LAMP, tuple(p0 + e_pole * (st * h0 * .5)), tuple(p1 + e_pole * (st * h1 * .5)), .014 * sc, 5, .014 * sc)
        f1.rod(LAMP, tuple(p1 + e_pole * (st * h1 * .5)), tuple(p2 + e_pole * (st * h2 * .5)), .014 * sc, 5, .014 * sc)
        # Traditional Vietnamese square fretwork corner border accents
        f1.rod(LAMP, tuple(p1 + e_pole * (st * h1 * .36)), tuple(p1 + e_pole * (st * h1 * .24)),
               .010 * sc, 4, .010 * sc, level=0)

    # Segment 2: Center S-billow carrying the glowing Đại Việt Diamond / Đông Sơn Seal!
    f2 = m.part(f'{prefix}Flag2', f1, tuple(p2))
    _flag_strip(f2, ACCENT, p2, p3, h2, h3, e_pole, sc)
    _flag_strip(f2, ACCENT, p3, p4, h3, h4, e_pole, sc)
    for st in (-1, 1):
        f2.rod(LAMP, tuple(p2 + e_pole * (st * h2 * .5)), tuple(p3 + e_pole * (st * h3 * .5)), .014 * sc, 5, .014 * sc)
        f2.rod(LAMP, tuple(p3 + e_pole * (st * h3 * .5)), tuple(p4 + e_pole * (st * h4 * .5)), .014 * sc, 5, .013 * sc)

    # Central glowing diamond crest + inner sun core (matches Detail Breakdown & Front View!)
    e_t2 = (p4 - p2).normalized()
    d_w, d_h = .18 * sc, .22 * sc
    d_pts = [p3 + e_pole * d_h, p3 + e_t2 * d_w, p3 - e_pole * d_h, p3 - e_t2 * d_w]
    for a_p, b_p in zip(d_pts, d_pts[1:] + d_pts[:1]):
        f2.rod(LAMP, tuple(a_p), tuple(b_p), .013 * sc, 5, .013 * sc, level=1)
    orb(f2, LAMP, tuple(p3), .036 * sc, 6, level=0)
    for sf in (-1, 1):
        f2.rod(LAMP, tuple(p3 + e_t2 * (sf * .06 * sc)), tuple(p3 + e_t2 * (sf * .15 * sc)),
               .010 * sc, 4, .010 * sc, level=0)

    # Segment 3: 5 Fluttering Scalloped Ribbon Tails along the trailing edge (Hero & Detail Views!)
    f3 = m.part(f'{prefix}Flag3', f2, tuple(p4))
    _flag_strip(f3, ACCENT, p4, p5, h4, h4 * .92, e_pole, sc)
    for st in (-1, 1):
        f3.rod(LAMP, tuple(p4 + e_pole * (st * h4 * .5)), tuple(p5 + e_pole * (st * h4 * .46)),
               .013 * sc, 5, .011 * sc)
    # 5 jagged glowing cyan trailing ribbon streamers!
    for k in range(5):
        frac = -0.40 + k * 0.20  # -0.40, -0.20, 0.00, +0.20, +0.40
        p_t0 = p5 + e_pole * (frac * h4 * .92)
        p_t1 = p6 + e_pole * (frac * h4 * .96) + e_wind * ((.06 if k in (0, 2, 4) else -.03) * sc)
        _flag_strip(f3, ACCENT, p_t0, p_t1, h4 * .14, .016 * sc, e_pole, sc, ov=.010)
        f3.rod(LAMP, tuple(p_t0), tuple(p_t1), .011 * sc, 4, .005 * sc, level=1)

    return pole, f1, f2, f3


def animate_continuous_flag(f1, f2, f3, side_s=1, extra_clips=None):
    """Apply smooth, continuous traveling wave flutter across ALL animation clips!"""
    # (clip, cycles, amp_f1, amp_f2, amp_f3)
    wave_specs = [
        ('idle_loop',   1,  7.0, 12.0, 17.0),
        ('move_loop',   2, 11.0, 18.0, 25.0),
        ('fire_ground', 1, 10.0, 16.0, 22.0),
        ('fire_air',    1, 10.0, 16.0, 22.0),
        ('fold',        1,  6.0, 10.0, 14.0),
        ('deploy',      1,  9.0, 15.0, 21.0),
    ]
    if extra_clips:
        wave_specs.extend(extra_clips)

    ph_shift = 0.0 if side_s > 0 else 45.0  # Slight natural asymmetry between left & right flags!
    for clip, cyc, a1, a2, a3 in wave_specs:
        banner_phase_wave(f1, clip, a1,   0.0 + ph_shift, cycles=cyc, axis='rz')
        banner_phase_wave(f2, clip, a2, -85.0 + ph_shift, cycles=cyc, axis='rz')
        banner_phase_wave(f3, clip, a3, -170.0 + ph_shift, cycles=cyc, axis='rz')
        # Subtle vertical flutter on the outer ribbon tip for extra silky realism!
        banner_phase_wave(f3, clip, a3 * .28, -135.0 + ph_shift, cycles=cyc, axis='ry')


def build_tran_tactical_grid(part, cx, cy, cz, normal_dir, up_dir, w=.68, h=.84, sc=1.0):
    """Build the glowing cyan Holographic Tactical Map / Bạch Đằng Radar Grid panel!"""
    c = Vector((cx, cy, cz))
    e_n = Vector(normal_dir).normalized()
    e_u = (Vector(up_dir) - Vector(up_dir).dot(e_n) * e_n).normalized()
    e_w = e_u.cross(e_n).normalized()  # Strictly right-handed: e_w × e_u == +e_n? Wait:
    # Check: e_w × e_u = (e_u × e_n) × e_u = +e_n! Wait: for oriented_prism(e1, e2, e3), e1×e2=+e3.
    # Let's pass (e_w, e_u, e_n): e_w × e_u == +e_n!
    ww, hh = w * sc, h * sc

    # Translucent glowing cyan holographic screen surface
    oriented_prism(part, ACCENT, c, e_w, e_u, e_n,
                   [(-.010 * sc, ww, hh), (.010 * sc, ww, hh)], chamfer_ratio=.08)

    # Outer glowing perimeter frame + reinforced corner brackets
    corners = [
        c - e_w * (ww * .5) - e_u * (hh * .5),
        c + e_w * (ww * .5) - e_u * (hh * .5),
        c + e_w * (ww * .5) + e_u * (hh * .5),
        c - e_w * (ww * .5) + e_u * (hh * .5),
    ]
    for a_p, b_p in zip(corners, corners[1:] + corners[:1]):
        part.rod(LAMP, tuple(a_p), tuple(b_p), .013 * sc, 5, .013 * sc)
    for cp in corners:
        orb(part, LAMP, tuple(cp), .022 * sc, 5, level=0)

    # Concentric tactical radar circles & targeting crosshairs (matches Detail Breakdown!)
    p_face = c + e_n * (.014 * sc)
    part.rod(LAMP, tuple(p_face - e_w * (ww * .44)), tuple(p_face + e_w * (ww * .44)),
             .008 * sc, 4, .008 * sc, level=1)
    part.rod(LAMP, tuple(p_face - e_u * (hh * .44)), tuple(p_face + e_u * (hh * .44)),
             .008 * sc, 4, .008 * sc, level=1)
    for r_ring, n_seg in ((.14 * sc, 10), (.26 * sc, 14)):
        for k in range(n_seg):
            a0 = k * (2 * pi / n_seg)
            a1 = (k + 1) * (2 * pi / n_seg)
            q0 = p_face + e_w * (r_ring * cos(a0)) + e_u * (r_ring * sin(a0))
            q1 = p_face + e_w * (r_ring * cos(a1)) + e_u * (r_ring * sin(a1))
            part.rod(LAMP, tuple(q0), tuple(q1), .008 * sc, 4, .008 * sc, level=1)
    # Central target lock pip + 4 Bạch Đằng ambush stake marker pips
    orb(part, LAMP, tuple(p_face), .024 * sc, 6, level=0)
    for dx_p, dy_p in ((-.16, .18), (.18, .12), (-.14, -.20), (.15, -.16)):
        orb(part, LAMP, tuple(p_face + e_w * (dx_p * sc) + e_u * (dy_p * sc)),
            .018 * sc, 5, level=0)


def build_tran_hung_dao_sword(part, p_grip, e_bl, sc=1.0, with_hand=True):
    """Build Trần Hưng Đạo's Razor-Sharp Vertical-Edge Bạch Đằng Plasma Straight Sword (Kiếm Đại Việt).
    e_bl points from hilt toward sword tip; flat sides face ±X so cutting edges lie vertically (Y–Z)!
    Returns p_tip world Vector.
    """
    e3 = e_bl.normalized()
    raw_flat = Vector((-1.0, 0.0, 0.0)) if abs(e3.x) < .85 else Vector((0.0, 1.0, 0.0))
    e_flat = (raw_flat - raw_flat.dot(e3) * e3).normalized()
    e_grd = e3.cross(e_flat).normalized()  # Strictly right-handed: e_flat × e_grd == +e3!

    # 1. Sculpted 5-Finger Armored Strategist Right Gauntlet locked solidly to the sword hilt!
    if with_hand:
        oriented_prism(part, DARK, p_grip + e_flat * (.016 * sc), e_flat, e_grd, e3,
                       [(-.082 * sc, .128 * sc, .138 * sc), (.082 * sc, .128 * sc, .138 * sc)],
                       chamfer_ratio=.22)
        oriented_prism(part, BONE, p_grip + e_flat * (.054 * sc), e_flat, e_grd, e3,
                       [(-.072 * sc, .054 * sc, .124 * sc), (.072 * sc, .054 * sc, .124 * sc)],
                       chamfer_ratio=.20)
        for k in range(4):
            sf = (-.054 + k * .036) * sc
            oriented_prism(part, DARK, p_grip + e3 * sf - e_flat * (.052 * sc), e_flat, e_grd, e3,
                           [(-.015 * sc, .044 * sc, .128 * sc), (.015 * sc, .044 * sc, .128 * sc)],
                           chamfer_ratio=.18)
        oriented_prism(part, BONE, p_grip + e3 * (.062 * sc) - e_grd * (.058 * sc), e_flat, e_grd, e3,
                       [(-.044 * sc, .048 * sc, .044 * sc), (.044 * sc, .040 * sc, .036 * sc)],
                       chamfer_ratio=.18)

    # 2. Ribbed Jian Hilt, Antique-Gold Pommel & Ornate Winged Crossguard with Cyan Gem!
    p_pom = p_grip - e3 * (.34 * sc)
    p_xg  = p_grip + e3 * (.14 * sc)
    part.rod(DARK, tuple(p_pom), tuple(p_xg), .038 * sc, 8, .038 * sc)
    for k in range(4):
        pr = p_grip - e3 * ((.06 + k * .065) * sc)
        part.rod(STEEL, tuple(pr - e3 * (.016 * sc)), tuple(pr + e3 * (.016 * sc)),
                 .045 * sc, 8, .045 * sc, level=1)
    part.rod(SILVER, tuple(p_pom - e3 * (.05 * sc)), tuple(p_pom + e3 * (.04 * sc)),
             .060 * sc, 8, .046 * sc)
    orb(part, LAMP, tuple(p_pom - e3 * (.065 * sc)), .034 * sc, 6, level=0)

    # Sculpted Curved Đại Việt Jian Crossguard + Central Glowing Cyan Diamond Gem!
    oriented_prism(part, STEEL, p_xg, e_flat, e_grd, e3,
                   [(-.046 * sc, .105 * sc, .52 * sc), (.046 * sc, .095 * sc, .46 * sc)],
                   chamfer_ratio=.18)
    oriented_prism(part, SILVER, p_xg + e3 * (.015 * sc), e_flat, e_grd, e3,
                   [(-.032 * sc, .118 * sc, .38 * sc), (.032 * sc, .110 * sc, .34 * sc)],
                   chamfer_ratio=.14, level=1)
    for sq in (-1, 1):
        part.rod(SILVER, tuple(p_xg + e_grd * (sq * .20 * sc)),
                 tuple(p_xg + e_grd * (sq * .30 * sc) + e3 * (.06 * sc)), .028 * sc, 6, .014 * sc, level=1)

    # Ornate Carved Steel Ricasso Collar & Glowing Cyan Diamond Jewel at Blade Root!
    p_ric0 = p_xg + e3 * (.04 * sc)
    p_ric1 = p_ric0 + e3 * (.30 * sc)
    oriented_prism(part, STEEL, (p_ric0 + p_ric1) * .5, e_flat, e_grd, e3,
                   [(-.15 * sc, .072 * sc, .20 * sc), (.15 * sc, .048 * sc, .13 * sc)],
                   chamfer_ratio=.16)
    oriented_prism(part, LAMP, p_ric0 + e3 * (.12 * sc), e_flat, e_grd, e3,
                   [(-.085 * sc, .084 * sc, .075 * sc), (.085 * sc, .076 * sc, .055 * sc)],
                   chamfer_ratio=.18)

    # 3. RAZOR-SHARP DOUBLE-EDGED TRANSLUCENT CYAN PLASMA BLADE (~1.86m total blade!)
    # Sleek, razor-thin profile (0.024m flat thickness) with bright glowing cyan central fuller & edges!
    p_b0 = p_ric0 + e3 * (.12 * sc)
    p_b1 = p_b0 + e3 * (1.34 * sc)
    p_tip = p_b1 + e3 * (.40 * sc)

    # Bright razor central ridge spine
    oriented_prism(part, BONE, (p_b0 + p_b1) * .5, e_flat, e_grd, e3,
                   [(-.67 * sc, .036 * sc, .056 * sc), (.67 * sc, .024 * sc, .036 * sc)],
                   chamfer_ratio=.16)
    oriented_prism(part, LAMP, (p_b0 + p_b1) * .5, e_flat, e_grd, e3,
                   [(-.65 * sc, .040 * sc, .028 * sc), (.65 * sc, .028 * sc, .018 * sc)],
                   chamfer_ratio=.10, level=1)
    # Sleek translucent cyan plasma double-edged main blade tapering into a needle spear-point!
    oriented_prism(part, ACCENT, (p_b0 + p_b1) * .5, e_flat, e_grd, e3,
                   [(-.67 * sc, .024 * sc, .175 * sc), (.67 * sc, .018 * sc, .135 * sc)],
                   chamfer_ratio=.12)
    oriented_prism(part, ACCENT, (p_b1 + p_tip) * .5, e_flat, e_grd, e3,
                   [(-.20 * sc, .018 * sc, .135 * sc), (.20 * sc, .006 * sc, .008 * sc)],
                   chamfer_ratio=.12)
    # Blazing continuous cyan razor cutting edges running down BOTH edges to the sharp tip!
    for se in (-1, 1):
        part.rod(LAMP, tuple(p_b0 + e_grd * (se * .088 * sc)),
                 tuple(p_b1 + e_grd * (se * .068 * sc)), .010 * sc, 5, .009 * sc, level=0)
        part.rod(LAMP, tuple(p_b1 + e_grd * (se * .068 * sc)),
                 tuple(p_tip), .009 * sc, 5, .004 * sc, level=0)
    part.rod(LAMP, tuple(p_b1), tuple(p_tip), .012 * sc, 5, .005 * sc, level=1)

    return p_tip


def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for downward arm segments."""
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_tran_arm_segments(arm, p_sh, p_elb, p_wrs, side_s):
    """Build Tran Dynasty 4-Tier Lamellar Pauldron & sleek gilded-white strategist arm."""
    orb(arm, DARK, tuple(p_sh), .20, 10)
    arm.rod(STEEL, (p_sh.x, p_sh.y - .18, p_sh.z), (p_sh.x, p_sh.y + .18, p_sh.z), .16, 10, .16, level=1)

    # 1. ICONIC 4-TIER TRAN DYNASTY GILDED LAMELLAR PAULDRON (Hero & Side Views!)
    # Circular antique-gold shoulder axle boss + 4 overlapping white-and-gold curved armor tiers!
    arm.rod(DARK, (side_s * .92, -.34, 3.52), (side_s * .92, -.44, 3.52), .17, 12, .15)
    arm.rod(SILVER, (side_s * .92, -.38, 3.52), (side_s * .92, -.46, 3.52), .115, 10, .105, level=1)
    arm.rod(SILVER, (side_s * .94, .00, 3.84), (side_s * 1.06, .00, 3.84), .24, 12, .22, level=1)

    tier_specs = [
        (0, 1.04, 3.84, .56, .74, .16, 20, BONE),
        (1, 1.18, 3.70, .60, .78, .15, 28, BONE),
        (2, 1.30, 3.54, .60, .78, .14, 36, BONE),
        (3, 1.38, 3.38, .56, .74, .13, 44, TEAM),  # Bottom royal-blue lamellar hem tier!
    ]
    for idx_t, ox, oz, tw, td, th, tilt_y, mat_t in tier_specs:
        slab(arm, mat_t, (side_s * ox, 0.0, oz), (tw, td, th),
             rot=(0, -side_s * tilt_y, 0), chamfer=.06)
        # Warm antique-gold lamellar trim bar along outer lower edge of each tier!
        slab(arm, SILVER, (side_s * (ox + .05), 0.0, oz - .045), (tw * .96, td * .98, .036),
             rot=(0, -side_s * tilt_y, 0), chamfer=.012, level=1)

    # 2. Collinear Upper Arm, Elbow Drum & Gilded Forearm Vambrace
    l_ua = (p_elb - p_sh).length
    e_ux, e_ufwd, e_ua, e_uout = build_arm_basis(p_sh, p_elb, side_s)
    arm.rod(DARK, tuple(p_sh), tuple(p_elb), .125, 10, .115)
    p_ua_mid = (p_sh + p_elb) * .5
    oriented_prism(arm, BONE, p_ua_mid + e_uout * .02, e_ux, e_ufwd, e_ua,
                   [(-l_ua * .36, .32, .34), (l_ua * .34, .28, .30)], chamfer_ratio=.18)

    arm.rod(DARK, (p_elb.x - .16, p_elb.y, p_elb.z), (p_elb.x + .16, p_elb.y, p_elb.z), .155, 12, .155)
    arm.rod(SILVER, (p_elb.x - .19, p_elb.y, p_elb.z), (p_elb.x + .19, p_elb.y, p_elb.z), .085, 10, .085, level=1)

    l_fa = (p_wrs - p_elb).length
    e_fx, e_ffwd, e_fa, e_fout = build_arm_basis(p_elb, p_wrs, side_s)
    arm.rod(DARK, tuple(p_elb), tuple(p_wrs), .115, 10, .100)
    p_fa_mid = (p_elb + p_wrs) * .5
    oriented_prism(arm, BONE, p_fa_mid, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .38, .34, .36), (l_fa * .38, .28, .30)], chamfer_ratio=.18)
    oriented_prism(arm, SILVER, p_fa_mid + e_fout * .16, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .30, .08, .22), (l_fa * .30, .07, .18)], chamfer_ratio=.14, level=1)
    oriented_prism(arm, TEAM, p_wrs - e_fa * .05, e_fx, e_ffwd, e_fa,
                   [(-.045, .30, .32), (.045, .26, .28)], chamfer_ratio=.16)
    return e_fx, e_ffwd, e_fa, e_fout


# ---------------------------------------------------------------------------
# 1. Noble, Handsome Trần Hưng Đạo Strategist Helmet + Sweeping Blue Plume
# ---------------------------------------------------------------------------

def build_noble_tran_helmet(m, torso):
    """Build Trần Hưng Đạo's handsome, regal Đại Việt General Helmet with gold diadem & blue plume."""
    head = m.part('Head', torso, (0.0, 0.0, 3.84))

    # Solid armored neck core seated naturally inside the gilded gorget collar
    head.rod(DARK, (0.0, .01, 3.72), (0.0, .01, 3.98), .19, 10, .17)

    # 1. Recessed Dark Inner Visor Mask & Sleek Refined V-Tapered Strategist Faceplate!
    slab(head, INK, (0.0, -.06, 4.10), (.34, .34, .32), chamfer=.08)
    # Smooth pearl-white ovoid helmet crown (handsome balanced proportions, zero boxy edges!)
    orb(head, BONE, (0.0, .03, 4.24), .245, 16)
    # Layered Rear Neck Curtain (3 overlapping curved white-gold lamellar neck plates!)
    for k, (zn, yn, wn) in enumerate(((4.10, .20, .42), (3.98, .24, .46), (3.86, .27, .48))):
        slab(head, BONE if k < 2 else TEAM, (0.0, yn, zn), (wn, .14, .12),
             rot=(18, 0, 0), chamfer=.045, level=1 if k == 1 else 2)
        slab(head, SILVER, (0.0, yn + .03, zn - .04), (wn * .98, .08, .030),
             rot=(18, 0, 0), chamfer=.01, level=1)

    # 2. NOBLE HANDSOME FACEPLATE: Crisp V-Chin, Refined Cheeks & Curved Glowing Cyan Eyes!
    # Tapered royal-blue & white noble chin/jawline (matches Hero & Detail right!)
    slab(head, BONE, (0.0, -.19, 3.96), (.22, .18, .20), rot=(16, 0, 0),
         chamfer=.055, taper=(.50, .74))
    slab(head, TEAM, (0.0, -.235, 3.94), (.11, .10, .16), rot=(16, 0, 0),
         chamfer=.03, taper=(.52, .72), level=1)

    # Continuous Sleek Glowing Cyan Curved V-Visor Eyes (sharp, intelligent strategist gaze!)
    for s in (-1, 1):
        p_e0 = Vector((s * .018, -.236, 4.102))
        p_e1 = Vector((s * .168, -.186, 4.152))
        v_e = p_e1 - p_e0
        e_e3 = v_e.normalized()
        e_e1 = Vector((0.0, -1.0, 0.0))
        e_e2 = e_e3.cross(e_e1).normalized()
        if e_e2.z < 0:
            e_e2 = -e_e2
            e_e1 = -e_e1
        oriented_prism(head, LAMP, (p_e0 + p_e1) * .5, e_e1, e_e2, e_e3,
                       [(-v_e.length * .50, .044, .042), (v_e.length * .50, .030, .014)],
                       chamfer_ratio=.14)
        # Sleek angled white cheek armor plates framing the jawline cleanly
        slab(head, BONE, (s * .128, -.145, 4.02), (.135, .20, .18),
             rot=(12, -s * 12, -s * 26), chamfer=.045, taper=(.72, .82))
        # Iconic 3-Tier Gilded Lamellar Cheek/Ear Flaps framing the General's helmet!
        for j, (zf, xf) in enumerate(((4.12, .205), (4.01, .225), (3.90, .240))):
            slab(head, BONE if j < 2 else TEAM, (s * xf, -.02, zf), (.085, .26, .095),
                 rot=(0, -s * 18, -s * 8), chamfer=.025, level=1 if j == 1 else 2)
            slab(head, SILVER, (s * (xf + .02), -.02, zf - .032), (.075, .26, .026),
                 rot=(0, -s * 18, -s * 8), chamfer=.008, level=1)

    # 3. REGAL GOLDEN V-DIADEM TIARA + CYAN BROW JEWEL + TWIN SWEPT PHOENIX CREST HORNS!
    # Warm antique-gold V-shaped brow crown sweeping cleanly over the cyan visor!
    p_d0 = Vector((0.0, -.252, 4.165))
    for s in (-1, 1):
        p_d1 = Vector((s * .215, -.145, 4.245))
        v_d = p_d1 - p_d0
        e_d3 = v_d.normalized()
        e_d1 = Vector((0.0, -1.0, 0.0))
        e_d2 = e_d3.cross(e_d1).normalized()
        if e_d2.z < 0:
            e_d2 = -e_d2
            e_d1 = -e_d1
        oriented_prism(head, SILVER, (p_d0 + p_d1) * .5, e_d1, e_d2, e_d3,
                       [(-v_d.length * .50, .068, .085), (v_d.length * .50, .052, .062)],
                       chamfer_ratio=.16)
        # Swept-upward regal dragon/phoenix wing crest horn on each side of the brow!
        p_w0 = Vector((s * .145, -.165, 4.27))
        p_w1 = Vector((s * .245, -.110, 4.44))
        p_w2 = Vector((s * .290, -.040, 4.56))
        for pa, pb, ra, rb in ((p_w0, p_w1, .046, .034), (p_w1, p_w2, .034, .010)):
            head.rod(BONE, tuple(pa), tuple(pb), ra, 8, rb)
            head.rod(SILVER, tuple(pa + Vector((0, -.018, -.012))),
                     tuple(pb + Vector((0, -.012, -.008))), ra * .62, 6, rb * .62, level=1)

    # Central Golden Teardrop Medallion & Glowing Cyan Gem right on the forehead!
    slab(head, SILVER, (0.0, -.250, 4.25), (.125, .075, .175), rot=(-14, 0, 0),
         chamfer=.03, taper=(.48, .72))
    orb(head, LAMP, (0.0, -.278, 4.24), .040, 10)

    # 4. FLOWING 6-SEGMENT COBALT-BLUE HORSEHAIR PONYTAIL PLUME ('PlumeTail')!
    plume = m.part('PlumeTail', head, (0.0, .02, 4.48))
    plume.rod(SILVER, (0.0, .00, 4.42), (0.0, .04, 4.52), .074, 10, .058)
    plume_pts = [
        (Vector((0.0, .04, 4.50)), .095, .095),
        (Vector((0.0, .12, 4.66)), .155, .145),
        (Vector((0.0, .28, 4.72)), .175, .155),
        (Vector((0.0, .46, 4.64)), .155, .135),
        (Vector((0.0, .60, 4.46)), .115, .100),
        (Vector((0.0, .72, 4.26)), .058, .052),
        (Vector((0.0, .82, 4.10)), .018, .016),
    ]
    e_px = Vector((1.0, 0.0, 0.0))
    for k in range(len(plume_pts) - 1):
        pa, wa, ha = plume_pts[k]
        pb, wb, hb = plume_pts[k + 1]
        v_p = pb - pa
        l_p = v_p.length
        e_ps = v_p.normalized()
        e_pu = e_ps.cross(e_px).normalized()  # Strictly right-handed: e_px × e_pu == +e_ps!
        oriented_prism(plume, TEAM, (pa + pb) * .5, e_px, e_pu, e_ps,
                       [(-l_p * .50 - .015, wa, ha), (l_p * .50 + .015, wb, hb)], chamfer_ratio=.22)

    waves(head, 'idle_loop', 'rz', 5.0)
    waves(plume, 'idle_loop', 'rx', 4.5)
    waves(plume, 'move_loop', 'rx', 13.0, cycles=2)
    plume.motion('skill_2', 'rx', [(0.00, 0.0), (.20, 20.0), (.78, 16.0), (1.00, 0.0)])
    head.motion('skill_2', 'rx', [(0.00, 0.0), (.20, -10.0), (.78, -10.0), (1.00, 0.0)])
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Tran Dynasty Lamellar Tassets, Flowing Admiral Coat Tails & Legs
# ---------------------------------------------------------------------------

def build_tran_legs(m, pelvis):
    """Build gilded lamellar hip armor, flowing general's coat tails & athletic strategist legs."""
    slab(pelvis, DARK, (0.0, 0.0, 2.26), (.92, .66, .42), chamfer=.10)
    slab(pelvis, BONE, (0.0, -.26, 2.24), (.44, .34, .46), chamfer=.09, taper=(.74, .82))
    slab(pelvis, SILVER, (0.0, -.36, 2.34), (.46, .14, .10), chamfer=.03, level=1)
    for s in (-1, 1):
        pelvis.rod(SILVER, (s * .28, -.32, 2.34), (s * .28, -.40, 2.34), .085, 10, .080, level=1)

    # 1. 4-Tier Layered Gilded Lamellar Front Apron ('FrontApron')!
    apron = m.part('FrontApron', pelvis, (0.0, -.32, 2.18))
    for k, (za, wa, mat_a) in enumerate(((2.02, .42, BONE), (1.84, .39, BONE),
                                         (1.66, .35, BONE), (1.50, .30, TEAM))):
        slab(apron, mat_a, (0.0, -.35 - k * .018, za), (wa, .09, .18), rot=(-8, 0, 0), chamfer=.03)
        slab(apron, SILVER, (0.0, -.38 - k * .018, za - .065), (wa * .98, .06, .035),
             rot=(-8, 0, 0), chamfer=.01, level=1)
    waves(apron, 'move_loop', 'rx', -10.0, cycles=2)
    apron.motion('fold', 'rx', [(0.00, 0.0), (.72, -26.0), (1.00, -26.0)])
    apron.motion('deploy', 'rx', [(0.00, -26.0), (.72, 0.0), (1.00, 0.0)])

    # 2. 4-Tier Layered Gilded Lamellar Side Hip Tassets + Flowing Admiral Coat Tails!
    for s, tag in ((-1, 'L'), (1, 'R')):
        tas = m.part('SideTasset' + tag, pelvis, (s * .52, -.02, 2.22))
        for k, (zt, ox, td, mat_t) in enumerate(((2.06, .58, .66, BONE), (1.88, .64, .68, BONE),
                                                 (1.70, .70, .70, BONE), (1.54, .75, .68, TEAM))):
            slab(tas, mat_t, (s * ox, -.02, zt), (.14, td, .18),
                 rot=(0, -s * 22, 0), chamfer=.035)
            slab(tas, SILVER, (s * (ox + .04), -.02, zt - .065), (.10, td * .98, .034),
                 rot=(0, -s * 22, 0), chamfer=.01, level=1)
        waves(tas, 'move_loop', 'rx', 6.0, cycles=2)

        # Flowing split white-and-cobalt General's Coat Tails sweeping behind legs (Back & Side Views!)
        coat = m.part('CoatTail' + tag, pelvis, (s * .38, .28, 2.16))
        slab(coat, BONE, (s * .58, .44, 1.38), (.68, .075, 1.56),
             rot=(16, -s * 14, -s * 18), chamfer=.035, taper=(1.28, .88))
        slab(coat, TEAM, (s * .66, .54, .66), (.84, .085, .14),
             rot=(16, -s * 14, -s * 18), chamfer=.025, level=1)
        slab(coat, SILVER, (s * .64, .52, .74), (.82, .088, .042),
             rot=(16, -s * 14, -s * 18), chamfer=.01, level=1)
        waves(coat, 'idle_loop', 'rx', 2.5)
        waves(coat, 'move_loop', 'rx', 10.0, cycles=2)
        coat.motion('skill_2', 'rx', [(0.00, 0.0), (.24, 12.0), (.78, 16.0), (1.00, 0.0)])
        coat.motion('fold', 'rx', [(0.00, 0.0), (.72, 24.0), (1.00, 24.0)])
        coat.motion('deploy', 'rx', [(0.00, 24.0), (.72, 0.0), (1.00, 0.0)])

    # 3. Athletic Heroic Strategist Legs (Hip ±0.48 -> Knee ±0.56 -> Armored Boots ±0.64)
    for s, label, phase in ((-1, 'L', 0.0), (1, 'R', .5)):
        hx, kx, fx = s * .48, s * .56, s * .64

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.16))
        hip.rod(DARK, (hx, 0.0, 2.16), (kx, -.04, 1.24), .22, 10, .20)
        p_th = Vector(((hx + kx) * .5, -.02, 1.70))
        slab(hip, BONE, (p_th.x + s * .02, -.04, 1.72), (.50, .58, .90),
             rot=(2, -s * 5, 0), chamfer=.13, taper=(.84, .88))
        slab(hip, SILVER, (p_th.x + s * .23, -.02, 1.70), (.12, .34, .50),
             rot=(2, -s * 5, 0), chamfer=.03, level=1)

        knee = m.part('Knee' + label, hip, (kx, -.04, 1.24))
        knee.rod(DARK, (kx - .22, -.02, 1.24), (kx + .22, -.02, 1.24), .21, 10, .21)
        # Sculpted White & Gold Diamond Strategist Knee Shield
        slab(knee, BONE, (kx, -.30, 1.26), (.40, .26, .48), chamfer=.08, taper=(.72, .84))
        slab(knee, SILVER, (kx, -.36, 1.10), (.30, .12, .14), chamfer=.03, level=1)
        slab(knee, TEAM, (kx, -.34, 1.40), (.24, .10, .12), chamfer=.02, level=1)

        knee.rod(DARK, (kx, 0.0, 1.20), (fx, .02, .24), .21, 10, .18)
        p_sh = Vector(((kx + fx) * .5, -.01, .72))
        slab(knee, BONE, (p_sh.x + s * .02, -.02, .72), (.48, .56, .90),
             rot=(-2, -s * 4, 0), chamfer=.12, taper=(.82, .86))
        slab(knee, TEAM, (p_sh.x + s * .22, .06, .66), (.15, .36, .48), chamfer=.04, level=1)
        slab(knee, BONE, (fx, -.02, .34), (.54, .56, .22), chamfer=.07, taper=(1.06, 1.06), level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .24))
        f_yaw = -s * 10.0
        slab(foot, BONE, (fx, -.06, .18), (.48, .64, .24), rot=(0, 0, f_yaw), chamfer=.07)
        slab(foot, TEAM, (fx, -.34, .14), (.40, .34, .16), rot=(0, 0, f_yaw), chamfer=.05, taper=(.76, .84))
        slab(foot, DARK, (fx, .20, .10), (.40, .36, .20), rot=(0, 0, f_yaw), chamfer=.04)
        slab(foot, DARK, (fx, -.38, .07), (.44, .34, .14), rot=(0, 0, f_yaw), chamfer=.04, level=1)

        if phase == 0.0:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, -24), (.50, 0), (.75, 22), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 22), (.50, 8), (.75, 34), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, 4), (.50, -4), (.75, -16), (1, -4)])
        else:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, 22), (.50, 0), (.75, -24), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 34), (.50, 8), (.75, 22), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, -16), (.50, -4), (.75, 4), (1, -4)])

        hip.motion('fold', 'rx', [(0.00, 0.0), (.18, -14.0), (.72, -68.0), (1.00, -68.0)])
        knee.motion('fold', 'rx', [(0.00, 0.0), (.18, 26.0), (.72, 118.0), (1.00, 118.0)])
        foot.motion('fold', 'rx', [(0.00, 0.0), (.18, -12.0), (.72, -50.0), (1.00, -50.0)])

        hip.motion('deploy', 'rx', [(0.00, -68.0), (.22, -64.0), (.76, -4.0), (1.00, 0.0)])
        knee.motion('deploy', 'rx', [(0.00, 118.0), (.22, 112.0), (.76, 8.0), (1.00, 0.0)])
        foot.motion('deploy', 'rx', [(0.00, -50.0), (.22, -48.0), (.76, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 3. Upper Body: Đông Sơn Chest Core, Twin Waving Flags, Sword & Holo Grid
# ---------------------------------------------------------------------------

def build_tran_upper_body(m, pelvis):
    """Build Torso, Noble Helm, Twin Continuously Waving Flags, Razor Sword & Tactical Holo Grid."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.46))

    # 1. HEROIC ĐẠI VIỆT CUIRASS, ĐÔNG SƠN SUNBURST CHEST CORE & TWIN THRUSTER BACKPACK!
    slab(torso, DARK, (0.0, 0.0, 2.74), (.78, .58, .56), chamfer=.09)
    for k in range(3):
        slab(torso, BONE, (0.0, -.26, 2.56 + k * .14), (.46 + k * .08, .18, .11),
             chamfer=.035, level=1)
        slab(torso, SILVER, (0.0, -.28, 2.51 + k * .14), (.42 + k * .08, .14, .028),
             chamfer=.01, level=1)
    slab(torso, DARK, (0.0, .02, 3.38), (1.36, .88, .86), chamfer=.16)
    slab(torso, BONE, (0.0, -.04, 3.42), (1.50, .94, .90), chamfer=.19, taper=(1.12, .92))
    slab(torso, SILVER, (0.0, -.02, 3.82), (1.28, .80, .18), chamfer=.09, level=1)
    slab(torso, BONE, (0.0, -.02, 3.88), (.74, .62, .16), chamfer=.09, taper=(.84, .88))
    for s in (-1, 1):
        slab(torso, BONE, (s * .46, -.40, 3.46), (.54, .28, .50),
             rot=(-8, -s * 12, -s * 14), chamfer=.08)
        # Subtle golden Đông Sơn radial accent ribs radiating from chest core
        slab(torso, SILVER, (s * .38, -.49, 3.56), (.26, .045, .036),
             rot=(0, -s * 24, -s * 14), level=1)
        slab(torso, SILVER, (s * .40, -.49, 3.30), (.24, .045, .036),
             rot=(0, s * 18, -s * 14), level=1)

    torso.rod(DARK, (0.0, -.44, 3.40), (0.0, -.56, 3.40), .28, 16, .26)
    torso.rod(SILVER, (0.0, -.48, 3.40), (0.0, -.58, 3.40), .24, 16, .22, level=1)
    orb(torso, LAMP, (0.0, -.57, 3.40), .19, 14)

    # Sleek Armored Backpack with Twin Angled Boost Thrusters & Twin Flagpole Mounts!
    slab(torso, BONE, (0.0, .62, 3.38), (.98, .48, .94), chamfer=.12, taper=(.88, .92))
    slab(torso, SILVER, (0.0, .85, 3.52), (.48, .08, .34), chamfer=.04, level=1)
    for s in (-1, 1):
        torso.rod(DARK, (s * .28, .66, 3.04), (s * .34, .90, 2.72), .19, 10, .15)
        torso.rod(LAMP, (s * .33, .88, 2.76), (s * .35, .92, 2.68), .095, 8, .075, level=0)

    # 2. NOBLE HANDSOME STRATÉGIST HELMET + GOLDEN DIADEM + SWEEPING BLUE PLUME
    build_noble_tran_helmet(m, torso)

    # 3. TWIN CONTINUOUSLY WAVING HOLOGRAPHIC COMMAND FLAGS ('FlagPoleL/R' -> 'FlagL/R1..3')!
    for s, tag in ((-1, 'R'), (1, 'L')):
        p_fb = (s * .44, .58, 3.68)
        p_ft = (s * 1.02, .94, 5.14)
        fpole, fl1, fl2, fl3 = build_tran_command_flag(
            m, torso, p_fb, p_ft, side_s=s, sc=1.0, prefix=f'{tag}_'
        )
        # Continuous traveling wave across ALL clips + dramatic overdrive whipping in 'skill_2'!
        animate_continuous_flag(
            fl1, fl2, fl3, side_s=s,
            extra_clips=[
                ('skill_1', 2, 11.0, 18.0, 24.0),
                ('skill_2', 3, 16.0, 25.0, 34.0),  # Hịch Tướng Sĩ: heroic intense banner flutter!
            ],
        )
        # Subtle dynamic pole flare during Hịch Tướng Sĩ ('skill_2') & fold/deploy!
        fpole.motion('skill_2', 'ry', [(0.00, 0.0), (.20, s * 14.0), (.80, s * 14.0), (1.00, 0.0)])
        fpole.motion('fold', 'ry', [(0.00, 0.0), (.76, -s * 18.0), (1.00, -s * 18.0)])
        fpole.motion('deploy', 'ry', [(0.00, -s * 18.0), (.76, s * 2.0), (1.00, 0.0)])

    m.part('TwinFlagsAuraOrigin', torso, (0.0, .74, 4.55))

    # 4. RIGHT ARM (-X) + 4-TIER LAMELLAR PAULDRON + RAZOR-SHARP BẠCH ĐẰNG PLASMA SWORD!
    sh_r = (-.98, 0.0, 3.64)
    arm_r = m.part('ArmR', torso, sh_r)
    p_sh_r = Vector((-1.02, 0.0, 3.54))
    p_elb_r = Vector((-1.22, -.06, 2.94))
    p_wrs_r = Vector((-1.36, -.26, 2.40))
    build_tran_arm_segments(arm_r, p_sh_r, p_elb_r, p_wrs_r, side_s=-1)

    # RAZOR-SHARP VERTICAL-EDGE BẠCH ĐẰNG SWORD pointing downward-forward (~29° off vertical!)
    sword = m.part('SwordPivot', arm_r, tuple(p_wrs_r))
    e_sw = Vector((-.26, -.44, -.86)).normalized()
    p_sw_tip = build_tran_hung_dao_sword(sword, p_wrs_r, e_sw, sc=1.0, with_hand=True)

    m.part('SwordTip', sword, tuple(p_sw_tip))
    m.part('GroundMuzzle', sword, tuple(p_sw_tip))

    # 5. LEFT ARM (+X) + 4-TIER LAMELLAR PAULDRON + HOLOGRAPHIC TACTICAL GRID EMITTER!
    sh_l = (.98, 0.0, 3.64)
    arm_l = m.part('ArmL', torso, sh_l)
    p_sh_l = Vector((1.02, 0.0, 3.54))
    p_elb_l = Vector((1.22, -.06, 2.94))
    p_wrs_l = Vector((1.34, -.26, 2.40))
    e_out_l, e_fwd_l, e_len_l, _ = build_tran_arm_segments(
        arm_l, p_sh_l, p_elb_l, p_wrs_l, side_s=1
    )

    # Sculpted 5-Finger Armored Left Strategist Fist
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

    # LEFT WRIST HOLOGRAPHIC TACTICAL GRID EMITTER ('HoloTacticalBoard')!
    p_fa_l = (p_elb_l + p_wrs_l) * .5
    p_emit = p_fa_l + e_out_l * .20
    # Sleek gold-and-steel projector pod mounted on outer left vambrace
    oriented_prism(arm_l, DARK, p_emit, e_out_l, e_fwd_l, e_len_l,
                   [(-.18, .09, .18), (.18, .08, .16)], chamfer_ratio=.16)
    oriented_prism(arm_l, SILVER, p_emit + e_out_l * .04, e_out_l, e_fwd_l, e_len_l,
                   [(-.12, .05, .14), (.12, .05, .12)], chamfer_ratio=.14, level=1)
    orb(arm_l, LAMP, tuple(p_emit + e_out_l * .07), .045, 8)

    # Glowing Translucent Cyan Tactical Radar Map projecting cleanly off the left vambrace!
    p_holo = p_emit + e_out_l * .18
    holo_board = m.part('HoloTacticalBoard', arm_l, tuple(p_holo))
    e_h_norm = (e_out_l * .94 + Vector((0.0, -.34, 0.0))).normalized()
    build_tran_tactical_grid(holo_board, p_holo.x, p_holo.y, p_holo.z,
                             normal_dir=e_h_norm, up_dir=Vector((0, 0, 1)),
                             w=.64, h=.82, sc=1.0)
    # Subtle breathing float on holo board + dramatic forward expansion in 'skill_1' (Bạch Đằng Grid)!
    waves(holo_board, 'idle_loop', 'x', .018)
    holo_board.motion('skill_1', 'x', [(0.00, 0.0), (.18, .16), (.82, .16), (1.00, 0.0)])
    holo_board.motion('skill_1', 'rz', [(0.00, 0.0), (.18, -32.0), (.82, -32.0), (1.00, 0.0)])
    holo_board.motion('skill_2', 'x', [(0.00, 0.0), (.20, .10), (.80, .10), (1.00, 0.0)])

    m.part('TacticalGridOrigin', holo_board, tuple(p_holo + e_h_norm * .08))
    m.part('AirMuzzle', holo_board, tuple(p_holo + e_h_norm * .08))

    # --- Commanding Strategist Combat, Bạch Đằng Grid, Hịch Tướng Sĩ & Transform Animations ---
    waves(arm_r, 'idle_loop', 'rx', 2.0)
    waves(arm_l, 'idle_loop', 'rx', -2.0)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 13), (.50, 0), (.75, -13), (1, 0)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -12), (.50, 0), (.75, 12), (1, 0)])

    # BASIC GROUND ATTACK: Crisp, precise edge-first diagonal strategist sword slash across -Y!
    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.20, -72.0), (.52, -38.0), (.82, -14.0), (1.00, 0.0)])
    arm_r.motion('fire_ground', 'rz', [(0.00, 0.0), (.20, -30.0), (.52, 52.0), (.82, 18.0), (1.00, 0.0)])
    sword.motion('fire_ground', 'rx', [(0.00, 0.0), (.20, -18.0), (.52, -28.0), (.82, -10.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -36.0), (.74, -30.0), (1.00, 0.0)])

    # BASIC AIR ATTACK: Elevates left tactical grid emitter & sword to launch skyward energy blade!
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.18, -110.0), (.78, -108.0), (1.00, 0.0)])
    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -88.0), (.60, -64.0), (1.00, 0.0)])

    # SKILL 1 — BẠCH ĐẰNG GRID (thd_bach_dang_grid):
    # Sweeps Left Wrist Holographic Tactical Grid dead-ahead to lock & summon Bạch Đằng stakes!
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.18, -86.0), (.82, -84.0), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rz', [(0.00, 0.0), (.18, -36.0), (.82, -36.0), (1.00, 0.0)])
    arm_r.motion('skill_1', 'rx', [(0.00, 0.0), (.22, -62.0), (.56, -42.0), (.82, -34.0), (1.00, 0.0)])
    arm_r.motion('skill_1', 'rz', [(0.00, 0.0), (.22, -20.0), (.56, 26.0), (.82, 16.0), (1.00, 0.0)])
    sword.motion('skill_1', 'rx', [(0.00, 0.0), (.22, -20.0), (.56, -34.0), (.82, -24.0), (1.00, 0.0)])

    # SKILL 2 — HỊCH TƯỚNG SĨ (thd_hich_tuong_si):
    # Raises gleaming Bạch Đằng Sword straight skyward in a heroic rallying salute!
    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.20, -148.0), (.80, -146.0), (1.00, 0.0)])
    arm_r.motion('skill_2', 'ry', [(0.00, 0.0), (.20, 14.0), (.80, 14.0), (1.00, 0.0)])
    sword.motion('skill_2', 'rx', [(0.00, 0.0), (.20, -28.0), (.80, -26.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.20, -56.0), (.80, -54.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'ry', [(0.00, 0.0), (.20, -22.0), (.80, -22.0), (1.00, 0.0)])

    # FULL TRANSFORM: Compact strategist crouch ('fold') & heroic rise ('deploy')
    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -16.0), (.78, -50.0), (1.00, -50.0)])
    sword.motion('fold', 'rx', [(0.00, 0.0), (.22, -12.0), (.78, -34.0), (1.00, -34.0)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -16.0), (.78, -46.0), (1.00, -46.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -50.0), (.24, -44.0), (.78, -4.0), (1.00, 0.0)])
    sword.motion('deploy', 'rx', [(0.00, -34.0), (.24, -30.0), (.78, -3.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -46.0), (.24, -40.0), (.78, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Trần Hưng Đạo Titan Assembly
# ---------------------------------------------------------------------------

def build_tran_hung_dao_titan(lod):
    m = Model('TranHungDaoTitan', 81, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.26))

    build_tran_legs(m, pelvis)
    build_tran_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .028)
    waves(pelvis, 'move_loop', 'z', .054, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.18, -.08), (.80, -.08), (1.00, 0.0)])
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.20, .06), (.80, .06), (1.00, 0.0)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.18), (.72, -1.06), (1.00, -1.06)])
    pelvis.motion('deploy', 'z', [(0.00, -1.06), (.22, -1.00), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='tran_hung_dao',
        build_fn=build_tran_hung_dao_titan,
        theme=TRAN_THEME,
        accent_cfg=TRAN_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )