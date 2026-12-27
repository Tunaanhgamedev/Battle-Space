"""Standalone Super-Capital Naval Unit: Aircraft Carrier & Air Factory Ship (COLOSSAL SCALE).
Strictly aligned to 'Tàu chứa và sản xuất máy bay (Aircraft Carrier & Air Factory Ship).png' & '3d.png'.
Colossal Twin-Hull Catamaran Mobile Air Factory (~45.6m long x ~23.1m wide x ~21.0m tall):
  - Over 15x the footprint area of the largest aircraft ('heavy_fighter', 6.75m x 8.25m)
    and over 2x taller / 5x longer than a Titan!
  - Starboard runway lane (~9.5m wide) & widened Port Gantry Bay (~7.6m inner clearance)
    realistically hold and launch full-scale aircraft.
  - Functions as a full mobile Air Factory on large oceans ('produce_loop' + 'deploy' takeoff).
  - ANTI-AIR DEFENSE ONLY: Twin stern dual-barrel AA turrets (AAMuzzleL/R) & 1 mid-island
    AA missile pod (AAMuzzleMid) that ONLY fire skyward in 'fire_air'.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward (Bow Takeoff Direction), +Z is up. Blender 5, metres.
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

# Global Super-Capital Scale Factor (3.0 -> 45.6m long x 23.1m wide x 21.0m tall!)
# Deck jets stay at true combat-fighter size (~4.9m) so the colossal scale reads instantly!
S = 3.0
JET_SC = 2.15  # True ~4.9m fighter length matching fighter / supersonic_jet / vtol_strike

# Colossal Naval Supercarrier palette: ceramic white hull, cobalt blue trim, tarmac deck & cyan LEDs
CARRIER_THEME = {
    'ink': (.010, .016, .026),
    'dark': (.042, .064, .102),
    'steel': (.19, .24, .32),
    'silver': (.48, .56, .65),
    'bone': (.86, .90, .94),
    'team': (.05, .29, .84),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: translucent glowing cyan plasma for hydro-jets, weld arcs, jet plumes & bridge glass
CARRIER_PLASMA = {
    'name': 'BS_CarrierPlasma',
    'color': (.16, .95, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .50,
    'emission': 3.5,
}
REF_IMAGE = 'Tàu chứa và sản xuất máy bay (Aircraft Carrier & Air Factory Ship) 3d.png'

# Dedicated continuous mobile Air-Factory manufacturing loop
EXTRA_CLIPS = {
    'produce_loop': (236, 48),
}


def sc3(x, y, z):
    """Scale a 3D coordinate or dimension tuple uniformly by super-capital factor S."""
    return (x * S, y * S, z * S)


# ---------------------------------------------------------------------------
# Reusable True-Scale Carrier Fighter Jet Mesh (Detail Breakdown top right!)
# ---------------------------------------------------------------------------

def build_carrier_jet_mesh(part, cx, cy, cz, scale=JET_SC, gear_down=True):
    """Build sleek white-and-blue fighter jet facing -Y forward (wheel bottom = cz - 0.318*scale)."""
    sc = scale

    # Aerodynamic tapered fuselage (facing -Y)
    part.shell(BONE, [
        (cy - 1.24 * sc, cx, cz - .04 * sc, .10 * sc, .08 * sc),
        (cy - .76 * sc,  cx, cz + .02 * sc, .40 * sc, .24 * sc),
        (cy - .04 * sc,  cx, cz + .06 * sc, .62 * sc, .32 * sc),
        (cy + .68 * sc,  cx, cz + .06 * sc, .58 * sc, .28 * sc),
        (cy + .96 * sc,  cx, cz + .04 * sc, .42 * sc, .22 * sc),
    ], cut=.20)
    slab(part, TEAM, (cx, cy + .04 * sc, cz + .20 * sc), (.34 * sc, 1.24 * sc, .10 * sc),
         rot=(4, 0, 0), chamfer=.05 * sc, taper=(.80, .92))
    slab(part, INK, (cx, cy - .48 * sc, cz + .18 * sc), (.26 * sc, .62 * sc, .16 * sc),
         rot=(14, 0, 0), chamfer=.06 * sc, taper=(.70, .86))
    slab(part, ACCENT, (cx, cy - .48 * sc, cz + .21 * sc), (.22 * sc, .52 * sc, .10 * sc),
         rot=(14, 0, 0), chamfer=.04 * sc, level=1)

    for s in (-1, 1):
        airfoil_wing(
            part, (cx + s * .28 * sc, cy + .08 * sc, cz + .02 * sc),
            (cx + s * 1.12 * sc, cy + .42 * sc, cz - .01 * sc),
            root_chord=.78 * sc, tip_chord=.28 * sc, thickness=.085 * sc,
            side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)
        part.rod(DARK, (cx + s * .38 * sc, cy - .30 * sc, cz),
                 (cx + s * .38 * sc, cy + .22 * sc, cz), .135 * sc, 10, .145 * sc)
        part.rod(TEAM, (cx + s * .38 * sc, cy - .26 * sc, cz),
                 (cx + s * .38 * sc, cy + .16 * sc, cz), .150 * sc, 10, .155 * sc, level=1)
        part.rod(DARK, (cx + s * .22 * sc, cy + .56 * sc, cz + .03 * sc),
                 (cx + s * .22 * sc, cy + 1.02 * sc, cz + .03 * sc), .145 * sc, 10, .125 * sc)
        part.rod(LAMP, (cx + s * .22 * sc, cy + .96 * sc, cz + .03 * sc),
                 (cx + s * .22 * sc, cy + 1.04 * sc, cz + .03 * sc), .092 * sc, 8, .076 * sc, level=0)
        t_r = Vector((cx + s * .28 * sc, cy + .42 * sc, cz + .16 * sc))
        t_t = Vector((cx + s * .46 * sc, cy + .74 * sc, cz + .58 * sc))
        e1, e2, e3 = ortho_basis(t_t - t_r, Vector((0, -1, 0)))
        tl = (t_t - t_r).length
        oriented_prism(part, BONE, (t_r + t_t) * .5, e1, e2, e3,
                       [(-tl * .50, .055 * sc, .44 * sc), (tl * .50, .030 * sc, .18 * sc)],
                       chamfer_ratio=.14)
        oriented_prism(part, TEAM, (t_r + t_t) * .5 + e2 * (.10 * sc), e1, e2, e3,
                       [(-tl * .46, .062 * sc, .11 * sc), (tl * .46, .036 * sc, .06 * sc)],
                       chamfer_ratio=.10, level=1)

    if gear_down:
        part.rod(DARK, (cx, cy - .68 * sc, cz - .08 * sc),
                 (cx, cy - .68 * sc, cz - .24 * sc), .028 * sc, 6, .024 * sc, level=1)
        part.rod(INK, (cx - .04 * sc, cy - .68 * sc, cz - .24 * sc),
                 (cx + .04 * sc, cy - .68 * sc, cz - .24 * sc), .068 * sc, 8, .068 * sc, level=1)
        for s in (-1, 1):
            part.rod(DARK, (cx + s * .36 * sc, cy + .16 * sc, cz - .08 * sc),
                     (cx + s * .36 * sc, cy + .16 * sc, cz - .24 * sc), .030 * sc, 6, .026 * sc, level=1)
            part.rod(INK, (cx + s * .32 * sc, cy + .16 * sc, cz - .24 * sc),
                     (cx + s * .40 * sc, cy + .16 * sc, cz - .24 * sc), .078 * sc, 8, .078 * sc, level=1)


# ---------------------------------------------------------------------------
# 1. Colossal Twin-Hull Catamaran Superstructure, Side Hangars & 4 Hydro-Jets
# ---------------------------------------------------------------------------

def build_catamaran_hull_and_deck(m, hull):
    """Build 45.6m x 23.1m twin-pontoon catamaran supercarrier hull, hangars & 4 hydro-jets."""
    # --- A. Twin Massive Catamaran Pontoons (x = ±2.28*S, y = -7.68*S..+7.26*S) ---
    for s in (-1, 1):
        px = s * 2.28 * S
        # Lower Dark Armored Submerged Keel (z = 0.0 to 0.88*S -> sits below WaterlineMark 0.72*S!)
        hull.shell(DARK, [
            (-7.58 * S, px, .34 * S, .64 * S, .68 * S),
            (-6.35 * S, px, .42 * S, 1.56 * S, .84 * S),
            (-3.80 * S, px, .44 * S, 2.02 * S, .88 * S),
            (3.60 * S,  px, .44 * S, 2.04 * S, .88 * S),
            (6.15 * S,  px, .44 * S, 1.66 * S, .84 * S),
            (7.24 * S,  px, .54 * S, .98 * S, .66 * S),
        ], cut=.22)

        # Upper Ceramic-White & Cobalt-Blue Armored Catamaran Sponson Walls (z = 0.82*S..2.54*S)
        hull.shell(BONE, [
            (-7.68 * S, px, 1.66 * S, .78 * S, 1.54 * S),
            (-6.30 * S, px, 1.68 * S, 1.88 * S, 1.64 * S),
            (-3.60 * S, px, 1.68 * S, 2.24 * S, 1.68 * S),
            (3.80 * S,  px, 1.68 * S, 2.26 * S, 1.68 * S),
            (6.35 * S,  px, 1.68 * S, 1.92 * S, 1.62 * S),
            (7.26 * S,  px, 1.68 * S, 1.46 * S, 1.50 * S),
        ], cut=.20)

        # Bold Cobalt-Blue Bow Armor Strips, Side Structural Ribs & Glowing Cyan Trim Line
        slab(hull, TEAM, (px, -6.95 * S, 1.38 * S), sc3(1.42, 1.54, .56), rot=(18, 0, 0), chamfer=.10 * S)
        hull.box(LAMP, (px, -7.56 * S, 2.34 * S), sc3(.74, .18, .12), level=1)
        hull.box(LAMP, (s * 3.40 * S, -.40 * S, 2.24 * S), sc3(.06, 11.40, .09), level=1)
        hull.box(TEAM, (s * 3.38 * S, -4.40 * S, 1.68 * S), sc3(.16, 1.24, 1.42), .04 * S, level=1)
        hull.box(TEAM, (s * 3.38 * S, 2.65 * S, 1.68 * S), sc3(.16, 1.24, 1.42), .04 * S, level=1)

        # Twin Open Recessed Side Hangar Bays with Lowered Armored Ramp Doors
        for by_h in (-2.65 * S, .65 * S):
            hx = s * 3.32 * S
            hull.box(INK, (hx, by_h, 1.48 * S), sc3(.34, 1.56, 1.06), .04 * S)
            hull.box(LAMP, (hx - s * .08 * S, by_h, 1.92 * S), sc3(.10, 1.24, .09), level=1)
            hull.box(ACCENT, (hx, by_h, 1.48 * S), sc3(.14, 1.36, .88), level=0)
            slab(hull, STEEL, (hx + s * .42 * S, by_h, .96 * S), sc3(.84, 1.52, .12),
                 rot=(0, s * 10, 0), chamfer=.03 * S, level=1)
            slab(hull, BONE, (hx + s * .42 * S, by_h, .89 * S), sc3(.86, 1.56, .06),
                 rot=(0, s * 10, 0), chamfer=.02 * S, level=1)

        # Rear Catamaran Stern Vertical Vents & Inner Circular Hydro-Jet Thruster
        hull.box(DARK, (px, 7.26 * S, 1.78 * S), sc3(.92, .16, .66), .04 * S, level=1)
        for k in range(3):
            hull.box(STEEL, (px + (-.26 + k * .26) * S, 7.34 * S, 1.78 * S), sc3(.10, .04, .48), level=0)
        hull.rod(DARK, (px, 6.84 * S, .82 * S), (px, 7.42 * S, .82 * S), .52 * S, 14, .44 * S)
        hull.rod(TEAM, (px, 7.06 * S, .82 * S), (px, 7.38 * S, .82 * S), .55 * S, 14, .49 * S, level=1)
        hull.rod(INK, (px, 7.30 * S, .82 * S), (px, 7.44 * S, .82 * S), .36 * S, 12, .34 * S)
        hull.rod(LAMP, (px, 7.34 * S, .82 * S), (px, 7.45 * S, .82 * S), .30 * S, 12, .27 * S)

        # Massive External Cylindrical Side Propulsion Pod flanking Stern
        ex, ey, ez = s * 3.68 * S, 5.15 * S, 1.04 * S
        hull.box(DARK, (s * 3.30 * S, ey, ez + .12 * S), sc3(.56, 2.04, .56), .06 * S)
        hull.rod(BONE, (ex, ey - 1.24 * S, ez), (ex, ey + 1.18 * S, ez), .54 * S, 14, .54 * S)
        hull.rod(TEAM, (ex, ey - .98 * S, ez), (ex, ey - .42 * S, ez), .58 * S, 14, .58 * S)
        hull.rod(DARK, (ex, ey - 1.44 * S, ez), (ex, ey - 1.18 * S, ez), .44 * S, 12, .52 * S)
        hull.rod(LAMP, (ex, ey - 1.45 * S, ez), (ex, ey - 1.36 * S, ez), .28 * S, 10, .24 * S, level=1)
        hull.rod(DARK, (ex, ey + 1.14 * S, ez), (ex, ey + 1.56 * S, ez), .50 * S, 14, .40 * S)
        hull.rod(INK, (ex, ey + 1.44 * S, ez), (ex, ey + 1.58 * S, ez), .33 * S, 12, .30 * S)
        hull.rod(LAMP, (ex, ey + 1.48 * S, ez), (ex, ey + 1.59 * S, ez), .27 * S, 12, .24 * S)

        m.part('ExhaustInner' + ('R' if s < 0 else 'L'), hull, (px, 7.52 * S, .82 * S))
        m.part('ExhaustOuter' + ('R' if s < 0 else 'L'), hull, (ex, ey + 1.66 * S, ez))

    # --- B. Animated 4-Nozzle Cyan Hydro-Jet Propulsion Plumes ---
    plumes = m.part('SternPlumes', hull, sc3(0.0, 7.00, .92))
    for px, py, pz, r_p in (
        (-2.28 * S, 7.38 * S, .82 * S, .30 * S), (2.28 * S, 7.38 * S, .82 * S, .30 * S),
        (-3.68 * S, 6.66 * S, 1.04 * S, .27 * S), (3.68 * S, 6.66 * S, 1.04 * S, .27 * S),
    ):
        plumes.rod(LAMP, (px, py, pz), (px, py + .92 * S, pz), r_p * .78, 10, .04 * S)
        plumes.rod(ACCENT, (px, py - .04 * S, pz), (px, py + 1.68 * S, pz), r_p * 1.12, 12, .03 * S)
    waves(plumes, 'idle_loop', 'y', .10 * S, cycles=2)
    plumes.motion('move_loop', 'y', [
        (0, .38 * S), (.25, .64 * S), (.50, .42 * S), (.75, .66 * S), (1, .38 * S),
    ])
    waves(plumes, 'produce_loop', 'y', .08 * S, cycles=2)

    # --- C. Central Bridging Flight Deck Box (z = 2.68*S = 8.04m deck height!) ---
    hull.box(DARK, sc3(0.0, -.10, 2.24), sc3(6.52, 14.50, .64), .14 * S)
    hull.box(BONE, sc3(0.0, -.10, 2.52), sc3(6.92, 15.10, .24), .22 * S)
    hull.box(STEEL, sc3(0.0, -.10, 2.62), sc3(6.36, 14.48, .12), .16 * S)
    hull.box(LAMP, sc3(0.0, -7.52, 2.52), sc3(2.34, .18, .14))
    hull.box(TEAM, sc3(0.0, 7.46, 2.48), sc3(4.48, .22, .22), .05 * S, level=1)

    # Illuminated Cyan Runway Perimeter Strips & Crisp White Dashed Centerlines
    for sx_e in (-3.04 * S, -.12 * S, 3.04 * S):
        hull.box(LAMP, (sx_e, -.10 * S, 2.688 * S), sc3(.07, 13.70, .018), level=1)
    for by_e in (-7.02 * S, 6.82 * S):
        hull.box(LAMP, (0.0, by_e, 2.688 * S), sc3(6.14, .07, .018), level=1)
    for lx in (-1.56 * S, 1.48 * S):
        for k in range(13):
            dy_c = (-6.30 + k * 1.05) * S
            hull.box(BONE, (lx, dy_c, 2.688 * S), sc3(.12, .52, .016), level=1)
    for s in (-1, 1):
        for k in range(6):
            hull.box(BONE, (s * 3.36 * S, (-5.80 + k * 2.25) * S, 2.74 * S),
                     sc3(.22, .56, .14), .03 * S, level=1)

    # Port-Bow Horizontal Side Sensor Yardarm / Antenna Spar
    hull.rod(STEEL, sc3(-3.44, -4.60, 2.44), sc3(-4.28, -4.60, 2.44), .040 * S, 6, .022 * S, level=1)
    hull.rod(DARK, sc3(-3.44, -4.60, 2.72), sc3(-4.18, -4.60, 2.44), .024 * S, 6, .020 * S, level=0)

    # Godot Gameplay Reference Markers (Waterline, Air Factory Spawn/Takeoff, Landing Deck!)
    gz = 2.68 * S
    m.part('WaterlineMark', hull, sc3(0.0, 0.0, .72))
    m.part('WeldSparkPoint', hull, (-1.48 * S, -.80 * S, gz + .54 * S))
    m.part('SpawnPoint', hull, (1.48 * S, .15 * S, gz + .32 * JET_SC))
    m.part('RunwayPoint', hull, (1.48 * S, -7.00 * S, gz + .32 * JET_SC))
    m.part('TakeoffExit', hull, (1.48 * S, -9.60 * S, gz + 3.40 * S))
    m.part('LandingDeck', hull, (1.48 * S, 5.10 * S, gz + .32 * JET_SC))


# ---------------------------------------------------------------------------
# 2. Port-Side Arched Gantry Assembly Bay, 3 Welding Arms, Weld Arc & Crane
# ---------------------------------------------------------------------------

def build_gantry_assembly_bay(m, hull):
    """Build widened mobile Air-Factory gantry bay on Port Deck (-X) + Deck Crane."""
    gx, gy, gz = -1.48 * S, -.80 * S, 2.68 * S

    # 1. Twin Beveled Ceramic-White & Cobalt-Blue Gantry Arches (wide enough for Heavy Fighter!)
    for ay in (gy - 1.75 * S, gy + 1.75 * S):
        for s in (-1, 1):
            hull.box(BONE, (gx + s * 1.38 * S, ay, gz + .78 * S), sc3(.38, .48, 1.56), .06 * S)
            hull.box(TEAM, (gx + s * 1.38 * S, ay, gz + .26 * S), sc3(.42, .52, .52), .04 * S, level=1)
            slab(hull, BONE, (gx + s * 1.08 * S, ay, gz + 1.66 * S), sc3(.72, .46, .38),
                 rot=(0, -s * 36, 0), chamfer=.05 * S)
            slab(hull, TEAM, (gx + s * 1.08 * S, ay, gz + 1.82 * S), sc3(.74, .48, .12),
                 rot=(0, -s * 36, 0), chamfer=.03 * S, level=1)
        hull.box(BONE, (gx, ay, gz + 1.84 * S), sc3(1.94, .46, .32), .05 * S)
        hull.box(TEAM, (gx, ay, gz + 2.00 * S), sc3(2.00, .50, .12), .04 * S)
        hull.box(LAMP, (gx, ay - .24 * S, gz + 1.76 * S), sc3(1.36, .04, .08), level=1)

    # Overhead Steel Truss Girders connecting Front & Rear Gantry Arches
    for s in (-1, 1):
        hull.box(DARK, (gx + s * 1.14 * S, gy, gz + 1.68 * S), sc3(.16, 3.36, .22), .03 * S, level=1)
        for k in range(6):
            ky = gy + (-1.48 + k * .54) * S
            hull.rod(STEEL, (gx + s * 1.14 * S, ky, gz + 1.58 * S),
                     (gx + s * 1.14 * S, ky + .46 * S, gz + 1.78 * S), .024 * S, 6, .024 * S, level=0)

    # 2. True-Scale Fighter Jet under Active Assembly inside the Colossal Gantry Bay!
    assy = m.part('AssemblyJet', hull, (gx, gy, gz + .24 * S))
    assy.box(DARK, (gx, gy, gz + .07 * S), (1.10 * JET_SC, 1.85 * JET_SC, .14 * S), .03 * S)
    assy.box(LAMP, (gx, gy, gz + .145 * S), (.90 * JET_SC, 1.62 * JET_SC, .02 * S), level=0)
    build_carrier_jet_mesh(assy, gx, gy, gz + .15 * S + .318 * JET_SC, scale=JET_SC, gear_down=True)
    waves(assy, 'produce_loop', 'z', .05 * S)

    # 3. Three Articulated Industrial Robotic Welding Arms flanking the Gantry Bay!
    arm_specs = [
        (-1, gy - .48 * S, 'FL', 0.0),
        (-1, gy + .72 * S, 'RL', .45),
        (1,  gy - .55 * S, 'FR', .25),
    ]
    for s, ay, tag, phase in arm_specs:
        px = gx + s * 1.32 * S
        pz = gz + .54 * S
        hull.rod(DARK, (px, ay, gz), (px, ay, pz), .20 * S, 10, .16 * S)
        hull.rod(TEAM, (px, ay, pz - .12 * S), (px, ay, pz + .02 * S), .18 * S, 10, .16 * S, level=1)

        arm = m.part('WeldArm' + tag, hull, (px, ay, pz))
        p0 = Vector((px, ay, pz))
        p1 = Vector((gx + s * 1.12 * S, ay, gz + 1.44 * S))
        p2 = Vector((gx + s * .54 * S,  ay, gz + 1.14 * S))
        p3 = Vector((gx + s * .24 * S,  ay, gz + .72 * S))

        arm.rod(BONE, tuple(p0), tuple(p1), .088 * S, 8, .076 * S)
        arm.rod(DARK, (p1.x, ay - .09 * S, p1.z), (p1.x, ay + .09 * S, p1.z), .105 * S, 10, .105 * S)
        arm.rod(BONE, tuple(p1), tuple(p2), .074 * S, 8, .062 * S)
        arm.rod(TEAM, tuple(p1 + (p2 - p1) * .25), tuple(p1 + (p2 - p1) * .72),
                .082 * S, 8, .074 * S, level=1)
        arm.rod(DARK, tuple(p2), tuple(p3), .048 * S, 8, .028 * S)
        arm.rod(LAMP, tuple(p3), tuple(p3 + (Vector((gx, ay, gz + .50 * S)) - p3) * .42),
                .020 * S, 6, .010 * S, level=0)

        waves(arm, 'idle_loop', 'ry', -s * 2.0, phase=phase)
        t1 = (phase + .18) % 1.0
        t2 = (phase + .44) % 1.0
        t3 = (phase + .72) % 1.0
        arm.motion('produce_loop', 'ry', sorted([
            (0.0, s * 6.0), (t1, -s * 10.0), (t2, s * 11.0), (t3, -s * 9.0), (1.0, s * 6.0),
        ], key=lambda k: k[0]))
        arm.motion('deploy', 'ry', [(0, 0), (.18, s * 24), (.84, s * 26), (1, s * 26)])
        arm.motion('fold', 'ry', [(0, s * 26), (.34, s * 26), (.82, s * 2), (1, 0)])

    # 4. Dynamic Flashing Cyan Welding Arc (hidden inside deck box at z=2.24*S, pops up in produce_loop!)
    arc = m.part('WeldArc', hull, (gx, gy - .16 * S, 2.24 * S))
    orb(arc, LAMP, (gx, gy - .16 * S, 2.24 * S), .10 * S, 8)
    orb(arc, ACCENT, (gx, gy - .16 * S, 2.24 * S), .22 * S, 10)
    for k in range(4):
        ang = k * pi / 4
        dx, dy = .32 * S * cos(ang), .32 * S * sin(ang)
        arc.rod(ACCENT, (gx - dx, gy - .16 * S - dy, 2.24 * S),
                (gx + dx, gy - .16 * S + dy, 2.24 * S), .018 * S, 4, .012 * S, level=0)
    arc.motion('produce_loop', 'z', [
        (0.00, 0.0), (.10, 0.0), (.14, .98 * S), (.24, .96 * S), (.28, 0.0),
        (.44, 0.0), (.48, .98 * S), (.58, .94 * S), (.62, 0.0),
        (.76, 0.0), (.80, .98 * S), (.90, .96 * S), (.94, 0.0), (1.00, 0.0),
    ])

    # 5. Port-Bow Articulated Deck Crane
    kx, ky, kz = -3.02 * S, -2.75 * S, gz
    hull.rod(DARK, (kx, ky, kz), (kx, ky, kz + .24 * S), .34 * S, 10, .30 * S)
    crane = m.part('DeckCrane', hull, (kx, ky, kz + .24 * S))
    crane.box(BONE, (kx, ky, kz + .56 * S), sc3(.42, .44, .58), .06 * S)
    crane.box(TEAM, (kx, ky, kz + .76 * S), sc3(.34, .36, .16), .03 * S, level=1)
    crane.rod(BONE, (kx, ky, kz + .72 * S), (kx + .98 * S, ky + .68 * S, kz + 2.02 * S),
              .095 * S, 8, .062 * S)
    crane.rod(DARK, (kx, ky, kz + .90 * S), (kx + .96 * S, ky + .66 * S, kz + 2.04 * S),
              .026 * S, 6, .020 * S, level=1)
    crane.rod(SILVER, (kx + .96 * S, ky + .66 * S, kz + 2.00 * S),
              (kx + .96 * S, ky + .66 * S, kz + 1.28 * S), .018 * S, 6, .018 * S, level=1)
    crane.box(DARK, (kx + .96 * S, ky + .66 * S, kz + 1.22 * S), sc3(.12, .12, .14), .02 * S, level=1)

    waves(crane, 'idle_loop', 'rz', 6.0)
    waves(crane, 'produce_loop', 'rz', 32.0)

    # Secondary compact stern-port loading davit crane behind island
    hull.box(BONE, sc3(-3.14, 5.20, 3.06), sc3(.34, .34, .76), .04 * S, level=1)
    hull.rod(STEEL, sc3(-3.14, 5.20, 3.36), sc3(-3.76, 5.20, 4.18), .065 * S, 6, .042 * S, level=1)
    hull.rod(SILVER, sc3(-3.74, 5.20, 4.16), sc3(-3.74, 5.20, 3.44), .016 * S, 6, .016 * S, level=0)

    # Deck supply crate stacks neatly parked between gantry bay & island
    for cx_c, cy_c, sz_c in ((-1.35, 1.85, (.46, .48, .38)), (-1.85, 2.05, (.40, .40, .32))):
        hull.box(STEEL, (cx_c * S, cy_c * S, gz + sz_c[2] * .5 * S), sc3(*sz_c), .03 * S, level=1)
        hull.box(BONE, (cx_c * S, cy_c * S, gz + (sz_c[2] + .02) * S),
                 sc3(sz_c[0] * .8, sz_c[1] * .8, .04), level=0)


# ---------------------------------------------------------------------------
# 3. Starboard Launch Runway: Blast Deflectors, 2 Staging Jets & Launching Jet
# ---------------------------------------------------------------------------

def build_flight_deck_jets_and_deflectors(m, hull):
    """Build folding blast deflectors, 2 true-scale parked jets & 1 catapult launching jet."""
    gz = 2.68 * S
    jet_cz = gz + .318 * JET_SC  # Exact height so fighter wheels rest flush on flight deck!

    # 1. Three Hinged Jet Blast Deflectors (2 on Port Catapult + 1 behind Launching Jet!)
    for dx, dy, tag in ((-2.00 * S, -3.25 * S, 'PL'), (-1.02 * S, -3.25 * S, 'PR'),
                        (1.48 * S, 1.25 * S, 'SR')):
        for ddx in (-.26 * S, .26 * S):
            hull.box(DARK, (dx + ddx, dy, gz + .04 * S), sc3(.10, .18, .12), .02 * S, level=1)
        defl = m.part('BlastDeflector' + tag, hull, (dx, dy, gz + .04 * S))
        slab(defl, STEEL, (dx, dy - .02 * S, gz + .26 * S), sc3(.82, .09, .42),
             rot=(22, 0, 0), chamfer=.03 * S)
        slab(defl, DARK, (dx, dy + .03 * S, gz + .26 * S), sc3(.68, .06, .34),
             rot=(22, 0, 0), level=1)
        defl.motion('deploy', 'rx', [(0, 0), (.12, 14), (.28, 76), (.40, 78), (1, 78)])
        defl.motion('fold', 'rx', [(0, 78), (.34, 78), (.82, 4), (1, 0)])

    # Static blast deflector behind rear staging squadron
    slab(hull, STEEL, (1.48 * S, 5.55 * S, gz + .26 * S), sc3(.88, .09, .42),
         rot=(22, 0, 0), chamfer=.03 * S, level=1)

    # 2. Two True-Scale Parked Squadron Fighter Jets on Starboard-Aft Runway (sells huge scale!)
    build_carrier_jet_mesh(hull, 1.48 * S, 2.75 * S, jet_cz, scale=JET_SC, gear_down=True)
    build_carrier_jet_mesh(hull, 1.48 * S, 4.65 * S, jet_cz, scale=JET_SC, gear_down=True)

    # 3. Animated Catapult Launching Fighter Jet (Starboard-Mid Runway, x=+1.48*S, y=+0.15*S!)
    jx, jy = 1.48 * S, .15 * S
    j_roll = m.part('LaunchRoll', hull, (jx, jy, jet_cz))
    j_lift = m.part('LaunchLift', j_roll, (jx, jy, jet_cz))
    j_jet = m.part('LaunchJet', j_lift, (jx, jy, jet_cz))
    build_carrier_jet_mesh(j_jet, jx, jy, jet_cz, scale=JET_SC, gear_down=True)

    # Twin Afterburner Plumes tucked hidden inside engines at rest, flare brightly on 'deploy'!
    j_plume = m.part('LaunchPlume', j_jet, (jx, jy + .90 * JET_SC, jet_cz + .03 * JET_SC))
    for sx in (-.22 * JET_SC, .22 * JET_SC):
        j_plume.rod(LAMP, (jx + sx, jy + .92 * JET_SC, jet_cz + .03 * JET_SC),
                    (jx + sx, jy + .44 * JET_SC, jet_cz + .03 * JET_SC),
                    .082 * JET_SC, 8, .022 * JET_SC)
        j_plume.rod(ACCENT, (jx + sx, jy + .96 * JET_SC, jet_cz + .03 * JET_SC),
                    (jx + sx, jy + .32 * JET_SC, jet_cz + .03 * JET_SC),
                    .105 * JET_SC, 10, .020 * JET_SC)

    # Dramatic Supercarrier Catapult Launch down 23m runway & climb off the bow!
    j_roll.motion('deploy', 'y', [(0, 0), (.22, 0), (.42, -2.50 * S), (.68, -6.60 * S), (1, -9.60 * S)])
    j_lift.motion('deploy', 'z', [(0, 0), (.60, 0), (.76, .78 * S), (.90, 2.15 * S), (1, 3.40 * S)])
    j_jet.motion('deploy', 'rx', [(0, 0), (.56, 0), (.74, -14), (.90, -18), (1, -16)])
    j_plume.motion('deploy', 'y', [
        (0, 0), (.16, 0), (.24, .78 * JET_SC), (.56, 1.08 * JET_SC),
        (.84, 1.18 * JET_SC), (1, 1.08 * JET_SC),
    ])

    j_roll.motion('fold', 'y', [(0, -9.60 * S), (.12, 0), (1, 0)])
    j_lift.motion('fold', 'z', [(0, 3.40 * S), (.12, 0), (1, 0)])
    j_jet.motion('fold', 'rx', [(0, -16), (.12, 0), (1, 0)])
    j_plume.motion('fold', 'y', [(0, 1.08 * JET_SC), (.10, 0), (1, 0)])


# ---------------------------------------------------------------------------
# 4. Tall Multi-Tiered Command Island & 3 Spinning Radars (Detail Breakdown!)
# ---------------------------------------------------------------------------

def build_command_island(m, hull):
    """Build towering 3-tier supercarrier island on Port-Rear (-X, +Y) reaching z=21.0m."""
    ix, iy, iz = -2.28 * S, 3.65 * S, 2.68 * S

    # Tier 1: Lower Armored Island Superstructure Base
    hull.box(BONE, (ix, iy, iz + .62 * S), sc3(1.76, 2.58, 1.24), .14 * S, bevel=.03 * S)
    hull.box(DARK, (ix, iy - 1.28 * S, iz + .42 * S), sc3(.72, .12, .72), .03 * S, level=1)
    hull.box(STEEL, (ix + .90 * S, iy + .12 * S, iz + .64 * S), sc3(.08, 1.48, .54), .02 * S, level=1)
    for dy_w in (-.48 * S, .12 * S, .72 * S):
        hull.box(DARK, (ix + .89 * S, iy + dy_w, iz + .88 * S), sc3(.06, .34, .22), .015 * S, level=1)
        hull.box(LAMP, (ix + .91 * S, iy + dy_w, iz + .88 * S), sc3(.02, .26, .12), level=0)
    hull.rod(LAMP, (ix + .88 * S, iy - .82 * S, iz + .18 * S),
             (ix + .88 * S, iy + 1.48 * S, iz + .18 * S), .035 * S, 6, .035 * S, level=0)

    # Tier 2: Flared Panoramic Flight-Control Bridge Deck
    slab(hull, BONE, (ix, iy - .18 * S, iz + 1.42 * S), sc3(1.94, 2.42, .42),
         chamfer=.26 * S, taper=(1.12, 1.08))
    slab(hull, INK, (ix, iy - .22 * S, iz + 1.76 * S), sc3(2.06, 2.38, .34),
         chamfer=.28 * S, taper=(1.04, 1.04))
    slab(hull, ACCENT, (ix, iy - .22 * S, iz + 1.76 * S), sc3(2.10, 2.42, .26),
         chamfer=.28 * S, taper=(1.04, 1.04))
    slab(hull, LAMP, (ix, iy - .22 * S, iz + 1.76 * S), sc3(2.08, 2.40, .12),
         chamfer=.28 * S, level=1)
    for dy_m in (-1.10 * S, -.40 * S, .30 * S, .90 * S):
        hull.box(DARK, (ix + 1.04 * S, iy + dy_m, iz + 1.76 * S), sc3(.06, .08, .36), level=1)
        hull.box(DARK, (ix - 1.04 * S, iy + dy_m, iz + 1.76 * S), sc3(.06, .08, .36), level=1)
    slab(hull, BONE, (ix, iy - .18 * S, iz + 2.04 * S), sc3(2.22, 2.66, .24),
         chamfer=.30 * S, taper=(.90, .90))
    slab(hull, TEAM, (ix, iy - .18 * S, iz + 2.18 * S), sc3(1.84, 2.24, .09),
         chamfer=.22 * S, level=1)
    hull.box(BONE, (ix, iy + .34 * S, iz + 2.48 * S), sc3(1.42, 1.54, .56), .12 * S)
    hull.box(DARK, (ix, iy - .42 * S, iz + 2.52 * S), sc3(.92, .08, .22), .02 * S, level=1)
    hull.box(LAMP, (ix, iy - .46 * S, iz + 2.52 * S), sc3(.76, .03, .11), level=0)

    # Tier 3: Tall Naval Radar Mast & Cross-Yardarms rising to z = 21.0m!
    mx, my, mz = ix, iy + .38 * S, iz + 2.76 * S
    hull.rod(BONE, (mx, my, mz), (mx, my, mz + 1.48 * S), .22 * S, 10, .10 * S)
    hull.rod(TEAM, (mx, my, mz + .42 * S), (mx, my, mz + .64 * S), .21 * S, 10, .19 * S, level=1)
    hull.box(BONE, (mx, my, mz + .96 * S), sc3(1.36, .14, .12), .03 * S)
    hull.box(TEAM, (mx, my, mz + 1.24 * S), sc3(.78, .12, .10), .02 * S, level=1)
    hull.rod(BONE, (mx, my, mz + 1.42 * S), (mx, my, mz + 1.56 * S), .16 * S, 10, .10 * S)
    orb(hull, LAMP, (mx, my, mz + 1.58 * S), .06 * S, 8, level=0)

    # 1. Twin Spinning Parabolic Satellite Radar Dishes flanking Island Roof
    for sx, sy, label, spin_dir in ((-.58 * S, -.46 * S, '1', 1), (.58 * S, -.16 * S, '2', -1)):
        rx, ry, rz = ix + sx, iy + sy, iz + 2.24 * S
        hull.rod(DARK, (rx, ry, rz - .06 * S), (rx, ry, rz + .08 * S), .14 * S, 10, .12 * S)
        dish = m.part('RadarDish' + label, hull, (rx, ry, rz))
        dish.rod(STEEL, (rx, ry, rz + .06 * S), (rx, ry, rz + .30 * S), .058 * S, 8, .048 * S)
        p_b = (rx, ry + .08 * S, rz + .36 * S)
        p_m = (rx, ry - .02 * S, rz + .44 * S)
        p_r = (rx, ry - .16 * S, rz + .56 * S)
        p_t = (rx, ry - .32 * S, rz + .68 * S)
        dish.rod(DARK, p_b, p_m, .08 * S, 12, .32 * S)
        dish.rod(BONE, p_m, p_r, .34 * S, 12, .30 * S)
        dish.rod(SILVER, p_m, (rx, ry - .08 * S, rz + .50 * S), .27 * S, 12, .25 * S, level=1)
        dish.rod(STEEL, p_m, p_t, .024 * S, 6, .014 * S, level=1)
        dish.rod(LAMP, p_t, (rx, ry - .35 * S, rz + .71 * S), .034 * S, 6, .020 * S, level=0)

        for clip, turns in (('idle_loop', 1), ('move_loop', 1), ('produce_loop', 2),
                            ('deploy', 2), ('fold', 1), ('fire_air', 2)):
            dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    # 2. Primary Rotating Air-Search Bar Radar Array mounted high on Main Mast
    top_r = m.part('TopRadar', hull, (mx, my - .18 * S, mz + .76 * S))
    top_r.box(DARK, (mx, my - .18 * S, mz + .76 * S), sc3(.16, .24, .18), .02 * S)
    top_r.box(BONE, (mx, my - .28 * S, mz + .78 * S), sc3(.88, .10, .28), .03 * S)
    top_r.box(TEAM, (mx, my - .32 * S, mz + .78 * S), sc3(.72, .04, .16), .01 * S, level=1)
    for clip, turns in (('idle_loop', 1), ('move_loop', 1), ('produce_loop', 2),
                        ('deploy', 2), ('fold', 1), ('fire_air', 2)):
        top_r.motion(clip, 'rz', [(k / 24, 360.0 * turns * k / 24) for k in range(25)])

    # Secondary comms whip masts behind island
    for dx_a, h_a, idx in ((.58 * S, 1.06 * S, '0'), (.42 * S, .74 * S, '1')):
        build_antenna(m, hull, (ix + dx_a, iy + .82 * S, iz + 2.74 * S), height=h_a,
                      label='Isl' + idx, beacon=False, sway_deg=1.8)


# ---------------------------------------------------------------------------
# 5. ANTI-AIR DEFENSE ONLY: 2 Stern Twin AA Turrets + 1 Mid-Island AA Missile Pod
# ---------------------------------------------------------------------------

def build_anti_air_only_defenses(m, hull):
    """Build 3 dedicated Anti-Air ONLY defense turrets (fire ONLY in 'fire_air'!)."""
    aa_r = [(0, 0), (.07, .12 * S), (.20, .01 * S), (.50, 0), (.57, .12 * S), (.72, .01 * S), (1, 0)]
    aa_l = [(0, 0), (.25, 0), (.32, .12 * S), (.46, .01 * S), (.75, 0), (.82, .12 * S), (.96, .01 * S), (1, 0)]

    tz = 2.68 * S
    # --- A. Two Stern Twin-Barrel AA Autocannon Turrets ---
    for sx, sy, label, keys, phase in (
        (-2.72 * S, 6.22 * S, 'L', aa_l, 0.0),
        (2.86 * S,  6.42 * S, 'R', aa_r, .5),
    ):
        hull.rod(DARK, (sx, sy, tz), (sx, sy, tz + .22 * S), .48 * S, 12, .42 * S)
        hull.rod(TEAM, (sx, sy, tz + .14 * S), (sx, sy, tz + .26 * S), .44 * S, 12, .40 * S, level=1)

        tur = m.part('AATurret' + label, hull, (sx, sy, tz + .26 * S))
        tur.box(BONE, (sx, sy + .04 * S, tz + .48 * S), sc3(.68, .78, .44), .09 * S)
        tur.box(TEAM, (sx, sy + .12 * S, tz + .70 * S), sc3(.48, .48, .10), .04 * S, level=1)
        tur.box(DARK, (sx, sy - .30 * S, tz + .50 * S), sc3(.50, .18, .28), .04 * S, level=1)
        waves(tur, 'idle_loop', 'rz', 20.0, phase=phase)

        pitch = m.part('AAPitch' + label, tur, (sx, sy - .16 * S, tz + .52 * S))
        pitch.box(STEEL, (sx, sy - .28 * S, tz + .52 * S), sc3(.44, .34, .24), .04 * S, level=1)
        pitch.motion('fire_air', 'rx', [(0, 0), (.12, -42), (.82, -42), (1, 0)])

        slide = m.part('AAGunSlide' + label, pitch, (sx, sy - .36 * S, tz + .52 * S))
        for dx_b in (-.11 * S, .11 * S):
            slide.rod(DARK, (sx + dx_b, sy - .32 * S, tz + .52 * S),
                      (sx + dx_b, sy - 1.18 * S, tz + .52 * S), .052 * S, 8, .042 * S)
            slide.rod(STEEL, (sx + dx_b, sy - 1.06 * S, tz + .52 * S),
                      (sx + dx_b, sy - 1.28 * S, tz + .52 * S), .064 * S, 8, .056 * S, level=1)
            slide.rod(LAMP, (sx + dx_b, sy - 1.25 * S, tz + .52 * S),
                      (sx + dx_b, sy - 1.31 * S, tz + .52 * S), .032 * S, 6, .026 * S, level=0)

        m.part('AAMuzzle' + label, slide, (sx, sy - 1.38 * S, tz + .52 * S))
        slide.motion('fire_air', 'y', keys)

    # --- B. Mid-Island Compact 4-Tube AA Interceptor Missile Turret ---
    mx, my, mz = -1.62 * S, 1.88 * S, tz
    hull.rod(DARK, (mx, my, mz), (mx, my, mz + .18 * S), .36 * S, 10, .32 * S)
    m_tur = m.part('AATurretMid', hull, (mx, my, mz + .18 * S))
    m_tur.box(BONE, (mx, my, mz + .34 * S), sc3(.54, .54, .30), .06 * S)
    m_tur.box(TEAM, (mx, my, mz + .48 * S), sc3(.38, .38, .08), .03 * S, level=1)
    waves(m_tur, 'idle_loop', 'rz', -22.0)

    m_pitch = m.part('AAMissilePitch', m_tur, (mx, my, mz + .46 * S))
    m_pitch.motion('fire_air', 'rx', [(0, 0), (.12, -46), (.82, -46), (1, 0)])

    m_pod = m.part('AAMissilePod', m_pitch, (mx, my, mz + .46 * S))
    m_pod.box(DARK, (mx, my, mz + .52 * S), sc3(.56, .58, .38), .05 * S)
    m_pod.box(INK, (mx, my - .28 * S, mz + .52 * S), sc3(.44, .06, .30), .02 * S)
    for dx_m in (-.11 * S, .11 * S):
        for dz_m in (-.075 * S, .075 * S):
            m_pod.rod(SILVER, (mx + dx_m, my - .26 * S, mz + .52 * S + dz_m),
                      (mx + dx_m, my - .38 * S, mz + .52 * S + dz_m), .042 * S, 6, .016 * S)

    m.part('AAMuzzleMid', m_pod, (mx, my - .44 * S, mz + .52 * S))
    m.part('AirMuzzle', m_pod, (mx, my - .44 * S, mz + .52 * S))
    m_pod.motion('fire_air', 'y', [(0, 0), (.10, .16 * S), (.28, .08 * S), (.68, .01 * S), (1, 0)])


# ---------------------------------------------------------------------------
# Main Colossal Aircraft Carrier & Air Factory Ship Assembly
# ---------------------------------------------------------------------------

def build_aircraft_carrier(lod):
    m = Model('AircraftCarrier', 41, lod)

    hull = m.part('Hull', m.root, sc3(0.0, 0.0, .72))

    build_catamaran_hull_and_deck(m, hull)
    build_gantry_assembly_bay(m, hull)
    build_flight_deck_jets_and_deflectors(m, hull)
    build_command_island(m, hull)
    build_anti_air_only_defenses(m, hull)

    # Majestic Slow Colossal Supercarrier Ocean Heave & Subtle Roll (1 trans + 1 rot!)
    waves(hull, 'idle_loop', 'z', .035 * S)
    waves(hull, 'idle_loop', 'ry', .55)
    waves(hull, 'move_loop', 'z', .048 * S, cycles=2)
    waves(hull, 'produce_loop', 'z', .028 * S)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='aircraft_carrier',
        build_fn=build_aircraft_carrier,
        theme=CARRIER_THEME,
        accent_cfg=CARRIER_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=4.8 * S,
        cam_views=[('hero', (.66, -1, .52)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )