"""Standalone factory unit: Light Scout (Unit 01 - Recon & Sniper Mech).
Strictly aligned to 'Light Scout ... 3d.png'.
Agile lightweight infantry scale (~2.18m tall) with sleek cyclops dome head,
translucent cyan heel jump-boosters, and long-range hand-held precision sniper rifle.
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

# Sleek lightweight Recon palette: crisp ceramic white, cobalt blue, dark joints & cyan optics
SCOUT_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.18, .24, .32),
    'silver': (.48, .55, .64),
    'bone': (.85, .89, .93),
    'team': (.04, .27, .84),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: translucent glowing cyan energy for ankle jump-boosters & sniper optics
JET_ACCENT = {
    'name': 'BS_JetGlow',
    'color': (.16, .95, 1.0),
    'metal': .05,
    'rough': .10,
    'alpha': .58,
    'emission': 2.9,
}
REF_IMAGE = 'Light Scout — Trinh Sát Hạng Nhẹ Recon & Sniper Mech — trinh sát, bắn tỉa tầm xa, cơ động cao 3d.png'


# ---------------------------------------------------------------------------
# Sleek Lightweight Sprint IK Legs with Ankle Jump-Boosters
# ---------------------------------------------------------------------------

def build_scout_leg(m, parent, side, label, phase):
    """Slim athletic recon leg (~2.18m overall height) with glowing heel thruster fins."""
    s = side  # -1 = Right leg, +1 = Left leg
    hip = (s * .185, 0.0, 1.12)
    knee = (s * .205, -.105, .62)
    foot = (s * .225, .01, .11)
    x, y, z = hip
    i, j, k = knee
    a, b, c = foot

    thigh = m.part('Thigh' + label, parent, hip)
    shin = m.part('Shin' + label, thigh, knee)
    sole = m.part('Foot' + label, shin, foot)

    # 1. Slim Tapered Athletic Thigh (matching Front / Side / Back Views)
    thigh.rod(DARK, hip, knee, .068, 8, .058)
    mx, my, mz = (x + i) * .5, (y + j) * .5, (z + k) * .5
    slab(thigh, BONE, (mx, my - .015, mz + .02), (.142, .172, .41), rot=(-12, -s * 3, 0),
         chamfer=.034, taper=(.84, .88))
    # Royal-blue inset panel on outer thigh (Side View detail)
    slab(thigh, TEAM, (mx + s * .062, my + .005, mz + .02), (.045, .115, .24), rot=(-12, -s * 6, 0),
         chamfer=.014, level=1)
    slab(thigh, DARK, (mx, my + .068, mz - .02), (.095, .065, .28), rot=(-12, 0, 0),
         chamfer=.012, level=1)
    thigh.hub(x + s * .076, y, z, .072, s, 1)

    # 2. Compact Blue Knee Cap & Sleek Tapered Lower Shin with Mechanical Rear Strut
    shin.rod(INK, knee, foot, .060, 8, .048)
    shin.hub(i + s * .078, j, k, .072, s)
    shin.hub(i - s * .072, j, k, .060, -s, 1)
    slab(shin, TEAM, (i, j - .086, k + .025), (.115, .072, .155), rot=(16, 0, 0),
         chamfer=.024, taper=(.78, .86))
    slab(shin, BONE, (i, j - .058, k - .065), (.118, .078, .10), rot=(-10, 0, 0),
         chamfer=.018, level=1)

    sx, sy, sz = (i + a) * .5, (j + b) * .5, (k + c) * .5
    # Tapered white front shin fairing (narrowing cleanly toward the agile ankle)
    slab(shin, BONE, (sx, sy - .022, sz + .02), (.145, .165, .42), rot=(12, -s * 2, 0),
         chamfer=.034, taper=(.78, .82))
    # Dark mechanical Achilles piston strut exposed at rear calf (Side & Back Views!)
    shin.rod(DARK, (i, j + .05, k - .05), (a, b + .075, c + .05), .036, 8, .030, level=1)
    shin.rod(STEEL, (i, j + .08, k - .10), (a, b + .095, c + .09), .018, 6, .016, level=0)
    # Iconic Glowing Cyan Heel Thruster Fin jutting back-upward from lower calf (Side & Back Views!)
    shin.rod(TEAM, (a, b + .055, c + .10), (a, b + .105, c + .12), .040, 6, .032, level=1)
    slab(shin, ACCENT, (a, b + .135, c + .115), (.036, .095, .175), rot=(-32, 0, 0),
         chamfer=.012, taper=(.55, .60))
    slab(shin, LAMP, (a, b + .122, c + .110), (.020, .055, .125), rot=(-32, 0, 0), level=0)

    # 3. Sleek Low-Profile Scout Boot (bottom sits flush at z = 0.000)
    sole.box(INK, (a, b - .03, .030), (.185, .36, .060), .035)
    slab(sole, BONE, (a, b - .075, .074), (.155, .245, .082), rot=(14, 0, 0),
         chamfer=.030, taper=(.80, .86))
    slab(sole, SILVER, (a, b - .185, .052), (.130, .125, .062), rot=(22, 0, 0),
         chamfer=.022, taper=(.76, .82))
    slab(sole, DARK, (a, b + .115, .060), (.135, .120, .068), rot=(-14, 0, 0), chamfer=.022)
    sole.hub(a + s * .080, b + .01, c, .056, s, 1)

    # Fast, snappy two-link IK recon sprint cycle
    d1 = sqrt((j - y) ** 2 + (k - z) ** 2)
    d2 = sqrt((b - j) ** 2 + (c - k) ** 2)
    t1, t2 = atan2(j - y, z - k), atan2(b - j, k - c)
    direction = 1 if t1 > t2 else -1
    keys = [[], [], []]
    for n in range(25):
        t = n / 24
        u = (t + phase) % 1
        dy = b - y + .125 * (4 * u - 1 if u < .5 else cos((u - .5) * 2 * pi))
        dz = z - c - (.082 * sin((u - .5) * 2 * pi) ** 2 if u > .5 else 0)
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
# Light Scout Body, Cyclops Recon Dome Head & Compact Jump-Jet Backpack
# ---------------------------------------------------------------------------

def build_scout_body(m):
    """Build slim streamlined Light Scout torso, cyclops head, jump-pack & agile arms."""
    # 1. Compact Pelvis & Slim Mechanical Waist (clean, zero bulky skirt armor!)
    hips = m.part('Pelvis', m.root, (0, 0, 1.12))
    hips.box(DARK, (0, 0, 1.13), (.36, .23, .15), .045)
    slab(hips, BONE, (0, -.12, 1.12), (.24, .10, .18), rot=(-12, 0, 0),
         chamfer=.035, taper=(.68, .82))
    slab(hips, BONE, (0, .12, 1.13), (.28, .10, .17), rot=(12, 0, 0),
         chamfer=.035, taper=(.76, .86))
    # Slim dark segmented waist core
    hips.shell(DARK, [(-.11, 0, 1.28, .22, .19), (0.0, 0, 1.29, .26, .20), (.11, 0, 1.28, .23, .18)])

    build_scout_leg(m, hips, -1, 'R', 0.0)
    build_scout_leg(m, hips, 1, 'L', 0.5)

    # 2. Streamlined Lightweight Chest & Compact Jump-Pack (GroundYaw -> GroundPitch)
    yaw, pitch = m.gun(hips, 'Ground', (0, 0, 1.36))
    yaw.shell(DARK, [(-.16, 0, 1.52, .34, .28), (-.02, 0, 1.56, .52, .36),
                     (.16, 0, 1.55, .48, .34), (.22, 0, 1.54, .34, .24)])
    # Clean sloped ceramic-white scout chest plate + royal-blue upper yoke collar
    slab(yaw, BONE, (0, -.155, 1.54), (.40, .18, .25), rot=(14, 0, 0),
         chamfer=.05, taper=(.86, .92))
    slab(yaw, TEAM, (0, -.15, 1.67), (.32, .12, .10), rot=(22, 0, 0), chamfer=.03)
    for s in (-1, 1):
        slab(yaw, BONE, (s * .18, -.11, 1.56), (.18, .17, .22), rot=(10, s * 10, -s * 14),
             chamfer=.03, level=1)
        slab(yaw, TEAM, (s * .19, -.03, 1.71), (.14, .21, .07), rot=(8, s * 12, 0),
             chamfer=.02, level=1)
    yaw.box(DARK, (0, -.02, 1.72), (.16, .16, .11), .038)

    # Compact Recon Jump-Jet Backpack (Back & Side Views)
    yaw.box(BONE, (0, .28, 1.56), (.40, .22, .38), .05, bevel=.02)
    yaw.box(TEAM, (0, .34, 1.66), (.22, .14, .11), .03, level=1)
    yaw.box(DARK, (0, .39, 1.48), (.19, .08, .15), .025, level=1)
    for k in range(3):
        yaw.box(STEEL, (0, .432, 1.44 + k * .04), (.14, .02, .022), level=0)
    for s in (-1, 1):
        # Twin upper shoulder intake louver pods (Back View)
        yaw.box(BONE, (s * .16, .28, 1.68), (.11, .16, .18), .025, level=1)
        yaw.box(DARK, (s * .16, .36, 1.68), (.075, .04, .12), .015, level=0)
        # Twin angled cyan jump-jet exhaust nozzles at base of pack!
        yaw.rod(DARK, (s * .13, .28, 1.40), (s * .16, .39, 1.29), .072, 10, .084)
        yaw.rod(TEAM, (s * .15, .36, 1.32), (s * .17, .40, 1.28), .080, 10, .074, level=1)
        yaw.rod(LAMP, (s * .155, .38, 1.30), (s * .175, .42, 1.26), .050, 8, .042, level=0)
        yaw.rod(ACCENT, (s * .17, .41, 1.27), (s * .21, .49, 1.18), .042, 6, .012, level=0)

    # Tall vertical comms antenna on Left-Top (+X) of Backpack (matches Front / Side / Back Views)
    build_antenna(m, yaw, (.16, .32, 1.75), height=.46, label='Pack', beacon=False, sway_deg=8.0)

    # 3. Iconic Rounded Cyclops Recon Dome Head (Detail Breakdown middle right!)
    head = m.part('Head', yaw, (0, -.02, 1.74))
    head.rod(DARK, (0, -.02, 1.71), (0, -.02, 1.81), .062, 8)
    # Smooth rounded white helmet dome (no horns or crest!)
    head.shell(BONE, [
        (-.16, 0, 1.88, .16, .18),
        (-.08, 0, 1.91, .24, .24),
        (.06, 0, 1.92, .25, .25),
        (.16, 0, 1.90, .18, .18),
    ], .12)
    # Subtle royal-blue rear nape collar & lower cheek trim
    slab(head, TEAM, (0, .09, 1.81), (.20, .12, .08), rot=(-12, 0, 0), chamfer=.02, level=1)
    # Recessed dark rounded-oval visor faceplate housing the glowing Cyclops Mono-Eye!
    slab(head, INK, (0, -.142, 1.88), (.165, .075, .165), rot=(8, 0, 0), chamfer=.045)
    head.rod(TEAM, (0, -.155, 1.885), (0, -.180, 1.885), .068, 12, .062)
    head.rod(LAMP, (0, -.175, 1.885), (0, -.194, 1.885), .050, 12, .044)
    head.rod(ACCENT, (0, -.190, 1.885), (0, -.202, 1.885), .030, 10, .024, level=0)

    for s in (-1, 1):
        # Royal-blue lower cheek trim & circular ear sensor pods
        slab(head, TEAM, (s * .095, -.09, 1.825), (.065, .13, .065), rot=(8, 0, s * 16),
             chamfer=.015, level=1)
        head.rod(DARK, (s * .115, -.01, 1.88), (s * .148, -.01, 1.88), .062, 10, .058, level=1)
        head.rod(BONE, (s * .142, -.01, 1.88), (s * .162, -.01, 1.88), .056, 10, .052, level=1)
        head.rod(TEAM, (s * .158, -.01, 1.88), (s * .170, -.01, 1.88), .038, 8, .034, level=0)

    # Single Sleek Angled Head Comms Antenna on Left Ear (+X, Detail Breakdown middle right)
    h_ant = m.part('HeadAnt', head, (.145, -.01, 1.92))
    h_ant.rod(DARK, (.145, -.01, 1.91), (.165, .02, 1.99), .022, 6, .016, level=1)
    h_ant.rod(STEEL, (.162, .015, 1.98), (.205, .085, 2.24), .013, 6, .007, level=1)
    waves(h_ant, 'move_loop', 'rx', 6.5)

    # 4. Compact Rounded Recon Shoulders & Slim Agile Arms
    arm_r = m.part('ArmR', pitch, (-.38, 0.0, 1.62))
    arm_l = m.part('ArmL', pitch, (.38, 0.0, 1.62))
    for arm, s in ((arm_r, -1), (arm_l, 1)):
        # Compact low-profile curved recon pauldrons (lightweight silhouette!)
        slab(arm, DARK, (s * .42, 0.0, 1.62), (.18, .23, .14), rot=(0, -s * 14, 0), chamfer=.035)
        slab(arm, BONE, (s * .46, 0.0, 1.65), (.23, .26, .13), rot=(0, -s * 24, 0),
             chamfer=.045, taper=(.84, .90))
        slab(arm, TEAM, (s * .49, 0.0, 1.60), (.18, .22, .075), rot=(0, -s * 24, 0),
             chamfer=.025, level=1)
        # Slim upper arm & mechanical elbow joint
        arm.rod(DARK, (s * .40, 0.0, 1.59), (s * .43, .02, 1.32), .058, 8, .050)
        slab(arm, BONE, (s * .425, -.005, 1.46), (.115, .125, .21), rot=(0, -s * 5, 0), chamfer=.024)
        arm.hub(s * .478, .02, 1.31, .052, s, 1)
        arm.rod(TEAM, (s * .472, .02, 1.31), (s * .496, .02, 1.31), .036, 8, .032, level=0)

    # Right Forearm: angled cleanly forward-down to wrist/hand gripping the Sniper Rifle pistol grip!
    arm_r.rod(DARK, (-.43, .02, 1.31), (-.445, -.155, 1.105), .054, 8, .048)
    slab(arm_r, BONE, (-.438, -.068, 1.21), (.125, .135, .26), rot=(-40, 4, 0), chamfer=.028)
    slab(arm_r, TEAM, (-.442, -.105, 1.165), (.132, .142, .070), rot=(-40, 4, 0), chamfer=.016, level=1)
    # Distinct closed Right Hand wrapping cleanly around Sniper Rifle's pistol grip
    arm_r.box(DARK, (-.445, -.185, 1.075), (.088, .096, .096), .020)
    arm_r.box(STEEL, (-.482, -.195, 1.075), (.028, .078, .074), .010, level=0)

    # Left Forearm: agile tactical support arm (raises to steady sniper shots!)
    arm_l.rod(DARK, (.43, .02, 1.31), (.435, -.145, 1.095), .054, 8, .048)
    slab(arm_l, BONE, (.432, -.062, 1.20), (.125, .135, .26), rot=(-36, -4, 0), chamfer=.028)
    slab(arm_l, TEAM, (.434, -.100, 1.155), (.132, .142, .070), rot=(-36, -4, 0), chamfer=.016, level=1)
    arm_l.box(DARK, (.435, -.175, 1.065), (.088, .096, .096), .020)

    return {'hips': hips, 'yaw': yaw, 'pitch': pitch, 'head': head, 'arm_r': arm_r, 'arm_l': arm_l}


# ---------------------------------------------------------------------------
# Hand-Held Long-Range Precision Sniper Rail-Rifle (Detail Breakdown bottom right)
# ---------------------------------------------------------------------------

def build_sniper_rifle(m, arm_r):
    """Long-range precision Sniper Rifle (~1.70m) distinctly gripped at pistol grip."""
    # Pivot directly inside closed Right Hand (-0.445, -0.185, 1.075).
    # rest_angle=24 gives a natural wrist break separating rifle cleanly from forearm!
    pivot = (-.445, -.185, 1.075)
    gx, gy, gz = pivot
    rifle = m.part('SniperRifle', arm_r, pivot)
    rifle.rest_angle = 24

    # 1. Distinct Angled Pistol Grip Passing Cleanly Through Right Fist
    rifle.rod(INK, (gx, gy + .022, gz - .068), (gx, gy - .014, gz + .092), .032, 8, .034)
    rifle.box(DARK, (gx, gy + .022, gz - .072), (.046, .056, .022), .006, level=1)
    rifle.box(DARK, (gx, gy - .052, gz + .034), (.026, .088, .018), .005, level=0)

    # 2. Sleek Tactical Sniper Buttstock & Cheek Rest Extending Rearward (+Y)
    rifle.box(DARK, (gx, gy + .20, gz + .105), (.060, .32, .090), .016)
    rifle.box(STEEL, (gx, gy + .35, gz + .082), (.068, .062, .148), .014, level=1)
    rifle.box(BONE, (gx, gy + .18, gz + .156), (.054, .18, .036), .010, level=1)  # cheek rest
    rifle.box(DARK, (gx, gy + .16, gz + .042), (.038, .20, .036), .008, level=1)

    # 3. Main Sniper Receiver, White-Blue Forend Shroud & Angled Precision Magazine
    rifle.box(DARK, (gx, gy - .16, gz + .112), (.082, .42, .120), .020)
    # Ceramic-white beveled upper sniper chassis shroud extending far forward (Detail Breakdown!)
    slab(rifle, BONE, (gx, gy - .46, gz + .120), (.092, .74, .112), chamfer=.020, taper=(.88, .94))
    rifle.box(TEAM, (gx, gy - .46, gz + .168), (.068, .66, .034), .010, level=1)
    # Glowing cyan magnetic rail strip inlaid along both flanks of the long sniper forend!
    for sx in (-1, 1):
        rifle.box(LAMP, (gx + sx * .048, gy - .50, gz + .122), (.014, .44, .024), level=1)
    # Underside dark precision rail & angled box magazine forward of fist
    rifle.box(DARK, (gx, gy - .56, gz + .064), (.062, .48, .040), .010, level=1)
    slab(rifle, DARK, (gx, gy - .22, gz - .012), (.052, .115, .175), rot=(-10, 0, 0), chamfer=.010)
    slab(rifle, STEEL, (gx, gy - .235, gz - .095), (.058, .122, .026), rot=(-10, 0, 0), level=1)

    # 4. Large Elevated Long-Range Sniper Optical Scope with Glowing Cyan Lenses!
    for dy_m in (-.08, -.28):
        rifle.box(DARK, (gx, gy + dy_m, gz + .196), (.042, .052, .048), .008, level=1)
    rifle.rod(DARK, (gx, gy + .04, gz + .236), (gx, gy - .36, gz + .236), .036, 10, .044)
    rifle.rod(STEEL, (gx, gy - .06, gz + .236), (gx, gy - .24, gz + .236), .046, 10, .046, level=1)
    rifle.rod(DARK, (gx, gy - .34, gz + .236), (gx, gy - .46, gz + .236), .050, 10, .054)  # front objective bell
    # Glowing cyan front & rear telephoto lenses (BS_JetGlow + LAMP)
    rifle.rod(ACCENT, (gx, gy - .455, gz + .236), (gx, gy - .478, gz + .236), .042, 10, .038, level=1)
    rifle.rod(LAMP, (gx, gy - .465, gz + .236), (gx, gy - .482, gz + .236), .028, 8, .024, level=0)
    rifle.rod(LAMP, (gx, gy + .038, gz + .236), (gx, gy + .052, gz + .236), .024, 8, .022, level=0)

    # 5. Long Recoiling Precision Sniper Barrel & Slotted Muzzle Brake (Single Heavy Kick!)
    slide = m.part('RifleSlide', rifle, pivot)
    # Very long, slim precision sniper barrel extending cleanly to y = -1.36
    slide.rod(STEEL, (gx, gy - .78, gz + .122), (gx, gy - 1.18, gz + .122), .024, 8, .021)
    slide.rod(DARK, (gx, gy - .82, gz + .122), (gx, gy - .92, gz + .122), .034, 8, .030, level=1)
    # Heavy rectangular/cylindrical ported sniper muzzle brake (Detail Breakdown bottom right)
    slide.box(DARK, (gx, gy - 1.25, gz + .122), (.062, .20, .062), .016)
    slide.rod(INK, (gx, gy - 1.34, gz + .122), (gx, gy - 1.375, gz + .122), .022, 8, .020)
    slide.rod(LAMP, (gx, gy - 1.35, gz + .122), (gx, gy - 1.372, gz + .122), .015, 6, .012, level=0)
    for sx in (-1, 1):
        for dy_s in (-1.20, -1.27):
            slide.box(STEEL, (gx + sx * .032, gy + dy_s, gz + .122), (.008, .032, .024), level=0)

    m.part('GroundMuzzle', slide, (gx, gy - 1.42, gz + .122))

    # Crisp single high-velocity sniper shot recoil kickback (NOT burst fire!)
    sniper_kick = [(0, 0), (.16, 0), (.24, .095), (.44, .060), (.78, .012), (1, 0)]
    slide.motion('fire_ground', 'y', sniper_kick)
    slide.motion('fire_air', 'y', sniper_kick)
    return rifle


# ---------------------------------------------------------------------------
# Main Light Scout Assembly & Marksman / High-Mobility Animations
# ---------------------------------------------------------------------------

def build_scout(lod):
    m = Model('LightScout', 1, lod)
    rig = build_scout_body(m)
    hips, yaw, head, arm_r, arm_l = (
        rig['hips'], rig['yaw'], rig['head'], rig['arm_r'], rig['arm_l']
    )

    build_sniper_rifle(m, arm_r)

    # --- 1. Agile Idle & High-Speed Recon Sprint (strictly 1 axis per part per clip) ---
    waves(hips, 'idle_loop', 'z', .012)
    waves(head, 'idle_loop', 'rz', 14)
    waves(arm_r, 'idle_loop', 'rx', 2.2)
    waves(arm_l, 'idle_loop', 'rx', -2.5)

    hips.motion('move_loop', 'z', [(k / 8, .038 * abs(sin(k * pi / 4))) for k in range(9)])
    waves(head, 'move_loop', 'z', .012, 0, 2)
    # Fast lightweight sprint arm swing (rifle carried low-ready)
    arm_r.motion('move_loop', 'rx', [(0, -4), (.25, -10), (.50, -4), (.75, 4), (1, -4)])
    arm_l.motion('move_loop', 'rx', [(0, -12), (.25, -30), (.50, -12), (.75, 8), (1, -12)])

    # --- 2. Precision Long-Range Sniper Shot (fire_ground & fire_air) ---
    # Aim steady (-24 deg levels rifle horizontal) -> slight upward recoil kick on shot -> settle
    arm_r.motion('fire_ground', 'rx', [(0, 0), (.14, -24), (.24, -30), (.48, -24), (.82, -16), (1, 0)])
    arm_l.motion('fire_ground', 'rx', [(0, 0), (.14, -44), (.78, -42), (1, 0)])
    yaw.motion('fire_ground', 'rz', [(0, 0), (.14, -14), (.78, -12), (1, 0)])

    # Anti-air precision sniping (against drones / light aircraft)
    arm_r.motion('fire_air', 'rx', [(0, 0), (.14, -56), (.24, -62), (.52, -56), (.84, -22), (1, 0)])
    arm_l.motion('fire_air', 'rx', [(0, 0), (.16, -54), (.78, -50), (1, 0)])
    yaw.motion('fire_air', 'rz', [(0, 0), (.14, -10), (.78, -8), (1, 0)])

    # --- 3. Stabilized Kneeling Sniper Overwatch Stance (deploy / fold) ---
    fold_anim(hips, 'z', -.26)
    for label in ('R', 'L'):
        fold_anim(m.parts['Thigh' + label], 'rx', -44)
        fold_anim(m.parts['Shin' + label], 'rx', 88)
        fold_anim(m.parts['Foot' + label], 'rx', -44)
    fold_anim(arm_r, 'rx', -24)
    fold_anim(arm_l, 'rx', -48)
    fold_anim(yaw, 'rz', -14)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='scout',
        build_fn=build_scout,
        theme=SCOUT_THEME,
        accent_cfg=JET_ACCENT,
        ref_image=REF_IMAGE,
        light_scale=1.8,
        cam_views=[('hero', (.56, -1, .34)), ('front', (0, -1, .04)),
                   ('side', (-1, 0, .04)), ('back', (0, 1, .04))],
    )