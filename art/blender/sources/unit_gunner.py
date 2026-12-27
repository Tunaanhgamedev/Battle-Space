"""Standalone factory unit: Heavy Gunner (Unit 03 - Heavy Support Mech).
Strictly aligned to 'Heavy Gunner ... 3d.png'.
Heavy infantry scale (~2.38m tall) with bulky armor, over-and-under twin heavy autocannon,
curved ammo feed belt from backpack, twin 4-tube shoulder missile pods, and forearm buckler.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres.
"""
from pathlib import Path
from math import cos, sin, pi, sqrt, atan2, acos
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *

# Heavy Fire-Support palette: thick ceramic white, cobalt blue, gunmetal & cyan optics
GUNNER_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .110),
    'steel': (.18, .23, .30),
    'silver': (.46, .53, .61),
    'bone': (.84, .88, .92),
    'team': (.03, .24, .82),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: industrial amber-orange hazard stripes & shoulder missile warheads
HAZARD_ACCENT = {
    'name': 'BS_Hazard',
    'color': (.96, .52, .08),
    'metal': .26,
    'rough': .30,
    'alpha': 1.0,
    'emission': .65,
}
REF_IMAGE = 'Heavy Gunner — Xạ Thủ Hạng Nặng Heavy Support Mech — hỗ trợ hỏa lực hạng nặng với súng máy 2 nòng và 2 bệ tên lửa vai 3d.png'


# ---------------------------------------------------------------------------
# Heavy Juggernaut Infantry IK Legs (~2.38m overall height)
# ---------------------------------------------------------------------------

def build_gunner_leg(m, parent, side, label, phase):
    """Chunky heavy support infantry leg with wide grounded boots & amber ankle stripes."""
    s = side  # -1 = Right leg, +1 = Left leg
    hip = (s * .25, 0.0, 1.14)
    knee = (s * .28, -.10, .64)
    foot = (s * .31, .01, .14)
    x, y, z = hip
    i, j, k = knee
    a, b, c = foot

    thigh = m.part('Thigh' + label, parent, hip)
    shin = m.part('Shin' + label, thigh, knee)
    sole = m.part('Foot' + label, shin, foot)

    # 1. Thick Armored Thigh
    thigh.rod(DARK, hip, knee, .094, 8, .084)
    mx, my, mz = (x + i) * .5, (y + j) * .5, (z + k) * .5
    slab(thigh, BONE, (mx, my - .02, mz + .02), (.215, .24, .40), rot=(-10, -s * 4, 0),
         chamfer=.042, taper=(.88, .92))
    slab(thigh, BONE, (mx + s * .085, my + .01, mz + .03), (.09, .20, .33), rot=(-10, -s * 8, 0),
         chamfer=.020, level=1)
    slab(thigh, DARK, (mx, my + .095, mz - .02), (.14, .09, .29), rot=(-10, 0, 0),
         chamfer=.018, level=1)
    thigh.hub(x + s * .105, y, z, .095, s, 1)

    # 2. Bulky Royal-Blue Knee Block & Wide Flared Shin Greave (Front / Side / Back Views)
    shin.rod(INK, knee, foot, .086, 8, .074)
    shin.hub(i + s * .11, j, k, .10, s)
    shin.hub(i - s * .10, j, k, .082, -s, 1)
    slab(shin, TEAM, (i, j - .12, k + .03), (.175, .11, .21), rot=(15, 0, 0),
         chamfer=.034, taper=(.82, .88))
    slab(shin, BONE, (i, j - .08, k - .08), (.18, .11, .12), rot=(-10, 0, 0),
         chamfer=.024, level=1)

    sx, sy, sz = (i + a) * .5, (j + b) * .5, (k + c) * .5
    slab(shin, BONE, (sx, sy - .015, sz + .01), (.24, .27, .43), rot=(10, -s * 3, 0),
         chamfer=.048, taper=(.88, .92))
    slab(shin, BONE, (sx + s * .095, sy + .015, sz - .02), (.105, .24, .38), rot=(10, -s * 6, 0),
         chamfer=.024, level=1)
    # Amber-orange horizontal hazard stripe near lower front shin (matches Front & Side Views!)
    slab(shin, ACCENT, (a, b - .138, c + .125), (.145, .032, .036), rot=(14, 0, 0), level=1)
    slab(shin, DARK, (sx, sy + .13, sz + .03), (.15, .11, .29), rot=(12, 0, 0),
         chamfer=.024, level=1)

    # 3. Extra-Wide Grounded Heavy Foot (sits flush at z = 0.000)
    sole.box(INK, (a, b - .03, .040), (.28, .44, .080), .045)
    slab(sole, DARK, (a, b - .095, .095), (.235, .30, .10), rot=(12, 0, 0),
         chamfer=.040, taper=(.84, .88))
    slab(sole, STEEL, (a, b - .22, .068), (.195, .155, .078), rot=(22, 0, 0),
         chamfer=.028, taper=(.78, .84))
    slab(sole, DARK, (a, b + .14, .080), (.205, .155, .086), rot=(-16, 0, 0), chamfer=.028)
    sole.hub(a + s * .115, b + .01, c, .076, s, 1)

    # Heavy deliberate two-link IK stomp walk cycle
    d1 = sqrt((j - y) ** 2 + (k - z) ** 2)
    d2 = sqrt((b - j) ** 2 + (c - k) ** 2)
    t1, t2 = atan2(j - y, z - k), atan2(b - j, k - c)
    direction = 1 if t1 > t2 else -1
    keys = [[], [], []]
    for n in range(25):
        t = n / 24
        u = (t + phase) % 1
        dy = b - y + .110 * (4 * u - 1 if u < .5 else cos((u - .5) * 2 * pi))
        dz = z - c - (.068 * sin((u - .5) * 2 * pi) ** 2 if u > .5 else 0)
        dist = sqrt(dy * dy + dz * dz)

        def angle(length, other):
            return acos(max(-1.0, min(1.0, (length ** 2 + dist ** 2 - other ** 2) / (2 * dist * length))))

        q1 = atan2(dy, dz) + direction * angle(d1, d2) - t1
        q2 = atan2(dy, dz) - direction * angle(d2, d1) - t2
        for store, val in zip(keys, (q1, q2 - q1, -q2)):
            store.append((t, val * 180 / pi))
    for p, values in zip([thigh, shin, sole], keys):
        p.motion('move_loop', 'rx', values)


# ---------------------------------------------------------------------------
# Bulky Juggernaut Torso, Helmet, Twin Shoulder Missile Pods & Forearm Shield
# ---------------------------------------------------------------------------

def build_gunner_body(m):
    """Build bulky Heavy Gunner chassis, twin 4-tube shoulder pods & armored arms."""
    # 1. Heavy Pelvis & Compact Waist Armor
    hips = m.part('Pelvis', m.root, (0, 0, 1.14))
    hips.box(DARK, (0, 0, 1.15), (.50, .30, .19), .055)
    slab(hips, BONE, (0, -.155, 1.11), (.20, .10, .24), rot=(-10, 0, 0),
         chamfer=.035, taper=(.72, .86))
    slab(hips, TEAM, (0, -.180, 1.16), (.12, .05, .09), rot=(-10, 0, 0), chamfer=.015, level=1)
    slab(hips, BONE, (0, .155, 1.13), (.30, .10, .20), rot=(10, 0, 0), chamfer=.035)
    for s in (-1, 1):
        slab(hips, BONE, (s * .19, -.13, 1.12), (.16, .08, .19), rot=(-12, -s * 12, s * 12),
             chamfer=.025, level=1)
        slab(hips, BONE, (s * .30, .01, 1.14), (.11, .24, .21), rot=(0, -s * 14, 0), chamfer=.025)
    hips.shell(DARK, [(-.15, 0, 1.32, .30, .25), (0.0, 0, 1.33, .36, .27), (.15, 0, 1.32, .32, .24)])
    slab(hips, TEAM, (0, -.15, 1.34), (.30, .10, .11), rot=(-6, 0, 0), chamfer=.025)

    build_gunner_leg(m, hips, -1, 'R', 0.0)
    build_gunner_leg(m, hips, 1, 'L', 0.5)

    # 2. Massive Boxy Heavy Chest Armor with Twin Hazard-Stripe Patches (GroundYaw -> GroundPitch)
    yaw, pitch = m.gun(hips, 'Ground', (0, 0, 1.40))
    yaw.shell(DARK, [(-.22, 0, 1.58, .48, .38), (-.03, 0, 1.62, .72, .48),
                     (.22, 0, 1.61, .64, .44), (.28, 0, 1.60, .46, .34)])
    # Thick forward-projecting ceramic-white armored chest block (Front & Side Views!)
    slab(yaw, BONE, (0, -.21, 1.61), (.56, .24, .30), rot=(10, 0, 0),
         chamfer=.06, taper=(.90, .94))
    slab(yaw, TEAM, (0, -.20, 1.77), (.38, .15, .12), rot=(18, 0, 0), chamfer=.03)
    slab(yaw, DARK, (0, -.24, 1.47), (.36, .14, .11), rot=(-14, 0, 0), chamfer=.025)

    for s in (-1, 1):
        # Heavy side chest armor wings & high armored shoulder-collar arches
        slab(yaw, BONE, (s * .26, -.16, 1.62), (.24, .22, .28), rot=(8, s * 10, -s * 14),
             chamfer=.04, level=1)
        slab(yaw, BONE, (s * .24, -.04, 1.81), (.18, .28, .11), rot=(6, s * 10, 0), chamfer=.03)
        # Upper chest glowing cyan status indicator dots
        yaw.box(LAMP, (s * .22, -.325, 1.70), (.055, .025, .042), level=0)
        # Iconic Lower-Chest Angled Hazard-Stripe Warning Patches (Front & Side Views!)
        slab(yaw, DARK, (s * .19, -.32, 1.53), (.15, .04, .10), rot=(-12, 0, -s * 10),
             chamfer=.012, level=1)
        for k in range(3):
            ox = s * (.145 + k * .042)
            slab(yaw, ACCENT, (ox, -.342, 1.53), (.022, .020, .078),
                 rot=(-12, s * 22, -s * 10), level=0)

    yaw.box(DARK, (0, -.02, 1.79), (.22, .22, .12), .045)

    # 3. Heavy Armored Ammo & Power Backpack (Back & Side Views)
    yaw.box(BONE, (0, .36, 1.62), (.58, .32, .48), .06, bevel=.025)
    yaw.box(TEAM, (0, .42, 1.82), (.42, .22, .11), .035, level=1)
    yaw.box(DARK, (0, .52, 1.48), (.26, .08, .18), .03, level=1)
    for k in range(3):
        yaw.box(STEEL, (0, .565, 1.43 + k * .048), (.19, .022, .024), level=0)
    for s in (-1, 1):
        # Twin vertical upper pack exhaust vents & side ammo feed canisters (Back View)
        yaw.rod(DARK, (s * .22, .38, 1.78), (s * .22, .38, 1.96), .055, 8, .045, level=1)
        yaw.box(BONE, (s * .27, .36, 1.64), (.12, .26, .34), .03, level=1)
        yaw.box(DARK, (s * .28, .50, 1.66), (.09, .05, .16), .015, level=0)

    # 4. Twin 4-Tube (2x2) Shoulder Missile Launcher Pods (Detail Breakdown middle right!)
    # Structural bridge bar linking both shoulder pods behind neck
    yaw.box(DARK, (0, .28, 1.98), (.76, .16, .14), .03)
    mounts = []
    for s, label, delay in ((-1, 'R', 0.0), (1, 'L', .24)):
        px, py, pz = s * .37, .24, 2.02
        mount = m.part('MissileMount' + label, yaw, (px, py, pz))
        mount.rest_angle = -14  # Tilted slightly skyward for high-arc missile support
        pod = m.part('MissilePod' + label, mount, (px, py, pz))

        # Rectangular ceramic-white armored pod shell + royal-blue launch bezel & rear band
        pod.box(BONE, (px, py + .08, pz), (.30, .52, .30), .05, bevel=.02)
        pod.box(TEAM, (px, py - .15, pz), (.32, .12, .32), .045)
        pod.box(TEAM, (px, py + .24, pz), (.31, .11, .31), .04, level=1)
        pod.box(INK, (px, py - .21, pz), (.25, .06, .25), .02)
        pod.box(DARK, (px, py + .33, pz), (.24, .06, .24), .025, level=1)

        # 2x2 = 4 recessed missile launch tubes & glowing amber-orange warheads!
        for cx_m in (-.064, .064):
            for cz_m in (-.064, .064):
                pod.rod(STEEL, (px + cx_m, py - .20, pz + cz_m), (px + cx_m, py - .25, pz + cz_m),
                        .040, 8, .038, level=1)
                pod.rod(ACCENT, (px + cx_m, py - .235, pz + cz_m), (px + cx_m, py - .29, pz + cz_m),
                        .032, 6, .015)

        m.part('AirMuzzle' + label, pod, (px, py - .33, pz))
        if delay > 0:
            keys = [(0, 0), (delay, 0), (delay + .10, .14), (delay + .28, .08), (1, 0)]
        else:
            keys = [(0, 0), (.10, .14), (.28, .08), (.64, .01), (1, 0)]
        pod.motion('fire_air', 'y', keys)
        mounts.append(mount)

    # 5. Compact Stocky Juggernaut Helmet with Wide Cyan Visor & Single Rear Antenna
    head = m.part('Head', yaw, (0, -.02, 1.82))
    head.rod(DARK, (0, -.02, 1.79), (0, -.02, 1.87), .075, 8)
    head.shell(BONE, [
        (-.16, 0, 1.94, .17, .19),
        (-.07, 0, 1.97, .27, .26),
        (.08, 0, 1.98, .26, .25),
        (.16, 0, 1.96, .19, .18),
    ], .12)
    # Royal-blue central crown ridge (Front / Side / Back Views)
    slab(head, TEAM, (0, -.01, 2.08), (.095, .28, .065), rot=(-6, 0, 0), chamfer=.018)
    # Recessed dark visor slot + wide glowing cyan cyclops/bar optic!
    head.box(INK, (0, -.145, 1.95), (.20, .065, .095), .02)
    head.box(LAMP, (0, -.176, 1.955), (.165, .035, .048), .012)
    # Heavy rounded white jaw/chin guard
    slab(head, BONE, (0, -.145, 1.885), (.165, .095, .088), rot=(-12, 0, 0),
         chamfer=.025, taper=(.80, .88))
    for s in (-1, 1):
        head.hub(s * .145, -.01, 1.94, .060, s, 1)
    # Single compact radio antenna on Left Rear of Helmet (+X, Side & Back Views)
    h_ant = m.part('HeadAnt', head, (.11, .06, 2.02))
    h_ant.rod(STEEL, (.11, .06, 2.00), (.13, .10, 2.24), .014, 6, .007, level=1)
    waves(h_ant, 'move_loop', 'rx', 6.0)

    # 6. Massive Layered Juggernaut Pauldrons & Heavy Arms
    arm_r = m.part('ArmR', pitch, (-.50, 0.0, 1.66))
    arm_l = m.part('ArmL', pitch, (.50, 0.0, 1.66))
    for arm, s in ((arm_r, -1), (arm_l, 1)):
        # Chunky heavy two-tier pauldron shells
        slab(arm, DARK, (s * .56, 0.0, 1.66), (.28, .36, .22), rot=(0, -s * 16, 0), chamfer=.05)
        slab(arm, BONE, (s * .62, 0.0, 1.72), (.38, .42, .18), rot=(0, -s * 22, 0),
             chamfer=.055, taper=(.86, .92))
        slab(arm, TEAM, (s * .66, 0.0, 1.80), (.28, .34, .065), rot=(0, -s * 22, 0),
             chamfer=.03, level=1)
        slab(arm, TEAM, (s * .73, 0.0, 1.59), (.12, .34, .14), rot=(0, -s * 16, 0), chamfer=.025)
        # Forward circular mechanical shoulder hub (Front & Back Views)
        arm.rod(DARK, (s * .52, -.15, 1.64), (s * .54, -.24, 1.64), .095, 10, .085, level=1)
        arm.rod(TEAM, (s * .53, -.21, 1.64), (s * .54, -.26, 1.64), .068, 8, .062, level=1)
        # Thick upper arm & elbow drum
        arm.rod(DARK, (s * .52, 0.0, 1.62), (s * .56, .02, 1.32), .088, 8, .076)
        slab(arm, BONE, (s * .55, -.01, 1.47), (.17, .18, .25), rot=(0, -s * 6, 0), chamfer=.032)
        arm.hub(s * .625, .02, 1.31, .075, s, 1)

    # Right Forearm: heavy armored gun-brace arm angled forward-down to grip the Twin Autocannon
    arm_r.rod(DARK, (-.56, .02, 1.31), (-.59, -.14, 1.07), .078, 8, .068)
    slab(arm_r, BONE, (-.575, -.06, 1.19), (.185, .195, .30), rot=(-32, 5, 0), chamfer=.038)
    slab(arm_r, TEAM, (-.585, -.10, 1.13), (.195, .205, .09), rot=(-32, 5, 0), chamfer=.022, level=1)
    # Armored Right Fist firmly gripping the Heavy Autocannon handle
    arm_r.box(DARK, (-.59, -.16, 1.04), (.115, .120, .115), .024)

    # Left Forearm: thick gauntlet + Heavy Armored Buckler Shield with Hazard Stripes!
    arm_l.rod(DARK, (.56, .02, 1.31), (.59, -.11, 1.03), .078, 8, .068)
    slab(arm_l, BONE, (.575, -.045, 1.17), (.185, .195, .30), rot=(-22, -5, 0), chamfer=.038)
    arm_l.box(DARK, (.59, -.13, .99), (.115, .120, .115), .024)
    # Chunky Armored Left Forearm Shield (Front / Side / Back Views!)
    slab(arm_l, BONE, (.705, -.05, 1.19), (.11, .28, .44), rot=(-22, -6, 0),
         chamfer=.035, taper=(.88, .92))
    slab(arm_l, TEAM, (.745, -.07, 1.13), (.085, .25, .32), rot=(-22, -6, 0),
         chamfer=.028, taper=(.86, .92))
    # 3 angled amber hazard stripes near lower edge of Left Forearm Shield (Side & Front Views!)
    for k in range(3):
        slab(arm_l, ACCENT, (.792, -.12 + k * .048, 1.045 - k * .018),
             (.018, .022, .085), rot=(-22, -6, 0), level=0)

    return {
        'hips': hips, 'yaw': yaw, 'pitch': pitch, 'head': head,
        'arm_r': arm_r, 'arm_l': arm_l, 'mounts': mounts,
    }


# ---------------------------------------------------------------------------
# Twin Over-and-Under Heavy Autocannon & Ribbed Curved Ammo Feed Belt
# ---------------------------------------------------------------------------

def build_twin_heavy_mg(m, arm_r):
    """Heavy over-and-under twin autocannon in Right Hand + curved ribbed ammo feed chute."""
    # Pivot centered inside Right Fist (-0.59, -0.16, 1.04).
    # rest_angle = 30 angles barrels cleanly forward-down (tip z ~ 0.54m, zero floor clipping!)
    pivot = (-.59, -.16, 1.04)
    gx, gy, gz = pivot
    gun = m.part('HeavyMG', arm_r, pivot)
    gun.rest_angle = 30

    # 1. Distinct Grip Post & Heavy Armored Receiver Housing (Detail Breakdown bottom right!)
    gun.rod(INK, (gx, gy + .02, gz - .05), (gx, gy - .02, gz + .06), .036, 8, .036)
    gun.box(DARK, (gx, gy - .16, gz - .02), (.175, .58, .255), .040)
    slab(gun, STEEL, (gx, gy - .12, gz + .03), (.195, .48, .21), chamfer=.038, taper=(.90, .94))
    # Royal-blue side armor cheek plates & glowing cyan top targeting optic
    for sx in (-1, 1):
        gun.box(TEAM, (gx + sx * .095, gy - .12, gz + .02), (.035, .30, .12), .015, level=1)
    gun.box(DARK, (gx, gy - .24, gz + .135), (.11, .22, .08), .02, level=1)
    gun.box(LAMP, (gx, gy - .355, gz + .135), (.065, .025, .048), level=0)

    # Heavy Underslung Cylindrical Ammo Feed Drum (Detail Breakdown bottom right!)
    gun.rod(DARK, (gx - .09, gy - .10, gz - .16), (gx + .09, gy - .10, gz - .16), .115, 12, .115)
    gun.rod(ACCENT, (gx - .07, gy - .10, gz - .16), (gx + .07, gy - .10, gz - .16), .122, 12, .122, level=1)
    gun.rod(STEEL, (gx - .10, gy - .10, gz - .16), (gx + .10, gy - .10, gz - .16), .092, 10, .092, level=1)

    # 2. Alternating Recoiling Over-and-Under Heavy Autocannon Barrels (Top & Bottom!)
    # Rapid 4-round heavy suppressing burst recoil (alternating top/bottom barrels!)
    keys_top = [(0, 0), (.08, .10), (.22, .01), (.50, 0), (.58, .10), (.74, .01), (1, 0)]
    keys_bot = [(0, 0), (.25, 0), (.33, .10), (.48, .01), (.75, 0), (.83, .10), (.96, .01), (1, 0)]

    for dz, label, keys in ((.066, 'T', keys_top), (-.066, 'B', keys_bot)):
        bz = gz - .02 + dz
        slide = m.part('BarrelSlide' + label, gun, pivot)
        # Heavy perforated outer cooling shroud near breech
        slide.rod(DARK, (gx, gy - .40, bz), (gx, gy - .74, bz), .062, 10, .056)
        for k in range(3):
            slide.rod(STEEL, (gx, gy - .48 - k * .085, bz), (gx, gy - .53 - k * .085, bz),
                      .068, 10, .068, level=0)
        # Thick precision heavy machine-gun barrel extending forward
        slide.rod(STEEL, (gx, gy - .72, bz), (gx, gy - 1.06, bz), .046, 10, .042)
        # Chunky slotted muzzle brake & glowing bore
        slide.rod(DARK, (gx, gy - 1.02, bz), (gx, gy - 1.22, bz), .062, 10, .056)
        slide.rod(INK, (gx, gy - 1.20, bz), (gx, gy - 1.24, bz), .038, 8, .034)
        slide.rod(LAMP, (gx, gy - 1.21, bz), (gx, gy - 1.235, bz), .024, 6, .020, level=0)

        m.part('GroundMuzzle' + label, slide, (gx, gy - 1.28, bz))
        slide.motion('fire_ground', 'y', keys)
        slide.motion('fire_air', 'y', keys)

    # Center fallback muzzle between the two heavy barrels
    m.part('GroundMuzzle', gun, (gx, gy - 1.28, gz - .02))

    # 3. Iconic Flexible Ribbed Ammo Feed Belt looping from Backpack into Gun Rear!
    # Parented to ArmR so it flexes seamlessly with the heavy gun during aiming & bracing.
    belt_ctrl = [
        Vector((-.28, .28, 1.44)),   # Tucked securely into lower-right backpack ammo outlet
        Vector((-.48, .32, 1.18)),   # Sweeps smoothly down behind right elbow
        Vector((-.62, .20, 1.02)),   # Curves cleanly around outer-rear right wrist
        Vector((-.59, .02, 1.04)),   # Locks squarely into rear feed chute of HeavyMG!
    ]
    segs = 11 if m.lod == 0 else (7 if m.lod == 1 else 5)
    b_pts = [catmull_point(belt_ctrl, k / segs) for k in range(segs + 1)]
    for k in range(segs):
        a, b = b_pts[k], b_pts[k + 1]
        arm_r.rod(DARK, tuple(a), tuple(b), .046, 6, .046)
        if m.lod <= 1:
            e1, e2, e3 = ortho_basis(b - a)
            seg_l = (b - a).length
            oriented_prism(arm_r, ACCENT if k % 2 == 0 else STEEL, (a + b) * .5, e1, e2, e3,
                           [(-seg_l * .36, .105, .078), (seg_l * .36, .105, .078)],
                           chamfer_ratio=.14, level=1)

    return gun


# ---------------------------------------------------------------------------
# Main Heavy Gunner Assembly & Fire-Support Animations
# ---------------------------------------------------------------------------

def build_heavy_gunner(lod):
    m = Model('HeavyGunner', 3, lod)
    rig = build_gunner_body(m)
    hips, yaw, head, arm_r, arm_l, mounts = (
        rig['hips'], rig['yaw'], rig['head'], rig['arm_r'], rig['arm_l'], rig['mounts']
    )

    build_twin_heavy_mg(m, arm_r)

    # --- 1. Heavy Idle & Deliberate Juggernaut March (strictly 1 axis per part per clip) ---
    waves(hips, 'idle_loop', 'z', .011)
    waves(head, 'idle_loop', 'rz', 9)
    waves(arm_r, 'idle_loop', 'rx', 2.0)
    waves(arm_l, 'idle_loop', 'rx', -2.2)

    hips.motion('move_loop', 'z', [(k / 8, .034 * abs(sin(k * pi / 4))) for k in range(9)])
    waves(head, 'move_loop', 'z', .010, 0, 2)
    arm_r.motion('move_loop', 'rx', [(0, -4), (.25, -10), (.50, -4), (.75, 2), (1, -4)])
    arm_l.motion('move_loop', 'rx', [(0, -14), (.25, -26), (.50, -14), (.75, -2), (1, -14)])

    # --- 2. Ground Suppression & Anti-Air Rocket Barrage (fire_ground & fire_air) ---
    # Raise Right Arm -30 deg to level the twin heavy machine gun dead-horizontal (-Y)!
    arm_r.motion('fire_ground', 'rx', [(0, 0), (.12, -30), (.82, -30), (.95, -8), (1, 0)])
    arm_l.motion('fire_ground', 'rx', [(0, 0), (.14, -46), (.82, -44), (1, 0)])
    yaw.motion('fire_ground', 'rz', [(0, 0), (.14, -10), (.82, -8), (1, 0)])

    # Anti-air full fire support: elevate twin MG (-56 deg) while twin shoulder 4-tube pods salvo!
    arm_r.motion('fire_air', 'rx', [(0, 0), (.14, -56), (.82, -56), (.95, -14), (1, 0)])
    arm_l.motion('fire_air', 'rx', [(0, 0), (.16, -52), (.82, -48), (1, 0)])
    yaw.motion('fire_air', 'rz', [(0, 0), (.14, -8), (.82, -6), (1, 0)])

    # --- 3. Braced Heavy Fire-Support Stance (deploy / fold) ---
    fold_anim(hips, 'z', -.20)
    for label in ('R', 'L'):
        fold_anim(m.parts['Thigh' + label], 'rx', -30)
        fold_anim(m.parts['Shin' + label], 'rx', 60)
        fold_anim(m.parts['Foot' + label], 'rx', -30)
    fold_anim(arm_r, 'rx', -30)
    fold_anim(arm_l, 'rx', -54)
    for mount in mounts:
        fold_anim(mount, 'z', .06)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='gunner',
        build_fn=build_heavy_gunner,
        theme=GUNNER_THEME,
        accent_cfg=HAZARD_ACCENT,
        ref_image=REF_IMAGE,
        light_scale=1.9,
        cam_views=[('hero', (.56, -1, .34)), ('front', (0, -1, .04)),
                   ('side', (-1, 0, .04)), ('back', (0, 1, .04))],
    )