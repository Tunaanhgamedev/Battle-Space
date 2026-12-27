"""Standalone factory unit: Quadruped Siege Walker (UNIT_WALKER_02).
Strictly aligned to 'Quadruped Siege Walker (Siege Walker) Robot Đi Bộ 4 Chân Hạng Nặng.png'.
Heavy 4-legged inverse-joint siege walker (~2.35m tall, ~2.88m stance):
- Upper 360-deg Dual Plasma Turret: engages BOTH air and ground targets.
- Lower Dual 4-Tube Flank Missile Pods: engage BOTH air and ground targets.
- Fires ALL 4 weapons simultaneously at BOTH ground ('fire_ground') and air ('fire_air')!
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

# Heavy Quadruped Siege palette: ceramic white, slate-blue hull trim, dark joints & cyan plasma
SIEGE_WALKER_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .110),
    'steel': (.18, .24, .32),
    'silver': (.48, .55, .64),
    'bone': (.84, .88, .92),
    'team': (.05, .28, .78),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: luminous translucent cyan plasma coils for dual turret cannons & pistons
PLASMA_COIL = {
    'name': 'BS_PlasmaCoil',
    'color': (.16, .96, 1.0),
    'metal': .08,
    'rough': .10,
    'alpha': .64,
    'emission': 3.4,
}
REF_IMAGE = 'Quadruped Siege Walker (Siege Walker) Robot Đi Bộ 4 Chân Hạng Nặng.png'

# Extra clip for rapid dual-plasma-only fire while the 2 lower missile pods recharge
EXTRA_CLIPS = {
    'fire_plasma': (236, 16),
}


# ---------------------------------------------------------------------------
# Heavy Inverse-Joint Quadruped Spider Leg (45-deg X-Layout, Diagonal Trot Gait)
# ---------------------------------------------------------------------------

def build_quad_leg(m, chassis, sx, sy, tag, phase):
    """Build one heavy inverse-joint quadruped leg at diagonal corner (sx, sy).
    sx: -1 (-X) or +1 (+X)
    sy: -1 (Front -Y) or +1 (Rear +Y)
    """
    hip = Vector((sx * .54, sy * .54, .62))
    knee = Vector((sx * 1.16, sy * 1.12, .96))
    ankle = Vector((sx * 1.42, sy * 1.36, .18))

    # Horizontal radial direction outward from chassis center & perpendicular tangent
    rad_h = Vector((knee.x - hip.x, knee.y - hip.y, 0.0)).normalized()
    perp_h = Vector((-rad_h.y, rad_h.x, 0.0))

    # 1. Hip Yaw Gimbal (rotates around Z for forward/backward stride swing)
    hip_p = m.part('Hip' + tag, chassis, tuple(hip))
    hip_in = Vector((sx * .36, sy * .36, .62))
    hip_out = hip + rad_h * .08
    hip_p.rod(DARK, tuple(hip_in), tuple(hip_out), .165, 12, .155)
    hip_p.rod(STEEL, tuple(hip - perp_h * .14), tuple(hip + perp_h * .14), .155, 12, .155, level=1)
    # Signature Glowing Cyan Circular Energy Ring on Outer Hip Drum (Iso & Side Views!)
    hip_p.rod(LAMP, tuple(hip - perp_h * .152), tuple(hip + perp_h * .152), .118, 12, .118, level=1)
    hip_p.rod(DARK, tuple(hip - perp_h * .162), tuple(hip + perp_h * .162), .085, 10, .085, level=0)

    # 2. Rising Upper Inverse-Joint Femur (angles UP-OUT from z=0.62 to elevated knee z=0.96!)
    femur = m.part('Femur' + tag, hip_p, tuple(hip))
    e1, e2, e3 = ortho_basis(knee - hip, Vector((0, 0, 1)))
    f_len = (knee - hip).length
    f_mid = (hip + knee) * .5

    # Heavy dark mechanical inner femur frame + ceramic-white beveled top armor shell
    femur.rod(DARK, tuple(hip), tuple(knee), .095, 10, .092)
    oriented_prism(femur, STEEL, f_mid, e1, e2, e3,
                   [(-f_len * .44, .21, .16), (f_len * .44, .19, .15)], chamfer_ratio=.18, level=1)
    oriented_prism(femur, BONE, f_mid + e2 * .065, e1, e2, e3,
                   [(-f_len * .38, .24, .11), (f_len * .40, .21, .10)], chamfer_ratio=.16)
    # Glowing Cyan Hydraulic Piston Strut visible underneath the raised femur (Iso & Side Views!)
    femur.rod(DARK, tuple(hip - Vector((0, 0, .12))), tuple(f_mid - Vector((0, 0, .12))),
              .048, 8, .044, level=1)
    femur.rod(ACCENT, tuple(f_mid - Vector((0, 0, .13))), tuple(knee - Vector((0, 0, .14))),
              .034, 8, .032, level=1)
    femur.rod(LAMP, tuple(f_mid - Vector((0, 0, .13))), tuple(knee - Vector((0, 0, .14))),
              .020, 6, .018, level=0)

    # Elevated Heavy Circular Inverse-Joint Knee Drum
    femur.rod(DARK, tuple(knee - perp_h * .155), tuple(knee + perp_h * .155), .150, 12, .150)
    femur.rod(STEEL, tuple(knee - perp_h * .170), tuple(knee + perp_h * .170), .102, 10, .102, level=1)
    femur.rod(INK, tuple(knee - perp_h * .180), tuple(knee + perp_h * .180), .058, 8, .058, level=0)

    # 3. Steep Armored Lower Shin & Massive Heavy Foot Pad (counter-rotates on Y to stay upright!)
    shin = m.part('Shin' + tag, femur, tuple(knee))
    se1, se2, se3 = ortho_basis(ankle - knee, rad_h)
    s_len = (ankle - knee).length
    s_mid = (knee + ankle) * .5

    # Dark inner shin hydraulic column & glowing cyan inner piston
    shin.rod(DARK, tuple(knee), tuple(ankle), .088, 8, .074)
    shin.rod(ACCENT, tuple(knee - rad_h * .08 - Vector((0, 0, .10))),
             tuple(ankle - rad_h * .05 + Vector((0, 0, .14))), .030, 6, .026, level=0)

    # Thick Ceramic-White Beveled Outer Shin Armor Greave (Iso, Front & Side Views!)
    oriented_prism(
        shin, BONE, s_mid + rad_h * .045, perp_h, rad_h, se3,
        [(-s_len * .48, .27, .24), (-s_len * .06, .28, .25), (s_len * .40, .23, .21)],
        chamfer_ratio=.20)
    # Slate-blue pointed upper inverse-joint knee crest fin jutting above knee (Iso & Side Views!)
    p_crest = knee + rad_h * .06 + Vector((0, 0, .11))
    oriented_prism(
        shin, TEAM, p_crest, perp_h, rad_h, Vector((0, 0, 1)),
        [(-.10, .24, .18), (.06, .20, .13), (.14, .10, .06)],
        chamfer_ratio=.16)
    # Recessed dark technical vent slot on upper outer shin armor
    oriented_prism(
        shin, DARK, s_mid + rad_h * .155 - se3 * .16, perp_h, rad_h, se3,
        [(-.09, .13, .035), (.09, .12, .035)], chamfer_ratio=.10, level=1)

    # Ankle Mechanical Drum Joint
    shin.rod(DARK, (ankle.x, ankle.y, .20), (ankle.x, ankle.y, .09), .118, 10, .130)
    shin.rod(STEEL, tuple(ankle - perp_h * .13), tuple(ankle + perp_h * .13), .076, 8, .076, level=1)

    # Massive Broad Heavy Siege Foot Pad resting flush at z = 0.000!
    ax, ay = ankle.x, ankle.y
    shin.box(DARK, (ax, ay, .042), (.40, .40, .084), .08)
    shin.box(STEEL, (ax, ay, .095), (.32, .32, .082), .06)
    # Outer wide armored main stabilizer toe-spade & twin flanking side claws (Iso & Top Views!)
    for c_dir, scale_c in ((rad_h, 1.15),
                           ((rad_h * .45 + perp_h * .89).normalized(), .92),
                           ((rad_h * .45 - perp_h * .89).normalized(), .92),
                           (-rad_h, .85)):
        c_pos = Vector((ax, ay, .042)) + c_dir * (.19 * scale_c)
        shin.box(DARK, (c_pos.x, c_pos.y, .036), (.15 * scale_c, .15 * scale_c, .072), .028, level=1)
        shin.box(BONE, (c_pos.x, c_pos.y, .080), (.11 * scale_c, .11 * scale_c, .046), .022, level=0)

    # --- 4. Diagonal Trot Gait (move_loop) & Exact Flat-Foot Siege Crouch (deploy/fold) ---
    # Mathematically exact for hip->knee (dx=0.62, dz=0.34):
    # At crouch_deg = 18.6 deg, knee lifts +0.180m relative to hip -> cancels chassis drop -0.180m!
    stride_deg = 11.5
    lift_deg = 17.5
    crouch_deg = 18.6

    hip_keys, fem_keys, shin_keys = [], [], []
    steps = 24
    for n in range(steps + 1):
        t = n / steps
        u = (t + phase) % 1.0
        if u < .5:
            # Stance phase: foot planted flat on z=0, sweeping backward (+Y)
            rz = -sx * stride_deg * (1.0 - 4.0 * u)
            lift = 0.0
        else:
            # Swing phase: foot lifts cleanly off ground & advances forward (-Y)
            w = (u - .5) * 2.0
            rz = sx * stride_deg * cos(w * pi)
            lift = lift_deg * sin(w * pi)
        hip_keys.append((t, rz))
        fem_keys.append((t, -sx * lift))
        shin_keys.append((t, sx * lift))

    hip_p.motion('move_loop', 'rz', hip_keys)
    femur.motion('move_loop', 'ry', fem_keys)
    shin.motion('move_loop', 'ry', shin_keys)

    # Heavy Siege Crouch: lowers chassis -0.18m while keeping all 4 heavy foot pads flush at z=0!
    fold_anim(femur, 'ry', -sx * crouch_deg)
    fold_anim(shin, 'ry', sx * crouch_deg)
    return hip_p, femur, shin


# ---------------------------------------------------------------------------
# Heavy Armored Hull, Front Sensor Visor & Lower Dual 4-Tube Missile Pods
# ---------------------------------------------------------------------------

def build_quad_hull_and_missiles(m):
    """Build sloped armored siege walker hull, front sensor visor, 4 legs & 2 lower missile pods."""
    chassis = m.part('Chassis', m.root, (0.0, 0.0, .82))

    # 1. Central Lower Pelvis Core & Heavy Armored Chin Guard (Front & Iso Views!)
    chassis.box(DARK, (0.0, .02, .62), (1.06, 1.38, .36), .08)
    chassis.box(STEEL, (0.0, -.64, .56), (.66, .34, .34), .06, level=1)
    chassis.box(DARK, (0.0, -.78, .54), (.36, .14, .24), .04, level=1)

    # 2. Main Sloped Ceramic-White Upper Armored Fuselage (Iso, Front, Side & Top Views!)
    # Rear heavy box housing supporting the 360-deg plasma turret ring
    chassis.box(BONE, (0.0, .20, 1.12), (1.42, 1.24, .54), .12, bevel=.03)
    chassis.box(DARK, (0.0, .20, 1.41), (1.28, 1.10, .10), .08, level=1)
    # Sloped Forward Armored Glacis Hood angling smoothly down to the Front Sensor Visor!
    slab(chassis, BONE, (0.0, -.58, 1.10), (1.26, 1.06, .42), rot=(28, 0, 0),
         chamfer=.14, taper=(.82, .90))
    # Signature Royal-Blue Tactical Stripe wrapping across the sloped hull & side cheeks!
    slab(chassis, TEAM, (0.0, -.56, 1.28), (1.30, .24, .12), rot=(28, 0, 0), chamfer=.04)
    for s in (-1, 1):
        chassis.box(TEAM, (s * .72, .20, 1.14), (.05, 1.16, .14), .02, level=1)
        slab(chassis, TEAM, (s * .64, -.48, 1.08), (.06, .68, .14), rot=(28, 0, 0), level=1)
        # Recessed lower front side intake vents flanking the nose (Iso & Side Views!)
        chassis.box(DARK, (s * .52, -.88, .92), (.26, .34, .24), .04, level=1)
        chassis.box(STEEL, (s * .56, -.94, .92), (.18, .22, .16), .02, level=0)

    # 3. Prominent Dark-Blue Front Sensor Visor Hood + Twin Glowing Cyan Eyes (Front & Iso Views!)
    slab(chassis, TEAM, (0.0, -.98, .92), (.70, .44, .30), rot=(24, 0, 0),
         chamfer=.08, taper=(.82, .88))
    slab(chassis, DARK, (0.0, -1.16, .86), (.56, .16, .22), rot=(20, 0, 0), chamfer=.05)
    # Twin glowing cyan optical eyes recessed inside the front sensor visor
    for s in (-1, 1):
        chassis.box(LAMP, (s * .14, -1.245, .86), (.11, .035, .062), level=1)
    # Lower protruding central sensor nose-beak beneath visor
    slab(chassis, STEEL, (0.0, -1.12, .72), (.34, .24, .16), rot=(14, 0, 0), chamfer=.04, level=1)

    # Rear Armored Engine Bulkhead & Twin Slatted Radiator Grilles
    chassis.box(DARK, (0.0, .86, 1.06), (1.14, .20, .46), .06)
    for s in (-1, 1):
        chassis.box(INK, (s * .28, .97, 1.06), (.36, .05, .30), .02, level=1)
        for j in range(4):
            chassis.box(STEEL, (s * .28, .995, .96 + j * .065), (.28, .025, .028), level=0)

    # 4. WEAPON GROUP 1 (LOWER FLANKS): Dual 4-Tube (2x2) Missile Pods — AIR & GROUND!
    # Positioned cleanly below the 360-deg turret bottom (pod top z = 1.44 < turret bottom z = 1.56!)
    for s, label, delay in ((-1, 'R', 0.0), (1, 'L', .22)):
        px, py, pz = s * .96, .14, 1.24
        # Heavy armored side mounting hub connecting flank hull to missile pod
        chassis.rod(DARK, (s * .68, py, pz), (px - s * .14, py, pz), .16, 10, .14)

        # Articulated Mount: horizontal (0 deg) for ground salvo, pitches UP (-28 deg) for air salvo!
        mount = m.part('MissileMount' + label, chassis, (px, py, pz))
        mount.motion('fire_air', 'rx', [(0, 0), (.12, -28), (.76, -28), (.94, -4), (1, 0)])
        fold_anim(mount, 'rx', -8)

        # Recoiling Chunky 4-Tube (2x2) Missile Launcher Pod (Iso, Front, Side & Top Views!)
        pod = m.part('MissilePod' + label, mount, (px, py, pz))
        pod.box(BONE, (px, py + .08, pz), (.42, .74, .40), .06, bevel=.025)
        pod.box(DARK, (px, py - .25, pz), (.44, .14, .42), .05)
        pod.box(INK, (px, py - .325, pz), (.35, .06, .34), .02)
        pod.box(DARK, (px, py + .45, pz), (.34, .09, .34), .04, level=1)
        # Signature Royal-Blue Horizontal Tactical Stripe wrapping outer side of missile pod!
        pod.box(TEAM, (px + s * .214, py + .10, pz), (.024, .58, .12), .01, level=1)
        pod.box(LAMP, (px, py + .498, pz), (.16, .02, .16), level=0)

        # 2x2 = 4 deep recessed circular missile launch tubes & metallic warhead cones!
        for cx_m in (-.085, .085):
            for cz_m in (-.082, .082):
                pod.rod(STEEL, (px + cx_m, py - .30, pz + cz_m), (px + cx_m, py - .36, pz + cz_m),
                        .052, 8, .050, level=1)
                pod.rod(SILVER, (px + cx_m, py - .345, pz + cz_m), (px + cx_m, py - .415, pz + cz_m),
                        .040, 6, .016)

        m.part('MissileMuzzle' + label, pod, (px, py - .45, pz))

        # Fires in BOTH fire_ground AND fire_air (4-gun simultaneous salvo in both domains!)
        if delay > 0:
            m_keys = [(0, 0), (delay, 0), (delay + .10, .16), (delay + .28, .09), (.80, .01), (1, 0)]
        else:
            m_keys = [(0, 0), (.10, .16), (.28, .09), (.64, .01), (1, 0)]
        pod.motion('fire_ground', 'y', m_keys)
        pod.motion('fire_air', 'y', m_keys)

    # 5. Four Heavy Inverse-Joint Legs (Diagonal Trot Gait: FL+RR phase 0.0, FR+RL phase 0.5)
    for sx, sy, tag, phase in (
        (-1, -1, 'FL', 0.0), (1, -1, 'FR', 0.5),
        (-1,  1, 'RL', 0.5), (1,  1, 'RR', 0.0),
    ):
        build_quad_leg(m, chassis, sx, sy, tag, phase)

    # 6. Heavy Siege Walker Chassis Motion (strictly 1 axis per clip!)
    waves(chassis, 'idle_loop', 'z', .012)
    waves(chassis, 'move_loop', 'z', .026, cycles=2)
    chassis.motion('fire_ground', 'rx', [(0, 0), (.11, -3.0), (.36, -1.4), (.76, .3), (1, 0)])
    chassis.motion('fire_air', 'rx', [(0, 0), (.14, -4.5), (.66, -3.0), (1, 0)])
    chassis.motion('fire_plasma', 'rx', [(0, 0), (.10, -1.8), (.40, -.7), (1, 0)])
    # Heavy siege crouch (-0.18m synced mathematically with 18.6-deg inverse-joint leg flex!)
    fold_anim(chassis, 'z', -.18)

    return chassis


# ---------------------------------------------------------------------------
# WEAPON GROUP 2 (TOP): 360-Degree Dual Plasma Turret — AIR & GROUND!
# ---------------------------------------------------------------------------

def build_dual_plasma_turret(m, chassis):
    """Build 360-deg independent top turret carrying Twin Coiled Plasma Cannons.
    GroundYaw & GroundPitch carry ZERO conflicting keyframes so Godot 4 aims freely 360 deg!
    """
    # Mounted cleanly at z = 1.66m (turret ring starts z=1.45, turret hull starts z=1.56 -> clears missile pods!)
    turret_pivot = (0.0, .20, 1.66)
    yaw, pitch = m.gun(chassis, 'Ground', turret_pivot)

    # 1. Heavy Circular Turret Bearing Ring & Armored Boxy Turret Core (on GroundYaw)
    yaw.rod(DARK, (0.0, .20, 1.44), (0.0, .20, 1.57), .48, 16, .45)
    yaw.rod(STEEL, (0.0, .20, 1.50), (0.0, .20, 1.57), .43, 16, .43, level=1)

    # Compact Armored Turret Housing (Front / Side / Top / Iso Views)
    slab(yaw, DARK, (0.0, .24, 1.64), (.82, .94, .22), chamfer=.14)
    slab(yaw, BONE, (0.0, .24, 1.78), (.88, .98, .34), chamfer=.16, taper=(.86, .90))
    # Rear turret heatsink bustle with vertical cooling slats (Iso & Side Views!)
    yaw.box(BONE, (0.0, .68, 1.76), (.78, .32, .32), .06, level=1)
    for k in range(3):
        yaw.box(DARK, (0.0, .845, 1.68 + k * .08), (.56, .03, .036), level=0)
    for s in (-1, 1):
        for k in range(3):
            yaw.box(DARK, (s * .445, .58 + k * .095, 1.76), (.025, .042, .18), level=0)
    # Top raised circular optical/hatch cupola & central targeting crest
    yaw.rod(STEEL, (0.0, .26, 1.94), (0.0, .26, 2.00), .24, 12, .22, level=1)
    yaw.rod(BONE, (0.0, .26, 1.99), (0.0, .26, 2.05), .20, 12, .16)
    yaw.box(TEAM, (0.0, -.06, 1.97), (.36, .30, .06), .03, level=1)

    # Twin Tall Comms Whip Antennae on Rear-Right Roof (-X side, matches Front & Iso Views!)
    for idx, (ax, ay, h_ant) in enumerate(((-.28, .66, .74), (-.18, .58, .44))):
        ant = build_antenna(m, yaw, (ax, ay, 1.94), height=h_ant, label=str(idx),
                            beacon=False, sway_deg=8.0 if idx == 0 else 5.5)
        ant.motion('fire_ground', 'rx', [(0, 0), (.14, -10), (.52, 4), (1, 0)])
        ant.motion('fire_air', 'rx', [(0, 0), (.16, -12), (.56, 5), (1, 0)])

    # 2. Articulated Plasma Cannon Elevation Mount (pitches UP -30 deg in fire_air!)
    p_mount = m.part('PlasmaMount', pitch, (0.0, .12, 1.76))
    p_mount.motion('fire_air', 'rx', [(0, 0), (.12, -30), (.76, -30), (.94, -4), (1, 0)])
    # Recessed twin armored gun trunnion blocks flanking the turret core
    p_mount.box(DARK, (0.0, -.12, 1.76), (.94, .44, .28), .05)

    # Staggered heavy dual-plasma recoil curves (fires in fire_ground, fire_air AND fire_plasma!)
    recoil_r = [(0, 0), (.09, .22), (.24, .16), (.58, .04), (1, 0)]
    recoil_l = [(0, 0), (.08, 0), (.17, .22), (.34, .16), (.68, .04), (1, 0)]

    for s, label, keys in ((-1, 'R', recoil_r), (1, 'L', recoil_l)):
        bx = s * .25
        by = -.20
        bz = 1.76

        # Stationary heavy dark breech mount block
        p_mount.box(BONE, (bx, by + .06, bz), (.26, .46, .28), .05)
        p_mount.box(DARK, (bx, by - .18, bz), (.24, .14, .24), .04)

        # Recoiling Coiled Heavy Plasma Cannon Barrel (Iso, Front, Side & Top Views!)
        slide = m.part('PlasmaSlide' + label, p_mount, (bx, by, bz))

        # Inner dark magnetic plasma rail core spine
        slide.rod(DARK, (bx, by - .20, bz), (bx, by - 1.18, bz), .092, 12, .086)
        # Upper & lower dark armored structural plasma clamping rails (Side & Iso Views!)
        slide.box(STEEL, (bx, by - .70, bz + .098), (.095, .94, .052), .015, level=1)
        slide.box(STEEL, (bx, by - .70, bz - .098), (.095, .94, .052), .015, level=1)

        # Iconic 6 Segmented Blazing Cyan Plasma Accelerator Coil Rings along each barrel!
        for k in range(6):
            yc = by - .32 - k * .115
            # Translucent outer glowing plasma coil ring (BS_PlasmaCoil)
            slide.rod(ACCENT, (bx, yc + .034, bz), (bx, yc - .034, bz), .122, 12, .122)
            # Intense solid emissive cyan inner ring core (LAMP)
            slide.rod(LAMP, (bx, yc + .018, bz), (bx, yc - .018, bz), .110, 10, .110, level=1)
            # Dark metallic separator fin between coils (LOD 0)
            slide.rod(DARK, (bx, yc - .040, bz), (bx, yc - .068, bz), .104, 10, .104, level=0)

        # Heavy Cylindrical Dark-Steel Plasma Accelerator Muzzle Cap & Glowing Bore!
        slide.rod(DARK, (bx, by - 1.02, bz), (bx, by - 1.24, bz), .118, 12, .112)
        slide.rod(STEEL, (bx, by - 1.08, bz), (bx, by - 1.18, bz), .126, 12, .124, level=1)
        slide.rod(INK, (bx, by - 1.22, bz), (bx, by - 1.28, bz), .078, 10, .072)
        slide.rod(LAMP, (bx, by - 1.24, bz), (bx, by - 1.275, bz), .054, 8, .048, level=0)

        m.part('PlasmaMuzzle' + label, slide, (bx, by - 1.34, bz))

        # Fires in ALL 3 combat clips: fire_ground (4-gun), fire_air (4-gun), fire_plasma (2-gun)!
        slide.motion('fire_ground', 'y', keys)
        slide.motion('fire_air', 'y', keys)
        slide.motion('fire_plasma', 'y', keys)

    # Center fallback muzzle nodes between twin plasma cannons
    m.part('GroundMuzzle', p_mount, (0.0, -1.54, 1.76))
    m.part('AirMuzzle', p_mount, (0.0, -1.54, 1.76))
    return yaw, pitch


# ---------------------------------------------------------------------------
# Main Quadruped Siege Walker Assembly
# ---------------------------------------------------------------------------

def build_siege_walker(lod):
    m = Model('SiegeWalker', 2, lod)
    chassis = build_quad_hull_and_missiles(m)
    build_dual_plasma_turret(m, chassis)
    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='siege_walker',
        build_fn=build_siege_walker,
        theme=SIEGE_WALKER_THEME,
        accent_cfg=PLASMA_COIL,
        ref_image=REF_IMAGE,
        light_scale=2.0,
        cam_views=[('hero', (.64, -1, .48)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )