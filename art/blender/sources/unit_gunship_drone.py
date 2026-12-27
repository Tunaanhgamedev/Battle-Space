"""Standalone factory unit: Heavy Gunship Drone (UNIT_FLIGHT_05).
Strictly aligned to 'Heavy Gunship Drone (Gunship Drone) Robot Bay Vũ Trang Hạng Nặng.png'.
Produced exclusively by the Air Factory ('air_factory').
Armament (3 heavy weapon banks — Air & Ground):
  - 1x Center Chin 6-Barrel Rotary Gatling Plasma Cannon (GatlingMuzzle)
  - 2x Underslung 9-Tube (3x3) Rocket Pods (RocketMuzzleR / RocketMuzzleL)
Propulsion:
  - 4x Quad Shrouded Tilt-Rotors in H-frame layout (TiltShroudFL/FR/RL/RR -> RotorFL/FR/RL/RR)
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

# Heavy Gunship Drone palette: ceramic white armor, cobalt stripes, gunmetal & cyan plasma
DRONE_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .55, .64),
    'bone': (.84, .88, .92),
    'team': (.05, .28, .82),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: translucent glowing cyan plasma for quad lift jets, glass & muzzle flashes
DRONE_PLASMA = {
    'name': 'BS_DronePlasma',
    'color': (.16, .95, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .52,
    'emission': 3.4,
}
REF_IMAGE = 'Heavy Gunship Drone (Gunship Drone) Robot Bay Vũ Trang Hạng Nặng.png'

# Extra clips for independent center-gatling bursts & twin 9-tube rocket salvos
EXTRA_CLIPS = {
    'fire_gatling': (236, 16),
    'fire_rockets': (260, 20),
}


# ---------------------------------------------------------------------------
# 1. Quad Shrouded Tilt-Rotor Assembly (H-Frame Wing Booms + 4 Ducted Rotors)
# ---------------------------------------------------------------------------

def build_quad_tilt_rotors(m, airframe):
    """Build left/right H-frame rotor outriggers & 4 articulated shrouded tilt-rotors."""
    # 1. Left & Right Mid-Wing Outrigger Booms + Fore/Aft Rotor Carrier Arms (Top View!)
    for s in (-1, 1):
        # Thick armored mid-wing spar jutting outward from mid-fuselage (x = ±0.52 to ±1.22)
        airfoil_wing(
            airframe, (s * .50, .02, 1.18), (s * 1.18, .04, 1.18),
            root_chord=.82, tip_chord=.54, thickness=.17,
            side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)
        # Longitudinal H-frame structural pylon arm bridging Front (-0.60) & Rear (+0.68) axles
        airframe.box(DARK, (s * 1.04, .04, 1.17), (.20, 1.32, .16), .04)
        airframe.box(BONE, (s * 1.04, .04, 1.22), (.18, 1.22, .10), .03, level=1)
        airframe.box(TEAM, (s * 1.04, .04, 1.26), (.14, .46, .045), .015, level=1)

    # 2. Four Articulated Shrouded Tilt-Rotors (FL, FR, RL, RR — counter-rotating diagonal pairs!)
    # Centers at x = ±1.58, y = -0.60 (Front) and +0.68 (Rear); outer radius = 0.54m -> clean 0.20m gap!
    rotor_specs = [
        (-1, -.60, 'FR',  1),
        (1,  -.60, 'FL', -1),
        (-1,  .68, 'RR', -1),
        (1,   .68, 'RL',  1),
    ]
    for s, cy, tag, spin_dir in rotor_specs:
        cx, cz = s * 1.58, 1.17

        # Heavy cylindrical pivot axle connecting carrier arm (x = ±1.04) directly to shroud hub!
        airframe.rod(DARK, (s * 1.02, cy, cz), (s * 1.16, cy, cz), .095, 10, .088)
        airframe.rod(STEEL, (s * 1.08, cy, cz), (s * 1.18, cy, cz), .078, 8, .076, level=1)

        # Articulated Shroud Housing rotating cleanly around X axis (rx) on its horizontal axle!
        shroud = m.part('TiltShroud' + tag, airframe, (cx, cy, cz))

        # Hollow 12-Segment Octagonal/Circular Armored Rotor Ring (true open duct — see-through!)
        n_seg = 12
        r_ring = .48
        seg_w = 2.0 * r_ring * sin(pi / n_seg) * 1.12
        for k in range(n_seg):
            ang = k * (2 * pi / n_seg)
            rx = cx + r_ring * cos(ang)
            ry = cy + r_ring * sin(ang)
            rot_z = ang * 180 / pi + 90.0
            slab(shroud, BONE, (rx, ry, cz + .02), (seg_w, .14, .18), rot=(0, 0, rot_z), chamfer=.025)
            slab(shroud, DARK, (rx, ry, cz - .08), (seg_w * .98, .12, .07), rot=(0, 0, rot_z),
                 chamfer=.015, level=1)
            # Signature Royal-Blue Outer Rim Bumper Panels facing outward & front/back (Iso & Top Views!)
            if k in (0, 3, 6, 9):
                ox = cx + (r_ring + .055) * cos(ang)
                oy = cy + (r_ring + .055) * sin(ang)
                slab(shroud, TEAM, (ox, oy, cz), (seg_w * .78, .055, .13),
                     rot=(0, 0, rot_z), chamfer=.015, level=1)

        # 4 Internal Radial Stator Support Struts anchoring central rotor hub inside the open duct!
        for k in range(4):
            ang = k * (pi / 2)
            shroud.rod(DARK, (cx, cy, cz - .04),
                       (cx + .45 * cos(ang), cy + .45 * sin(ang), cz - .04),
                       .028, 6, .024, level=1)

        # Central Armored Motor Hub & Lower Glowing Cyan Lift Emitter Ring
        shroud.rod(DARK, (cx, cy, cz - .10), (cx, cy, cz + .08), .125, 10, .105)
        shroud.rod(STEEL, (cx, cy, cz + .05), (cx, cy, cz + .11), .088, 10, .062, level=1)
        shroud.rod(LAMP, (cx, cy, cz - .12), (cx, cy, cz - .06), .16, 12, .14, level=1)

        # Spinning 6-Blade Ducted Rotor inside the Open Shroud (Top & Iso Views!)
        fan = m.part('Rotor' + tag, shroud, (cx, cy, cz + .02))
        fan.rod(STEEL, (cx, cy, cz - .01), (cx, cy, cz + .07), .092, 10, .072)
        fan.rod(LAMP, (cx, cy, cz + .06), (cx, cy, cz + .095), .048, 8, .030, level=0)
        for k in range(6):
            ang = k * (2 * pi / 6)
            bx = cx + .41 * cos(ang)
            by = cy + .41 * sin(ang)
            e_b = Vector((cos(ang), sin(ang), 0.0))
            e_t = Vector((-sin(ang), cos(ang), .26)).normalized()
            e_n = e_b.cross(e_t).normalized()
            oriented_prism(fan, DARK if k % 2 == 0 else STEEL,
                           Vector((cx, cy, cz + .02)) + e_b * .22,
                           e_t, e_n, e_b,
                           [(-.19, .085, .022), (.19, .065, .016)], chamfer_ratio=.12)

        # Downward Translucent Cyan Plasma Lift Plume under each Rotor (Front & Iso Views!)
        plume = m.part('LiftPlume' + tag, shroud, (cx, cy, cz - .12))
        plume.rod(LAMP, (cx, cy, cz - .10), (cx, cy, cz - .36), .20, 12, .05)
        plume.rod(ACCENT, (cx, cy, cz - .09), (cx, cy, cz - .56), .30, 14, .06)
        m.part('Exhaust' + tag, shroud, (cx, cy, cz - .16))

        # Continuous high-speed counter-rotating spin across ALL 8 clips!
        for clip, turns in (
            ('idle_loop', 4), ('move_loop', 5), ('deploy', 4), ('fold', 4),
            ('fire_ground', 4), ('fire_air', 4), ('fire_gatling', 4), ('fire_rockets', 4),
        ):
            fan.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

        # Live downward lift-plume pulse
        waves(plume, 'idle_loop', 'z', .045, cycles=2)
        waves(plume, 'move_loop', 'z', .065, cycles=2)

        # Quad Tilt-Rotor Vector Pitching (strictly 1 axis 'rx' -> zero boom clipping!):
        # +rx tilts forward for cruise thrust; -rx brakes into precision hover!
        waves(shroud, 'idle_loop', 'rx', 1.6)
        shroud.motion('move_loop', 'rx', [(0, 16), (.5, 19), (1, 16)])
        shroud.motion('fire_ground', 'rx', [(0, 0), (.16, 8), (.84, 7), (1, 0)])
        shroud.motion('fire_air', 'rx', [(0, 0), (.16, 10), (.84, 8), (1, 0)])
        shroud.motion('fire_gatling', 'rx', [(0, 0), (.16, 6), (.84, 5), (1, 0)])
        shroud.motion('fire_rockets', 'rx', [(0, 0), (.16, -4), (.82, -3), (1, 0)])
        fold_anim(shroud, 'rx', -8)


# ---------------------------------------------------------------------------
# 2. WEAPON BANK 1: Center Heavy 6-Barrel Rotary Gatling Plasma Cannon
# ---------------------------------------------------------------------------

def build_center_rotary_gatling(m, airframe):
    """Build SINGLE massive 6-barrel chin rotary gatling cannon (Front / Side / Iso Views!)."""
    pivot = (0.0, -1.16, .68)
    chin = m.part('ChinPitch', airframe, pivot)

    # Heavy Armored Under-Chin Gimbal Turret Mount & Ammo Drum
    chin.box(DARK, (0.0, -1.04, .74), (.44, .56, .26), .05)
    chin.box(STEEL, (0.0, -1.10, .68), (.34, .46, .24), .04, level=1)
    chin.rod(DARK, (-.24, -1.10, .68), (.24, -1.10, .68), .14, 10, .14, level=1)
    chin.box(TEAM, (0.0, -1.26, .78), (.24, .24, .08), .02, level=1)

    # High-Speed Spinning 6-Barrel Heavy Plasma Gatling Cluster (rotates around local Y!)
    by = -1.36
    bz = .68
    spin = m.part('GatlingSpin', chin, (0.0, by, bz))

    # Central dark drive shaft & glowing cyan plasma accelerator core
    spin.rod(DARK, (0.0, by, bz), (0.0, by - .96, bz), .056, 8, .050)
    spin.rod(ACCENT, (0.0, by - .10, bz), (0.0, by - .82, bz), .104, 12, .104, level=0)
    # Heavy circular barrel clamp collars (breech, mid, muzzle)
    spin.rod(DARK, (0.0, by, bz), (0.0, by - .16, bz), .136, 12, .136)
    spin.rod(STEEL, (0.0, by - .42, bz), (0.0, by - .52, bz), .128, 12, .128, level=1)
    spin.rod(DARK, (0.0, by - .78, bz), (0.0, by - .96, bz), .132, 12, .126)

    # 6 Thick Individual Rotary Gatling Barrels arranged in a hex ring!
    for k in range(6):
        ang = k * (2 * pi / 6)
        gx = .080 * cos(ang)
        gz = bz + .080 * sin(ang)
        spin.rod(STEEL if k % 2 == 0 else DARK, (gx, by - .06, gz), (gx, by - .86, gz), .028, 6, .028)
        spin.rod(LAMP, (gx, by - .20, gz), (gx, by - .74, gz), .018, 6, .018, level=0)
        spin.rod(DARK, (gx, by - .84, gz), (gx, by - 1.02, gz), .030, 6, .028, level=1)
        spin.rod(LAMP, (gx, by - 1.00, gz), (gx, by - 1.03, gz), .017, 5, .015, level=0)

    m.part('GatlingMuzzle', chin, (0.0, by - 1.10, bz))
    m.part('GroundMuzzle', chin, (0.0, by - 1.10, bz))

    # Blistering 6-turn rotation in fire_ground, fire_air & fire_gatling; slow spin-up on deploy!
    for clip in ('fire_ground', 'fire_air', 'fire_gatling'):
        spin.motion(clip, 'ry', [(k / 24, 360.0 * 6 * k / 24) for k in range(25)])
    spin.motion('deploy', 'ry', [(0, 0), (1, 180)])

    # Pitch downward (+12 deg) for ground suppression, level/up (-6 deg) for anti-air!
    chin.motion('fire_ground', 'rx', [(0, 0), (.10, 12), (.86, 12), (1, 0)])
    chin.motion('fire_air', 'rx', [(0, 0), (.10, -6), (.86, -6), (1, 0)])
    chin.motion('fire_gatling', 'rx', [(0, 0), (.10, 10), (.86, 10), (1, 0)])
    fold_anim(chin, 'rx', 10)
    return chin


# ---------------------------------------------------------------------------
# 3. WEAPON BANK 2: Twin Underslung 9-Tube (3x3) Heavy Rocket Pods
# ---------------------------------------------------------------------------

def build_underslung_rocket_pods(m, airframe):
    """Build twin symmetrical 9-tube (3x3) rocket pods under wing roots (Front & Iso Views!)."""
    ripple_r = [(0, 0), (.07, .12), (.20, .02), (.38, .12), (.54, .02), (.74, .12), (1, 0)]
    ripple_l = [(0, 0), (.16, 0), (.24, .12), (.40, .02), (.56, .12), (.72, .02), (.86, .12), (1, 0)]
    flash_r = [(0, 0), (.06, .28), (.18, 0), (.36, .28), (.48, 0), (.72, .28), (.86, 0), (1, 0)]
    flash_l = [(0, 0), (.14, 0), (.22, .28), (.34, 0), (.54, .28), (.68, 0), (.84, .28), (1, 0)]

    for s, label, r_keys, f_keys in ((-1, 'R', ripple_r, flash_r), (1, 'L', ripple_l, flash_l)):
        px, py, pz = s * .78, -.28, .80
        # Armored pylon bracket suspending rocket pod cleanly under inner wing boom
        airframe.box(DARK, (px, py + .08, 1.02), (.26, .54, .18), .03, level=1)

        mount = m.part('RocketMount' + label, airframe, (px, py, pz))
        mount.motion('fire_ground', 'rx', [(0, 0), (.12, 10), (.84, 10), (1, 0)])
        mount.motion('fire_air', 'rx', [(0, 0), (.12, -6), (.84, -6), (1, 0)])
        mount.motion('fire_rockets', 'rx', [(0, 0), (.12, 6), (.84, 6), (1, 0)])
        fold_anim(mount, 'rx', 6)

        pod = m.part('RocketPod' + label, mount, (px, py, pz))
        # Chunky ceramic-white & dark-steel rectangular 9-tube pod casing (Side & Iso Views!)
        pod.box(BONE, (px, py + .06, pz), (.38, .78, .36), .05, bevel=.02)
        pod.box(TEAM, (px + s * .18, py + .08, pz), (.05, .56, .14), .015, level=1)
        pod.box(DARK, (px, py - .31, pz), (.40, .12, .38), .04)
        pod.box(INK, (px, py - .375, pz), (.32, .05, .30), .02)
        pod.box(DARK, (px, py + .44, pz), (.32, .08, .30), .03, level=1)

        # 3 cols x 3 rows = 9 recessed circular rocket launch tubes & warhead tips!
        for col in (-1, 0, 1):
            for row in (-1, 0, 1):
                tx = px + col * .092
                tz = pz + row * .088
                pod.rod(STEEL, (tx, py - .36, tz), (tx, py - .41, tz), .032, 6, .030, level=1)
                pod.rod(SILVER, (tx, py - .40, tz), (tx, py - .44, tz), .024, 6, .012, level=0)

        # Hidden-at-rest Rear Rocket Ignition Flash (pops out +0.28m from rear vent on fire!)
        r_fl = m.part('RocketFlash' + label, pod, (px, py + .20, pz))
        r_fl.rod(LAMP, (px, py + .08, pz), (px, py + .34, pz), .11, 8, .04)
        r_fl.rod(ACCENT, (px, py + .06, pz), (px, py + .42, pz), .15, 10, .03, level=0)

        m.part('RocketMuzzle' + label, pod, (px, py - .48, pz))
        for clip in ('fire_ground', 'fire_air', 'fire_rockets'):
            pod.motion(clip, 'y', r_keys)
            r_fl.motion(clip, 'y', f_keys)

    m.part('AirMuzzle', airframe, (0.0, -.76, .80))


# ---------------------------------------------------------------------------
# 4. Main Armored Drone Fuselage, Optical Nose & V-Tail Flight Stabilizers
# ---------------------------------------------------------------------------

def build_gunship_drone(lod):
    m = Model('GunshipDrone', 5, lod)

    # Hovering Drone Airframe Pivot (floats cleanly at z = 1.12m, zero floor clipping!)
    airframe = m.part('Airframe', m.root, (0.0, 0.0, 1.12))

    # 1. Heavy Angular Armored Drone Fuselage (y = -1.66 nose to +1.64 tail!)
    airframe.shell(BONE, [
        (-1.64, 0.0, .92, .30, .24),
        (-1.16, 0.0, 1.04, .74, .54),
        (-.44,  0.0, 1.16, 1.08, .72),
        (.48,   0.0, 1.18, 1.02, .68),
        (1.16,  0.0, 1.24, .74, .46),
        (1.62,  0.0, 1.28, .48, .32),
    ], cut=.20)
    # Dark armored lower ventral keel & sloped rear underbelly (Side View!)
    airframe.box(DARK, (0.0, -.12, .80), (.84, 1.88, .18), .06)
    slab(airframe, DARK, (0.0, .96, .96), (.72, .84, .22), rot=(-22, 0, 0), chamfer=.06)

    # Pointed Armored Nose Sensor Block + Iconic Square Glowing Cyan Optical Eye (Front & Iso Views!)
    slab(airframe, DARK, (0.0, -1.58, .92), (.34, .26, .24), rot=(16, 0, 0), chamfer=.05)
    slab(airframe, LAMP, (0.0, -1.70, .91), (.15, .045, .14), rot=(16, 0, 0), chamfer=.015)
    slab(airframe, ACCENT, (0.0, -1.72, .91), (.19, .03, .16), rot=(16, 0, 0), level=0)

    # Twin Lower Nose Cheek Dual-Cyan Optical Sensor Pods (Front & Iso Views!)
    for s in (-1, 1):
        slab(airframe, DARK, (s * .34, -1.24, .92), (.22, .38, .24), rot=(12, 0, -s * 8), chamfer=.04)
        for dz_s in (-.045, .045):
            airframe.box(LAMP, (s * .34, -1.435, .92 + dz_s), (.10, .03, .055), level=0)

    # 2. Armored Multi-Pane Drone Sensor Cockpit Dome (Front / Side / Top / Iso Views!)
    slab(airframe, INK, (0.0, -1.04, 1.24), (.50, .86, .32), rot=(26, 0, 0),
         chamfer=.08, taper=(.72, .86))
    slab(airframe, ACCENT, (0.0, -1.04, 1.27), (.44, .76, .24), rot=(26, 0, 0),
         chamfer=.06, taper=(.74, .86), level=1)
    # White armored window divider frame ribs
    slab(airframe, BONE, (0.0, -1.16, 1.22), (.52, .07, .28), rot=(26, 0, 0), level=1)
    slab(airframe, BONE, (0.0, -1.04, 1.32), (.065, .78, .12), rot=(26, 0, 0), level=0)

    # Dorsal Spine Ridge & Iconic Transverse Royal-Blue Tactical Stripes (Top & Iso Views!)
    slab(airframe, BONE, (0.0, .28, 1.46), (.64, 1.62, .18), chamfer=.08, taper=(.86, .92))
    slab(airframe, DARK, (0.0, .38, 1.54), (.36, .68, .08), chamfer=.04, level=1)
    # Wide royal-blue transverse tactical bands across mid-fuselage & rear tail boom!
    airframe.box(TEAM, (0.0, -.12, 1.44), (1.06, .24, .18), .04, level=1)
    airframe.box(TEAM, (0.0, .92, 1.38), (.82, .18, .16), .03, level=1)
    for s in (-1, 1):
        slab(airframe, TEAM, (s * .48, -.82, 1.04), (.06, .34, .16), rot=(20, 0, -s * 12), level=1)

    # 3. Prominent Twin Upper Shoulder Intake Cowls with Glowing Cyan Cores (Front & Iso Views!)
    for s in (-1, 1):
        ix = s * .36
        slab(airframe, BONE, (ix, -.38, 1.38), (.26, .64, .28), rot=(8, 0, 0), chamfer=.05)
        airframe.box(DARK, (ix, -.68, 1.36), (.22, .12, .24), .04)
        airframe.box(INK, (ix, -.73, 1.36), (.16, .05, .18), .02)
        airframe.rod(LAMP, (ix, -.71, 1.36), (ix, -.76, 1.36), .068, 10, .058)
        airframe.rod(ACCENT, (ix, -.74, 1.36), (ix, -.78, 1.36), .082, 10, .048, level=0)

    # 4. Twin Canted V-Tail Flight Stabilizers, Horizontal Tailplanes & Rear Booster Exhaust!
    for s in (-1, 1):
        # Tall canted V-Tail vertical fin rising to z = 2.02m (Front, Side & Top Views!)
        v_root = Vector((s * .28, 1.08, 1.30))
        v_tip = Vector((s * .64, 1.56, 2.02))
        e1, e2, e3 = ortho_basis(v_tip - v_root, Vector((0, -1, 0)))
        v_len = (v_tip - v_root).length
        oriented_prism(airframe, BONE, (v_root + v_tip) * .5, e1, e2, e3,
                       [(-v_len * .50, .075, .58), (v_len * .16, .055, .40), (v_len * .50, .032, .22)],
                       chamfer_ratio=.14)
        oriented_prism(airframe, TEAM, (v_root + v_tip) * .5 + e2 * .16, e1, e2, e3,
                       [(-v_len * .46, .082, .12), (v_len * .46, .038, .07)],
                       chamfer_ratio=.10, level=1)
        oriented_prism(airframe, TEAM, v_tip - e3 * .05, e1, e2, e3,
                       [(-.06, .042, .24), (.05, .034, .20)], chamfer_ratio=.08, level=1)

        # Swept Horizontal Rear Tailplane Stabilizer (cleanly inboard of rear rotors!)
        airfoil_wing(
            airframe, (s * .26, 1.24, 1.24), (s * .96, 1.56, 1.22),
            root_chord=.46, tip_chord=.20, thickness=.065,
            side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)

    # Rear Central Auxiliary Jet Exhaust Nozzle
    airframe.rod(DARK, (0.0, 1.48, 1.28), (0.0, 1.76, 1.28), .16, 12, .13)
    airframe.rod(LAMP, (0.0, 1.70, 1.28), (0.0, 1.78, 1.28), .095, 10, .080, level=0)

    # 5. Mount Quad Shrouded Tilt-Rotors, Center Rotary Gatling & Twin 9-Tube Rocket Pods
    build_quad_tilt_rotors(m, airframe)
    build_center_rotary_gatling(m, airframe)
    build_underslung_rocket_pods(m, airframe)

    # 6. Stable Quad-Rotor Hover, Cruise & Fire-Support Animations (1 trans + 1 rot axis per clip!)
    waves(airframe, 'idle_loop', 'z', .055)
    waves(airframe, 'idle_loop', 'ry', 2.0)

    waves(airframe, 'move_loop', 'z', .040, cycles=2)
    airframe.motion('move_loop', 'rx', [(0, 6.5), (.5, 8.0), (1, 6.5)])

    airframe.motion('fire_ground', 'rx', [(0, 0), (.12, 5.5), (.84, 4.5), (1, 0)])
    airframe.motion('fire_air', 'rx', [(0, 0), (.12, -4.0), (.84, -3.2), (1, 0)])
    airframe.motion('fire_gatling', 'rx', [(0, 0), (.12, 3.0), (.84, 2.5), (1, 0)])
    airframe.motion('fire_rockets', 'rx', [(0, 0), (.14, -2.5), (.82, -1.8), (1, 0)])

    # Precision Low-Altitude Hover Overwatch ('deploy' / 'fold')
    fold_anim(airframe, 'z', -.20)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='gunship_drone',
        build_fn=build_gunship_drone,
        theme=DRONE_THEME,
        accent_cfg=DRONE_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=2.2,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )