"""Standalone Mythology Titan: 08. Artemis — Lunar Huntress Titan (Level-Elbow IK Draw Fix).
Strictly aligned to '08. ARTEMIS (LUNAR HUNTRESS TITAN)' hero & 3-view turnaround sheet.
Key Fixes:
  - Fixed Upward-Sticking Draw Elbow: replaced static upward pole_draw with an aim-aligned
    outward-level/slightly-downward pole vector ('e_out_left * 0.85 - e_bow_up * 0.32') so
    the left draw elbow stays smoothly level/slightly below shoulder height (z ~ 3.24..3.30m)
    with ZERO upward chicken-wing peak across 0°, 34°, and 56° shots!
  - Smooth Quiver-to-Nock-to-Draw Arc: adjusted 'spine_yaw = 54°' and right-arm nock reach so
    the left hand reaches the bowstring cleanly at all elevation angles while keeping the
    draw forearm clear in front of the cuirass.
  - Preserves Horizontal Ground-Facing Rest Bow, Quiver-Collinear 5th arrow ('DrawnArrow'),
    and Exact Telescoping Elastic V-Bowstring ('BowStringTop/Ext', 'BowStringBot/Ext').
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.42m crescent crown, ~4.58m quiver arrows).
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

from unit_core import *

# Lunar Huntress palette: moon-pearl white, deep midnight blue, champagne gold (silver) & cyan
ARTEMIS_THEME = {
    'ink': (.010, .015, .026),
    'dark': (.048, .064, .100),
    'steel': (.20, .26, .35),
    'silver': (.82, .72, .48),   # Soft lunar champagne-gold trim on armor, boots & bow cams
    'bone': (.90, .92, .96),
    'team': (.08, .32, .80),
    'lamp': (.18, .95, 1.0),
}
# 4th material slot: radiant translucent cyan lunar plasma for Bowstring, Arrows & Crescent
ARTEMIS_PLASMA = {
    'name': 'BS_ArtemisPlasma',
    'color': (.22, .94, 1.0),
    'metal': .06,
    'rough': .08,
    'alpha': .56,
    'emission': 3.6,
}
REF_IMAGE = 'Gemini_Generated_Image_7dc832b5c5054bac (3).png'

# Dedicated Titan skill clips matching artemis_lunar_snipe & artemis_moonlight_rain
EXTRA_CLIPS = {
    'skill_1': (236, 48),   # Smooth dramatic sniper draw -> railgun release!
    'skill_2': (292, 54),   # Skyward +56° draw & 3-volley Moonlight Rain barrage!
}


# ---------------------------------------------------------------------------
# Reusable Lunar Crescent, Energy Arrow & Arm Helpers (Shared w/ hq_artemis.py)
# ---------------------------------------------------------------------------

def build_lunar_crescent(part, cx, cy, cz, r_out=.20, thick=.05, sc=1.0, mat=LAMP):
    """Build a crisp U-shaped upward-opening Lunar Crescent emblem centered at (cx, cy, cz)."""
    r = r_out * sc
    th = thick * sc
    n_seg = 12
    a_start, a_end = -205.0, 25.0
    pts = []
    for k in range(n_seg + 1):
        t = k / n_seg
        ang = (a_start + (a_end - a_start) * t) * pi / 180.0
        rad_k = th * (.22 + .78 * sin(pi * t))
        pts.append((Vector((cx + r * cos(ang), cy, cz + r * sin(ang))), rad_k))
    for (pa, ra), (pb, rb) in zip(pts, pts[1:]):
        part.rod(mat, tuple(pa), tuple(pb), ra, 8, rb)
        if mat == LAMP:
            part.rod(ACCENT, tuple(pa + Vector((0, -.01 * sc, 0))),
                     tuple(pb + Vector((0, -.01 * sc, 0))), ra * 1.18, 8, rb * 1.18, level=1)


def build_energy_arrow(part, cx, cy, cz, e_dir, length=1.44, sc=1.0):
    """Build a crisp glowing cyan Lunar Rail-Arrow centered at (cx, cy, cz) pointing along e_dir."""
    c = Vector((cx, cy, cz))
    e3 = e_dir.normalized()
    up_hint = Vector((0.0, 1.0, 0.0)) if abs(e3.y) < .9 else Vector((1.0, 0.0, 0.0))
    e1 = up_hint.cross(e3).normalized()
    e2 = e3.cross(e1).normalized()

    p_nock = c - e3 * (length * .46 * sc)
    p_head = c + e3 * (length * .36 * sc)
    p_tip  = c + e3 * (length * .54 * sc)

    part.rod(LAMP, tuple(p_nock), tuple(p_head), .017 * sc, 6, .016 * sc)
    part.rod(ACCENT, tuple(p_nock + e3 * (.06 * sc)), tuple(p_head), .024 * sc, 6, .022 * sc, level=1)
    l_hd = (p_tip - p_head).length
    oriented_prism(part, ACCENT, (p_head + p_tip) * .5, e1, e2, e3,
                   [(-l_hd * .50, .024 * sc, .11 * sc), (l_hd * .50, .008 * sc, .010 * sc)],
                   chamfer_ratio=.14)
    oriented_prism(part, LAMP, (p_head + p_tip) * .5, e2, e1, e3,
                   [(-l_hd * .48, .018 * sc, .06 * sc), (l_hd * .48, .006 * sc, .008 * sc)],
                   chamfer_ratio=.12, level=0)
    p_fl = p_nock + e3 * (.14 * sc)
    oriented_prism(part, ACCENT, p_fl, e1, e2, e3,
                   [(-.11 * sc, .016 * sc, .105 * sc), (.11 * sc, .012 * sc, .022 * sc)],
                   chamfer_ratio=.10, level=1)
    oriented_prism(part, LAMP, p_fl, e2, e1, e3,
                   [(-.11 * sc, .016 * sc, .105 * sc), (.11 * sc, .012 * sc, .022 * sc)],
                   chamfer_ratio=.10, level=0)


def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for downward arm segments."""
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_sculpted_grip_hand(part, hx, hy, hz, side_s=1):
    """Build a sculpted athletic female armored gauntlet for the left draw hand."""
    slab(part, DARK, (hx + side_s * .034, hy + .012, hz), (.068, .112, .130), chamfer=.022)
    slab(part, BONE, (hx + side_s * .058, hy + .014, hz + .01), (.042, .102, .114), chamfer=.018)
    for k in range(4):
        fz = hz - .046 + k * .031
        slab(part, DARK, (hx, hy - .048, fz), (.112, .040, .025), chamfer=.007)
        slab(part, STEEL, (hx - side_s * .040, hy - .010, fz), (.036, .074, .022),
             chamfer=.006, level=1)
    slab(part, DARK, (hx - side_s * .028, hy - .030, hz + .058), (.082, .048, .028),
         rot=(0, side_s * 16, 0), chamfer=.008)
    slab(part, BONE, (hx + side_s * .016, hy - .044, hz + .062), (.044, .028, .024),
         rot=(0, side_s * 16, 0), chamfer=.006, level=1)


def build_horizontal_bow_hand(part, hx, hy, hz):
    """Build a sculpted right armored fist naturally gripping a horizontal front-back (±Y) bow handle."""
    slab(part, DARK, (hx - .034, hy, hz + .012), (.068, .132, .112), chamfer=.022)
    slab(part, BONE, (hx - .058, hy, hz + .018), (.042, .118, .098), chamfer=.018)
    for k in range(4):
        fy = hy - .048 + k * .032
        slab(part, DARK, (hx, fy, hz - .046), (.112, .025, .040), chamfer=.007)
        slab(part, STEEL, (hx + .042, fy, hz - .008), (.036, .022, .072), chamfer=.006, level=1)
    slab(part, DARK, (hx + .030, hy - .042, hz + .032), (.078, .046, .030),
         rot=(0, -14, 0), chamfer=.008)
    slab(part, BONE, (hx - .012, hy - .050, hz + .036), (.044, .030, .024),
         rot=(0, -14, 0), chamfer=.006, level=1)


# ---------------------------------------------------------------------------
# 1. Fuller Athletic Female Huntress Hips, Legs & Flowing Royal-Blue Skirt
# ---------------------------------------------------------------------------

def build_artemis_legs(m, pelvis):
    """Build athletic, fuller female warrior hips, sculpted legs & flowing royal-blue war-skirt."""
    slab(pelvis, DARK, (0.0, 0.0, 2.24), (.66, .52, .34), chamfer=.10)
    slab(pelvis, BONE, (0.0, -.19, 2.22), (.38, .28, .42), chamfer=.09, taper=(.68, .78))
    slab(pelvis, SILVER, (0.0, -.29, 2.34), (.42, .13, .09), chamfer=.03, level=1)
    slab(pelvis, BONE, (0.0, -.27, 2.12), (.28, .20, .24), rot=(10, 0, 0),
         chamfer=.06, taper=(.54, .72))

    for s in (-1, 1):
        slab(pelvis, TEAM, (s * .45, -.02, 2.16), (.18, .54, .46),
             rot=(0, -s * 22, -s * 8), chamfer=.08, taper=(.84, .88))
        slab(pelvis, SILVER, (s * .48, -.02, 2.31), (.12, .48, .10),
             rot=(0, -s * 22, -s * 8), chamfer=.025, level=1)
        slab(pelvis, BONE, (s * .50, .02, 1.92), (.13, .44, .32),
             rot=(0, -s * 24, -s * 10), chamfer=.05, taper=(.82, .86), level=1)

    for s, tag in ((-1, 'L'), (1, 'R')):
        sk = m.part('Skirt' + tag, pelvis, (s * .46, .08, 2.16))
        slab(sk, TEAM, (s * .62, .22, 1.40), (.072, .58, 1.50),
             rot=(10, -s * 20, -s * 24), chamfer=.028, taper=(.95, 1.20))
        slab(sk, SILVER, (s * .74, .30, .68), (.080, .66, .09),
             rot=(10, -s * 20, -s * 24), chamfer=.02, level=1)
        waves(sk, 'idle_loop', 'ry', -s * 2.2)
        waves(sk, 'move_loop', 'rx', 9.0, cycles=2)
        sk.motion('fold', 'ry', [(0.00, 0.0), (.74, -s * 20.0), (1.00, -s * 20.0)])
        sk.motion('deploy', 'ry', [(0.00, -s * 20.0), (.74, 0.0), (1.00, 0.0)])

    sk_front = m.part('SkirtFront', pelvis, (0.0, -.27, 2.12))
    slab(sk_front, TEAM, (0.0, -.33, 1.62), (.30, .058, .90), rot=(-10, 0, 0),
         chamfer=.028, taper=(.56, .82))
    slab(sk_front, SILVER, (0.0, -.41, 1.20), (.21, .065, .11), rot=(-10, 0, 0),
         chamfer=.02, taper=(.48, .82), level=1)
    waves(sk_front, 'move_loop', 'rx', -10.0, cycles=2)
    sk_front.motion('fold', 'rx', [(0.00, 0.0), (.74, -26.0), (1.00, -26.0)])
    sk_front.motion('deploy', 'rx', [(0.00, -26.0), (.74, 0.0), (1.00, 0.0)])

    sk_back = m.part('SkirtBack', pelvis, (0.0, .28, 2.14))
    slab(sk_back, TEAM, (0.0, .50, 1.36), (.92, .075, 1.54), rot=(15, 0, 0),
         chamfer=.038, taper=(1.32, .88))
    slab(sk_back, SILVER, (0.0, .72, .64), (1.12, .085, .095), rot=(15, 0, 0),
         chamfer=.02, level=1)
    waves(sk_back, 'idle_loop', 'rx', 2.0)
    waves(sk_back, 'move_loop', 'rx', 8.5, cycles=2)

    for s, label, phase in ((-1, 'L', 0.0), (1, 'R', .5)):
        hx, kx, fx = s * .33, s * .38, s * .42

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.12))
        hip.rod(DARK, (hx, 0.0, 2.12), (kx, -.02, 1.18), .165, 10, .140)
        p_th = Vector(((hx + kx) * .5, -.02, 1.66))
        slab(hip, BONE, (p_th.x + s * .01, -.02, 1.72), (.42, .46, .86),
             rot=(2, -s * 4, 0), chamfer=.13, taper=(.74, .78))
        slab(hip, SILVER, (p_th.x + s * .17, -.01, 1.70), (.085, .26, .46),
             rot=(2, -s * 4, 0), chamfer=.028, level=1)

        knee = m.part('Knee' + label, hip, (kx, -.02, 1.18))
        knee.rod(DARK, (kx - .14, -.01, 1.18), (kx + .14, -.01, 1.18), .14, 10, .14)
        slab(knee, BONE, (kx, -.20, 1.20), (.26, .19, .38), chamfer=.08, taper=(.60, .78))
        slab(knee, SILVER, (kx, -.24, 1.06), (.19, .10, .11), chamfer=.02, level=1)

        knee.rod(DARK, (kx, 0.0, 1.14), (fx, .01, .22), .140, 10, .112)
        p_sh = Vector(((kx + fx) * .5, -.01, .70))
        slab(knee, BONE, (p_sh.x + s * .01, .01, .72), (.36, .40, .86),
             rot=(-2, -s * 3, 0), chamfer=.12, taper=(.66, .70))
        slab(knee, SILVER, (p_sh.x, -.18, .84), (.19, .09, .22), chamfer=.03, level=1)
        slab(knee, LAMP, (p_sh.x + s * .16, -.04, .64), (.040, .065, .18), chamfer=.01, level=0)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .22))
        f_yaw = -s * 10.0
        slab(foot, BONE, (fx, -.06, .15), (.28, .44, .17), rot=(0, 0, f_yaw), chamfer=.06)
        slab(foot, TEAM, (fx, -.30, .075), (.22, .28, .14), rot=(0, 0, f_yaw),
             chamfer=.05, taper=(.48, .70))
        slab(foot, DARK, (fx, .14, .085), (.16, .16, .17), rot=(0, 0, f_yaw), chamfer=.03)
        slab(foot, DARK, (fx, -.04, .045), (.20, .18, .07), rot=(0, 0, f_yaw), level=1)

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
# 2. Level-Elbow IK Draw Rig, Elastic V-Bowstring & Quiver-Collinear Arrow
# ---------------------------------------------------------------------------

def build_artemis_upper_body(m, pelvis):
    """Build Torso, Hooded Crescent Helm, Left Quiver, Horizontal Bow & Level-Elbow IK Draw Rig."""
    gyaw = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.40))
    torso = m.part('ArcherySpine', gyaw, (0.0, 0.0, 2.40))

    # 1. FULLER ATHLETIC HOURGLASS WAIST & SCULPTED FEMALE WARRIOR CUIRASS
    slab(torso, DARK, (0.0, 0.0, 2.66), (.48, .42, .56), chamfer=.10)
    for zw, ww, dw in ((2.52, .46, .44), (2.68, .50, .46), (2.85, .58, .50)):
        slab(torso, BONE, (0.0, -.04, zw), (ww, dw, .18), chamfer=.07, taper=(.88, .92))
        slab(torso, TEAM, (0.0, .06, zw), (ww * .84, dw * .74, .13), chamfer=.04, level=1)

    slab(torso, BONE, (0.0, .02, 3.22), (.92, .62, .60), chamfer=.19, taper=(1.10, .86))
    for s in (-1, 1):
        orb(torso, BONE, (s * .21, -.22, 3.16), .225, 14)
        slab(torso, SILVER, (s * .26, -.22, 3.37), (.28, .16, .07),
             rot=(-14, -s * 16, -s * 12), chamfer=.025, level=1)
    slab(torso, BONE, (0.0, -.01, 3.51), (.56, .50, .20), chamfer=.11, taper=(.84, .86))
    slab(torso, SILVER, (0.0, -.10, 3.58), (.44, .34, .065), chamfer=.04, level=1)
    build_lunar_crescent(torso, 0.0, -.37, 3.34, r_out=.125, thick=.030, sc=1.0, mat=LAMP)

    # Compact Thruster Pack + DIAGONAL 5-ARROW QUIVER SLUNG BEHIND LEFT SHOULDER (+X)
    slab(torso, BONE, (0.0, .40, 3.24), (.62, .34, .68), chamfer=.10, taper=(.86, .90))
    for s in (-1, 1):
        torso.rod(DARK, (s * .19, .44, 2.94), (s * .22, .56, 2.70), .12, 10, .092)
        torso.rod(LAMP, (s * .21, .54, 2.73), (s * .23, .58, 2.67), .065, 8, .048, level=0)

    q_rx, q_ry = -10.0, 28.0
    srx, crx = sin(radians(q_rx)), cos(radians(q_rx))
    sry, cry = sin(radians(q_ry)), cos(radians(q_ry))
    e_quiv = Vector((sry * crx, -srx, cry * crx)).normalized()  # (+0.462, +0.174, +0.869)
    e_q1 = Vector((0.0, 1.0, 0.0)).cross(e_quiv).normalized()
    e_q2 = e_quiv.cross(e_q1).normalized()

    p_qc = Vector((.08, .54, 3.24))
    oriented_prism(torso, BONE, p_qc, e_q1, e_q2, e_quiv,
                   [(-.62, .21, .25), (.58, .25, .29)], chamfer_ratio=.18)
    oriented_prism(torso, DARK, p_qc + e_quiv * .56, e_q1, e_q2, e_quiv,
                   [(-.06, .26, .30), (.06, .27, .31)], chamfer_ratio=.16, level=1)
    oriented_prism(torso, SILVER, p_qc - e_quiv * .62, e_q1, e_q2, e_quiv,
                   [(-.06, .21, .24), (.04, .22, .25)], chamfer_ratio=.16, level=1)
    oriented_prism(torso, LAMP, p_qc - e_quiv * .44 + e_q2 * .14, e_q1, e_q2, e_quiv,
                   [(-.08, .08, .03), (.08, .08, .03)], chamfer_ratio=.08, level=0)

    for off1, off2 in ((-.068, -.042), (.068, -.042), (-.058, .052), (.058, .052)):
        p_af = p_qc + e_quiv * .50 + e_q1 * off1 + e_q2 * off2
        torso.rod(LAMP, tuple(p_af), tuple(p_af + e_quiv * .46), .016, 6, .016, level=1)
        oriented_prism(torso, ACCENT, p_af + e_quiv * .36, e_q1, e_q2, e_quiv,
                       [(-.10, .016, .095), (.10, .012, .022)], chamfer_ratio=.10, level=1)
        oriented_prism(torso, LAMP, p_af + e_quiv * .36, e_q2, e_q1, e_quiv,
                       [(-.10, .016, .095), (.10, .012, .022)], chamfer_ratio=.10, level=0)

    # 2. HOODED LUNAR HUNTRESS HELMET + RADIANT CYAN CRESCENT MOON TIARA
    head = m.part('Head', torso, (0.0, 0.0, 3.60))
    head.rod(DARK, (0.0, .01, 3.48), (0.0, .01, 3.70), .125, 10, .115)
    slab(head, DARK, (0.0, -.02, 3.86), (.28, .32, .26), chamfer=.07)
    slab(head, BONE, (0.0, -.17, 3.76), (.12, .17, .19), rot=(18, 0, 0),
         chamfer=.035, taper=(.48, .72))
    for s in (-1, 1):
        slab(head, BONE, (s * .115, -.08, 3.78), (.15, .24, .19),
             rot=(14, -s * 12, -s * 28), chamfer=.04, taper=(.72, .80))
        slab(head, LAMP, (s * .068, -.175, 3.875), (.135, .064, .040),
             rot=(-6, s * 10, -s * 26), chamfer=.010)

    slab(head, BONE, (0.0, .04, 4.00), (.45, .54, .25), rot=(-12, 0, 0),
         chamfer=.12, taper=(.74, .82))
    slab(head, BONE, (0.0, .23, 3.80), (.50, .22, .40), rot=(16, 0, 0),
         chamfer=.09, taper=(1.12, .84))
    for s in (-1, 1):
        slab(head, BONE, (s * .225, -.02, 3.82), (.12, .36, .36),
             rot=(6, -s * 14, -s * 10), chamfer=.045)
        slab(head, TEAM, (s * .185, -.03, 3.82), (.065, .30, .32),
             rot=(6, -s * 14, -s * 10), chamfer=.03, level=1)
        slab(head, SILVER, (s * .235, -.17, 3.82), (.042, .065, .30),
             rot=(6, -s * 14, -s * 10), chamfer=.015, level=1)

    build_lunar_crescent(head, 0.0, -.23, 4.13, r_out=.205, thick=.048, sc=1.0, mat=LAMP)

    waves(head, 'idle_loop', 'rz', 5.0)
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.80, -.10), (1.00, -.10)])
    head.motion('deploy', 'z', [(0.00, -.10), (.22, -.08), (.78, .02), (1.00, 0.0)])

    # 3. RIGHT ARM (-X = BOW ARM) + HORIZONTAL GROUND-FACING LUNAR RECURVE BOW
    sh_r = (-.50, 0.0, 3.36)
    arm_r = m.part('ArmR', torso, sh_r)
    orb(arm_r, BONE, (-.60, 0.0, 3.40), .23, 12)
    slab(arm_r, BONE, (-.68, 0.0, 3.42), (.38, .48, .28), rot=(0, 24, 0), chamfer=.11, taper=(.82, .86))
    slab(arm_r, TEAM, (-.74, 0.0, 3.33), (.34, .46, .13), rot=(0, 28, 0), chamfer=.05)
    slab(arm_r, SILVER, (-.64, 0.0, 3.54), (.32, .44, .068), rot=(0, 20, 0), chamfer=.025, level=1)
    arm_r.rod(SILVER, (-.52, -.22, 3.30), (-.52, -.31, 3.30), .11, 12, .096)

    p_sh_r = Vector((-.54, 0.0, 3.28))
    p_elb_r = Vector((-.72, -.04, 2.82))
    p_wrs_r = Vector((-.86, -.14, 2.38))
    l_ua_r = (p_elb_r - p_sh_r).length
    e_ux, e_uf, e_ul, _ = build_arm_basis(p_sh_r, p_elb_r, side_s=-1)
    arm_r.rod(DARK, tuple(p_sh_r), tuple(p_elb_r), .105, 10, .095)
    oriented_prism(arm_r, BONE, (p_sh_r + p_elb_r) * .5, e_ux, e_uf, e_ul,
                   [(-l_ua_r * .36, .24, .26), (l_ua_r * .34, .22, .24)], chamfer_ratio=.20)
    arm_r.rod(DARK, (p_elb_r.x - .12, p_elb_r.y, p_elb_r.z), (p_elb_r.x + .12, p_elb_r.y, p_elb_r.z),
              .12, 10, .12)
    l_fa_r = (p_wrs_r - p_elb_r).length
    e_fx, e_ff, e_fl, _ = build_arm_basis(p_elb_r, p_wrs_r, side_s=-1)
    arm_r.rod(DARK, tuple(p_elb_r), tuple(p_wrs_r), .095, 10, .085)
    oriented_prism(arm_r, BONE, (p_elb_r + p_wrs_r) * .5, e_fx, e_ff, e_fl,
                   [(-l_fa_r * .36, .23, .24), (l_fa_r * .36, .19, .20)], chamfer_ratio=.20)
    oriented_prism(arm_r, TEAM, (p_elb_r + p_wrs_r) * .5 - e_fx * .11, e_fx, e_ff, e_fl,
                   [(-l_fa_r * .28, .07, .16), (l_fa_r * .28, .06, .14)], chamfer_ratio=.14, level=1)
    oriented_prism(arm_r, SILVER, p_wrs_r - e_fl * .05, e_fx, e_ff, e_fl,
                   [(-.040, .22, .23), (.040, .20, .21)], chamfer_ratio=.16, level=1)

    bx, by, bz = p_wrs_r.x, p_wrs_r.y, p_wrs_r.z
    build_horizontal_bow_hand(arm_r, bx, by, bz)

    # GREAT LUNAR RECURVE BOW ('BowPivot' at Right Fist — horizontal ground-facing at rest)
    bow = m.part('BowPivot', arm_r, (bx, by, bz))

    bow.rod(DARK, (bx, by - .22, bz), (bx, by + .22, bz), .046, 10, .046)
    bow.rod(SILVER, (bx, by - .14, bz), (bx, by + .14, bz), .052, 10, .052, level=1)
    slab(bow, DARK, (bx, by, bz - .09), (.095, .56, .085), chamfer=.025)
    for su in (-1, 1):
        bow.rod(DARK, (bx - .072, by + su * .32, bz - .04),
                (bx + .072, by + su * .32, bz - .04), .090, 12, .090)
        bow.rod(SILVER, (bx - .085, by + su * .32, bz - .04),
                (bx + .085, by + su * .32, bz - .04), .052, 10, .052, level=1)

    H_bow = 1.20
    for su in (-1, 1):
        p0 = Vector((bx, by + su * .34, bz - .06))
        p1 = Vector((bx, by + su * .67, bz - .15))
        p2 = Vector((bx, by + su * .99, bz - .05))
        p3 = Vector((bx, by + su * H_bow, bz + .14))
        for idx_l, (pa, pb, w0, w1, mat_l) in enumerate((
            (p0, p1, .135, .115, BONE),
            (p1, p2, .115, .088, TEAM),
            (p2, p3, .088, .034, BONE),
        )):
            v_l = pb - pa
            l_l = v_l.length
            e3 = v_l.normalized()
            e1 = Vector((1.0, 0.0, 0.0))
            e2 = e3.cross(e1).normalized()
            oriented_prism(bow, mat_l, (pa + pb) * .5, e1, e2, e3,
                           [(-l_l * .50 - .015, .074, w0), (l_l * .50 + .015, .056, w1)],
                           chamfer_ratio=.16)
            if idx_l == 0:
                oriented_prism(bow, LAMP, (pa + pb) * .5 + Vector((0, 0, -.045)), e1, e2, e3,
                               [(-l_l * .32, .084, .030), (l_l * .32, .074, .024)],
                               chamfer_ratio=.10, level=0)
        orb(bow, LAMP, tuple(p3), .034, 8, level=0)

    # TRUE TELESCOPING ELASTIC CYAN BOWSTRING ('BowStringTop/Ext' & 'BowStringBot/Ext')
    p_st_top = Vector((bx, by - H_bow, bz + .14))
    p_st_bot = Vector((bx, by + H_bow, bz + .14))

    st_top = m.part('BowStringTop', bow, tuple(p_st_top))
    st_top.rod(LAMP, tuple(p_st_top), (bx, by - H_bow + .82, bz + .14), .012, 6, .012)
    st_top.rod(ACCENT, tuple(p_st_top), (bx, by - H_bow + .82, bz + .14), .022, 6, .022, level=1)
    st_top_ext = m.part('BowStringTopExt', st_top, tuple(p_st_top))
    st_top_ext.rod(LAMP, (bx, by - H_bow + .54, bz + .14), (bx, by, bz + .14), .012, 6, .012)
    st_top_ext.rod(ACCENT, (bx, by - H_bow + .54, bz + .14), (bx, by, bz + .14), .022, 6, .022, level=1)

    st_bot = m.part('BowStringBot', bow, tuple(p_st_bot))
    st_bot.rod(LAMP, tuple(p_st_bot), (bx, by + H_bow - .82, bz + .14), .012, 6, .012)
    st_bot.rod(ACCENT, tuple(p_st_bot), (bx, by + H_bow - .82, bz + .14), .022, 6, .022, level=1)
    st_bot_ext = m.part('BowStringBotExt', st_bot, tuple(p_st_bot))
    st_bot_ext.rod(LAMP, (bx, by + H_bow - .54, bz + .14), (bx, by, bz + .14), .012, 6, .012)
    st_bot_ext.rod(ACCENT, (bx, by + H_bow - .54, bz + .14), (bx, by, bz + .14), .022, 6, .022, level=1)

    m.part('ArrowMuzzle', bow, (bx, by, bz - .42))
    m.part('GroundMuzzle', bow, (bx, by, bz - .42))
    m.part('AirMuzzle', bow, (bx, by, bz - .42))

    # 4. ARTICULATED LEFT DRAW ARM ('ArmL' -> 'ElbowL') — LEVEL-ELBOW 2-BONE IK!
    sh_l = (.50, 0.0, 3.36)
    arm_l = m.part('ArmL', torso, sh_l)
    orb(arm_l, BONE, (.60, 0.0, 3.40), .23, 12)
    slab(arm_l, BONE, (.68, 0.0, 3.42), (.38, .48, .28), rot=(0, -24, 0), chamfer=.11, taper=(.82, .86))
    slab(arm_l, TEAM, (.74, 0.0, 3.33), (.34, .46, .13), rot=(0, -28, 0), chamfer=.05)
    slab(arm_l, SILVER, (.64, 0.0, 3.54), (.32, .44, .068), rot=(0, -20, 0), chamfer=.025, level=1)
    arm_l.rod(SILVER, (.52, -.22, 3.30), (.52, -.31, 3.30), .11, 12, .096)

    p_sh_l = Vector((.54, 0.0, 3.28))
    p_elb_l = Vector((.64, -.02, 2.82))
    p_wrs_l = Vector((.72, -.12, 2.28))
    l_ua_l = (p_elb_l - p_sh_l).length
    e_ux, e_uf, e_ul, _ = build_arm_basis(p_sh_l, p_elb_l, side_s=1)
    arm_l.rod(DARK, tuple(p_sh_l), tuple(p_elb_l), .105, 10, .095)
    oriented_prism(arm_l, BONE, (p_sh_l + p_elb_l) * .5, e_ux, e_uf, e_ul,
                   [(-l_ua_l * .36, .24, .26), (l_ua_l * .34, .22, .24)], chamfer_ratio=.20)

    elb_l = m.part('ElbowL', arm_l, tuple(p_elb_l))
    elb_l.rod(DARK, (p_elb_l.x - .12, p_elb_l.y, p_elb_l.z), (p_elb_l.x + .12, p_elb_l.y, p_elb_l.z),
              .12, 10, .12)
    l_fa_l = (p_wrs_l - p_elb_l).length
    e_fx, e_ff, e_fl, _ = build_arm_basis(p_elb_l, p_wrs_l, side_s=1)
    elb_l.rod(DARK, tuple(p_elb_l), tuple(p_wrs_l), .095, 10, .085)
    oriented_prism(elb_l, BONE, (p_elb_l + p_wrs_l) * .5, e_fx, e_ff, e_fl,
                   [(-l_fa_l * .36, .23, .24), (l_fa_l * .36, .19, .20)], chamfer_ratio=.20)
    oriented_prism(elb_l, TEAM, (p_elb_l + p_wrs_l) * .5 + e_fx * .11, e_fx, e_ff, e_fl,
                   [(-l_fa_l * .28, .07, .16), (l_fa_l * .28, .06, .14)], chamfer_ratio=.14, level=1)
    oriented_prism(elb_l, SILVER, p_wrs_l - e_fl * .05, e_fx, e_ff, e_fl,
                   [(-.040, .22, .23), (.040, .20, .21)], chamfer_ratio=.16, level=1)
    build_sculpted_grip_hand(elb_l, p_wrs_l.x, p_wrs_l.y, p_wrs_l.z, side_s=1)

    # 5. QUIVER-COLLINEAR DRAWN ARROW ('DrawnArrow' — ZERO CLIPPING AT REST!)
    p_q5 = p_qc + e_quiv * .30
    arrow = m.part('DrawnArrow', torso, tuple(p_q5))
    build_energy_arrow(arrow, p_q5.x, p_q5.y, p_q5.z, -e_quiv, length=1.44, sc=1.0)

    M_arr_rest = Matrix((e_q1, -e_q2, -e_quiv)).transposed()
    q_id = Matrix.Identity(3).to_quaternion()

    p_quiv_rim = p_qc + e_quiv * .74
    p_quiv_pull = p_qc + e_quiv * .98
    p_pull_arrow_c = p_q5 + e_quiv * .34

    def d_pos(v_tgt):
        return v_tgt - p_q5

    # --- EXACT 2-BONE ANALYTIC IK SOLVER FOR LEFT DRAW ARM ('ArmL' + 'ElbowL') ---
    S_l = Vector(sh_l)
    v1_l = p_elb_l - S_l
    v2_l = p_wrs_l - p_elb_l
    L1_l, L2_l = v1_l.length, v2_l.length

    def solve_left_arm_ik(target_pos, pole_dir, prev_e1, prev_e2):
        """Return exact continuous (Euler_ArmL, Euler_ElbowL) placing Left Hand at target_pos."""
        D = target_pos - S_l
        d = D.length
        d_min = abs(L1_l - L2_l) + .04
        d_max = L1_l + L2_l - .008
        if d < 1e-6:
            u_d = Vector((0.0, -1.0, 0.0))
            d_c = d_min
        else:
            u_d = D / d
            d_c = max(d_min, min(d_max, d))
        T_eff = S_l + u_d * d_c

        cos_a = max(-1.0, min(1.0, (L1_l * L1_l + d_c * d_c - L2_l * L2_l) / (2.0 * L1_l * d_c)))
        sin_a = sqrt(max(0.0, 1.0 - cos_a * cos_a))
        p_perp = pole_dir - pole_dir.dot(u_d) * u_d
        if p_perp.length < 1e-5:
            p_perp = Vector((1.0, 0.0, 0.0))
        u_p = p_perp.normalized()

        E_tgt = S_l + (u_d * cos_a + u_p * sin_a) * L1_l
        R1 = v1_l.rotation_difference(E_tgt - S_l).to_matrix()
        v2_loc = R1.transposed() @ (T_eff - E_tgt)
        R2 = v2_l.rotation_difference(v2_loc).to_matrix()

        e1 = R1.to_euler('XYZ', prev_e1)
        e2 = R2.to_euler('XYZ', prev_e2)
        return e1, e2

    # --- EXACT RIGHT ARM + BOW + ELASTIC STRING + ARROW SYNCHRONIZER ---
    S_r = Vector(sh_r)
    v_r = p_wrs_r - S_r
    L_r = v_r.length
    spine_yaw = 54.0  # Side-on archer stance: e_horiz = (-sin 54°, -cos 54°, 0) = dead -Y in world!
    e_out_left = Vector((cos(radians(spine_yaw)), -sin(radians(spine_yaw)), 0.0))

    def compute_draw_frame(elev_deg, s_push, d_draw, prev_er, prev_eb, prev_ea):
        """Compute exact synchronized Right Arm, BowPivot, Elastic String, Arrow, Nock & Level Pole."""
        el_rad = radians(elev_deg)
        ce, se = cos(el_rad), sin(el_rad)
        sy, cy = sin(radians(spine_yaw)), cos(radians(spine_yaw))
        e_horiz = Vector((-sy, -cy, 0.0))                           # (-0.809, -0.588, 0.0)
        e_a = (e_horiz * ce + Vector((0.0, 0.0, se))).normalized()  # Exact 3D aim line!
        e_bow_up = (-e_horiz * se + Vector((0.0, 0.0, ce))).normalized()
        e_bow_x = e_bow_up.cross(e_a).normalized()
        M_bow_aim = Matrix((e_bow_x, -e_bow_up, -e_a)).transposed()

        # Right Bow Arm pushes from comfortable central Nock -> forward-right Full Aim (clears chest!)
        u_nock = Vector((.44 * max(ce, .65), -.90 * max(ce, .74), se * .72)).normalized()
        u_full = Vector((-.22 * ce, -.97 * max(ce, .72), max(.04, se * .86))).normalized()
        q_r_nock = v_r.rotation_difference(u_nock * L_r)
        q_r_full = v_r.rotation_difference(u_full * L_r)
        q_r = q_r_nock.slerp(q_r_full, s_push)
        R_r = q_r.to_matrix()

        G_pos = S_r + R_r @ v_r
        M_bow_loc = R_r.transposed() @ M_bow_aim
        e_r = R_r.to_euler('XYZ', prev_er)
        e_b = M_bow_loc.to_euler('XYZ', prev_eb)

        M_arr_aim = Matrix((e_bow_x, e_bow_up, e_a)).transposed()
        M_arr_rel = M_arr_aim @ M_arr_rest.transposed()
        e_arr = M_arr_rel.to_euler('XYZ', prev_ea)

        str_ang = degrees(atan2(d_draw, H_bow))
        str_ext = sqrt(H_bow * H_bow + d_draw * d_draw) - H_bow
        P_nock = G_pos - e_a * (.14 + d_draw)
        P_arr_c = P_nock + e_a * .662

        # Aim-aligned OUTWARD-LEVEL / SLIGHTLY-DOWN pole vector -> elbow NEVER sticks up!
        pole_draw = (e_out_left * .85 - e_bow_up * .32).normalized()

        return e_r, e_b, e_arr, str_ang, str_ext, P_nock, P_arr_c, G_pos, e_a, pole_draw

    # --- IDLE & WALK: Bow Stays Horizontal with Front Facing Straight Down Toward Ground (-Z) ---
    waves(arm_r, 'idle_loop', 'rx', 1.4)
    waves(bow, 'idle_loop', 'rx', -1.4)
    waves(arm_l, 'idle_loop', 'rx', -2.0)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, -6), (.50, 0), (.75, 6), (1, 0)])
    bow.motion('move_loop', 'rx', [(0, 0), (.25, 6), (.50, 0), (.75, -6), (1, 0)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, 16), (.50, 0), (.75, -16), (1, 0)])
    elb_l.motion('move_loop', 'rx', [(0, -14), (.25, -22), (.50, -14), (.75, -8), (1, -14)])

    # --- HELPER TO KEYFRAME 100% SYNCHRONIZED LEVEL-ELBOW IK ARCHERY SEQUENCE ---
    def emit_track(part, clip, ax_names, samples):
        for i, ax in enumerate(ax_names):
            part.motion(clip, ax, [(t, vals[i]) for t, vals in samples])

    def add_ik_archery_shot(clip, elev_deg=0.0, max_draw=.80):
        e_zero = Euler((0.0, 0.0, 0.0), 'XYZ')
        pole_quiv = Vector((1.0, .20, .15))    # Outward-left reach to quiver (no high spike)
        pole_arc  = Vector((.88, -.45, -.15))  # Smooth level sweep around left shoulder

        er_p = eb_p = ea_p = e_zero
        el1_p = el2_p = e_zero

        er_nk, eb_nk, ea_nk, _, _, _, _, _, _, pole_draw0 = compute_draw_frame(
            elev_deg, 0.0, 0.0, e_zero, e_zero, e_zero
        )
        er_mid_r = q_id.slerp(er_nk.to_quaternion(), .55).to_euler('XYZ', e_zero)
        eb_mid_r = q_id.slerp(eb_nk.to_quaternion(), .55).to_euler('XYZ', e_zero)
        ea_arc = q_id.slerp(ea_nk.to_quaternion(), .50).to_euler('XYZ', e_zero)

        r_keys, b_keys, l1_keys, l2_keys = [], [], [], []
        st_ang_keys, st_ext_keys = [], []
        arr_p_keys, arr_r_keys = [], []

        def push_rest(t):
            nonlocal er_p, eb_p, ea_p, el1_p, el2_p
            er_p = eb_p = ea_p = el1_p = el2_p = e_zero
            r_keys.append((t, (0.0, 0.0, 0.0)))
            b_keys.append((t, (0.0, 0.0, 0.0)))
            l1_keys.append((t, (0.0, 0.0, 0.0)))
            l2_keys.append((t, (0.0, 0.0, 0.0)))
            st_ang_keys.append((t, 0.0))
            st_ext_keys.append((t, 0.0))
            arr_p_keys.append((t, (0.0, 0.0, 0.0)))
            arr_r_keys.append((t, (0.0, 0.0, 0.0)))

        push_rest(0.00)

        # t = 0.16: Left hand grabs arrow at quiver mouth; right bow arm lifts halfway
        el1_p, el2_p = solve_left_arm_ik(p_quiv_rim, pole_quiv, el1_p, el2_p)
        er_p, eb_p = er_mid_r, eb_mid_r
        r_keys.append((.16, tuple(degrees(v) for v in er_p)))
        b_keys.append((.16, tuple(degrees(v) for v in eb_p)))
        l1_keys.append((.16, tuple(degrees(v) for v in el1_p)))
        l2_keys.append((.16, tuple(degrees(v) for v in el2_p)))
        st_ang_keys.append((.16, 0.0))
        st_ext_keys.append((.16, 0.0))
        arr_p_keys.append((.16, (0.0, 0.0, 0.0)))
        arr_r_keys.append((.16, (0.0, 0.0, 0.0)))

        # t = 0.24: Left hand pulls arrow straight UP out along quiver axis (+e_quiv)
        el1_p, el2_p = solve_left_arm_ik(p_quiv_pull, pole_quiv, el1_p, el2_p)
        l1_keys.append((.24, tuple(degrees(v) for v in el1_p)))
        l2_keys.append((.24, tuple(degrees(v) for v in el2_p)))
        arr_p_keys.append((.24, tuple(d_pos(p_pull_arrow_c))))
        arr_r_keys.append((.24, (0.0, 0.0, 0.0)))

        # t = 0.31: Left hand swings arrow smoothly at shoulder level toward bowstring
        p_arc_hand = Vector((.42, -.52, 3.44))
        el1_p, el2_p = solve_left_arm_ik(p_arc_hand, pole_arc, el1_p, el2_p)
        l1_keys.append((.31, tuple(degrees(v) for v in el1_p)))
        l2_keys.append((.31, tuple(degrees(v) for v in el2_p)))
        e_dir_arc = (ea_arc.to_matrix() @ (-e_quiv)).normalized()
        arr_p_keys.append((.31, tuple(d_pos(p_arc_hand + e_dir_arc * .662))))
        arr_r_keys.append((.31, tuple(degrees(v) for v in ea_arc)))

        # t = 0.38 -> 0.64: 5 EXACT SYNCHRONIZED DRAW SUB-STEPS WITH LEVEL-ELBOW IK!
        er_p, eb_p, ea_p = er_nk, eb_nk, ea_nk
        last_G, last_ea, last_p_nock, last_pole = None, None, None, pole_draw0
        for step in range(5):
            frac = step / 4.0
            t_k = .38 + frac * (.64 - .38)
            er_p, eb_p, ea_p, s_ang, s_ext, p_nk, p_ac, G_p, e_a, p_drw = compute_draw_frame(
                elev_deg, frac, frac * max_draw, er_p, eb_p, ea_p
            )
            el1_p, el2_p = solve_left_arm_ik(p_nk, p_drw, el1_p, el2_p)
            r_keys.append((t_k, tuple(degrees(v) for v in er_p)))
            b_keys.append((t_k, tuple(degrees(v) for v in eb_p)))
            l1_keys.append((t_k, tuple(degrees(v) for v in el1_p)))
            l2_keys.append((t_k, tuple(degrees(v) for v in el2_p)))
            st_ang_keys.append((t_k, s_ang))
            st_ext_keys.append((t_k, s_ext))
            arr_p_keys.append((t_k, tuple(d_pos(p_ac))))
            arr_r_keys.append((t_k, tuple(degrees(v) for v in ea_p)))
            last_G, last_ea, last_p_nock, last_pole = G_p, e_a, p_nk, p_drw

        # t = 0.67: SNAP RELEASE! Bowstring snaps straight, Left Hand follows cleanly back!
        st_ang_keys.append((.67, 0.0))
        st_ext_keys.append((.67, 0.0))
        p_follow = last_p_nock - last_ea * .12 + Vector((.06, .04, -.02))
        el1_f, el2_f = solve_left_arm_ik(p_follow, last_pole, el1_p, el2_p)
        l1_keys.append((.73, tuple(degrees(v) for v in el1_f)))
        l2_keys.append((.73, tuple(degrees(v) for v in el2_f)))
        r_keys.append((.78, tuple(degrees(v) for v in er_p)))
        b_keys.append((.78, tuple(degrees(v) for v in eb_p)))

        arr_p_keys.append((.72, tuple(d_pos(last_G + last_ea * 2.15))))
        arr_r_keys.append((.72, tuple(degrees(v) for v in ea_p)))
        arr_p_keys.append((.75, (0.0, 0.0, 0.0)))
        arr_r_keys.append((.75, (0.0, 0.0, 0.0)))

        push_rest(1.00)

        torso.motion(clip, 'rz', [(0.00, 0.0), (.18, spine_yaw), (.80, spine_yaw), (1.00, 0.0)])
        head.motion(clip, 'rz', [(0.00, 0.0), (.18, -spine_yaw), (.80, -spine_yaw), (1.00, 0.0)])
        emit_track(arm_r, clip, ('rx', 'ry', 'rz'), r_keys)
        emit_track(bow, clip, ('rx', 'ry', 'rz'), b_keys)
        emit_track(arm_l, clip, ('rx', 'ry', 'rz'), l1_keys)
        emit_track(elb_l, clip, ('rx', 'ry', 'rz'), l2_keys)
        st_top.motion(clip, 'rx', st_ang_keys)
        st_bot.motion(clip, 'rx', [(t, -a) for t, a in st_ang_keys])
        st_top_ext.motion(clip, 'y', st_ext_keys)
        st_bot_ext.motion(clip, 'y', [(t, -e) for t, e in st_ext_keys])
        emit_track(arrow, clip, ('x', 'y', 'z'), arr_p_keys)
        emit_track(arrow, clip, ('rx', 'ry', 'rz'), arr_r_keys)

    add_ik_archery_shot('fire_ground', elev_deg=0.0, max_draw=.78)
    add_ik_archery_shot('fire_air', elev_deg=34.0, max_draw=.76)
    add_ik_archery_shot('skill_1', elev_deg=0.0, max_draw=.82)

    # SKILL 2 — MOONLIGHT RAIN: High skyward (+56°) 3-volley sky barrage with LEVEL-ELBOW IK!
    e_zero = Euler((0.0, 0.0, 0.0), 'XYZ')
    pole_quiv = Vector((1.0, .20, .15))
    er_p = eb_p = ea_p = el1_p = el2_p = e_zero
    r_k2, b_k2, l1_k2, l2_k2 = [(0.0, (0.0, 0.0, 0.0))], [(0.0, (0.0, 0.0, 0.0))], [(0.0, (0.0, 0.0, 0.0))], [(0.0, (0.0, 0.0, 0.0))]
    sa_k2, se_k2 = [(0.0, 0.0)], [(0.0, 0.0)]
    ap_k2, ar_k2 = [(0.0, (0.0, 0.0, 0.0))], [(0.0, (0.0, 0.0, 0.0))]

    volleys = [
        (.10, .15, .21, .27, .33, .36, .39, .41),
        (.43, .47, .51, .56, .61, .64, .67, .69),
        (.71, .74, .78, .82, .86, .89, .92, .94),
    ]
    for (t_grb, t_pul, t_nk, t_mid, t_dr, t_snp, t_fly, t_rst) in volleys:
        el1_p, el2_p = solve_left_arm_ik(p_quiv_rim, pole_quiv, el1_p, el2_p)
        l1_k2.append((t_grb, tuple(degrees(v) for v in el1_p)))
        l2_k2.append((t_grb, tuple(degrees(v) for v in el2_p)))
        ap_k2.append((t_grb, (0.0, 0.0, 0.0)))
        ar_k2.append((t_grb, (0.0, 0.0, 0.0)))

        el1_p, el2_p = solve_left_arm_ik(p_quiv_pull, pole_quiv, el1_p, el2_p)
        l1_k2.append((t_pul, tuple(degrees(v) for v in el1_p)))
        l2_k2.append((t_pul, tuple(degrees(v) for v in el2_p)))
        ap_k2.append((t_pul, tuple(d_pos(p_pull_arrow_c))))
        ar_k2.append((t_pul, (0.0, 0.0, 0.0)))

        last_G2, last_ea2 = None, None
        for t_s, frac in ((t_nk, 0.0), (t_mid, .50), (t_dr, 1.0)):
            er_p, eb_p, ea_p, s_ang, s_ext, p_nk, p_ac, G_p, e_a, p_drw = compute_draw_frame(
                56.0, frac, frac * .76, er_p, eb_p, ea_p
            )
            el1_p, el2_p = solve_left_arm_ik(p_nk, p_drw, el1_p, el2_p)
            r_k2.append((t_s, tuple(degrees(v) for v in er_p)))
            b_k2.append((t_s, tuple(degrees(v) for v in eb_p)))
            l1_k2.append((t_s, tuple(degrees(v) for v in el1_p)))
            l2_k2.append((t_s, tuple(degrees(v) for v in el2_p)))
            sa_k2.append((t_s, s_ang))
            se_k2.append((t_s, s_ext))
            ap_k2.append((t_s, tuple(d_pos(p_ac))))
            ar_k2.append((t_s, tuple(degrees(v) for v in ea_p)))
            last_G2, last_ea2 = G_p, e_a

        sa_k2.append((t_snp, 0.0))
        se_k2.append((t_snp, 0.0))
        ap_k2.append((t_fly, tuple(d_pos(last_G2 + last_ea2 * 2.15))))
        ar_k2.append((t_fly, tuple(degrees(v) for v in ea_p)))
        ap_k2.append((t_rst, (0.0, 0.0, 0.0)))
        ar_k2.append((t_rst, (0.0, 0.0, 0.0)))

    r_k2.append((1.0, (0.0, 0.0, 0.0)))
    b_k2.append((1.0, (0.0, 0.0, 0.0)))
    l1_k2.append((1.0, (0.0, 0.0, 0.0)))
    l2_k2.append((1.0, (0.0, 0.0, 0.0)))
    sa_k2.append((1.0, 0.0))
    se_k2.append((1.0, 0.0))
    ap_k2.append((1.0, (0.0, 0.0, 0.0)))
    ar_k2.append((1.0, (0.0, 0.0, 0.0)))

    torso.motion('skill_2', 'rz', [(0.00, 0.0), (.12, spine_yaw), (.92, spine_yaw), (1.00, 0.0)])
    head.motion('skill_2', 'rz', [(0.00, 0.0), (.12, -spine_yaw), (.92, -spine_yaw), (1.00, 0.0)])
    emit_track(arm_r, 'skill_2', ('rx', 'ry', 'rz'), r_k2)
    emit_track(bow, 'skill_2', ('rx', 'ry', 'rz'), b_k2)
    emit_track(arm_l, 'skill_2', ('rx', 'ry', 'rz'), l1_k2)
    emit_track(elb_l, 'skill_2', ('rx', 'ry', 'rz'), l2_k2)
    st_top.motion('skill_2', 'rx', sa_k2)
    st_bot.motion('skill_2', 'rx', [(t, -a) for t, a in sa_k2])
    st_top_ext.motion('skill_2', 'y', se_k2)
    st_bot_ext.motion('skill_2', 'y', [(t, -e) for t, e in se_k2])
    emit_track(arrow, 'skill_2', ('x', 'y', 'z'), ap_k2)
    emit_track(arrow, 'skill_2', ('rx', 'ry', 'rz'), ar_k2)

    # FULL TRANSFORM: Graceful kneeling crouch ('fold') & heroic rise ('deploy')
    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -10.0), (.78, -28.0), (1.00, -28.0)])
    bow.motion('fold', 'rx', [(0.00, 0.0), (.22, 10.0), (.78, 28.0), (1.00, 28.0)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -14.0), (.78, -44.0), (1.00, -44.0)])
    elb_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -12.0), (.78, -46.0), (1.00, -46.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -28.0), (.24, -24.0), (.78, -3.0), (1.00, 0.0)])
    bow.motion('deploy', 'rx', [(0.00, 28.0), (.24, 24.0), (.78, 3.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -44.0), (.24, -38.0), (.78, -4.0), (1.00, 0.0)])
    elb_l.motion('deploy', 'rx', [(0.00, -46.0), (.24, -40.0), (.78, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Artemis Titan Assembly
# ---------------------------------------------------------------------------

def build_artemis_titan(lod):
    m = Model('ArtemisTitan', 75, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.22))

    build_artemis_legs(m, pelvis)
    build_artemis_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .026)
    waves(pelvis, 'move_loop', 'z', .050, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.18, -.08), (.66, -.10), (.82, -.04), (1.00, 0.0)])
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.14, -.06), (.90, -.06), (1.00, 0.0)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.16), (.74, -.98), (1.00, -.98)])
    pelvis.motion('deploy', 'z', [(0.00, -.98), (.20, -.92), (.78, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='artemis',
        build_fn=build_artemis_titan,
        theme=ARTEMIS_THEME,
        accent_cfg=ARTEMIS_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.2,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )