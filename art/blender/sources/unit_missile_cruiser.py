"""Standalone Capital Naval Unit: Missile Launch Cruiser Ship.
Strictly aligned to 'Tàu bệ phóng tên lửa (Missile Launch Cruiser Ship).png' & '3d.png'.
Produced by the Ship Factory ('ship_factory').
Key Systems & Mechanics:
  - 8-Missile Onboard Arsenal (must fabricate missiles before launching):
      * 4 Forward Concealed VLS Silos (FwdHatch1..4, FwdMissile1..4, FwdPlume1..4):
        dedicated individual clips 'launch_1', 'launch_2', 'launch_3', 'launch_4'
        open ONLY the chosen numbered cell and fire that missile vertically!
      * 4 Aft Reserve Missiles (AftMissile1..4) standing behind the funnel:
        retract downward below deck ('reload_bay' or per-node in Godot) to reload
        the forward silos; rise from aft fabricator during 'produce_loop'.
  - 4x 360-Degree Dual-Barrel Defense Turrets (TurretMidL/R, TurretAftL/R):
      * Free 360-deg yaw tracking in combat (no rz keys in fire_ground/fire_air),
        firing at both Ground/Sea ('fire_ground') and Air ('fire_air').
  - Active Radar Overdrive ('deploy' -> 'radar_loop' -> 'fold'):
      * Raises mast RadarExtender + glowing RadarPulseRing & boosts radar spin to
        detect submerged submarines ('attack_sub') and amplify weapon range!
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

# Modern Guided-Missile Cruiser palette: stealth ceramic white, cobalt trim, navy keel & cyan
CRUISER_THEME = {
    'ink': (.010, .016, .026),
    'dark': (.042, .064, .102),
    'steel': (.19, .24, .32),
    'silver': (.48, .56, .65),
    'bone': (.86, .90, .94),
    'team': (.05, .29, .84),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: translucent glowing cyan plasma for VLS plumes, radar halo, glass & wake
CRUISER_PLASMA = {
    'name': 'BS_CruiserPlasma',
    'color': (.16, .95, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .52,
    'emission': 3.6,
}
REF_IMAGE = 'Tàu bệ phóng tên lửa (Missile Launch Cruiser Ship) 3d.png'

# Dedicated clips: onboard missile fabrication, aft-to-fwd reload, radar boost & 4 numbered launches!
EXTRA_CLIPS = {
    'produce_loop': (236, 48),
    'reload_bay': (292, 48),
    'radar_loop': (348, 36),
    'launch_1': (392, 48),
    'launch_2': (448, 48),
    'launch_3': (504, 48),
    'launch_4': (560, 48),
}


# ---------------------------------------------------------------------------
# Reusable Cruiser Strategic Missile & Exhaust Plume Geometry (Height = 1.60m)
# ---------------------------------------------------------------------------

def build_cruiser_missile(part, bx, by, bz, height=1.60):
    """Build vertical strategic missile matching both forward VLS & aft reserve racks 1:1."""
    sc = height / 1.60
    # Engine bell & lower thrust ring (0.00 -> 0.16)
    part.rod(DARK, (bx, by, bz), (bx, by, bz + .12 * sc), .125 * sc, 12, .085 * sc)
    part.rod(LAMP, (bx, by, bz + .01 * sc), (bx, by, bz + .05 * sc), .065 * sc, 8, .052 * sc, level=0)
    # Ceramic-white booster fuselage + royal-blue bands + dark interstage ring (0.12 -> 1.16)
    part.rod(BONE, (bx, by, bz + .12 * sc), (bx, by, bz + .42 * sc), .162 * sc, 14, .162 * sc)
    part.rod(TEAM, (bx, by, bz + .42 * sc), (bx, by, bz + .50 * sc), .168 * sc, 14, .168 * sc)
    part.rod(BONE, (bx, by, bz + .50 * sc), (bx, by, bz + .96 * sc), .162 * sc, 14, .162 * sc)
    part.rod(DARK, (bx, by, bz + .96 * sc), (bx, by, bz + 1.08 * sc), .158 * sc, 14, .158 * sc, level=1)
    part.rod(LAMP, (bx, by, bz + 1.01 * sc), (bx, by, bz + 1.05 * sc), .164 * sc, 12, .164 * sc, level=0)
    # Tapered white warhead + royal-blue pointed apex cone (1.08 -> 1.60)
    part.rod(BONE, (bx, by, bz + 1.08 * sc), (bx, by, bz + 1.36 * sc), .160 * sc, 14, .112 * sc)
    part.rod(TEAM, (bx, by, bz + 1.35 * sc), (bx, by, bz + 1.60 * sc), .114 * sc, 12, .016 * sc)
    # 4 Swept Stabilizer Tail Fins (radial span = 0.24m -> fits cleanly in 0.66m silo & 0.56m rack!)
    for k in range(4):
        ang = k * (pi / 2)
        rad = Vector((cos(ang), sin(ang), 0.0))
        tan = Vector((-sin(ang), cos(ang), 0.0))
        f_r = Vector((bx, by, bz + .28 * sc)) + rad * (.14 * sc)
        f_t = Vector((bx, by, bz + .17 * sc)) + rad * (.245 * sc)
        span_v = f_t - f_r
        sl = span_v.length
        e_sp = span_v.normalized()
        e_ch = tan.cross(e_sp).normalized()
        if e_ch.z < 0:
            e_ch = -e_ch
        oriented_prism(part, TEAM if k % 2 == 0 else DARK, (f_r + f_t) * .5,
                       e_ch, tan, e_sp,
                       [(-sl * .50, .36 * sc, .030 * sc), (sl * .50, .14 * sc, .018 * sc)],
                       chamfer_ratio=.12, level=1)


def build_hidden_vls_plume(part, bx, by, bz):
    """Build glowing cyan VLS rocket exhaust plume tucked INSIDE missile core at rest!"""
    # Built at z = bz + 0.14 .. bz + 0.96 (radius <= 0.135 < 0.162 missile body -> 100% hidden!)
    # Translating z = -0.96 shoots the blazing plasma cone straight out the nozzle!
    part.rod(LAMP, (bx, by, bz + .94), (bx, by, bz + .42), .095, 10, .028)
    part.rod(ACCENT, (bx, by, bz + .96), (bx, by, bz + .14), .135, 12, .022)


# ---------------------------------------------------------------------------
# 1. Sleek Stealth Guided-Missile Cruiser Monohull, Propellers & Helipad
# ---------------------------------------------------------------------------

def build_cruiser_hull(m, hull, lod):
    """Build stealth monohull with bulbous bow, side lifeboat bay, stern props & helipad."""
    # 1. Lower Submerged Navy-Dark Hull + Bulbous Bow (z = 0.00 to 0.90, below WaterlineMark 0.78!)
    hull.shell(DARK, [
        (-8.40, 0.0, .42, .22, .38),
        (-7.40, 0.0, .44, 1.48, .82),
        (-5.40, 0.0, .46, 3.05, .90),
        (-2.60, 0.0, .46, 4.10, .92),
        (2.80,  0.0, .46, 4.24, .92),
        (6.40,  0.0, .50, 3.84, .84),
        (8.15,  0.0, .64, 3.04, .56),
    ], cut=.22)
    # Prominent Submerged Sonar Bulbous Bow Dome protruding under stem (Front & Side Views!)
    hull.rod(DARK, (0.0, -7.85, .28), (0.0, -8.55, .24), .34, 12, .16)
    hull.rod(INK, (0.0, -8.50, .24), (0.0, -8.72, .24), .16, 10, .04, level=1)

    # 2. Cobalt-Blue Waterline Armored Belt wrapping entire perimeter (z = 0.78 to 1.08!)
    hull.shell(TEAM, [
        (-8.32, 0.0, .92, .28, .26),
        (-7.25, 0.0, .92, 1.88, .32),
        (-5.40, 0.0, .92, 3.42, .34),
        (-2.60, 0.0, .92, 4.44, .34),
        (2.80,  0.0, .92, 4.58, .34),
        (6.40,  0.0, .92, 4.18, .34),
        (8.18,  0.0, .92, 3.42, .32),
    ], cut=.20)

    # 3. Upper Faceted Ceramic-White Stealth Cruiser Freeboard Hull (z = 1.04 to 2.38!)
    hull.shell(BONE, [
        (-8.36, 0.0, 1.78, .32, 1.38),
        (-7.15, 0.0, 1.76, 2.08, 1.44),
        (-5.30, 0.0, 1.74, 3.64, 1.44),
        (-2.50, 0.0, 1.72, 4.56, 1.38),
        (2.80,  0.0, 1.70, 4.68, 1.36),
        (6.40,  0.0, 1.66, 4.28, 1.28),
        (8.18,  0.0, 1.64, 3.52, 1.22),
    ], cut=.20)

    # Recessed Dark-Steel Main Weather Deck (Bow y=-8.0..-2.2, Stern Helipad y=+4.2..+7.95)
    hull.box(STEEL, (0.0, -4.60, 2.38), (3.42, 5.10, .14), .10)
    hull.box(STEEL, (0.0, 6.05, 2.26), (3.48, 3.64, .14), .08)
    # Raised White Armored Gunwale Bulwarks framing bow & stern decks
    for s in (-1, 1):
        hull.box(BONE, (s * 1.98, -3.90, 2.52), (.20, 4.10, .24), .04, level=1)
        hull.box(BONE, (s * 1.92, 6.05, 2.40), (.20, 3.68, .22), .04, level=1)
        # Signature Diagonal Cobalt Bow Stripe & Glowing Cyan Hull Side Strips (Iso & Side Views!)
        slab(hull, TEAM, (s * 1.28, -6.58, 1.68), (.16, .66, 1.38), rot=(0, 0, -s * 28), level=1)
        hull.box(LAMP, (s * 1.42, -6.85, .96), (.05, .42, .08), level=1)
        hull.box(LAMP, (s * 2.32, -.60, 1.12), (.05, 3.80, .085), level=1)
        hull.box(LAMP, (s * 2.24, 3.65, 1.12), (.05, 2.20, .075), level=1)
        # Anchor hawsepipe pockets on bow cheeks (Front View!)
        hull.box(DARK, (s * 1.22, -6.68, 1.88), (.16, .34, .26), .03, level=1)
        # Amidships recessed utility/lifeboat deck alcoves (Iso & Side Views!)
        hull.box(DARK, (s * 1.84, 2.20, 2.58), (.58, 1.66, .52), .04, level=1)
        # Compact white rescue lifeboat stowed in side alcove
        if lod <= 1:
            hull.shell(BONE, [
                (1.62, s * 1.88, 2.56, .22, .16),
                (2.20, s * 1.88, 2.56, .38, .22),
                (2.78, s * 1.88, 2.56, .20, .15),
            ], cut=.20)
        hull.box(TEAM, (s * 1.88, 2.20, 2.66), (.28, .86, .04), level=0)

    # Bow Anchor Capstan Winch & Forward Armored Hatch Block (Iso View foreground!)
    hull.box(DARK, (0.0, -7.08, 2.48), (.92, .72, .12), .02, level=1)
    for sx in (-.26, .26):
        hull.rod(STEEL, (sx, -7.24, 2.56), (sx, -6.88, 2.56), .085, 8, .085, level=1)
    hull.box(BONE, (0.0, -6.08, 2.56), (1.06, .92, .28), .06)
    hull.box(TEAM, (0.0, -6.08, 2.70), (.64, .56, .06), .02, level=1)
    hull.box(LAMP, (0.0, -6.54, 2.58), (.36, .04, .08), level=0)

    # Aft Helipad Deck Markings, Glowing Edge Strips & Stern Flagstaff (Back & Iso Views!)
    hull.box(LAMP, (0.0, 6.18, 2.34), (2.24, .05, .016), level=1)
    hull.box(LAMP, (0.0, 7.62, 2.34), (2.24, .05, .016), level=1)
    for s in (-1, 1):
        hull.box(LAMP, (s * 1.12, 6.90, 2.34), (.05, 1.48, .016), level=1)
    hull.box(BONE, (0.0, 6.90, 2.34), (.62, .08, .014), level=0)
    for s in (-1, 1):
        hull.box(BONE, (s * .28, 6.90, 2.34), (.08, .72, .014), level=0)
    # Stern rail & glowing marker pole
    hull.box(DARK, (0.0, 8.02, 2.56), (3.18, .06, .06), level=1)
    hull.rod(STEEL, (0.0, 7.98, 2.34), (0.0, 7.98, 3.42), .028, 6, .014, level=1)
    orb(hull, LAMP, (0.0, 7.98, 3.44), .045, 6, level=0)

    # 4. Twin Submerged Stern Propellers, Shafts, Hydro-Wakes & Central Rudder (Back & Side Views!)
    hull.box(DARK, (0.0, 7.56, .28), (.10, .58, .54), .02)
    hull.box(STEEL, (0.0, 7.62, .28), (.12, .44, .46), .02, level=1)

    for s, label, spin_dir in ((-1, 'R', 1), (1, 'L', -1)):
        px, py, pz = s * 1.02, 7.12, .26
        hull.rod(STEEL, (s * .88, 5.55, .44), (px, py, pz), .068, 8, .060)
        hull.rod(DARK, (s * .96, 6.65, .64), (px, py - .14, pz), .042, 6, .038, level=1)

        # Spinning 4-Blade Marine Propeller
        prop = m.part('PropSpin' + label, hull, (px, py, pz))
        prop.rod(DARK, (px, py - .08, pz), (px, py + .14, pz), .088, 10, .052)
        for k in range(4):
            ang = k * (pi / 2)
            e_r = Vector((cos(ang), 0.0, sin(ang)))
            e_t = Vector((-sin(ang), .38, cos(ang))).normalized()
            e_n = e_r.cross(e_t).normalized()
            oriented_prism(prop, SILVER if k % 2 == 0 else BONE,
                           Vector((px, py + .02, pz)) + e_r * .18,
                           e_t, e_n, e_r,
                           [(-.14, .11, .022), (.14, .08, .014)], chamfer_ratio=.12)

        # Subtle underwater glowing cyan hydro-wake plume behind each propeller
        wake = m.part('HydroWake' + label, hull, (px, py + .14, pz))
        wake.rod(LAMP, (px, py + .12, pz), (px, py + .62, pz), .12, 8, .03)
        wake.rod(ACCENT, (px, py + .10, pz), (px, py + 1.08, pz), .18, 10, .02, level=0)
        m.part('Exhaust' + label, hull, (px, py + .24, pz))

        for clip, turns in (
            ('idle_loop', 2), ('move_loop', 6), ('deploy', 2), ('fold', 2),
            ('produce_loop', 2), ('reload_bay', 2), ('radar_loop', 3),
            ('fire_ground', 2), ('fire_air', 2),
            ('launch_1', 2), ('launch_2', 2), ('launch_3', 2), ('launch_4', 2),
        ):
            prop.motion(clip, 'ry', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])
        waves(wake, 'idle_loop', 'y', .06, cycles=2)
        wake.motion('move_loop', 'y', [(0, .24), (.25, .42), (.50, .26), (.75, .44), (1, .24)])

    # Godot Reference Markers: Waterline & Radar Center
    m.part('WaterlineMark', hull, (0.0, 0.0, .78))
    m.part('RadarOrigin', hull, (0.0, .62, 7.65))


# ---------------------------------------------------------------------------
# 2. 4 Concealed Forward Numbered VLS Silos (1-4) + 2 Robotic Loader Arms
# ---------------------------------------------------------------------------

def build_forward_vls_silos(m, hull):
    """Build 4 numbered concealed forward VLS silos (1..4) with individual hatch & launch clips!
    Cell numbering:
      1 = Front-Left  (-0.64, -4.62)  -> 'launch_1'
      2 = Front-Right (+0.64, -4.62)  -> 'launch_2'
      3 = Rear-Left   (-0.64, -3.48)  -> 'launch_3'
      4 = Rear-Right  (+0.64, -3.48)  -> 'launch_4'
    """
    hull.box(BONE, (0.0, -4.05, 2.46), (2.34, 2.42, .20), .05)
    hull.box(DARK, (0.0, -4.05, 2.50), (2.16, 2.24, .14), .03)
    hull.box(BONE, (0.0, -4.05, 2.55), (.38, 2.20, .08), .02, level=1)
    hull.box(LAMP, (0.0, -4.05, 2.60), (.08, 1.98, .02), level=0)

    cell_specs = [
        ('1', -1, -.64, -4.62),  # Cell 1: Front-Left
        ('2',  1,  .64, -4.62),  # Cell 2: Front-Right
        ('3', -1, -.64, -3.48),  # Cell 3: Rear-Left
        ('4',  1,  .64, -3.48),  # Cell 4: Rear-Right
    ]

    for idx, s, cx, cy in cell_specs:
        launch_clip = f'launch_{idx}'
        hull.box(TEAM, (cx, cy, 2.54), (.82, .94, .10), .025)
        hull.box(INK, (cx, cy, 2.55), (.66, .78, .12), .015)

        # 1. Hinged Armored Silo Blast Hatch (hinged on outer X edge: x = s * 1.04!)
        hinge = (s * 1.04, cy, 2.60)
        hull.rod(DARK, (s * 1.04, cy - .36, 2.60), (s * 1.04, cy + .36, 2.60), .045, 8, .045, level=1)
        hatch = m.part(f'FwdHatch{idx}', hull, hinge)
        hatch.box(STEEL, (cx, cy, 2.61), (.78, .90, .09), .02)
        hatch.box(BONE, (cx, cy, 2.66), (.66, .78, .035), .015, level=1)
        hatch.box(DARK, (cx, cy, 2.56), (.62, .72, .03), .01, level=1)
        hatch.box(LAMP, (cx - s * .24, cy, 2.68), (.08, .38, .016), level=0)

        open_deg = s * 102.0
        # Opens ONLY in its OWN numbered clip 'launch_{idx}'!
        hatch.motion(launch_clip, 'ry', [
            (0.00, 0.0), (.06, open_deg * .25), (.20, open_deg),
            (.82, open_deg), (.94, open_deg * .15), (1.00, 0.0),
        ])
        # Cracks open during 'reload_bay' while fresh missiles feed up from below!
        hatch.motion('reload_bay', 'ry', [
            (0.00, 0.0), (.24, 0.0), (.40, s * 58.0), (.78, s * 58.0), (.94, 0.0), (1.00, 0.0),
        ])

        # 2. Concealed Forward Strategic Missile (rests completely INSIDE closed silo z = 0.86..2.46!)
        msl = m.part(f'FwdMissile{idx}', hull, (cx, cy, .86))
        build_cruiser_missile(msl, cx, cy, .86, height=1.60)

        # Hidden-at-rest VLS Exhaust Plume tucked inside missile core (pops out -0.96m on ignition!)
        plume = m.part(f'FwdPlume{idx}', msl, (cx, cy, 1.82))
        build_hidden_vls_plume(plume, cx, cy, .86)

        # Numbered Cinematic Vertical Liftoff in 'launch_{idx}'
        msl.motion(launch_clip, 'z', [
            (0.00, 0.0), (.24, 0.0), (.32, .12), (.42, .75),
            (.56, 2.50), (.72, 5.60), (.88, 9.20), (1.00, 11.80),
        ])
        plume.motion(launch_clip, 'z', [
            (0.00, 0.0), (.21, 0.0), (.26, -.86), (.34, -.98),
            (.55, -1.16), (.78, -1.08), (.92, -1.18), (1.00, -1.10),
        ])

        # Under-deck Reload Elevation during 'reload_bay'
        msl.motion('reload_bay', 'z', [
            (0.00, -1.45), (.36, -1.45), (.56, -.45), (.74, 0.0), (1.00, 0.0),
        ])

        # Exact Godot launch & airborne handoff markers for each numbered cell (1..4)
        m.part(f'FwdLaunchOrigin{idx}', hull, (cx, cy, 2.56))
        m.part(f'FwdLaunchClear{idx}', hull, (cx, cy, 9.20))

    # --- 3. Twin Articulated Forward VLS Robotic Loader Arms ---
    for s, label, clear_clips in (
        (-1, 'L', ('launch_1', 'launch_3')),
        (1,  'R', ('launch_2', 'launch_4')),
    ):
        ax, ay, az = s * 1.48, -4.05, 2.52
        hull.rod(DARK, (ax, ay, 2.38), (ax, ay, 2.58), .18, 10, .15)
        hull.rod(TEAM, (ax, ay, 2.50), (ax, ay, 2.60), .16, 10, .15, level=1)

        arm = m.part('LoaderArm' + label, hull, (ax, ay, 2.58))
        p0 = Vector((ax, ay, 2.58))
        p1 = Vector((ax + s * .08, ay, 3.36))
        p2 = Vector((ax - s * .34, ay, 3.24))
        p3 = Vector((ax - s * .48, ay, 2.94))

        arm.rod(BONE, tuple(p0), tuple(p1), .075, 8, .064)
        arm.rod(DARK, (p1.x, ay - .08, p1.z), (p1.x, ay + .08, p1.z), .088, 10, .088)
        arm.rod(BONE, tuple(p1), tuple(p2), .062, 8, .052)
        arm.rod(DARK, tuple(p2), tuple(p3), .044, 8, .028)
        for dy_c in (-.06, .06):
            arm.rod(STEEL, tuple(p3), (p3.x - s * .10, ay + dy_c, p3.z - .08),
                    .022, 6, .014, level=1)

        waves(arm, 'idle_loop', 'ry', s * 2.5)
        arm.motion('produce_loop', 'ry', [(0, s * 12), (.35, -s * 14), (.70, s * 10), (1, s * 12)])
        arm.motion('reload_bay', 'ry', [(0, 0), (.24, s * 28), (.56, -s * 16), (.84, s * 18), (1, 0)])
        for c_launch in clear_clips:
            arm.motion(c_launch, 'ry', [(0, 0), (.12, s * 36), (.84, s * 36), (1, 0)])


# ---------------------------------------------------------------------------
# 3. 4 Aft Reserve Missiles (Visible behind Funnel -> Retract Below Deck on Reload!)
# ---------------------------------------------------------------------------

def build_aft_reserve_missiles(m, hull):
    """Build 4 visible standing reserve missiles behind funnel (Back View & Iso View!).
    Each AftMissile1..4 is an independent part so Godot can hide/drop them one by one
    as they feed down below deck to replenish the 4 forward silos!
    """
    ry = 3.34

    hull.box(BONE, (0.0, ry, 2.54), (2.38, 1.08, .30), .05)
    hull.box(TEAM, (0.0, ry, 2.66), (2.28, .98, .08), .03, level=1)
    for dy_g in (-.44, .44):
        hull.box(STEEL, (0.0, ry + dy_g, 2.86), (2.26, .08, .32), .02, level=1)
    hull.box(LAMP, (0.0, ry + .49, 2.86), (1.84, .03, .05), level=0)

    # 4 Independent Standing Reserve Missiles (AftMissile1..4, x = -0.84, -0.28, +0.28, +0.84)
    for idx, mx in (('1', -.84), ('2', -.28), ('3', .28), ('4', .84)):
        hull.box(INK, (mx, ry, 2.69), (.46, .48, .06), .015)

        res = m.part(f'AftMissile{idx}', hull, (mx, ry, 2.72))
        build_cruiser_missile(res, mx, ry, 2.72, height=1.60)

        # Strictly positive stagger (.04, .10, .16, .22) so keyframe timestamps are strictly increasing!
        t_stagger = .04 + (int(idx) - 1) * .06
        # 'reload_bay': Reserve missiles sink smoothly downward (-1.82m) into below-deck loader!
        res.motion('reload_bay', 'z', [
            (0.00, 0.0), (t_stagger, 0.0), (t_stagger + .34, -1.82),
            (.82, -1.82), (.96, -1.82), (1.00, 0.0),
        ])
        # 'produce_loop': Freshly fabricated reserve missiles elevate upward out of stern factory!
        res.motion('produce_loop', 'z', [
            (0.00, -1.82), (t_stagger + .08, -1.82), (t_stagger + .52, 0.0),
            (.88, 0.0), (1.00, -1.82),
        ])


# ---------------------------------------------------------------------------
# 4. Stepped Command Bridge, Angled Funnel & Active Overdrive Radar Lattice Mast
# ---------------------------------------------------------------------------

def build_bridge_funnel_and_radar_mast(m, hull):
    """Build stepped bridge, funnel, lattice mast, spinning radars & active Radar Boost rig."""
    # --- A. Stepped Stealth Naval Command Bridge (y = -2.45 to +1.25, z = 2.28 to 4.92) ---
    slab(hull, BONE, (0.0, -.68, 2.94), (3.44, 3.68, 1.24), chamfer=.26, taper=(.90, .92))
    hull.box(TEAM, (0.0, -2.50, 2.74), (.94, .32, .88), .06, level=1)
    for s in (-1, 1):
        for dy_p in (-1.30, -.75, -.20, .35):
            hull.box(DARK, (s * 1.66, dy_p, 2.94), (.08, .28, .18), .015, level=1)
            hull.box(LAMP, (s * 1.69, dy_p, 2.94), (.02, .20, .09), level=0)
        slab(hull, STEEL, (s * 1.64, 1.38, 2.74), (.34, .92, .12), rot=(-36, 0, 0), level=1)

    # Mid Panoramic Navigation Bridge Deck + Wrap-Around Cyan Windows
    slab(hull, BONE, (0.0, -.92, 3.66), (2.78, 2.48, .38), chamfer=.30, taper=(1.08, 1.06))
    slab(hull, INK, (0.0, -.96, 3.96), (2.94, 2.46, .28), chamfer=.32, taper=(1.02, 1.02))
    slab(hull, ACCENT, (0.0, -.96, 3.96), (2.98, 2.50, .22), chamfer=.32, taper=(1.02, 1.02))
    slab(hull, LAMP, (0.0, -.96, 3.96), (2.95, 2.48, .10), chamfer=.32, level=1)
    for dx_m in (-.88, 0.0, .88):
        hull.box(DARK, (dx_m, -2.20, 3.96), (.09, .08, .30), level=1)
    # Overhanging Bridge Wing Roof & Upper CIC Control Penthouse
    slab(hull, BONE, (0.0, -.92, 4.24), (3.16, 2.68, .22), chamfer=.34, taper=(.90, .90))
    slab(hull, TEAM, (0.0, -.92, 4.36), (2.64, 2.22, .08), chamfer=.26, level=1)
    slab(hull, BONE, (0.0, -.52, 4.66), (1.76, 1.72, .52), chamfer=.24, taper=(.80, .82))
    hull.box(INK, (0.0, -1.34, 4.68), (1.10, .10, .22), .02, level=1)
    hull.box(LAMP, (0.0, -1.38, 4.68), (.92, .04, .10), level=0)

    # Twin Spherical White Satcom Radomes & Forward Glowing Cyan Optical Rangefinders
    for s in (-1, 1):
        hull.rod(DARK, (s * 1.18, -.58, 4.34), (s * 1.18, -.58, 4.50), .24, 10, .20, level=1)
        orb(hull, BONE, (s * 1.18, -.58, 4.66), .25, 10)
        hull.rod(DARK, (s * 1.14, -1.68, 4.34), (s * 1.14, -1.68, 4.52), .16, 8, .14, level=1)
        orb(hull, LAMP, (s * 1.14, -1.68, 4.60), .13, 8, level=0)

    # --- B. Angled Armored Smokestack / Exhaust Funnel behind Bridge ---
    slab(hull, BONE, (0.0, 1.78, 3.48), (1.92, 1.56, 1.56), rot=(-8, 0, 0),
         chamfer=.18, taper=(.78, .80))
    slab(hull, TEAM, (0.0, 1.80, 3.92), (1.68, 1.38, .22), rot=(-8, 0, 0), chamfer=.14, level=1)
    slab(hull, DARK, (0.0, 1.84, 4.32), (1.42, 1.14, .28), rot=(-8, 0, 0), chamfer=.12)
    for sx in (-.34, .34):
        hull.rod(DARK, (sx, 1.86, 4.38), (sx, 1.86, 4.68), .22, 10, .18)
        hull.rod(INK, (sx, 1.86, 4.62), (sx, 1.86, 4.70), .15, 8, .14, level=0)
    for s in (-1, 1):
        hull.box(LAMP, (s * .84, 1.76, 3.74), (.06, .26, .24), level=1)
        hull.box(DARK, (s * .88, 1.76, 3.12), (.10, .62, .46), .02, level=1)

    # --- C. Tall Open-Truss Lattice Radar Mast ---
    mx, my, mz = 0.0, -.04, 4.88
    for sx in (-1, 1):
        for sy in (-1, 1):
            hull.rod(STEEL, (mx + sx * .44, my + sy * .44, mz),
                     (mx + sx * .22, my + sy * .22, mz + 2.30), .042, 6, .032)
    for k in range(4):
        lz = mz + .22 + k * .56
        w_l = .86 - k * .11
        hull.box(DARK, (mx, my, lz), (w_l, w_l, .05), level=1)
        hull.rod(SILVER, (mx - w_l * .46, my - w_l * .46, lz),
                 (mx + w_l * .42, my - w_l * .46, lz + .52), .022, 4, .022, level=0)
        hull.rod(SILVER, (mx + w_l * .46, my - w_l * .46, lz),
                 (mx - w_l * .42, my - w_l * .46, lz + .52), .022, 4, .022, level=0)

    # Dual Horizontal Naval Yardarms with Glowing Cyan Mast-Tip Nav Beacons
    hull.box(BONE, (mx, my, mz + 1.48), (2.42, .14, .12), .025)
    hull.box(TEAM, (mx, my, mz + 2.02), (1.42, .12, .10), .02, level=1)
    for sx in (-1.18, 1.18):
        orb(hull, LAMP, (mx + sx, my, mz + 1.58), .068, 8)
    for sx in (-.68, .68):
        orb(hull, LAMP, (mx + sx, my, mz + 2.10), .052, 6, level=0)
    hull.rod(BONE, (mx, my, mz + 2.26), (mx, my, mz + 2.98), .18, 10, .09)
    hull.rod(STEEL, (mx, my, mz + 2.96), (mx, my, mz + 3.55), .030, 6, .012, level=1)
    orb(hull, LAMP, (mx, my, mz + 3.57), .055, 6, level=0)

    # 1. Lower Spinning Parabolic Surface/Submarine-Tracking Radar Dish
    dx, dy, dz = 0.0, my - .56, mz + .42
    hull.box(DARK, (dx, my - .36, dz), (.32, .44, .16), .02, level=1)
    dish = m.part('RadarDish', hull, (dx, dy, dz))
    dish.rod(STEEL, (dx, dy, dz + .04), (dx, dy, dz + .30), .052, 8, .042)
    dish.rod(DARK, (dx, dy + .07, dz + .36), (dx, dy - .02, dz + .44), .07, 12, .30)
    dish.rod(BONE, (dx, dy - .02, dz + .44), (dx, dy - .14, dz + .54), .32, 12, .28)
    dish.rod(SILVER, (dx, dy - .02, dz + .44), (dx, dy - .08, dz + .49), .24, 12, .22, level=1)
    dish.rod(LAMP, (dx, dy - .28, dz + .64), (dx, dy - .32, dz + .67), .034, 6, .020, level=0)

    # 2. Primary High-Altitude Spinning Curved Air/Sea/Sub Search Radar Array
    top_r = m.part('TopRadar', hull, (mx, my, mz + 2.74))
    top_r.box(DARK, (mx, my, mz + 2.74), (.26, .28, .24), .03)
    top_r.box(BONE, (mx, my - .16, mz + 2.80), (1.24, .12, .44), .04)
    top_r.box(TEAM, (mx, my - .22, mz + 2.80), (1.06, .04, .28), .015, level=1)
    top_r.box(LAMP, (mx, my - .24, mz + 2.80), (.92, .025, .06), level=0)

    for clip, turns in (
        ('idle_loop', 1), ('move_loop', 1), ('produce_loop', 1), ('reload_bay', 1),
        ('fire_ground', 1), ('fire_air', 1),
        ('launch_1', 1), ('launch_2', 1), ('launch_3', 1), ('launch_4', 1),
        ('deploy', 2), ('fold', 1), ('radar_loop', 2),
    ):
        dish.motion(clip, 'rz', [(k / 24, -360.0 * turns * k / 24) for k in range(25)])
        top_r.motion(clip, 'rz', [(k / 24, 360.0 * turns * k / 24) for k in range(25)])

    # --- D. ACTIVE RADAR OVERDRIVE AMPLIFIER RIG ('deploy' -> 'radar_loop' -> 'fold') ---
    ext = m.part('RadarExtender', hull, (mx, my, mz + 2.02))
    ext.rod(TEAM, (mx, my, mz + 1.86), (mx, my, mz + 2.40), .12, 10, .10)
    ext.rod(LAMP, (mx, my, mz + 2.26), (mx, my, mz + 2.38), .165, 12, .165)

    pulse = m.part('RadarPulseRing', ext, (mx, my, mz + 2.32))
    n_r = 12
    r_rad = .82
    sw_r = 2.0 * r_rad * sin(pi / n_r) * 1.08
    for k in range(n_r):
        ang = k * (2 * pi / n_r)
        slab(pulse, ACCENT, (mx + r_rad * cos(ang), my + r_rad * sin(ang), mz + 2.32),
             (sw_r, .06, .08), rot=(0, 0, ang * 180 / pi + 90.0), level=0)

    ext.motion('deploy', 'z', [(0, 0), (.24, .18), (.76, .56), (1, .58)])
    ext.motion('fold', 'z', [(0, .58), (.26, .58), (.80, .04), (1, 0)])
    ext.motion('radar_loop', 'z', [(0, .58), (.5, .64), (1, .58)])

    for clip in ('idle_loop', 'move_loop', 'produce_loop', 'reload_bay',
                 'fire_ground', 'fire_air', 'launch_1', 'launch_2', 'launch_3', 'launch_4'):
        pulse.motion(clip, 'z', [(0, -2.95), (1, -2.95)])
    pulse.motion('deploy', 'z', [(0, -2.95), (.28, -2.95), (.42, 0.0), (1, 0.0)])
    pulse.motion('fold', 'z', [(0, 0.0), (.45, 0.0), (.60, -2.95), (1, -2.95)])
    pulse.motion('radar_loop', 'z', [(0, 0.0), (.5, .14), (1, 0.0)])
    pulse.motion('radar_loop', 'rz', [(k / 24, 360.0 * 2 * k / 24) for k in range(25)])


# ---------------------------------------------------------------------------
# 5. Four 360-Deg Dual-Barrel Ground/Sea/Air Defense Turrets
# ---------------------------------------------------------------------------

def build_dual_360_turrets(m, hull):
    """Build 4 unobstructed 360-deg dual-barrel naval turrets (Ground/Sea + Air!).
    Turret* yaw nodes have ZERO keyframes in combat clips so Godot freely tracks enemies 360 deg!
    """
    burst_a = [(0, 0), (.07, .14), (.20, .01), (.50, 0), (.57, .14), (.72, .01), (1, 0)]
    burst_b = [(0, 0), (.25, 0), (.32, .14), (.46, .01), (.75, 0), (.82, .14), (.96, .01), (1, 0)]

    turret_specs = [
        ('MidL', -1.68, 4.78, 2.58, burst_a, 0.0),
        ('MidR',  1.68, 4.78, 2.58, burst_b, .50),
        ('AftL', -1.36, 7.08, 2.40, burst_b, .25),
        ('AftR',  1.36, 7.08, 2.40, burst_a, .75),
    ]
    for tag, tx, ty, tz, keys, phase in turret_specs:
        hull.rod(DARK, (tx, ty, tz - .16), (tx, ty, tz + .10), .44, 12, .40)
        hull.rod(STEEL, (tx, ty, tz + .04), (tx, ty, tz + .16), .38, 12, .36, level=1)

        # Free 360-Degree Rotating Faceted Ceramic-White Turret Head (NO rz keys in combat!)
        tur = m.part('Turret' + tag, hull, (tx, ty, tz + .16))
        slab(tur, BONE, (tx, ty + .04, tz + .36), (.68, .76, .42), chamfer=.12, taper=(.84, .88))
        tur.box(TEAM, (tx, ty + .10, tz + .56), (.46, .44, .08), .03, level=1)
        tur.box(DARK, (tx, ty - .30, tz + .38), (.46, .14, .26), .03, level=1)
        waves(tur, 'idle_loop', 'rz', 24.0, phase=phase)

        # Pitching Twin-Gun Mantlet: flat/slight down (+4 deg) for Ground/Sea, steep UP (-48 deg) for Air!
        pitch = m.part('GunPitch' + tag, tur, (tx, ty - .16, tz + .40))
        pitch.box(STEEL, (tx, ty - .26, tz + .40), (.40, .30, .22), .035, level=1)
        pitch.motion('fire_ground', 'rx', [(0, 0), (.12, 4), (.82, 4), (1, 0)])
        pitch.motion('fire_air', 'rx', [(0, 0), (.12, -48), (.82, -48), (1, 0)])

        # Recoiling Twin Parallel Naval Autocannon Barrels
        slide = m.part('GunSlide' + tag, pitch, (tx, ty - .34, tz + .40))
        for dx_b, b_side in ((-.10, 'R'), (.10, 'L')):
            slide.rod(DARK, (tx + dx_b, ty - .30, tz + .40),
                      (tx + dx_b, ty - 1.06, tz + .40), .050, 8, .042)
            slide.rod(STEEL, (tx + dx_b, ty - .94, tz + .40),
                      (tx + dx_b, ty - 1.14, tz + .40), .060, 8, .054, level=1)
            slide.rod(LAMP, (tx + dx_b, ty - 1.12, tz + .40),
                      (tx + dx_b, ty - 1.16, tz + .40), .030, 6, .024, level=0)
            m.part(f'GunMuzzle{tag}{b_side}', slide, (tx + dx_b, ty - 1.24, tz + .40))

        slide.motion('fire_ground', 'y', keys)
        slide.motion('fire_air', 'y', keys)

    m.part('GroundMuzzle', hull, (0.0, 4.78, 3.00))
    m.part('AirMuzzle', hull, (0.0, 4.78, 3.30))


# ---------------------------------------------------------------------------
# Main Missile Launch Cruiser Ship Assembly
# ---------------------------------------------------------------------------

def build_missile_cruiser(lod):
    m = Model('MissileCruiser', 43, lod)

    hull = m.part('Hull', m.root, (0.0, 0.0, .78))

    build_cruiser_hull(m, hull, lod)
    build_forward_vls_silos(m, hull)
    build_aft_reserve_missiles(m, hull)
    build_bridge_funnel_and_radar_mast(m, hull)
    build_dual_360_turrets(m, hull)

    # Cruiser Ocean Heave & Roll (strictly 1 trans + 1 rot in idle_loop!)
    waves(hull, 'idle_loop', 'z', .042)
    waves(hull, 'idle_loop', 'ry', 1.1)
    waves(hull, 'move_loop', 'z', .052, cycles=2)
    waves(hull, 'produce_loop', 'z', .032)
    waves(hull, 'reload_bay', 'z', .028)
    waves(hull, 'radar_loop', 'z', .034)
    for idx in ('1', '2', '3', '4'):
        hull.motion(f'launch_{idx}', 'z', [(0, 0), (.28, -.06), (.46, -.10), (.78, .02), (1, 0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='missile_cruiser',
        build_fn=build_missile_cruiser,
        theme=CRUISER_THEME,
        accent_cfg=CRUISER_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.8,
        cam_views=[('hero', (.66, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )