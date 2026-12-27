"""Standalone Super-Capital Naval Unit: Naval Transport Ground (Unarmed Amphibious Carrier).
Strictly aligned to 'Tàu chở quân & phương tiện mặt đất Naval Transport Ground.png' & '3d.png'.
Colossal Twin-Hull Catamaran Amphibious Ground-Army Transport (~32.8m long x ~21.3m wide x ~15.8m tall):
  - NO unit production capabilities and ZERO weapons (cannot fire at any target).
  - Huge open cargo well-deck (~11.8m x 13.8m) with 8 explicit 'CargoSlot1..8' deck markers,
    bi-parting rear internal hold doors ('HangarDoorL/R'), twin articulated loading cranes
    ('CargoCraneL/R'), and wide lowering front beaching ramp ('BowRamp').
  - Requires a large navigable sea (>= 3x ship footprint) to be built & deployed.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward (Beaching Ramp Direction), +Z is up. Blender 5, metres.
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

# Global Super-Capital Transport Scale (2.6 -> ~32.8m long x ~21.3m wide x ~15.8m tall!)
S = 2.6

# Heavy Naval Logistics Catamaran palette: ceramic white, cobalt blue trim, deck steel & cyan
TRANSPORT_THEME = {
    'ink': (.010, .016, .026),
    'dark': (.042, .064, .102),
    'steel': (.19, .24, .32),
    'silver': (.48, .56, .65),
    'bone': (.86, .90, .94),
    'team': (.05, .29, .84),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: translucent glowing cyan plasma for twin stern hydro-jets & bridge glass
TRANSPORT_PLASMA = {
    'name': 'BS_TransportPlasma',
    'color': (.16, .95, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .50,
    'emission': 3.4,
}
REF_IMAGE = 'Tàu chở quân & phương tiện mặt đất Naval Transport Ground 3d.png'

# Dedicated continuous embark/disembark shoreline loading loop (ramp down + cranes working!)
EXTRA_CLIPS = {
    'load_loop': (236, 48),
}


def sc3(x, y, z):
    """Scale a 3D coordinate or dimension tuple uniformly by super-capital factor S."""
    return (x * S, y * S, z * S)


# ---------------------------------------------------------------------------
# 1. Twin-Hull Catamaran Pontoons, Well-Deck, Rear Utility Deck & Hydro-Jets
# ---------------------------------------------------------------------------

def build_transport_hull_and_deck(m, hull):
    """Build massive twin-hull landing catamaran, open cargo well-deck & twin stern thrusters."""
    # --- A. Twin Massive Catamaran Side Sponsons (x = ±2.95*S, y = -6.05*S..+6.35*S) ---
    for s in (-1, 1):
        px = s * 2.95 * S
        # Lower Dark Armored Submerged Keel (z = 0.0 to 0.86*S -> below WaterlineMark 0.72*S!)
        hull.shell(DARK, [
            (-5.95 * S, px, .34 * S, .72 * S, .68 * S),
            (-4.65 * S, px, .42 * S, 1.88 * S, .84 * S),
            (-2.10 * S, px, .44 * S, 2.24 * S, .88 * S),
            (3.40 * S,  px, .44 * S, 2.26 * S, .88 * S),
            (5.45 * S,  px, .44 * S, 1.92 * S, .84 * S),
            (6.32 * S,  px, .54 * S, 1.24 * S, .66 * S),
        ], cut=.22)

        # Upper Faceted Ceramic-White & Cobalt-Blue Armored Catamaran Bow/Flank Sponsons!
        hull.shell(BONE, [
            (-6.05 * S, px, 1.56 * S, .84 * S, 1.44 * S),
            (-4.60 * S, px, 1.62 * S, 2.12 * S, 1.68 * S),
            (-2.00 * S, px, 1.64 * S, 2.34 * S, 1.72 * S),
            (3.50 * S,  px, 1.66 * S, 2.36 * S, 1.76 * S),
            (5.55 * S,  px, 1.64 * S, 2.04 * S, 1.68 * S),
            (6.36 * S,  px, 1.60 * S, 1.56 * S, 1.48 * S),
        ], cut=.20)

        # Bold Cobalt-Blue Beveled Bow Ram Caps, Top Deck Plates & Glowing Cyan Docking Lights!
        slab(hull, TEAM, (px, -5.45 * S, 1.44 * S), sc3(1.48, 1.42, .68), rot=(26, 0, 0), chamfer=.12 * S)
        hull.box(BONE, (px, -5.85 * S, 1.18 * S), sc3(.62, .46, .48), .06 * S, level=1)
        hull.box(TEAM, (px, -4.18 * S, 2.46 * S), sc3(1.18, 1.26, .14), .06 * S, level=1)
        # Inner bow cyan docking headlights facing -Y (Front & Iso Views!)
        hull.box(LAMP, (s * 1.96 * S, -4.85 * S, 1.68 * S), sc3(.46, .14, .12), level=1)
        # Side cobalt waterline stripe & heavy armored fender clamp block (Iso & Side Views!)
        hull.box(TEAM, (s * 4.10 * S, -.60 * S, 1.04 * S), sc3(.14, 8.60, .42), .04 * S, level=1)
        hull.box(DARK, (s * 4.12 * S, -2.85 * S, 1.38 * S), sc3(.22, 1.06, .74), .06 * S, level=1)
        hull.box(STEEL, (s * 4.20 * S, -2.85 * S, 1.38 * S), sc3(.12, .72, .48), .04 * S, level=0)

        # External Side Stabilizer / Auxiliary Thruster Pod along Rear Flank (Iso & Back Views!)
        ex, ey, ez = s * 4.18 * S, 2.15 * S, 1.22 * S
        hull.box(BONE, (ex, ey, ez), sc3(.48, 2.58, .76), .08 * S)
        hull.box(TEAM, (ex + s * .04 * S, ey + .45 * S, ez - .12 * S), sc3(.46, 1.42, .34), .05 * S, level=1)
        hull.box(DARK, (ex, ey - 1.30 * S, ez), sc3(.36, .16, .58), .04 * S)
        hull.box(LAMP, (ex, ey - 1.38 * S, ez), sc3(.22, .05, .42), level=1)
        hull.box(ACCENT, (ex, ey - 1.41 * S, ez), sc3(.26, .04, .46), level=0)

        # Raised Armored Rear Stern Louver Nacelles flanking Aft Utility Deck (Back & Iso Views!)
        hull.box(BONE, (px, 5.10 * S, 2.52 * S), sc3(1.96, 2.08, .72), .14 * S)
        hull.box(DARK, (px, 5.10 * S, 2.90 * S), sc3(1.24, 1.22, .12), .04 * S, level=1)
        for k in range(5):
            hull.box(STEEL, (px, (4.66 + k * .22) * S, 2.97 * S), sc3(1.06, .08, .03), level=0)
        hull.box(TEAM, (px, 6.22 * S, 1.54 * S), sc3(1.68, .22, .82), .06 * S, level=1)

        # Twin Huge Circular Rear Hydro-Jet Propulsion Nozzles under Twin Stern Hulls (Back View!)
        hull.rod(DARK, (px, 5.80 * S, .84 * S), (px, 6.56 * S, .84 * S), .74 * S, 16, .62 * S)
        hull.rod(TEAM, (px, 6.08 * S, .84 * S), (px, 6.50 * S, .84 * S), .78 * S, 16, .68 * S, level=1)
        hull.rod(INK, (px, 6.40 * S, .84 * S), (px, 6.58 * S, .84 * S), .52 * S, 14, .48 * S)
        hull.rod(LAMP, (px, 6.45 * S, .84 * S), (px, 6.60 * S, .84 * S), .44 * S, 14, .40 * S)
        m.part('Exhaust' + ('R' if s < 0 else 'L'), hull, (px, 6.70 * S, .84 * S))

        # Raised Inner Cargo Well-Deck Side Gunwale Curbs & Safety Guardrails (Iso View!)
        hull.box(STEEL, (s * 2.18 * S, -1.70 * S, 2.24 * S), sc3(.38, 5.65, .36), .04 * S, level=1)
        hull.box(DARK, (s * 2.08 * S, -1.70 * S, 2.48 * S), sc3(.12, 5.30, .14), .02 * S, level=1)

    # --- B. Animated Twin Stern Cyan Hydro-Jet Propulsion Plumes ---
    plumes = m.part('SternPlumes', hull, sc3(0.0, 6.40, .84))
    for s in (-1, 1):
        px = s * 2.95 * S
        plumes.rod(LAMP, (px, 6.52 * S, .84 * S), (px, 7.65 * S, .84 * S), .34 * S, 12, .05 * S)
        plumes.rod(ACCENT, (px, 6.48 * S, .84 * S), (px, 8.65 * S, .84 * S), .48 * S, 14, .04 * S)
    waves(plumes, 'idle_loop', 'y', .12 * S, cycles=2)
    plumes.motion('move_loop', 'y', [
        (0, .42 * S), (.25, .70 * S), (.50, .46 * S), (.75, .74 * S), (1, .42 * S),
    ])
    waves(plumes, 'load_loop', 'y', .06 * S, cycles=2)

    # --- C. Central Open Cargo Well-Deck Floor (y = -4.65*S to +0.85*S, x = ±2.28*S) ---
    # Leaves open water channel underneath forward bow between x = -1.75*S..+1.75*S below z = 0.88*S!
    hull.box(DARK, sc3(0.0, -1.70, 1.04), sc3(4.78, 6.00, .44), .08 * S)
    hull.box(STEEL, sc3(0.0, -1.70, 1.24), sc3(4.56, 5.78, .12), .04 * S)
    # Recessed Heavy Armored Vehicle Track Rails & Glowing Cyan Lane Guides across Open Cargo Bay!
    for sx_t in (-1.15 * S, 1.15 * S):
        for dx_r in (-.44 * S, .44 * S):
            hull.box(DARK, (sx_t + dx_r, -1.75 * S, 1.31 * S), sc3(.20, 5.20, .03), level=1)
        for k in range(11):
            hull.box(SILVER, (sx_t, (-4.10 + k * .47) * S, 1.31 * S), sc3(.58, .08, .02), level=0)
    # Center glowing cyan cargo-bay divider & flank tie-down power strips (Iso View!)
    hull.box(DARK, sc3(0.0, -1.75, 1.33), sc3(.24, 5.35, .08), .02 * S, level=1)
    hull.box(LAMP, sc3(0.0, -1.75, 1.38), sc3(.08, 4.95, .025), level=1)
    for s in (-1, 1):
        hull.box(LAMP, (s * 1.98 * S, -1.75 * S, 1.31 * S), sc3(.08, 4.90, .02), level=1)
        # Forward loading threshold hazard stripes near bow ramp edge
        for k in range(4):
            hull.box(TEAM if k % 2 == 0 else LAMP,
                     (s * (1.42 + k * .16) * S, -4.35 * S, 1.31 * S),
                     sc3(.09, .34, .02), level=0)

    # --- D. Rear Open Aft Utility Deck behind Command Bridge (Back View of 3d.png!) ---
    hull.box(DARK, sc3(0.0, 4.10, 1.54), sc3(4.65, 4.30, .72), .08 * S)
    hull.box(STEEL, sc3(0.0, 4.10, 1.92), sc3(4.36, 4.04, .10), .04 * S)
    hull.box(TEAM, sc3(0.0, 6.26, 1.58), sc3(4.20, .24, .76), .06 * S, level=1)
    # Aft deck safety stern railing & floor panel lines
    hull.box(DARK, sc3(0.0, 6.02, 2.16), sc3(3.60, .08, .06), level=1)
    for k in range(7):
        hull.rod(STEEL, ((-1.65 + k * .55) * S, 6.02 * S, 1.96 * S),
                 ((-1.65 + k * .55) * S, 6.02 * S, 2.18 * S), .035 * S, 6, .032 * S, level=1)
    # Recessed lower maintenance doors on rear bridge bulkhead facing aft deck (Back View!)
    for dx_d in (-1.35 * S, -.18 * S, .72 * S, 1.48 * S):
        hull.box(DARK, (dx_d, 2.26 * S, 2.38 * S), sc3(.54, .12, .78), .03 * S, level=1)
        hull.box(STEEL, (dx_d, 2.32 * S, 2.38 * S), sc3(.40, .05, .64), .02 * S, level=0)

    # --- E. Godot Gameplay Markers (Waterline, Beach Unload Path & 8 Visible Cargo Deck Slots!) ---
    m.part('WaterlineMark', hull, sc3(0.0, 0.0, .72))
    m.part('LoadBay', hull, sc3(0.0, .15, 1.32))
    m.part('RampExit', hull, sc3(0.0, -5.95, .74))
    m.part('BeachRally', hull, sc3(0.0, -8.20, .74))

    # 8 Visible Open-Deck Cargo Slots (Port & Starboard lanes x 4 rows for embarked vehicles/mechs!)
    slot_idx = 1
    for sy in (-3.35, -2.05, -.75, .45):
        for sx in (-1.15, 1.15):
            m.part(f'CargoSlot{slot_idx}', hull, sc3(sx, sy, 1.32))
            slot_idx += 1


# ---------------------------------------------------------------------------
# 2. Articulated Front Armored Beaching Ramp & Rear Sliding Hold Doors
# ---------------------------------------------------------------------------

def build_ramp_and_hold_doors(m, hull):
    """Build lowering front armored beaching ramp (BowRamp) + bi-parting rear hold doors."""
    # --- A. Wide Front Armored Beaching / Disembarkation Ramp (hinged at y=-4.65*S, z=1.24*S) ---
    # Built tilted +35 deg forward at rest (length = 1.48*S):
    # - Closed (rx=0): sits cleanly between the two bow pontoons up to z=2.45*S.
    # - Lowered (rx=+76 deg): tip reaches y=-6.03*S, z=0.71*S (flush on shoreline WaterlineMark!).
    hinge = (0.0, -4.65 * S, 1.24 * S)
    ramp = m.part('BowRamp', hull, hinge)

    # Heavy horizontal steel ramp hinge bar spanning between the two bow sponsons
    hull.rod(DARK, (-2.12 * S, -4.65 * S, 1.24 * S), (2.12 * S, -4.65 * S, 1.24 * S),
             .14 * S, 10, .14 * S)

    L = 1.48 * S
    ang_r = 35.0 * pi / 180.0
    e_up = Vector((0.0, -sin(ang_r), cos(ang_r))).normalized()  # along ramp length from hinge to tip
    e_x = Vector((1.0, 0.0, 0.0))
    e_norm = e_x.cross(e_up).normalized()                      # outward normal facing -Y / -Z
    c_ramp = Vector(hinge) + e_up * (L * .50)

    # Thick Armored Ceramic-White & Steel Beaching Gate Door (width = 3.92*S = 10.2m wide!)
    oriented_prism(ramp, STEEL, c_ramp, e_x, e_norm, e_up,
                   [(-L * .50, 3.92 * S, .24 * S), (L * .50, 3.84 * S, .16 * S)], chamfer_ratio=.10)
    # Outer white armored shell + bold cobalt-blue central bow locking bridge (Iso & Front Views!)
    oriented_prism(ramp, BONE, c_ramp + e_norm * (.09 * S), e_x, e_norm, e_up,
                   [(-L * .42, 3.84 * S, .12 * S), (L * .44, 3.74 * S, .09 * S)], chamfer_ratio=.12)
    oriented_prism(ramp, TEAM, c_ramp + e_norm * (.14 * S), e_x, e_norm, e_up,
                   [(-L * .34, 1.64 * S, .10 * S), (L * .36, 1.48 * S, .08 * S)], chamfer_ratio=.10, level=1)
    # Inner anti-slip vehicle traction tread ribs (exposed smoothly when ramp drops onto beach!)
    for k in range(5):
        p_rib = Vector(hinge) + e_up * (L * (.16 + k * .18)) - e_norm * (.12 * S)
        oriented_prism(ramp, DARK, p_rib, e_x, e_norm, e_up,
                       [(-.05 * S, 3.46 * S, .05 * S), (.05 * S, 3.46 * S, .05 * S)],
                       chamfer_ratio=0.0, level=1)
    # Twin glowing cyan guidance edge strips along inner ramp deck sides!
    for s in (-1, 1):
        p_led = c_ramp + Vector((s * 1.72 * S, 0.0, 0.0)) - e_norm * (.13 * S)
        oriented_prism(ramp, LAMP, p_led, e_x, e_norm, e_up,
                       [(-L * .40, .09 * S, .03 * S), (L * .40, .09 * S, .03 * S)],
                       chamfer_ratio=0.0, level=0)

    # Pure single-axis 'rx' lowering choreography (+76 deg drops tip cleanly onto beach!)
    ramp.motion('deploy', 'rx', [(0, 0), (.16, 10), (.64, 74), (.78, 76), (1, 76)])
    ramp.motion('fold', 'rx', [(0, 76), (.26, 76), (.78, 6), (1, 0)])
    ramp.motion('load_loop', 'rx', [(0, 76), (1, 76)])

    # --- B. Rear Bi-Parting Internal Troop-Hold Blast Doors (under Forward Bridge Bulkhead!) ---
    # Opening x in [-1.62*S, +1.62*S] -> slides ±1.58*S cleanly inside flanking piers!
    hy, hz = 1.12 * S, 1.92 * S
    hull.box(INK, (0.0, 1.24 * S, hz), sc3(3.26, .28, 1.24), .04 * S)
    hull.box(LAMP, (0.0, 1.04 * S, 2.58 * S), sc3(2.84, .08, .10), level=1)

    for s, label in ((-1, 'L'), (1, 'R')):
        door = m.part('HangarDoor' + label, hull, (s * .80 * S, hy, hz))
        door.box(DARK, (s * .80 * S, hy, hz), sc3(1.58, .18, 1.18), .03 * S)
        door.box(STEEL, (s * .80 * S, hy - .08 * S, hz), sc3(1.34, .08, .98), .025 * S, level=1)
        door.box(TEAM, (s * .80 * S, hy - .12 * S, hz), sc3(1.22, .05, .26), .02 * S, level=1)
        door.box(LAMP, (s * .80 * S, hy - .14 * S, hz), sc3(.92, .03, .06), level=0)

        door.motion('deploy', 'x', [(0, 0), (.14, s * .14 * S), (.58, s * 1.56 * S), (1, s * 1.58 * S)])
        door.motion('fold', 'x', [(0, s * 1.58 * S), (.28, s * 1.58 * S), (.80, s * .06 * S), (1, 0)])
        door.motion('load_loop', 'x', [(0, s * 1.58 * S), (1, s * 1.58 * S)])


# ---------------------------------------------------------------------------
# 3. Twin Articulated Cargo Loading Cranes (Detail Breakdown bottom right!)
# ---------------------------------------------------------------------------

def build_cargo_loading_cranes(m, hull):
    """Build left & right heavy mechanical grapple cranes flanking the open cargo well-deck."""
    for s, label, phase in ((-1, 'R', 0.0), (1, 'L', .5)):
        kx, ky, kz = s * 2.58 * S, -.05 * S, 2.48 * S

        # Stepped Armored Crane Pedestal bolted onto side deck gunwale (Detail Breakdown!)
        hull.box(DARK, (kx, ky, kz + .14 * S), sc3(.74, .74, .28), .05 * S)
        hull.rod(STEEL, (kx, ky, kz + .24 * S), (kx, ky, kz + .38 * S), .30 * S, 10, .28 * S, level=1)

        # Articulated Rotating Cargo Crane Assembly (pure single-axis 'rz' slewing!)
        crane = m.part('CargoCrane' + label, hull, (kx, ky, kz + .38 * S))
        # Tapered white turret base housing + pivot drum
        crane.box(BONE, (kx, ky, kz + .76 * S), sc3(.54, .62, .72), .08 * S)
        crane.box(DARK, (kx, ky, kz + 1.12 * S), sc3(.42, .48, .28), .05 * S, level=1)
        crane.box(TEAM, (kx + s * .24 * S, ky, kz + .76 * S), sc3(.10, .42, .46), .02 * S, level=1)

        # Heavy Angled Hydraulic Crane Boom reaching inward-forward over the cargo well-deck!
        p0 = Vector((kx, ky, kz + 1.16 * S))
        p1 = Vector((kx - s * 1.05 * S, ky - .88 * S, kz + 2.18 * S))
        e1, e2, e3 = ortho_basis(p1 - p0, Vector((0, 0, 1)))
        bl = (p1 - p0).length
        oriented_prism(crane, BONE, (p0 + p1) * .5, e1, e2, e3,
                       [(-bl * .50, .32 * S, .34 * S), (bl * .50, .22 * S, .24 * S)],
                       chamfer_ratio=.18)
        # Hydraulic lifting cylinder beneath main crane boom (Detail Breakdown!)
        crane.rod(SILVER, (kx - s * .14 * S, ky - .14 * S, kz + .76 * S),
                  (kx - s * .62 * S, ky - .54 * S, kz + 1.66 * S), .068 * S, 8, .058 * S, level=1)
        # Pulley head drum, vertical hoist cable & heavy 2-jaw cargo grapple claw!
        crane.rod(DARK, (p1.x - .14 * S, p1.y, p1.z), (p1.x + .14 * S, p1.y, p1.z), .14 * S, 8, .14 * S)
        crane.rod(SILVER, (p1.x, p1.y, p1.z - .06 * S), (p1.x, p1.y, p1.z - .94 * S),
                  .032 * S, 6, .032 * S, level=1)
        crane.box(DARK, (p1.x, p1.y, p1.z - 1.02 * S), sc3(.20, .20, .18), .03 * S, level=1)
        for dx_c in (-.12 * S, .12 * S):
            crane.rod(STEEL, (p1.x + dx_c * .5, p1.y, p1.z - 1.08 * S),
                      (p1.x + dx_c, p1.y, p1.z - 1.28 * S), .036 * S, 6, .022 * S, level=1)
            crane.rod(STEEL, (p1.x + dx_c, p1.y, p1.z - 1.28 * S),
                      (p1.x + dx_c * .4, p1.y, p1.z - 1.40 * S), .028 * S, 6, .016 * S, level=0)

        # Idle gentle sway; swings cleanly over cargo bay during deploy & active load_loop!
        waves(crane, 'idle_loop', 'rz', 4.0, phase=phase)
        crane.motion('deploy', 'rz', [(0, 0), (.24, s * 10), (.70, s * 28), (1, s * 28)])
        crane.motion('fold', 'rz', [(0, s * 28), (.30, s * 28), (.80, s * 2), (1, 0)])
        if phase == 0.0:
            crane.motion('load_loop', 'rz', [(0, s * 28), (.35, -s * 18), (.70, s * 32), (1, s * 28)])
        else:
            crane.motion('load_loop', 'rz', [(0, -s * 14), (.35, s * 30), (.70, -s * 18), (1, -s * 14)])


# ---------------------------------------------------------------------------
# 4. Wide Panoramic Command Bridge, Stairs, Sensor Pods (UNARMED!) & Radars
# ---------------------------------------------------------------------------

def build_unarmed_command_bridge(m, hull):
    """Build multi-tiered bridge, access stairs, unarmed shoulder sensor domes & 2 radars."""
    by, bz = 1.72 * S, 2.52 * S

    # --- A. Wide Structural Bridge Base Straddling the Twin Hulls (y = +0.95*S to +2.85*S) ---
    hull.box(BONE, (0.0, by, bz - .26 * S), sc3(7.10, 2.04, 1.38), .14 * S, bevel=.03 * S)
    hull.box(TEAM, (0.0, by - 1.00 * S, bz - .18 * S), sc3(4.10, .14, .46), .04 * S, level=1)
    # Flanking armored shoulder sponsons on left/right bridge roof (z = 3.22*S)
    for s in (-1, 1):
        hull.box(BONE, (s * 2.75 * S, by + .28 * S, bz + .68 * S), sc3(1.56, 2.18, .92), .12 * S)
        hull.box(TEAM, (s * 2.75 * S, by + .28 * S, bz + 1.14 * S), sc3(1.22, 1.78, .10), .04 * S, level=1)
        # Sloped armored access stairways descending from shoulder sponsons to cargo deck (Iso View!)
        slab(hull, STEEL, (s * 2.68 * S, .58 * S, 2.44 * S), sc3(.68, 1.48, .16),
             rot=(36, 0, 0), chamfer=.03 * S, level=1)
        for k in range(5):
            hull.box(DARK, (s * 2.68 * S, (.16 + k * .21) * S, (2.10 + k * .15) * S),
                     sc3(.56, .12, .05), level=0)

        # UNARMED Optical Searchlight & Navigation Sensor Pods on bridge shoulders!
        # (Replaces the concept art's turrets so the model is 100% visually & functionally unarmed!)
        sx, sy, sz = s * 2.75 * S, by - .06 * S, bz + 1.24 * S
        hull.rod(DARK, (sx, sy, sz - .06 * S), (sx, sy, sz + .12 * S), .34 * S, 12, .30 * S)
        hull.box(BONE, (sx, sy + .04 * S, sz + .30 * S), sc3(.54, .58, .38), .08 * S)
        hull.box(TEAM, (sx, sy + .08 * S, sz + .50 * S), sc3(.36, .38, .08), .03 * S, level=1)
        # Glowing cyan shore-landing floodlight lens facing forward (-Y) — ZERO gun barrels!
        hull.box(DARK, (sx, sy - .26 * S, sz + .30 * S), sc3(.38, .10, .24), .03 * S, level=1)
        hull.box(LAMP, (sx, sy - .31 * S, sz + .30 * S), sc3(.28, .04, .16))
        hull.box(ACCENT, (sx, sy - .33 * S, sz + .30 * S), sc3(.32, .03, .19), level=0)

    # Rear external access ladder climbing up back of bridge (Back View!)
    for dx_l in (-1.08 * S, -.80 * S):
        hull.rod(DARK, (dx_l, 2.86 * S, 2.65 * S), (dx_l, 2.86 * S, 3.88 * S), .03 * S, 6, .03 * S, level=1)
    for k in range(5):
        hull.box(STEEL, (-.94 * S, 2.87 * S, (2.82 + k * .22) * S), sc3(.28, .04, .035), level=0)

    # --- B. Central Multi-Tiered Panoramic Command Bridge (Front / Side / Back / Iso Views!) ---
    # Lower octagonal collar with royal-blue wrap band (z = 2.90*S to 3.74*S)
    slab(hull, BONE, (0.0, by, 3.34 * S), sc3(3.16, 2.48, .82), chamfer=.44 * S, taper=(.94, .94))
    slab(hull, TEAM, (0.0, by, 3.44 * S), sc3(3.22, 2.54, .24), chamfer=.44 * S, level=1)
    # Flared Panoramic Navigation Bridge Deck with Wrap-Around Cyan Windows (z = 3.70*S to 4.78*S)
    slab(hull, BONE, (0.0, by - .08 * S, 3.92 * S), sc3(2.86, 2.24, .44),
         chamfer=.42 * S, taper=(1.14, 1.12))
    slab(hull, INK, (0.0, by - .10 * S, 4.28 * S), sc3(3.12, 2.38, .38),
         chamfer=.46 * S, taper=(1.04, 1.04))
    slab(hull, ACCENT, (0.0, by - .10 * S, 4.28 * S), sc3(3.18, 2.44, .30),
         chamfer=.46 * S, taper=(1.04, 1.04))
    slab(hull, LAMP, (0.0, by - .10 * S, 4.28 * S), sc3(3.14, 2.40, .14),
         chamfer=.46 * S, level=1)
    for dx_m in (-1.02 * S, 0.0, 1.02 * S):
        hull.box(DARK, (dx_m, by - 1.32 * S, 4.28 * S), sc3(.10, .08, .40), level=1)
        hull.box(DARK, (dx_m, by + 1.12 * S, 4.28 * S), sc3(.10, .08, .40), level=1)
    # Overhanging Bridge Roof Cap & Upper Octagonal Observation Cupola (z = 4.52*S to 5.26*S)
    slab(hull, BONE, (0.0, by - .08 * S, 4.62 * S), sc3(3.38, 2.66, .26),
         chamfer=.50 * S, taper=(.90, .90))
    slab(hull, TEAM, (0.0, by - .08 * S, 4.76 * S), sc3(2.74, 2.16, .10),
         chamfer=.38 * S, level=1)
    slab(hull, BONE, (0.0, by + .06 * S, 5.02 * S), sc3(1.54, 1.48, .44),
         chamfer=.28 * S, taper=(.76, .78))
    hull.box(INK, (0.0, by - .62 * S, 5.04 * S), sc3(.82, .12, .22), .03 * S, level=1)
    hull.box(LAMP, (0.0, by - .67 * S, 5.04 * S), sc3(.68, .04, .10), level=0)

    # --- C. Tall Naval Navigation Mast & Twin Continuously Spinning Parabolic Radar Dishes! ---
    mx, my, mz = 0.0, by + .12 * S, 5.24 * S
    hull.rod(BONE, (mx, my, mz), (mx, my, mz + 1.18 * S), .18 * S, 10, .08 * S)
    hull.box(BONE, (mx, my, mz + .72 * S), sc3(1.24, .12, .10), .025 * S)
    hull.box(TEAM, (mx, my, mz + .96 * S), sc3(.72, .10, .09), .02 * S, level=1)
    orb(hull, LAMP, (mx, my, mz + 1.20 * S), .06 * S, 8, level=0)

    # Twin Spinning Parabolic Radar Dishes flanking the Upper Bridge Roof (Front/Back/Iso Views!)
    for s, label, spin_dir in ((-1, 'R', 1), (1, 'L', -1)):
        rx, ry, rz = s * 1.14 * S, by - .12 * S, 4.82 * S
        hull.rod(DARK, (rx, ry, rz - .06 * S), (rx, ry, rz + .08 * S), .13 * S, 10, .11 * S)
        dish = m.part('RadarDish' + label, hull, (rx, ry, rz))
        dish.rod(STEEL, (rx, ry, rz + .06 * S), (rx, ry, rz + .28 * S), .052 * S, 8, .044 * S)
        p_b = (rx, ry + .07 * S, rz + .34 * S)
        p_m = (rx, ry - .02 * S, rz + .42 * S)
        p_r = (rx, ry - .15 * S, rz + .52 * S)
        p_t = (rx, ry - .30 * S, rz + .64 * S)
        dish.rod(DARK, p_b, p_m, .075 * S, 12, .30 * S)
        dish.rod(BONE, p_m, p_r, .32 * S, 12, .28 * S)
        dish.rod(SILVER, p_m, (rx, ry - .08 * S, rz + .47 * S), .25 * S, 12, .23 * S, level=1)
        dish.rod(STEEL, p_m, p_t, .022 * S, 6, .012 * S, level=1)
        dish.rod(LAMP, p_t, (rx, ry - .33 * S, rz + .67 * S), .032 * S, 6, .018 * S, level=0)

        for clip, turns in (('idle_loop', 1), ('move_loop', 1), ('deploy', 1),
                            ('fold', 1), ('load_loop', 1)):
            dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    # Secondary comms whip masts behind bridge roof
    for sx_a, idx in ((-.72 * S, '0'), (.72 * S, '1')):
        build_antenna(m, hull, (sx_a, by + .66 * S, 4.80 * S), height=.92 * S,
                      label='Br' + idx, beacon=False, sway_deg=1.8)


# ---------------------------------------------------------------------------
# Main Unarmed Naval Transport Ground Assembly
# ---------------------------------------------------------------------------

def build_naval_transport(lod):
    m = Model('NavalTransport', 42, lod)

    hull = m.part('Hull', m.root, sc3(0.0, 0.0, .72))

    build_transport_hull_and_deck(m, hull)
    build_ramp_and_hold_doors(m, hull)
    build_cargo_loading_cranes(m, hull)
    build_unarmed_command_bridge(m, hull)

    # Heavy Ocean Logistics Ship Heave & Roll (strictly 1 trans + 1 rot in idle_loop!)
    waves(hull, 'idle_loop', 'z', .032 * S)
    waves(hull, 'idle_loop', 'ry', .60)
    waves(hull, 'move_loop', 'z', .045 * S, cycles=2)
    waves(hull, 'load_loop', 'z', .018 * S)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='naval_transport',
        build_fn=build_naval_transport,
        theme=TRANSPORT_THEME,
        accent_cfg=TRANSPORT_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=4.2 * S,
        cam_views=[('hero', (.66, -1, .52)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )