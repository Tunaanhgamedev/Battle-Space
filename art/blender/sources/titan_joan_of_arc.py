"""Standalone Historical Titan: 06. Joan of Arc — Orleans Paladin Titan (Knight Armet Sculpt).
Strictly aligned to '06. JOAN OF ARC (ORLEANS PALADIN TITAN)' hero & 3-view turnaround sheet.
Key Fixes & Upgrades:
  - Sculpted Gothic Knight Armet Helmet (NO skull-like round sphere or skinny pole neck):
      * Seated low inside a flared armored gorget collar with a rear nape skirt.
      * Sleek elongated crown dome + central comb crest + fierce V-angled overhanging brow.
      * Flush recessed glowing cyan V-visor tucked neatly beneath the brow overhang.
      * Swept pointed cheek/bevor jaw plates meeting at a crisp prow + twin circular ear bosses.
      * Smooth 6-segment curved white-over-blue horsehair ponytail plume ('PlumeTail').
  - Vertical-Edge Paladin Greatsword, Zero-Detachment Banner Rig & Swept-Back Waving Banner.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.35m plume arch, ~4.96m banner spear tip).
"""
from pathlib import Path
from math import cos, sin, pi
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *

# Orleans Paladin palette: pearl white, royal French blue, champagne-gold trim (silver slot) & cyan
JOAN_THEME = {
    'ink': (.010, .015, .026),
    'dark': (.050, .064, .098),
    'steel': (.20, .25, .34),
    'silver': (.80, .69, .44),   # Warm champagne-gold metallic trim for Fleur-de-lis, guard & hems
    'bone': (.90, .92, .96),
    'team': (.08, .32, .80),
    'lamp': (.18, .95, 1.0),
}
# 4th material slot: radiant translucent cyan holographic plasma for Greatsword & Orleans Banner
JOAN_PLASMA = {
    'name': 'BS_JoanPlasma',
    'color': (.22, .93, 1.0),
    'metal': .06,
    'rough': .08,
    'alpha': .54,
    'emission': 3.5,
}
REF_IMAGE = 'Gemini_Generated_Image_7dc832b5c5054bac (1).png'

EXTRA_CLIPS = {
    'skill_1': (236, 36),
    'skill_2': (280, 48),
}


# ---------------------------------------------------------------------------
# Reusable Swept-Back Waving Banner & X-Wing Fin Builders (Shared with HQ)
# ---------------------------------------------------------------------------

def banner_phase_wave(part, clip, amp_deg, phase_deg, cycles=1):
    """Apply a seamless phase-shifted traveling wave along a hinged banner segment."""
    n = 16
    pts = []
    for k in range(n + 1):
        t = k / n
        ang = amp_deg * sin(2.0 * pi * cycles * t + phase_deg * pi / 180.0)
        pts.append((t, ang))
    part.motion(clip, 'rz', pts)


def _banner_strip(part, mat, pa, pb, h0, h1, sc=1.0, ov=.014):
    """Build a single right-handed curved cloth strip between pa and pb with vertical height h0->h1."""
    v = pb - pa
    l = v.length
    e_seg = v.normalized()
    e_z = Vector((0.0, 0.0, 1.0))
    e_up = (e_z - e_z.dot(e_seg) * e_seg).normalized()
    e_n = e_up.cross(e_seg).normalized()
    oriented_prism(
        part, mat, (pa + pb) * .5, e_n, e_up, e_seg,
        [(-l * .50 - ov * sc, .022 * sc, h0), (l * .50 + ov * sc, .020 * sc, h1)],
        chamfer_ratio=.08,
    )


def build_holographic_banner_flag(m, parent, px, py, z_bot, z_top, sc=1.0, prefix='', dir_x=1):
    """Build a 3-segment swept-back S-curve waving Holographic Banner of Orleans."""
    h_f = (z_top - z_bot)
    zc = (z_bot + z_top) * .5

    e_wind = Vector((dir_x * .72, .69, 0.0)).normalized()
    e_wave = Vector((dir_x * .69, -.72, 0.0)).normalized()
    e_z = Vector((0.0, 0.0, 1.0))
    base_c = Vector((px, py, zc))

    def c_pt(w_dist, lat_off, dz_off=0.0):
        return base_c + e_wind * (w_dist * sc) + e_wave * (lat_off * sc) + e_z * (dz_off * sc)

    p0 = c_pt(.03,  .00,  .00)
    p1 = c_pt(.28,  .11, -.02)
    p2 = c_pt(.54,  .06, -.05)
    p3 = c_pt(.81, -.09, -.09)
    p4 = c_pt(1.08, -.06, -.12)
    p5 = c_pt(1.36,  .08, -.16)
    p6 = c_pt(1.66,  .18, -.20)

    h0, h1, h2, h3, h4 = h_f, h_f * .99, h_f * .97, h_f * .95, h_f * .94

    f1 = m.part(f'{prefix}BannerFlag1', parent, tuple(p0))
    _banner_strip(f1, ACCENT, p0, p1, h0, h1, sc)
    _banner_strip(f1, ACCENT, p1, p2, h1, h2, sc)
    for st in (-1, 1):
        f1.rod(LAMP, tuple(p0 + e_z * (st * h0 * .5)), tuple(p1 + e_z * (st * h1 * .5)), .014 * sc, 6, .014 * sc)
        f1.rod(LAMP, tuple(p1 + e_z * (st * h1 * .5)), tuple(p2 + e_z * (st * h2 * .5)), .014 * sc, 6, .014 * sc)
    p_c1 = (p0 + p1) * .5
    f1.rod(LAMP, tuple(p_c1 - e_z * (h0 * .38)), tuple(p_c1 + e_z * (h0 * .38)), .011 * sc, 6, .011 * sc, level=1)
    orb(f1, LAMP, tuple(p1 + e_z * (h1 * .18)), .026 * sc, 6, level=0)
    orb(f1, LAMP, tuple(p1 - e_z * (h1 * .18)), .026 * sc, 6, level=0)

    f2 = m.part(f'{prefix}BannerFlag2', f1, tuple(p2))
    _banner_strip(f2, ACCENT, p2, p3, h2, h3, sc)
    _banner_strip(f2, ACCENT, p3, p4, h3, h4, sc)
    for st in (-1, 1):
        f2.rod(LAMP, tuple(p2 + e_z * (st * h2 * .5)), tuple(p3 + e_z * (st * h3 * .5)), .014 * sc, 6, .014 * sc)
        f2.rod(LAMP, tuple(p3 + e_z * (st * h3 * .5)), tuple(p4 + e_z * (st * h4 * .5)), .014 * sc, 6, .013 * sc)

    e_t2 = (p4 - p2).normalized()
    f2.rod(LAMP, tuple(p3 - e_z * (.24 * sc)), tuple(p3 + e_z * (.28 * sc)), .022 * sc, 6, .010 * sc)
    f2.rod(LAMP, tuple(p3 - e_t2 * (.12 * sc) - e_z * (.05 * sc)),
           tuple(p3 + e_t2 * (.12 * sc) - e_z * (.05 * sc)), .016 * sc, 6, .016 * sc, level=1)
    for sf in (-1, 1):
        f2.rod(LAMP, tuple(p3 - e_z * (.04 * sc)),
               tuple(p3 + e_t2 * (sf * .16 * sc) + e_z * (.16 * sc)), .016 * sc, 6, .011 * sc, level=1)
        f2.rod(LAMP, tuple(p3 + e_t2 * (sf * .16 * sc) + e_z * (.16 * sc)),
               tuple(p3 + e_t2 * (sf * .11 * sc) + e_z * (.02 * sc)), .013 * sc, 6, .009 * sc, level=0)

    f3 = m.part(f'{prefix}BannerFlag3', f2, tuple(p4))
    p_notch = p4 + (p5 - p4) * .45
    for st in (-1, 1):
        p4_l = p4 + e_z * (st * h4 * .25)
        p5_l = p5 + e_z * (st * h4 * .33)
        p6_t = p6 + e_z * (st * h4 * .43)
        _banner_strip(f3, ACCENT, p4_l, p5_l, h4 * .48, h4 * .34, sc)
        _banner_strip(f3, ACCENT, p5_l, p6_t, h4 * .34, .022 * sc, sc, ov=.010)
        f3.rod(LAMP, tuple(p4 + e_z * (st * h4 * .50)), tuple(p5 + e_z * (st * h4 * .49)), .013 * sc, 6, .012 * sc)
        f3.rod(LAMP, tuple(p5 + e_z * (st * h4 * .49)), tuple(p6_t), .012 * sc, 6, .006 * sc)
        f3.rod(LAMP, tuple(p_notch), tuple(p6_t), .011 * sc, 6, .006 * sc, level=1)

    return f1, f2, f3


def build_paladin_xwing_fin(m, parent, name, px, py, pz, side_s=1, up_s=1, sc=1.0):
    """Build one sleek white-and-cyan angled backpack stabilizer fin (4 total in an X-pattern)."""
    fin = m.part(name, parent, (px, py, pz))
    ang_deg = 48.0 if up_s > 0 else -42.0
    ar = ang_deg * pi / 180.0
    f_len = (1.06 if up_s > 0 else .74) * sc
    f_w = (.19 if up_s > 0 else .16) * sc

    e_dir = Vector((side_s * cos(ar), .22, sin(ar))).normalized()
    e_y = Vector((0.0, 1.0, 0.0))
    e_up = e_dir.cross(e_y).normalized()
    if e_up.z < 0:
        e_up = -e_up
    if e_up.cross(e_y).dot(e_dir) < 0:
        e_y = -e_y

    p0 = Vector((px, py, pz))
    p_mid = p0 + e_dir * (f_len * .52)
    oriented_prism(fin, BONE, p_mid, e_up, e_y, e_dir,
                   [(-f_len * .50, f_w, .085 * sc), (f_len * .50, f_w * .24, .030 * sc)],
                   chamfer_ratio=.16)
    oriented_prism(fin, DARK, p0 + e_dir * (f_len * .22), e_up, e_y, e_dir,
                   [(-f_len * .20, f_w * .94, .105 * sc), (f_len * .20, f_w * .76, .090 * sc)],
                   chamfer_ratio=.12, level=1)
    oriented_prism(fin, LAMP, p_mid + e_dir * (.04 * sc), e_up, e_y, e_dir,
                   [(-f_len * .34, f_w * .24, .100 * sc), (f_len * .34, f_w * .12, .048 * sc)],
                   chamfer_ratio=.08)
    return fin


def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for downward arm segments."""
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_sculpted_grip_hand(part, hx, hy, hz, side_s=1):
    """Build a slender armored gauntlet tightly gripping a vertical pole at (hx, hy, hz)."""
    slab(part, DARK, (hx + side_s * .034, hy + .012, hz), (.062, .105, .125), chamfer=.022)
    slab(part, BONE, (hx + side_s * .054, hy + .014, hz + .01), (.038, .096, .108), chamfer=.018)
    for k in range(4):
        fz = hz - .044 + k * .029
        slab(part, DARK, (hx, hy - .046, fz), (.106, .038, .024), chamfer=.007)
        slab(part, STEEL, (hx - side_s * .038, hy - .010, fz), (.034, .070, .022),
             chamfer=.006, level=1)
    slab(part, DARK, (hx - side_s * .028, hy - .030, hz + .056), (.078, .046, .028),
         rot=(0, side_s * 16, 0), chamfer=.008)
    slab(part, BONE, (hx + side_s * .014, hy - .042, hz + .060), (.042, .028, .024),
         rot=(0, side_s * 16, 0), chamfer=.006, level=1)


# ---------------------------------------------------------------------------
# 1. Refined Feminine Hips, Slender Legs & Flowing Orleans War-Skirt
# ---------------------------------------------------------------------------

def build_joan_legs(m, pelvis):
    """Build feminine hourglass hips, slender tapered knight legs & flowing royal-blue war-skirt."""
    slab(pelvis, DARK, (0.0, 0.0, 2.24), (.54, .44, .30), chamfer=.09)
    slab(pelvis, BONE, (0.0, -.16, 2.22), (.32, .24, .38), chamfer=.08, taper=(.66, .76))
    slab(pelvis, SILVER, (0.0, -.25, 2.34), (.36, .12, .08), chamfer=.03, level=1)
    slab(pelvis, BONE, (0.0, -.24, 2.12), (.24, .18, .22), rot=(10, 0, 0),
         chamfer=.05, taper=(.50, .70))

    for s in (-1, 1):
        slab(pelvis, BONE, (s * .38, -.02, 2.16), (.16, .48, .44),
             rot=(0, -s * 24, -s * 8), chamfer=.07, taper=(.84, .86))
        slab(pelvis, SILVER, (s * .41, -.02, 2.30), (.10, .42, .09),
             rot=(0, -s * 24, -s * 8), chamfer=.025, level=1)
        slab(pelvis, BONE, (s * .45, .02, 1.92), (.12, .42, .32),
             rot=(0, -s * 26, -s * 10), chamfer=.05, taper=(.82, .84), level=1)

    for s, tag in ((-1, 'L'), (1, 'R')):
        sk = m.part('Skirt' + tag, pelvis, (s * .40, .08, 2.16))
        slab(sk, TEAM, (s * .56, .22, 1.38), (.065, .56, 1.54),
             rot=(10, -s * 20, -s * 24), chamfer=.025, taper=(.95, 1.22))
        slab(sk, SILVER, (s * .68, .30, .64), (.072, .64, .085),
             rot=(10, -s * 20, -s * 24), chamfer=.02, level=1)
        waves(sk, 'idle_loop', 'ry', -s * 2.5)
        waves(sk, 'move_loop', 'rx', 9.0, cycles=2)
        sk.motion('skill_2', 'ry', [(0.00, 0.0), (.24, -s * 14.0), (.60, -s * 18.0), (1.00, 0.0)])
        sk.motion('fold', 'ry', [(0.00, 0.0), (.74, -s * 20.0), (1.00, -s * 20.0)])
        sk.motion('deploy', 'ry', [(0.00, -s * 20.0), (.74, 0.0), (1.00, 0.0)])

    sk_front = m.part('SkirtFront', pelvis, (0.0, -.24, 2.12))
    slab(sk_front, TEAM, (0.0, -.30, 1.62), (.26, .052, .90), rot=(-10, 0, 0),
         chamfer=.025, taper=(.54, .82))
    slab(sk_front, SILVER, (0.0, -.38, 1.20), (.18, .06, .11), rot=(-10, 0, 0),
         chamfer=.02, taper=(.46, .82), level=1)
    waves(sk_front, 'move_loop', 'rx', -10.0, cycles=2)
    sk_front.motion('fold', 'rx', [(0.00, 0.0), (.74, -26.0), (1.00, -26.0)])
    sk_front.motion('deploy', 'rx', [(0.00, -26.0), (.74, 0.0), (1.00, 0.0)])

    sk_back = m.part('SkirtBack', pelvis, (0.0, .26, 2.14))
    slab(sk_back, TEAM, (0.0, .48, 1.34), (.82, .07, 1.56), rot=(15, 0, 0),
         chamfer=.035, taper=(1.36, .88))
    slab(sk_back, SILVER, (0.0, .70, .60), (1.04, .08, .09), rot=(15, 0, 0),
         chamfer=.02, level=1)
    waves(sk_back, 'idle_loop', 'rx', 2.2)
    waves(sk_back, 'move_loop', 'rx', 8.5, cycles=2)

    for s, label, phase in ((-1, 'L', 0.0), (1, 'R', .5)):
        hx, kx, fx = s * .28, s * .33, s * .36

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.12))
        hip.rod(DARK, (hx, 0.0, 2.12), (kx, -.02, 1.18), .135, 10, .115)
        p_th = Vector(((hx + kx) * .5, -.02, 1.66))
        slab(hip, BONE, (p_th.x + s * .01, -.02, 1.72), (.34, .38, .82),
             rot=(2, -s * 4, 0), chamfer=.12, taper=(.72, .76))
        slab(hip, SILVER, (p_th.x + s * .14, -.01, 1.70), (.07, .22, .42),
             rot=(2, -s * 4, 0), chamfer=.025, level=1)

        knee = m.part('Knee' + label, hip, (kx, -.02, 1.18))
        knee.rod(DARK, (kx - .11, -.01, 1.18), (kx + .11, -.01, 1.18), .115, 10, .115)
        slab(knee, BONE, (kx, -.17, 1.20), (.21, .16, .34), chamfer=.07, taper=(.56, .76))
        slab(knee, SILVER, (kx, -.20, 1.07), (.16, .09, .10), chamfer=.02, level=1)

        knee.rod(DARK, (kx, 0.0, 1.14), (fx, .01, .22), .115, 10, .092)
        p_sh = Vector(((kx + fx) * .5, -.01, .70))
        slab(knee, BONE, (p_sh.x + s * .01, .01, .72), (.29, .34, .84),
             rot=(-2, -s * 3, 0), chamfer=.11, taper=(.64, .68))
        slab(knee, SILVER, (p_sh.x, -.15, .84), (.16, .08, .20), chamfer=.03, level=1)
        slab(knee, TEAM, (p_sh.x + s * .12, .05, .64), (.08, .20, .38), chamfer=.03, level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .22))
        f_yaw = -s * 10.0
        slab(foot, BONE, (fx, -.06, .15), (.23, .40, .16), rot=(0, 0, f_yaw), chamfer=.06)
        slab(foot, BONE, (fx, -.28, .075), (.18, .26, .13), rot=(0, 0, f_yaw),
             chamfer=.05, taper=(.44, .68))
        slab(foot, DARK, (fx, .13, .085), (.13, .14, .17), rot=(0, 0, f_yaw), chamfer=.03)
        slab(foot, DARK, (fx, -.04, .045), (.16, .16, .07), rot=(0, 0, f_yaw), level=1)

        if phase == 0.0:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, -24), (.50, 0), (.75, 22), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 6), (.25, 20), (.50, 6), (.75, 36), (1, 6)])
            foot.motion('move_loop', 'rx', [(0, -3), (.25, 4), (.50, -3), (.75, -18), (1, -3)])
        else:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, 22), (.50, 0), (.75, -24), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 6), (.25, 36), (.50, 6), (.75, 20), (1, 6)])
            foot.motion('move_loop', 'rx', [(0, -3), (.25, -18), (.50, -3), (.75, 4), (1, -3)])

        hip.motion('fold', 'rx', [(0.00, 0.0), (.18, -14.0), (.74, -64.0), (1.00, -64.0)])
        knee.motion('fold', 'rx', [(0.00, 0.0), (.18, 26.0), (.74, 114.0), (1.00, 114.0)])
        foot.motion('fold', 'rx', [(0.00, 0.0), (.18, -12.0), (.74, -50.0), (1.00, -50.0)])

        hip.motion('deploy', 'rx', [(0.00, -64.0), (.20, -58.0), (.78, -3.0), (1.00, 0.0)])
        knee.motion('deploy', 'rx', [(0.00, 114.0), (.20, 106.0), (.78, 6.0), (1.00, 0.0)])
        foot.motion('deploy', 'rx', [(0.00, -50.0), (.20, -48.0), (.78, -3.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Refined Feminine Cuirass, Gothic Knight Armet, Vertical Sword & Banner
# ---------------------------------------------------------------------------

def build_joan_upper_body(m, pelvis):
    """Build Hourglass Paladin Torso, Gothic Knight Armet, 4 X-Wings, Vertical Sword & Banner."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.40))

    # 1. CINCHED HOURGLASS WAIST & SCULPTED FEMININE KNIGHT CUIRASS
    slab(torso, DARK, (0.0, 0.0, 2.66), (.36, .34, .54), chamfer=.09)
    for k, (zw, ww, dw) in enumerate(((2.52, .34, .36), (2.68, .38, .38), (2.84, .46, .42))):
        slab(torso, BONE, (0.0, -.04, zw), (ww, dw, .16), chamfer=.06, taper=(.86, .92))
        slab(torso, TEAM, (0.0, .06, zw), (ww * .82, dw * .72, .12), chamfer=.04, level=1)

    slab(torso, BONE, (0.0, .02, 3.22), (.78, .54, .58), chamfer=.18, taper=(1.12, .86))
    for s in (-1, 1):
        orb(torso, BONE, (s * .18, -.20, 3.16), .205, 14)
        slab(torso, SILVER, (s * .23, -.20, 3.36), (.26, .14, .065),
             rot=(-14, -s * 16, -s * 12), chamfer=.025, level=1)
    # Raised Flared Knight Gorget Collar cradling the helmet chin & neck seamlessly!
    slab(torso, BONE, (0.0, -.01, 3.51), (.50, .46, .20), chamfer=.10, taper=(.84, .86))
    slab(torso, SILVER, (0.0, -.08, 3.58), (.40, .34, .065), chamfer=.04, level=1)
    torso.rod(DARK, (0.0, -.26, 3.32), (0.0, -.36, 3.32), .145, 14, .125)
    torso.rod(SILVER, (0.0, -.30, 3.32), (0.0, -.37, 3.32), .125, 14, .110, level=1)
    orb(torso, LAMP, (0.0, -.36, 3.32), .095, 12)

    # Compact Sleek Thruster Backpack + 4 Articulated X-Wing Stabilizer Fins
    slab(torso, BONE, (0.0, .40, 3.24), (.58, .34, .68), chamfer=.10, taper=(.86, .90))
    slab(torso, SILVER, (0.0, .55, 3.36), (.34, .07, .26), chamfer=.03, level=1)
    for s in (-1, 1):
        torso.rod(DARK, (s * .18, .44, 2.94), (s * .21, .56, 2.68), .125, 10, .095)
        torso.rod(LAMP, (s * .20, .54, 2.71), (s * .22, .58, 2.65), .07, 8, .05, level=0)

    for s, tag in ((-1, 'L'), (1, 'R')):
        w_top = build_paladin_xwing_fin(m, torso, f'WingTop{tag}', s * .28, .50, 3.48, side_s=s, up_s=1, sc=1.0)
        w_bot = build_paladin_xwing_fin(m, torso, f'WingBot{tag}', s * .26, .50, 3.04, side_s=s, up_s=-1, sc=1.0)
        for wf, amp in ((w_top, 4.0), (w_bot, 3.0)):
            waves(wf, 'idle_loop', 'rz', s * amp)
            waves(wf, 'move_loop', 'rz', s * (amp * 1.6), cycles=2)
            wf.motion('skill_1', 'rz', [(0.00, 0.0), (.24, -s * 16.0), (.74, -s * 12.0), (1.00, 0.0)])
            wf.motion('skill_2', 'rz', [(0.00, 0.0), (.22, -s * 24.0), (.82, -s * 22.0), (1.00, 0.0)])
            wf.motion('fold', 'rz', [(0.00, 0.0), (.76, s * 42.0), (1.00, s * 42.0)])
            wf.motion('deploy', 'rz', [(0.00, s * 42.0), (.76, -s * 4.0), (1.00, 0.0)])

    # 2. SCULPTED GOTHIC KNIGHT ARMET HELMET + SMOOTH CURVED PONYTAIL PLUME!
    # Seated low & snug inside the gorget (z = 3.58..4.08) — NO round skull ball or long stick neck!
    head = m.part('Head', torso, (0.0, 0.0, 3.58))
    # Short armored neck core tucked snugly inside the gorget & rear nape guard
    head.rod(DARK, (0.0, .01, 3.46), (0.0, .01, 3.68), .122, 10, .112)
    # Recessed inner dark visor mask (only visible through the narrow knight visor slit!)
    slab(head, DARK, (0.0, -.02, 3.84), (.27, .31, .25), chamfer=.07)

    # Elongated aerodynamic knight armet crown dome + swept comb ridge + rear nape skirt
    slab(head, BONE, (0.0, .03, 3.96), (.34, .46, .24), rot=(-10, 0, 0),
         chamfer=.10, taper=(.78, .82))
    slab(head, BONE, (0.0, .00, 4.06), (.11, .40, .10), rot=(-14, 0, 0),
         chamfer=.035, taper=(.64, .74))
    slab(head, SILVER, (0.0, -.12, 4.04), (.052, .18, .058), rot=(-22, 0, 0),
         chamfer=.016, level=1)
    slab(head, BONE, (0.0, .19, 3.76), (.32, .18, .26), rot=(22, 0, 0),
         chamfer=.06, taper=(1.06, .84))
    slab(head, TEAM, (0.0, .23, 3.68), (.26, .12, .10), rot=(22, 0, 0),
         chamfer=.03, level=1)

    # Fierce V-angled overhanging brow hood + recessed flush glowing cyan V-visor slit!
    for s in (-1, 1):
        slab(head, BONE, (s * .09, -.13, 3.93), (.20, .20, .095),
             rot=(-16, s * 14, -s * 24), chamfer=.025)
        slab(head, SILVER, (s * .09, -.15, 3.90), (.18, .12, .030),
             rot=(-16, s * 14, -s * 24), chamfer=.010, level=1)
        # Flush cyan visor tucked neatly UNDER the brow overhang (never poking out in front!)
        slab(head, LAMP, (s * .068, -.165, 3.855), (.135, .068, .036),
             rot=(-6, s * 10, -s * 26), chamfer=.010)

    # Pointed Armet Bevor / Faceguard (crisp central prow + swept cheek plates + ear hinge bosses!)
    slab(head, BONE, (0.0, -.17, 3.74), (.11, .16, .18), rot=(18, 0, 0),
         chamfer=.035, taper=(.48, .72))
    for s in (-1, 1):
        slab(head, BONE, (s * .115, -.075, 3.76), (.16, .24, .18),
             rot=(14, -s * 12, -s * 28), chamfer=.045, taper=(.74, .82))
        slab(head, DARK, (s * .06, -.15, 3.66), (.075, .095, .055),
             rot=(14, 0, -s * 20), chamfer=.014, level=1)
        # Signature circular medieval-mecha visor hinge ear bosses!
        head.rod(DARK, (s * .15, .02, 3.85), (s * .20, .02, 3.85), .074, 10, .068)
        head.rod(SILVER, (s * .18, .02, 3.85), (s * .215, .02, 3.85), .056, 10, .050, level=1)
        head.rod(BONE, (s * .205, .02, 3.85), (s * .224, .02, 3.85), .036, 8, .032, level=1)

    # Smooth 6-Segment Sweeping Arched White-over-Blue Ponytail Plume ('PlumeTail')!
    plume = m.part('PlumeTail', head, (0.0, .07, 4.08))
    plume.rod(SILVER, (0.0, .06, 4.04), (0.0, .09, 4.13), .072, 10, .058)
    plume_pts = [
        (Vector((0.0, .08, 4.11)), .095, .095),
        (Vector((0.0, .14, 4.28)), .165, .155),
        (Vector((0.0, .27, 4.35)), .195, .170),
        (Vector((0.0, .43, 4.26)), .180, .155),
        (Vector((0.0, .55, 4.06)), .140, .120),
        (Vector((0.0, .63, 3.84)), .085, .075),
        (Vector((0.0, .74, 3.66)), .020, .018),
    ]
    e_px = Vector((1.0, 0.0, 0.0))
    for k in range(len(plume_pts) - 1):
        pa, wa, ha = plume_pts[k]
        pb, wb, hb = plume_pts[k + 1]
        v_p = pb - pa
        l_p = v_p.length
        e_ps = v_p.normalized()
        e_pu = e_ps.cross(e_px).normalized()  # Strictly right-handed (e_px × e_pu == +e_ps) & points inner-down!
        p_mid = (pa + pb) * .5
        # Flowing pearl-white upper crest hair
        oriented_prism(plume, BONE, p_mid, e_px, e_pu, e_ps,
                       [(-l_p * .50 - .015, wa, ha), (l_p * .50 + .015, wb, hb)], chamfer_ratio=.22)
        # Royal-blue under-layer hugging the inner concave side of the flowing ponytail!
        if k >= 1:
            oriented_prism(plume, TEAM, p_mid + e_pu * .042, e_px, e_pu, e_ps,
                           [(-l_p * .50 - .012, wa * .78, ha * .62),
                            ( l_p * .50 + .012, wb * .78, hb * .62)],
                           chamfer_ratio=.20, level=1 if k < 4 else 0)

    waves(plume, 'idle_loop', 'rx', 4.5)
    waves(plume, 'move_loop', 'rx', 14.0, cycles=2)
    plume.motion('skill_1', 'rx', [(0.00, 0.0), (.24, 18.0), (.56, 26.0), (1.00, 0.0)])
    plume.motion('skill_2', 'rx', [(0.00, 0.0), (.24, 22.0), (.78, 16.0), (1.00, 0.0)])

    waves(head, 'idle_loop', 'rz', 5.5)
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.80, -.10), (1.00, -.10)])
    head.motion('deploy', 'z', [(0.00, -.10), (.22, -.08), (.78, .02), (1.00, 0.0)])

    # 3. RIGHT ARM (-X = character's right) + VERTICAL-EDGE PALADIN GREATSWORD
    sh_r = (-.54, 0.0, 3.34)
    arm_r = m.part('ArmR', torso, sh_r)
    orb(arm_r, BONE, (-.64, 0.0, 3.38), .22, 12)
    slab(arm_r, BONE, (-.72, 0.0, 3.40), (.36, .46, .26), rot=(0, 26, 0), chamfer=.10, taper=(.80, .86))
    slab(arm_r, TEAM, (-.78, 0.0, 3.30), (.32, .44, .12), rot=(0, 30, 0), chamfer=.05)
    slab(arm_r, SILVER, (-.68, 0.0, 3.52), (.30, .42, .065), rot=(0, 20, 0), chamfer=.025, level=1)
    arm_r.rod(SILVER, (-.56, -.20, 3.28), (-.56, -.29, 3.28), .105, 12, .092)
    arm_r.rod(DARK, (-.56, -.22, 3.28), (-.56, -.31, 3.28), .060, 10, .054, level=1)

    p_sh_r = Vector((-.58, 0.0, 3.24))
    p_elb_r = Vector((-.78, -.03, 2.76))
    p_wrs_r = Vector((-.94, -.18, 2.34))
    l_ua_r = (p_elb_r - p_sh_r).length
    e_ux, e_uf, e_ul, _ = build_arm_basis(p_sh_r, p_elb_r, side_s=-1)
    arm_r.rod(DARK, tuple(p_sh_r), tuple(p_elb_r), .088, 10, .080)
    oriented_prism(arm_r, BONE, (p_sh_r + p_elb_r) * .5, e_ux, e_uf, e_ul,
                   [(-l_ua_r * .36, .20, .22), (l_ua_r * .34, .18, .20)], chamfer_ratio=.20)
    arm_r.rod(DARK, (p_elb_r.x - .11, p_elb_r.y, p_elb_r.z), (p_elb_r.x + .11, p_elb_r.y, p_elb_r.z),
              .105, 10, .105)
    l_fa_r = (p_wrs_r - p_elb_r).length
    e_fx, e_ff, e_fl, _ = build_arm_basis(p_elb_r, p_wrs_r, side_s=-1)
    arm_r.rod(DARK, tuple(p_elb_r), tuple(p_wrs_r), .082, 10, .074)
    oriented_prism(arm_r, BONE, (p_elb_r + p_wrs_r) * .5, e_fx, e_ff, e_fl,
                   [(-l_fa_r * .36, .20, .21), (l_fa_r * .36, .17, .18)], chamfer_ratio=.20)
    oriented_prism(arm_r, SILVER, p_wrs_r - e_fl * .05, e_fx, e_ff, e_fl,
                   [(-.035, .19, .20), (.035, .17, .18)], chamfer_ratio=.16, level=1)

    sword = m.part('SwordPivot', arm_r, tuple(p_wrs_r))
    e_bl = Vector((-.24, -.46, -.85)).normalized()
    raw_flat = Vector((-1.0, 0.0, 0.0))
    e_flat = (raw_flat - raw_flat.dot(e_bl) * e_bl).normalized()
    e_grd = e_bl.cross(e_flat).normalized()
    p_grip = p_wrs_r + e_bl * .03

    oriented_prism(sword, DARK, p_grip + e_flat * .016, e_flat, e_grd, e_bl,
                   [(-.076, .112, .122), (.076, .112, .122)], chamfer_ratio=.22)
    oriented_prism(sword, BONE, p_grip + e_flat * .048, e_flat, e_grd, e_bl,
                   [(-.066, .048, .110), (.066, .048, .110)], chamfer_ratio=.20)
    for k in range(4):
        s_f = -.048 + k * .032
        oriented_prism(sword, DARK, p_grip + e_bl * s_f - e_flat * .046, e_flat, e_grd, e_bl,
                       [(-.013, .038, .114), (.013, .038, .114)], chamfer_ratio=.18)
    oriented_prism(sword, BONE, p_grip + e_bl * .056 - e_grd * .052, e_flat, e_grd, e_bl,
                   [(-.042, .044, .040), (.042, .038, .034)], chamfer_ratio=.18)

    p_pom = p_grip - e_bl * .32
    p_xg = p_grip + e_bl * .13
    sword.rod(DARK, tuple(p_pom), tuple(p_xg), .035, 8, .035)
    sword.rod(SILVER, tuple(p_pom - e_bl * .04), tuple(p_pom + e_bl * .04), .054, 8, .044, level=1)
    orb(sword, LAMP, tuple(p_pom - e_bl * .06), .038, 8, level=0)
    oriented_prism(sword, SILVER, p_xg, e_flat, e_grd, e_bl,
                   [(-.042, .096, .54), (.042, .088, .48)], chamfer_ratio=.18)
    oriented_prism(sword, LAMP, p_xg + e_bl * .02, e_flat, e_grd, e_bl,
                   [(-.048, .11, .10), (.048, .11, .10)], chamfer_ratio=.14)
    for sq in (-1, 1):
        sword.rod(SILVER, tuple(p_xg + e_grd * (sq * .20)),
                  tuple(p_xg + e_grd * (sq * .33) + e_bl * .08), .030, 6, .015, level=1)

    p_sb0 = p_xg + e_bl * .05
    p_sb1 = p_sb0 + e_bl * 1.44
    p_sb_tip = p_sb1 + e_bl * .42
    oriented_prism(sword, BONE, (p_sb0 + p_sb1) * .5, e_flat, e_grd, e_bl,
                   [(-.72, .048, .098), (.72, .032, .058)], chamfer_ratio=.16)
    oriented_prism(sword, SILVER, (p_sb1 + p_sb_tip) * .5, e_flat, e_grd, e_bl,
                   [(-.21, .032, .058), (.21, .008, .008)], chamfer_ratio=.16, level=1)
    oriented_prism(sword, ACCENT, (p_sb0 + p_sb1) * .5, e_flat, e_grd, e_bl,
                   [(-.72, .030, .24), (.72, .022, .20)], chamfer_ratio=.18)
    oriented_prism(sword, ACCENT, (p_sb1 + p_sb_tip) * .5, e_flat, e_grd, e_bl,
                   [(-.21, .022, .20), (.21, .008, .010)], chamfer_ratio=.18)
    for se in (-1, 1):
        sword.rod(LAMP, tuple(p_sb0 + e_grd * (se * .120)), tuple(p_sb1 + e_grd * (se * .100)),
                  .012, 6, .011, level=0)
        sword.rod(LAMP, tuple(p_sb1 + e_grd * (se * .100)), tuple(p_sb_tip),
                  .011, 6, .005, level=0)

    m.part('SwordTip', sword, tuple(p_sb_tip))
    m.part('SlashOrigin', torso, (0.0, -1.55, 2.78))
    m.part('GroundMuzzle', sword, tuple(p_sb_tip))

    # 4. LEFT ARM (+X = character's left) + FIXED ZERO-DETACHMENT ORLEANS BANNER RIG
    sh_l = (.54, 0.0, 3.34)
    arm_l = m.part('ArmL', torso, sh_l)
    orb(arm_l, BONE, (.64, 0.0, 3.38), .22, 12)
    slab(arm_l, BONE, (.72, 0.0, 3.40), (.36, .46, .26), rot=(0, -26, 0), chamfer=.10, taper=(.80, .86))
    slab(arm_l, TEAM, (.78, 0.0, 3.30), (.32, .44, .12), rot=(0, -30, 0), chamfer=.05)
    slab(arm_l, SILVER, (.68, 0.0, 3.52), (.30, .42, .065), rot=(0, -20, 0), chamfer=.025, level=1)
    arm_l.rod(SILVER, (.56, -.20, 3.28), (.56, -.29, 3.28), .105, 12, .092)
    arm_l.rod(DARK, (.56, -.22, 3.28), (.56, -.31, 3.28), .060, 10, .054, level=1)

    p_sh_l = Vector((.58, 0.0, 3.24))
    p_elb_l = Vector((.82, -.04, 2.86))
    p_wrs_l = Vector((1.14, -.24, 3.04))
    l_ua_l = (p_elb_l - p_sh_l).length
    e_ux, e_uf, e_ul, _ = build_arm_basis(p_sh_l, p_elb_l, side_s=1)
    arm_l.rod(DARK, tuple(p_sh_l), tuple(p_elb_l), .088, 10, .080)
    oriented_prism(arm_l, BONE, (p_sh_l + p_elb_l) * .5, e_ux, e_uf, e_ul,
                   [(-l_ua_l * .36, .20, .22), (l_ua_l * .34, .18, .20)], chamfer_ratio=.20)
    arm_l.rod(DARK, (p_elb_l.x - .11, p_elb_l.y, p_elb_l.z), (p_elb_l.x + .11, p_elb_l.y, p_elb_l.z),
              .105, 10, .105)

    v_fa_l = p_wrs_l - p_elb_l
    l_fa_l = v_fa_l.length
    e_fl_l = v_fa_l.normalized()
    e_fu_l = (Vector((0, 0, 1)) - Vector((0, 0, 1)).dot(e_fl_l) * e_fl_l).normalized()
    e_fs_l = e_fu_l.cross(e_fl_l).normalized()
    arm_l.rod(DARK, tuple(p_elb_l), tuple(p_wrs_l), .082, 10, .074)
    oriented_prism(arm_l, BONE, (p_elb_l + p_wrs_l) * .5, e_fs_l, e_fu_l, e_fl_l,
                   [(-l_fa_l * .36, .20, .21), (l_fa_l * .36, .17, .18)], chamfer_ratio=.20)
    oriented_prism(arm_l, SILVER, p_wrs_l - e_fl_l * .05, e_fs_l, e_fu_l, e_fl_l,
                   [(-.035, .19, .20), (.035, .17, .18)], chamfer_ratio=.16, level=1)

    bx, by, bz_g = p_wrs_l.x, p_wrs_l.y, p_wrs_l.z
    build_sculpted_grip_hand(arm_l, bx, by, bz_g, side_s=1)

    banner = m.part('BannerPivot', arm_l, (bx, by, bz_g))
    pole = m.part('BannerPoleSlide', banner, (bx, by, bz_g))

    pole.rod(DARK, (bx, by, .22), (bx, by, 4.38), .040, 10, .040)
    pole.rod(SILVER, (bx, by, bz_g - .18), (bx, by, bz_g + .18), .048, 10, .048, level=1)
    pole.rod(SILVER, (bx, by, .20), (bx, by, .28), .066, 8, .052, level=1)
    pole.rod(STEEL, (bx, by, .04), (bx, by, .22), .014, 8, .054)
    for zc_m in (3.24, 4.26):
        pole.rod(SILVER, (bx, by, zc_m - .06), (bx, by, zc_m + .06), .064, 10, .064, level=1)
        pole.rod(LAMP, (bx, by, zc_m - .02), (bx, by, zc_m + .02), .068, 8, .068, level=0)

    pole.rod(SILVER, (bx, by, 4.34), (bx, by, 4.52), .080, 10, .054)
    slab(pole, ACCENT, (bx, by, 4.72), (.18, .052, .52), chamfer=.04, taper=(.14, .45))
    slab(pole, LAMP, (bx, by, 4.70), (.068, .062, .42), chamfer=.02, taper=(.16, .50))
    for sf in (-1, 1):
        slab(pole, SILVER, (bx + sf * .13, by, 4.52), (.078, .048, .24),
             rot=(0, sf * 32, 0), chamfer=.02, taper=(.38, .60), level=1)

    f1, f2, f3 = build_holographic_banner_flag(
        m, pole, bx, by, z_bot=3.26, z_top=4.24, sc=1.0, prefix='', dir_x=1
    )
    for fl, ph, a_idle, a_move, a_s2 in (
        (f1,    0.0,  5.0,  9.0, 14.0),
        (f2,  -90.0,  9.0, 15.0, 22.0),
        (f3, -180.0, 13.0, 20.0, 28.0),
    ):
        banner_phase_wave(fl, 'idle_loop', a_idle, ph, cycles=1)
        banner_phase_wave(fl, 'move_loop', a_move, ph, cycles=2)
        banner_phase_wave(fl, 'skill_1', a_move, ph, cycles=1)
        banner_phase_wave(fl, 'skill_2', a_s2, ph, cycles=2)

    m.part('BannerAuraOrigin', pole, (bx, by, .12))
    m.part('BannerTopOrigin', pole, (bx, by, 4.98))
    m.part('AirMuzzle', pole, (bx, by, 4.98))

    # --- Fluid Female Paladin Combat, Cleave, Banner Plant & Transform Choreography ---
    waves(arm_r, 'idle_loop', 'rx', 2.0)
    waves(arm_l, 'idle_loop', 'rx', -1.5)
    waves(banner, 'idle_loop', 'rx', 1.5)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 14), (.50, 0), (.75, -14), (1, 0)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -6), (.50, 0), (.75, 6), (1, 0)])
    banner.motion('move_loop', 'rx', [(0, 0), (.25, 6), (.50, 0), (.75, -6), (1, 0)])

    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.20, -68.0), (.54, -40.0), (.82, -16.0), (1.00, 0.0)])
    arm_r.motion('fire_ground', 'rz', [(0.00, 0.0), (.20, -28.0), (.54, 48.0), (.82, 16.0), (1.00, 0.0)])
    sword.motion('fire_ground', 'rx', [(0.00, 0.0), (.20, -18.0), (.54, -30.0), (.82, -10.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -10.0), (.74, -8.0), (1.00, 0.0)])
    banner.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, 10.0), (.74, 8.0), (1.00, 0.0)])

    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -86.0), (.58, -62.0), (1.00, 0.0)])
    arm_r.motion('fire_air', 'rz', [(0.00, 0.0), (.20, -28.0), (.58, 38.0), (1.00, 0.0)])
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -14.0), (.74, -12.0), (1.00, 0.0)])
    banner.motion('fire_air', 'rx', [(0.00, 0.0), (.20, 14.0), (.74, 12.0), (1.00, 0.0)])

    arm_r.motion('skill_1', 'rx', [
        (0.00, 0.0), (.24, -76.0), (.36, -74.0), (.58, -54.0), (.82, -26.0), (1.00, 0.0),
    ])
    arm_r.motion('skill_1', 'rz', [
        (0.00, 0.0), (.24, -52.0), (.36, -52.0), (.58, 68.0), (.82, 46.0), (1.00, 0.0),
    ])
    sword.motion('skill_1', 'rx', [
        (0.00, 0.0), (.24, -14.0), (.58, -36.0), (.82, -22.0), (1.00, 0.0),
    ])
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.24, -12.0), (.76, -10.0), (1.00, 0.0)])
    banner.motion('skill_1', 'rx', [(0.00, 0.0), (.24, 12.0), (.76, 10.0), (1.00, 0.0)])

    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.20, -24.0), (.38, 4.0), (.82, 4.0), (1.00, 0.0)])
    banner.motion('skill_2', 'rx', [(0.00, 0.0), (.20, 24.0), (.38, -4.0), (.82, -4.0), (1.00, 0.0)])
    pole.motion('skill_2', 'z', [(0.00, 0.0), (.20, .24), (.38, .08), (.82, .08), (1.00, 0.0)])
    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.24, -92.0), (.80, -88.0), (1.00, 0.0)])
    arm_r.motion('skill_2', 'ry', [(0.00, 0.0), (.24, 18.0), (.80, 16.0), (1.00, 0.0)])
    sword.motion('skill_2', 'rx', [(0.00, 0.0), (.24, -22.0), (.80, -20.0), (1.00, 0.0)])

    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -12.0), (.78, -36.0), (1.00, -36.0)])
    arm_r.motion('fold', 'rz', [(0.00, 0.0), (.22, 8.0), (.78, 24.0), (1.00, 24.0)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -4.0), (.78, -10.0), (1.00, -10.0)])
    banner.motion('fold', 'rx', [(0.00, 0.0), (.22, 4.0), (.78, 10.0), (1.00, 10.0)])
    pole.motion('fold', 'z', [(0.00, 0.0), (.18, .15), (.74, .92), (1.00, .92)])

    arm_r.motion('deploy', 'rx', [(0.00, -36.0), (.24, -32.0), (.78, -4.0), (1.00, 0.0)])
    arm_r.motion('deploy', 'rz', [(0.00, 24.0), (.24, 20.0), (.78, 3.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -10.0), (.24, -8.0), (.78, -2.0), (1.00, 0.0)])
    banner.motion('deploy', 'rx', [(0.00, 10.0), (.24, 8.0), (.78, 2.0), (1.00, 0.0)])
    pole.motion('deploy', 'z', [(0.00, .92), (.20, .86), (.78, .02), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Joan of Arc Titan Assembly
# ---------------------------------------------------------------------------

def build_joan_titan(lod):
    m = Model('JoanOfArcTitan', 71, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.22))

    build_joan_legs(m, pelvis)
    build_joan_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .028)
    waves(pelvis, 'move_loop', 'z', .052, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.24, .06), (.58, -.10), (1.00, 0.0)])
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.20, .05), (.38, -.10), (.82, -.10), (1.00, 0.0)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.16), (.74, -.98), (1.00, -.98)])
    pelvis.motion('deploy', 'z', [(0.00, -.98), (.20, -.92), (.78, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='joan_of_arc',
        build_fn=build_joan_titan,
        theme=JOAN_THEME,
        accent_cfg=JOAN_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.2,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )