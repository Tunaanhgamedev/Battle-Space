"""Standalone Mythology Titan: 03. Athena — Aegis Goddess Titan.
Strictly aligned to '03. ATHENA (AEGIS GODDESS TITAN)' hero & 3-view turnaround sheet.
Upgrades & Grip Fixes:
  - Solid Right-Hand Spear Grip: armored gauntlet palm, 4 curled finger plates, thumb &
    ribbed grip collar centered dead-on the Phalanx Spear shaft inside 'SpearPivot' so the
    hand visibly holds & rotates naturally with the weapon in every attack/skill clip!
  - Solid Left-Arm Aegis Shield Mount: forearm clamp cradle + inner vertical handle bar
    gripped tightly by the sculpted left armored fist, angled cleanly forward (-36° yaw)
    so the translucent cyan Hex Shield & Owl Emblem face outward-forward with ZERO gap!
  - Slim Flowing War-Skirt Panels: thinned SkirtL/R (0.08m) for a sleek, feminine silhouette.
  - Twin Collinear Wing Rail-Cannons ('ShoulderCannonL/R') swivelling forward in 'skill_1'
    (Aegis Counter) & full Titan <-> Commander 'fold'/'deploy' transformation.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.48m head, ~5.15m crest).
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

# Aegis Goddess Titan palette: pearl ceramic white, Greek royal blue, sleek dark alloy & cyan
ATHENA_THEME = {
    'ink': (.010, .015, .026),
    'dark': (.050, .066, .102),
    'steel': (.20, .25, .34),
    'silver': (.60, .64, .70),
    'bone': (.90, .92, .96),
    'team': (.08, .34, .84),
    'lamp': (.16, .95, 1.0),
}
# 4th material slot: radiant translucent cyan holographic plasma for Aegis Shield, Spear & Hair
ATHENA_PLASMA = {
    'name': 'BS_AthenaPlasma',
    'color': (.22, .93, 1.0),
    'metal': .06,
    'rough': .08,
    'alpha': .56,
    'emission': 3.5,
}
REF_IMAGE = 'Gemini_Generated_Image_0a8ef785d185cb1b (1).png'

# Dedicated Titan skill clips matching athena_aegis_counter & athena_phalanx_spear_nova
EXTRA_CLIPS = {
    'skill_1': (236, 42),
    'skill_2': (284, 48),
}


# ---------------------------------------------------------------------------
# Reusable Aegis Owl Hex Shield & Shoulder Rail-Cannon Builders (Shared w/ HQ)
# ---------------------------------------------------------------------------

def build_aegis_hex_shield(part, cx, cy, cz, yaw_deg=-36.0, sc=1.0):
    """Build Athena's translucent cyan Hexagonal Aegis Shield with exact rotated local basis.
    Negative yaw_deg rotates the outer +X face cleanly forward toward -Y!
    """
    yr = yaw_deg * pi / 180.0
    e_out = Vector((cos(yr), sin(yr), 0.0))      # Outer face normal
    e_lat = Vector((-sin(yr), cos(yr), 0.0))     # Lateral width axis
    e_up = Vector((0.0, 0.0, 1.0))               # Vertical height axis
    c = Vector((cx, cy, cz))

    def pt(ox, oy, oz):
        return tuple(c + e_out * (ox * sc) + e_lat * (oy * sc) + e_up * (oz * sc))

    # Main translucent cyan hexagonal holographic shield plate
    slab(part, ACCENT, pt(0.0, 0.0, 0.0), (.065 * sc, .86 * sc, 1.56 * sc),
         rot=(0, 0, yaw_deg), chamfer=.18 * sc, taper=(.86, .58))
    # Bright glowing cyan hexagonal circuit veins on outer shield face (aligned to e_out/e_lat!)
    for dz_v in (-.38, .38):
        slab(part, LAMP, pt(.036, 0.0, dz_v), (.020 * sc, .055 * sc, .44 * sc),
             rot=(0, 0, yaw_deg), level=0)
        for dy_v in (-.22, .22):
            slab(part, LAMP, pt(.034, dy_v, dz_v * .82),
                 (.018 * sc, .035 * sc, .32 * sc), rot=(0, 0, yaw_deg), level=0)

    # Horizontal ceramic-white armored cross-brace & inner backing spine
    slab(part, DARK, pt(-.025, 0.0, 0.0), (.09 * sc, .90 * sc, .24 * sc),
         rot=(0, 0, yaw_deg), chamfer=.04 * sc)
    slab(part, BONE, pt(.022, 0.0, 0.0), (.10 * sc, .88 * sc, .22 * sc),
         rot=(0, 0, yaw_deg), chamfer=.04 * sc)
    slab(part, TEAM, pt(.042, 0.0, 0.0), (.08 * sc, .70 * sc, .10 * sc),
         rot=(0, 0, yaw_deg), chamfer=.02 * sc, level=1)

    # Central hexagonal Aegis Owl Crest medallion (exact outer face alignment!)
    slab(part, BONE, pt(.058, 0.0, 0.0), (.10 * sc, .36 * sc, .42 * sc),
         rot=(0, 0, yaw_deg), chamfer=.09 * sc)
    slab(part, ACCENT, pt(.098, 0.0, 0.0), (.04 * sc, .26 * sc, .32 * sc),
         rot=(0, 0, yaw_deg), chamfer=.06 * sc, level=1)
    for dy_e in (-.065, .065):
        slab(part, LAMP, pt(.118, dy_e, .045),
             (.022 * sc, .065 * sc, .042 * sc), rot=(0, 0, yaw_deg), level=0)
    slab(part, LAMP, pt(.118, 0.0, -.05),
         (.022 * sc, .045 * sc, .095 * sc), rot=(0, 0, yaw_deg), level=0)


def build_sculpted_grip_hand(part, hx, hy, hz, side_s=-1):
    """Build a sculpted armored gauntlet hand tightly gripping a vertical shaft/handle at (hx, hy, hz).
    side_s = -1 for Right Hand (-X), +1 for Left Hand (+X).
    """
    # Armored back-of-hand & outer knuckle guard wrapping outside of shaft
    slab(part, DARK, (hx + side_s * .042, hy + .018, hz), (.075, .13, .15), chamfer=.025)
    slab(part, BONE, (hx + side_s * .068, hy + .020, hz + .01), (.048, .12, .13), chamfer=.02)
    # 4 Curled armored fingers wrapping tightly across front (-Y) and inner side of handle!
    for k in range(4):
        fz = hz - .054 + k * .036
        slab(part, DARK, (hx, hy - .056, fz), (.125, .046, .030), chamfer=.008)
        slab(part, STEEL, (hx - side_s * .048, hy - .014, fz), (.042, .085, .028),
             chamfer=.006, level=1)
    # Armored opposing thumb locking over the upper inner side of the grip!
    slab(part, DARK, (hx - side_s * .035, hy - .038, hz + .068), (.095, .058, .036),
         rot=(0, side_s * 16, 0), chamfer=.010)
    slab(part, BONE, (hx + side_s * .018, hy - .050, hz + .072), (.052, .034, .030),
         rot=(0, side_s * 16, 0), chamfer=.008, level=1)


def build_wing_rail_cannon(m, parent, name, px, py, pz, side_s=1, sc=1.0, elev_deg=60.0):
    """Build a sleek collinear winged shoulder rail-cannon pointing forward-up at elev_deg.
    Rotating +rx swings the barrel smoothly down from elev_deg toward horizontal forward (-Y)!
    """
    can = m.part(name, parent, (px, py, pz))
    el_rad = elev_deg * pi / 180.0
    e_fwd = Vector((0.0, -cos(el_rad), sin(el_rad))).normalized()
    e_side = Vector((1.0, 0.0, 0.0))
    e_up = e_side.cross(e_fwd).normalized()

    p0 = Vector((px, py, pz))
    can.rod(DARK, (px - .09 * sc, py, pz), (px + .09 * sc, py, pz), .12 * sc, 10, .12 * sc)
    can.rod(SILVER, (px - .11 * sc, py, pz), (px + .11 * sc, py, pz), .065 * sc, 8, .065 * sc, level=1)

    p_mid = p0 + e_fwd * (.56 * sc)
    oriented_prism(can, BONE, p_mid, e_side, e_up, e_fwd,
                   [(-.46 * sc, .16 * sc, .24 * sc), (.54 * sc, .09 * sc, .13 * sc)],
                   chamfer_ratio=.16)
    oriented_prism(can, TEAM, p0 + e_fwd * (.24 * sc) + e_up * (.04 * sc), e_side, e_up, e_fwd,
                   [(-.18 * sc, .18 * sc, .14 * sc), (.22 * sc, .14 * sc, .12 * sc)],
                   chamfer_ratio=.12, level=1)
    oriented_prism(can, DARK, p_mid + e_fwd * (.16 * sc), e_side, e_up, e_fwd,
                   [(-.38 * sc, .07 * sc, .09 * sc), (.46 * sc, .06 * sc, .07 * sc)],
                   chamfer_ratio=.08, level=1)
    oriented_prism(can, LAMP, p_mid + e_fwd * (.18 * sc), e_side, e_up, e_fwd,
                   [(-.32 * sc, .185 * sc, .038 * sc), (.38 * sc, .115 * sc, .028 * sc)],
                   chamfer_ratio=.06)

    p_tip = p0 + e_fwd * (1.16 * sc)
    m.part(f'{name}Muzzle', can, tuple(p_tip))
    return can


# ---------------------------------------------------------------------------
# 1. Slender Feminine Goddess Legs, Slim Flowing Skirt & Graceful Stride
# ---------------------------------------------------------------------------

def build_athena_legs(m, pelvis):
    """Build slender, feminine athletic legs with tapered heeled greaves & slim flowing skirt."""
    slab(pelvis, DARK, (0.0, 0.0, 2.22), (.68, .50, .34), chamfer=.08)
    slab(pelvis, BONE, (0.0, -.20, 2.20), (.34, .26, .42), chamfer=.07, taper=(.72, .80))
    slab(pelvis, TEAM, (0.0, -.30, 2.28), (.20, .12, .14), chamfer=.03, level=1)

    for s in (-1, 1):
        slab(pelvis, BONE, (s * .42, -.02, 2.12), (.18, .52, .44),
             rot=(0, -s * 18, 0), chamfer=.06, taper=(.84, .88))
        slab(pelvis, TEAM, (s * .46, -.02, 2.28), (.11, .42, .12),
             rot=(0, -s * 18, 0), chamfer=.03, level=1)

    # Slim Flowing 4-Panel Pteryges War Skirt (sleek 0.08m thin cloth-armor plates!)
    for s, tag in ((-1, 'L'), (1, 'R')):
        sk = m.part('Skirt' + tag, pelvis, (s * .44, .06, 2.16))
        slab(sk, BONE, (s * .58, .18, 1.40), (.08, .56, 1.50),
             rot=(8, -s * 16, -s * 20), chamfer=.03, taper=(.95, .90))
        slab(sk, TEAM, (s * .54, .16, 1.40), (.05, .52, 1.44),
             rot=(8, -s * 16, -s * 20), chamfer=.02, taper=(.95, .90), level=1)
        waves(sk, 'idle_loop', 'ry', -s * 2.5)
        waves(sk, 'move_loop', 'rx', 9.0, cycles=2)
        sk.motion('skill_2', 'ry', [(0.00, 0.0), (.24, -s * 16.0), (.60, -s * 22.0), (1.00, 0.0)])
        sk.motion('fold', 'ry', [(0.00, 0.0), (.74, -s * 20.0), (1.00, -s * 20.0)])
        sk.motion('deploy', 'ry', [(0.00, -s * 20.0), (.74, 0.0), (1.00, 0.0)])

    sk_front = m.part('SkirtFront', pelvis, (0.0, -.26, 2.12))
    slab(sk_front, BONE, (0.0, -.34, 1.62), (.32, .065, .92), rot=(-10, 0, 0),
         chamfer=.03, taper=(.64, .85))
    slab(sk_front, TEAM, (0.0, -.30, 1.62), (.40, .05, .84), rot=(-10, 0, 0),
         chamfer=.025, taper=(.74, .85), level=1)
    waves(sk_front, 'move_loop', 'rx', -10.0, cycles=2)
    sk_front.motion('fold', 'rx', [(0.00, 0.0), (.74, -26.0), (1.00, -26.0)])
    sk_front.motion('deploy', 'rx', [(0.00, -26.0), (.74, 0.0), (1.00, 0.0)])

    sk_back = m.part('SkirtBack', pelvis, (0.0, .28, 2.14))
    slab(sk_back, BONE, (0.0, .48, 1.38), (.76, .08, 1.50), rot=(14, 0, 0),
         chamfer=.04, taper=(1.28, .88))
    slab(sk_back, TEAM, (0.0, .44, 1.72), (.42, .09, .74), rot=(14, 0, 0),
         chamfer=.03, taper=(.88, .86), level=1)
    waves(sk_back, 'idle_loop', 'rx', 2.0)
    waves(sk_back, 'move_loop', 'rx', 8.5, cycles=2)

    # Slender Long Athletic Goddess Legs (Hip ±0.32 -> Knee ±0.37 -> Foot ±0.41)
    for s, label, phase in ((-1, 'L', 0.0), (1, 'R', .5)):
        hx, kx, fx = s * .32, s * .37, s * .41

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.12))
        hip.rod(DARK, (hx, 0.0, 2.12), (kx, -.02, 1.18), .155, 10, .140)
        p_th = Vector(((hx + kx) * .5, -.02, 1.66))
        slab(hip, BONE, (p_th.x + s * .01, -.03, 1.66), (.36, .42, .88),
             rot=(2, -s * 4, 0), chamfer=.10, taper=(.80, .82))
        slab(hip, SILVER, (p_th.x + s * .16, -.01, 1.68), (.10, .28, .50),
             rot=(2, -s * 4, 0), chamfer=.03, level=1)

        knee = m.part('Knee' + label, hip, (kx, -.02, 1.18))
        knee.rod(DARK, (kx - .14, -.01, 1.18), (kx + .14, -.01, 1.18), .14, 10, .14)
        slab(knee, BONE, (kx, -.20, 1.20), (.26, .18, .36), chamfer=.06, taper=(.72, .82))
        slab(knee, SILVER, (kx, -.24, 1.06), (.18, .10, .12), chamfer=.02, level=1)

        knee.rod(DARK, (kx, 0.0, 1.14), (fx, .01, .22), .135, 10, .115)
        p_sh = Vector(((kx + fx) * .5, -.01, .68))
        slab(knee, BONE, (p_sh.x + s * .01, -.01, .68), (.34, .40, .88),
             rot=(-2, -s * 3, 0), chamfer=.10, taper=(.74, .78))
        slab(knee, SILVER, (p_sh.x, -.19, .80), (.20, .09, .24), chamfer=.03, level=1)
        slab(knee, TEAM, (p_sh.x + s * .14, .06, .62), (.10, .24, .44), chamfer=.03, level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .22))
        f_yaw = -s * 9.0
        slab(foot, BONE, (fx, -.06, .16), (.28, .44, .18), rot=(0, 0, f_yaw), chamfer=.06)
        slab(foot, TEAM, (fx, -.28, .08), (.22, .26, .14), rot=(0, 0, f_yaw),
             chamfer=.05, taper=(.56, .74))
        slab(foot, TEAM, (fx, .14, .09), (.16, .16, .18), rot=(0, 0, f_yaw), chamfer=.03)
        slab(foot, DARK, (fx, -.04, .05), (.20, .18, .08), rot=(0, 0, f_yaw), level=1)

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
# 2. Athena Upper Body: Hourglass Torso, Winged Helm, Hair, Spear & Aegis
# ---------------------------------------------------------------------------

def build_athena_upper_body(m, pelvis):
    """Build Hourglass Torso, Winged Helm, Flowing Hair, Shoulder Cannons, Spear & Shield."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.40))

    # 1. Slim Hourglass Abdomen & Sculpted Feminine Chest Armor
    slab(torso, DARK, (0.0, 0.0, 2.64), (.46, .40, .50), chamfer=.08)
    slab(torso, BONE, (0.0, -.16, 2.74), (.42, .16, .34), chamfer=.05, taper=(.78, .85))
    slab(torso, DARK, (0.0, .02, 3.16), (.84, .60, .64), chamfer=.14)
    slab(torso, BONE, (0.0, -.04, 3.22), (.92, .64, .68), chamfer=.16, taper=(1.12, .90))
    for s in (-1, 1):
        slab(torso, BONE, (s * .22, -.28, 3.14), (.34, .26, .30),
             rot=(-10, -s * 10, -s * 14), chamfer=.10)
        slab(torso, SILVER, (s * .26, -.28, 3.36), (.28, .16, .10),
             rot=(-12, -s * 14, -s * 10), chamfer=.03, level=1)
    torso.rod(DARK, (0.0, -.30, 3.32), (0.0, -.39, 3.32), .16, 14, .14)
    orb(torso, LAMP, (0.0, -.38, 3.32), .11, 12)

    slab(torso, BONE, (0.0, .44, 3.24), (.66, .36, .72), chamfer=.10, taper=(.86, .90))
    slab(torso, SILVER, (0.0, .60, 3.34), (.38, .08, .30), chamfer=.03, level=1)
    for s in (-1, 1):
        torso.rod(DARK, (s * .20, .48, 2.94), (s * .24, .62, 2.68), .14, 10, .11)
        torso.rod(LAMP, (s * .23, .60, 2.71), (s * .25, .64, 2.65), .075, 8, .055, level=0)

    # 2. Winged Corinthian Helmet, Tall Blue Crest & Cascading Cyan Energy Hair
    head = m.part('Head', torso, (0.0, 0.0, 3.64))
    head.rod(DARK, (0.0, 0.0, 3.56), (0.0, 0.0, 3.78), .13, 10, .12)
    slab(head, BONE, (0.0, .02, 4.02), (.34, .40, .38), chamfer=.10, taper=(.80, .82))
    slab(head, DARK, (0.0, -.13, 3.96), (.25, .18, .22), chamfer=.06)
    slab(head, BONE, (0.0, -.20, 3.92), (.09, .14, .14), rot=(14, 0, 0), chamfer=.025)
    slab(head, TEAM, (0.0, -.20, 4.14), (.12, .10, .18), chamfer=.03, taper=(.45, .65))
    for s in (-1, 1):
        slab(head, LAMP, (s * .078, -.21, 3.98), (.090, .040, .036), rot=(0, s * 16, -s * 20))
        slab(head, BONE, (s * .20, .04, 4.12), (.055, .36, .13),
             rot=(-32, s * 12, -s * 24), chamfer=.02, taper=(.48, .70))
        slab(head, SILVER, (s * .19, .06, 4.06), (.040, .28, .065),
             rot=(-32, s * 12, -s * 24), level=1)

    slab(head, SILVER, (0.0, .04, 4.24), (.10, .38, .12), chamfer=.03, level=1)
    slab(head, TEAM, (0.0, .12, 4.54), (.11, .58, .44), rot=(14, 0, 0),
         chamfer=.06, taper=(.72, .56))
    slab(head, TEAM, (0.0, .34, 4.28), (.10, .24, .46), rot=(36, 0, 0),
         chamfer=.05, taper=(.65, .70), level=1)

    hair_specs = [
        ('Mid',  0.00, .28, 3.94, 1.02, .18, 0.0),
        ('L',   -.14,  .26, 3.92,  .88, .14, -14.0),
        ('R',    .14,  .26, 3.92,  .88, .14,  14.0),
    ]
    for htag, hx, hy, hz, hlen, hw, hyaw in hair_specs:
        hair = m.part('Hair' + htag, head, (hx, hy, hz))
        slab(hair, ACCENT, (hx, hy + .26, hz - hlen * .46), (hw, .10, hlen),
             rot=(26, 0, hyaw), chamfer=.05, taper=(.38, .68))
        slab(hair, LAMP, (hx, hy + .24, hz - hlen * .42), (hw * .48, .06, hlen * .86),
             rot=(26, 0, hyaw), chamfer=.03, taper=(.30, .60), level=1)
        waves(hair, 'idle_loop', 'rx', 5.0 if htag == 'Mid' else 3.5)
        waves(hair, 'move_loop', 'rx', 14.0 if htag == 'Mid' else 11.0, cycles=2)
        hair.motion('skill_2', 'rx', [(0.00, 0.0), (.24, 22.0), (.56, 30.0), (1.00, 0.0)])

    waves(head, 'idle_loop', 'rz', 5.5)
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.80, -.14), (1.00, -.14)])
    head.motion('deploy', 'z', [(0.00, -.14), (.22, -.12), (.78, .02), (1.00, 0.0)])

    # 3. TWIN WING-STYLE SHOULDER RAIL-CANNONS ('ShoulderCannonL/R' for Skill 1: Aegis Counter)
    for s, tag, phase_o in ((-1, 'R', 0.0), (1, 'L', .12)):
        cx, cy, cz = s * .56, .48, 3.68
        torso.rod(DARK, (s * .28, .46, 3.38), (cx, cy, cz), .068, 8, .056)
        can = build_wing_rail_cannon(m, torso, 'ShoulderCannon' + tag, cx, cy, cz,
                                     side_s=s, sc=1.0, elev_deg=60.0)
        waves(can, 'idle_loop', 'rx', 2.5)
        can.motion('skill_1', 'rx', [
            (0.00, 0.0), (.14, 58.0),
            (.26 + phase_o, 52.0), (.34 + phase_o, 58.0),
            (.48 + phase_o, 52.0), (.56 + phase_o, 58.0),
            (.70 + phase_o, 52.0), (.78 + phase_o, 58.0),
            (1.00, 0.0),
        ])
        can.motion('skill_2', 'rx', [(0.00, 0.0), (.22, -16.0), (.78, -14.0), (1.00, 0.0)])
        can.motion('fold', 'rx', [(0.00, 0.0), (.76, -28.0), (1.00, -28.0)])
        can.motion('deploy', 'rx', [(0.00, -28.0), (.76, 4.0), (1.00, 0.0)])

    # 4. RIGHT ARM (-X = character's right) + SOLIDLY GRIPPED PHALANX SPEAR ('SpearPivot')!
    sh_r = (-.66, 0.0, 3.38)
    arm_r = m.part('ArmR', torso, sh_r)
    slab(arm_r, BONE, (-.82, 0.0, 3.50), (.54, .56, .28), rot=(0, 22, 0), chamfer=.08, taper=(.80, .86))
    slab(arm_r, TEAM, (-.96, 0.0, 3.44), (.46, .52, .14), rot=(0, 32, 0), chamfer=.05)
    slab(arm_r, BONE, (-.98, .02, 3.60), (.42, .42, .10), rot=(0, 36, 0), chamfer=.03, level=1)
    arm_r.rod(SILVER, (-.68, -.26, 3.32), (-.68, -.35, 3.32), .13, 12, .11)
    arm_r.rod(DARK, (-.68, -.28, 3.32), (-.68, -.37, 3.32), .075, 10, .068, level=1)

    # Slender bicep & forearm reaching cleanly into exact Spear grip center (-1.08, -0.34, 2.28)!
    sx, sy, sz_grip = -1.08, -.34, 2.28
    arm_r.rod(DARK, (-.72, 0.0, 3.28), (-.90, -.06, 2.74), .115, 10, .105)
    slab(arm_r, BONE, (-.81, -.03, 3.00), (.24, .26, .46), rot=(-6, 16, 0), chamfer=.06)
    arm_r.rod(DARK, (-.90, -.06, 2.74), (sx, sy, sz_grip), .105, 10, .092)
    slab(arm_r, BONE, (-.98, -.18, 2.54), (.24, .26, .44), rot=(-28, 18, 0), chamfer=.06)
    slab(arm_r, TEAM, (-1.05, -.19, 2.54), (.09, .20, .30), rot=(-28, 18, 0), level=1)
    # Armored wrist cuff meeting the gripping hand cleanly
    arm_r.rod(SILVER, (-1.03, -.28, 2.38), (sx, sy, sz_grip + .04), .098, 10, .086)

    # INDEPENDENT WRIST PIVOT ('SpearPivot' centered dead-on the fist & shaft!)
    # Sculpted armored hand wraps DIRECTLY around the ribbed grip collar -> zero gap in all clips!
    spear = m.part('SpearPivot', arm_r, (sx, sy, sz_grip))
    build_sculpted_grip_hand(spear, sx, sy, sz_grip, side_s=-1)

    # Ribbed handle grip sleeve & metallic hand-stop collars framing her fist!
    spear.rod(DARK, (sx, sy, .32), (sx, sy, 3.10), .048, 10, .048)
    spear.rod(STEEL, (sx, sy, sz_grip - .16), (sx, sy, sz_grip + .16), .058, 10, .058)
    spear.rod(SILVER, (sx, sy, sz_grip + .15), (sx, sy, sz_grip + .21), .082, 10, .072)
    spear.rod(SILVER, (sx, sy, sz_grip - .21), (sx, sy, sz_grip - .15), .076, 10, .082)
    # Bottom pommel spike
    spear.rod(SILVER, (sx, sy, .24), (sx, sy, .40), .072, 8, .054)
    spear.rod(ACCENT, (sx, sy, .04), (sx, sy, .28), .018, 8, .062)
    # Glowing cyan energy conduit coil & winged cross-fangs below spearhead
    spear.rod(SILVER, (sx, sy, 2.86), (sx, sy, 3.18), .095, 10, .12)
    for sc_x in (-1, 1):
        spear.rod(LAMP, (sx, sy, 2.90), (sx + sc_x * .15, sy, 3.04), .026, 6, .026, level=1)
        spear.rod(LAMP, (sx + sc_x * .15, sy, 3.04), (sx, sy, 3.16), .026, 6, .026, level=1)
        slab(spear, SILVER, (sx + sc_x * .15, sy, 3.32), (.10, .08, .38),
             rot=(0, sc_x * 16, 0), chamfer=.025, taper=(.36, .58))
    # Translucent Cyan Plasma Phalanx Spearhead Blade (z = 3.14..4.52!)
    slab(spear, SILVER, (sx, sy, 3.44), (.12, .085, .56), chamfer=.025, taper=(.46, .58))
    slab(spear, ACCENT, (sx, sy, 3.84), (.30, .070, 1.32), chamfer=.05, taper=(.12, .42))
    slab(spear, LAMP, (sx, sy, 3.78), (.11, .082, 1.08), chamfer=.025, taper=(.16, .48))

    m.part('GroundMuzzle', spear, (sx, sy, 4.54))
    m.part('AirMuzzle', spear, (sx, sy, 4.54))
    m.part('SpearOrigin', spear, (sx, sy, 4.54))

    # 5. LEFT ARM (+X = character's left) + CLAMPED & GRIPPED AEGIS OWL SHIELD!
    sh_l = (.66, 0.0, 3.38)
    arm_l = m.part('ArmL', torso, sh_l)
    slab(arm_l, BONE, (.82, 0.0, 3.50), (.54, .56, .28), rot=(0, -22, 0), chamfer=.08, taper=(.80, .86))
    slab(arm_l, TEAM, (.96, 0.0, 3.44), (.46, .52, .14), rot=(0, -32, 0), chamfer=.05)
    slab(arm_l, BONE, (.98, .02, 3.60), (.42, .42, .10), rot=(0, -36, 0), chamfer=.03, level=1)
    arm_l.rod(SILVER, (.68, -.26, 3.32), (.68, -.35, 3.32), .13, 12, .11)
    arm_l.rod(DARK, (.68, -.28, 3.32), (.68, -.37, 3.32), .075, 10, .068, level=1)

    # Slender bicep & forearm terminating squarely inside the shield handle grip at (0.98, -0.26, 2.30)
    lhx, lhy, lhz = .98, -.26, 2.30
    arm_l.rod(DARK, (.72, 0.0, 3.28), (.88, -.05, 2.74), .115, 10, .105)
    slab(arm_l, BONE, (.80, -.02, 3.00), (.24, .26, .46), rot=(-6, -15, 0), chamfer=.06)
    arm_l.rod(DARK, (.88, -.05, 2.74), (lhx, lhy, lhz), .105, 10, .092)
    slab(arm_l, BONE, (.93, -.16, 2.52), (.24, .26, .44), rot=(-24, -13, 0), chamfer=.06)
    # Armored wrist cuff + sculpted left gauntlet tightly gripping the shield handle!
    arm_l.rod(SILVER, (.96, -.21, 2.40), (lhx, lhy, lhz + .04), .098, 10, .086)
    build_sculpted_grip_hand(arm_l, lhx, lhy, lhz, side_s=1)

    # AEGIS SHIELD PIVOT anchored at the forearm grip + solid dark-steel clamp & inner handle!
    # yaw_deg = -36.0 turns the glowing Owl face cleanly FORWARD-OUTWARD (-Y/+X)!
    sh_yaw = -36.0
    sh_rad = sh_yaw * pi / 180.0
    sh_out = Vector((cos(sh_rad), sin(sh_rad), 0.0))
    shx, shy, shz = 1.12, -.28, 2.48
    p_sh_back = Vector((shx, shy, shz)) - sh_out * .05

    shield = m.part('AegisShieldPivot', arm_l, (lhx, lhy, lhz))
    build_aegis_hex_shield(shield, shx, shy, shz, yaw_deg=sh_yaw, sc=1.0)

    # Solid Forearm Mounting Clamp & Vertical Handle Bar linking shield directly into forearm & fist!
    # 1) Forearm cuff strap wrapping upper forearm at (.94, -.17, 2.54)
    shield.rod(DARK, (.93, -.16, 2.54), tuple(p_sh_back + Vector((0, 0, .06))), .068, 8, .058)
    shield.rod(STEEL, (.93, -.16, 2.54), (.95, -.19, 2.46), .142, 10, .138, level=1)
    # 2) Inner vertical grip handle bar passing DEAD-CENTER through the sculpted left fist!
    shield.rod(DARK, (lhx, lhy, lhz - .13), (lhx, lhy, lhz + .14), .042, 8, .042)
    shield.rod(STEEL, (lhx, lhy, lhz + .13), tuple(p_sh_back + Vector((0, 0, -.04))), .042, 6, .042)
    shield.rod(STEEL, (lhx, lhy, lhz - .12), tuple(p_sh_back + Vector((0, 0, -.22))), .040, 6, .040)

    m.part('AegisShieldCenter', shield, tuple(Vector((shx, shy, shz)) + sh_out * .12))

    # --- Fluid, Graceful Combat, Stride, Skill & Transform Choreography ---
    waves(arm_r, 'idle_loop', 'rx', 2.0)
    waves(arm_l, 'idle_loop', 'rx', -2.0)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 14), (.50, 0), (.75, -14), (1, 0)])
    spear.motion('move_loop', 'rx', [(0, 8), (.25, -4), (.50, 8), (.75, 20), (1, 8)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -14), (.50, 0), (.75, 14), (1, 0)])

    # BASIC GROUND ATTACK: Graceful lunging spear thrust (ArmR -32° + Spear +118° = +86° straight -Y!)
    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.18, -32.0), (.56, -32.0), (.82, -10.0), (1.00, 0.0)])
    spear.motion('fire_ground', 'rx', [(0.00, 0.0), (.18, 118.0), (.46, 118.0), (.58, 108.0), (.82, 32.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.20, -28.0), (.74, -24.0), (1.00, 0.0)])

    # BASIC AIR ATTACK: Spear angled cleanly skyward (ArmR -48° + Spear +96° = +48° up!)
    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.18, -48.0), (.56, -48.0), (.82, -14.0), (1.00, 0.0)])
    spear.motion('fire_air', 'rx', [(0.00, 0.0), (.18, 96.0), (.48, 96.0), (.58, 86.0), (.82, 26.0), (1.00, 0.0)])
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -34.0), (.74, -28.0), (1.00, 0.0)])

    # SKILL 1 — AEGIS COUNTER (athena_aegis_counter):
    # ArmL swings forward (-34° rz) & lifts (-58° rx) -> Aegis Shield faces SQUARE DEAD-AHEAD (-Y)!
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.16, -58.0), (.82, -58.0), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rz', [(0.00, 0.0), (.16, -34.0), (.82, -34.0), (1.00, 0.0)])
    shield.motion('skill_1', 'rz', [(0.00, 0.0), (.16, -18.0), (.82, -18.0), (1.00, 0.0)])
    arm_r.motion('skill_1', 'rx', [(0.00, 0.0), (.16, -24.0), (.82, -22.0), (1.00, 0.0)])
    spear.motion('skill_1', 'rx', [(0.00, 0.0), (.16, 56.0), (.82, 54.0), (1.00, 0.0)])

    # SKILL 2 — PHALANX SPEAR NOVA (athena_phalanx_spear_nova):
    # Fluid overhead spear channel -> swift downward phalanx plant & shield wave!
    arm_r.motion('skill_2', 'rx', [
        (0.00, 0.0), (.24, -58.0), (.36, -58.0), (.54, -26.0), (.80, -24.0), (1.00, 0.0),
    ])
    spear.motion('skill_2', 'rx', [
        (0.00, 0.0), (.24, 58.0), (.36, 58.0), (.54, 30.0), (.80, 28.0), (1.00, 0.0),
    ])
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.24, -26.0), (.54, -38.0), (.80, -34.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'ry', [(0.00, 0.0), (.24, -10.0), (.54, -26.0), (.80, -22.0), (1.00, 0.0)])

    # FULL TRANSFORM: Graceful kneeling phalanx tuck ('fold') & heroic rise ('deploy')
    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -8.0), (.78, -22.0), (1.00, -22.0)])
    spear.motion('fold', 'rx', [(0.00, 0.0), (.22, 8.0), (.78, 22.0), (1.00, 22.0)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -16.0), (.78, -50.0), (1.00, -50.0)])
    arm_l.motion('fold', 'rz', [(0.00, 0.0), (.22, -10.0), (.78, -28.0), (1.00, -28.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -22.0), (.24, -20.0), (.78, -4.0), (1.00, 0.0)])
    spear.motion('deploy', 'rx', [(0.00, 22.0), (.24, 20.0), (.78, 4.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -50.0), (.24, -44.0), (.78, -6.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rz', [(0.00, -28.0), (.24, -24.0), (.78, -3.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Athena Titan Assembly
# ---------------------------------------------------------------------------

def build_athena_titan(lod):
    m = Model('AthenaTitan', 65, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.22))

    build_athena_legs(m, pelvis)
    build_athena_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .028)
    waves(pelvis, 'move_loop', 'z', .052, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.18, -.06), (.82, -.06), (1.00, 0.0)])
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.24, .09), (.54, -.15), (.80, -.12), (1.00, 0.0)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.16), (.74, -.98), (1.00, -.98)])
    pelvis.motion('deploy', 'z', [(0.00, -.98), (.20, -.92), (.78, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='athena',
        build_fn=build_athena_titan,
        theme=ATHENA_THEME,
        accent_cfg=ATHENA_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.2,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )