"""Standalone Production Building: Missile Factory (Automated Ordnance & ICBM Assembly Plant).
Strictly aligned to 'Nhà máy sản xuất tên lửa (Missile Factory).png' & '3d.png'.
Features open-top horizontal conveyor assembly hall, 4 articulated welding robot arms,
flashing cyan weld arc, overhead hoist gantry, twin-radar control tower, 4 fuel silos,
bi-parting rollout blast doors, and smooth finished-missile rollout ('deploy').
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward (Rollout Exit), +Z is up. Blender 5, metres.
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

# Clean High-Tech Ordnance Factory palette: ceramic white, royal blue, slate steel & cyan
MFACT_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .31),
    'silver': (.48, .55, .64),
    'bone': (.84, .88, .92),
    'team': (.04, .26, .82),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: intense translucent cyan-white plasma for welding arcs & silo gauges
WELD_PLASMA = {
    'name': 'BS_WeldPlasma',
    'color': (.22, .96, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .54,
    'emission': 3.8,
}
REF_IMAGE = 'Nhà máy sản xuất tên lửa (Missile Factory) 3d.png'

# Dedicated continuous factory production loop
EXTRA_CLIPS = {
    'produce_loop': (236, 48),
}


# ---------------------------------------------------------------------------
# Reusable Sleek Factory Missile Geometry (Detail Breakdown top right)
# ---------------------------------------------------------------------------

def build_factory_missile(part, base_pt, u_fwd, u_right, u_up, scale=1.0, x_fins=True):
    """Build sleek white-and-blue tactical/strategic missile (length = 1.80 * scale)."""
    p0 = Vector(base_pt)
    ef = Vector(u_fwd).normalized()
    er = Vector(u_right).normalized()
    eu = Vector(u_up).normalized()
    sc = scale

    def pt(s):
        return tuple(p0 + ef * (s * sc))

    # Engine nozzle & lower booster ring (s = 0.00 to 0.18)
    part.rod(DARK, pt(0.00), pt(.14), .13 * sc, 10, .09 * sc)
    part.rod(STEEL, pt(.12), pt(.20), .18 * sc, 12, .20 * sc, level=1)
    # Main ceramic-white missile fuselage + royal-blue mid band (s = 0.18 to 1.30)
    part.rod(BONE, pt(.18), pt(.64), .20 * sc, 12, .20 * sc)
    part.rod(TEAM, pt(.64), pt(.74), .208 * sc, 12, .208 * sc)
    part.rod(BONE, pt(.74), pt(1.26), .20 * sc, 12, .195 * sc)
    # Glowing cyan guidance telemetry ring & royal-blue pointed nosecone (s = 1.26 to 1.80)
    part.rod(LAMP, pt(1.25), pt(1.31), .202 * sc, 12, .196 * sc, level=1)
    part.rod(TEAM, pt(1.30), pt(1.62), .192 * sc, 12, .085 * sc)
    part.rod(TEAM, pt(1.60), pt(1.80), .088 * sc, 10, .016 * sc)

    # 4 Swept Stabilizer Tail Fins (45-deg X-fins clear horizontal conveyor beds cleanly!)
    ang0 = (pi / 4) if x_fins else 0.0
    for k in range(4):
        ang = ang0 + k * (pi / 2)
        rad_d = er * cos(ang) + eu * sin(ang)
        tan_d = -er * sin(ang) + eu * cos(ang)
        f_root = p0 + ef * (.34 * sc) + rad_d * (.18 * sc)
        f_tip = p0 + ef * (.22 * sc) + rad_d * (.37 * sc)
        span_v = f_tip - f_root
        span_l = span_v.length
        e_span = span_v.normalized()
        e_chord = tan_d.cross(e_span).normalized()
        if e_chord.dot(ef) < 0:
            e_chord = -e_chord
        oriented_prism(part, TEAM if k % 2 == 0 else DARK, (f_root + f_tip) * .5,
                       e_chord, tan_d, e_span,
                       [(-span_l * .50, .44 * sc, .036 * sc),
                        (span_l * .50, .18 * sc, .022 * sc)],
                       chamfer_ratio=.14, level=1)


# ---------------------------------------------------------------------------
# 1. Open-Top Main Assembly Hall, Arches, Gatehouse & Rollout Ramps
# ---------------------------------------------------------------------------

def build_factory_hull_and_gate(m, base):
    """Build elongated open-top assembly hall, front rollout gate, rear arch & exhaust stacks."""
    # 1. Solid Ground Foundation Slab & Central Open Bay Deck Floor (z = 0.0 to 0.48)
    base.box(DARK, (0.0, .18, .18), (3.88, 5.26, .36), .12)
    base.box(STEEL, (0.0, .20, .40), (3.54, 4.80, .12), .08)
    # Recessed inner assembly bay industrial floor lines + glowing cyan safety tracks
    for s in (-1, 1):
        base.box(LAMP, (s * .52, .22, .468), (.055, 3.84, .018), level=1)
        base.box(DARK, (s * .88, .22, .465), (.44, 3.60, .02), level=1)

    # 2. Left & Right Armored Perimeter Side Walls of the Open Hall (x = ±1.72, y = -1.65..+2.35)
    for s in (-1, 1):
        wx = s * 1.72
        base.box(DARK, (wx, .36, .66), (.38, 4.10, .48), .05)
        base.box(BONE, (wx, .36, 1.32), (.36, 4.04, .92), .06, bevel=.025)
        base.box(TEAM, (wx, .36, 1.78), (.40, 4.08, .14), .04)
        # Inner wall recessed glowing cyan light strips & tech panels (Iso View!)
        for dy_l in (-.90, .20, 1.30):
            base.box(DARK, (wx - s * .17, dy_l, 1.24), (.06, .74, .28), .02, level=1)
            base.box(LAMP, (wx - s * .195, dy_l, 1.32), (.025, .56, .065), level=0)
        # Outer wall vertical structural ribs
        for dy_r in (-1.10, -.10, .90, 1.90):
            base.box(STEEL, (wx + s * .19, dy_r, 1.12), (.12, .22, 1.28), .03, level=1)

    # Overhead Longitudinal Steel Truss Girder running along Left Interior Wall (Iso View!)
    base.box(DARK, (-1.42, .36, 1.96), (.18, 3.86, .22), .03, level=1)
    for k in range(7):
        ky = -1.32 + k * .56
        base.rod(STEEL, (-1.42, ky, 1.86), (-1.42, ky + .48, 2.06), .028, 6, .028, level=0)
        base.rod(STEEL, (-1.42, ky, 2.06), (-1.42, ky + .48, 1.86), .028, 6, .028, level=0)

    # 3. Iconic Front & Rear Beveled White-and-Blue Gantry Arches spanning the Open Hall!
    for ay, is_rear in ((-1.56, False), (2.28, True)):
        # Heavy side vertical arch columns
        for s in (-1, 1):
            base.box(BONE, (s * 1.74, ay, 1.34), (.46, .52, 1.96), .06)
            base.box(TEAM, (s * 1.74, ay - (.24 if not is_rear else -.24), 1.34),
                     (.48, .14, 1.98), .04, level=1)
            # Outer arch cyan status light bars (Front & Iso Views)
            base.box(LAMP, (s * 1.97, ay, 1.38), (.03, .16, .18), level=0)
        # Angled chamfered arch shoulder knees + top horizontal bridge beam (z = 2.04..2.46)
        for s in (-1, 1):
            slab(base, BONE, (s * 1.38, ay, 2.16), (.72, .48, .44), rot=(0, -s * 34, 0), chamfer=.06)
            slab(base, TEAM, (s * 1.38, ay, 2.34), (.74, .50, .14), rot=(0, -s * 34, 0), chamfer=.03)
        base.box(BONE, (0.0, ay, 2.32), (2.28, .48, .36), .06)
        base.box(TEAM, (0.0, ay, 2.50), (2.34, .52, .14), .04)
        base.box(DARK, (0.0, ay, 2.12), (2.18, .42, .10), .02, level=1)

    # 4. Rear Enclosed Fabrication Bulkhead, Recessed Rear Tunnel & Twin Exhaust Chimneys (+Y)
    base.box(BONE, (0.0, 2.74, 1.32), (3.56, .88, 1.94), .10, bevel=.03)
    base.box(TEAM, (0.0, 2.74, 2.28), (3.16, .76, .18), .06, level=1)
    # Recessed dark rear interior tunnel mouth where new missiles enter the conveyor!
    base.box(INK, (0.0, 2.32, 1.06), (1.76, .22, 1.18), .06)
    base.box(DARK, (0.0, 2.26, 1.66), (1.94, .26, .16), .04, level=1)
    base.box(LAMP, (0.0, 2.20, 1.60), (1.42, .05, .06), level=0)

    # Twin Cylindrical Industrial Exhaust Chimneys on Rear Roof with Glowing Cyan Rings!
    for sx_c in (.66, 1.04):
        base.rod(DARK, (sx_c, 2.74, 2.26), (sx_c, 2.74, 2.42), .22, 10, .18, level=1)
        base.rod(STEEL, (sx_c, 2.74, 2.40), (sx_c, 2.74, 3.06), .16, 10, .13)
        base.rod(LAMP, (sx_c, 2.74, 2.74), (sx_c, 2.74, 2.82), .152, 10, .148, level=1)
        base.rod(INK, (sx_c, 2.74, 3.02), (sx_c, 2.74, 3.08), .105, 8, .10, level=0)
    # Rear roof vent louver
    base.box(DARK, (-.64, 2.74, 2.36), (.74, .44, .10), .03, level=1)
    for k in range(4):
        base.box(STEEL, (-.88 + k * .16, 2.74, 2.42), (.07, .34, .03), level=0)

    # Rear Exterior Heavy Boiler/Generator Unit & Curved Coolant Pipes (Back View of 3d.png!)
    base.box(BONE, (-.18, 3.46, .78), (2.24, .76, .98), .10, bevel=.025)
    base.box(DARK, (-.78, 3.46, 1.30), (.78, .44, .10), .03, level=1)
    base.box(STEEL, (.76, 3.74, .46), (.96, .58, .72), .06, level=1)
    for px_b in (.46, .82):
        base.rod(DARK, (px_b, 3.16, 1.36), (px_b, 3.72, 1.36), .085, 8, .085, level=1)
        base.rod(DARK, (px_b, 3.72, 1.36), (px_b, 3.72, .78), .085, 8, .085, level=1)
    for px_l in (-.84, -.58):
        base.rod(DARK, (px_l, 3.74, .68), (px_l, 3.96, .68), .07, 8, .07, level=0)
        base.rod(DARK, (px_l, 3.96, .68), (px_l, 3.96, .08), .07, 8, .07, level=0)

    # 5. Front Armored Rollout Gatehouse, Bi-Parting Blast Doors & Rollout Rails (-Y Front!)
    # Wide piers x in [-1.86, -0.62] and [+0.62, +1.86] cleanly house the retracted blast doors!
    for s in (-1, 1):
        base.box(BONE, (s * 1.24, -2.14, .98), (1.24, .76, 1.56), .08, bevel=.025)
        base.box(TEAM, (s * 1.24, -2.14, 1.72), (1.16, .68, .14), .04, level=1)
        base.box(DARK, (s * .68, -2.26, 1.06), (.16, .58, 1.18), .03)
        # Compact side ordnance-crate chute openings on the lower front face of each pier!
        base.box(INK, (s * 1.24, -2.48, .44), (.54, .16, .52), .03, level=1)
        base.box(LAMP, (s * 1.24, -2.52, .72), (.46, .04, .05), level=0)
        # Sloped side steel crate ramps extending outward to y = -3.32 (matches Hero & Front Views!)
        slab(base, STEEL, (s * 1.24, -2.92, .14), (.58, .88, .12), rot=(-16, 0, 0), chamfer=.03)
        slab(base, DARK, (s * 1.24, -2.92, .20), (.42, .82, .03), rot=(-16, 0, 0), level=1)
        # Small yellow-cyan curb posts flanking outer ramps
        base.box(TEAM, (s * 1.56, -3.14, .14), (.12, .56, .18), .02, level=1)
        base.box(LAMP, (s * 1.56, -3.14, .24), (.06, .34, .03), level=0)

    # Overhead Front Gatehouse Lintel Header spanning center missile rollout bay (x in [-0.62, +0.62])
    base.box(BONE, (0.0, -2.14, 1.74), (1.58, .78, .38), .07)
    base.box(TEAM, (0.0, -2.14, 1.90), (1.36, .66, .10), .04, level=1)
    base.box(DARK, (0.0, -2.46, 1.62), (1.32, .20, .14), .03)
    # Bright cyan overhead rollout bay beacon bar (Front & Iso Views!)
    base.box(LAMP, (0.0, -2.54, 1.62), (1.04, .06, .09))

    # Central Horizontal Armored Rollout Rail Deck extending out to y = -3.72 for finished missile!
    base.box(DARK, (0.0, -3.02, .26), (1.16, 1.48, .52), .05)
    base.box(STEEL, (0.0, -3.02, .54), (1.02, 1.44, .08), .03)
    # Glowing cyan rollout guide rails + translucent holographic scan field at the gate exit!
    for s in (-1, 1):
        base.box(TEAM, (s * .52, -3.04, .59), (.12, 1.44, .08), .02, level=1)
        base.box(LAMP, (s * .42, -3.04, .60), (.05, 1.38, .03), level=1)
    base.box(ACCENT, (0.0, -2.50, 1.06), (1.14, .04, .98), level=0)  # Thin cyan gate energy curtain

    # Bi-Parting Armored Missile Rollout Blast Doors (slide ±0.60m cleanly into side piers!)
    for s, label in ((-1, 'L'), (1, 'R')):
        door = m.part('MainDoor' + label, base, (s * .31, -2.26, 1.06))
        door.box(DARK, (s * .31, -2.26, 1.06), (.61, .16, .98), .025)
        door.box(STEEL, (s * .31, -2.33, 1.06), (.50, .06, .84), .02, level=1)
        door.box(TEAM, (s * .31, -2.36, 1.06), (.46, .04, .22), .015, level=1)
        door.box(LAMP, (s * .31, -2.38, 1.06), (.34, .025, .055), level=0)

        door.motion('deploy', 'x', [(0, 0), (.12, s * .10), (.34, s * .59), (.44, s * .60), (1, s * .60)])
        door.motion('fold', 'x', [(0, s * .60), (.28, s * .60), (.78, s * .04), (1, 0)])
        door.motion('fire_ground', 'x', [(0, 0), (.25, s * .60), (.75, s * .60), (1, 0)])

    # Animated Front Ordnance Crates gliding down the twin flanking side ramps!
    for s, label, delay in ((-1, 'L', 0.0), (1, 'R', .45)):
        cx = s * 1.24
        crate = m.part('Crate' + label, base, (cx, -2.62, .44))
        crate.box(BONE, (cx, -2.62, .44), (.32, .34, .26), .03)
        crate.box(TEAM, (cx, -2.62, .57), (.24, .26, .04), .01, level=1)
        crate.box(DARK, (cx, -2.62, .44), (.34, .08, .28), .01, level=0)
        # Smooth slide forward-down along side chute during produce_loop & deploy!
        crate.motion('produce_loop', 'y', [
            (0.0, 0.0), (delay, 0.0) if delay else (.05, -.02),
            (min(.92, delay + .42), -.54), (1.0, 0.0),
        ])
        crate.motion('deploy', 'y', [(0, 0), (.28, 0), (.76, -.54), (1, -.54)])
        crate.motion('fold', 'y', [(0, -.54), (.50, -.12), (1, 0)])

    # Godot Reference Markers for VFX Sparks, Exhaust Steam & Finished Missile Rollout!
    m.part('WeldSparkPoint', m.root, (0.0, -.36, 1.14))
    m.part('ExhaustStackL', m.root, (.66, 2.74, 3.12))
    m.part('ExhaustStackR', m.root, (1.04, 2.74, 3.12))
    m.part('SpawnPoint', m.root, (0.0, -2.45, .94))
    m.part('DeployExit', m.root, (0.0, -3.55, .94))


# ---------------------------------------------------------------------------
# 2. Central Conveyor Line, 2 Assembly Missiles, 4 Weld Arms & Overhead Crane
# ---------------------------------------------------------------------------

def build_assembly_line_and_arms(m, base):
    """Build central horizontal missile conveyor, 4 welding arms, flashing weld arc & hoist."""
    # 1. Long Central Conveyor Track with Side Rollers (Detail Breakdown top right!)
    base.box(DARK, (0.0, .24, .56), (.84, 4.18, .18), .04)
    base.box(STEEL, (0.0, .24, .66), (.66, 4.12, .05), .02)
    for k in range(13):
        ry = -1.64 + k * .315
        base.rod(SILVER, (-.43, ry, .55), (.43, ry, .55), .055, 8, .055, level=1)
        base.box(DARK, (0.0, ry, .69), (.58, .08, .03), level=0)

    # 2. Rear Assembly Missile (emerging from rear bay under Overhead Hoist Crane!)
    # Base nozzle at y = +2.10, pointing toward -Y (nose at y = +0.30, center at y = +1.20)
    rear_m = m.part('RearMissile', base, (0.0, 1.20, .94))
    build_factory_missile(rear_m, (0.0, 2.10, .94), (0, -1, 0), (1, 0, 0), (0, 0, 1),
                          scale=1.0, x_fins=True)
    # Cradle carriage beneath rear missile
    rear_m.box(DARK, (0.0, 1.20, .71), (.52, .88, .08), .02, level=1)
    rear_m.motion('produce_loop', 'y', [(0, .22), (.25, .12), (.55, -.08), (.80, -.08), (1, .22)])
    rear_m.motion('deploy', 'y', [(0, 0), (.30, 0), (.82, -.52), (1, -.52)])
    rear_m.motion('fold', 'y', [(0, -.52), (.45, -.52), (.90, 0), (1, 0)])

    # 3. Front Finished Output Missile (welded in middle -> ROLLS OUT of front gate on 'deploy'!)
    # Base nozzle at y = +0.26, pointing toward -Y (nose at y = -1.54, center at y = -0.64)
    out_m = m.part('OutputMissile', base, (0.0, -.64, .94))
    build_factory_missile(out_m, (0.0, .26, .94), (0, -1, 0), (1, 0, 0), (0, 0, 1),
                          scale=1.0, x_fins=True)
    out_m.box(DARK, (0.0, -.64, .71), (.52, .94, .08), .02, level=1)
    # Subtle indexing advance during production, then dramatic smooth rollout (-2.28m) on 'deploy'!
    out_m.motion('produce_loop', 'y', [(0, .14), (.32, 0.0), (.85, 0.0), (1, .14)])
    out_m.motion('deploy', 'y', [(0, 0), (.24, 0), (.42, -.32), (.84, -2.28), (1, -2.28)])
    out_m.motion('fold', 'y', [(0, -2.28), (.16, -2.28), (.38, 0), (1, 0)])
    out_m.motion('fire_ground', 'y', [(0, 0), (.30, -.85), (.70, -.85), (1, 0)])

    # 4. Overhead Hoist Crane Gantry suspended beneath the Rear Arch (Iso & Front Views!)
    crane = m.part('OverheadCrane', base, (0.0, 1.56, 2.02))
    crane.box(DARK, (0.0, 1.56, 2.02), (.46, .34, .22), .03)
    crane.box(TEAM, (0.0, 1.56, 2.04), (.50, .18, .12), .02, level=1)
    # Hanging steel hoist cable & claw clamp hovering above RearMissile!
    crane.rod(SILVER, (0.0, 1.56, 1.92), (0.0, 1.56, 1.32), .022, 6, .022, level=1)
    crane.box(DARK, (0.0, 1.56, 1.28), (.22, .18, .12), .02, level=1)
    for sx in (-1, 1):
        crane.rod(STEEL, (sx * .09, 1.56, 1.24), (sx * .18, 1.56, 1.12), .024, 6, .016, level=0)
    # Slides back & forth along rear assembly bay during production
    waves(crane, 'idle_loop', 'y', .06)
    crane.motion('produce_loop', 'y', [(0, .28), (.35, -.28), (.70, -.12), (1, .28)])
    crane.motion('deploy', 'y', [(0, 0), (.45, -.38), (1, -.38)])
    crane.motion('fold', 'y', [(0, -.38), (.65, 0), (1, 0)])

    # 5. Four Articulated Industrial Robotic Welding Arms flanking the Conveyor Line!
    # Mounted cleanly at x = ±1.32, z = 0.94 so pure single-axis 'ry' pitches them straight IN/OUT!
    arm_specs = [
        (-1, -.56, 'FL', 0.0),
        (1,  -.42, 'FR', .25),
        (-1,  .62, 'RL', .50),
        (1,   .74, 'RR', .75),
    ]
    for s, ay, tag, phase in arm_specs:
        px, py, pz = s * 1.32, ay, .94
        # Heavy circular industrial robot pedestal bolted onto bay floor
        base.rod(DARK, (px, py, .46), (px, py, .86), .22, 10, .18)
        base.rod(BONE, (px, py, .60), (px, py, .94), .19, 10, .16, level=1)
        base.rod(TEAM, (px, py, .84), (px, py, .94), .20, 10, .18, level=1)

        arm = m.part('WeldArm' + tag, base, (px, py, pz))
        p0 = Vector((px, py, pz))
        p1 = Vector((s * 1.10, py, 1.62))   # Tall elbow knuckle
        p2 = Vector((s * .50,  py, 1.48))   # Wrist reaching over missile
        p3 = Vector((s * .28,  py, 1.24))   # Laser welder nozzle hovering cleanly above missile!

        # Lower boom
        arm.rod(BONE, tuple(p0), tuple(p1), .095, 8, .082)
        arm.rod(DARK, (p1.x, py - .10, p1.z), (p1.x, py + .10, p1.z), .11, 10, .11)
        arm.rod(STEEL, (p1.x, py - .115, p1.z), (p1.x, py + .115, p1.z), .068, 8, .068, level=1)
        # Upper boom
        arm.rod(BONE, tuple(p1), tuple(p2), .078, 8, .066)
        arm.rod(TEAM, tuple(p1 + (p2 - p1) * .25), tuple(p1 + (p2 - p1) * .70), .086, 8, .078, level=1)
        # Wrist & glowing cyan laser welding emitter tip!
        arm.rod(DARK, tuple(p2), tuple(p3), .054, 8, .032)
        arm.rod(LAMP, tuple(p3), tuple(p3 + (Vector((0, py, 1.10)) - p3) * .36),
                .020, 6, .010, level=0)

        # Single-axis 'ry' animations (verified: -s * +deg pitches DOWN/IN; s * +deg retracts UP/OUT!)
        waves(arm, 'idle_loop', 'ry', -s * 2.0, phase=phase)
        # Staggered energetic welding dips onto the missile during produce_loop!
        t1 = (phase + .15) % 1.0
        t2 = (phase + .40) % 1.0
        t3 = (phase + .65) % 1.0
        arm.motion('produce_loop', 'ry', sorted([
            (0.0, s * 6.0),
            (t1, -s * 8.5),
            (t2, s * 10.0),
            (t3, -s * 8.0),
            (1.0, s * 6.0),
        ], key=lambda k: k[0]))
        # Retract high and clear of central track during 'deploy' rollout!
        arm.motion('deploy', 'ry', [(0, 0), (.18, s * 26), (.84, s * 28), (1, s * 28)])
        arm.motion('fold', 'ry', [(0, s * 28), (.35, s * 28), (.82, s * 2), (1, 0)])
        arm.motion('fire_ground', 'ry', [(0, 0), (.25, -s * 9), (.75, s * 12), (1, 0)])

    # 6. Dynamic Flashing Cyan Welding Arc ('WeldArc' — hidden inside base at rest, flashes in produce_loop!)
    # Built at z = 0.18 (completely concealed inside opaque z=0.0..0.44 foundation!)
    arc = m.part('WeldArc', base, (0.0, -.48, .18))
    orb(arc, LAMP, (0.0, -.48, .18), .095, 8)
    orb(arc, ACCENT, (0.0, -.48, .18), .195, 10)
    # Star-shaped plasma spark rays around weld flash (LOD 0)
    for k in range(4):
        ang = k * pi / 4
        dx, dy = .26 * cos(ang), .26 * sin(ang)
        arc.rod(ACCENT, (-dx, -.48 - dy, .18), (dx, -.48 + dy, .18), .018, 4, .012, level=0)
    # Pops up +0.98m (right onto z = 1.16 missile seam!) flashing vividly during produce_loop!
    arc.motion('produce_loop', 'z', [
        (0.00, 0.0), (.10, 0.0), (.14, .98), (.24, .96), (.28, 0.0),
        (.44, 0.0), (.48, .98), (.58, .95), (.62, 0.0),
        (.76, 0.0), (.80, .98), (.90, .96), (.94, 0.0), (1.00, 0.0),
    ])

    # 7. Interior Staging Racks: Standing Vertical Missiles & Supply Crates inside Bay Corners (Iso View!)
    # Rear-left interior standing missiles
    for my in (1.72, 1.24):
        build_factory_missile(base, (-1.16, my, .48), (0, 0, 1), (1, 0, 0), (0, 1, 0),
                              scale=.76, x_fins=False)
    # Rear-right interior 3 smaller standing ordnance canisters + crate stack
    for my in (1.58, 1.18, .78):
        build_factory_missile(base, (1.18, my, .48), (0, 0, 1), (1, 0, 0), (0, 1, 0),
                              scale=.56, x_fins=False)
    base.box(STEEL, (1.16, -.02, .64), (.38, .44, .32), .03, level=1)
    base.box(BONE, (1.16, -.02, .90), (.30, .34, .22), .03, level=1)


# ---------------------------------------------------------------------------
# 3. Command & Twin-Radar Control Tower (Rear-Left, -X, +Y; Detail Breakdown!)
# ---------------------------------------------------------------------------

def build_control_tower(m, base):
    """Tall armored control tower (-X, +Y) with balcony, ladder, cyan windows & 2 spinning radars."""
    tx, ty = -2.42, 1.72

    # 1. Heavy Tower Shaft & Rear-Left Industrial Foundation (z = 0.0 to 3.04)
    base.box(DARK, (tx, ty, .26), (1.36, 1.36, .52), .10)
    base.box(BONE, (tx, ty, 1.66), (1.06, 1.06, 2.38), .10, bevel=.025)
    base.box(TEAM, (tx, ty, 2.66), (1.12, 1.12, .22), .06, level=1)
    # Ground-level armored entry door & external access ladder climbing to balcony (Detail Breakdown!)
    base.box(DARK, (tx, ty - .54, .66), (.42, .06, .66), .02, level=1)
    for r_idx in range(9):
        base.box(STEEL, (tx + .54, ty - .24, .62 + r_idx * .26), (.06, .28, .03), level=0)
    for dy_l in (-.38, -.10):
        base.rod(DARK, (tx + .55, ty + dy_l, .52), (tx + .55, ty + dy_l, 2.94), .024, 6, .024, level=1)

    # 2. Wrap-Around Catwalk Balcony Platform & Railings (z = 2.86 to 3.24)
    base.box(DARK, (tx, ty, 2.90), (1.58, 1.58, .12), .08)
    for rx, ry, wr, dr in (
        (tx, ty - .76, 1.54, .04), (tx, ty + .76, 1.54, .04),
        (tx - .76, ty, .04, 1.54), (tx + .76, ty, .04, 1.54),
    ):
        base.box(STEEL, (rx, ry, 3.20), (wr, dr, .04), level=1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            base.rod(DARK, (tx + sx * .75, ty + sy * .75, 2.94),
                     (tx + sx * .75, ty + sy * .75, 3.22), .026, 6, .024, level=1)

    # 3. Flared Observation Bridge with Glowing Cyan Panoramic Windows (z = 3.04 to 4.18)
    slab(base, BONE, (tx, ty, 3.24), (1.28, 1.28, .36), chamfer=.22, taper=(1.18, 1.18))
    # Bright cyan wrap-around control-room window band framed by dark mullions!
    slab(base, LAMP, (tx, ty, 3.58), (1.42, 1.42, .32), chamfer=.24, taper=(1.06, 1.06))
    slab(base, ACCENT, (tx, ty, 3.58), (1.46, 1.46, .26), chamfer=.24, taper=(1.06, 1.06), level=0)
    for ang_m in (0, 90, 180, 270, 45, 135, 225, 315):
        a = radians(ang_m)
        base.box(DARK, (tx + .71 * cos(a), ty + .71 * sin(a), 3.58), (.07, .07, .34), level=1)
    # Overhanging Ceramic-White & Royal-Blue Tower Roof Cap
    slab(base, BONE, (tx, ty, 3.92), (1.62, 1.62, .26), chamfer=.28, taper=(.88, .88))
    slab(base, TEAM, (tx, ty, 4.06), (1.30, 1.30, .09), chamfer=.20, level=1)
    base.box(DARK, (tx, ty - .16, 4.16), (.42, .34, .12), .03, level=1)

    # 4. Twin Continuously Spinning Parabolic Radar Dishes atop Tower Roof (Iso & 3d.png!)
    for sx, sy, label, direction in ((-.36, -.12, 'L', 1), (.38, .16, 'R', -1)):
        rx, ry, rz = tx + sx, ty + sy, 4.14
        base.rod(DARK, (rx, ry, 4.06), (rx, ry, 4.18), .12, 10, .10)
        radar = m.part('RadarDish' + label, base, (rx, ry, rz))
        radar.rod(STEEL, (rx, ry, 4.16), (rx, ry, 4.38), .052, 8, .044)
        p_back = (rx, ry + .06, 4.44)
        p_mid = (rx, ry - .02, 4.50)
        p_rim = (rx, ry - .13, 4.60)
        p_tip = (rx, ry - .26, 4.70)
        radar.rod(DARK, p_back, p_mid, .068, 12, .26)
        radar.rod(BONE, p_mid, p_rim, .28, 12, .24)
        radar.rod(SILVER, p_mid, (rx, ry - .07, 4.55), .22, 12, .20, level=1)
        radar.rod(STEEL, p_mid, p_tip, .022, 6, .012, level=1)
        radar.rod(LAMP, p_tip, (rx, ry - .29, 4.73), .030, 6, .018, level=0)

        for clip, turns in (('idle_loop', 1), ('produce_loop', 2), ('deploy', 1), ('fold', 1)):
            radar.motion(clip, 'rz', [(k / 24, 360.0 * turns * direction * k / 24) for k in range(25)])

    # 5. Twin Tall Comms Antenna Spires with Cyan Tips (reaching z = 5.56m!)
    for ax, ay, h_s in ((tx + .06, ty + .24, 1.42), (tx - .14, ty + .34, .92)):
        base.rod(DARK, (ax, ay, 4.10), (ax, ay, 4.10 + h_s), .028, 6, .012, level=1)
        orb(base, LAMP, (ax, ay, 4.12 + h_s), .040, 6, level=0)

    # Small cylindrical stabilizer tank right in front of tower base feeding into rear-left wall!
    base.rod(BONE, (tx + .16, .88, .12), (tx + .16, .88, 1.48), .34, 12, .34)
    base.rod(TEAM, (tx + .16, .88, .54), (tx + .16, .88, .68), .36, 12, .36, level=1)
    base.rod(BONE, (tx + .16, .88, 1.46), (tx + .16, .88, 1.66), .33, 12, .22)
    base.rod(DARK, (tx + .16, 1.20, 1.48), (tx + .16, 1.62, 1.48), .09, 8, .09, level=1)


# ---------------------------------------------------------------------------
# 4. External Propellant Storage Silos, Support Generators & Staging Missiles
# ---------------------------------------------------------------------------

def build_propellant_silo(base, pos, radius=.46, height=1.54):
    """Modular hexagonal/cylindrical propellant silo (Detail Breakdown bottom right of 3d.png)."""
    cx, cy, cz = pos
    # Dark pedestal collar & 3 curved bottom feed pipes
    base.rod(DARK, (cx, cy, cz), (cx, cy, cz + .20), radius * 1.06, 12, radius * 1.02)
    # Main ceramic-white faceted octagonal/cylindrical storage drum
    base.rod(BONE, (cx, cy, cz + .18), (cx, cy, cz + height), radius, 8, radius)
    # Lower & upper royal-blue structural containment rings
    base.rod(TEAM, (cx, cy, cz + .26), (cx, cy, cz + .40), radius * 1.04, 8, radius * 1.04, level=1)
    base.rod(TEAM, (cx, cy, cz + height - .22), (cx, cy, cz + height - .08),
             radius * 1.04, 8, radius * 1.04, level=1)
    # Beveled white cap + glowing cyan circular skylight hatch on top!
    base.rod(BONE, (cx, cy, cz + height), (cx, cy, cz + height + .18), radius, 8, radius * .72)
    base.rod(LAMP, (cx, cy, cz + height + .15), (cx, cy, cz + height + .21), radius * .54, 10, radius * .50)
    base.rod(ACCENT, (cx, cy, cz + height + .18), (cx, cy, cz + height + .24), radius * .44, 10, radius * .40, level=0)
    # Vertical glowing cyan propellant level gauge window on outward-facing flank!
    sx = -1 if cx < 0 else 1
    base.box(DARK, (cx + sx * (radius - .02), cy, cz + height * .56), (.08, .20, height * .46), .02, level=1)
    base.box(LAMP, (cx + sx * (radius + .01), cy, cz + height * .56), (.04, .12, height * .38), level=1)
    base.box(ACCENT, (cx + sx * (radius + .03), cy, cz + height * .56), (.03, .14, height * .40), level=0)


def build_flank_silos_and_generators(base):
    """Build left elevated dual tall silos + standing missiles, and right silos + pump houses."""
    # --- A. LEFT FLANK (-X): Elevated Steel Girder Deck + 2 Tall Silos + 2 Standing Missiles ---
    gx = -2.62
    # Heavy elevated dark steel girder platform (z = 0.0 to 0.88) matching Side & Front Views!
    base.box(DARK, (gx, -.58, .82), (1.36, 2.38, .16), .04)
    for px in (-3.22, -2.02):
        for py in (-1.66, -.58, .50):
            base.box(DARK, (px, py, .42), (.14, .14, .84), .02)
    # Cross-bracing steel struts under elevated silo deck (Side View!)
    for py0, py1 in ((-1.66, -.58), (-.58, .50)):
        base.rod(STEEL, (-3.22, py0, .08), (-3.22, py1, .76), .036, 6, .036, level=1)
        base.rod(STEEL, (-3.22, py1, .08), (-3.22, py0, .76), .036, 6, .036, level=1)

    # 2 Tall Propellant Storage Silos sitting atop the elevated steel deck (z = 0.90 to 2.66!)
    for sy in (-1.14, -.04):
        build_propellant_silo(base, (gx, sy, .90), radius=.48, height=1.56)
        # Curved heavy feed pipe connecting each tall silo into the main factory hall
        base.rod(DARK, (gx + .44, sy, 1.38), (-1.88, sy, 1.38), .095, 8, .095, level=1)

    # 2 Iconic Vertical Ready-to-Ship Missiles standing outside Front-Left corner (Iso & Front Views!)
    for mx in (-2.94, -2.44):
        build_factory_missile(base, (mx, -2.18, .04), (0, 0, 1), (1, 0, 0), (0, 1, 0),
                              scale=.76, x_fins=False)

    # --- B. RIGHT FLANK (+X): 2 Shorter Silos, Rear Pump House & Front Transformer Box ---
    # 1. Rear-Right Pump / Generator Module (+X, +Y; Iso & Back Views)
    base.box(DARK, (2.48, 1.56, .20), (1.28, 1.48, .40), .08)
    base.box(BONE, (2.48, 1.56, .76), (1.16, 1.36, .76), .09, bevel=.025)
    base.box(TEAM, (2.48, 1.56, 1.14), (.94, 1.06, .10), .04, level=1)
    base.box(DARK, (2.48, 1.56, 1.20), (.68, .72, .06), .02, level=1)
    base.box(LAMP, (3.07, 1.56, .88), (.03, .54, .09), level=0)
    # Twin rooftop coolant cubes & connecting pipes into right wall
    for dy_c in (1.06, 1.44):
        base.box(STEEL, (2.16, dy_c, 1.24), (.34, .30, .26), .03, level=1)
    for dy_p in (1.22, 1.78):
        base.rod(DARK, (1.88, dy_p, 1.02), (2.22, dy_p, 1.02), .08, 8, .08, level=1)

    # 2. Mid-Right Twin Compact Propellant Silos (+X, y = +0.26 and -0.66)
    for sy in (.26, -.66):
        build_propellant_silo(base, (2.46, sy, .04), radius=.40, height=1.18)
        base.rod(DARK, (2.08, sy, .42), (1.86, sy, .42), .08, 8, .08, level=1)
        base.rod(DARK, (2.82, sy, .34), (2.98, sy, .34), .065, 6, .065, level=0)
        base.rod(DARK, (2.98, sy, .34), (2.98, sy, .04), .065, 6, .065, level=0)

    # 3. Front-Right Power Transformer / Cooler Box (+X, -Y; Iso & Front Views)
    base.box(DARK, (2.26, -1.62, .18), (.88, .86, .36), .06)
    base.box(BONE, (2.26, -1.62, .60), (.78, .76, .54), .07, bevel=.02)
    base.box(DARK, (2.66, -1.56, .52), (.06, .48, .36), .02, level=1)
    base.box(LAMP, (2.26, -2.01, .68), (.34, .03, .06), level=0)
    for dy_t in (-1.78, -1.46):
        base.rod(DARK, (1.88, dy_t, .94), (2.26, dy_t, .94), .075, 8, .075, level=1)
        base.rod(DARK, (2.26, dy_t, .94), (2.26, dy_t, .82), .075, 8, .075, level=1)


# ---------------------------------------------------------------------------
# Main Missile Factory Assembly
# ---------------------------------------------------------------------------

def build_missile_factory(lod):
    m = Model('MissileFactory', 33, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_factory_hull_and_gate(m, base)
    build_assembly_line_and_arms(m, base)
    build_control_tower(m, base)
    build_flank_silos_and_generators(base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='missile_factory',
        build_fn=build_missile_factory,
        theme=MFACT_THEME,
        accent_cfg=WELD_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=2.8,
        cam_views=[('hero', (.68, -1, .56)), ('front', (0, -1, .10)),
                   ('side', (-1, 0, .10)), ('back', (0, 1, .10))],
        extra_clips=EXTRA_CLIPS,
    )