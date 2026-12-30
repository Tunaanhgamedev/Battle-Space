"""Standalone Economy Building: Mineral Extractor (Nhà Máy Đào Khoáng Sản).
Strictly aligned to 'nhà máy đào khoáng sản 3d.png' & 'nhà máy đào khoáng sản.png'.
Realistic Heavy Rotary-Percussive Drilling Rig:
  - True Hollow Circular Central Borehole Pit (r = 0.98m) inside the octagonal bunker base
    so the giant auger drill visibly plunges deep into the glowing mineral vein!
  - True 3D Helical Auger Drill Bit ('DrillCarriage' -> 'DrillSpin') with 3.5-turn raised
    spiral flutes and glowing cyan plasma cutting edges spinning clockwise (-rz) to auger
    downward realistically while 'DrillCarriage' applies percussive rock-breaking thrusts!
  - Upper exposed glowing cyan helical 'PlasmaCoil' inside the derrick frame, twin left-side
    cylindrical slurry silos with valve & pipes, right-side sloped ore conveyor ('ConveyorOre'),
    and top rotating 'RadarDish' + twin antennas.
  - Animation clips (Strictly State-Driven):
      * 'idle_loop' : drill raised & stopped, bore plasma hidden, passive radar scan only.
      * 'deploy'    : spin-up & plunge drill -0.68m into borehole, ignite bore plasma arcs.
      * 'mine_loop' : high-speed continuous auger spin + percussive thrust + crackling bore arcs
                      + ore chunks gliding down the right-side conveyor chute.
      * 'fold'      : spin-down & retract drill cleanly back up out of borehole.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres.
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

# Heavy Industrial Mining Rig palette: ceramic white, cobalt blue, gunmetal & cyan plasma
EXTRACTOR_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .56, .66),
    'bone': (.86, .90, .94),
    'team': (.05, .30, .86),
    'lamp': (.12, .96, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for borehole energy swirl & cutting glow
DRILL_PLASMA = {
    'name': 'BS_DrillPlasma',
    'color': (.18, .95, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .46,
    'emission': 3.5,
}
REF_IMAGE = 'nhà máy đào khoáng sản 3d.png'

# Dedicated high-speed realistic drilling loop
EXTRA_CLIPS = {
    'mine_loop': (236, 36),
}


# ---------------------------------------------------------------------------
# Reusable Jagged Lightning Helper
# ---------------------------------------------------------------------------

def build_jagged_bolt(part, pts, r_core=.024, level=2):
    """Connect 3D points into a jagged high-voltage plasma cutting arc."""
    for p0, p1 in zip(pts, pts[1:]):
        part.rod(LAMP, p0, p1, r_core, 6, r_core * .88, level=level)


# ---------------------------------------------------------------------------
# 1. Hollow-Center Octagonal Bunker Base, 4 Hydraulic Legs, Silos & Ore Chute
# ---------------------------------------------------------------------------

def build_hollow_extractor_base(m, base):
    """Build octagonal bunker with a TRUE open circular central borehole pit (r = 0.98m)."""
    # 1. Hollow Octagonal Bunker Ring (8 thick perimeter wall blocks surrounding open pit!)
    # Inner borehole opening radius = 0.98m; outer base footprint radius = 2.28m; height = 1.12m.
    base.rod(INK, (0.0, 0.0, .00), (0.0, 0.0, .16), 1.06, 16, 1.06)  # Dark pit floor liner

    for k in range(8):
        ang = (k + .5) * (pi / 4)  # 22.5°, 67.5°, ..., 337.5° -> flat cardinal & diagonal segments
        nx, ny = sin(ang), -cos(ang)
        rot_z = ang * 180.0 / pi
        rad = Vector((nx, ny, 0.0))
        e_right = Vector((cos(ang), sin(ang), 0.0))
        e_up = Vector((-nx * sin(.24), -ny * sin(.24), cos(.24))).normalized()
        e_out = e_right.cross(e_up).normalized()

        # Thick dark foundation ring segment + beveled ceramic-white upper bunker wall block
        p_mid = rad * 1.56
        slab(base, DARK, (p_mid.x, p_mid.y, .12), (1.42, 1.18, .24), rot=(0, 0, rot_z), chamfer=.04)
        slab(base, BONE, (rad.x * 1.54, rad.y * 1.54, .64), (1.36, 1.12, .86),
             rot=(0, 0, rot_z), chamfer=.08, taper=(.88, .86))
        # Outer sloped armor face with industrial lower hazard stripe
        oriented_prism(base, BONE, Vector((nx * 1.98, ny * 1.98, .60)), e_right, e_out, e_up,
                       [(-.42, 1.24, .18), (.42, 1.00, .16)], chamfer_ratio=.10, level=1)
        oriented_prism(base, DARK, Vector((nx * 2.08, ny * 2.08, .32)), e_right, e_out, e_up,
                       [(-.05, .96, .04), (.05, .94, .04)], chamfer_ratio=.04, level=0)

    # Inner Circular Dark-Steel Borehole Pit Rim Collar (16 segments framing the open pit!)
    n_rim = 16
    r_pit = 1.02
    seg_w = 2.0 * r_pit * sin(pi / n_rim) * 1.08
    for k in range(n_rim):
        ang = k * (2 * pi / n_rim)
        px, py = r_pit * cos(ang), r_pit * sin(ang)
        slab(base, DARK, (px, py, .60), (seg_w, .14, .98),
             rot=(0, 0, ang * 180 / pi + 90.0))
        slab(base, STEEL, (px * 1.05, py * 1.05, 1.10), (seg_w * 1.05, .20, .09),
             rot=(0, 0, ang * 180 / pi + 90.0), level=1)

    # 2. Eight Radial Cobalt-Blue Corner Ribs & 4 Heavy Hydraulic Outrigger Anchor Legs!
    # Matches Detail Breakdown bottom right & all 3 views!
    for k in range(8):
        ang = k * (pi / 4)
        nx, ny = sin(ang), -cos(ang)
        rad = Vector((nx, ny, 0.0))
        e_right = Vector((cos(ang), sin(ang), 0.0))
        e_up = Vector((-nx * sin(.28), -ny * sin(.28), cos(.28))).normalized()
        e_out = e_right.cross(e_up).normalized()
        rot_z = ang * 180.0 / pi

        p_rib = Vector((nx * 1.96, ny * 1.96, .66))
        oriented_prism(base, TEAM, p_rib, e_right, e_out, e_up,
                       [(-.48, .44, .24), (.48, .38, .22)], chamfer_ratio=.10)

        if k in (1, 3, 5, 7):
            # 4 Heavy Diagonal Hydraulic Outrigger Legs (45°, 135°, 225°, 315°; Detail bottom right!)
            p_top = rad * 1.96 + Vector((0.0, 0.0, .92))
            p_mid = rad * 2.34 + Vector((0.0, 0.0, .52))
            p_foot = rad * 2.62 + Vector((0.0, 0.0, .18))
            base.rod(DARK, tuple(p_top), tuple(p_mid), .115, 10, .105)
            base.rod(SILVER, tuple(p_mid), tuple(p_foot), .080, 10, .074)
            # Lower diagonal reinforcement clevis bar underneath hydraulic cylinder
            base.rod(STEEL, tuple(rad * 2.02 + Vector((0, 0, .28))), tuple(p_foot),
                     .050, 6, .046, level=1)
            fp = rad * 2.68
            slab(base, DARK, (fp.x, fp.y, .08), (.54, .58, .16), rot=(0, 0, rot_z), chamfer=.05)
            slab(base, BONE, (fp.x, fp.y, .16), (.40, .44, .06), rot=(0, 0, rot_z), chamfer=.02, level=1)
        elif k == 0:
            # Front (-Y) Armored Maintenance Door with Cyan Lintel Light (Front & Hero Views!)
            slab(base, DARK, (0.0, -2.06, .46), (.56, .24, .74), chamfer=.03)
            slab(base, STEEL, (0.0, -2.16, .44), (.38, .06, .58), chamfer=.015, level=1)
            slab(base, LAMP, (0.0, -2.18, .76), (.28, .03, .065), level=0)
        elif k == 2:
            # Right-Side (+X) Recessed Vertical Maintenance Ladder (Side & Hero Views!)
            slab(base, DARK, (2.06, 0.0, .50), (.22, .44, .82), chamfer=.02, level=1)
            for dy_r in (-.13, .13):
                base.rod(STEEL, (2.16, dy_r, .08), (2.16, dy_r, .92), .024, 6, .024, level=1)
            for r_i in range(6):
                base.box(SILVER, (2.17, 0.0, .18 + r_i * .13), (.03, .26, .026), level=0)
        elif k == 4:
            # Rear (+Y) Curved Industrial Exhaust Pipes & Vents (Back View!)
            base.box(DARK, (0.0, 2.04, .54), (.82, .22, .56), .03, level=1)
            for dx_p in (-.34, .34):
                base.rod(STEEL, (dx_p, 2.14, .16), (dx_p, 2.14, .78), .055, 8, .055, level=1)
        else:
            # Left-Side (-X) Vertical Hydraulic Stabilizer Clamp (Front & Hero Views!)
            p_top = rad * 1.98 + Vector((0.0, 0.0, .92))
            p_foot = rad * 2.38 + Vector((0.0, 0.0, .18))
            base.rod(DARK, tuple(p_top), tuple((p_top + p_foot) * .5), .105, 8, .098)
            base.rod(SILVER, tuple((p_top + p_foot) * .5), tuple(p_foot), .075, 8, .070)
            fp = rad * 2.42
            slab(base, DARK, (fp.x, fp.y, .08), (.46, .50, .16), rot=(0, 0, rot_z), chamfer=.04)
            slab(base, BONE, (fp.x, fp.y, .16), (.34, .38, .06), rot=(0, 0, rot_z), chamfer=.02, level=1)

    # Top Deck Metal Cooling Grating Vents flanking Borehole Rim (Hero View!)
    for sx in (-1.38, 1.38):
        base.box(DARK, (sx, -.36, 1.12), (.42, .48, .05), .015, level=1)
        for j in range(4):
            base.box(STEEL, (sx, -.52 + j * .105, 1.15), (.32, .04, .016), level=0)

    # 3. Left-Flank Twin Cylindrical Mineral Slurry Silos & Pipe Valve (Detail middle right!)
    base.box(DARK, (-2.56, .28, .18), (1.16, 2.04, .36), .08)
    base.box(STEEL, (-2.56, .28, .38), (1.02, 1.88, .08), .04, level=1)
    for sy_t in (-.22, .78):
        tx = -2.56
        base.rod(DARK, (tx, sy_t, .42), (tx, sy_t, .58), .48, 12, .46)
        base.rod(BONE, (tx, sy_t, .56), (tx, sy_t, 1.72), .46, 14, .46)
        base.rod(TEAM, (tx, sy_t, 1.28), (tx, sy_t, 1.44), .485, 14, .485)
        base.rod(BONE, (tx, sy_t, 1.70), (tx, sy_t, 1.88), .46, 14, .34)
        base.rod(TEAM, (tx, sy_t, 1.84), (tx, sy_t, 1.94), .35, 12, .30, level=1)
        base.rod(DARK, (tx, sy_t, 1.92), (tx, sy_t, 2.00), .24, 12, .20, level=1)
        # Side feed pipe connecting each silo into the octagonal bunker wall
        base.rod(STEEL, (tx + .42, sy_t, 1.16), (-1.78, sy_t, 1.16), .085, 8, .085)
        base.rod(STEEL, (-1.78, sy_t, 1.16), (-1.78, sy_t, .88), .085, 8, .085, level=1)
    # Overhead equalizer pipe linking the 2 silos + manual round valve wheel (Hero & Detail!)
    base.rod(STEEL, (-2.56, -.22, 1.96), (-2.56, -.22, 2.16), .075, 8, .075, level=1)
    base.rod(STEEL, (-2.56, .78, 1.96), (-2.56, .78, 2.16), .075, 8, .075, level=1)
    base.rod(STEEL, (-2.56, -.22, 2.16), (-2.56, .78, 2.16), .075, 8, .075, level=1)
    base.rod(DARK, (-1.88, -.74, 1.06), (-1.88, -.74, 1.30), .055, 8, .055, level=1)
    base.rod(STEEL, (-1.88, -.74, 1.28), (-1.88, -.74, 1.33), .16, 10, .16, level=1)

    # 4. Right-Flank Sloped Ore Discharge Conveyor & Telemetry Mast (Front/Back/Hero Views!)
    cx_r, cy_r = 2.28, .28
    base.box(DARK, (cx_r, cy_r, .36), (.98, 1.22, .72), .06)
    base.box(BONE, (cx_r, cy_r, .94), (.94, 1.16, .62), .08)
    base.box(TEAM, (cx_r, cy_r, 1.28), (.52, .62, .12), .03, level=1)
    base.box(LAMP, (cx_r + .38, cy_r, 1.18), (.06, .42, .05), level=1)
    # Sloped outward ore discharge chute ramp facing +X (Front & Hero Views!)
    slab(base, BONE, (cx_r + .68, cy_r, .54), (1.06, .92, .42), rot=(0, 34, 0), chamfer=.06)
    slab(base, DARK, (cx_r + .74, cy_r, .56), (.98, .64, .18), rot=(0, 34, 0), chamfer=.02)
    for k in range(5):
        slab(base, STEEL, (cx_r + .44 + k * .15, cy_r, .76 - k * .10),
             (.07, .54, .04), rot=(0, 34, 0), level=0)
    # Glowing cyan chute exit guide bars
    for dy_e in (-.22, .22):
        slab(base, LAMP, (cx_r + 1.06, cy_r + dy_e, .26), (.16, .06, .03), rot=(0, 34, 0), level=0)
    # Telemetry antenna mast atop right ore conveyor house
    base.rod(DARK, (cx_r - .06, cy_r, 1.32), (cx_r - .06, cy_r, 1.62), .10, 8, .08, level=1)
    build_antenna(m, base, (cx_r - .06, cy_r, 1.60), height=1.18, label='Chute', beacon=True, sway_deg=3.0)

    # Animated Extracted Ore Chunk gliding down right chute ONLY during 'mine_loop'!
    # The exporter writes one translation channel per node. Split the two axes
    # across a carriage and its child so the ore follows the same sloped path.
    slide = m.part('ConveyorSlide', base, (cx_r + .36, cy_r, .86))
    ore = m.part('ConveyorOre', slide, (cx_r + .36, cy_r, .86))
    ore.box(DARK, (cx_r + .36, cy_r, .86), (.22, .26, .18), .03)
    ore.box(LAMP, (cx_r + .36, cy_r, .95), (.12, .14, .03), level=0)
    slide.motion('mine_loop', 'x', [(0.00, 0.0), (.15, .04), (.72, .68), (.88, .68), (1.00, 0.0)])
    ore.motion('mine_loop', 'z', [(0.00, 0.0), (.15, -.03), (.72, -.46), (.88, -.46), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Tall Rear Drill Derrick Tower, Cantilever Crown, Radar & Plasma Spring
# ---------------------------------------------------------------------------

def build_derrick_tower(m, base):
    """Build tall rear vertical derrick mast (y = +1.42, z = 1.0..6.15m) & top crown bridge."""
    ty = 1.42

    # 1. Twin Heavy Vertical Armored Derrick Columns (x = ±0.56, z = 1.04..5.95)
    base.box(TEAM, (0.0, ty, 1.18), (1.46, .74, .34), .06)
    for s in (-1, 1):
        base.box(BONE, (s * .54, ty, 3.50), (.36, .64, 4.62), .06)
        base.box(TEAM, (s * .70, ty, 3.45), (.08, .28, 3.80), .02, level=1)
        # Glowing cyan vertical side indicator slits near top of derrick mast (Side & Hero!)
        for k in range(3):
            base.box(LAMP, (s * .73, ty, 5.26 + k * .13), (.03, .26, .05), level=0)
        # Rear curved industrial power pipes climbing up derrick flanks (Side & Back Views!)
        base.rod(DARK, (s * .68, ty + .36, 1.14), (s * .68, ty + .46, 2.90), .065, 8, .065, level=1)
        base.rod(STEEL, (s * .68, ty + .46, 2.90), (s * .68, ty + .46, 4.65), .058, 8, .058, level=1)
        base.rod(LAMP, (s * .48, ty - .32, 2.60), (s * .48, ty - .32, 4.60), .035, 6, .035, level=1)

    # 2. Open Steel X-Braced Lattice Frame & Central Guide Track inside Derrick (BACK VIEW!)
    base.box(DARK, (0.0, ty + .06, 3.45), (.78, .26, 4.30), .03)
    for k in range(8):
        lz = 1.42 + k * .52
        base.box(STEEL, (0.0, ty + .22, lz), (.76, .08, .07), level=1)
        # Diagonal X-brace crossbars visible from Back View!
        base.rod(SILVER, (-.34, ty + .24, lz), (.34, ty + .24, lz + .48), .028, 6, .028, level=0)
        base.rod(SILVER, ( .34, ty + .24, lz), (-.34, ty + .24, lz + .48), .028, 6, .028, level=0)
    # Central vertical steel guide rails facing forward (-Y) for DrillCarriage
    for sx in (-.34, .34):
        base.box(STEEL, (sx, ty - .32, 3.40), (.12, .12, 4.20), .02, level=1)

    # 3. Upper Cantilevered Derrick Crown Bridge spanning forward over Central Drill Axis (y=0.0!)
    base.box(BONE, (0.0, ty, 5.74), (1.42, .74, .46), .08)
    base.box(BONE, (0.0, .68, 5.44), (1.36, 1.56, .48), .08)
    base.box(TEAM, (0.0, .18, 5.66), (.96, .88, .12), .03, level=1)
    # Central top circular drive motor cap + protective steel roll-cage frame (Hero & Front Views!)
    base.rod(DARK, (0.0, 0.0, 5.56), (0.0, 0.0, 5.74), .48, 12, .42)
    base.rod(TEAM, (0.0, 0.0, 5.68), (0.0, 0.0, 5.78), .38, 12, .34, level=1)
    for sx in (-.48, .48):
        base.rod(STEEL, (sx, -.42, 5.68), (sx, -.30, 6.02), .042, 6, .042, level=1)
        base.rod(STEEL, (sx,  .42, 5.68), (sx,  .30, 6.02), .042, 6, .042, level=1)
        base.rod(STEEL, (sx, -.30, 6.02), (sx,  .30, 6.02), .042, 6, .042, level=1)
    base.rod(STEEL, (-.48, 0.0, 6.02), (.48, 0.0, 6.02), .042, 6, .042, level=1)

    # Twin Heavy Vertical Hydraulic Guide Rods descending from Crown Bridge into Borehole Axis!
    for sx in (-.52, .52):
        base.rod(DARK, (sx, 0.0, 5.26), (sx, 0.0, 3.24), .095, 10, .095)
        base.rod(SILVER, (sx, 0.0, 4.92), (sx, 0.0, 3.60), .068, 8, .068, level=1)

    # 4. Exposed Glowing Cyan Helical Plasma Spring Coil inside Upper Drive Frame!
    # Pulses & compresses slightly with percussive drilling in 'mine_loop'!
    coil = m.part('PlasmaCoil', base, (0.0, 0.0, 4.46))
    coil.rod(DARK, (0.0, 0.0, 3.84), (0.0, 0.0, 5.14), .18, 10, .18)
    n_c = 28
    turns_c = 4.5
    r_c = .24
    for k in range(n_c):
        a0 = k * (2 * pi * turns_c / n_c)
        a1 = (k + 1) * (2 * pi * turns_c / n_c)
        z0 = 3.96 + (k / n_c) * 1.04
        z1 = 3.96 + ((k + 1) / n_c) * 1.04
        coil.rod(LAMP, (r_c * cos(a0), r_c * sin(a0), z0),
                 (r_c * cos(a1), r_c * sin(a1), z1), .036, 6, .036)
    coil.motion('deploy', 'z', [(0.00, 0.0), (.80, -.18), (1.00, -.18)])
    coil.motion('fold', 'z', [(0.00, -.18), (.80, 0.0), (1.00, 0.0)])
    coil.motion('mine_loop', 'z', [
        (0.00, -.18), (.16, -.26), (.34, -.14), (.52, -.28),
        (.70, -.16), (.86, -.25), (1.00, -.18),
    ])

    # 5. Top Rotating Parabolic Radar Dish & Twin Comms Antennas atop Derrick (z = 5.98m)
    rx, ry, rz = .36, ty, 5.96
    base.rod(DARK, (rx, ry, rz - .04), (rx, ry, rz + .12), .14, 10, .12)
    dish = m.part('RadarDish', base, (rx, ry, rz + .10))
    dish.rod(STEEL, (rx, ry, rz + .08), (rx, ry, rz + .30), .045, 8, .038)
    dish.rod(DARK, (rx, ry + .06, rz + .36), (rx, ry - .02, rz + .44), .065, 12, .26)
    dish.rod(BONE, (rx, ry - .02, rz + .44), (rx, ry - .14, rz + .54), .28, 12, .24)
    dish.rod(SILVER, (rx, ry - .02, rz + .44), (rx, ry - .07, rz + .49), .21, 12, .20, level=1)
    dish.rod(LAMP, (rx, ry - .24, rz + .64), (rx, ry - .27, rz + .67), .028, 6, .016, level=0)

    for clip, turns in (('idle_loop', 1), ('deploy', 1), ('mine_loop', 2), ('fold', 1)):
        dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * k / 24) for k in range(25)])

    build_antenna(m, base, (-.36, ty - .06, 5.96), height=1.08, label='0', beacon=True, sway_deg=3.0)
    build_antenna(m, base, (-.16, ty + .08, 5.96), height=.64, label='1', beacon=False, sway_deg=2.5)


# ---------------------------------------------------------------------------
# 3. Reciprocating Drill Carriage, True 3D Helical Plasma Auger & Bore Plasma
# ---------------------------------------------------------------------------

def build_rotary_drill_and_bore_vfx(m, base, lod):
    """Build sliding DrillCarriage -> spinning 3D Helical Auger DrillSpin + Borehole Plasma!"""
    # --- A. Sliding Heavy Drill Carriage ('DrillCarriage', plunges -0.68m into pit!) ---
    carriage = m.part('DrillCarriage', base, (0.0, 0.0, 3.20))

    # Rear sliding rail-clamp bracket linking carriage solidly to the rear derrick track!
    carriage.box(DARK, (0.0, .86, 3.74), (.82, 1.04, .44), .05)
    carriage.box(BONE, (0.0, .62, 3.74), (1.28, .66, .48), .08)

    # Octagonal Ceramic-White Upper Carriage Yoke Ring (z = 3.48..3.98)
    carriage.rod(BONE, (0.0, 0.0, 3.48), (0.0, 0.0, 3.98), .74, 8, .74)
    carriage.rod(DARK, (0.0, 0.0, 3.44), (0.0, 0.0, 3.56), .68, 8, .64, level=1)
    # 4 corner dark hydraulic clamp sleeves wrapping the vertical guide rods
    for sx in (-.52, .52):
        carriage.box(DARK, (sx, 0.0, 3.72), (.26, .34, .62), .04, level=1)

    # Heavy Dark-Steel Rotary Drive Gearbox Housing with 4 Glowing Cyan Slits (z = 2.48..3.50)
    carriage.rod(DARK, (0.0, 0.0, 2.72), (0.0, 0.0, 3.48), .62, 8, .66)
    carriage.rod(STEEL, (0.0, 0.0, 2.46), (0.0, 0.0, 2.78), .48, 12, .60)
    for k in range(4):
        ang = k * (pi / 2)
        rot_z = ang * 180.0 / pi
        nx, ny = sin(ang), -cos(ang)
        slab(carriage, DARK, (nx * .62, ny * .62, 3.08), (.30, .14, .68),
             rot=(0, 0, rot_z), chamfer=.02, level=1)
        slab(carriage, LAMP, (nx * .67, ny * .67, 3.08), (.14, .05, .48),
             rot=(0, 0, rot_z), level=1)

    # --- B. High-Speed Spinning 3D Helical Plasma Auger ('DrillSpin', child of DrillCarriage!) ---
    # Tip starts at z = 0.72m when stowed; plunges to z = 0.04m deep inside pit when drilling!
    drill = m.part('DrillSpin', carriage, (0.0, 0.0, 2.40))

    # Heavy Mechanical Rotary Chuck Collar with 6 Locking Ribs (z = 2.18..2.48)
    drill.rod(DARK, (0.0, 0.0, 2.18), (0.0, 0.0, 2.48), .44, 12, .46)
    for k in range(6):
        ang = k * (2 * pi / 6)
        slab(drill, STEEL, (.45 * cos(ang), .45 * sin(ang), 2.33), (.11, .08, .26),
             rot=(0, 0, ang * 180 / pi + 90.0), chamfer=.015, level=1)

    # Tapered Armored Steel Auger Core Cone (z = 0.72..2.22, sharp hardened point at bottom!)
    drill.rod(STEEL, (0.0, 0.0, 1.38), (0.0, 0.0, 2.22), .30, 14, .42)
    drill.rod(DARK, (0.0, 0.0, .72), (0.0, 0.0, 1.40), .05, 14, .31)
    drill.rod(SILVER, (0.0, 0.0, .68), (0.0, 0.0, .82), .02, 10, .09, level=1)

    # TRUE 3D HELICAL AUGER FLUTES + GLOWING CYAN PLASMA CUTTING EDGE (Detail top right!)
    # 3.5 full right-hand spiral turns from z = 0.78 -> 2.16; spinning -rz augers DOWNWARD!
    n_seg = 28 if lod <= 1 else 18
    turns_h = 3.5
    z_h0, z_h1 = .78, 2.14
    for k in range(n_seg):
        t0 = k / n_seg
        t1 = (k + 1) / n_seg
        a0 = t0 * (2 * pi * turns_h)
        a1 = t1 * (2 * pi * turns_h)
        z0 = z_h0 + t0 * (z_h1 - z_h0)
        z1 = z_h0 + t1 * (z_h1 - z_h0)
        r0 = .12 + t0 * .34   # Tapered outer flight radius (0.12m near tip -> 0.46m at top)
        r1 = .12 + t1 * .34

        p0 = Vector((r0 * cos(a0), r0 * sin(a0), z0))
        p1 = Vector((r1 * cos(a1), r1 * sin(a1), z1))
        # Metallic inner spiral blade body connecting core cone to cutting edge
        drill.rod(SILVER, tuple(p0 * .86 + Vector((0, 0, z0 * .14))),
                  tuple(p1 * .86 + Vector((0, 0, z1 * .14))), .052, 6, .052)
        # Vivid glowing cyan plasma-heated cutting edge along the outer spiral ridge!
        drill.rod(LAMP, tuple(p0), tuple(p1), .030, 6, .030)
        if lod == 0 and k % 2 == 0:
            drill.rod(ACCENT, tuple(p0 * 1.04 - Vector((0, 0, z0 * .04))),
                      tuple(p1 * 1.04 - Vector((0, 0, z1 * .04))), .042, 6, .042, level=0)

    # Godot Reference Markers for Drill Tip & Borehole Impact Sparks/Dust!
    m.part('DrillTip', drill, (0.0, 0.0, .68))
    m.part('BoreImpactPoint', base, (0.0, 0.0, .38))
    m.part('OreChuteExit', base, (3.42, .28, .28))

    # --- C. Realistic Rotary-Percussive Drilling Motion! ---
    # 1. DEPLOY (one-shot): spins up clockwise (-3 turns) while plunging deep (-0.68m) into pit!
    carriage.motion('deploy', 'z', [
        (0.00, 0.0), (.15, -.05), (.55, -.52), (.82, -.68), (1.00, -.68),
    ])
    drill.motion('deploy', 'rz', [
        (0.00, 0.0), (.20, -90.0), (.45, -310.0), (.75, -690.0), (1.00, -1080.0),
    ])

    # 2. MINE_LOOP (continuous): HIGH-SPEED smooth clockwise auger spin (-4 full turns = -1440 deg)
    #    paired with heavy percussive rock-crushing thrusts & slight chip-clearing reciprocation!
    drill.motion('mine_loop', 'rz', [(k / 24, -1440.0 * k / 24) for k in range(25)])
    carriage.motion('mine_loop', 'z', [
        (0.00, -.68), (.12, -.75), (.24, -.64), (.36, -.76),
        (.50, -.56), (.64, -.74), (.78, -.65), (.90, -.75), (1.00, -.68),
    ])

    # 3. FOLD (one-shot): slows rotation & retracts drill bit cleanly up out of the pit!
    carriage.motion('fold', 'z', [
        (0.00, -.68), (.20, -.62), (.68, -.10), (1.00, 0.0),
    ])
    drill.motion('fold', 'rz', [
        (0.00, 0.0), (.35, -320.0), (.72, -520.0), (1.00, -580.0),
    ])

    # --- D. Active Borehole Plasma Swirl & Crackling Rock-Fracture Arcs (Hidden in idle_loop!) ---
    # Built below dark floor at z = -0.30m; surges up +0.62m into open borehole during deploy/mine!
    swirl = m.part('BoreSwirl', base, (0.0, 0.0, -.30))
    swirl.rod(ACCENT, (0.0, 0.0, -.36), (0.0, 0.0, -.08), .86, 16, .68)
    swirl.rod(LAMP, (0.0, 0.0, -.34), (0.0, 0.0, -.24), .48, 12, .22)
    # 2 Jagged Plasma Fracture Arcs whipping around the spinning drill inside the pit!
    build_jagged_bolt(swirl, [
        (-.62, -.16, -.16), (-.26, -.36, -.02), (.16, -.18, .12), (.54, -.24, -.12),
    ], r_core=.022, level=1)
    build_jagged_bolt(swirl, [
        (.58, .18, -.14), (.22, .38, .04), (-.20, .22, .14), (-.56, .20, -.10),
    ], r_core=.022, level=1)

    swirl.motion('deploy', 'z', [(0.00, 0.0), (.30, 0.0), (.75, .64), (1.00, .64)])
    swirl.motion('fold', 'z', [(0.00, .64), (.38, 0.0), (1.00, 0.0)])
    swirl.motion('mine_loop', 'z', [
        (0.00, .64), (.25, .72), (.50, .60), (.75, .70), (1.00, .64),
    ])
    swirl.motion('mine_loop', 'rz', [(k / 24, 720.0 * k / 24) for k in range(25)])


# ---------------------------------------------------------------------------
# Main Mineral Extractor Assembly
# ---------------------------------------------------------------------------

def build_mineral_extractor(lod):
    m = Model('MineralExtractor', 51, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_hollow_extractor_base(m, base)
    build_derrick_tower(m, base)
    build_rotary_drill_and_bore_vfx(m, base, lod)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='mineral_extractor',
        build_fn=build_mineral_extractor,
        theme=EXTRACTOR_THEME,
        accent_cfg=DRILL_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.2,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )
