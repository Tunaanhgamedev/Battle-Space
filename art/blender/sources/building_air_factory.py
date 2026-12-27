"""Standalone Production Building: Air Factory (Automated VTOL & Fighter Hangar).
Strictly aligned to 'Nhà máy tạo máy bay lính trên không (Air Factory).jpg' & '3d.png'.
Produces all aerial units (Falcon, Drone, VTOL Aerial Strike Mecha, Heavy Gunship Drone).
Features open-top twin-arch hangar bay, 4 articulated welding arms, flashing weld arc,
extended lit runway with folding blast deflectors, animated VTOL fighter takeoff ('deploy'),
tall ATC radar tower, 2x2 solar array, and roof lattice crane.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward (Runway Takeoff Exit), +Z is up. Blender 5, metres.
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

# Crisp Aerospace Hangar palette: ceramic white, cobalt blue, tarmac dark & cyan runway LEDs
AIR_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .56, .65),
    'bone': (.84, .88, .92),
    'team': (.04, .27, .84),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: translucent radiant cyan-blue plasma for weld arcs, jet plumes & ATC glass
AIR_PLASMA = {
    'name': 'BS_AirPlasma',
    'color': (.16, .94, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .52,
    'emission': 3.5,
}
REF_IMAGE = 'Nhà máy tạo máy bay  lính trên không (Air Factory) 3d.png'

# Dedicated continuous aircraft manufacturing loop
EXTRA_CLIPS = {
    'produce_loop': (236, 48),
}


# ---------------------------------------------------------------------------
# 1. Open-Top Twin-Arch Hangar Hall, Extended Runway & Side Logistics Bay
# ---------------------------------------------------------------------------

def build_hangar_and_runway(m, base):
    """Build twin-arch open hangar hall, runway apron, folding blast deflectors & side ramp."""
    # 1. Main Hangar Foundation Slab & Inner Assembly Deck (z = 0.0 to 0.26)
    base.box(DARK, (0.0, .28, .13), (4.64, 4.38, .26), .12)
    base.box(STEEL, (0.0, .24, .25), (4.06, 3.84, .06), .06)
    # Recessed inner hangar guidance strips & hazard thresholds
    for s in (-1, 1):
        base.box(LAMP, (s * 1.18, -.08, .285), (.06, 3.10, .018), level=1)
        base.box(DARK, (s * 1.48, .06, .285), (.34, 2.94, .020), level=1)

    # 2. Left & Right Lower Hangar Side Walls + Interior Equipment Bays (x = ±2.06)
    for s in (-1, 1):
        wx = s * 2.06
        base.box(DARK, (wx, .28, .54), (.54, 3.84, .56), .06)
        base.box(BONE, (wx, .28, 1.32), (.50, 3.74, 1.08), .08, bevel=.025)
        base.box(TEAM, (wx, .28, 1.88), (.54, 3.78, .14), .04)
        # Interior wall recessed glowing cyan light strips & storage crates (Hero View!)
        for dy_l in (-.72, .38, 1.24):
            base.box(DARK, (wx - s * .25, dy_l, 1.22), (.06, .68, .32), .02, level=1)
            base.box(LAMP, (wx - s * .275, dy_l, 1.32), (.024, .50, .065), level=0)
        # Interior crate stacks neatly tucked against left/right bay walls (cleared of jet wings!)
        base.box(STEEL, (s * 1.66, .92, .46), (.32, .56, .36), .03, level=1)
        base.box(BONE, (s * 1.68, .92, .74), (.26, .42, .22), .02, level=0)

        # Overhead Longitudinal Steel Truss Girders framing the open rectangular skylight!
        base.box(DARK, (s * 1.64, .18, 2.12), (.16, 3.36, .22), .03, level=1)
        for k in range(6):
            ky = -1.30 + k * .56
            base.rod(STEEL, (s * 1.64, ky, 2.02), (s * 1.64, ky + .48, 2.22), .026, 6, .026, level=0)
            base.rod(STEEL, (s * 1.64, ky, 2.22), (s * 1.64, ky + .48, 2.02), .026, 6, .026, level=0)

    # 3. Iconic Twin Beveled White-and-Blue Hangar Portal Arches (Front y=-1.52, Rear y=+1.64)
    for ay, is_front in ((-1.52, True), (1.64, False)):
        for s in (-1, 1):
            # Heavy outer armored arch base piers (Opening x in [-1.58, +1.58] = 3.16m wide!)
            base.box(BONE, (s * 1.98, ay, 1.06), (.66, .58, 1.72), .08, bevel=.025)
            base.box(TEAM, (s * 1.98, ay - (.28 if is_front else -.28), 1.08),
                     (.68, .12, 1.74), .04, level=1)
            # Sloped outer corner buttress boots on front arch (Front & Hero Views!)
            if is_front:
                slab(base, BONE, (s * 2.26, ay - .22, .62), (.42, .64, 1.04),
                     rot=(0, -s * 12, 0), chamfer=.06, taper=(.86, .74))
                slab(base, TEAM, (s * 2.34, ay - .28, .54), (.24, .54, .82),
                     rot=(0, -s * 12, 0), chamfer=.04, level=1)
                base.box(LAMP, (s * 2.28, ay - .54, .20), (.24, .05, .06), level=0)
                # Twin vertical glowing cyan status bars on front arch piers!
                for dx_v in (-.08, .08):
                    base.box(LAMP, (s * 1.88 + dx_v, ay - .31, 1.06), (.035, .04, .46), level=1)
            # 45-degree chamfered upper arch shoulders bridging up to z = 2.48m
            slab(base, BONE, (s * 1.54, ay, 2.18), (.92, .56, .48), rot=(0, -s * 38, 0), chamfer=.07)
            slab(base, TEAM, (s * 1.54, ay, 2.38), (.94, .58, .14), rot=(0, -s * 38, 0), chamfer=.04)

        # Top Horizontal Arch Bridge Beam (clear height z >= 2.14m inside hangar!)
        base.box(BONE, (0.0, ay, 2.38), (2.46, .56, .40), .07)
        base.box(TEAM, (0.0, ay, 2.58), (2.52, .60, .14), .05)
        base.box(DARK, (0.0, ay, 2.16), (2.36, .48, .10), .02, level=1)
        if is_front:
            # Bright glowing cyan overhead hangar clearance bar!
            base.box(DARK, (0.0, ay - .28, 2.24), (1.16, .12, .22), .03, level=1)
            base.box(LAMP, (0.0, ay - .33, 2.24), (.94, .05, .11))

    # 4. Rear Enclosed Hangar Bulkhead & Exterior Utility Wall (+Y, Back View of 3d.png!)
    base.box(BONE, (0.0, 2.16, 1.32), (4.42, .86, 2.16), .12, bevel=.03)
    base.box(TEAM, (0.0, 2.16, 2.38), (3.88, .74, .18), .06, level=1)
    # Recessed interior rear hangar blast wall & overhead cyan bay strip
    base.box(DARK, (0.0, 1.72, 1.18), (3.04, .18, 1.82), .05)
    base.box(LAMP, (0.0, 1.62, 1.94), (1.84, .05, .08), level=1)
    # Rear exterior technical details matching Back View: upper horizontal cyan window, vents, ladders & pipes!
    base.box(DARK, (-1.16, 2.60, 1.86), (1.16, .08, .24), .02, level=1)
    base.box(LAMP, (-1.16, 2.63, 1.86), (.98, .03, .12), level=0)
    base.box(DARK, (1.18, 2.60, 1.82), (.64, .08, .44), .03, level=1)
    for k in range(4):
        base.box(STEEL, (1.18, 2.64, 1.68 + k * .09), (.50, .03, .035), level=0)
    # Twin rear vertical maintenance ladders (Back View)
    for lx_r in (-1.62, 1.64):
        for dx_l in (-.12, .12):
            base.rod(DARK, (lx_r + dx_l, 2.64, .20), (lx_r + dx_l, 2.64, 1.68), .022, 6, .022, level=1)
        for r_idx in range(6):
            base.box(STEEL, (lx_r, 2.64, .34 + r_idx * .24), (.24, .03, .028), level=0)
    # Rear-left ground cryo-fuel tank & heat-exchanger box with curved pipes (Back View!)
    base.rod(BONE, (-1.52, 2.94, .14), (-1.52, 2.94, .82), .26, 10, .26, level=1)
    base.rod(TEAM, (-1.52, 2.94, .44), (-1.52, 2.94, .56), .28, 10, .28, level=1)
    base.box(STEEL, (-1.02, 2.94, .42), (.48, .46, .58), .04, level=1)
    base.rod(DARK, (.32, 2.62, 1.24), (.32, 2.86, 1.24), .075, 8, .075, level=1)
    base.rod(DARK, (.32, 2.86, 1.24), (.32, 2.86, .16), .075, 8, .075, level=1)

    # 5. Right-Flank Side Logistics Bay, Sloped Access Ramp & Fuel Tank (+X, Side & Hero Views!)
    rx_b = 2.62
    base.box(BONE, (rx_b, .08, .76), (.84, 1.96, 1.18), .08, bevel=.025)
    base.box(TEAM, (rx_b, .08, 1.34), (.78, 1.88, .12), .04, level=1)
    base.box(LAMP, (rx_b + .43, .08, 1.12), (.03, 1.16, .07), level=0)
    # Recessed side doorway & sloped steel ramp leading down to tarmac
    base.box(INK, (rx_b + .38, .08, .48), (.16, .92, .68), .03, level=1)
    base.box(LAMP, (rx_b + .44, .08, .86), (.04, .78, .05), level=0)
    slab(base, STEEL, (rx_b + .84, .08, .12), (.82, .94, .12), rot=(0, 14, 0), chamfer=.03)
    slab(base, DARK, (rx_b + .84, .08, .18), (.76, .74, .03), rot=(0, 14, 0), level=1)
    # Side exterior maintenance ladder & small vertical cylinder at rear-right corner (Side View!)
    for dy_l in (1.16, 1.40):
        base.rod(DARK, (2.42, dy_l, .18), (2.42, dy_l, 1.38), .022, 6, .022, level=1)
    for r_idx in range(5):
        base.box(STEEL, (2.42, 1.28, .32 + r_idx * .24), (.03, .24, .028), level=0)
    base.rod(BONE, (2.78, 1.66, .12), (2.78, 1.66, .78), .24, 10, .24, level=1)
    base.rod(TEAM, (2.78, 1.66, .42), (2.78, 1.66, .54), .26, 10, .26, level=1)

    # Left-Flank Outer Technical Terrace & Safety Railings (-X, Front & Hero Views!)
    base.box(DARK, (-2.64, .14, .42), (.68, 2.86, .84), .08)
    base.box(STEEL, (-2.64, .14, .86), (.62, 2.74, .08), .04, level=1)
    base.box(STEEL, (-2.92, .14, 1.12), (.04, 2.62, .04), level=1)
    for py_r in (-1.12, -.28, .56, 1.40):
        base.rod(DARK, (-2.92, py_r, .88), (-2.92, py_r, 1.14), .026, 6, .024, level=1)

    # 6. Extended Illuminated Launch Runway Deck (-Y Front: y = -1.74 to -4.42!)
    base.box(DARK, (0.0, -3.08, .11), (2.94, 2.72, .22), .06)
    base.box(STEEL, (0.0, -3.08, .225), (2.56, 2.58, .03), .03)
    # Crisp white runway dashed centerline + threshold zebra stripes (Front & Hero Views!)
    for k in range(4):
        base.box(BONE, (0.0, -2.06 - k * .44, .245), (.10, .24, .016), level=1)
    for k in range(5):
        base.box(BONE, (-.64 + k * .32, -3.62, .245), (.14, .28, .016), level=0)
    # Raised armored runway curbs + 8 glowing cyan edge approach beacons!
    for s in (-1, 1):
        base.box(BONE, (s * 1.40, -3.08, .25), (.20, 2.66, .12), .03, level=1)
        for k in range(4):
            by = -2.14 - k * .66
            base.rod(DARK, (s * 1.38, by, .29), (s * 1.38, by, .36), .065, 8, .055, level=1)
            base.rod(LAMP, (s * 1.38, by, .35), (s * 1.38, by, .43), .050, 8, .036, level=1)

    # 7. Twin Articulated Front Runway Jet Blast Deflectors (fold flat forward +78 deg on takeoff!)
    for s, label in ((-1, 'L'), (1, 'R')):
        dx_d = s * .64
        hy, hz = -3.96, .24
        # Base hinge stanchions on front runway threshold
        for ddx in (-.28, .28):
            base.box(DARK, (dx_d + ddx, hy, hz + .04), (.10, .20, .14), .02, level=1)

        # Articulated Blast Deflector Panel (raised at rest, folds flat forward +78 deg on deploy!)
        defl = m.part('BlastDeflector' + label, base, (dx_d, hy, hz + .04))
        # Angled steel baffle panel & dual rear support struts
        slab(defl, BONE, (dx_d, hy - .02, hz + .26), (.98, .10, .44), rot=(14, 0, 0), chamfer=.03)
        slab(defl, DARK, (dx_d, hy + .03, hz + .26), (.84, .06, .34), rot=(14, 0, 0), level=1)
        for ddx in (-.28, .28):
            defl.rod(STEEL, (dx_d + ddx, hy + .04, hz + .08),
                     (dx_d + ddx, hy - .04, hz + .40), .032, 6, .028, level=1)
        # +rx tilts the top (+Z) forward toward -Y so panel lies flat flush at y=-4.40 during takeoff!
        defl.motion('deploy', 'rx', [(0, 0), (.12, 12), (.30, 76), (.40, 78), (1, 78)])
        defl.motion('fold', 'rx', [(0, 78), (.34, 78), (.80, 4), (1, 0)])
        defl.motion('fire_ground', 'rx', [(0, 0), (.24, 78), (.76, 78), (1, 0)])

    # Godot Reference Markers for Welding Sparks & Airborne Unit Spawning/Takeoff!
    m.part('WeldSparkPoint', m.root, (0.0, -.12, 1.24))
    m.part('SpawnPoint', m.root, (0.0, -.18, .72))
    m.part('RunwayPoint', m.root, (0.0, -3.15, .72))
    m.part('TakeoffExit', m.root, (0.0, -4.60, 2.85))


# ---------------------------------------------------------------------------
# 2. Central VTOL Strike Fighter, Assembly Cradle, 4 Weld Arms & Weld Arc
# ---------------------------------------------------------------------------

def build_hangar_fighter_and_arms(m, base):
    """Build sleek VTOL Fighter inside hangar bay (Detail Breakdown top right) + 4 weld arms."""
    # 1. Mechanical Assembly Cradle Rails bolted onto hangar floor (stays behind when jet launches!)
    for s in (-1, 1):
        base.box(DARK, (s * .44, -.12, .34), (.16, 1.38, .16), .03)
        base.box(STEEL, (s * .44, -.54, .46), (.12, .16, .18), .02, level=1)
        base.box(STEEL, (s * .44, .34, .46), (.12, .16, .18), .02, level=1)

    # 2. Two-Node Launch Hierarchy so EACH node animates strictly 1 axis per clip!
    # JetRoll handles forward runway roll (-Y); JetLift handles vertical climb (+Z) & nose pitch!
    jet_roll = m.part('JetRoll', base, (0.0, -.18, .66))
    jet_lift = m.part('JetLift', jet_roll, (0.0, -.18, .66))
    jet = m.part('HangarJet', jet_lift, (0.0, -.18, .66))

    # --- Sleek VTOL Strike Fighter Geometry (facing -Y forward, wingspan = 2.12m, len = 1.96m) ---
    # Central aerodynamic tapered fuselage & pointed nosecone
    jet.shell(BONE, [
        (-1.18, 0.0, .62, .12, .10),
        (-.76,  0.0, .68, .38, .24),
        (-.10,  0.0, .74, .56, .34),
        (.56,   0.0, .74, .54, .32),
        (.78,   0.0, .72, .38, .24),
    ], cut=.22)
    # Royal-blue sleek dorsal fuselage racing fairing & dark armored glass canopy (Detail Breakdown!)
    slab(jet, TEAM, (0.0, -.04, .90), (.36, 1.18, .12), rot=(4, 0, 0), chamfer=.06, taper=(.78, .92))
    slab(jet, INK, (0.0, -.46, .88), (.26, .58, .16), rot=(12, 0, 0), chamfer=.07, taper=(.68, .82))
    slab(jet, ACCENT, (0.0, -.46, .91), (.22, .48, .10), rot=(12, 0, 0), chamfer=.05, level=1)
    slab(jet, LAMP, (0.0, -.64, .82), (.14, .12, .05), rot=(16, 0, 0), level=0)

    # Twin Swept Main Delta Wings, Forward Turbine Intake Pods, Twin Exhausts & Angled V-Tails!
    for s in (-1, 1):
        # Swept ceramic-white & royal-blue aerodynamic main wing (span reaches |x| = 1.06m!)
        airfoil_wing(jet, (s * .28, .08, .70), (s * 1.06, .36, .66),
                     root_chord=.76, tip_chord=.24, thickness=.095,
                     side=s, main_mat=BONE, trim_mat=TEAM, glow=True, level=2)
        # Forward circular VTOL/jet air-intake nacelles flanking the cockpit (Detail Breakdown!)
        jet.rod(DARK, (s * .38, -.32, .68), (s * .38, .16, .68), .145, 10, .155)
        jet.rod(TEAM, (s * .38, -.28, .68), (s * .38, .10, .68), .160, 10, .165, level=1)
        jet.rod(INK, (s * .38, -.36, .68), (s * .38, -.30, .68), .110, 10, .100)
        jet.rod(LAMP, (s * .38, -.35, .68), (s * .38, -.31, .68), .068, 8, .062, level=0)
        # Twin rear armored jet engine exhaust nozzles (y = +0.52 to +0.86)
        jet.rod(DARK, (s * .22, .48, .70), (s * .22, .86, .70), .155, 10, .135)
        jet.rod(STEEL, (s * .22, .56, .70), (s * .22, .84, .70), .162, 10, .145, level=1)
        jet.rod(LAMP, (s * .22, .82, .70), (s * .22, .88, .70), .105, 8, .085)
        # Twin swept-outward angled vertical V-tail stabilizer fins (Detail Breakdown top right!)
        t_root = Vector((s * .28, .36, .84))
        t_tip = Vector((s * .46, .66, 1.24))
        e1, e2, e3 = ortho_basis(t_tip - t_root, Vector((0, -1, 0)))
        t_len = (t_tip - t_root).length
        oriented_prism(jet, BONE, (t_root + t_tip) * .5, e1, e2, e3,
                       [(-t_len * .50, .06, .42), (t_len * .50, .035, .18)], chamfer_ratio=.14)
        oriented_prism(jet, TEAM, (t_root + t_tip) * .5 + e2 * .10, e1, e2, e3,
                       [(-t_len * .46, .068, .12), (t_len * .46, .042, .07)], chamfer_ratio=.10, level=1)
        # Compact retractable landing skids beneath wings
        jet.box(DARK, (s * .44, -.12, .50), (.07, .64, .06), .015, level=1)

    # 3. Twin Afterburner Jet Exhaust Plumes (tucked hidden inside engines at rest, flare on deploy!)
    # Built at y = +0.18..+0.68 (r <= 0.105 < 0.155 engine housing -> 100% hidden at rest!)
    plume = m.part('JetPlume', jet, (0.0, .68, .70))
    for s in (-1, 1):
        plume.rod(LAMP, (s * .22, .56, .70), (s * .22, .24, .70), .085, 8, .025)
        plume.rod(ACCENT, (s * .22, .64, .70), (s * .22, .14, .70), .105, 10, .022)

    # --- Fighter Launch & Production Animations (strictly 1 axis per node per clip!) ---
    # Subtle hydraulic calibration rise during produce_loop
    waves(jet_lift, 'produce_loop', 'z', .045)
    # Full cinematic runway roll + VTOL climbout on 'deploy':
    # Phase 1 (0.00..0.24): Arms retract & blast deflectors fold flat -> engines ignite
    # Phase 2 (0.24..0.58): Jet rolls rapidly forward down runway (-2.45m)
    # Phase 3 (0.52..1.00): Nose pitches UP (-18 deg) & jet climbs smoothly into the sky (+2.15m)!
    jet_roll.motion('deploy', 'y', [(0, 0), (.24, 0), (.44, -.95), (.70, -2.55), (1, -4.35)])
    jet_lift.motion('deploy', 'z', [(0, 0), (.46, 0), (.64, .38), (.82, 1.18), (1, 2.25)])
    jet.motion('deploy', 'rx', [(0, 0), (.42, 0), (.62, -16), (.84, -22), (1, -18)])
    plume.motion('deploy', 'y', [(0, 0), (.18, 0), (.26, .68), (.52, .86), (.78, .92), (1, .84)])

    # Snap cleanly back inside hangar on 'fold' for the next manufacturing cycle
    jet_roll.motion('fold', 'y', [(0, -4.35), (.15, 0), (1, 0)])
    jet_lift.motion('fold', 'z', [(0, 2.25), (.15, 0), (1, 0)])
    jet.motion('fold', 'rx', [(0, -18), (.15, 0), (1, 0)])
    plume.motion('fold', 'y', [(0, .84), (.12, 0), (1, 0)])

    # 4. Four Articulated Robotic Assembly & Welding Arms inside the Hangar Bay!
    # Mounted cleanly at x = ±1.44, z = 0.86 so pure single-axis 'ry' pitches them IN/OUT!
    arm_specs = [
        (-1, -.56, 'FL', 0.0),
        (1,  -.56, 'FR', .25),
        (-1,  .54, 'RL', .50),
        (1,   .54, 'RR', .75),
    ]
    for s, ay, tag, phase in arm_specs:
        px, py, pz = s * 1.44, ay, .86
        # Heavy armored industrial robot pedestal bolted to hangar bay floor
        base.rod(DARK, (px, py, .26), (px, py, .76), .22, 10, .18)
        base.rod(BONE, (px, py, .46), (px, py, .86), .19, 10, .16, level=1)
        base.rod(TEAM, (px, py, .76), (px, py, .86), .20, 10, .18, level=1)

        arm = m.part('WeldArm' + tag, base, (px, py, pz))
        p0 = Vector((px, py, pz))
        p1 = Vector((s * 1.24, py, 1.54))   # Elbow knuckle
        p2 = Vector((s * .68,  py, 1.44))   # Forearm reaching above wing/fuselage
        p3 = Vector((s * .42,  py, 1.18))   # Glowing welding torch nozzle

        arm.rod(BONE, tuple(p0), tuple(p1), .092, 8, .080)
        arm.rod(DARK, (p1.x, py - .10, p1.z), (p1.x, py + .10, p1.z), .11, 10, .11)
        arm.rod(STEEL, (p1.x, py - .115, p1.z), (p1.x, py + .115, p1.z), .068, 8, .068, level=1)
        arm.rod(BONE, tuple(p1), tuple(p2), .076, 8, .064)
        arm.rod(TEAM, tuple(p1 + (p2 - p1) * .24), tuple(p1 + (p2 - p1) * .72), .084, 8, .076, level=1)
        arm.rod(DARK, tuple(p2), tuple(p3), .052, 8, .030)
        arm.rod(LAMP, tuple(p3), tuple(p3 + (Vector((0, py, 1.02)) - p3) * .38),
                .020, 6, .010, level=0)

        # Single-axis 'ry' animations (-s * deg dips IN/DOWN; +s * deg retracts wide UP/OUT!)
        waves(arm, 'idle_loop', 'ry', -s * 2.0, phase=phase)
        t1 = (phase + .16) % 1.0
        t2 = (phase + .42) % 1.0
        t3 = (phase + .68) % 1.0
        arm.motion('produce_loop', 'ry', sorted([
            (0.0, s * 6.0),
            (t1, -s * 8.5),
            (t2, s * 10.5),
            (t3, -s * 8.0),
            (1.0, s * 6.0),
        ], key=lambda k: k[0]))
        # Retract cleanly wide & high BEFORE jet rolls out during 'deploy'!
        arm.motion('deploy', 'ry', [(0, 0), (.18, s * 28), (.86, s * 30), (1, s * 30)])
        arm.motion('fold', 'ry', [(0, s * 30), (.32, s * 30), (.82, s * 2), (1, 0)])
        arm.motion('fire_ground', 'ry', [(0, 0), (.25, s * 14), (.75, -s * 8), (1, 0)])

    # 5. Dynamic Flashing Cyan Welding Arc (hidden at z=0.10 inside floor slab at rest!)
    arc = m.part('WeldArc', base, (0.0, -.12, .10))
    orb(arc, LAMP, (0.0, -.12, .10), .095, 8)
    orb(arc, ACCENT, (0.0, -.12, .10), .20, 10)
    for k in range(4):
        ang = k * pi / 4
        dx, dy = .28 * cos(ang), .28 * sin(ang)
        arc.rod(ACCENT, (-dx, -.12 - dy, .10), (dx, -.12 + dy, .10), .018, 4, .012, level=0)
    # Pops up +1.14m (right onto z = 1.24 jet weld seam!) flashing dynamically during produce_loop!
    arc.motion('produce_loop', 'z', [
        (0.00, 0.0), (.10, 0.0), (.14, 1.14), (.24, 1.12), (.28, 0.0),
        (.44, 0.0), (.48, 1.14), (.58, 1.10), (.62, 0.0),
        (.76, 0.0), (.80, 1.14), (.90, 1.12), (.94, 0.0), (1.00, 0.0),
    ])


# ---------------------------------------------------------------------------
# 3. Tall Air Traffic Control (ATC) Tower (Rear-Right, +X, +Y; Detail Breakdown!)
# ---------------------------------------------------------------------------

def build_atc_tower(m, base):
    """Tall ATC flight-control tower with zigzag stair, cyan bridge, radar & comms masts."""
    tx, ty = 1.48, 1.98

    # 1. Tall Armored Tower Pylon Shaft rising from rear-right roof (z = 2.00 to 4.18)
    base.box(BONE, (tx, ty, 3.12), (.92, .92, 2.08), .12, bevel=.025)
    base.box(TEAM, (tx + .24, ty, 3.12), (.48, .54, 1.96), .06, level=1)
    # Front illuminated cyan vertical status ladder strip on ATC shaft (Front & Detail Views!)
    base.box(DARK, (tx, ty - .47, 3.12), (.28, .05, 1.48), .02, level=1)
    for k in range(8):
        base.box(LAMP, (tx, ty - .495, 2.50 + k * .17), (.18, .025, .055), level=0)

    # Signature External Zigzag Stairway wrapping the lower-mid ATC tower shaft (Side & Back Views!)
    slab(base, DARK, (tx + .58, ty + .12, 2.74), (.26, .92, .10), rot=(-32, 0, 0), chamfer=.02, level=1)
    base.box(STEEL, (tx + .58, ty + .62, 3.04), (.36, .36, .08), .02, level=1)
    slab(base, DARK, (tx + .12, ty + .58, 3.44), (.92, .26, .10), rot=(0, 32, 0), chamfer=.02, level=1)
    base.box(STEEL, (tx - .38, ty + .58, 3.74), (.34, .34, .08), .02, level=1)

    # 2. Wrap-Around ATC Balcony & Flared Panoramic Observation Deck (z = 4.02 to 5.02)
    base.box(DARK, (tx, ty, 4.04), (1.36, 1.36, .12), .08)
    slab(base, BONE, (tx, ty, 4.28), (1.22, 1.22, .32), chamfer=.22, taper=(1.18, 1.18))
    # Bright Glowing Cyan Panoramic ATC Control Glass Windows framed by dark angled mullions!
    slab(base, LAMP, (tx, ty, 4.60), (1.36, 1.36, .34), chamfer=.24, taper=(1.08, 1.08))
    slab(base, ACCENT, (tx, ty, 4.60), (1.40, 1.40, .28), chamfer=.24, taper=(1.08, 1.08), level=0)
    for ang_m in (0, 90, 180, 270, 45, 135, 225, 315):
        a = radians(ang_m)
        base.box(DARK, (tx + .68 * cos(a), ty + .68 * sin(a), 4.60), (.065, .065, .36), level=1)
    # Overhanging Ceramic-White & Royal-Blue Octagonal ATC Roof Cap
    slab(base, BONE, (tx, ty, 4.92), (1.56, 1.56, .24), chamfer=.28, taper=(.88, .88))
    slab(base, TEAM, (tx, ty, 5.05), (1.28, 1.28, .09), chamfer=.20, level=1)

    # 3. Continuously Spinning ATC Air-Search Radar Dish atop Tower Roof!
    rx, ry, rz = tx - .24, ty - .16, 5.14
    base.rod(DARK, (rx, ry, 5.06), (rx, ry, 5.18), .13, 10, .11)
    radar = m.part('RadarDish', base, (rx, ry, rz))
    radar.rod(STEEL, (rx, ry, 5.16), (rx, ry, 5.38), .054, 8, .046)
    p_back = (rx, ry + .06, 5.44)
    p_mid = (rx, ry - .02, 5.50)
    p_rim = (rx, ry - .14, 5.60)
    p_tip = (rx, ry - .28, 5.72)
    radar.rod(DARK, p_back, p_mid, .072, 12, .28)
    radar.rod(BONE, p_mid, p_rim, .30, 12, .26)
    radar.rod(SILVER, p_mid, (rx, ry - .08, 5.55), .24, 12, .22, level=1)
    radar.rod(STEEL, p_mid, p_tip, .022, 6, .012, level=1)
    radar.rod(LAMP, p_tip, (rx, ry - .31, 5.75), .030, 6, .018, level=0)

    for clip, turns in (('idle_loop', 1), ('produce_loop', 2), ('deploy', 2),
                        ('fold', 1), ('fire_ground', 2)):
        radar.motion(clip, 'rz', [(k / 24, 360.0 * turns * k / 24) for k in range(25)])

    # 4. Tall ATC Navigation Beacon Spires (reaching z = 6.26m!) + Rear Roof Staging Beacon
    for ax, ay, h_s in ((tx + .24, ty + .18, 1.18), (tx + .02, ty + .32, .74)):
        base.rod(DARK, (ax, ay, 5.08), (ax, ay, 5.08 + h_s), .026, 6, .012, level=1)
        orb(base, LAMP, (ax, ay, 5.10 + h_s), .038, 6, level=0)
    # Compact white-and-blue calibration rocket/beacon standing beside ATC base (Front & Hero Views!)
    base.rod(BONE, (2.10, 1.48, 2.02), (2.10, 1.48, 2.58), .10, 8, .09, level=1)
    base.rod(TEAM, (2.10, 1.48, 2.56), (2.10, 1.48, 2.86), .09, 8, .015, level=1)
    # Rooftop HVAC condenser unit beside ATC tower
    base.box(BONE, (.34, 2.02, 2.66), (.78, .66, .46), .06, level=1)
    for k in range(4):
        base.box(DARK, (.06 + k * .18, 2.02, 2.90), (.08, .48, .04), level=0)


# ---------------------------------------------------------------------------
# 4. Left Roof 2x2 Solar Panel Array & Rear-Left Lattice Tower Crane
# ---------------------------------------------------------------------------

def build_solar_and_roof_crane(m, base):
    """Build 2x2 tilted solar array + active sweeping lattice tower crane (Detail Breakdown!)."""
    # 1. Iconic 2x2 Tilted Royal-Blue Solar Panel Array on Left Roof (-X, Side & Detail Views!)
    for sx_p in (-2.26, -1.78):
        for sy_p in (-.34, .46):
            base.rod(DARK, (sx_p, sy_p, 1.90), (sx_p, sy_p, 2.18), .045, 6, .038, level=1)
            # Dark frame + royal-blue photovoltaic solar panel face angled toward sky
            slab(base, DARK, (sx_p, sy_p, 2.28), (.42, .62, .05), rot=(0, -34, 0), chamfer=.02)
            slab(base, TEAM, (sx_p - .02, sy_p, 2.30), (.36, .54, .03), rot=(0, -34, 0))
            # Solar grid cell lines (LOD 0)
            slab(base, SILVER, (sx_p - .03, sy_p, 2.31), (.34, .025, .02), rot=(0, -34, 0), level=0)
            slab(base, SILVER, (sx_p - .03, sy_p, 2.31), (.025, .52, .02), rot=(0, -34, 0), level=0)

    # Compact rooftop weather/comms sensor mast on front-left roof corner
    build_antenna(m, base, (-2.26, -1.04, 1.94), height=.96, label='Met0', beacon=False, sway_deg=2.0)
    build_antenna(m, base, (-2.12, -.92, 1.94), height=.58, label='Met1', beacon=False, sway_deg=1.5)

    # 2. Tall Articulated Lattice Tower Jib Crane (Rear-Left Roof, -X, +Y; Detail Breakdown!)
    kx, ky = -1.78, 1.56
    base.box(DARK, (kx, ky, 2.02), (.42, .42, .26), .05)
    crane = m.part('RoofCrane', base, (kx, ky, 2.14))

    # Open lattice vertical steel tower mast (z = 2.14 to 3.74)
    for dx_m in (-.10, .10):
        for dy_m in (-.10, .10):
            crane.rod(STEEL, (kx + dx_m, ky + dy_m, 2.14), (kx + dx_m, ky + dy_m, 3.74),
                      .024, 6, .024)
    for k in range(4):
        mz = 2.34 + k * .36
        crane.box(DARK, (kx, ky, mz), (.24, .24, .04), level=1)
        crane.rod(STEEL, (kx - .10, ky - .10, mz), (kx + .10, ky - .10, mz + .32), .016, 4, .016, level=0)

    # Slewing turret cabin, counterweight & horizontal lattice jib reaching over skylight!
    crane.box(DARK, (kx, ky, 3.76), (.34, .34, .26), .04)
    crane.box(TEAM, (kx - .24, ky, 3.78), (.28, .26, .20), .03, level=1)  # counterweight
    crane.box(BONE, (kx + .56, ky, 3.78), (1.38, .18, .18), .03)          # jib boom reaching +X
    crane.rod(DARK, (kx, ky, 4.02), (kx + 1.18, ky, 3.84), .024, 6, .018, level=1)
    crane.rod(DARK, (kx, ky, 4.02), (kx - .32, ky, 3.84), .024, 6, .018, level=1)
    # Hanging hoist cable & heavy aircraft component lifting hook!
    crane.rod(SILVER, (kx + 1.12, ky, 3.72), (kx + 1.12, ky, 3.10), .018, 6, .018, level=1)
    crane.box(DARK, (kx + 1.12, ky, 3.04), (.12, .12, .14), .02, level=1)
    crane.rod(STEEL, (kx + 1.12, ky, 2.98), (kx + 1.12, ky, 2.84), .026, 6, .014, level=0)

    # Sweeps actively over the open assembly bay during production, swings clear during takeoff!
    waves(crane, 'idle_loop', 'rz', 6.0)
    waves(crane, 'produce_loop', 'rz', 34.0)
    crane.motion('deploy', 'rz', [(0, 0), (.24, -42), (1, -42)])
    crane.motion('fold', 'rz', [(0, -42), (.75, 0), (1, 0)])


# ---------------------------------------------------------------------------
# Main Air Factory Assembly
# ---------------------------------------------------------------------------

def build_air_factory(lod):
    m = Model('AirFactory', 34, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_hangar_and_runway(m, base)
    build_hangar_fighter_and_arms(m, base)
    build_atc_tower(m, base)
    build_solar_and_roof_crane(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='air_factory',
        build_fn=build_air_factory,
        theme=AIR_THEME,
        accent_cfg=AIR_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=2.8,
        cam_views=[('hero', (.68, -1, .56)), ('front', (0, -1, .10)),
                   ('side', (-1, 0, .10)), ('back', (0, 1, .10))],
        extra_clips=EXTRA_CLIPS,
    )