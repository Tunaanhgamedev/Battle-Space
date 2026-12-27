"""Standalone factory unit: VTOL Aerial Strike Mecha (UNIT_FLIGHT_04).
Produced exclusively by the Air Factory ('air_factory').
4-Weapon Dual-Bank Armament:
  - 2 INNER Chin Plasma Blaster Cannons (InnerGunMuzzleL/R): rapid mid-range air & ground fire.
  - 2 OUTER Underwing Guided Missile Launchers (OuterMissileMuzzleL/R): long-range air & ground missiles.
Clips:
  - idle_loop, move_loop, deploy, fold
  - fire_ground   : ALL 4 weapons firing simultaneously at ground targets
  - fire_air      : ALL 4 weapons firing simultaneously at air targets
  - fire_blasters : ONLY 2 inner plasma cannons firing (while outer missiles recharge)
  - fire_missiles : ONLY 2 outer missile launchers firing (long-range missile opener)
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

# Sleek Aerospace VTOL Strike palette: ceramic white, slate-cobalt trim, dark intakes & cyan
VTOL_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .55, .64),
    'bone': (.84, .88, .92),
    'team': (.05, .28, .82),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: translucent glowing cyan energy for VTOL rotor halos, vector exhausts & glass
VTOL_PLASMA = {
    'name': 'BS_VTOLPlasma',
    'color': (.16, .95, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .54,
    'emission': 3.4,
}
REF_IMAGE = 'VTOL Aerial Strike Mecha (Aerial Strike Mecha) Robot Bay Không Kích Phản Lực.png'

# Extra dedicated clips for independent inner-gun bursts & outer-missile salvos
EXTRA_CLIPS = {
    'fire_blasters': (236, 16),
    'fire_missiles': (260, 20),
}


# ---------------------------------------------------------------------------
# 1. Tilting Ducted-Fan VTOL Thruster Nacelle (Left & Right Mid-Wing)
# ---------------------------------------------------------------------------

def build_vtol_nacelle(m, airframe, side, label):
    """Build tilting VTOL thruster nacelle with front intake louver, rear nozzle & spinning fan."""
    s = side  # -1 = Right (-X), +1 = Left (+X)
    px, py, pz = s * 1.04, .06, 1.04

    pod = m.part('TiltPod' + label, airframe, (px, py, pz))

    # Main armored ceramic-white & dark boxy-cylindrical VTOL nacelle shroud
    pod.box(DARK, (px, py + .04, pz - .02), (.50, .86, .40), .09)
    slab(pod, BONE, (px, py + .02, pz + .06), (.56, .92, .26), chamfer=.10, taper=(.90, .94))
    pod.box(TEAM, (px + s * .24, py + .06, pz + .02), (.10, .62, .18), .03, level=1)

    # Tall Front Vertical Slatted Air Intake Grille
    pod.box(DARK, (px, py - .44, pz - .02), (.42, .14, .44), .06)
    pod.box(STEEL, (px, py - .48, pz - .02), (.34, .08, .38), .04, level=1)
    pod.box(INK, (px, py - .51, pz - .02), (.26, .04, .32), .02)
    for k in range(5):
        pod.box(STEEL, (px, py - .525, pz - .14 + k * .060), (.24, .025, .022), level=0)

    # Rear Circular Vector Jet Exhaust Bell on back of VTOL nacelle
    pod.rod(DARK, (px, py + .44, pz - .01), (px, py + .64, pz - .01), .20, 12, .16)
    pod.rod(STEEL, (px, py + .48, pz - .01), (px, py + .62, pz - .01), .21, 12, .17, level=1)
    pod.rod(LAMP, (px, py + .60, pz - .01), (px, py + .66, pz - .01), .115, 10, .095, level=0)

    # Top Circular Recessed Ducted VTOL Fan Ring & Glowing Cyan Rim
    pod.rod(BONE, (px, py + .02, pz + .14), (px, py + .02, pz + .24), .34, 16, .31)
    pod.rod(DARK, (px, py + .02, pz + .16), (px, py + .02, pz + .25), .28, 16, .27)
    pod.rod(LAMP, (px, py + .02, pz + .17), (px, py + .02, pz + .23), .265, 16, .255)
    pod.rod(ACCENT, (px, py + .02, pz + .15), (px, py + .02, pz + .26), .245, 14, .235, level=0)
    # Bottom lift-thrust aperture ring underneath the nacelle
    pod.rod(DARK, (px, py + .02, pz - .22), (px, py + .02, pz - .14), .27, 14, .29, level=1)
    pod.rod(ACCENT, (px, py + .02, pz - .28), (px, py + .02, pz - .20), .20, 12, .25, level=0)

    # Spinning 6-Blade Ducted VTOL Turbine Rotor inside the Circular Shroud
    fan = m.part('VTOLFan' + label, pod, (px, py + .02, pz + .19))
    fan.rod(STEEL, (px, py + .02, pz + .14), (px, py + .02, pz + .24), .085, 10, .062)
    fan.rod(LAMP, (px, py + .02, pz + .22), (px, py + .02, pz + .255), .052, 8, .034, level=0)
    for k in range(6):
        ang = k * (2 * pi / 6)
        tx = px + .235 * cos(ang)
        ty = py + .02 + .235 * sin(ang)
        fan.rod(BONE if k % 2 == 0 else SILVER,
                (px, py + .02, pz + .19), (tx, ty, pz + .19), .028, 4, .022, level=1)

    # Continuous high-speed turbine spin across ALL 8 clips!
    direction = 1 if s > 0 else -1
    for clip, turns in (
        ('idle_loop', 4), ('move_loop', 5), ('deploy', 4), ('fold', 4),
        ('fire_ground', 4), ('fire_air', 4), ('fire_blasters', 4), ('fire_missiles', 4),
    ):
        fan.motion(clip, 'rz', [(k / 24, 360.0 * turns * direction * k / 24) for k in range(25)])

    # Nacelle Vector Tilt (pure single-axis 'rx' around wing-spar center -> zero clipping!)
    waves(pod, 'idle_loop', 'rx', 1.8)
    pod.motion('move_loop', 'rx', [(0, 20), (.5, 23), (1, 20)])
    pod.motion('fire_ground', 'rx', [(0, 0), (.18, 10), (.82, 8), (1, 0)])
    pod.motion('fire_air', 'rx', [(0, 0), (.18, 14), (.82, 12), (1, 0)])
    pod.motion('fire_blasters', 'rx', [(0, 0), (.18, 8), (.82, 7), (1, 0)])
    pod.motion('fire_missiles', 'rx', [(0, 0), (.18, -4), (.80, -3), (1, 0)])
    fold_anim(pod, 'rx', -12)
    return pod


# ---------------------------------------------------------------------------
# 2. Swept Vector Wings & 2 OUTER Guided Missile Launchers (Weapons 3 & 4)
# ---------------------------------------------------------------------------

def build_vector_wings_and_outer_missiles(m, airframe):
    """Build swept vector wings, upturned winglets & 2 articulated OUTER missile launchers."""
    for s, label, delay in ((-1, 'R', 0.0), (1, 'L', .22)):
        # 1. Heavy Inner Wing Root Bridge & Cylindrical Swivel Spar
        airframe.box(BONE, (s * .68, .08, 1.04), (.36, .66, .20), .05)
        airframe.rod(DARK, (s * .52, .06, 1.04), (s * 1.40, .06, 1.04), .095, 10, .095)

        # 2. Outer Swept Vector Wing (x = ±1.34 to ±2.36)
        airfoil_wing(
            airframe, (s * 1.34, .04, 1.02), (s * 2.36, .34, .98),
            root_chord=.72, tip_chord=.28, thickness=.095,
            side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)
        slab(airframe, TEAM, (s * 1.88, .20, 1.04), (.14, .48, .055),
             rot=(0, s * 2, s * 16), chamfer=.015, level=1)
        slab(airframe, DARK, (s * 1.82, .44, .99), (.86, .10, .055),
             rot=(0, s * 2, s * 16), chamfer=.012, level=1)

        # 3. Sharp Upturned Wingtip Winglets
        w_root = Vector((s * 2.34, .34, .98))
        w_tip = Vector((s * 2.52, .50, 1.36))
        e1, e2, e3 = ortho_basis(w_tip - w_root, Vector((0, -1, 0)))
        w_len = (w_tip - w_root).length
        oriented_prism(airframe, BONE, (w_root + w_tip) * .5, e1, e2, e3,
                       [(-w_len * .50, .055, .28), (w_len * .50, .028, .12)], chamfer_ratio=.14)
        oriented_prism(airframe, TEAM, (w_root + w_tip) * .5 + e2 * .06, e1, e2, e3,
                       [(-w_len * .46, .062, .09), (w_len * .46, .034, .05)], chamfer_ratio=.10, level=1)

        # 4. Articulated OUTER Guided Missile Launcher (MissileMount [rx] -> MissileRack [y])
        rx, ry, rz = s * 1.66, .18, .85
        airframe.box(DARK, (rx, ry, .94), (.36, .46, .10), .02, level=1)

        # Pitch gimbal tilts outer missile pods DOWN (+10 deg) for ground strikes & UP (-4 deg) for air!
        mount = m.part('MissileMount' + label, airframe, (rx, ry, rz))
        mount.motion('fire_ground', 'rx', [(0, 0), (.12, 10), (.82, 10), (1, 0)])
        mount.motion('fire_air', 'rx', [(0, 0), (.12, -4), (.82, -4), (1, 0)])
        mount.motion('fire_missiles', 'rx', [(0, 0), (.12, 6), (.82, 6), (1, 0)])
        fold_anim(mount, 'rx', 6)

        # Recoiling Outer Wing Missile Rack carrying twin guided missiles
        rack = m.part('MissileRack' + label, mount, (rx, ry, rz))
        rack.box(STEEL, (rx, ry, .88), (.36, .56, .065), .015, level=1)

        for d_off in (-.115, .115):
            mx = rx + d_off
            rack.rod(BONE, (mx, ry + .26, .80), (mx, ry - .26, .80), .056, 10, .056)
            rack.rod(TEAM, (mx, ry - .04, .80), (mx, ry - .13, .80), .060, 10, .060, level=1)
            rack.rod(SILVER, (mx, ry - .26, .80), (mx, ry - .46, .80), .054, 10, .012)
            rack.rod(LAMP, (mx, ry - .24, .80), (mx, ry - .28, .80), .057, 10, .056, level=0)
            rack.rod(DARK, (mx, ry + .26, .80), (mx, ry + .34, .80), .048, 8, .038, level=1)
            rack.rod(LAMP, (mx, ry + .33, .80), (mx, ry + .36, .80), .028, 6, .020, level=0)
            # Cruciform rear stabilizer fins
            rack.box(DARK, (mx, ry + .20, .80), (.155, .14, .018), level=1)
            rack.box(DARK, (mx, ry + .20, .80), (.018, .14, .155), level=1)

        # Hidden-at-rest Ignition Exhaust Flash tucked inside missile rear (pops out +0.26m on fire!)
        flash = m.part('MissileFlash' + label, rack, (rx, ry + .16, .80))
        for d_off in (-.115, .115):
            mx = rx + d_off
            flash.rod(LAMP, (mx, ry + .06, .80), (mx, ry + .26, .80), .038, 8, .014)
            flash.rod(ACCENT, (mx, ry + .04, .80), (mx, ry + .30, .80), .046, 8, .012, level=0)

        # Exact muzzle nodes for the 2 OUTER missile launchers!
        m.part('OuterMissileMuzzle' + label, rack, (rx, ry - .50, .80))

        # Staggered launch recoil & exhaust flare in fire_ground, fire_air & fire_missiles;
        # stays 100% STILL in fire_blasters (inner guns only)!
        if delay > 0:
            r_keys = [(0, 0), (delay, 0), (delay + .09, .18), (delay + .28, .09), (.84, .01), (1, 0)]
            f_keys = [(0, 0), (delay, 0), (delay + .06, .28), (delay + .22, .20), (delay + .34, 0), (1, 0)]
        else:
            r_keys = [(0, 0), (.09, .18), (.28, .09), (.68, .01), (1, 0)]
            f_keys = [(0, 0), (.06, .28), (.22, .20), (.34, 0), (1, 0)]

        for clip in ('fire_ground', 'fire_air', 'fire_missiles'):
            rack.motion(clip, 'y', r_keys)
            flash.motion(clip, 'y', f_keys)

    # Center fallback air muzzle
    m.part('AirMuzzle', airframe, (0.0, -.32, .80))


# ---------------------------------------------------------------------------
# 3. 2 INNER Chin-Mounted Plasma Blaster Cannons (Weapons 1 & 2)
# ---------------------------------------------------------------------------

def build_inner_plasma_cannons(m, airframe):
    """Build 2 articulated INNER under-nose Plasma Blaster Cannons (Ground & Air!)."""
    pivot = (0.0, -1.16, .74)
    chin = m.part('ChinPitch', airframe, pivot)

    chin.box(DARK, (0.0, -1.12, .77), (.52, .38, .16), .04)

    # Rapid alternating 4-round plasma blaster recoil curves!
    keys_r = [(0, 0), (.07, .12), (.20, .01), (.50, 0), (.57, .12), (.72, .01), (1, 0)]
    keys_l = [(0, 0), (.25, 0), (.32, .12), (.46, .01), (.75, 0), (.82, .12), (.96, .01), (1, 0)]

    for s, label, keys in ((-1, 'R', keys_r), (1, 'L', keys_l)):
        bx = s * .21
        by = -1.18
        bz = .73

        # Heavy armored blaster receiver pod under chin
        chin.box(DARK, (bx, by, bz), (.18, .44, .17), .035)
        chin.box(TEAM, (bx + s * .06, by + .04, bz), (.08, .28, .11), .015, level=1)
        chin.box(STEEL, (bx, by - .04, bz + .07), (.13, .34, .04), .01, level=1)

        # Recoiling Inner Plasma Blaster Barrel Assembly
        slide = m.part('CannonSlide' + label, chin, (bx, by, bz))
        slide.rod(DARK, (bx, by - .18, bz), (bx, by - .52, bz), .054, 10, .048)
        for k in range(3):
            slide.rod(STEEL, (bx, by - .25 - k * .085, bz), (bx, by - .29 - k * .085, bz),
                      .060, 8, .060, level=0)
        slide.rod(STEEL, (bx, by - .50, bz), (bx, by - .82, bz), .040, 8, .036)
        slide.rod(DARK, (bx, by - .76, bz), (bx, by - .92, bz), .052, 8, .046)
        slide.rod(LAMP, (bx, by - .88, bz), (bx, by - .94, bz), .034, 8, .026)
        slide.rod(ACCENT, (bx, by - .90, bz), (bx, by - .96, bz), .042, 8, .022, level=0)

        # Exact muzzle nodes for the 2 INNER plasma blaster cannons!
        m.part('InnerGunMuzzle' + label, slide, (bx, by - 1.02, bz))

        # Fires rapidly in fire_ground, fire_air & fire_blasters; stays STILL in fire_missiles!
        for clip in ('fire_ground', 'fire_air', 'fire_blasters'):
            slide.motion(clip, 'y', keys)

    # Center fallback ground muzzle between twin inner blasters
    m.part('GroundMuzzle', chin, (0.0, -2.20, .73))

    # Pitch downward (+12 deg) for ground strafing, upward (-4 deg) for air intercept!
    chin.motion('fire_ground', 'rx', [(0, 0), (.12, 12), (.82, 12), (1, 0)])
    chin.motion('fire_air', 'rx', [(0, 0), (.12, -4), (.82, -4), (1, 0)])
    chin.motion('fire_blasters', 'rx', [(0, 0), (.12, 10), (.82, 10), (1, 0)])
    fold_anim(chin, 'rx', 8)
    return chin


# ---------------------------------------------------------------------------
# 4. Main Aerodynamic Strike Fuselage, V-Tails & Cyan Vector Exhausts
# ---------------------------------------------------------------------------

def build_vtol_strike(lod):
    m = Model('VTOLStrike', 4, lod)

    airframe = m.part('Airframe', m.root, (0.0, 0.0, 1.04))

    # 1. Sleek Tapered Ceramic-White Main Fuselage
    airframe.shell(BONE, [
        (-1.66, 0.0, .86, .28, .22),
        (-1.14, 0.0, .96, .58, .38),
        (-.40,  0.0, 1.06, .88, .54),
        (.56,   0.0, 1.08, .86, .52),
        (1.26,  0.0, 1.12, .68, .42),
        (1.64,  0.0, 1.14, .48, .30),
    ], cut=.20)
    airframe.box(DARK, (0.0, -.06, .80), (.62, 2.24, .16), .06)

    # Pointed Armored Nose Sensor Block with Glowing Square Cyan Eye
    slab(airframe, DARK, (0.0, -1.62, .85), (.30, .24, .22), rot=(14, 0, 0), chamfer=.05)
    slab(airframe, LAMP, (0.0, -1.73, .84), (.15, .045, .13), rot=(14, 0, 0), chamfer=.015)
    slab(airframe, ACCENT, (0.0, -1.75, .84), (.18, .03, .15), rot=(14, 0, 0), level=0)

    # 2. Multi-Pane Stepped Armored Cockpit Canopy
    slab(airframe, INK, (0.0, -.98, 1.18), (.46, .98, .26), rot=(22, 0, 0),
         chamfer=.08, taper=(.72, .88))
    slab(airframe, ACCENT, (0.0, -.98, 1.21), (.40, .88, .18), rot=(22, 0, 0),
         chamfer=.06, taper=(.74, .88), level=1)
    slab(airframe, BONE, (0.0, -1.16, 1.16), (.48, .07, .24), rot=(22, 0, 0), level=1)
    slab(airframe, BONE, (0.0, -.82, 1.28), (.46, .08, .22), rot=(22, 0, 0), level=1)
    slab(airframe, BONE, (0.0, -.98, 1.26), (.06, .92, .12), rot=(22, 0, 0), level=0)

    # Dorsal Spine Ridge & Tactical Stripes
    slab(airframe, BONE, (0.0, .26, 1.32), (.54, 1.56, .18), chamfer=.08, taper=(.86, .92))
    slab(airframe, TEAM, (0.0, -.46, 1.35), (.34, .26, .08), rot=(8, 0, 0), chamfer=.03)
    for s in (-1, 1):
        slab(airframe, TEAM, (s * .38, -.88, 1.02), (.05, .36, .24), rot=(28, 0, -s * 14), level=1)
        airframe.box(DARK, (s * .22, -.22, 1.35), (.16, .34, .14), .03, level=1)
        airframe.box(BONE, (s * .22, .38, 1.34), (.18, .92, .12), .03, level=1)

    # 3. Angular Side Fuselage Air Intakes
    for s in (-1, 1):
        ix = s * .56
        slab(airframe, BONE, (ix, -.36, .96), (.34, .92, .36), rot=(0, 0, s * 8), chamfer=.06)
        slab(airframe, TEAM, (ix + s * .02, -.34, 1.12), (.26, .74, .06), rot=(0, 0, s * 8), level=1)
        airframe.box(DARK, (ix, -.80, .94), (.28, .12, .30), .04)
        airframe.box(INK, (ix, -.84, .94), (.20, .06, .22), .02)

    # 4. Twin Outward-Canted V-Tail Vertical Fins & Horizontal Tailplanes
    for s in (-1, 1):
        v_root = Vector((s * .36, 1.18, 1.24))
        v_tip = Vector((s * .68, 1.66, 2.04))
        e1, e2, e3 = ortho_basis(v_tip - v_root, Vector((0, -1, 0)))
        v_len = (v_tip - v_root).length
        oriented_prism(airframe, BONE, (v_root + v_tip) * .5, e1, e2, e3,
                       [(-v_len * .50, .085, .64), (v_len * .16, .065, .44), (v_len * .50, .035, .24)],
                       chamfer_ratio=.16)
        oriented_prism(airframe, TEAM, (v_root + v_tip) * .5 + e2 * .18, e1, e2, e3,
                       [(-v_len * .46, .092, .14), (v_len * .46, .042, .08)],
                       chamfer_ratio=.12, level=1)
        oriented_prism(airframe, TEAM, v_tip - e3 * .06, e1, e2, e3,
                       [(-.08, .048, .28), (.07, .038, .24)], chamfer_ratio=.10, level=1)

        airfoil_wing(
            airframe, (s * .38, 1.26, 1.14), (s * 1.12, 1.56, 1.12),
            root_chord=.46, tip_chord=.20, thickness=.065,
            side=s, main_mat=BONE, trim_mat=DARK, glow=False, level=2)

    # 5. Twin Rear Main Cyan Vector Exhaust Nozzles & Pulsing Plasma Jet Plumes
    for s, label in ((-1, 'R'), (1, 'L')):
        ex = s * .24
        airframe.rod(DARK, (ex, 1.38, 1.12), (ex, 1.74, 1.12), .165, 12, .135)
        airframe.rod(STEEL, (ex, 1.46, 1.12), (ex, 1.72, 1.12), .175, 12, .148, level=1)
        airframe.rod(LAMP, (ex, 1.68, 1.12), (ex, 1.77, 1.12), .105, 10, .088)
        m.part('Exhaust' + label, airframe, (ex, 1.80, 1.12))

    plumes = m.part('VectorPlumes', airframe, (0.0, 1.74, 1.12))
    for s in (-1, 1):
        ex = s * .24
        plumes.rod(LAMP, (ex, 1.66, 1.12), (ex, 1.98, 1.12), .085, 8, .022)
        plumes.rod(ACCENT, (ex, 1.64, 1.12), (ex, 2.24, 1.12), .112, 10, .018)
    waves(plumes, 'idle_loop', 'y', .04, cycles=2)
    plumes.motion('move_loop', 'y', [
        (0.00, .20), (.25, .32), (.50, .22), (.75, .34), (1.00, .20),
    ])
    for clip in ('fire_ground', 'fire_air', 'fire_blasters', 'fire_missiles'):
        plumes.motion(clip, 'y', [(0, .10), (.5, .22), (1, .10)])

    # 6. Mount VTOL Thrusters, 2 OUTER Missile Launchers & 2 INNER Plasma Cannons
    build_vtol_nacelle(m, airframe, -1, 'R')
    build_vtol_nacelle(m, airframe, 1, 'L')
    build_vector_wings_and_outer_missiles(m, airframe)
    build_inner_plasma_cannons(m, airframe)

    # 7. Aerodynamic VTOL Hover, Flight & 4-Weapon Combat Pitch Animations
    waves(airframe, 'idle_loop', 'z', .065)
    waves(airframe, 'idle_loop', 'ry', 2.4)

    waves(airframe, 'move_loop', 'z', .045, cycles=2)
    airframe.motion('move_loop', 'rx', [(0, 6.5), (.5, 8.0), (1, 6.5)])

    airframe.motion('fire_ground', 'rx', [(0, 0), (.12, 7.0), (.82, 5.5), (1, 0)])
    airframe.motion('fire_air', 'rx', [(0, 0), (.12, -4.5), (.82, -3.5), (1, 0)])
    airframe.motion('fire_blasters', 'rx', [(0, 0), (.14, 3.5), (.82, 3.0), (1, 0)])
    airframe.motion('fire_missiles', 'rx', [(0, 0), (.14, -2.5), (.60, -1.5), (1, 0)])

    fold_anim(airframe, 'z', -.18)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='vtol_strike',
        build_fn=build_vtol_strike,
        theme=VTOL_THEME,
        accent_cfg=VTOL_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=2.1,
        cam_views=[('hero', (.64, -1, .48)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )