"""Standalone Production Building: Ground Unit Factory (Xưởng Chế Tạo Quân Bộ).
Strictly aligned to 'xưởng chế tạo quân bộ 3d.png' & 'xưởng chế tạo quân bộ.png'.
Dynamic Live-Unit Assembly Bay Architecture:
  - Open-top armored courtyard bay (4.30m wide x 4.90m long clear interior) with ZERO
    hardcoded dummy tank inside! Godot 4 dynamically instantiates the EXACT unit being
    produced (tank, siege, hovertank, recon, transport, burrower, robot, drone, etc.)
    at 'BuildAnchor', materializing it from 0% -> 100% while 4 robotic arms weld it.
  - Wide split sliding front blast doors ('DoorL', 'DoorR', 2.64m x 1.88m opening) that
    retract cleanly into the front wall pockets in 'deploy' so the finished unit rolls
    straight out along 'BuildAnchor' -> 'SpawnPoint' -> 'DeployExit'.
  - 4 Articulated 3-Segment Robotic Welding Arms ('WeldArmFL/FR/RL/RR') with built-in
    hidden-at-rest plasma welding arcs ('WeldArcX/Z*') & spark markers ('WeldSparkPoint1..4').
  - Rear-right panoramic Control Tower with 360-deg spinning 'RadarDish' + 2 antennas,
    twin cylindrical side coolant silos, rear exhaust manifold & interior supply tunnel.
  - Animation clips (Strictly State-Driven):
      * 'idle_loop'    : doors closed, arms resting, weld arcs hidden, passive radar scan.
      * 'produce_loop' : 4 arms welding in alternating pairs + flashing plasma weld arcs.
      * 'deploy'       : arms swing wide outward (+34 deg) + blast doors slide fully open.
      * 'fold'         : blast doors slide shut + arms return to standby.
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

# Heavy Industrial Ground Factory palette: ceramic white, cobalt blue, gunmetal & cyan LEDs
FACTORY_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .56, .66),
    'bone': (.86, .90, .94),
    'team': (.05, .30, .86),
    'lamp': (.10, .96, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for welding arcs & control tower windows
WELD_PLASMA = {
    'name': 'BS_WeldPlasma',
    'color': (.18, .95, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .48,
    'emission': 3.6,
}
REF_IMAGE = 'xưởng chế tạo quân bộ 3d.png'

# Dedicated continuous production loop when actively building a unit
EXTRA_CLIPS = {
    'produce_loop': (236, 48),
}


# ---------------------------------------------------------------------------
# 1. Open-Top Courtyard Floor, Rails, Perimeter Walls & Rollout Ramp
# ---------------------------------------------------------------------------

def build_factory_courtyard_and_walls(m, base):
    """Build open-top armored factory walls, interior floor rails, rear tunnel & ramp."""
    # 1. Heavy Beveled Industrial Foundation Slab (7.6m W x 8.0m D, z = 0.00..0.30m)
    slab(base, DARK, (0.0, .15, .14), (7.60, 7.90, .28), chamfer=.44)
    slab(base, STEEL, (0.0, .15, .28), (7.10, 7.40, .06), chamfer=.38)

    # Interior Assembly Bay Floor Rails & Recessed Cyan Alignment Strips (x = -2.15..+2.15)
    base.box(DARK, (0.0, -.05, .30), (4.20, 4.95, .04), .02)
    for sx in (-.96, .96):
        base.box(STEEL, (sx, -.35, .33), (.26, 5.40, .05), .015)
        base.box(LAMP, (sx + ( .20 if sx > 0 else -.20), -.15, .335), (.045, 4.40, .02), level=1)
    # Cross-ties / floor rollers along the central assembly track (Hero View!)
    for k in range(11):
        ry_t = -2.25 + k * .42
        base.box(STEEL, (0.0, ry_t, .325), (1.66, .12, .03), level=0)

    # 2. Left (-X) & Right (+X) Thick Armored Courtyard Side Walls (z = 0.30..2.62m)
    for s in (-1, 1):
        wx = s * 2.86
        # Main ceramic-white armored perimeter wall body (y = -2.65..+3.35)
        base.box(BONE, (wx, .35, 1.38), (1.28, 6.00, 2.16), .12)
        base.box(DARK, (wx, .35, .44), (1.38, 6.12, .28), .06, level=1)
        # Signature Royal-Blue Top Rim Trim running cleanly around the open bay edge!
        base.box(TEAM, (wx - s * .24, .35, 2.52), (.76, 5.88, .22), .06)
        base.box(BONE, (wx + s * .20, .35, 2.52), (.42, 5.60, .20), .05, level=1)

        # Rooftop Cooling Louver Modules & Curved Pipe Bridges on Side Wall Roofs (Hero & Side!)
        for ry_v in (-1.20, .55, 2.10):
            base.box(BONE, (wx + s * .10, ry_v, 2.72), (.74, 1.04, .26), .05, level=1)
            base.box(DARK, (wx + s * .10, ry_v, 2.85), (.44, .68, .05), .015, level=1)
            for j in range(4):
                base.box(STEEL, (wx + s * .10, ry_v - .22 + j * .145, 2.88),
                         (.34, .05, .018), level=0)

        # Interior Bay Steel Truss Beams, Diagnostic Consoles & Glowing Cyan Wall Strips!
        ix = s * 2.18
        base.box(DARK, (ix, .15, 2.26), (.14, 4.86, .24), .02, level=1)
        for k in range(6):
            ry_b = -2.00 + k * .82
            base.rod(STEEL, (ix, ry_b, 2.16), (ix, ry_b + .74, 2.34), .024, 6, .024, level=0)
        # Glowing cyan horizontal interior worklight strip along mid-height of both inner walls
        base.box(DARK, (ix, .05, 1.48), (.12, 3.80, .24), .02, level=1)
        base.box(LAMP, (ix - s * .05, .05, 1.48), (.03, 3.40, .10), level=1)
        # Inner wall diagnostic terminal screen & tool rack bay
        base.box(DARK, (ix - s * .06, 1.65, .92), (.22, .68, .76), .03, level=1)
        base.box(LAMP, (ix - s * .17, 1.65, 1.06), (.02, .42, .26), level=0)

        # Outer Side Wall Cobalt Vertical Buttress Ribs & Side Status Lights (Side & Hero!)
        for ry_r in (-2.20, -.40, 1.45, 3.05):
            base.box(TEAM, (wx + s * .62, ry_r, 1.32), (.24, .46, 1.94), .05, level=1)
            base.box(DARK, (wx + s * .66, ry_r, .46), (.30, .54, .36), .04, level=1)
        base.box(LAMP, (wx + s * .65, -2.20, 1.64), (.04, .26, .07), level=0)

    # 3. Rear Wall, Interior Glowing Supply Tunnel & Heavy Exhaust Manifold (y = +2.35..+3.85)
    base.box(BONE, (0.0, 3.08, 1.46), (6.92, 1.46, 2.32), .14)
    base.box(TEAM, (0.0, 2.54, 2.66), (6.80, .52, .26), .06)
    base.box(BONE, (0.0, 3.30, 2.66), (6.20, 1.04, .22), .06, level=1)

    # Recessed Interior Rear Supply Tunnel Portal facing -Y into the open assembly bay (Hero!)
    base.box(DARK, (0.0, 2.36, 1.18), (2.26, .26, 1.72), .06)
    base.box(INK, (0.0, 2.48, 1.14), (1.84, .34, 1.56), .04)
    base.box(LAMP, (0.0, 2.32, 1.98), (1.56, .06, .08), level=1)
    for sx in (-.86, .86):
        base.box(LAMP, (sx, 2.42, 1.12), (.04, .22, 1.36), level=0)

    # Rear Exterior Armored Exhaust House, Twin Vertical Stacks & Curved Pipes (BACK VIEW!)
    base.box(BONE, (0.0, 3.92, 1.12), (4.20, .86, 1.62), .10)
    base.box(TEAM, (0.0, 3.92, 1.92), (4.28, .92, .24), .06, level=1)
    base.box(DARK, (0.0, 4.34, 1.44), (2.24, .12, .62), .03, level=1)
    for j in range(4):
        base.box(STEEL, (0.0, 4.40, 1.24 + j * .13), (1.96, .04, .055), level=0)
    # Rear lower heavy radiator box + twin curved power pipes arching into back wall (BACK VIEW!)
    base.box(BONE, (.78, 4.34, .68), (1.28, .58, .82), .06, level=1)
    for sx_p in (.52, 1.04):
        base.rod(STEEL, (sx_p, 4.46, 1.06), (sx_p, 4.46, 1.72), .10, 8, .10, level=1)
        base.rod(STEEL, (sx_p, 4.46, 1.72), (sx_p, 3.96, 1.72), .10, 8, .10, level=1)
    for sx_s in (-1.04, -.64):
        base.rod(DARK, (sx_s, 3.68, 2.48), (sx_s, 3.68, 3.16), .11, 10, .10, level=1)
        base.rod(STEEL, (sx_s, 3.68, 3.06), (sx_s, 3.68, 3.20), .12, 10, .11, level=0)

    # 4. Front Wall & Wide Open Rollout Portal (-Y face, y = -3.45..-2.55; Opening = 2.64m x 1.88m!)
    for s in (-1, 1):
        # Thick hollow-pocketed Front Flanking Pillars (x = ±1.34 .. ±3.50 -> hides sliding doors!)
        base.box(BONE, (s * 2.42, -2.98, 1.38), (2.16, .92, 2.16), .12)
        base.box(TEAM, (s * 2.42, -2.98, 2.52), (2.18, .96, .22), .06)
        # Bold chamfered front corner cobalt bumper + glowing cyan vertical beacon
        base.box(TEAM, (s * 3.24, -3.26, 1.28), (.58, .58, 1.96), .10)
        base.box(BONE, (s * 3.06, -3.46, 1.18), (.68, .22, 1.56), .06, level=1)
        base.box(LAMP, (s * 1.68, -3.46, 1.88), (.34, .04, .08), level=1)

    # Overhead Armored Front Gate Lintel Beam spanning x = -1.50..+1.50 above opening (z = 2.18..2.64)
    base.box(BONE, (0.0, -2.98, 2.40), (3.04, .92, .46), .08)
    base.box(TEAM, (0.0, -3.38, 2.40), (2.92, .22, .38), .05)
    base.box(DARK, (0.0, -3.46, 2.16), (2.72, .14, .16), .03, level=1)
    base.box(LAMP, (0.0, -3.52, 2.16), (1.84, .04, .07), level=1)

    # Sloped Steel Front Rollout Ramp descending cleanly to ground (y = -3.45..-4.65; Hero & Front!)
    slab(base, DARK, (0.0, -4.02, .18), (2.76, 1.24, .18), rot=(12, 0, 0), chamfer=.03)
    slab(base, STEEL, (0.0, -4.02, .23), (2.42, 1.16, .08), rot=(12, 0, 0), chamfer=.02)
    for s in (-1, 1):
        slab(base, LAMP, (s * .88, -4.06, .27), (.10, .86, .02), rot=(12, 0, 0), level=1)
        slab(base, TEAM, (s * 1.32, -4.02, .22), (.16, 1.22, .18), rot=(12, 0, 0), chamfer=.02, level=1)

    # 5. Front-Left Side Radiator Intake + 3 Curved Pipes (-X, -Y) & Right-Side Twin Coolant Silos!
    # Left-Front Sloped Cooling Louver + 3 Curved Pipes (Front & Hero Views!)
    base.box(BONE, (-3.68, -1.96, .88), (.58, 1.12, 1.16), .08)
    base.box(DARK, (-3.96, -1.96, 1.06), (.12, .72, .62), .03, level=1)
    for j in range(4):
        base.box(STEEL, (-4.02, -1.96, .84 + j * .14), (.04, .56, .055), level=0)
    for dy_p in (-2.24, -1.96, -1.68):
        base.rod(STEEL, (-3.96, dy_p, .62), (-4.14, dy_p, .54), .068, 8, .068, level=1)
        base.rod(STEEL, (-4.14, dy_p, .54), (-4.14, dy_p, .06), .068, 8, .068, level=1)

    # Right-Flank Twin Cylindrical Coolant Silos (Detail Breakdown bottom right & Front/Hero!)
    base.box(DARK, (3.92, -.70, .18), (1.02, 2.08, .36), .08)
    base.box(STEEL, (3.92, -.70, .38), (.88, 1.92, .08), .04, level=1)
    for sy_s in (-1.22, -.18):
        sx_s = 3.92
        base.rod(DARK, (sx_s, sy_s, .40), (sx_s, sy_s, .54), .42, 12, .40)
        base.rod(BONE, (sx_s, sy_s, .52), (sx_s, sy_s, 1.54), .40, 14, .40)
        base.rod(TEAM, (sx_s, sy_s, 1.24), (sx_s, sy_s, 1.38), .42, 14, .42)
        base.rod(BONE, (sx_s, sy_s, 1.52), (sx_s, sy_s, 1.66), .40, 14, .32)
        base.rod(LAMP, (sx_s, sy_s, 1.64), (sx_s, sy_s, 1.69), .26, 12, .24)
        # Vertical glowing cyan fluid gauge strip on outer (+X) face (Detail bottom right!)
        base.box(DARK, (sx_s + .38, sy_s, 1.00), (.08, .18, .58), .02, level=1)
        base.box(LAMP, (sx_s + .42, sy_s, 1.00), (.03, .10, .48), level=0)
        # Side intake pipe curving from silo into factory wall
        base.rod(STEEL, (sx_s - .36, sy_s, 1.02), (3.44, sy_s, 1.02), .075, 8, .075, level=1)
        base.rod(STEEL, (sx_s + .36, sy_s, .76), (sx_s + .48, sy_s, .76), .055, 6, .055, level=1)
        base.rod(STEEL, (sx_s + .48, sy_s, .76), (sx_s + .48, sy_s, .38), .055, 6, .055, level=1)

    # 6. SPLIT SLIDING FRONT BLAST DOORS ('DoorL', 'DoorR' -> retract ±1.28m into wall pockets!)
    for s, label in ((-1, 'L'), (1, 'R')):
        dx_d = s * .66
        door = m.part('Door' + label, base, (dx_d, -2.96, 1.24))
        door.box(DARK, (dx_d, -2.96, 1.24), (1.30, .24, 1.86), .03)
        door.box(STEEL, (dx_d, -2.96, 1.24), (1.14, .28, 1.62), .02, level=1)
        door.box(TEAM, (dx_d + s * .24, -2.96, 1.24), (.22, .30, 1.72), .02, level=1)
        door.box(LAMP, (dx_d - s * .56, -3.10, 1.24), (.05, .03, 1.12), level=0)

        # Strictly closed in idle_loop & produce_loop; opens cleanly in 'deploy' & closes in 'fold'!
        door.motion('deploy', 'x', [
            (0.00, 0.0), (.12, s * .10), (.52, s * 1.26), (.85, s * 1.28), (1.00, s * 1.28),
        ])
        door.motion('fold', 'x', [
            (0.00, s * 1.28), (.20, s * 1.24), (.78, s * .06), (1.00, 0.0),
        ])

    # Exact Godot 4 Dynamic Unit Spawning & Rollout Waypoint Markers!
    m.part('BuildAnchor', base, (0.0, .25, .34))     # Live unit preview/construction anchor!
    m.part('SpawnPoint', base, (0.0, -3.55, .28))    # Rollout portal exit on ramp!
    m.part('DeployExit', base, (0.0, -5.25, .05))    # Clear ground exit in front of ramp!


# ---------------------------------------------------------------------------
# 2. Rear-Right Panoramic Control Tower, Radar Dish & Twin Antennas
# ---------------------------------------------------------------------------

def build_control_tower(m, base):
    """Build rear-right ATC/Production Control Tower matching Detail middle right & Hero!"""
    tx, ty, tz = 1.92, 2.92, 2.74

    # 1. Lower Armored Tower Pedestal, Exterior Balcony & Ladder (z = 2.74..3.52)
    base.box(DARK, (tx, ty, tz + .36), (1.58, 1.48, .72), .10)
    base.box(BONE, (tx, ty, tz + .38), (1.42, 1.32, .68), .08)
    base.box(TEAM, (tx, ty, tz + .74), (1.50, 1.40, .14), .04, level=1)
    # Balcony safety handrail framing the front-left corner of tower deck
    for k in range(4):
        base.rod(DARK, (tx - .84 + k * .54, ty - .82, tz + .74),
                 (tx - .84 + k * .54, ty - .82, tz + 1.04), .022, 6, .022, level=1)
    base.rod(STEEL, (tx - .86, ty - .82, tz + 1.04), (tx + .82, ty - .82, tz + 1.04),
             .022, 6, .022, level=1)

    # 2. Flared Panoramic Observation Deck with Glowing Cyan Windows (z = 3.52..4.28)
    slab(base, BONE, (tx, ty, tz + .94), (1.68, 1.56, .28), chamfer=.26, taper=(1.08, 1.08))
    slab(base, INK, (tx, ty, tz + 1.24), (1.82, 1.68, .34), chamfer=.28, taper=(1.04, 1.04))
    slab(base, ACCENT, (tx, ty, tz + 1.24), (1.86, 1.72, .26), chamfer=.28, taper=(1.04, 1.04))
    slab(base, LAMP, (tx, ty, tz + 1.24), (1.83, 1.69, .11), chamfer=.28, level=1)
    # Vertical dark window mullions framing the panoramic glass
    for sx_m in (-.62, 0.0, .62):
        base.box(DARK, (tx + sx_m, ty - .86, tz + 1.24), (.08, .08, .36), level=1)
        base.box(DARK, (tx + sx_m, ty + .86, tz + 1.24), (.08, .08, .36), level=1)

    # Overhanging Ceramic-White Armored Roof Cap + Roof Vent (z = 4.18..4.52)
    slab(base, BONE, (tx, ty, tz + 1.56), (1.96, 1.82, .26), chamfer=.30, taper=(.88, .88))
    slab(base, TEAM, (tx, ty, tz + 1.70), (1.52, 1.40, .08), chamfer=.20, level=1)
    base.box(DARK, (tx, ty + .10, tz + 1.76), (.56, .48, .08), .02, level=1)

    # 3. Spinning Parabolic Radar Dish & Twin Comms Antennas atop Control Tower!
    rx, ry, rz = tx - .46, ty - .26, tz + 1.74
    base.rod(DARK, (rx, ry, rz - .04), (rx, ry, rz + .12), .16, 10, .13)
    dish = m.part('RadarDish', base, (rx, ry, rz + .10))
    dish.rod(STEEL, (rx, ry, rz + .08), (rx, ry, rz + .34), .050, 8, .042)
    dish.rod(DARK, (rx, ry + .06, rz + .40), (rx, ry - .03, rz + .48), .075, 12, .32)
    dish.rod(BONE, (rx, ry - .03, rz + .48), (rx, ry - .16, rz + .58), .34, 12, .30)
    dish.rod(SILVER, (rx, ry - .03, rz + .48), (rx, ry - .08, rz + .53), .26, 12, .24, level=1)
    dish.rod(LAMP, (rx, ry - .28, rz + .68), (rx, ry - .32, rz + .71), .032, 6, .020, level=0)

    for clip, turns in (('idle_loop', 1), ('deploy', 1), ('fold', 1), ('produce_loop', 2)):
        dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * k / 24) for k in range(25)])

    build_antenna(m, base, (tx + .46, ty - .16, tz + 1.74), height=1.12, label='0', beacon=True, sway_deg=3.0)
    build_antenna(m, base, (tx + .24, ty + .36, tz + 1.74), height=.66, label='1', beacon=False, sway_deg=2.5)


# ---------------------------------------------------------------------------
# 3. Four Articulated Interior Robotic Welding Arms (Detail Breakdown top right!)
# ---------------------------------------------------------------------------

def build_four_welding_arms(m, base):
    """Build 4 articulated 3-segment welding arms flanking the open central assembly bay.
      - Mounted at x = ±1.96, y = -0.85 & +1.15, z = 0.42 -> keeps central corridor 100% open!
      - Swings OUTWARD (+s * 34 deg) during 'deploy' to clear wide vehicles rolling out.
      - Reaches INWARD (-s * 14 deg) & flashes 'WeldArc' during 'produce_loop' ONLY!
    """
    arm_specs = [
        ('FL', -1, -.85, 0, '1'),
        ('FR',  1, -.85, 1, '2'),
        ('RL', -1, 1.15, 1, '3'),
        ('RR',  1, 1.15, 0, '4'),
    ]

    for tag, s, ay, grp, sp_idx in arm_specs:
        # Circular armored base pedestal bolted onto inner bay floor curb
        p_mnt = Vector((s * 1.94, ay, .42))
        base.rod(DARK, (p_mnt.x, ay, .30), (p_mnt.x, ay, .52), .26, 10, .22)
        base.rod(TEAM, (p_mnt.x, ay, .46), (p_mnt.x, ay, .56), .20, 10, .18, level=1)

        arm = m.part('WeldArm' + tag, base, tuple(p_mnt))

        v_sh  = Vector((s * 1.94, ay, .62))
        v_elb = Vector((s * 1.80, ay, 1.72))   # Tall outer elbow peak
        v_wrs = Vector((s * 1.32, ay, 1.62))   # Inward wrist joint
        v_tip = Vector((s * 1.06, ay, 1.24))   # Welding plasma torch nozzle aimed at BuildAnchor!

        # 1. Lower Arm Boom (v_sh -> v_elb) + Elbow Drum
        e1, e2, e3 = ortho_basis(v_elb - v_sh, Vector((0, 1, 0)))
        l1 = (v_elb - v_sh).length
        oriented_prism(arm, BONE, (v_sh + v_elb) * .5, e1, e2, e3,
                       [(-l1 * .50, .24, .22), (l1 * .50, .20, .20)], chamfer_ratio=.16)
        arm.rod(DARK, tuple(v_sh + Vector((-s * .10, 0, .10))),
                tuple(v_elb + Vector((-s * .10, 0, -.12))), .052, 8, .048, level=1)
        arm.rod(DARK, (v_elb.x, ay - .16, v_elb.z), (v_elb.x, ay + .16, v_elb.z), .16, 10, .16)
        arm.rod(BONE, (v_elb.x, ay - .18, v_elb.z), (v_elb.x, ay + .18, v_elb.z), .10, 10, .10, level=1)

        # 2. Upper Forearm Reach Boom (v_elb -> v_wrs) + Curved Cyan Hose (Detail top right!)
        e1, e2, e3 = ortho_basis(v_wrs - v_elb, Vector((0, 1, 0)))
        l2 = (v_wrs - v_elb).length
        oriented_prism(arm, BONE, (v_elb + v_wrs) * .5, e1, e2, e3,
                       [(-l2 * .50, .20, .18), (l2 * .50, .16, .16)], chamfer_ratio=.16)
        arm.rod(DARK, (v_wrs.x, ay - .13, v_wrs.z), (v_wrs.x, ay + .13, v_wrs.z), .12, 10, .12, level=1)
        # Signature curved glowing cyan power hose arching over the elbow joint!
        h_pts = [
            v_sh + Vector((s * .06, 0.0, .68)),
            v_elb + Vector((s * .14, 0.0, .16)),
            v_wrs + Vector((s * .04, 0.0, .16)),
        ]
        for h0, h1 in zip(h_pts, h_pts[1:]):
            arm.rod(LAMP, tuple(h0), tuple(h1), .028, 6, .028, level=1)

        # 3. Welding Plasma Torch Barrel & Nozzle (v_wrs -> v_tip)
        e_tip = (v_tip - v_wrs).normalized()
        arm.rod(DARK, tuple(v_wrs - e_tip * .06), tuple(v_wrs + e_tip * .22), .092, 10, .072)
        arm.rod(STEEL, tuple(v_wrs + e_tip * .20), tuple(v_tip), .054, 8, .034)
        arm.rod(LAMP, tuple(v_tip - e_tip * .03), tuple(v_tip + e_tip * .02), .028, 6, .022, level=0)

        m.part(f'WeldSparkPoint{sp_idx}', arm, tuple(v_tip + e_tip * .06))

        # --- Built-In Hidden-at-Rest Plasma Welding Arc ('WeldArcX/Z{tag}') ---
        # Tucked inside solid torch barrel at rest -> shoots +0.44m out of nozzle ONLY in produce_loop!
        a_piv = tuple(v_wrs - e_tip * .14)
        ax_n = m.part('WeldArcX' + tag, arm, a_piv)
        az_n = m.part('WeldArcZ' + tag, ax_n, a_piv)
        az_n.rod(LAMP, tuple(v_wrs - e_tip * .22), tuple(v_wrs + e_tip * .10), .026, 8, .009)
        az_n.rod(ACCENT, tuple(v_wrs - e_tip * .24), tuple(v_wrs + e_tip * .18), .052, 8, .014)
        orb(az_n, ACCENT, tuple(v_wrs + e_tip * .16), .068, 8, level=1)

        a_d = .46
        a_dx = e_tip.x * a_d
        a_dz = e_tip.z * a_d

        # Strictly State-Driven Arm & Arc Motion (ZERO motion in idle_loop!):
        # +s * deg swings arm OUTWARD clear of bay; -s * deg reaches INWARD to weld unit!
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
# Main Ground Unit Factory Assembly
# ---------------------------------------------------------------------------

def build_ground_factory(lod):
    m = Model('GroundFactory', 53, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_factory_courtyard_and_walls(m, base)
    build_control_tower(m, base)
    build_four_welding_arms(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='ground_factory',
        build_fn=build_ground_factory,
        theme=FACTORY_THEME,
        accent_cfg=WELD_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.64, -1, .52)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )