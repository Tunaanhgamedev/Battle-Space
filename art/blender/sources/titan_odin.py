"""Standalone Mythology Titan: 02. Odin — Allfather Tactical Titan.
Strictly aligned to '02. ODIN ALLFATHER TACTICAL TITAN' hero & 3-view turnaround sheet.
Fixes & Upgrades:
  - Collinear Left Forearm Twin-Barrel Autocannon: receiver, ammo drum, optic & twin barrels
    built strictly along the exact same forward-downward vector (-18° rx) -> 100% straight!
  - Detached Raven Perch Rail: perch bar bolted to 'parent' (shoulder/HQ) instead of 'raven'
    so both mechanical ravens fly off cleanly in 'skill_2' & 'odin_gungnir_wrath'.
  - Independent 'GungnirPivot' wrist for forward spear thrusts in 'skill_1' & full 'fold'/'deploy'.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.68m head, ~5.35m raven wings).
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

# Allfather Tactical Titan palette: ceramic white, Norse royal blue, dark gunmetal & cyan plasma
ODIN_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.052, .068, .100),
    'steel': (.20, .25, .33),
    'silver': (.52, .58, .66),
    'bone': (.87, .90, .94),
    'team': (.08, .32, .80),
    'lamp': (.14, .94, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for Gungnir blade, pommel & HQ rune shields
ODIN_PLASMA = {
    'name': 'BS_OdinPlasma',
    'color': (.20, .92, 1.0),
    'metal': .08,
    'rough': .10,
    'alpha': .62,
    'emission': 3.4,
}
REF_IMAGE = 'Gemini_Generated_Image_2ef8fc7312147351 (1).png'

# Dedicated Titan skill clips matching odin_gungnir_piercer & odin_twin_raven_swarm
EXTRA_CLIPS = {
    'skill_1': (236, 36),
    'skill_2': (280, 48),
}


# ---------------------------------------------------------------------------
# Reusable Mechanical Raven (Huginn & Muninn) Builder — Shared with hq_odin.py
# ---------------------------------------------------------------------------

def build_mechanical_raven(m, parent, name, px, py, pz, side_s=1, sc=1.0):
    """Build an articulated mechanical Norse Raven perched at (px, py, pz) facing -Y.
    The perch rail stays bolted to 'parent' so ONLY the raven lifts off when flying!
    """
    # Stationary mechanical perch bar attached to 'parent' (NEVER flies with the raven!)
    parent.rod(DARK, (px - .14 * sc, py, pz), (px + .14 * sc, py, pz), .035 * sc, 6, .035 * sc, level=1)

    raven = m.part(name, parent, (px, py, pz))

    # Twin mechanical talons perched atop the rail
    for tx in (-.07, .07):
        raven.rod(STEEL, (px + tx * sc, py, pz + .02 * sc),
                  (px + tx * sc, py - .03 * sc, pz + .15 * sc),
                  .024 * sc, 6, .022 * sc, level=1)

    # Sleek armored raven torso & fanned metallic tail feathers
    slab(raven, DARK, (px, py + .04 * sc, pz + .26 * sc), (.22 * sc, .42 * sc, .24 * sc),
         rot=(26, 0, -side_s * 10), chamfer=.06 * sc, taper=(.84, .82))
    slab(raven, STEEL, (px, py - .04 * sc, pz + .24 * sc), (.20 * sc, .24 * sc, .20 * sc),
         rot=(20, 0, -side_s * 10), chamfer=.05 * sc, level=1)
    for k in (-1, 0, 1):
        slab(raven, DARK, (px + k * .055 * sc, py + .30 * sc, pz + .14 * sc),
             (.065 * sc, .32 * sc, .035 * sc), rot=(-28, 0, k * 14 - side_s * 10),
             chamfer=.01 * sc, level=1)

    # Raven head, sharp hooked steel beak & glowing cyan tactical eye
    hx = px - side_s * .02 * sc
    hy = py - .14 * sc
    hz = pz + .42 * sc
    slab(raven, DARK, (hx, hy, hz), (.16 * sc, .20 * sc, .16 * sc),
         rot=(0, 0, -side_s * 14), chamfer=.045 * sc)
    slab(raven, STEEL, (hx - side_s * .03 * sc, hy - .16 * sc, hz - .03 * sc),
         (.065 * sc, .18 * sc, .075 * sc), rot=(20, 0, -side_s * 14),
         chamfer=.015 * sc, taper=(.35, .50))
    for se in (-1, 1):
        orb(raven, LAMP, (hx + se * .072 * sc, hy - .04 * sc, hz + .02 * sc), .028 * sc, 6)

    # Articulated Spread Mechanical Wings (left & right wing sub-parts for crisp flapping)
    r_wings = []
    for sw, wtag in ((-1, 'L'), (1, 'R')):
        wpiv = (px + sw * .10 * sc, py + .02 * sc, pz + .32 * sc)
        w = m.part(f'{name}Wing{wtag}', raven, wpiv)
        w.rod(STEEL, (wpiv[0], wpiv[1] - .04 * sc, wpiv[2]),
              (wpiv[0], wpiv[1] + .04 * sc, wpiv[2]), .042 * sc, 6, .042 * sc, level=1)
        f_specs = [
            (.78 * sc, .11 * sc,  32.0, .06 * sc),
            (.68 * sc, .10 * sc,  22.0, .01 * sc),
            (.56 * sc, .09 * sc,  10.0, -.04 * sc),
            (.42 * sc, .08 * sc,  -4.0, -.08 * sc),
        ]
        for f_len, f_w, ang_deg, dz_o in f_specs:
            ar = ang_deg * pi / 180.0
            e_dir = Vector((sw * cos(ar), .18, sin(ar))).normalized()
            e_y = Vector((0.0, 1.0, 0.0))
            e_up = e_dir.cross(e_y).normalized()
            if e_up.z < 0:
                e_up = -e_up
            p_r = Vector((wpiv[0], wpiv[1], wpiv[2] + dz_o))
            oriented_prism(w, DARK, p_r + e_dir * (f_len * .50), e_up, e_y, e_dir,
                           [(-f_len * .50, f_w, .030 * sc), (f_len * .50, f_w * .32, .014 * sc)],
                           chamfer_ratio=.14)
            oriented_prism(w, STEEL, p_r + e_dir * (f_len * .22), e_up, e_y, e_dir,
                           [(-f_len * .20, f_w * .90, .036 * sc), (f_len * .20, f_w * .72, .028 * sc)],
                           chamfer_ratio=.10, level=1)
        r_wings.append((w, sw))

    return raven, r_wings


# ---------------------------------------------------------------------------
# 1. Odin Titan Heroic Athletic A-Stance Legs & Full Transform Crouch Rig
# ---------------------------------------------------------------------------

def build_odin_legs(m, pelvis):
    """Build heroic A-stance Norse Titan legs with synchronized fold & deploy crouch."""
    slab(pelvis, DARK, (0.0, 0.0, 2.30), (.94, .68, .44), chamfer=.10)
    slab(pelvis, BONE, (0.0, -.28, 2.26), (.42, .34, .56), chamfer=.09, taper=(.74, .80))
    slab(pelvis, TEAM, (0.0, -.40, 2.36), (.28, .16, .18), chamfer=.04, level=1)
    slab(pelvis, STEEL, (0.0, -.40, 2.12), (.24, .14, .22), chamfer=.03, level=1)

    for s in (-1, 1):
        slab(pelvis, BONE, (s * .60, -.04, 2.18), (.28, .70, .68),
             rot=(0, -s * 18, 0), chamfer=.09, taper=(.86, .90))
        slab(pelvis, TEAM, (s * .66, -.04, 2.40), (.16, .58, .16),
             rot=(0, -s * 18, 0), chamfer=.03, level=1)
        slab(pelvis, DARK, (s * .64, -.04, 1.94), (.18, .54, .20),
             rot=(0, -s * 18, 0), chamfer=.03, level=1)

    for s, label, phase in ((-1, 'L', 0.0), (1, 'R', .5)):
        hx, kx, fx = s * .48, s * .56, s * .63

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.20))
        hip.rod(DARK, (hx, 0.0, 2.20), (kx, -.04, 1.24), .22, 10, .20)
        p_th = Vector(((hx + kx) * .5, -.02, 1.72))
        slab(hip, BONE, (p_th.x + s * .02, -.05, 1.74), (.52, .58, .92),
             rot=(2, -s * 5, 0), chamfer=.12, taper=(.86, .88))
        slab(hip, STEEL, (p_th.x + s * .24, -.02, 1.72), (.14, .38, .56),
             rot=(2, -s * 5, 0), chamfer=.04, level=1)

        knee = m.part('Knee' + label, hip, (kx, -.04, 1.24))
        knee.rod(DARK, (kx - .22, -.02, 1.24), (kx + .22, -.02, 1.24), .21, 10, .21)
        slab(knee, BONE, (kx, -.30, 1.26), (.40, .26, .48), chamfer=.08, taper=(.80, .86))
        slab(knee, TEAM, (kx, -.35, 1.38), (.28, .14, .18), chamfer=.03, level=1)

        knee.rod(DARK, (kx, 0.0, 1.20), (fx, .02, .24), .21, 10, .19)
        p_sh = Vector(((kx + fx) * .5, -.01, .72))
        slab(knee, BONE, (p_sh.x + s * .02, -.02, .72), (.52, .58, .92),
             rot=(-2, -s * 4, 0), chamfer=.12, taper=(.84, .88))
        slab(knee, TEAM, (p_sh.x + s * .22, .08, .66), (.16, .38, .56), chamfer=.04, level=1)
        slab(knee, DARK, (p_sh.x, -.28, .80), (.24, .10, .24), chamfer=.03, level=1)
        slab(knee, BONE, (fx, -.02, .34), (.54, .56, .24), chamfer=.07, taper=(1.08, 1.06), level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .24))
        f_yaw = -s * 10.0
        slab(foot, BONE, (fx, -.06, .18), (.52, .64, .24), rot=(0, 0, f_yaw), chamfer=.07)
        slab(foot, DARK, (fx, .20, .10), (.44, .36, .20), rot=(0, 0, f_yaw), chamfer=.04)
        for tx_o, ty_l, tw in ((0.0, -.46, .20), (-.20, -.38, .15), (.20, -.38, .15)):
            slab(foot, DARK, (fx + tx_o, ty_l, .09), (tw, .40, .18),
                 rot=(0, 0, f_yaw), chamfer=.04)
            slab(foot, STEEL if tx_o == 0.0 else BONE, (fx + tx_o, ty_l + .04, .15),
                 (tw * .84, .28, .09), rot=(0, 0, f_yaw), chamfer=.02, level=1)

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
# 2. Odin Upper Body: Horned Bearded Head, Cape, Twin Ravens, Gungnir & Twin Gun
# ---------------------------------------------------------------------------

def build_odin_upper_body(m, pelvis):
    """Build Torso, Horned Norse Head, Split Cape, 2 Shoulder Ravens, Gungnir & Left Autocannon."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.48))

    # 1. Broad Norse Tactical Chest, Circular Cyan Reactor Core & Backpack
    slab(torso, DARK, (0.0, 0.0, 2.74), (.74, .58, .56), chamfer=.08)
    for k in range(3):
        slab(torso, STEEL, (0.0, -.26, 2.56 + k * .14), (.44 + k * .08, .16, .10),
             chamfer=.03, level=1)
    slab(torso, DARK, (0.0, .02, 3.38), (1.32, .88, .86), chamfer=.16)
    slab(torso, BONE, (0.0, -.04, 3.42), (1.46, .92, .88), chamfer=.18, taper=(1.14, .92))
    slab(torso, TEAM, (0.0, -.02, 3.80), (1.28, .78, .22), chamfer=.10, level=1)
    for s in (-1, 1):
        slab(torso, BONE, (s * .44, -.38, 3.46), (.54, .26, .48),
             rot=(-8, -s * 12, -s * 14), chamfer=.08)
        slab(torso, LAMP, (s * .48, -.48, 3.36), (.22, .05, .06),
             rot=(-8, -s * 12, -s * 14), level=0)
        slab(torso, BONE, (s * .36, -.06, 3.92), (.26, .52, .22),
             rot=(0, -s * 18, 0), chamfer=.05, level=1)

    torso.rod(DARK, (0.0, -.42, 3.38), (0.0, -.54, 3.38), .27, 14, .25)
    torso.rod(STEEL, (0.0, -.48, 3.38), (0.0, -.56, 3.38), .23, 14, .21, level=1)
    orb(torso, LAMP, (0.0, -.55, 3.38), .19, 12)

    slab(torso, BONE, (0.0, .64, 3.42), (1.02, .52, .96), chamfer=.12, taper=(.88, .92))
    slab(torso, TEAM, (0.0, .88, 3.60), (.46, .12, .42), chamfer=.04, level=1)
    for s in (-1, 1):
        torso.rod(DARK, (s * .30, .68, 3.04), (s * .34, .88, 2.74), .20, 10, .15)
        torso.rod(LAMP, (s * .33, .86, 2.78), (s * .35, .90, 2.70), .11, 8, .08, level=0)

    # 2. Flowing Split Norse Tactical Cape (White Exterior, Royal Blue Interior & Trim)
    for s, tag in ((-1, 'L'), (1, 'R')):
        cape = m.part('Cape' + tag, torso, (s * .64, .56, 3.66))
        slab(cape, BONE, (s * .84, .88, 2.34), (.76, .12, 2.66),
             rot=(12, -s * 14, -s * 16), chamfer=.08, taper=(1.28, .88))
        slab(cape, TEAM, (s * .81, .81, 2.34), (.72, .08, 2.58),
             rot=(12, -s * 14, -s * 16), chamfer=.06, taper=(1.26, .88), level=1)
        slab(cape, TEAM, (s * 1.06, 1.14, 1.10), (.92, .14, .24),
             rot=(12, -s * 14, -s * 16), chamfer=.04, level=1)
        waves(cape, 'idle_loop', 'rx', 2.5)
        waves(cape, 'move_loop', 'rx', 8.0, cycles=2)
        cape.motion('skill_2', 'rx', [(0.00, 0.0), (.20, 16.0), (.80, 14.0), (1.00, 0.0)])
        cape.motion('fold', 'rx', [(0.00, 0.0), (.75, -18.0), (1.00, -18.0)])
        cape.motion('deploy', 'rx', [(0.00, -18.0), (.75, 0.0), (1.00, 0.0)])

    cape_mid = m.part('CapeMid', torso, (0.0, .62, 3.00))
    slab(cape_mid, BONE, (0.0, .86, 2.10), (.94, .12, 1.92),
         rot=(14, 0, 0), chamfer=.08, taper=(1.24, .90))
    slab(cape_mid, TEAM, (0.0, .80, 2.10), (.88, .08, 1.86),
         rot=(14, 0, 0), chamfer=.06, taper=(1.22, .90), level=1)
    waves(cape_mid, 'move_loop', 'rx', 7.0, cycles=2)

    # 3. Odin Horned Norse Helmet with Sculpted Armored Beard & Glowing Cyan Visor
    head = m.part('Head', torso, (0.0, 0.0, 3.90))
    head.rod(DARK, (0.0, 0.0, 3.80), (0.0, 0.0, 4.04), .19, 10, .17)
    slab(head, BONE, (0.0, .02, 4.32), (.42, .48, .44), chamfer=.12, taper=(.84, .84))
    slab(head, TEAM, (0.0, -.22, 4.44), (.14, .12, .20), chamfer=.03, taper=(.50, .70))
    slab(head, DARK, (0.0, -.16, 4.24), (.32, .22, .24), chamfer=.06)
    slab(head, LAMP, (0.0, -.26, 4.28), (.26, .05, .075), chamfer=.02)
    slab(head, BONE, (0.0, -.24, 4.06), (.22, .16, .24), rot=(12, 0, 0),
         chamfer=.04, taper=(.55, .75))
    for s in (-1, 1):
        slab(head, SILVER, (s * .11, -.21, 4.10), (.10, .14, .20),
             rot=(10, -s * 16, -s * 10), chamfer=.03, level=1)
        slab(head, BONE, (s * .28, -.02, 4.52), (.10, .11, .34),
             rot=(-10, -s * 34, 0), chamfer=.03, taper=(.55, .60))
        slab(head, SILVER, (s * .40, -.06, 4.78), (.07, .08, .28),
             rot=(-14, -s * 14, 0), chamfer=.02, taper=(.30, .40))
    waves(head, 'idle_loop', 'rz', 6.0)
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])

    # 4. TWIN MECHANICAL SHOULDER RAVENS (Perch bar bolted to 'torso' -> ravens fly off cleanly!)
    for s, tag in ((-1, 'R'), (1, 'L')):
        rx, ry, rz = s * 1.10, .28, 4.26
        torso.rod(DARK, (s * .74, .42, 3.84), (rx, ry, rz), .085, 8, .065)
        raven, r_wings = build_mechanical_raven(m, torso, 'Raven' + tag, rx, ry, rz, side_s=s, sc=1.0)
        m.part('RavenSpawn' + tag, raven, (rx, ry - .16, rz + .45))

        waves(raven, 'idle_loop', 'z', .015)
        waves(raven, 'move_loop', 'z', .030, cycles=2)
        raven.motion('skill_2', 'z', [(0.00, 0.0), (.18, .68), (.50, .82), (.82, .64), (1.00, 0.0)])
        raven.motion('skill_2', 'y', [(0.00, 0.0), (.22, -.38), (.78, -.34), (1.00, 0.0)])
        raven.motion('fold', 'z', [(0.00, 0.0), (.78, -.28), (1.00, -.28)])
        raven.motion('deploy', 'z', [(0.00, -.28), (.78, .04), (1.00, 0.0)])

        for rw, sw in r_wings:
            waves(rw, 'idle_loop', 'ry', -sw * 6.0)
            rw.motion('skill_2', 'ry', [
                (0.00, 0.0), (.12, -sw * 34.0), (.26, sw * 24.0), (.42, -sw * 34.0),
                (.58, sw * 24.0), (.74, -sw * 30.0), (.88, sw * 14.0), (1.00, 0.0),
            ])
            rw.motion('fold', 'ry', [(0.00, 0.0), (.78, sw * 48.0), (1.00, sw * 48.0)])
            rw.motion('deploy', 'ry', [(0.00, sw * 48.0), (.78, -sw * 10.0), (1.00, 0.0)])

    # 5. RIGHT ARM (-X = character's right) + GUNGNIR PLASMA LANCE ('GungnirPivot')
    sh_r = (-.98, 0.0, 3.66)
    arm_r = m.part('ArmR', torso, sh_r)
    slab(arm_r, BONE, (-1.14, 0.0, 3.78), (.76, .82, .48), rot=(0, 18, 0), chamfer=.12, taper=(.88, .90))
    slab(arm_r, TEAM, (-1.30, 0.0, 3.58), (.56, .78, .22), rot=(0, 26, 0), chamfer=.06)
    arm_r.rod(STEEL, (-1.00, -.38, 3.58), (-1.00, -.49, 3.58), .18, 12, .16)
    arm_r.rod(DARK, (-1.00, -.40, 3.58), (-1.00, -.51, 3.58), .11, 10, .10, level=1)

    arm_r.rod(DARK, (-1.08, 0.0, 3.56), (-1.26, -.08, 2.96), .17, 10, .16)
    slab(arm_r, BONE, (-1.18, -.04, 3.26), (.36, .40, .56), rot=(-8, 14, 0), chamfer=.07)
    arm_r.rod(DARK, (-1.26, -.08, 2.96), (-1.40, -.36, 2.54), .16, 10, .14)
    slab(arm_r, BONE, (-1.33, -.22, 2.74), (.36, .38, .52), rot=(-32, 16, 0), chamfer=.07)
    orb(arm_r, DARK, (-1.42, -.40, 2.52), .14, 8)

    sx, sy, sz_grip = -1.48, -.44, 2.52
    gungnir = m.part('GungnirPivot', arm_r, (sx, sy, sz_grip))

    gungnir.rod(DARK, (sx, sy, .36), (sx, sy, 3.16), .058, 10, .058)
    for k in range(4):
        gungnir.rod(LAMP, (sx, sy, 1.56 + k * .08), (sx, sy, 1.60 + k * .08), .066, 8, .066, level=0)
    gungnir.rod(STEEL, (sx, sy, .28), (sx, sy, .44), .095, 8, .072)
    gungnir.rod(ACCENT, (sx, sy, .08), (sx, sy, .32), .020, 8, .080)
    gungnir.rod(STEEL, (sx, sy, 2.16), (sx - .20, sy - .08, 2.34), .040, 6, .036)
    gungnir.rod(STEEL, (sx - .20, sy - .08, 2.34), (sx - .20, sy - .08, 2.76), .040, 6, .036)
    gungnir.rod(STEEL, (sx - .20, sy - .08, 2.76), (sx, sy, 2.94), .040, 6, .036)
    gungnir.rod(STEEL, (sx, sy, 2.88), (sx, sy, 3.22), .12, 10, .15)
    gungnir.rod(LAMP, (sx, sy - .09, 3.04), (sx, sy - .15, 3.04), .056, 8, .056, level=1)
    for s_c in (-1, 1):
        gungnir.rod(STEEL, (sx, sy, 2.96), (sx + s_c * .24, sy, 3.12), .046, 8, .038)
        orb(gungnir, LAMP, (sx + s_c * .27, sy, 3.14), .052, 8, level=1)
        slab(gungnir, STEEL, (sx + s_c * .16, sy, 3.44), (.12, .10, .48),
             rot=(0, s_c * 14, 0), chamfer=.03, taper=(.40, .60))

    slab(gungnir, STEEL, (sx, sy, 3.52), (.14, .11, .68), chamfer=.03, taper=(.50, .60))
    slab(gungnir, ACCENT, (sx, sy, 3.94), (.32, .085, 1.38), chamfer=.06, taper=(.14, .45))
    slab(gungnir, LAMP, (sx, sy, 3.88), (.12, .10, 1.18), chamfer=.03, taper=(.18, .50))

    m.part('GungnirOrigin', gungnir, (sx, sy, 4.68))

    # 6. LEFT ARM (+X = character's left) + 100% STRAIGHT TWIN-BARREL AUTOCANNON!
    sh_l = (.98, 0.0, 3.66)
    arm_l = m.part('ArmL', torso, sh_l)
    slab(arm_l, BONE, (1.14, 0.0, 3.78), (.76, .82, .48), rot=(0, -18, 0), chamfer=.12, taper=(.88, .90))
    slab(arm_l, TEAM, (1.30, 0.0, 3.58), (.56, .78, .22), rot=(0, -26, 0), chamfer=.06)
    arm_l.rod(STEEL, (1.00, -.38, 3.58), (1.00, -.49, 3.58), .18, 12, .16)
    arm_l.rod(DARK, (1.00, -.40, 3.58), (1.00, -.51, 3.58), .11, 10, .10, level=1)

    arm_l.rod(DARK, (1.08, 0.0, 3.56), (1.24, -.06, 2.96), .17, 10, .16)
    slab(arm_l, BONE, (1.18, -.03, 3.26), (.36, .40, .56), rot=(-8, -14, 0), chamfer=.07)
    arm_l.rod(DARK, (1.24, -.06, 2.96), (1.30, -.26, 2.46), .16, 10, .14)
    slab(arm_l, BONE, (1.27, -.16, 2.70), (.36, .38, .52), rot=(-18, -10, 0), chamfer=.07)
    orb(arm_l, DARK, (1.30, -.28, 2.40), .14, 8)

    # Collinear Local Frame for Twin Autocannon: e_gun tilted -18° forward from -Z!
    # Both receiver (rot=(-18, 0, 0)) AND twin barrels (e_gun) share the EXACT same axis!
    gun_tilt = 18.0
    gt_rad = gun_tilt * pi / 180.0
    e_gun = Vector((0.0, -sin(gt_rad), -cos(gt_rad))).normalized()   # Barrel forward vector
    e_top = Vector((0.0, -cos(gt_rad),  sin(gt_rad))).normalized()   # Perpendicular "top" of gun
    e_side = Vector((1.0, 0.0, 0.0))                                 # Outward +X vector

    p_rec = Vector((1.56, -.20, 2.68))
    # Armored gun receiver housing, cooling shroud, ammo drum & cyan targeting optic (100% collinear!)
    oriented_prism(arm_l, DARK, p_rec, e_side, e_top, e_gun,
                   [(-.44, .34, .44), (.44, .32, .42)], chamfer_ratio=.14)
    oriented_prism(arm_l, STEEL, p_rec + e_side * .04 + e_gun * .04, e_side, e_top, e_gun,
                   [(-.34, .34, .34), (.34, .32, .32)], chamfer_ratio=.12, level=1)
    # Glowing cyan optic block on upper-outer receiver face
    oriented_prism(arm_l, LAMP, p_rec + e_side * .15 + e_top * .14 - e_gun * .08, e_side, e_top, e_gun,
                   [(-.10, .07, .08), (.10, .07, .08)], chamfer_ratio=.08, level=1)
    # Side ammo magazine box mounted cleanly on rear-bottom of receiver
    oriented_prism(arm_l, DARK, p_rec + e_side * .12 - e_top * .24 - e_gun * .06, e_side, e_top, e_gun,
                   [(-.16, .20, .22), (.16, .20, .22)], chamfer_ratio=.10, level=1)

    # Recoiling Twin Parallel Barrels ('CannonSlideL' aligned 100% with e_gun!)
    c_slide = m.part('CannonSlideL', arm_l, tuple(p_rec))
    for off_t in (-.10, .10):
        p0 = p_rec + e_top * off_t + e_gun * .36
        p1 = p0 + e_gun * .96
        c_slide.rod(DARK, tuple(p0), tuple(p1), .060, 10, .054)
        c_slide.rod(STEEL, tuple(p1 - e_gun * .18), tuple(p1 + e_gun * .04), .072, 10, .066, level=1)
        c_slide.rod(LAMP, tuple(p1 + e_gun * .02), tuple(p1 + e_gun * .06), .034, 8, .026, level=0)

    p_muz = p_rec + e_gun * 1.38
    m.part('GroundMuzzle', c_slide, tuple(p_muz))
    m.part('AirMuzzle', c_slide, tuple(p_muz))

    # --- Combat, Stride, Skill & Full Commander Transform Arm Animations ---
    waves(arm_r, 'idle_loop', 'rx', 2.5)
    waves(arm_l, 'idle_loop', 'rx', -2.5)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 14), (.50, 0), (.75, -14), (1, 0)])
    gungnir.motion('move_loop', 'rx', [(0, 8), (.25, -4), (.50, 8), (.75, 20), (1, 8)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -14), (.50, 0), (.75, 14), (1, 0)])

    # Axial recoil along -e_gun (dy = +sin(18°)*0.16, dz = +cos(18°)*0.16)
    rec_y = sin(gt_rad) * .16
    rec_z = cos(gt_rad) * .16

    # BASIC GROUND ATTACK: Left Arm raises Twin Autocannon straight forward (-72°) & fires 2 bursts!
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.16, -72.0), (.74, -72.0), (1.00, 0.0)])
    c_slide.motion('fire_ground', 'y', [
        (0.00, 0.0), (.18, 0.0), (.26, rec_y), (.40, rec_y * .1),
        (.52, 0.0), (.60, rec_y), (.74, rec_y * .1), (1.00, 0.0),
    ])
    c_slide.motion('fire_ground', 'z', [
        (0.00, 0.0), (.18, 0.0), (.26, rec_z), (.40, rec_z * .1),
        (.52, 0.0), (.60, rec_z), (.74, rec_z * .1), (1.00, 0.0),
    ])
    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.18, -22.0), (.74, -20.0), (1.00, 0.0)])
    gungnir.motion('fire_ground', 'rx', [(0.00, 0.0), (.18, 58.0), (.74, 54.0), (1.00, 0.0)])

    # BASIC AIR ATTACK: Left Arm elevates Twin Autocannon skyward (-112° = +40° up) & fires bursts!
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.16, -112.0), (.74, -112.0), (1.00, 0.0)])
    c_slide.motion('fire_air', 'y', [
        (0.00, 0.0), (.18, 0.0), (.26, rec_y), (.40, rec_y * .1),
        (.52, 0.0), (.60, rec_y), (.74, rec_y * .1), (1.00, 0.0),
    ])
    c_slide.motion('fire_air', 'z', [
        (0.00, 0.0), (.18, 0.0), (.26, rec_z), (.40, rec_z * .1),
        (.52, 0.0), (.60, rec_z), (.74, rec_z * .1), (1.00, 0.0),
    ])
    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.18, -30.0), (.74, -28.0), (1.00, 0.0)])
    gungnir.motion('fire_air', 'rx', [(0.00, 0.0), (.18, 44.0), (.74, 42.0), (1.00, 0.0)])

    # SKILL 1 — GUNGNIR PIERCER (odin_gungnir_piercer): Raise Gungnir & thrust TIP straight -Y (+86°)!
    arm_r.motion('skill_1', 'rx', [(0.00, 0.0), (.26, -52.0), (.40, -50.0), (.56, -32.0), (.80, -30.0), (1.00, 0.0)])
    gungnir.motion('skill_1', 'rx', [(0.00, 0.0), (.26, 50.0), (.40, 50.0), (.56, 118.0), (.78, 116.0), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.26, -42.0), (.72, -38.0), (1.00, 0.0)])

    # SKILL 2 — TWIN RAVEN SWARM (odin_twin_raven_swarm): Command pose as both ravens launch!
    arm_r.motion('skill_2', 'ry', [(0.00, 0.0), (.20, 22.0), (.80, 20.0), (1.00, 0.0)])
    gungnir.motion('skill_2', 'rx', [(0.00, 0.0), (.20, 24.0), (.80, 22.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.20, -64.0), (.80, -60.0), (1.00, 0.0)])

    # FULL TRANSFORM: 'fold' (Titan -> Commander compact fortress lock) & 'deploy'
    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -8.0), (.78, -22.0), (1.00, -22.0)])
    gungnir.motion('fold', 'rx', [(0.00, 0.0), (.22, 8.0), (.78, 22.0), (1.00, 22.0)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -12.0), (.78, -42.0), (1.00, -42.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -22.0), (.24, -20.0), (.78, -4.0), (1.00, 0.0)])
    gungnir.motion('deploy', 'rx', [(0.00, 22.0), (.24, 20.0), (.78, 4.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -42.0), (.24, -38.0), (.78, -6.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Odin Titan Assembly
# ---------------------------------------------------------------------------

def build_odin_titan(lod):
    m = Model('OdinTitan', 63, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.30))

    build_odin_legs(m, pelvis)
    build_odin_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .032)
    waves(pelvis, 'move_loop', 'z', .058, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.28, .08), (.58, -.06), (1.00, 0.0)])
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.20, -.06), (.80, -.06), (1.00, 0.0)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.18), (.72, -1.08), (1.00, -1.08)])
    pelvis.motion('deploy', 'z', [(0.00, -1.08), (.22, -1.02), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='odin',
        build_fn=build_odin_titan,
        theme=ODIN_THEME,
        accent_cfg=ODIN_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.2,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )