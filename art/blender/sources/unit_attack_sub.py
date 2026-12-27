"""Standalone naval unit: Attack Submarine (Multi-Domain Stealth Submarine).
Strictly aligned to 'Tàu ngầm tấn công (Attack Submarine) 3d.png' & '.png'.
Produced by the Ship Factory / Naval Shipyard ('ship_factory').
Mechanics & Silhouette:
  - Half-surfaced rest profile: lower dark hull + twin ducted pump-jets sit below
    WaterlineMark (z=0.66m) while upper white hull, VLS deck & conning tower sit above.
  - Full Submerge ('deploy' -> 'submerged_loop') & Half-Surface ('fold') choreography
    with pitching bow/sail hydroplanes and retracting periscope masts.
  - Multi-domain torpedo/missile armament:
      * Twin Bow Side Torpedo Tubes (SeaTorpedoMuzzleR/L): anti-ship & anti-sub
      * Quad Dorsal VLS Multi-Domain Bays (MultiMuzzle1..4): land, sea & air targets!
  - Stealth while submerged: requires enemy Radar/Sonar to detect & target in Godot 4.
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

# Sleek Naval Stealth Submarine palette: ceramic white upper, cobalt band & dark keel
SUB_THEME = {
    'ink': (.010, .016, .026),
    'dark': (.042, .064, .102),
    'steel': (.18, .24, .32),
    'silver': (.48, .56, .65),
    'bone': (.86, .90, .94),
    'team': (.05, .30, .84),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: translucent radiant cyan hydro-plasma for pump-jet plumes, visor & VLS flash
SUB_PLASMA = {
    'name': 'BS_SubPlasma',
    'color': (.14, .94, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .48,
    'emission': 3.3,
}
REF_IMAGE = 'Tàu ngầm tấn công (Attack Submarine) 3d.png'

# Extra dedicated clips for submerged stealth cruise, sea torpedo ambush & underwater firing
EXTRA_CLIPS = {
    'submerged_loop': (236, 24),
    'fire_sea': (268, 18),
    'fire_submerged': (294, 20),
}


# ---------------------------------------------------------------------------
# 1. Twin Shrouded Pump-Jet Propellers (Detail Breakdown middle right & Back View)
# ---------------------------------------------------------------------------

def build_twin_pump_jets(m, hull):
    """Build twin lower-stern ducted pump-jet thrusters with counter-rotating 6-blade turbines."""
    for s, label, spin_dir in ((-1, 'R', 1), (1, 'L', -1)):
        px, py, pz = s * .56, 2.26, .46

        # Heavy White-and-Blue Armored Support Struts bridging hull belly to circular shroud!
        hull.box(BONE, (s * .42, py - .02, pz + .18), (.24, .42, .16), .03)
        hull.box(TEAM, (s * .44, py - .02, pz + .24), (.18, .36, .06), .02, level=1)
        hull.box(DARK, (s * .38, py - .02, pz - .10), (.24, .34, .10), .02, level=1)

        # Hollow 12-Segment Cylindrical Pump-Jet Shroud Ring (true open see-through duct!)
        n_seg = 12
        r_ring = .245
        seg_w = 2.0 * r_ring * sin(pi / n_seg) * 1.12
        for k in range(n_seg):
            ang = k * (2 * pi / n_seg)
            rx = px + r_ring * cos(ang)
            rz = pz + r_ring * sin(ang)
            rot_y = -ang * 180 / pi + 90.0
            slab(hull, DARK, (rx, py, rz), (seg_w, .34, .065), rot=(0, rot_y, 0), chamfer=.012)
            # Cobalt-blue outer trim ring around mid-shroud (Detail Breakdown middle right!)
            ox = px + (r_ring + .022) * cos(ang)
            oz = pz + (r_ring + .022) * sin(ang)
            slab(hull, TEAM, (ox, py - .04, oz), (seg_w * .92, .16, .036),
                 rot=(0, rot_y, 0), chamfer=.008, level=1)

        # 3 Internal Stator Struts & Central Propeller Motor Hub
        for k in range(3):
            ang = k * (2 * pi / 3)
            hull.rod(STEEL, (px, py - .04, pz),
                     (px + .22 * cos(ang), py - .04, pz + .22 * sin(ang)), .018, 6, .016, level=1)
        hull.rod(STEEL, (px, py - .14, pz), (px, py + .14, pz), .068, 10, .052)
        hull.rod(LAMP, (px, py + .10, pz), (px, py + .16, pz), .046, 8, .036, level=0)

        # Counter-Rotating 6-Blade Pump-Jet Turbine Rotor spinning around local Y!
        rotor = m.part('PropSpin' + label, hull, (px, py + .02, pz))
        rotor.rod(SILVER, (px, py - .04, pz), (px, py + .08, pz), .058, 10, .048)
        for k in range(6):
            ang = k * (2 * pi / 6)
            e_r = Vector((cos(ang), 0.0, sin(ang)))
            e_t = Vector((-sin(ang), .36, cos(ang))).normalized()
            e_n = e_r.cross(e_t).normalized()
            oriented_prism(rotor, SILVER if k % 2 == 0 else BONE,
                           Vector((px, py + .02, pz)) + e_r * .115,
                           e_t, e_n, e_r,
                           [(-.09, .055, .014), (.09, .042, .010)], chamfer_ratio=.10)

        # Glowing Cyan Hydro-Jet Exhaust Plume trailing behind pump-jet (Side & Hero Views!)
        plume = m.part('HydroPlume' + label, hull, (px, py + .16, pz))
        plume.rod(LAMP, (px, py + .12, pz), (px, py + .48, pz), .095, 10, .022)
        plume.rod(ACCENT, (px, py + .10, pz), (px, py + .82, pz), .135, 12, .018)
        m.part('Exhaust' + label, hull, (px, py + .24, pz))

        # Continuous turbine spin across ALL 9 clips (quiet & slow when submerged stealth!)
        for clip, turns in (
            ('idle_loop', 2), ('move_loop', 5), ('deploy', 3), ('fold', 3),
            ('submerged_loop', 3), ('fire_ground', 2), ('fire_air', 2),
            ('fire_sea', 2), ('fire_submerged', 2),
        ):
            rotor.motion(clip, 'ry', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

        # Hydro-plume length pulses brightly at full speed, dials back for silent stealth mode!
        waves(plume, 'idle_loop', 'y', .04, cycles=2)
        plume.motion('move_loop', 'y', [(0, .18), (.25, .30), (.50, .20), (.75, .32), (1, .18)])
        plume.motion('submerged_loop', 'y', [(0, -.26), (.5, -.20), (1, -.26)])
        plume.motion('fire_submerged', 'y', [(0, -.24), (.5, -.18), (1, -.24)])
        fold_anim(plume, 'y', -.24)


# ---------------------------------------------------------------------------
# 2. Conning Tower / Sail, Hydroplanes & Retracting Periscope Mast Assembly
# ---------------------------------------------------------------------------

def build_conning_tower_and_planes(m, hull):
    """Build sloped armored conning tower, glowing bridge visor, 4 dive planes & periscope."""
    # --- A. Conning Tower / Sail (Detail Breakdown top right & Side/Hero Views!) ---
    cy = -.34
    # Cobalt-blue stepped sail base collar blending smoothly into dorsal spine (z = 1.06 to 1.32)
    slab(hull, TEAM, (0.0, cy + .04, 1.18), (.68, 1.56, .28), chamfer=.10, taper=(.84, .90))
    # Glowing cyan lateral sail-base running lights (Side & Hero Views!)
    for s in (-1, 1):
        hull.box(LAMP, (s * .32, cy + .12, 1.19), (.04, .46, .055), level=1)

    # Tall Faceted Ceramic-White Conning Tower Superstructure (z = 1.24 to 1.88)
    slab(hull, BONE, (0.0, cy, 1.54), (.52, 1.06, .58), rot=(-6, 0, 0),
         chamfer=.09, taper=(.78, .82))
    # Cobalt-blue upper trim collar & dark top deck cap
    slab(hull, TEAM, (0.0, cy + .02, 1.76), (.43, .88, .10), rot=(-6, 0, 0), chamfer=.04)
    slab(hull, DARK, (0.0, cy + .04, 1.85), (.36, .76, .06), chamfer=.03, level=1)

    # Iconic Glowing Cyan Panoramic Bridge Visor Slot on Front Face of Sail!
    slab(hull, DARK, (0.0, cy - .45, 1.66), (.34, .12, .14), rot=(12, 0, 0), chamfer=.03)
    slab(hull, LAMP, (0.0, cy - .495, 1.66), (.28, .04, .085), rot=(12, 0, 0), chamfer=.015)
    slab(hull, ACCENT, (0.0, cy - .51, 1.66), (.30, .03, .10), rot=(12, 0, 0), level=0)

    # --- B. Retractable Periscope & 3 Sensor/Radar Masts atop Sail (MastLift -> PeriscopeHead) ---
    # Retracts -0.42m cleanly inside conning tower when diving deep ('deploy' / 'submerged_loop')!
    masts = m.part('MastLift', hull, (0.0, cy, 1.86))

    # Rotating Optical Periscope Sensor Pod at front of sail roof (Detail Breakdown top right!)
    peri = m.part('PeriscopeHead', masts, (0.0, cy - .22, 1.98))
    peri.rod(STEEL, (0.0, cy - .22, 1.84), (0.0, cy - .22, 1.96), .046, 8, .042)
    peri.box(DARK, (0.0, cy - .22, 2.02), (.15, .16, .14), .025)
    peri.box(BONE, (0.0, cy - .20, 2.04), (.16, .12, .12), .02, level=1)
    peri.box(LAMP, (0.0, cy - .305, 2.02), (.095, .03, .085))
    peri.box(ACCENT, (0.0, cy - .315, 2.02), (.11, .025, .095), level=0)

    # 3 Tall Stepped Comms / Sonar / Radar Masts behind periscope (Front/Side/Hero Views!)
    # Left cobalt-tipped ESM mast, center tall primary comms mast, right secondary mast
    masts.rod(STEEL, (.09, cy - .02, 1.84), (.09, cy - .02, 2.26), .024, 6, .016, level=1)
    masts.rod(TEAM, (.09, cy - .02, 2.22), (.09, cy - .02, 2.34), .030, 8, .022, level=1)
    masts.rod(DARK, (0.0, cy + .12, 1.84), (0.0, cy + .12, 2.48), .026, 6, .014)
    masts.rod(STEEL, (-.08, cy + .24, 1.84), (-.08, cy + .24, 2.30), .022, 6, .014, level=1)

    # Periscope sweeps 360 deg on surface & when firing; MastLift retracts cleanly underwater!
    for clip in ('idle_loop', 'move_loop', 'fire_ground', 'fire_air', 'fire_sea'):
        peri.motion(clip, 'rz', [(k / 24, 360.0 * k / 24) for k in range(25)])
    fold_anim(masts, 'z', -.42)
    masts.motion('submerged_loop', 'z', [(0, -.42), (1, -.42)])
    masts.motion('fire_submerged', 'z', [(0, -.42), (1, -.42)])

    # --- C. Articulated Sail-Mounted & Bow-Mounted Diving Hydroplanes (4 Planes!) ---
    # Sail planes (x = ±0.24 -> ±0.74, z = 1.54) & Bow planes (x = ±0.52 -> ±1.06, z = 0.68)
    plane_specs = [
        ('SailPlane', -1, 'R', -.36, 1.54, .24, .74, .26, .13, .048),
        ('SailPlane',  1, 'L', -.36, 1.54, .24, .74, .26, .13, .048),
        ('BowPlane',  -1, 'R', -1.24, .68, .50, 1.06, .34, .18, .058),
        ('BowPlane',   1, 'L', -1.24, .68, .50, 1.06, .34, .18, .058),
    ]
    for prefix, s, label, py, pz, x_in, x_out, rc, tc, th in plane_specs:
        pl = m.part(prefix + label, hull, (s * x_in, py, pz))
        airfoil_wing(pl, (s * x_in, py, pz), (s * x_out, py + .06, pz),
                     root_chord=rc, tip_chord=tc, thickness=th,
                     side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)
        # Signature cobalt-blue hydroplane tip caps (Front & Hero Views!)
        pl.box(TEAM, (s * (x_out + .01), py + .06, pz), (.05, tc * .92, th * .92), .01, level=1)

        # Pitch dive planes DOWN (+24 deg) during dive ('deploy') & UP (-20 deg) when surfacing ('fold')!
        waves(pl, 'idle_loop', 'rx', 2.0)
        pl.motion('move_loop', 'rx', [(0, 2), (.5, 4), (1, 2)])
        pl.motion('deploy', 'rx', [(0, 0), (.18, 24), (.74, 20), (1, 0)])
        pl.motion('fold', 'rx', [(0, 0), (.20, -22), (.76, -16), (1, 0)])
        waves(pl, 'submerged_loop', 'rx', 2.5)


# ---------------------------------------------------------------------------
# 3. Multi-Domain Weapons: 2 Bow Torpedo Tubes + 4 Dorsal VLS Launch Bays
# ---------------------------------------------------------------------------

def build_sub_weapons(m, hull):
    """Build twin bow side torpedo launchers + 4 hinged VLS hatches (Land/Sea/Air!)."""
    # --- A. Twin Side-Mounted Bow Torpedo Tubes (Detail Breakdown bottom right & Front View!) ---
    recoil_r = [(0, 0), (.09, .14), (.28, .08), (.68, .01), (1, 0)]
    recoil_l = [(0, 0), (.22, 0), (.31, .14), (.50, .08), (.86, .01), (1, 0)]

    for s, label, r_keys in ((-1, 'R', recoil_r), (1, 'L', recoil_l)):
        tx, ty, tz = s * .55, -1.56, .88
        # Armored cheek saddle fairing integrating tube into upper white bow bevel
        hull.box(DARK, (s * .49, ty, tz - .02), (.14, .44, .14), .025, level=1)

        tube = m.part('TorpedoSlide' + label, hull, (tx, ty, tz))
        tube.rod(BONE, (tx, ty + .22, tz), (tx, ty - .22, tz), .078, 12, .076)
        tube.rod(TEAM, (tx, ty + .02, tz), (tx, ty - .08, tz), .084, 12, .084, level=1)
        tube.rod(DARK, (tx, ty - .20, tz), (tx, ty - .28, tz), .074, 10, .068)
        tube.rod(INK, (tx, ty - .26, tz), (tx, ty - .30, tz), .054, 10, .048)
        tube.rod(LAMP, (tx, ty - .27, tz), (tx, ty - .305, tz), .036, 8, .030, level=0)

        m.part('SeaTorpedoMuzzle' + label, tube, (tx, ty - .36, tz))
        for clip in ('fire_ground', 'fire_sea', 'fire_submerged'):
            tube.motion(clip, 'y', r_keys)

    # --- B. Quad Dorsal Vertical Launch System (VLS) for LAND, SEA & AIR Missiles/Torpedoes! ---
    # Blue armored bow VLS collar deck (y = -2.02 to -1.16, z = 1.15; Detail Breakdown!)
    hull.box(TEAM, (0.0, -1.60, 1.13), (.66, .92, .09), .05)
    hull.box(INK, (0.0, -1.60, 1.14), (.46, .68, .08), .02)  # Dark interior missile silo wells!
    # Forward & aft small auxiliary sensor/cap blocks matching Detail Breakdown
    hull.box(STEEL, (0.0, -2.08, 1.12), (.18, .16, .08), .02, level=1)

    # 4 Articulated Hinged Armored VLS Silo Hatches (2x2: FL, FR, RL, RR)!
    # Outer X hinge at x = ±0.24; pure single-axis 'ry' (+s * 78 deg) flips hatches cleanly OPEN!
    vls_specs = [
        (-1, -1.78, 'FR', '1'),
        (1,  -1.78, 'FL', '2'),
        (-1, -1.42, 'RR', '3'),
        (1,  -1.42, 'RL', '4'),
    ]
    for s, hy, tag, idx in vls_specs:
        hx = s * .125
        hinge = (s * .24, hy, 1.19)
        # Missile warhead nose cone peeking inside dark launch cell beneath hatch!
        hull.rod(BONE, (hx, hy, .98), (hx, hy, 1.10), .058, 8, .052, level=1)
        hull.rod(TEAM, (hx, hy, 1.09), (hx, hy, 1.15), .052, 8, .016, level=1)

        hatch = m.part('VLSHatch' + tag, hull, hinge)
        hatch.box(STEEL, (hx, hy, 1.195), (.21, .28, .055), .015)
        hatch.box(DARK, (hx, hy, 1.225), (.15, .20, .02), .008, level=1)

        # Open wide (+s * 78 deg) in fire_ground, fire_air & fire_submerged; stay CLOSED in fire_sea!
        open_deg = s * 78.0
        h_keys = [(0, 0), (.14, open_deg), (.80, open_deg), (.96, open_deg * .12), (1, 0)]
        for clip in ('fire_ground', 'fire_air', 'fire_submerged'):
            hatch.motion(clip, 'ry', h_keys)

        # Exact vertical launch muzzle node for each of the 4 multi-domain VLS cells!
        m.part('MultiMuzzle' + idx, hull, (hx, hy, 1.32))

    # Hidden-at-rest Vertical Launch Ignition Plume inside VLS bay (pops up +0.44m on VLS launch!)
    v_fl = m.part('VLSFlash', hull, (0.0, -1.60, .86))
    for sx in (-.125, .125):
        for sy in (-1.78, -1.42):
            v_fl.rod(LAMP, (sx, sy, .82), (sx, sy, 1.08), .055, 8, .022)
            v_fl.rod(ACCENT, (sx, sy, .80), (sx, sy, 1.16), .082, 8, .018, level=0)
    fl_keys = [(0, 0), (.16, 0), (.24, .44), (.46, .38), (.68, .42), (.82, 0), (1, 0)]
    for clip in ('fire_ground', 'fire_air', 'fire_submerged'):
        v_fl.motion(clip, 'z', fl_keys)

    # Center fallback muzzles for standard combat controllers
    m.part('GroundMuzzle', hull, (0.0, -1.60, 1.34))
    m.part('AirMuzzle', hull, (0.0, -1.60, 1.34))


# ---------------------------------------------------------------------------
# 4. Main Faceted Attack Submarine Assembly (Half-Surfaced + Full Dive Rig)
# ---------------------------------------------------------------------------

def build_attack_sub(lod):
    m = Model('AttackSub', 40, lod)

    # Two-node vertical/pitch rig (strictly 1 axis per node per clip!):
    # DiveRig handles vertical depth 'z' (0.0 half-surfaced <-> -1.75 fully submerged);
    # Hull handles pitch 'rx' during dive/surface and gentle wave roll 'ry' in idle_loop!
    dive_rig = m.part('DiveRig', m.root, (0.0, 0.0, .66))
    hull = m.part('Hull', dive_rig, (0.0, 0.0, .66))

    # 1. Lower Armored Dark Keel Hull (z = 0.22 to 0.68 -> SUBMERGED HALF below WaterlineMark!)
    hull.shell(DARK, [
        (-2.68, 0.0, .62, .26, .16),
        (-2.24, 0.0, .54, .76, .32),
        (-1.32, 0.0, .48, 1.06, .42),
        (.38,   0.0, .48, 1.08, .44),
        (1.62,  0.0, .54, .82, .36),
        (2.48,  0.0, .64, .34, .22),
    ], cut=.22)

    # 2. Cobalt-Blue Mid-Waterline Armored Belt wrapping full perimeter (z = 0.62 to 0.78!)
    hull.shell(TEAM, [
        (-2.72, 0.0, .68, .32, .14),
        (-2.22, 0.0, .68, .86, .18),
        (-1.32, 0.0, .68, 1.14, .18),
        (.38,   0.0, .68, 1.16, .18),
        (1.64,  0.0, .68, .88, .17),
        (2.58,  0.0, .68, .38, .16),
    ], cut=.20)

    # 3. Upper Faceted Ceramic-White Pressure Hull (z = 0.72 to 1.18 -> EXPOSED HALF above water!)
    hull.shell(BONE, [
        (-2.62, 0.0, .78, .28, .16),
        (-2.14, 0.0, .90, .82, .36),
        (-1.26, 0.0, .96, 1.08, .44),
        (.42,   0.0, .96, 1.10, .44),
        (1.62,  0.0, .90, .80, .36),
        (2.42,  0.0, .78, .34, .22),
    ], cut=.24)

    # Signature Glowing Cyan Waterline Lateral Strips, Vertical Bow Seam & Bow Sonar Eyes!
    for s in (-1, 1):
        # Continuous lateral glowing cyan hull strips along waterline edge (Side & Hero Views!)
        hull.box(LAMP, (s * .575, -.46, .66), (.035, 1.44, .048), level=1)
        hull.box(LAMP, (s * .555, .82, .66), (.035, .82, .042), level=1)
        # Forward lower chin cyan navigation lights (Front & Hero Views!)
        hull.box(LAMP, (s * .32, -2.30, .60), (.18, .12, .045), level=1)
        # Forward upper-bow circular recessed cyan sonar eyes (Front & Detail Views!)
        hull.rod(DARK, (s * .38, -2.06, .88), (s * .48, -2.14, .88), .068, 10, .062, level=1)
        hull.rod(LAMP, (s * .41, -2.09, .88), (s * .49, -2.15, .88), .044, 8, .038, level=0)
        # Vertical glowing cyan hull-section seam right behind the VLS deck (Side & Hero Views!)
        hull.box(LAMP, (s * .55, -1.02, .90), (.035, .045, .44), level=0)
        # Industrial hull side cooling vent slits (Side & Hero Views)
        for k in range(4):
            hull.box(DARK, (s * .54, .82 + k * .09, .96), (.025, .038, .12), level=0)
            hull.box(DARK, (s * .56, .24 + k * .08, .78), (.025, .032, .085), level=0)

    # Rear Dorsal Cooling Radiator Grilles & Stern Tail Cap (Back & Hero Views!)
    hull.box(DARK, (0.0, .86, 1.15), (.44, .54, .06), .02, level=1)
    for k in range(5):
        hull.box(STEEL, (0.0, .66 + k * .10, 1.18), (.34, .042, .025), level=0)
    hull.box(TEAM, (0.0, 1.48, 1.09), (.36, .34, .08), .03, level=1)
    # Faceted Cobalt-Blue Stern Tailcone Hub (Back View!)
    hull.rod(TEAM, (0.0, 2.38, .68), (0.0, 2.68, .68), .22, 8, .12)

    # 4. Cruciform Rear Tail Stabilizers (Upper Rudder, Ventral Fin & Twin Horizontal Tailplanes!)
    # Upper Tall Swept Dorsal Vertical Rudder Fin (z = 0.90 to 1.76, blue trailing edge!)
    v_r = Vector((0.0, 2.02, .92))
    v_t = Vector((0.0, 2.36, 1.76))
    e1, e2, e3 = ortho_basis(v_t - v_r, Vector((0, -1, 0)))
    v_l = (v_t - v_r).length
    oriented_prism(hull, BONE, (v_r + v_t) * .5, e1, e2, e3,
                   [(-v_l * .50, .095, .74), (v_l * .18, .072, .52), (v_l * .50, .042, .32)],
                   chamfer_ratio=.14)
    oriented_prism(hull, TEAM, (v_r + v_t) * .5 - e2 * .20, e1, e2, e3,
                   [(-v_l * .46, .102, .16), (v_l * .46, .048, .10)],
                   chamfer_ratio=.10, level=1)
    oriented_prism(hull, TEAM, v_t - e3 * .05, e1, e2, e3,
                   [(-.06, .052, .34), (.05, .044, .30)], chamfer_ratio=.08, level=1)

    # Lower Ventral Vertical Stabilizer Fin (z = 0.04 to 0.44 -> submerged below waterline!)
    vf_r = Vector((0.0, 2.06, .44))
    vf_t = Vector((0.0, 2.32, .05))
    ve1, ve2, ve3 = ortho_basis(vf_t - vf_r, Vector((0, -1, 0)))
    vf_l = (vf_t - vf_r).length
    oriented_prism(hull, BONE, (vf_r + vf_t) * .5, ve1, ve2, ve3,
                   [(-vf_l * .50, .075, .52), (vf_l * .50, .036, .22)], chamfer_ratio=.12)
    oriented_prism(hull, TEAM, vf_t - ve3 * .04, ve1, ve2, ve3,
                   [(-.04, .042, .24), (.04, .036, .20)], chamfer_ratio=.08, level=1)

    # Twin Rear Horizontal Stabilizer Fins flanking Stern Hub (Back & Hero Views!)
    for s in (-1, 1):
        airfoil_wing(hull, (s * .30, 2.06, .68), (s * .96, 2.26, .68),
                     root_chord=.46, tip_chord=.24, thickness=.065,
                     side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)
        hull.box(TEAM, (s * .97, 2.26, .68), (.05, .22, .058), .01, level=1)

    # 5. Mount Conning Tower, 4 Diving Hydroplanes, Twin Shrouded Pump-Jets & Multi-Domain Weapons!
    build_conning_tower_and_planes(m, hull)
    build_twin_pump_jets(m, hull)
    build_sub_weapons(m, hull)

    # Godot Reference Markers:
    # - WaterlineMark: exact Z-height separating submerged lower half & exposed upper half!
    # - RadarSignature: center point used by enemy Radar/Sonar detection sweeps!
    m.part('WaterlineMark', hull, (0.0, 0.0, .66))
    m.part('RadarSignature', hull, (0.0, -.10, .90))

    # 6. Half-Surfaced Wave Bob, Full Dive/Surface Transitions & Underwater Stealth Animations!
    # Idle (half-surfaced): gentle sea heave (z) & roll (ry)
    waves(dive_rig, 'idle_loop', 'z', .042)
    waves(hull, 'idle_loop', 'ry', 1.8)

    # Surfaced cruise (half-surfaced): brisk wake bob & slight bow trim
    waves(dive_rig, 'move_loop', 'z', .032, cycles=2)
    hull.motion('move_loop', 'rx', [(0, -.8), (.5, .4), (1, -.8)])

    # DEPLOY = Submerge completely beneath the waves (-1.75m -> sail top & masts sink under waterline!)
    dive_rig.motion('deploy', 'z', [(0, 0), (.16, -.10), (.54, -1.18), (.84, -1.72), (1, -1.75)])
    hull.motion('deploy', 'rx', [(0, 0), (.24, 12.5), (.62, 9.5), (.88, 1.5), (1, 0)])

    # FOLD = Surface back to EXACT HALF-BODY EXPOSED position (z = 0.0)!
    dive_rig.motion('fold', 'z', [(0, -1.75), (.16, -1.62), (.56, -.54), (.86, -.04), (1, 0)])
    hull.motion('fold', 'rx', [(0, 0), (.24, -10.5), (.64, -7.5), (.90, -1.0), (1, 0)])

    # SUBMERGED STEALTH CRUISE: stays deep underwater (-1.75m) with calm stealth drift
    dive_rig.motion('submerged_loop', 'z', [
        (0.0, -1.75), (.25, -1.72), (.50, -1.75), (.75, -1.78), (1.0, -1.75),
    ])
    waves(hull, 'submerged_loop', 'ry', .8)

    # Firing recoil kicks (both surfaced & while staying fully submerged at -1.75m!)
    hull.motion('fire_ground', 'rx', [(0, 0), (.16, -2.0), (.68, -.8), (1, 0)])
    hull.motion('fire_air', 'rx', [(0, 0), (.16, -2.5), (.68, -1.0), (1, 0)])
    hull.motion('fire_sea', 'rx', [(0, 0), (.14, -1.2), (.60, -.4), (1, 0)])
    dive_rig.motion('fire_submerged', 'z', [(0, -1.75), (.30, -1.79), (.75, -1.74), (1, -1.75)])
    hull.motion('fire_submerged', 'rx', [(0, 0), (.16, -2.0), (.70, -.8), (1, 0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='attack_sub',
        build_fn=build_attack_sub,
        theme=SUB_THEME,
        accent_cfg=SUB_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=2.3,
        cam_views=[('hero', (.64, -1, .48)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )