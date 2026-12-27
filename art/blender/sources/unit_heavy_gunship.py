"""Standalone factory unit: Heavy Gunship (UNIT_FLIGHT_05 - Heavy 6-Weapon Rapid-Fire VTOL).
Strictly aligned to 'Tàu bay hạng nặng 3d.png' & 'Tàu bay hạng nặng.png'.
Produced exclusively by the Air Factory ('air_factory').
6-Weapon Armament Layout:
  - Weapons 1 & 2 (INNER) : Twin 6-barrel chin Plasma Gatlings (InnerGunMuzzleR/L)
  - Weapons 3 & 4 (MID)   : Twin 12-tube (2x6) fuselage cheek rocket pods (MidPodMuzzleR/L)
  - Weapon  5     (OUTER) : 1x 15-tube (5x3) rapid rocket pod on right wing (OuterPodMuzzle)
  - Weapon  6     (OUTER) : 4x LARGE heavy guided missiles on left wing (HeavyMissileMuzzle1..4)
Mobility & Death Mechanic:
  - Very slow, lumbering armored flying fortress.
  - All weapon banks are rapid-fire / rapid-ripple.
  - Includes 'death_crash' clip & 'CoreBlastOrigin' for meltdown explosion damaging BOTH enemies & allies.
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

# Heavy Gunship Fortress palette: thick ceramic white, cobalt blue, gunmetal & cyan plasma
GUNSHIP_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .55, .64),
    'bone': (.84, .88, .92),
    'team': (.05, .28, .82),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for wingtip plumes, gatlings, flashes & glass
GUNSHIP_PLASMA = {
    'name': 'BS_GunshipPlasma',
    'color': (.16, .95, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .54,
    'emission': 3.5,
}
REF_IMAGE = 'Tàu bay hạng nặng 3d.png'

# Extra clips for independent weapon-bank firing + heavy crash meltdown!
EXTRA_CLIPS = {
    'fire_inner': (236, 16),          # 2 inner 6-barrel gatlings only
    'fire_mid_pods': (260, 18),       # 2 mid 12-tube pods + 1 outer 15-tube pod
    'fire_heavy_missiles': (286, 24), # 4 outer large guided missiles ripple launch
    'death_crash': (318, 36),         # Fatal tumble before friendly-fire reactor blast
}


# ---------------------------------------------------------------------------
# 1. Massive Wingtip Cylindrical VTOL Ducted Thruster Pods
# ---------------------------------------------------------------------------

def build_wingtip_vtol_pod(m, airframe, side, label):
    """Build bulky cylindrical wingtip VTOL engine pod with spinning fan & downward plume."""
    s = side  # -1 = Right (-X), +1 = Left (+X)
    px, py, pz = s * 2.22, -.02, 1.48

    pod = m.part('TiltPod' + label, airframe, (px, py, pz))

    # Heavy cylindrical ceramic-white & steel armored VTOL engine barrel
    pod.rod(DARK, (px, py, pz - .44), (px, py, pz + .38), .39, 16, .39)
    pod.rod(BONE, (px, py, pz - .26), (px, py, pz + .34), .42, 12, .42)
    pod.box(TEAM, (px + s * .34, py, pz - .06), (.16, .34, .46), .04, level=1)
    pod.rod(TEAM, (px, py, pz - .38), (px, py, pz - .26), .41, 14, .38)
    pod.rod(STEEL, (px, py, pz - .48), (px, py, pz - .36), .36, 14, .29)
    pod.rod(INK, (px, py, pz - .50), (px, py, pz - .42), .26, 12, .24)
    pod.rod(LAMP, (px, py, pz - .51), (px, py, pz - .45), .23, 12, .20)
    for dx_v in (-.06, .06):
        pod.box(DARK, (px + dx_v, py - .425, pz + .12), (.035, .025, .14), level=0)

    # Top Recessed Circular Turbine Duct Ring & Glowing Cyan Halo
    pod.rod(BONE, (px, py, pz + .32), (px, py, pz + .44), .41, 16, .37)
    pod.rod(DARK, (px, py, pz + .34), (px, py, pz + .45), .33, 16, .32)
    pod.rod(LAMP, (px, py, pz + .35), (px, py, pz + .42), .305, 16, .295)
    pod.rod(ACCENT, (px, py, pz + .33), (px, py, pz + .46), .285, 14, .275, level=0)

    # Spinning 8-Blade Ducted VTOL Rotor inside Top Shroud
    fan = m.part('VTOLFan' + label, pod, (px, py, pz + .38))
    fan.rod(STEEL, (px, py, pz + .31), (px, py, pz + .43), .10, 10, .072)
    fan.rod(LAMP, (px, py, pz + .41), (px, py, pz + .45), .058, 8, .038, level=0)
    for k in range(8):
        ang = k * (2 * pi / 8)
        tx = px + .28 * cos(ang)
        ty = py + .28 * sin(ang)
        fan.rod(BONE if k % 2 == 0 else SILVER,
                (px, py, pz + .38), (tx, ty, pz + .38), .028, 4, .022, level=1)

    # Pulsing Downward Cyan Plasma VTOL Lift Plume
    plume = m.part('VTOLPlume' + label, pod, (px, py, pz - .48))
    plume.rod(LAMP, (px, py, pz - .48), (px, py, pz - .78), .16, 10, .04)
    plume.rod(ACCENT, (px, py, pz - .48), (px, py, pz - 1.02), .22, 12, .03)
    m.part('Exhaust' + label, pod, (px, py, pz - .54))

    # Continuous turbine spin across all normal/combat clips (stalls in death_crash!)
    direction = 1 if s > 0 else -1
    for clip in ('idle_loop', 'move_loop', 'deploy', 'fold',
                 'fire_ground', 'fire_air', 'fire_inner', 'fire_mid_pods', 'fire_heavy_missiles'):
        fan.motion(clip, 'rz', [(k / 24, 360.0 * 4 * direction * k / 24) for k in range(25)])
    fan.motion('death_crash', 'rz', [(0, 0), (.35, 360 * direction), (.72, 480 * direction), (1, 510 * direction)])

    waves(plume, 'idle_loop', 'z', .045, cycles=2)
    waves(plume, 'move_loop', 'z', .060, cycles=2)
    plume.motion('death_crash', 'z', [(0, 0), (.20, .38), (.35, .06), (.55, .44), (.75, .20), (1, .48)])

    # Heavy sluggish nacelle tilt (+11 deg gentle forward thrust -> very slow movement!)
    waves(pod, 'idle_loop', 'rx', 1.4)
    pod.motion('move_loop', 'rx', [(0, 11), (.5, 13), (1, 11)])
    for clip, tilt in (('fire_ground', 6), ('fire_air', 8), ('fire_inner', 5),
                       ('fire_mid_pods', 5), ('fire_heavy_missiles', -3)):
        pod.motion(clip, 'rx', [(0, 0), (.18, tilt), (.82, tilt * .85), (1, 0)])
    pod.motion('death_crash', 'rx', [(0, 0), (.40, s * 24), (1, s * 36)])
    fold_anim(pod, 'rx', -8)
    return pod


# ---------------------------------------------------------------------------
# 2. WEAPONS 1 & 2 (INNER): Twin 6-Barrel Rotary Plasma Gatling Miniguns
# ---------------------------------------------------------------------------

def build_inner_rotary_gatlings(m, airframe):
    """Build 2 INNER spinning 6-barrel plasma miniguns under chin."""
    pivot = (0.0, -1.24, .76)
    chin = m.part('ChinPitch', airframe, pivot)
    chin.box(DARK, (0.0, -1.16, .80), (.84, .44, .22), .05)

    for s, label in ((-1, 'R'), (1, 'L')):
        bx = s * .35
        by = -1.24
        bz = .75

        # Bulky Armored Rotary Minigun Receiver & Top Carry Rail
        chin.box(DARK, (bx, by, bz), (.26, .54, .26), .05)
        chin.box(STEEL, (bx, by + .04, bz + .14), (.16, .42, .08), .02, level=1)
        chin.box(TEAM, (bx + s * .11, by + .04, bz), (.06, .34, .14), .015, level=1)
        chin.box(LAMP, (bx, by - .12, bz + .135), (.085, .10, .025), level=0)

        # High-Speed Spinning 6-Barrel Plasma Gatling Cluster
        spin = m.part('GatlingSpin' + label, chin, (bx, by - .26, bz))
        spin.rod(DARK, (bx, by - .24, bz), (bx, by - 1.02, bz), .044, 8, .040)
        spin.rod(ACCENT, (bx, by - .32, bz), (bx, by - .92, bz), .088, 12, .088, level=0)
        spin.rod(DARK, (bx, by - .26, bz), (bx, by - .38, bz), .106, 12, .106)
        spin.rod(DARK, (bx, by - .88, bz), (bx, by - 1.04, bz), .102, 12, .098)
        spin.rod(STEEL, (bx, by - .62, bz), (bx, by - .69, bz), .098, 12, .098, level=1)

        for k in range(6):
            ang = k * (2 * pi / 6)
            gx = bx + .064 * cos(ang)
            gz = bz + .064 * sin(ang)
            spin.rod(LAMP if k % 2 == 0 else STEEL,
                     (gx, by - .30, gz), (gx, by - .92, gz), .022, 6, .022)
            spin.rod(DARK, (gx, by - .90, gz), (gx, by - 1.07, gz), .025, 6, .023, level=1)
            spin.rod(LAMP, (gx, by - 1.05, gz), (gx, by - 1.08, gz), .014, 5, .012, level=0)

        # Exact muzzle nodes for Weapons 1 & 2 (INNER Gatlings)
        m.part('InnerGunMuzzle' + label, chin, (bx, by - 1.14, bz))

        # Blistering rapid-fire rotation (6 turns/burst) in fire_ground, fire_air & fire_inner!
        direction = 1 if s > 0 else -1
        for clip in ('fire_ground', 'fire_air', 'fire_inner'):
            spin.motion(clip, 'ry', [(k / 24, 360.0 * 6 * direction * k / 24) for k in range(25)])
        spin.motion('deploy', 'ry', [(0, 0), (1, 180 * direction)])

    m.part('GroundMuzzle', chin, (0.0, -2.38, .75))

    chin.motion('fire_ground', 'rx', [(0, 0), (.10, 12), (.86, 12), (1, 0)])
    chin.motion('fire_air', 'rx', [(0, 0), (.10, -6), (.86, -6), (1, 0)])
    chin.motion('fire_inner', 'rx', [(0, 0), (.10, 10), (.86, 10), (1, 0)])
    fold_anim(chin, 'rx', 10)
    return chin


# ---------------------------------------------------------------------------
# 3. WEAPONS 3, 4, 5 & 6: 2 Mid Rocket Boxes + 1 Outer Rocket Box + 4 Heavy Missiles
# ---------------------------------------------------------------------------

def build_wings_and_four_missile_banks(m, airframe):
    """Build thick wings + 2 MID 12-tube pods + 1 OUTER 15-tube pod + 4 LARGE outer missiles."""
    # --- High-Mounted Heavy Lift Wings ---
    for s in (-1, 1):
        airfoil_wing(
            airframe, (s * .60, -.04, 1.56), (s * 1.98, .06, 1.52),
            root_chord=1.08, tip_chord=.68, thickness=.18,
            side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)
        slab(airframe, TEAM, (s * 1.28, -.44, 1.54), (1.20, .16, .12),
             rot=(0, s * 2, s * 6), chamfer=.03, level=1)
        slab(airframe, LAMP, (s * 1.18, -.51, 1.54), (.26, .04, .055),
             rot=(0, s * 2, s * 6), level=0)
        airframe.rod(DARK, (s * 1.76, -.02, 1.48), (s * 2.06, -.02, 1.48), .16, 10, .15)
        airframe.rod(STEEL, (s * 1.86, -.02, 1.48), (s * 2.02, -.02, 1.48), .18, 10, .18, level=1)

    # Rapid 4-pulse ripple curves for the 3 multi-tube rapid rocket boxes
    ripple_a = [(0, 0), (.07, .12), (.19, .02), (.33, .12), (.47, .02), (.63, .12), (.82, .02), (1, 0)]
    ripple_b = [(0, 0), (.15, 0), (.23, .12), (.37, .02), (.51, .12), (.67, .02), (.83, .12), (1, 0)]
    mflash_a = [(0, 0), (.06, -.36), (.16, 0), (.32, -.36), (.44, 0), (.62, -.36), (.76, 0), (1, 0)]
    mflash_b = [(0, 0), (.14, 0), (.22, -.36), (.34, 0), (.50, -.36), (.64, 0), (.82, -.36), (1, 0)]
    bflash_a = [(0, 0), (.06, .28), (.16, 0), (.32, .28), (.44, 0), (.62, .28), (.76, 0), (1, 0)]

    # --- A. WEAPONS 3 & 4 (MID): 2 Hộp Tên Lửa 12 Ống (2x6) Hai Bên Sườn Thân ---
    for s, label, r_keys, f_keys in ((-1, 'R', ripple_a, mflash_a), (1, 'L', ripple_b, mflash_b)):
        cx, cy, cz = s * .78, -.58, 1.06
        airframe.box(BONE, (cx, cy + .06, cz), (.30, .72, .62), .06)
        airframe.box(TEAM, (cx + s * .02, cy - .26, cz), (.32, .12, .64), .04, level=1)

        pod = m.part('MidPod' + label, airframe, (cx, cy, cz))
        pod.box(DARK, (cx, cy - .26, cz), (.28, .18, .56), .03)
        pod.box(INK, (cx, cy - .35, cz), (.23, .05, .50), .015)
        # 2 cols x 6 rows = 12 recessed rapid-fire rocket tubes per cheek box!
        for dx_r in (-.052, .052):
            for k in range(6):
                dz_r = -.20 + k * .080
                pod.rod(STEEL, (cx + dx_r, cy - .34, cz + dz_r), (cx + dx_r, cy - .39, cz + dz_r),
                        .025, 6, .023, level=1)
                pod.rod(SILVER, (cx + dx_r, cy - .38, cz + dz_r), (cx + dx_r, cy - .42, cz + dz_r),
                        .019, 6, .010, level=0)

        # Hidden-at-rest Front Muzzle Flash inside cheek housing (pops out -0.36m in front on fire!)
        m_fl = m.part('MidFlash' + label, pod, (cx, cy + .04, cz))
        m_fl.rod(LAMP, (cx, cy + .10, cz), (cx, cy - .08, cz), .09, 8, .03)
        m_fl.rod(ACCENT, (cx, cy + .12, cz), (cx, cy - .14, cz), .12, 8, .02, level=0)

        m.part('MidPodMuzzle' + label, pod, (cx, cy - .46, cz))
        for clip in ('fire_ground', 'fire_air', 'fire_mid_pods'):
            pod.motion(clip, 'y', r_keys)
            m_fl.motion(clip, 'y', f_keys)

    # --- B. WEAPON 5 (OUTER RIGHT, -X): 1 Hộp Tên Lửa 15 Ống (5x3) Dưới Cánh Phải ---
    rx, ry, rz = -1.44, -.06, 1.16
    airframe.box(DARK, (rx, ry, 1.38), (.28, .56, .24), .03, level=1)
    r_mount = m.part('OuterPodMountR', airframe, (rx, ry, rz))
    r_pod = m.part('OuterPodR', r_mount, (rx, ry, rz))

    r_pod.box(DARK, (rx, ry + .04, rz), (.56, .76, .38), .05)
    r_pod.box(BONE, (rx, ry + .06, rz + .15), (.52, .66, .10), .03, level=1)
    r_pod.box(TEAM, (rx, ry + .06, rz - .15), (.52, .62, .08), .02, level=1)
    r_pod.box(STEEL, (rx, ry - .32, rz), (.58, .10, .40), .04)
    r_pod.box(INK, (rx, ry - .375, rz), (.50, .04, .32), .02)
    # 5 cols x 3 rows = 15 recessed rapid-fire rocket tubes!
    for col in range(5):
        dx_t = -.18 + col * .090
        for row in (-1, 0, 1):
            dz_t = row * .090
            r_pod.rod(STEEL, (rx + dx_t, ry - .36, rz + dz_t), (rx + dx_t, ry - .41, rz + dz_t),
                      .031, 6, .029, level=1)
            r_pod.rod(SILVER, (rx + dx_t, ry - .40, rz + dz_t), (rx + dx_t, ry - .44, rz + dz_t),
                      .023, 6, .010, level=0)

    # Rear backblast flash (hidden inside pod at rest, flares +0.28m on fire!)
    r_flash = m.part('OuterPodFlashR', r_pod, (rx, ry + .18, rz))
    r_flash.rod(LAMP, (rx, ry + .06, rz), (rx, ry + .32, rz), .14, 10, .05)
    r_flash.rod(ACCENT, (rx, ry + .04, rz), (rx, ry + .40, rz), .19, 10, .04, level=0)

    m.part('OuterPodMuzzle', r_pod, (rx, ry - .48, rz))
    r_mount.motion('fire_ground', 'rx', [(0, 0), (.12, 10), (.84, 10), (1, 0)])
    r_mount.motion('fire_air', 'rx', [(0, 0), (.12, -5), (.84, -5), (1, 0)])
    r_mount.motion('fire_mid_pods', 'rx', [(0, 0), (.12, 6), (.84, 6), (1, 0)])
    for clip in ('fire_ground', 'fire_air', 'fire_mid_pods'):
        r_pod.motion(clip, 'y', ripple_a)
        r_flash.motion(clip, 'y', bflash_a)

    # --- C. WEAPON 6 (OUTER LEFT, +X): 4 Quả Tên Lửa To Độc Lập Dưới Cánh Trái ---
    lx, ly, lz = 1.44, -.06, 1.14
    airframe.box(DARK, (lx, ly, 1.38), (.28, .56, .24), .03, level=1)
    l_mount = m.part('OuterRackMountL', airframe, (lx, ly, lz))
    l_rack = m.part('OuterRackL', l_mount, (lx, ly, lz))

    # Heavy Armored Quad-Pylon Missile Rack Spine & Twin Crossbars (Detail Breakdown bottom right!)
    l_rack.box(DARK, (lx, ly + .04, lz + .06), (.18, .74, .42), .035)
    l_rack.box(TEAM, (lx, ly + .04, lz + .20), (.22, .56, .10), .025, level=1)
    l_rack.box(STEEL, (lx, ly + .02, lz + .06), (.48, .48, .065), .015, level=1)
    l_rack.box(STEEL, (lx, ly + .02, lz - .18), (.48, .48, .065), .015, level=1)

    # 4 INDIVIDUAL LARGE HEAVY GUIDED MISSILES (each ~1.12m long, r=0.068m, with own muzzle & launch anim!)
    heavy_specs = [
        ('1', -.19,  .06, .04),   # Top-Inner
        ('2',  .19,  .06, .22),   # Top-Outer
        ('3', -.19, -.18, .40),   # Bottom-Inner
        ('4',  .19, -.18, .58),   # Bottom-Outer
    ]
    for idx, dx_m, dz_m, t0 in heavy_specs:
        mx, mz = lx + dx_m, lz + dz_m
        msl = m.part('HeavyMissile' + idx, l_rack, (mx, ly, mz))

        # Chunky large guided missile body (white fuselage, royal-blue collar, silver warhead cone & large fins!)
        msl.rod(BONE, (mx, ly + .42, mz), (mx, ly - .38, mz), .068, 12, .068)
        msl.rod(TEAM, (mx, ly - .08, mz), (mx, ly - .20, mz), .073, 12, .073, level=1)
        msl.rod(LAMP, (mx, ly - .36, mz), (mx, ly - .41, mz), .070, 12, .068, level=0)
        msl.rod(SILVER, (mx, ly - .38, mz), (mx, ly - .68, mz), .066, 12, .014)
        # Engine nozzle & exhaust ring at rear
        msl.rod(DARK, (mx, ly + .42, mz), (mx, ly + .52, mz), .058, 10, .044, level=1)
        msl.rod(LAMP, (mx, ly + .50, mz), (mx, ly + .54, mz), .036, 8, .026, level=0)
        # Prominent cruciform tail stabilizer fins + mid guidance strakes (Detail Breakdown!)
        msl.box(TEAM, (mx, ly + .32, mz), (.20, .20, .022), level=1)
        msl.box(TEAM, (mx, ly + .32, mz), (.022, .20, .20), level=1)
        msl.box(DARK, (mx, ly - .14, mz), (.16, .10, .016), level=0)
        msl.box(DARK, (mx, ly - .14, mz), (.016, .10, .16), level=0)

        # Individual muzzle node at each of the 4 heavy missile tips!
        m.part('HeavyMissileMuzzle' + idx, l_rack, (mx, ly - .72, mz))

        # Rapid sequential rail-launch kick off the pylon (1 -> 2 -> 3 -> 4) in fire_ground, fire_air & fire_heavy_missiles!
        t_peak = min(.86, t0 + .16)
        t_hold = min(.92, t_peak + .08)
        m_keys = [(0.0, 0.0), (t0, 0.0), (t_peak, -.54), (t_hold, -.54), (.97, -.04), (1.0, 0.0)]
        for clip in ('fire_ground', 'fire_air', 'fire_heavy_missiles'):
            msl.motion(clip, 'y', m_keys)

    # Rear Quad-Launch Ignition Flash (hidden inside rack spine at rest, pulses 4x in sync with HeavyMissile1..4!)
    l_flash = m.part('HeavyMissileFlashL', l_rack, (lx, ly + .24, lz - .06))
    for dx_m in (-.18, .18):
        l_flash.rod(LAMP, (lx + dx_m, ly + .10, lz - .06), (lx + dx_m, ly + .36, lz - .06), .062, 8, .020)
        l_flash.rod(ACCENT, (lx + dx_m, ly + .08, lz - .06), (lx + dx_m, ly + .46, lz - .06), .085, 8, .016, level=0)

    quad_flash = [
        (0.00, 0.0), (.04, .28), (.16, 0.0),
        (.22, .28), (.34, 0.0),
        (.40, .28), (.52, 0.0),
        (.58, .28), (.74, 0.0), (1.00, 0.0),
    ]
    l_mount.motion('fire_ground', 'rx', [(0, 0), (.12, 10), (.86, 10), (1, 0)])
    l_mount.motion('fire_air', 'rx', [(0, 0), (.12, -5), (.86, -5), (1, 0)])
    l_mount.motion('fire_heavy_missiles', 'rx', [(0, 0), (.10, 6), (.86, 6), (1, 0)])
    for clip in ('fire_ground', 'fire_air', 'fire_heavy_missiles'):
        l_flash.motion(clip, 'y', quad_flash)

    # Center fallback nodes
    m.part('OuterHeavyMuzzle', l_rack, (lx, ly - .72, lz - .06))
    m.part('AirMuzzle', airframe, (0.0, -.64, 1.14))


# ---------------------------------------------------------------------------
# 4. Main Bulky Armored Heavy Gunship Hull, Landing Skids & H-Tail
# ---------------------------------------------------------------------------

def build_heavy_gunship(lod):
    m = Model('HeavyGunship', 5, lod)

    # CrashRig handles drop + nose-dive in death_crash; Airframe handles hover, pitch & fatal roll
    crash_rig = m.part('CrashRig', m.root, (0.0, 0.0, 1.25))
    airframe = m.part('Airframe', crash_rig, (0.0, 0.0, 1.25))

    # 1. Bulky Armored Dropship-Gunship Main Fuselage
    airframe.shell(BONE, [
        (-1.60, 0.0, .94, .44, .30),
        (-1.20, 0.0, 1.06, .88, .58),
        (-.55,  0.0, 1.24, 1.24, .92),
        (.52,   0.0, 1.26, 1.22, .94),
        (1.06,  0.0, 1.38, .92, .74),
        (1.68,  0.0, 1.56, .66, .48),
        (2.14,  0.0, 1.66, .46, .34),
    ], cut=.18)
    airframe.box(DARK, (0.0, -.12, .80), (1.04, 1.88, .22), .07)
    airframe.box(BONE, (0.0, -.04, 1.72), (.92, 1.48, .22), .08)
    airframe.box(TEAM, (0.0, -.04, 1.80), (.68, 1.12, .09), .04, level=1)

    # Sloped Royal-Blue Armored Nose Bridge + Twin Cyan Headlights + Central Chin Optic
    slab(airframe, TEAM, (0.0, -1.46, 1.02), (.48, .44, .24), rot=(26, 0, 0), chamfer=.06)
    airframe.box(DARK, (0.0, -1.58, .86), (.34, .18, .20), .04)
    airframe.box(LAMP, (0.0, -1.675, .86), (.16, .04, .12), level=1)
    for s in (-1, 1):
        slab(airframe, BONE, (s * .34, -1.32, .98), (.26, .46, .24), rot=(18, 0, -s * 8), chamfer=.04)
        airframe.box(LAMP, (s * .34, -1.55, .96), (.13, .04, .085), level=0)
        slab(airframe, TEAM, (s * .48, -.96, 1.16), (.16, .68, .30), rot=(14, 0, -s * 8), chamfer=.04, level=1)

    # 2. Stepped Tandem Armored Multi-Pane Cockpit Canopy
    slab(airframe, INK, (0.0, -1.04, 1.38), (.58, .96, .38), rot=(32, 0, 0),
         chamfer=.09, taper=(.78, .88))
    slab(airframe, ACCENT, (0.0, -1.04, 1.41), (.52, .86, .28), rot=(32, 0, 0),
         chamfer=.07, taper=(.80, .88), level=1)
    slab(airframe, BONE, (0.0, -1.24, 1.32), (.60, .07, .34), rot=(32, 0, 0), level=1)
    slab(airframe, BONE, (0.0, -.86, 1.50), (.58, .08, .32), rot=(32, 0, 0), level=1)
    slab(airframe, BONE, (0.0, -1.04, 1.48), (.065, .88, .14), rot=(32, 0, 0), level=0)

    # 3. Twin Massive Shoulder Air Intakes, Dorsal Sensor Hump & Rear Vents
    for s in (-1, 1):
        airframe.box(BONE, (s * .58, -.28, 1.56), (.34, .64, .34), .06)
        airframe.box(DARK, (s * .58, -.58, 1.56), (.28, .12, .28), .04)
        airframe.box(INK, (s * .58, -.63, 1.56), (.22, .05, .22), .02)
        for k in range(4):
            airframe.box(STEEL, (s * .58, -.645, 1.48 + k * .052), (.20, .025, .020), level=0)
        for k in range(3):
            airframe.box(LAMP, (s * .50, 1.06 + k * .11, 1.44), (.03, .055, .14), level=0)
        airframe.box(DARK, (s * .46, 1.04, 1.02), (.28, .22, .42), .05, level=1)
        airframe.box(INK, (s * .46, 1.15, 1.02), (.20, .05, .32), .02, level=1)
        airframe.rod(LAMP, (s * .46, 1.14, 1.10), (s * .46, 1.18, 1.10), .055, 8, .048, level=0)
        airframe.rod(LAMP, (s * .46, 1.14, .94), (s * .46, 1.18, .94), .055, 8, .048, level=0)

    airframe.box(BONE, (0.0, .14, 1.88), (.52, .56, .16), .05, level=1)
    airframe.box(LAMP, (0.0, -.14, 1.86), (.24, .05, .06), level=0)
    airframe.box(TEAM, (0.0, 1.38, 1.78), (.34, .52, .12), .04, level=1)
    airframe.box(LAMP, (0.0, 1.14, 1.78), (.24, .06, .08), level=0)
    for s, idx in ((-1, '0'), (1, '1')):
        build_antenna(m, airframe, (s * .18, .44, 1.86), height=.46, label=idx,
                      beacon=False, sway_deg=5.0)

    # 4. Twin Heavy Landing Skids tucked underneath Lower Hull
    for s in (-1, 1):
        sx = s * .56
        airframe.box(BONE, (sx, -.02, .76), (.24, .94, .22), .05)
        airframe.box(LAMP, (sx, -.495, .74), (.12, .03, .08), level=0)
        airframe.rod(DARK, (sx, -.26, .68), (sx + s * .06, -.32, .50), .050, 8, .042, level=1)
        airframe.rod(DARK, (sx, .28, .68), (sx + s * .06, .34, .50), .050, 8, .042, level=1)
        airframe.box(DARK, (sx + s * .06, .02, .48), (.16, 1.04, .06), .02)
        airframe.box(STEEL, (sx + s * .06, -.46, .51), (.14, .18, .05), .015, level=1)

    # 5. Heavy Rear H-Tail Stabilizers
    for s in (-1, 1):
        airfoil_wing(
            airframe, (s * .26, 1.84, 1.66), (s * 1.18, 2.02, 1.66),
            root_chord=.54, tip_chord=.34, thickness=.085,
            side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)
        v_root = Vector((s * 1.16, 1.98, 1.50))
        v_tip = Vector((s * 1.24, 2.16, 2.38))
        e1, e2, e3 = ortho_basis(v_tip - v_root, Vector((0, -1, 0)))
        v_len = (v_tip - v_root).length
        oriented_prism(airframe, BONE, (v_root + v_tip) * .5, e1, e2, e3,
                       [(-v_len * .50, .09, .54), (v_len * .18, .07, .44), (v_len * .50, .045, .30)],
                       chamfer_ratio=.16)
        oriented_prism(airframe, TEAM, (v_root + v_tip) * .5 + e2 * .16, e1, e2, e3,
                       [(-v_len * .46, .098, .12), (v_len * .46, .052, .08)],
                       chamfer_ratio=.12, level=1)
        oriented_prism(airframe, TEAM, v_tip - e3 * .05, e1, e2, e3,
                       [(-.06, .058, .32), (.05, .048, .28)], chamfer_ratio=.10, level=1)

    # 6. Mount Wingtip VTOL Pods + ALL 6 WEAPONS!
    build_wingtip_vtol_pod(m, airframe, -1, 'R')
    build_wingtip_vtol_pod(m, airframe, 1, 'L')
    build_inner_rotary_gatlings(m, airframe)
    build_wings_and_four_missile_banks(m, airframe)

    # Godot Reference Marker for Friendly-Fire Meltdown Blast!
    m.part('CoreBlastOrigin', airframe, (0.0, -.05, 1.15))

    # 7. Slow Lumbering Motion, 6-Weapon Recoil & Dramatic Crash Meltdown!
    waves(airframe, 'idle_loop', 'z', .048)
    waves(airframe, 'idle_loop', 'ry', 1.4)

    waves(airframe, 'move_loop', 'z', .036, cycles=2)
    airframe.motion('move_loop', 'rx', [(0, 4.0), (.5, 5.0), (1, 4.0)])

    airframe.motion('fire_ground', 'rx', [(0, 0), (.10, 4.5), (.35, 3.6), (.65, 4.4), (.88, 3.4), (1, 0)])
    airframe.motion('fire_air', 'rx', [(0, 0), (.10, -4.0), (.45, -3.2), (.86, -3.8), (1, 0)])
    airframe.motion('fire_inner', 'rx', [(0, 0), (.12, 2.8), (.50, 2.2), (.86, 2.6), (1, 0)])
    airframe.motion('fire_mid_pods', 'rx', [(0, 0), (.12, 1.8), (.50, 1.2), (.86, 1.6), (1, 0)])
    airframe.motion('fire_heavy_missiles', 'rx', [(0, 0), (.10, -3.2), (.45, -2.4), (.82, -2.8), (1, 0)])

    fold_anim(airframe, 'z', -.20)

    crash_rig.motion('death_crash', 'z', [(0, 0), (.20, -.04), (.55, -.18), (.85, -.34), (1, -.44)])
    crash_rig.motion('death_crash', 'rx', [(0, 0), (.18, -6), (.48, 8), (.80, 19), (1, 24)])
    airframe.motion('death_crash', 'ry', [(0, 0), (.22, 8), (.55, -18), (.84, -32), (1, -36)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='heavy_gunship',
        build_fn=build_heavy_gunship,
        theme=GUNSHIP_THEME,
        accent_cfg=GUNSHIP_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=2.2,
        cam_views=[('hero', (.64, -1, .48)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )