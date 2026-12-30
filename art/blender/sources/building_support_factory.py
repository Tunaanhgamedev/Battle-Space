"""Standalone Production Building: Support & Construction Robot Factory.
Strictly aligned to 'xưởng chế tạo robot hỗ trợ và xây dựng 3d.png' & '.png'.
High-Durability (10,000 HP) Engineering Hub with Dynamic In-Bay Assembly & 10-Unit Storage:
  - Open-top octagonal armored courtyard with glowing circular assembly turntable ('BuildAnchor')
    and ZERO hardcoded dummy vehicle inside -> Godot 4 instantiates the exact support unit
    being produced (mining robot, mining boat, construction/repair bot, etc.) right on the pad!
  - Dedicated Right-Flank (+X, -Y) Octagonal Drone Launch Pad ('DronePadCenter', 'DroneTakeoffExit')
    for producing, docking, and launching flying support drones cleanly.
  - Wide split sliding front blast doors ('DoorL', 'DoorR') leading down the rollout ramp
    ('SpawnPoint' -> 'DeployExit') for ground/amphibious units and deploying stored units (up to 10).
  - 4 Articulated 3-Segment Robotic Welding Arms ('WeldArmFL/FR/RL/RR') with hidden-at-rest
    plasma arcs ('WeldArcX/Z*') & spark markers ('WeldSparkPoint1..4'), plus sliding overhead
    gantry hoist ('HoistTrolley' -> 'HoistHook').
  - Rear-right panoramic Control Tower topped with Concave 12-Petal Main Radar ('MainRadar' +
    'RadarWave1/2'), secondary 'AuxRadarDish', and twin antennas; left-flank twin silos & supply rack.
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

# Heavy Engineering Support Factory palette: ceramic white, cobalt blue, gunmetal & cyan plasma
SUPPORT_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .56, .66),
    'bone': (.86, .90, .94),
    'team': (.05, .30, .86),
    'lamp': (.10, .96, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for weld arcs, bridge glass, radar waves & pad glow
SUPPORT_PLASMA = {
    'name': 'BS_SupportPlasma',
    'color': (.18, .95, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .48,
    'emission': 3.6,
}
REF_IMAGE = 'xưởng chế tạo robot hỗ trợ và xây dựng 3d.png'

# Dedicated continuous production loop when actively building a support unit
EXTRA_CLIPS = {
    'produce_loop': (236, 48),
}


# ---------------------------------------------------------------------------
# 1. Fortified Octagonal Courtyard, Circular Turntable, Doors & Outriggers
# ---------------------------------------------------------------------------

def build_support_courtyard(m, base):
    """Build fortified octagonal factory walls, circular BuildAnchor pad, blast doors & legs."""
    # 1. Heavy Octagonal Armored Foundation Plinth (7.5m x 7.7m, z = 0.00..0.30m)
    slab(base, DARK, (0.0, .10, .14), (7.50, 7.70, .28), chamfer=.92)
    slab(base, STEEL, (0.0, .10, .28), (7.00, 7.20, .06), chamfer=.84)

    # Interior Assembly Bay Floor + Glowing Circular Construction Turntable (Hero View!)
    base.box(DARK, (0.0, -.05, .30), (4.24, 4.70, .04), .02)
    # Circular cyan-rimmed central assembly pad centered at (0.0, -0.15)
    pcx, pcy = 0.0, -.15
    base.rod(DARK, (pcx, pcy, .30), (pcx, pcy, .35), 1.48, 24, 1.44)
    base.rod(LAMP, (pcx, pcy, .33), (pcx, pcy, .365), 1.38, 24, 1.38)
    base.rod(STEEL, (pcx, pcy, .34), (pcx, pcy, .375), 1.28, 24, 1.26)
    base.rod(ACCENT, (pcx, pcy, .36), (pcx, pcy, .385), .92, 20, .90, level=0)
    base.rod(DARK, (pcx, pcy, .365), (pcx, pcy, .39), .84, 20, .82, level=1)

    # Front & Rear Conveyor Roller Tracks connecting Circular Turntable to Gate & Supply Tunnel
    for ry_t in (-2.20, -1.85, 1.42, 1.76, 2.10):
        base.box(STEEL, (0.0, ry_t, .335), (1.68, .14, .035), level=0)
    for sx in (-1.04, 1.04):
        base.box(LAMP, (sx, -.15, .34), (.045, 4.10, .02), level=1)

    # 2. Left (-X) & Right (+X) Thick Fortified Bunker Side Walls (z = 0.30..2.48m)
    for s in (-1, 1):
        wx = s * 2.74
        base.box(BONE, (wx, .20, 1.34), (1.16, 5.40, 2.08), .12)
        base.box(DARK, (wx, .20, .44), (1.26, 5.52, .28), .06, level=1)
        # Signature Royal-Blue Top Rim Trim & White Outer Cap
        base.box(TEAM, (wx - s * .20, .20, 2.42), (.68, 5.26, .20), .05)
        base.box(BONE, (wx + s * .20, .20, 2.42), (.38, 5.04, .18), .04, level=1)

        # Interior Bay Steel Truss Beams, Tool Wall & Cyan Worklights
        ix = s * 2.14
        base.box(DARK, (ix, .10, 2.18), (.14, 4.56, .22), .02, level=1)
        for k in range(6):
            ry_b = -1.96 + k * .76
            base.rod(STEEL, (ix, ry_b, 2.08), (ix, ry_b + .68, 2.26), .024, 6, .024, level=0)
        base.box(DARK, (ix, -.05, 1.42), (.12, 3.60, .22), .02, level=1)
        base.box(LAMP, (ix - s * .05, -.05, 1.42), (.03, 3.20, .09), level=1)
        # Interior diagnostic console & tool cabinet
        base.box(DARK, (ix - s * .06, -1.30, .86), (.22, .88, .72), .03, level=1)
        base.box(LAMP, (ix - s * .17, -1.30, 1.00), (.02, .52, .22), level=0)

        # Outer Sloped Fortification Buttresses & Compact Maintenance Ladder
        for ry_r in (-1.70, .20, 2.10):
            base.box(TEAM, (wx + s * .56, ry_r, 1.24), (.22, .44, 1.84), .05, level=1)
            base.box(DARK, (wx + s * .60, ry_r, .44), (.28, .50, .34), .04, level=1)

    # 3. Rear Wall (+Y), Interior Supply Tunnel & Industrial Piping (BACK VIEW!)
    base.box(BONE, (0.0, 2.98, 1.40), (6.40, 1.38, 2.20), .14)
    base.box(TEAM, (0.0, 2.46, 2.54), (6.30, .48, .24), .06)
    base.box(BONE, (0.0, 3.18, 2.54), (5.80, .96, .20), .06, level=1)

    # Recessed Interior Rear Supply Tunnel Portal facing -Y into courtyard (Hero View!)
    base.box(DARK, (0.0, 2.28, 1.14), (2.22, .26, 1.66), .06)
    base.box(INK, (0.0, 2.40, 1.10), (1.80, .34, 1.50), .04)
    base.box(LAMP, (0.0, 2.24, 1.92), (1.52, .06, .08), level=1)
    for sx in (-.84, .84):
        base.box(LAMP, (sx, 2.34, 1.08), (.04, .22, 1.30), level=0)

    # Rear Exterior Industrial Piping & Cooling Vents (BACK VIEW!)
    base.box(DARK, (-.60, 3.66, 1.36), (1.84, .14, .56), .03, level=1)
    for j in range(4):
        base.box(STEEL, (-.60, 3.73, 1.18 + j * .12), (1.58, .04, .05), level=0)
    # Horizontal steel pipes wrapping rear lower wall
    base.rod(STEEL, (-1.90, 3.74, .82), (1.20, 3.74, .82), .085, 8, .085, level=1)
    base.rod(STEEL, (-1.90, 3.74, .54), (.80, 3.74, .54), .075, 8, .075, level=1)
    for sx_p in (1.54, 1.94):
        base.rod(STEEL, (sx_p, 3.74, .56), (sx_p, 3.74, 2.44), .085, 8, .085, level=1)

    # 4. Front Wall (-Y) & Wide Split Rollout Gate (Opening = 2.64m W x 1.84m H)
    for s in (-1, 1):
        base.box(BONE, (s * 2.32, -2.74, 1.34), (2.00, .92, 2.08), .12)
        base.box(TEAM, (s * 2.32, -2.74, 2.42), (2.02, .96, .20), .06)
        base.box(LAMP, (s * 1.66, -3.22, 1.84), (.32, .04, .075), level=1)
        # Compact vertical maintenance ladder on front-right wall cheek (Hero View!)
        if s == 1:
            for dx_l in (-.11, .11):
                base.rod(STEEL, (2.68 + dx_l, -3.22, .12), (2.68 + dx_l, -3.22, 1.12),
                         .022, 6, .022, level=1)
            for r_i in range(6):
                base.box(DARK, (2.68, -3.23, .24 + r_i * .16), (.22, .03, .024), level=0)

    # Overhead Front Gate Lintel Beam spanning x = -1.48..+1.48 above door (z = 2.14..2.54)
    base.box(BONE, (0.0, -2.74, 2.34), (2.98, .92, .42), .08)
    base.box(TEAM, (0.0, -3.14, 2.34), (2.86, .20, .34), .05)
    base.box(DARK, (0.0, -3.22, 2.12), (2.70, .14, .14), .03, level=1)
    base.box(LAMP, (0.0, -3.28, 2.12), (1.84, .04, .07), level=1)

    # Sloped Steel Front Rollout Ramp descending cleanly to ground (y = -3.22..-4.44)
    slab(base, DARK, (0.0, -3.82, .18), (2.76, 1.24, .18), rot=(12, 0, 0), chamfer=.03)
    slab(base, STEEL, (0.0, -3.82, .23), (2.42, 1.16, .08), rot=(12, 0, 0), chamfer=.02)
    for s in (-1, 1):
        slab(base, LAMP, (s * .88, -3.86, .27), (.10, .86, .02), rot=(12, 0, 0), level=1)
        slab(base, TEAM, (s * 1.32, -3.82, .22), (.16, 1.22, .18), rot=(12, 0, 0), chamfer=.02, level=1)

    # 5. Four Heavy Diagonal Hydraulic Outrigger Anchor Legs at the 4 Fortified Corners!
    # Matches Hero Isometric & Front/Side/Back Views (10,000 HP heavy fortress look!)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        rad = Vector((sx * .7071, sy * .7071, 0.0))
        rot_z = (45.0 if sx * sy > 0 else -45.0)
        p_top = Vector((sx * 3.12, sy * 3.12, 1.28))
        p_mid = Vector((sx * 3.52, sy * 3.52, .68))
        p_foot = Vector((sx * 3.84, sy * 3.84, .18))

        slab(base, TEAM, (sx * 3.06, sy * 3.06, 1.24), (.54, .54, .96),
             rot=(0, 0, rot_z), chamfer=.08)
        base.rod(DARK, tuple(p_top), tuple(p_mid), .12, 10, .11)
        base.rod(SILVER, tuple(p_mid), tuple(p_foot), .084, 10, .078)
        slab(base, DARK, (p_foot.x, p_foot.y, .08), (.62, .62, .16),
             rot=(0, 0, rot_z), chamfer=.06)
        slab(base, BONE, (p_foot.x, p_foot.y, .16), (.44, .44, .06),
             rot=(0, 0, rot_z), chamfer=.03, level=1)

    # 6. SPLIT SLIDING FRONT BLAST DOORS ('DoorL', 'DoorR' -> retract ±1.28m into front wall!)
    for s, label in ((-1, 'L'), (1, 'R')):
        dx_d = s * .66
        door = m.part('Door' + label, base, (dx_d, -2.74, 1.22))
        door.box(DARK, (dx_d, -2.74, 1.22), (1.30, .24, 1.84), .03)
        door.box(STEEL, (dx_d, -2.74, 1.22), (1.14, .28, 1.60), .02, level=1)
        door.box(TEAM, (dx_d + s * .24, -2.74, 1.22), (.22, .30, 1.70), .02, level=1)
        door.box(LAMP, (dx_d - s * .56, -2.88, 1.22), (.05, .03, 1.10), level=0)

        door.motion('deploy', 'x', [
            (0.00, 0.0), (.12, s * .10), (.52, s * 1.26), (.85, s * 1.28), (1.00, s * 1.28),
        ])
        door.motion('fold', 'x', [
            (0.00, s * 1.28), (.20, s * 1.24), (.78, s * .06), (1.00, 0.0),
        ])

    # Exact Godot 4 Dynamic Unit Spawning & Rollout Markers!
    m.part('BuildAnchor', base, (pcx, pcy, .39))    # Live unit assembly anchor on circular turntable!
    m.part('SpawnPoint', base, (0.0, -3.35, .28))   # Gate threshold
    m.part('DeployExit', base, (0.0, -5.05, .05))   # Clear ground exit beyond ramp


# ---------------------------------------------------------------------------
# 2. Right-Flank Octagonal Drone Launch Pad + Left-Flank Silos & Supply Rack
# ---------------------------------------------------------------------------

def build_drone_pad_and_silos(m, base):
    """Build dedicated octagonal Drone Launch Pad (+X) + twin silos & supply shelf (-X)."""
    # --- A. Right-Flank (+X, -Y) Octagonal Drone Launch & Landing Pad (Hero & Front/Side!) ---
    dx, dy = 4.18, -1.08
    # Stepped octagonal armored platform (r = 1.18m, deck height z = 0.72m)
    base.rod(DARK, (dx, dy, .00), (dx, dy, .56), 1.24, 8, 1.18)
    base.rod(BONE, (dx, dy, .20), (dx, dy, .66), 1.18, 8, 1.12)
    base.rod(TEAM, (dx, dy, .56), (dx, dy, .72), 1.16, 8, 1.10)
    base.rod(STEEL, (dx, dy, .68), (dx, dy, .74), .96, 8, .94)
    # Recessed octagonal glowing cyan drone landing perimeter ring & 4 corner beacons!
    base.rod(LAMP, (dx, dy, .725), (dx, dy, .752), .84, 8, .84)
    base.rod(DARK, (dx, dy, .73), (dx, dy, .756), .76, 8, .76)
    base.rod(ACCENT, (dx, dy, .74), (dx, dy, .762), .36, 8, .36, level=0)
    # Heavy bridge walkway linking Drone Pad cleanly into Right Factory Wall
    base.box(DARK, (3.44, dy, .40), (.78, 1.24, .64), .06)
    base.box(STEEL, (3.44, dy, .71), (.72, 1.12, .06), .02, level=1)

    # Exact Godot 4 Drone Assembly / Spawn / Takeoff Markers!
    m.part('DronePadCenter', base, (dx, dy, .78))
    m.part('DroneTakeoffExit', base, (dx, dy, 3.60))

    # --- B. Left-Flank (-X) Twin Cylindrical Resource Silos & 3-Tier Supply Rack (Hero!) ---
    base.box(DARK, (-3.96, .85, .18), (1.06, 2.16, .36), .08)
    base.box(STEEL, (-3.96, .85, .38), (.92, 2.00, .08), .04, level=1)
    for sy_s in (.32, 1.38):
        sx_s = -3.96
        base.rod(DARK, (sx_s, sy_s, .40), (sx_s, sy_s, .54), .44, 12, .42)
        base.rod(BONE, (sx_s, sy_s, .52), (sx_s, sy_s, 1.68), .42, 14, .42)
        base.rod(TEAM, (sx_s, sy_s, 1.34), (sx_s, sy_s, 1.50), .44, 14, .44)
        base.rod(BONE, (sx_s, sy_s, 1.66), (sx_s, sy_s, 1.82), .42, 14, .34)
        base.rod(LAMP, (sx_s, sy_s, 1.80), (sx_s, sy_s, 1.86), .26, 12, .24)
        # Vertical glowing cyan fluid gauge strip on outer (-X) face
        base.box(DARK, (sx_s - .40, sy_s, 1.06), (.08, .18, .62), .02, level=1)
        base.box(LAMP, (sx_s - .44, sy_s, 1.06), (.03, .10, .52), level=0)
        # Connecting pipe from silo into left factory wall
        base.rod(STEEL, (sx_s + .38, sy_s, 1.08), (-3.28, sy_s, 1.08), .078, 8, .078, level=1)

    # Front-Left (-X, -Y) 3-Tier Industrial Storage Rack with Spare Crates & Radar Dome (Hero!)
    rx_s, ry_s = -4.08, -1.16
    base.box(DARK, (rx_s, ry_s, .08), (.94, 1.18, .16), .04)
    # 4 corner steel shelf posts & 3 shelf decks
    for px_r in (-.40, .40):
        for py_r in (-.50, .50):
            base.rod(STEEL, (rx_s + px_r, ry_s + py_r, .14),
                     (rx_s + px_r, ry_s + py_r, 1.38), .030, 6, .030, level=1)
    for sz_r in (.48, .92, 1.36):
        base.box(STEEL, (rx_s, ry_s, sz_r), (.84, 1.06, .05), .01, level=1)
    # Supply crates stacked on lower/mid shelves + white spare radome sphere on top shelf!
    base.box(DARK, (rx_s, ry_s - .20, .68), (.54, .44, .32), .02, level=1)
    base.box(TEAM, (rx_s, ry_s + .24, .66), (.48, .38, .28), .02, level=1)
    base.box(STEEL, (rx_s, ry_s + .16, 1.10), (.56, .52, .30), .02, level=1)
    orb(base, BONE, (rx_s - .06, ry_s - .20, 1.62), .26, 10, level=1)
    base.box(BONE, (rx_s + .06, ry_s + .26, 1.54), (.38, .38, .30), .03, level=1)


# ---------------------------------------------------------------------------
# 3. Rear-Right Panoramic Control Tower & Concave Dual Radar Array
# ---------------------------------------------------------------------------

def build_control_tower_and_radars(m, base):
    """Build rear-right Control Tower topped with Concave 12-Petal Main Radar & Aux Dish."""
    tx, ty, tz = 1.98, 2.74, 2.62

    # 1. Lower Armored Tower Base & Flared Panoramic Cyan-Glass Observation Bridge
    base.box(DARK, (tx, ty, tz + .32), (1.76, 1.64, .64), .10)
    base.box(BONE, (tx, ty, tz + .34), (1.60, 1.48, .60), .08)
    slab(base, BONE, (tx, ty, tz + .82), (1.84, 1.72, .26), chamfer=.28, taper=(1.08, 1.08))
    slab(base, INK, (tx, ty, tz + 1.14), (2.00, 1.86, .36), chamfer=.30, taper=(1.04, 1.04))
    slab(base, ACCENT, (tx, ty, tz + 1.14), (2.04, 1.90, .28), chamfer=.30, taper=(1.04, 1.04))
    slab(base, LAMP, (tx, ty, tz + 1.14), (2.01, 1.87, .11), chamfer=.30, level=1)
    for sx_m in (-.66, 0.0, .66):
        base.box(DARK, (tx + sx_m, ty - .95, tz + 1.14), (.08, .08, .38), level=1)
        base.box(DARK, (tx + sx_m, ty + .95, tz + 1.14), (.08, .08, .38), level=1)

    # Overhanging Ceramic-White Roof Cap & Glowing Circular Radar Pedestal Collar
    slab(base, BONE, (tx, ty, tz + 1.48), (2.14, 2.00, .26), chamfer=.32, taper=(.88, .88))
    slab(base, TEAM, (tx, ty, tz + 1.62), (1.64, 1.52, .08), chamfer=.22, level=1)

    # 2. Large Concave 12-Petal Parabolic Main Radar Dish (Detail Breakdown bottom right!)
    rx, ry, rz = tx - .18, ty - .16, tz + 1.66
    base.rod(DARK, (rx, ry, rz - .04), (rx, ry, rz + .14), .48, 16, .42)
    base.rod(LAMP, (rx, ry, rz + .06), (rx, ry, rz + .12), .45, 16, .45)
    base.rod(DARK, (rx, ry, rz + .11), (rx, ry, rz + .18), .36, 16, .32)

    dish = m.part('MainRadar', base, (rx, ry, rz + .16))
    dish.box(BONE, (rx, ry + .04, rz + .32), (.26, .32, .26), .04)
    dish.rod(STEEL, (rx - .18, ry + .04, rz + .40), (rx + .18, ry + .04, rz + .40),
             .072, 10, .072, level=1)

    el_rad = 32.0 * pi / 180.0
    ce, se = cos(el_rad), sin(el_rad)
    c_bowl = Vector((rx, ry - .04, rz + .62))
    d_fwd = Vector((0.0, -ce, se)).normalized()
    d_x = Vector((1.0, 0.0, 0.0))
    d_up = d_fwd.cross(d_x).normalized()

    # Solid dark dish backing cup (r = 0.24m, conceals RadarWave1/2 at rest!)
    dish.rod(DARK, (rx, ry + .04, rz + .40), tuple(c_bowl - d_fwd * .06), .10, 10, .13)
    dish.rod(DARK, tuple(c_bowl - d_fwd * .11), tuple(c_bowl + d_fwd * .02), .245, 12, .245)

    for k in range(12):
        ang = k * (2 * pi / 12)
        rad_d = d_x * cos(ang) + d_up * sin(ang)
        tan_d = -d_x * sin(ang) + d_up * cos(ang)
        p_in = c_bowl + rad_d * .14
        p_out = c_bowl + rad_d * .46 + d_fwd * .18
        v_p = p_out - p_in
        l_p = v_p.length
        e_len = v_p.normalized()
        e_norm = tan_d.cross(e_len).normalized()
        oriented_prism(dish, BONE, (p_in + p_out) * .5, tan_d, e_norm, e_len,
                       [(-l_p * .50, .096, .034), (l_p * .50, .260, .028)], chamfer_ratio=.06)
        oriented_prism(dish, STEEL, (p_in + p_out) * .5 - e_norm * .020, tan_d, e_norm, e_len,
                       [(-l_p * .46, .080, .016), (l_p * .46, .235, .014)], chamfer_ratio=.04, level=1)

    # Glowing Cyan Concentric Core + Long Emitter Rod + 3 Struts + Tip Orb
    dish.rod(LAMP, tuple(c_bowl + d_fwd * .03), tuple(c_bowl + d_fwd * .07), .175, 14, .17)
    dish.rod(DARK, tuple(c_bowl + d_fwd * .04), tuple(c_bowl + d_fwd * .08), .125, 14, .12)
    dish.rod(LAMP, tuple(c_bowl + d_fwd * .06), tuple(c_bowl + d_fwd * .10), .085, 12, .078)

    p_tip = c_bowl + d_fwd * .76
    dish.rod(DARK, tuple(c_bowl + d_fwd * .08), tuple(c_bowl + d_fwd * .20), .050, 8, .038)
    dish.rod(STEEL, tuple(c_bowl + d_fwd * .18), tuple(p_tip), .024, 8, .016)
    for k in range(3):
        ang = k * (2 * pi / 3) + .52
        rad_t = d_x * cos(ang) + d_up * sin(ang)
        dish.rod(DARK, tuple(c_bowl + rad_t * .31 + d_fwd * .11),
                 tuple(c_bowl + d_fwd * .35), .016, 6, .014, level=1)
    orb(dish, LAMP, tuple(p_tip + d_fwd * .02), .054, 10)
    orb(dish, ACCENT, tuple(p_tip + d_fwd * .02), .076, 10, level=0)

    # Built-In Concentric Cyan Pulse Rings ('RadarWave1/2') hidden in hub at rest -> active in produce_loop!
    wave_piv = tuple(c_bowl - d_fwd * .04)
    for idx, r_ring, d_min, d_max, is_lead in (
        ('1', .195, .26, .56, True),
        ('2', .140, .42, .72, False),
    ):
        wy = m.part(f'RadarWave{idx}Y', dish, wave_piv)
        wz = m.part(f'RadarWave{idx}Z', wy, wave_piv)
        n_w = 12
        sw = 2.0 * r_ring * sin(pi / n_w) * 1.10
        for k in range(n_w):
            ang = k * (2 * pi / n_w)
            rad_w = d_x * cos(ang) + d_up * sin(ang)
            tan_w = -d_x * sin(ang) + d_up * cos(ang)
            oriented_prism(wz, ACCENT, c_bowl - d_fwd * .04 + rad_w * r_ring,
                           tan_w, rad_w, d_fwd, [(-.014, sw, .024), (.014, sw, .024)],
                           chamfer_ratio=.08, level=1 if idx == '2' else 2)

        if is_lead:
            wy.motion('produce_loop', 'y', [
                (0.00, -d_min * ce), (.44, -d_max * ce), (.50, -d_min * ce),
                (.94, -d_max * ce), (1.00, -d_min * ce),
            ])
            wz.motion('produce_loop', 'z', [
                (0.00,  d_min * se), (.44,  d_max * se), (.50,  d_min * se),
                (.94,  d_max * se), (1.00,  d_min * se),
            ])
        else:
            d_mid = (d_min + d_max) * .5
            wy.motion('produce_loop', 'y', [
                (0.00, -d_mid * ce), (.22, -d_max * ce), (.28, -d_min * ce),
                (.72, -d_max * ce), (.78, -d_min * ce), (1.00, -d_mid * ce),
            ])
            wz.motion('produce_loop', 'z', [
                (0.00,  d_mid * se), (.22,  d_max * se), (.28,  d_min * se),
                (.72,  d_max * se), (.78,  d_min * se), (1.00,  d_mid * se),
            ])

    for clip, turns in (('idle_loop', 1), ('deploy', 1), ('fold', 1), ('produce_loop', 2)):
        dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * k / 24) for k in range(25)])

    # 3. Small Secondary Telemetry Dish ('AuxRadarDish') & 2 Tall Antennas (Rear-Right Roof)
    ax, ay, az = tx + .58, ty + .48, tz + 1.62
    base.rod(DARK, (ax, ay, az - .04), (ax, ay, az + .14), .14, 10, .12)
    aux = m.part('AuxRadarDish', base, (ax, ay, az + .12))
    aux.rod(STEEL, (ax, ay, az + .10), (ax, ay, az + .32), .042, 8, .036)
    aux.rod(DARK, (ax, ay + .05, az + .36), (ax, ay - .02, az + .44), .058, 10, .21)
    aux.rod(BONE, (ax, ay - .02, az + .44), (ax, ay - .12, az + .52), .22, 10, .19)
    aux.rod(SILVER, (ax, ay - .02, az + .44), (ax, ay - .07, az + .48), .16, 10, .15, level=1)
    aux.rod(LAMP, (ax, ay - .21, az + .60), (ax, ay - .24, az + .63), .024, 6, .016, level=0)

    for clip, turns in (('idle_loop', 1), ('deploy', 1), ('fold', 1), ('produce_loop', 2)):
        aux.motion(clip, 'rz', [(k / 24, -360.0 * turns * k / 24) for k in range(25)])

    base.box(BONE, (tx + .46, ty - .50, tz + 1.74), (.28, .24, .24), .04, level=1)
    build_antenna(m, base, (tx + .42, ty - .54, tz + 1.86), height=1.18, label='0', beacon=True, sway_deg=3.0)
    build_antenna(m, base, (tx + .54, ty - .42, tz + 1.86), height=.70, label='1', beacon=False, sway_deg=2.5)


# ---------------------------------------------------------------------------
# 4. Four Articulated Welding Arms & Sliding Overhead Gantry Hoist
# ---------------------------------------------------------------------------

def build_welding_arms_and_hoist(m, base):
    """Build 4 interior robotic welding arms + overhead gantry truss & sliding hoist."""
    # --- A. Overhead Steel Truss Beam & Sliding Hoist spanning Courtyard at y = +1.35, z = 2.24 ---
    hy = 1.35
    base.box(DARK, (0.0, hy, 2.26), (4.24, .20, .22), .02)
    base.box(STEEL, (0.0, hy, 2.36), (4.20, .24, .05), .01, level=1)
    for k in range(6):
        rx_g = -1.80 + k * .64
        base.rod(SILVER, (rx_g, hy - .08, 2.16), (rx_g + .56, hy - .08, 2.34), .020, 4, .020, level=0)

    trolley = m.part('HoistTrolley', base, (0.0, hy, 2.12))
    trolley.box(DARK, (0.0, hy, 2.12), (.26, .28, .16), .025)
    trolley.box(TEAM, (0.0, hy, 2.12), (.16, .30, .09), .015, level=1)

    hook = m.part('HoistHook', trolley, (0.0, hy, 2.04))
    hook.rod(SILVER, (0.0, hy, 2.04), (0.0, hy, 1.56), .022, 6, .022)
    hook.box(DARK, (0.0, hy, 1.52), (.14, .14, .14), .02, level=1)
    hook.rod(STEEL, (0.0, hy, 1.44), (0.0, hy, 1.32), .036, 6, .016, level=1)

    trolley.motion('produce_loop', 'x', [(0.00, 0.0), (.25, -.92), (.50, .86), (.75, -.42), (1.00, 0.0)])
    hook.motion('produce_loop', 'z', [(0.00, 0.0), (.20, -.30), (.45, .14), (.70, -.26), (1.00, 0.0)])

    # --- B. Four Articulated Interior Robotic Welding Arms ('WeldArmFL/FR/RL/RR') ---
    arm_specs = [
        ('FL', -1, -.82, 0, '1'),
        ('FR',  1, -.82, 1, '2'),
        ('RL', -1,  .74, 1, '3'),
        ('RR',  1,  .74, 0, '4'),
    ]
    for tag, s, ay, grp, sp_idx in arm_specs:
        p_mnt = Vector((s * 1.88, ay, .42))
        base.rod(DARK, (p_mnt.x, ay, .30), (p_mnt.x, ay, .52), .25, 10, .21)
        base.rod(TEAM, (p_mnt.x, ay, .46), (p_mnt.x, ay, .56), .19, 10, .17, level=1)

        arm = m.part('WeldArm' + tag, base, tuple(p_mnt))

        v_sh  = Vector((s * 1.88, ay, .62))
        v_elb = Vector((s * 1.74, ay, 1.70))
        v_wrs = Vector((s * 1.26, ay, 1.60))
        v_tip = Vector((s * 1.00, ay, 1.22))

        e1, e2, e3 = ortho_basis(v_elb - v_sh, Vector((0, 1, 0)))
        l1 = (v_elb - v_sh).length
        oriented_prism(arm, BONE, (v_sh + v_elb) * .5, e1, e2, e3,
                       [(-l1 * .50, .23, .21), (l1 * .50, .19, .19)], chamfer_ratio=.16)
        arm.rod(DARK, tuple(v_sh + Vector((-s * .10, 0, .10))),
                tuple(v_elb + Vector((-s * .10, 0, -.12))), .050, 8, .046, level=1)
        arm.rod(DARK, (v_elb.x, ay - .15, v_elb.z), (v_elb.x, ay + .15, v_elb.z), .15, 10, .15)
        arm.rod(BONE, (v_elb.x, ay - .17, v_elb.z), (v_elb.x, ay + .17, v_elb.z), .095, 10, .095, level=1)

        e1, e2, e3 = ortho_basis(v_wrs - v_elb, Vector((0, 1, 0)))
        l2 = (v_wrs - v_elb).length
        oriented_prism(arm, BONE, (v_elb + v_wrs) * .5, e1, e2, e3,
                       [(-l2 * .50, .19, .18), (l2 * .50, .15, .15)], chamfer_ratio=.16)
        arm.rod(DARK, (v_wrs.x, ay - .12, v_wrs.z), (v_wrs.x, ay + .12, v_wrs.z), .115, 10, .115, level=1)

        # Curved glowing cyan power hose over elbow
        h_pts = [
            v_sh + Vector((s * .06, 0.0, .66)),
            v_elb + Vector((s * .14, 0.0, .15)),
            v_wrs + Vector((s * .04, 0.0, .15)),
        ]
        for h0, h1 in zip(h_pts, h_pts[1:]):
            arm.rod(LAMP, tuple(h0), tuple(h1), .026, 6, .026, level=1)

        e_tip = (v_tip - v_wrs).normalized()
        arm.rod(DARK, tuple(v_wrs - e_tip * .06), tuple(v_wrs + e_tip * .22), .088, 10, .070)
        arm.rod(STEEL, tuple(v_wrs + e_tip * .20), tuple(v_tip), .052, 8, .032)
        arm.rod(LAMP, tuple(v_tip - e_tip * .03), tuple(v_tip + e_tip * .02), .026, 6, .020, level=0)

        m.part(f'WeldSparkPoint{sp_idx}', arm, tuple(v_tip + e_tip * .06))

        # Hidden-at-rest Plasma Welding Arc ('WeldArcX/Z{tag}') active ONLY in 'produce_loop'!
        a_piv = tuple(v_wrs - e_tip * .14)
        ax_n = m.part('WeldArcX' + tag, arm, a_piv)
        az_n = m.part('WeldArcZ' + tag, ax_n, a_piv)
        az_n.rod(LAMP, tuple(v_wrs - e_tip * .22), tuple(v_wrs + e_tip * .10), .025, 8, .009)
        az_n.rod(ACCENT, tuple(v_wrs - e_tip * .24), tuple(v_wrs + e_tip * .18), .050, 8, .014)
        orb(az_n, ACCENT, tuple(v_wrs + e_tip * .16), .066, 8, level=1)

        a_d = .46
        a_dx = e_tip.x * a_d
        a_dz = e_tip.z * a_d

        arm.motion('deploy', 'ry', [(0.00, 0.0), (.18, s * 14.0), (.55, s * 34.0), (1.00, s * 34.0)])
        arm.motion('fold', 'ry', [(0.00, s * 34.0), (.24, s * 30.0), (.82, s * 2.0), (1.00, 0.0)])

        if grp == 0:
            arm.motion('produce_loop', 'ry', [
                (0.00, -s * 8.0), (.22, -s * 16.0), (.46, -s * 5.0),
                (.72, -s * 15.0), (1.00, -s * 8.0),
            ])
            ax_n.motion('produce_loop', 'x', [
                (0.00, a_dx), (.14, a_dx * 1.15), (.26, 0.0), (.48, 0.0),
                (.58, a_dx), (.76, a_dx * 1.18), (.88, 0.0), (1.00, a_dx),
            ])
            az_n.motion('produce_loop', 'z', [
                (0.00, a_dz), (.14, a_dz * 1.15), (.26, 0.0), (.48, 0.0),
                (.58, a_dz), (.76, a_dz * 1.18), (.88, 0.0), (1.00, a_dz),
            ])
        else:
            arm.motion('produce_loop', 'ry', [
                (0.00, -s * 6.0), (.24, -s * 4.0), (.50, -s * 16.0),
                (.76, -s * 7.0), (1.00, -s * 6.0),
            ])
            ax_n.motion('produce_loop', 'x', [
                (0.00, 0.0), (.22, 0.0), (.32, a_dx), (.52, a_dx * 1.16),
                (.64, 0.0), (.80, a_dx), (.94, a_dx * 1.10), (1.00, 0.0),
            ])
            az_n.motion('produce_loop', 'z', [
                (0.00, 0.0), (.22, 0.0), (.32, a_dz), (.52, a_dz * 1.16),
                (.64, 0.0), (.80, a_dz), (.94, a_dz * 1.10), (1.00, 0.0),
            ])


# ---------------------------------------------------------------------------
# Main Support & Construction Robot Factory Assembly
# ---------------------------------------------------------------------------

def build_support_factory(lod):
    m = Model('SupportFactory', 54, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_support_courtyard(m, base)
    build_drone_pad_and_silos(m, base)
    build_control_tower_and_radars(m, base)
    build_welding_arms_and_hoist(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='support_factory',
        build_fn=build_support_factory,
        theme=SUPPORT_THEME,
        accent_cfg=SUPPORT_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.64, -1, .52)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )