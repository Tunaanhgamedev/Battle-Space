"""Standalone factory unit: Assault Trooper (Unit 02 - Core Combat Mech).
Strictly aligned to 'Assault Trooper ... 3d.png'.
Balanced core mecha-infantry scale (~2.24m tall) with twin vertical helmet antennae,
glowing hexagonal chest core, compact thruster pack, and hand-held Energy Assault Rifle.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres.
"""
from pathlib import Path
from math import cos, sin, pi, sqrt, atan2, acos
import sys

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *

# Clean Core Trooper palette: ceramic white, royal blue accents, dark joints & cyan plasma
ASSAULT_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .110),
    'steel': (.17, .23, .31),
    'silver': (.45, .53, .62),
    'bone': (.84, .88, .92),
    'team': (.03, .25, .85),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: luminous translucent cyan energy for rifle rail strips, optic & jets
ENERGY_ACCENT = {
    'name': 'BS_Energy',
    'color': (.16, .95, 1.0),
    'metal': .05,
    'rough': .10,
    'alpha': .58,
    'emission': 3.0,
}
REF_IMAGE = 'Assault Trooper — Lính Xung Kích Core Combat Mech — bộ binh chiến đấu chủ lực trang bị súng trường năng lượng 3d.png'


# ---------------------------------------------------------------------------
# Balanced Core Infantry IK Legs (~2.24m overall height)
# ---------------------------------------------------------------------------

def build_assault_leg(m, parent, side, label, phase):
    """Balanced athletic mecha-infantry leg with royal-blue knee cap & clean IK run cycle."""
    s = side  # -1 = Right leg, +1 = Left leg
    hip = (s * .21, 0.0, 1.12)
    knee = (s * .235, -.10, .63)
    foot = (s * .26, .01, .125)
    x, y, z = hip
    i, j, k = knee
    a, b, c = foot

    thigh = m.part('Thigh' + label, parent, hip)
    shin = m.part('Shin' + label, thigh, knee)
    sole = m.part('Foot' + label, shin, foot)

    # 1. Clean Armored Thigh with Outer Royal-Blue Panel (Side View)
    thigh.rod(DARK, hip, knee, .078, 8, .068)
    mx, my, mz = (x + i) * .5, (y + j) * .5, (z + k) * .5
    slab(thigh, BONE, (mx, my - .018, mz + .02), (.165, .192, .40), rot=(-10, -s * 4, 0),
         chamfer=.036, taper=(.86, .92))
    slab(thigh, TEAM, (mx + s * .072, my + .005, mz + .02), (.052, .135, .24), rot=(-10, -s * 7, 0),
         chamfer=.015, level=1)
    slab(thigh, DARK, (mx, my + .08, mz - .02), (.11, .075, .28), rot=(-10, 0, 0),
         chamfer=.015, level=1)
    thigh.hub(x + s * .085, y, z, .078, s, 1)

    # 2. Prominent Royal-Blue Beveled Knee Guard & Athletic Shin Greave
    shin.rod(INK, knee, foot, .072, 8, .060)
    shin.hub(i + s * .090, j, k, .082, s)
    shin.hub(i - s * .082, j, k, .068, -s, 1)
    slab(shin, TEAM, (i, j - .095, k + .025), (.135, .085, .175), rot=(16, 0, 0),
         chamfer=.028, taper=(.80, .86))
    slab(shin, BONE, (i, j - .065, k - .07), (.138, .090, .11), rot=(-10, 0, 0),
         chamfer=.020, level=1)

    sx, sy, sz = (i + a) * .5, (j + b) * .5, (k + c) * .5
    slab(shin, BONE, (sx, sy - .015, sz + .01), (.182, .210, .42), rot=(10, -s * 3, 0),
         chamfer=.038, taper=(.84, .88))
    slab(shin, BONE, (sx + s * .075, sy + .015, sz - .02), (.078, .185, .36), rot=(10, -s * 6, 0),
         chamfer=.020, level=1)
    slab(shin, DARK, (sx, sy + .105, sz + .03), (.115, .088, .28), rot=(12, 0, 0),
         chamfer=.018, level=1)
    # Rear lower calf dark actuator vent (Back View detail)
    shin.box(STEEL, (a, b + .095, c + .17), (.085, .045, .11), .015, level=0)

    # 3. Grounded Combat Trooper Boot (sits flush at z = 0.000)
    sole.box(INK, (a, b - .03, .035), (.215, .385, .070), .038)
    slab(sole, BONE, (a, b - .085, .082), (.180, .26, .090), rot=(12, 0, 0),
         chamfer=.034, taper=(.84, .88))
    slab(sole, SILVER, (a, b - .195, .058), (.148, .135, .070), rot=(22, 0, 0),
         chamfer=.024, taper=(.78, .82))
    slab(sole, DARK, (a, b + .120, .068), (.155, .135, .076), rot=(-16, 0, 0), chamfer=.024)
    sole.hub(a + s * .092, b + .01, c, .064, s, 1)

    # Crisp two-link IK combat run cycle
    d1 = sqrt((j - y) ** 2 + (k - z) ** 2)
    d2 = sqrt((b - j) ** 2 + (c - k) ** 2)
    t1, t2 = atan2(j - y, z - k), atan2(b - j, k - c)
    direction = 1 if t1 > t2 else -1
    keys = [[], [], []]
    for n in range(25):
        t = n / 24
        u = (t + phase) % 1
        dy = b - y + .122 * (4 * u - 1 if u < .5 else cos((u - .5) * 2 * pi))
        dz = z - c - (.076 * sin((u - .5) * 2 * pi) ** 2 if u > .5 else 0)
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
# Core Combat Trooper Torso, Twin-Antenna Helmet, Thruster Pack & Arms
# ---------------------------------------------------------------------------

def build_assault_body(m):
    """Build clean modular Assault Trooper body matching Front / Side / Back views."""
    # 1. Clean Compact Pelvis, Tactical Hip Pouches & Segmented Waist
    hips = m.part('Pelvis', m.root, (0, 0, 1.12))
    hips.box(DARK, (0, 0, 1.13), (.42, .25, .16), .048)
    slab(hips, BONE, (0, -.13, 1.11), (.25, .10, .20), rot=(-10, 0, 0),
         chamfer=.036, taper=(.68, .84))
    slab(hips, TEAM, (0, -.16, 1.15), (.13, .045, .07), rot=(-10, 0, 0), chamfer=.012, level=1)
    slab(hips, BONE, (0, .13, 1.13), (.28, .10, .18), rot=(10, 0, 0),
         chamfer=.036, taper=(.76, .86))
    slab(hips, TEAM, (0, .16, 1.20), (.18, .05, .07), rot=(10, 0, 0), chamfer=.015, level=1)
    for s in (-1, 1):
        # Compact dark tactical ammo pouches on both hips (Back & Side Views)
        hips.box(DARK, (s * .23, .01, 1.14), (.075, .14, .13), .02, level=1)
    hips.shell(DARK, [(-.12, 0, 1.29, .24, .21), (0.0, 0, 1.30, .29, .22), (.12, 0, 1.29, .26, .20)])
    slab(hips, BONE, (0, -.12, 1.32), (.22, .08, .09), rot=(-6, 0, 0), chamfer=.02, level=1)

    build_assault_leg(m, hips, -1, 'R', 0.0)
    build_assault_leg(m, hips, 1, 'L', 0.5)

    # 2. Clean Layered Breastplate & Glowing Hexagonal Chest Core (GroundYaw -> GroundPitch)
    yaw, pitch = m.gun(hips, 'Ground', (0, 0, 1.38))
    yaw.shell(DARK, [(-.18, 0, 1.54, .38, .30), (-.02, 0, 1.58, .58, .38),
                     (.18, 0, 1.57, .52, .36), (.24, 0, 1.56, .36, .26)])
    slab(yaw, BONE, (0, -.165, 1.57), (.44, .19, .26), rot=(12, 0, 0),
         chamfer=.05, taper=(.88, .92))
    slab(yaw, TEAM, (0, -.16, 1.70), (.32, .12, .10), rot=(20, 0, 0), chamfer=.028)
    # Iconic Glowing Cyan Hexagonal Chest Core (Front & Hero Views!)
    yaw.rod(TEAM, (0, -.22, 1.56), (0, -.275, 1.56), .092, 6, .082)
    yaw.rod(LAMP, (0, -.265, 1.56), (0, -.298, 1.56), .068, 6, .060)
    yaw.rod(ACCENT, (0, -.290, 1.56), (0, -.308, 1.56), .046, 6, .040, level=0)
    for s in (-1, 1):
        slab(yaw, BONE, (s * .20, -.12, 1.58), (.20, .18, .23), rot=(10, s * 10, -s * 14),
             chamfer=.034, level=1)
        # Vertical white shoulder strap harness bars flanking neck (Front & Back Views)
        slab(yaw, BONE, (s * .17, -.03, 1.74), (.10, .26, .09), rot=(6, s * 8, 0), chamfer=.02)
        yaw.box(DARK, (s * .17, -.15, 1.70), (.055, .04, .06), level=0)
    yaw.box(DARK, (0, -.02, 1.74), (.17, .17, .11), .04)

    # Compact Rectangular Tactical Backpack + Single Left Antenna (Side & Back Views)
    yaw.box(BONE, (0, .30, 1.58), (.44, .24, .40), .05, bevel=.02)
    yaw.box(TEAM, (0, .36, 1.74), (.28, .15, .09), .03, level=1)
    yaw.box(DARK, (0, .42, 1.50), (.21, .08, .17), .028, level=1)
    for k in range(3):
        yaw.box(STEEL, (0, .462, 1.45 + k * .044), (.15, .022, .022), level=0)
    for s in (-1, 1):
        yaw.box(DARK, (s * .16, .34, 1.66), (.09, .12, .16), .02, level=1)
        # Twin angled lower pack exhaust thrusters
        yaw.rod(DARK, (s * .13, .30, 1.40), (s * .16, .40, 1.30), .070, 8, .080, level=1)
        yaw.rod(LAMP, (s * .15, .38, 1.32), (s * .17, .41, 1.29), .046, 6, .036, level=0)
        yaw.rod(ACCENT, (s * .165, .40, 1.30), (s * .20, .46, 1.22), .038, 6, .012, level=0)

    # Single vertical comms whip antenna on Left-Top (+X) of Backpack (matches Front & Back Views!)
    build_antenna(m, yaw, (.16, .32, 1.78), height=.40, label='Pack', beacon=False, sway_deg=7.5)

    # 3. Iconic Assault Trooper Rounded Helmet + Twin Vertical Ear Antennae (Detail Breakdown!)
    head = m.part('Head', yaw, (0, -.02, 1.76))
    head.rod(DARK, (0, -.02, 1.73), (0, -.02, 1.82), .066, 8)
    head.shell(BONE, [
        (-.16, 0, 1.89, .15, .17),
        (-.07, 0, 1.92, .25, .24),
        (.08, 0, 1.93, .25, .24),
        (.16, 0, 1.91, .17, .17),
    ], .12)
    # Royal-blue central forehead-to-crown armor stripe
    slab(head, TEAM, (0, -.02, 2.03), (.092, .26, .062), rot=(-4, 0, 0), chamfer=.018)
    # Recessed dark visor cavity + wide bright cyan curved tactical visor!
    head.box(INK, (0, -.138, 1.905), (.19, .065, .092), .02)
    slab(head, LAMP, (0, -.168, 1.91), (.155, .032, .048), rot=(8, 0, 0), chamfer=.010)
    # Sculpted white chin/jaw guard flanked by royal-blue cheek plates
    slab(head, BONE, (0, -.140, 1.842), (.125, .088, .085), rot=(-12, 0, 0),
         chamfer=.022, taper=(.78, .86))

    for s, slabel in ((-1, 'R'), (1, 'L')):
        slab(head, TEAM, (s * .098, -.085, 1.845), (.065, .135, .072), rot=(6, 0, s * 16),
             chamfer=.015, level=1)
        head.rod(DARK, (s * .12, -.01, 1.90), (s * .152, -.01, 1.90), .062, 10, .058, level=1)
        head.rod(BONE, (s * .146, -.01, 1.90), (s * .166, -.01, 1.90), .056, 10, .052, level=1)
        head.rod(TEAM, (s * .162, -.01, 1.90), (s * .174, -.01, 1.90), .038, 8, .034, level=0)
        # Signature Twin Tall Vertical Comms Antennae rising cleanly from both helmet ears!
        ant = m.part('HeadAnt' + slabel, head, (s * .155, -.01, 1.94))
        ant.rod(TEAM, (s * .155, -.01, 1.93), (s * .160, .01, 2.02), .022, 6, .016, level=1)
        ant.rod(BONE, (s * .158, .005, 2.01), (s * .166, .045, 2.26), .015, 6, .008)
        waves(ant, 'move_loop', 'rx', 6.0, phase=0.0 if s < 0 else .25)

    # 4. Clean Modular Trooper Pauldrons & Articulated Arms
    arm_r = m.part('ArmR', pitch, (-.42, 0.0, 1.63))
    arm_l = m.part('ArmL', pitch, (.42, 0.0, 1.63))
    for arm, s in ((arm_r, -1), (arm_l, 1)):
        # Rounded-angular white & royal-blue combat pauldrons (mounted directly on Arm!)
        slab(arm, DARK, (s * .46, 0.0, 1.63), (.21, .27, .16), rot=(0, -s * 14, 0), chamfer=.04)
        slab(arm, BONE, (s * .51, 0.0, 1.67), (.28, .31, .14), rot=(0, -s * 22, 0),
             chamfer=.045, taper=(.86, .92))
        slab(arm, TEAM, (s * .55, 0.0, 1.72), (.20, .27, .055), rot=(0, -s * 22, 0),
             chamfer=.025, level=1)
        slab(arm, TEAM, (s * .59, 0.0, 1.58), (.095, .25, .09), rot=(0, -s * 18, 0), chamfer=.02, level=1)
        # Upper arm & blue-capped elbow joint
        arm.rod(DARK, (s * .44, 0.0, 1.60), (s * .47, .02, 1.32), .066, 8, .058)
        slab(arm, BONE, (s * .465, -.008, 1.46), (.128, .138, .22), rot=(0, -s * 5, 0), chamfer=.026)
        arm.hub(s * .525, .02, 1.31, .058, s, 1)
        arm.rod(TEAM, (s * .518, .02, 1.31), (s * .542, .02, 1.31), .040, 8, .036, level=0)

    # Right Forearm: angled cleanly forward-down to wrist/hand gripping the Energy Rifle pistol grip!
    arm_r.rod(DARK, (-.47, .02, 1.31), (-.485, -.16, 1.11), .060, 8, .052)
    slab(arm_r, BONE, (-.478, -.07, 1.21), (.140, .150, .27), rot=(-40, 4, 0), chamfer=.028)
    slab(arm_r, TEAM, (-.482, -.11, 1.165), (.148, .158, .072), rot=(-40, 4, 0), chamfer=.016, level=1)
    # Distinct closed Right Hand firmly wrapping around the Energy Assault Rifle's pistol grip
    arm_r.box(DARK, (-.485, -.185, 1.085), (.094, .102, .102), .022)
    arm_r.box(STEEL, (-.522, -.195, 1.085), (.030, .082, .078), .010, level=0)

    # Left Forearm: combat ready support arm (raises to steady rifle bursts!)
    arm_l.rod(DARK, (.47, .02, 1.31), (.475, -.15, 1.10), .060, 8, .052)
    slab(arm_l, BONE, (.472, -.065, 1.205), (.140, .150, .27), rot=(-36, -4, 0), chamfer=.028)
    slab(arm_l, TEAM, (.474, -.105, 1.160), (.148, .158, .072), rot=(-36, -4, 0), chamfer=.016, level=1)
    arm_l.box(DARK, (.475, -.180, 1.075), (.094, .102, .102), .022)

    return {'hips': hips, 'yaw': yaw, 'pitch': pitch, 'head': head, 'arm_r': arm_r, 'arm_l': arm_l}


# ---------------------------------------------------------------------------
# Hand-Held Energy Assault Rifle (Detail Breakdown bottom right)
# ---------------------------------------------------------------------------

def build_energy_assault_rifle(m, arm_r):
    """Sci-Fi Energy Assault Rifle (~1.26m) distinctly gripped at pistol grip in Right Hand."""
    pivot = (-.485, -.185, 1.085)
    gx, gy, gz = pivot
    rifle = m.part('AssaultRifle', arm_r, pivot)
    rifle.rest_angle = 25  # Distinct wrist break separating hand-held rifle from forearm!

    # 1. Distinct Angled Pistol Grip Passing Cleanly Through the Closed Right Hand
    rifle.rod(INK, (gx, gy + .022, gz - .070), (gx, gy - .015, gz + .095), .034, 8, .036)
    rifle.box(DARK, (gx, gy + .022, gz - .074), (.048, .058, .024), .006, level=1)
    rifle.box(DARK, (gx, gy - .055, gz + .035), (.028, .092, .020), .005, level=0)

    # 2. Heavy Sci-Fi Buttstock Extending Rearward (+Y)
    rifle.box(DARK, (gx, gy + .18, gz + .110), (.068, .28, .095), .018)
    rifle.box(STEEL, (gx, gy + .31, gz + .090), (.076, .062, .148), .016, level=1)
    rifle.box(DARK, (gx, gy + .14, gz + .046), (.042, .18, .038), .008, level=1)

    # 3. Main Armored Receiver, Curved Box Magazine & Glowing Cyan Energy Forend (Detail Breakdown!)
    rifle.box(DARK, (gx, gy - .16, gz + .116), (.090, .44, .132), .022)
    rifle.box(STEEL, (gx, gy - .14, gz + .162), (.076, .40, .054), .014, level=1)
    # Recessed glowing cyan energy capacitor bar on upper receiver flank
    for sx in (-1, 1):
        rifle.box(LAMP, (gx + sx * .048, gy - .15, gz + .145), (.014, .11, .024), level=0)

    # Curved Detachable Energy Cell Magazine Dropping Cleanly Forward of Fist
    slab(rifle, DARK, (gx, gy - .20, gz - .022), (.058, .110, .195), rot=(-14, 0, 0), chamfer=.012)
    slab(rifle, STEEL, (gx, gy - .225, gz - .112), (.064, .118, .028), rot=(-14, 0, 0), level=1)

    # Chunky Armored Energy Shroud Handguard with Prominent Dual Glowing Cyan Plasma Rails!
    rifle.box(DARK, (gx, gy - .54, gz + .118), (.092, .38, .122), .022)
    rifle.box(STEEL, (gx, gy - .54, gz + .166), (.072, .36, .036), .012, level=1)
    for sx in (-1, 1):
        rifle.box(ACCENT, (gx + sx * .048, gy - .54, gz + .120), (.016, .28, .042), level=1)
        rifle.box(LAMP, (gx + sx * .050, gy - .54, gz + .120), (.012, .25, .024), level=0)
    # Angled tactical foregrip beneath handguard
    rifle.rod(DARK, (gx, gy - .48, gz + .062), (gx, gy - .50, gz - .022), .024, 6, .022, level=1)

    # 4. Compact Top Tactical Holographic/Optical Scope with Glowing Cyan Lenses
    rifle.box(DARK, (gx, gy - .12, gz + .200), (.048, .22, .036), .008, level=1)
    rifle.rod(DARK, (gx, gy + .01, gz + .236), (gx, gy - .25, gz + .236), .038, 10, .044)
    rifle.rod(STEEL, (gx, gy - .05, gz + .236), (gx, gy - .18, gz + .236), .046, 10, .046, level=1)
    rifle.rod(ACCENT, (gx, gy - .245, gz + .236), (gx, gy - .268, gz + .236), .036, 8, .032, level=1)
    rifle.rod(LAMP, (gx, gy - .255, gz + .236), (gx, gy - .272, gz + .236), .024, 8, .020, level=0)

    # 5. Recoiling Plasma Rifle Barrel & Muzzle Shroud (4-Round Rapid Pulse Burst!)
    slide = m.part('RifleSlide', rifle, pivot)
    slide.rod(STEEL, (gx, gy - .70, gz + .118), (gx, gy - .86, gz + .118), .032, 8, .028)
    slide.rod(DARK, (gx, gy - .82, gz + .118), (gx, gy - .94, gz + .118), .042, 8, .038)
    slide.rod(LAMP, (gx, gy - .935, gz + .118), (gx, gy - .960, gz + .118), .024, 6, .020, level=0)
    m.part('GroundMuzzle', slide, (gx, gy - 1.00, gz + .118))

    # Rapid 4-round core combat rifle energy burst!
    burst = [(0, 0), (.06, .052), (.15, .005),
             (.24, 0), (.30, .052), (.39, .005),
             (.48, 0), (.54, .052), (.63, .005),
             (.72, 0), (.78, .052), (.90, .005), (1, 0)]
    slide.motion('fire_ground', 'y', burst)
    slide.motion('fire_air', 'y', burst)
    return rifle


# ---------------------------------------------------------------------------
# Main Assault Trooper Assembly & Core Infantry Animations
# ---------------------------------------------------------------------------

def build_assault_trooper(lod):
    m = Model('AssaultTrooper', 2, lod)
    rig = build_assault_body(m)
    hips, yaw, head, arm_r, arm_l = (
        rig['hips'], rig['yaw'], rig['head'], rig['arm_r'], rig['arm_l']
    )

    build_energy_assault_rifle(m, arm_r)

    # --- 1. Ready Combat Idle & Brisk Infantry Run (strictly 1 axis per part per clip) ---
    waves(hips, 'idle_loop', 'z', .012)
    waves(head, 'idle_loop', 'rz', 11)
    waves(arm_r, 'idle_loop', 'rx', 2.4)
    waves(arm_l, 'idle_loop', 'rx', -2.4)

    hips.motion('move_loop', 'z', [(k / 8, .035 * abs(sin(k * pi / 4))) for k in range(9)])
    waves(head, 'move_loop', 'z', .011, 0, 2)
    arm_r.motion('move_loop', 'rx', [(0, -5), (.25, -12), (.50, -5), (.75, 2), (1, -5)])
    arm_l.motion('move_loop', 'rx', [(0, -14), (.25, -28), (.50, -14), (.75, 4), (1, -14)])

    # --- 2. Steady Full-Auto Energy Rifle Burst (fire_ground & fire_air) ---
    # Raise Right Arm -25 deg to level Energy Assault Rifle dead-horizontal (-Y)!
    arm_r.motion('fire_ground', 'rx', [(0, 0), (.12, -25), (.84, -25), (.95, -8), (1, 0)])
    arm_l.motion('fire_ground', 'rx', [(0, 0), (.14, -40), (.84, -38), (1, 0)])
    yaw.motion('fire_ground', 'rz', [(0, 0), (.14, -12), (.84, -10), (1, 0)])

    # Anti-air fire support (drones / low flyers)
    arm_r.motion('fire_air', 'rx', [(0, 0), (.14, -56), (.84, -56), (.95, -14), (1, 0)])
    arm_l.motion('fire_air', 'rx', [(0, 0), (.16, -50), (.84, -46), (1, 0)])
    yaw.motion('fire_air', 'rz', [(0, 0), (.14, -8), (.84, -6), (1, 0)])

    # --- 3. Stabilized Tactical Kneel Firing Stance (deploy / fold) ---
    fold_anim(hips, 'z', -.22)
    for label in ('R', 'L'):
        fold_anim(m.parts['Thigh' + label], 'rx', -36)
        fold_anim(m.parts['Shin' + label], 'rx', 72)
        fold_anim(m.parts['Foot' + label], 'rx', -36)
    fold_anim(arm_r, 'rx', -25)
    fold_anim(arm_l, 'rx', -44)
    fold_anim(yaw, 'rz', -12)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='assault',
        build_fn=build_assault_trooper,
        theme=ASSAULT_THEME,
        accent_cfg=ENERGY_ACCENT,
        ref_image=REF_IMAGE,
        light_scale=1.8,
        cam_views=[('hero', (.56, -1, .34)), ('front', (0, -1, .04)),
                   ('side', (-1, 0, .04)), ('back', (0, 1, .04))],
    )