"""Standalone factory unit: Vanguard Trooper (Unit 04 - Melee & Shock Mech).
Strictly aligned to 'Vanguard Trooper ... 3d.png'.
Factory infantry scale (~2.25m tall) with bipedal IK sprint, Energy Sword slash,
and translucent polygonal Energy Shield.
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

# Clean ceramic-white, royal-blue knight trim & luminous cyan plasma energy
VANGUARD_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .070, .112),
    'steel': (.17, .23, .31),
    'silver': (.42, .50, .59),
    'bone': (.84, .88, .92),
    'team': (.03, .25, .86),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: translucent glowing cyan plasma for BOTH Energy Sword & Energy Shield
ENERGY_ACCENT = {
    'name': 'BS_Energy',
    'color': (.16, .94, 1.0),
    'metal': .05,
    'rough': .10,
    'alpha': .52,
    'emission': 2.8,
}
REF_IMAGE = 'Vanguard Trooper — Lính Tiên Phong Melee & Shock Mech — đột kích cận chiến trang bị kiếm năng lượng và khiên năng lượng 3d.png'


# ---------------------------------------------------------------------------
# Athletic Infantry-Scale Bipedal IK Legs (~2.25m overall mech height)
# ---------------------------------------------------------------------------

def build_infantry_leg(m, parent, side, label, phase):
    """Scaled athletic mecha-infantry leg with crisp two-link IK sprint cycle."""
    s = side  # -1 = Right leg, +1 = Left leg
    hip = (s * .22, 0.0, 1.12)
    knee = (s * .25, -.10, .64)
    foot = (s * .28, .01, .13)
    x, y, z = hip
    i, j, k = knee
    a, b, c = foot

    thigh = m.part('Thigh' + label, parent, hip)
    shin = m.part('Shin' + label, thigh, knee)
    sole = m.part('Foot' + label, shin, foot)

    # Thigh structure & layered white knight armor
    thigh.rod(DARK, hip, knee, .082, 8, .072)
    mx, my, mz = (x + i) * .5, (y + j) * .5, (z + k) * .5
    slab(thigh, BONE, (mx, my - .02, mz + .02), (.175, .20, .39), rot=(-10, -s * 4, 0),
         chamfer=.036, taper=(.88, .92))
    slab(thigh, BONE, (mx + s * .07, my + .01, mz + .03), (.075, .17, .32), rot=(-10, -s * 8, 0),
         chamfer=.018, level=1)
    slab(thigh, DARK, (mx, my + .08, mz - .02), (.12, .08, .28), rot=(-10, 0, 0),
         chamfer=.015, level=1)
    thigh.hub(x + s * .09, y, z, .082, s, 1)

    # Knee armor (royal-blue cap) & athletic shin greave
    shin.rod(INK, knee, foot, .076, 8, .064)
    shin.hub(i + s * .095, j, k, .088, s)
    shin.hub(i - s * .088, j, k, .072, -s, 1)
    slab(shin, TEAM, (i, j - .10, k + .03), (.14, .09, .18), rot=(16, 0, 0),
         chamfer=.028, taper=(.80, .86))
    slab(shin, BONE, (i, j - .07, k - .07), (.145, .095, .12), rot=(-10, 0, 0),
         chamfer=.022, level=1)

    sx, sy, sz = (i + a) * .5, (j + b) * .5, (k + c) * .5
    slab(shin, BONE, (sx, sy - .015, sz + .01), (.195, .225, .42), rot=(10, -s * 3, 0),
         chamfer=.042, taper=(.86, .90))
    slab(shin, BONE, (sx + s * .08, sy + .015, sz - .02), (.085, .20, .37), rot=(10, -s * 6, 0),
         chamfer=.022, level=1)
    slab(shin, TEAM, (a, b - .075, c + .085), (.175, .115, .115), rot=(18, 0, 0), chamfer=.022)
    slab(shin, DARK, (sx, sy + .11, sz + .03), (.125, .095, .28), rot=(12, 0, 0),
         chamfer=.020, level=1)
    slab(shin, LAMP, (sx, sy - .12, sz - .04), (.055, .022, .042), rot=(10, 0, 0), level=0)

    # Grounded Armored Boot (bottom touches z = 0.00 cleanly)
    sole.box(INK, (a, b - .03, .035), (.23, .40, .07), .04)
    slab(sole, BONE, (a, b - .09, .085), (.195, .27, .095), rot=(12, 0, 0),
         chamfer=.036, taper=(.84, .88))
    slab(sole, TEAM, (a, b - .20, .062), (.155, .145, .075), rot=(22, 0, 0),
         chamfer=.026, taper=(.78, .82))
    slab(sole, BONE, (a, b + .125, .072), (.165, .145, .082), rot=(-16, 0, 0), chamfer=.026)
    slab(sole, TEAM, (a, b + .175, .048), (.125, .085, .056), rot=(-12, 0, 0), chamfer=.016, level=1)
    sole.hub(a + s * .10, b + .01, c, .068, s, 1)

    # Two-link IK fast sprint walk cycle
    d1 = sqrt((j - y) ** 2 + (k - z) ** 2)
    d2 = sqrt((b - j) ** 2 + (c - k) ** 2)
    t1, t2 = atan2(j - y, z - k), atan2(b - j, k - c)
    direction = 1 if t1 > t2 else -1
    keys = [[], [], []]
    for n in range(25):
        t = n / 24
        u = (t + phase) % 1
        dy = b - y + .125 * (4 * u - 1 if u < .5 else cos((u - .5) * 2 * pi))
        dz = z - c - (.080 * sin((u - .5) * 2 * pi) ** 2 if u > .5 else 0)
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
# Vanguard Trooper Body, Knight Tassets, Helmet & Compact Thruster Pack
# ---------------------------------------------------------------------------

def build_vanguard_body(m):
    """Build sleek armored knight-mecha body matching Front / Side / Back views."""
    # 1. Pelvis, Armored Knight Loincloth & Flanking Hip Tassets
    hips = m.part('Pelvis', m.root, (0, 0, 1.12))
    hips.box(DARK, (0, 0, 1.13), (.44, .26, .17), .05)
    # Front royal-blue & white knight center tasset skirt (Front & Side Views)
    slab(hips, TEAM, (0, -.145, 1.01), (.18, .085, .30), rot=(-10, 0, 0),
         chamfer=.03, taper=(.72, .86))
    slab(hips, BONE, (0, -.165, 1.12), (.14, .065, .10), rot=(-10, 0, 0), chamfer=.02, level=1)
    # Rear armor skirt plate (Back View)
    slab(hips, TEAM, (0, .145, 1.03), (.20, .085, .26), rot=(10, 0, 0), chamfer=.03, taper=(.76, .88))
    slab(hips, BONE, (0, .155, 1.13), (.26, .08, .12), rot=(10, 0, 0), chamfer=.03, level=1)
    for s in (-1, 1):
        # Twin layered white-and-blue armored hip skirt tassets draping over upper thighs
        slab(hips, BONE, (s * .16, -.12, 1.06), (.145, .07, .22), rot=(-14, -s * 12, s * 14),
             chamfer=.025, level=1)
        slab(hips, TEAM, (s * .27, .01, 1.05), (.095, .22, .24), rot=(0, -s * 16, 0), chamfer=.025)
        slab(hips, BONE, (s * .28, .01, 1.13), (.11, .23, .11), rot=(0, -s * 16, 0), chamfer=.025, level=1)
    # Segmented dark mechanical waist abdomen
    hips.shell(DARK, [(-.13, 0, 1.29, .26, .22), (0.0, 0, 1.30, .30, .23), (.13, 0, 1.29, .27, .21)])
    slab(hips, BONE, (0, -.13, 1.33), (.24, .09, .10), rot=(-6, 0, 0), chamfer=.02, level=1)

    build_infantry_leg(m, hips, -1, 'R', 0.0)
    build_infantry_leg(m, hips, 1, 'L', 0.5)

    # 2. Upper Torso & Clean Knight Breastplate (GroundYaw -> GroundPitch)
    yaw, pitch = m.gun(hips, 'Ground', (0, 0, 1.38))
    yaw.shell(DARK, [(-.19, 0, 1.54, .40, .32), (-.03, 0, 1.58, .62, .40),
                     (.19, 0, 1.57, .55, .38), (.26, 0, 1.56, .38, .28)])
    # Clean ceramic-white layered knight cuirass breastplate (matches Vanguard_3d.png!)
    slab(yaw, BONE, (0, -.17, 1.58), (.46, .20, .26), rot=(12, 0, 0),
         chamfer=.05, taper=(.88, .92))
    slab(yaw, BONE, (0, -.19, 1.46), (.34, .16, .12), rot=(-10, 0, 0), chamfer=.03, level=1)
    slab(yaw, TEAM, (0, -.17, 1.71), (.28, .12, .10), rot=(20, 0, 0), chamfer=.025)
    for s in (-1, 1):
        slab(yaw, BONE, (s * .21, -.13, 1.58), (.22, .19, .24), rot=(10, s * 10, -s * 16),
             chamfer=.035, level=1)
        slab(yaw, TEAM, (s * .22, -.05, 1.74), (.17, .24, .08), rot=(8, s * 14, 0),
             chamfer=.02, level=1)
        # Front circular blue-and-dark shoulder joint discs (Front View)
        yaw.rod(DARK, (s * .34, -.12, 1.62), (s * .36, -.19, 1.62), .075, 10, .068, level=1)
        yaw.rod(TEAM, (s * .35, -.17, 1.62), (s * .36, -.21, 1.62), .052, 8, .048, level=1)
    yaw.box(DARK, (0, -.02, 1.75), (.18, .18, .12), .04)

    # Compact Armored Infantry Thruster Pack (Back & Side Views — clean, no bulky Titan wings!)
    yaw.box(BONE, (0, .28, 1.58), (.46, .22, .38), .05, bevel=.02)
    yaw.box(TEAM, (0, .32, 1.69), (.34, .18, .13), .035, level=1)
    yaw.box(DARK, (0, .38, 1.49), (.22, .10, .16), .03, level=1)
    yaw.box(LAMP, (0, .43, 1.49), (.12, .025, .055), level=0)
    for s in (-1, 1):
        yaw.box(DARK, (s * .17, .38, 1.61), (.09, .08, .14), .02, level=1)
        yaw.rod(DARK, (s * .13, .28, 1.42), (s * .16, .37, 1.32), .068, 8, .082, level=1)
        yaw.rod(LAMP, (s * .15, .36, 1.33), (s * .17, .39, 1.30), .048, 6, .036, level=0)

    # 3. Sleek Vanguard Knight Helmet with Glowing Cyan Visor & Twin V-Horns
    head = m.part('Head', yaw, (0, -.02, 1.78))
    head.rod(DARK, (0, -.02, 1.75), (0, -.02, 1.84), .068, 8)
    head.shell(BONE, [(-.16, 0, 1.90, .13, .16), (-.07, 0, 1.92, .25, .23),
                      (.09, 0, 1.93, .24, .22), (.16, 0, 1.92, .16, .15)], .11)
    head.box(INK, (0, -.13, 1.90), (.18, .065, .085), .015)
    # Sharp glowing cyan knight visor eyes
    for s in (-1, 1):
        slab(head, LAMP, (s * .048, -.158, 1.91), (.075, .025, .028), rot=(0, -s * 14, -s * 14))
    slab(head, BONE, (0, -.135, 1.845), (.11, .085, .085), rot=(-14, 0, 0),
         chamfer=.02, taper=(.72, .85))
    # Royal-blue center forehead crest ridge
    slab(head, TEAM, (0, -.10, 1.99), (.075, .18, .06), rot=(12, 0, 0), chamfer=.015)
    slab(head, LAMP, (0, -.16, 1.97), (.035, .035, .055), rot=(18, 0, 0), level=0)
    # Twin V-shaped sharp white brow antennae + swept side ear blades (Front / Side / Back)
    for s in (-1, 1):
        head.rod(BONE, (s * .075, -.11, 1.97), (s * .175, -.05, 2.22), .032, 6, .007)
        head.hub(s * .135, -.01, 1.90, .056, s, 1)
        head.rod(BONE, (s * .125, -.01, 1.92), (s * .235, .12, 2.15), .028, 6, .007, level=1)

    # 4. Armored Knight Shoulders (Pauldrons) & Articulated Arms
    arm_r = m.part('ArmR', pitch, (-.44, 0.0, 1.64))
    arm_l = m.part('ArmL', pitch, (.44, 0.0, 1.64))
    for arm, s in ((arm_r, -1), (arm_l, 1)):
        # Layered domed white & royal-blue knight pauldrons (mounted directly on Arm!)
        slab(arm, DARK, (s * .49, 0.0, 1.64), (.24, .30, .18), rot=(0, -s * 16, 0), chamfer=.04)
        slab(arm, BONE, (s * .54, 0.0, 1.70), (.32, .34, .14), rot=(0, -s * 22, 0),
             chamfer=.045, taper=(.86, .92))
        slab(arm, TEAM, (s * .58, 0.0, 1.76), (.26, .30, .055), rot=(0, -s * 22, 0),
             chamfer=.025, level=1)
        slab(arm, TEAM, (s * .65, 0.0, 1.59), (.10, .28, .12), rot=(0, -s * 18, 0),
             chamfer=.02, level=1)
        # Upper arm & elbow joint
        arm.rod(DARK, (s * .46, 0.0, 1.61), (s * .50, .01, 1.34), .072, 8, .062)
        slab(arm, BONE, (s * .49, -.01, 1.47), (.135, .145, .23), rot=(0, -s * 6, 0), chamfer=.026)
        arm.hub(s * .555, .01, 1.33, .062, s, 1)

    # Right Forearm (sloped forward-down for ready sword grip)
    arm_r.rod(DARK, (-.50, .01, 1.33), (-.54, -.21, 1.13), .066, 8, .058)
    slab(arm_r, BONE, (-.52, -.10, 1.23), (.155, .165, .29), rot=(-46, 6, 0), chamfer=.032)
    slab(arm_r, TEAM, (-.535, -.16, 1.18), (.165, .175, .085), rot=(-46, 6, 0), chamfer=.02, level=1)
    arm_r.box(DARK, (-.54, -.24, 1.12), (.105, .105, .105), .022)

    # Left Forearm (angled for Energy Shield carriage)
    arm_l.rod(DARK, (.50, .01, 1.33), (.53, -.10, 1.05), .066, 8, .058)
    slab(arm_l, BONE, (.515, -.045, 1.19), (.155, .165, .29), rot=(-20, -5, 0), chamfer=.032)
    slab(arm_l, TEAM, (.525, -.075, 1.11), (.165, .175, .085), rot=(-20, -5, 0), chamfer=.02, level=1)
    arm_l.box(DARK, (.53, -.11, 1.01), (.105, .105, .105), .022)

    return {'hips': hips, 'yaw': yaw, 'pitch': pitch, 'head': head, 'arm_r': arm_r, 'arm_l': arm_l}


# ---------------------------------------------------------------------------
# Vanguard Weapons: Translucent Plasma Shock Sword & Polygonal Energy Shield
# ---------------------------------------------------------------------------

def build_energy_sword(m, arm_r):
    """Sci-Fi Plasma Shock Sword in Right Fist (-X), matching Detail Breakdown bottom right."""
    p_grip = Vector((-.545, -.245, 1.115))
    # Blade points forward (-Y), downward (-Z), and slightly outward (-X) — zero floor clipping!
    u_blade = Vector((-.16, -.78, -.605)).normalized()
    # Keep flat width of the blade facing cleanly outward-up for dramatic silhouette in 3/4 view
    wide_hint = Vector((-.15, -.60, .78))
    e_wide = (wide_hint - u_blade * wide_hint.dot(u_blade)).normalized()
    e_thick = u_blade.cross(e_wide).normalized()

    sword = m.part('ShockSword', arm_r, tuple(p_grip))

    # 1. Ribbed Handle & Pommel Cap behind fist
    p_pom = p_grip - u_blade * .24
    sword.rod(DARK, tuple(p_pom), tuple(p_grip + u_blade * .14), .036, 8, .036)
    sword.rod(STEEL, tuple(p_pom - u_blade * .04), tuple(p_pom + u_blade * .02), .050, 8, .042, level=1)
    for k in range(3):
        q = p_pom + u_blade * (.05 + k * .055)
        sword.rod(STEEL, tuple(q), tuple(q + u_blade * .02), .040, 8, .040, level=0)

    # 2. Heavy Sci-Fi Plasma Emitter Hilt Housing with Glowing Cyan Capacitor Core
    p_hilt = p_grip + u_blade * .28
    oriented_prism(
        sword, DARK, p_hilt, e_wide, e_thick, u_blade,
        [(-.17, .12, .10), (-.08, .17, .125), (.12, .16, .115), (.21, .11, .085)],
        chamfer_ratio=.18)
    oriented_prism(
        sword, STEEL, p_hilt + u_blade * .02, e_wide, e_thick, u_blade,
        [(-.12, .185, .072), (.12, .175, .068)], chamfer_ratio=.14, level=1)
    # Recessed glowing cyan plasma capacitor bar on both flanks of hilt
    oriented_prism(
        sword, LAMP, p_hilt + u_blade * .01, e_wide, e_thick, u_blade,
        [(-.09, .062, .135), (.09, .062, .135)], chamfer_ratio=0.0, level=1)
    # Twin forward armored emitter prongs framing the blade base
    for sw in (-1, 1):
        pr_c = p_hilt + u_blade * .21 + e_wide * (sw * .068)
        oriented_prism(
            sword, TEAM, pr_c, e_wide, e_thick, u_blade,
            [(-.08, .052, .068), (.06, .042, .054), (.12, .016, .026)],
            chamfer_ratio=.14, level=1)

    # 3. Translucent Glowing Cyan Faceted Plasma Blade (+0.78m long!)
    p_mid = p_grip + u_blade * .86
    # Outer translucent crystalline plasma energy blade (BS_Energy)
    oriented_prism(
        sword, ACCENT, p_mid, e_wide, e_thick, u_blade,
        [(-.40, .065, .026), (-.24, .185, .038), (.10, .145, .032), (.40, .012, .010)],
        chamfer_ratio=.12)
    # Intense solid bright-cyan inner plasma core spine (LAMP)
    oriented_prism(
        sword, LAMP, p_mid - u_blade * .04, e_wide, e_thick, u_blade,
        [(-.36, .036, .044), (-.18, .068, .048), (.12, .048, .038), (.30, .010, .016)],
        chamfer_ratio=0.0, level=1)

    # Melee hit/impact reference marker at tip of energy blade
    m.part('MeleeTip', sword, tuple(p_grip + u_blade * 1.26))
    return sword


def build_energy_shield(m, arm_l):
    """Translucent Polygonal Knight Energy Shield mounted on Left Forearm (+X)."""
    # Left forearm midpoint is (+0.515, -0.045, 1.19), sloped ~20 deg forward-down.
    pivot = (.65, -.07, 1.17)
    c_sh = Vector(pivot)
    shield = m.part('EnergyShield', arm_l, pivot)

    # Orthonormal basis aligned seamlessly to outer left forearm slope
    e_up = Vector((-.05, .32, .946)).normalized()
    out_hint = Vector((.93, -.36, 0.0))
    e_out = (out_hint - e_up * out_hint.dot(e_up)).normalized()
    e_wide = e_up.cross(e_out).normalized()

    # Solid mounting bracket clamping projector hub directly onto Left Forearm armor
    shield.rod(DARK, (.53, -.06, 1.18), tuple(c_sh - e_out * .02), .068, 8, .058)

    # 1. Central Dark Armored Hexagonal Shield Projector Hub (Detail Breakdown middle right)
    oriented_prism(
        shield, DARK, c_sh, e_wide, e_out, e_up,
        [(-.20, .13, .068), (-.06, .22, .080), (.14, .21, .078), (.22, .11, .064)],
        chamfer_ratio=.22)
    oriented_prism(
        shield, STEEL, c_sh + e_out * .036, e_wide, e_out, e_up,
        [(-.15, .09, .036), (-.04, .165, .044), (.11, .16, .042), (.17, .08, .032)],
        chamfer_ratio=.20, level=1)
    # Glowing cyan inner hexagonal energy emitter line on projector face
    oriented_prism(
        shield, LAMP, c_sh + e_out * .058, e_wide, e_out, e_up,
        [(-.10, .045, .018), (.0, .095, .022), (.10, .045, .018)],
        chamfer_ratio=.18, level=0)

    # 2. Large Translucent Glowing Cyan Polygonal Energy Barrier (BS_Energy, ~0.94m x 0.56m!)
    oriented_prism(
        shield, ACCENT, c_sh + e_out * .022, e_wide, e_out, e_up,
        [(-.44, .18, .026), (-.26, .48, .034), (.26, .54, .034), (.44, .26, .026)],
        chamfer_ratio=.20)
    # Notched top & bottom crystal knight-shield flare points (Detail Breakdown middle right)
    for s in (-1, 1):
        oriented_prism(
            shield, ACCENT, c_sh + e_wide * (s * .13) + e_up * .44 + e_out * .022,
            e_wide, e_out, e_up,
            [(-.04, .14, .028), (.07, .09, .022), (.11, .03, .016)],
            chamfer_ratio=.14, level=1)
        oriented_prism(
            shield, ACCENT, c_sh + e_wide * (s * .11) - e_up * .44 + e_out * .022,
            e_wide, e_out, e_up,
            [(-.10, .03, .016), (-.04, .09, .022), (.04, .13, .028)],
            chamfer_ratio=.14, level=1)

    # Crisp glowing cyan holographic perimeter frame rails around the energy barrier (LOD 0-1)
    for s in (-1, 1):
        p_t = c_sh + e_wide * (s * .23) + e_up * .26 + e_out * .040
        p_b = c_sh + e_wide * (s * .21) - e_up * .26 + e_out * .040
        p_top = c_sh + e_wide * (s * .11) + e_up * .47 + e_out * .040
        p_bot = c_sh + e_wide * (s * .09) - e_up * .46 + e_out * .040
        shield.rod(LAMP, tuple(p_t), tuple(p_b), .012, 4, .012, level=1)
        shield.rod(LAMP, tuple(p_t), tuple(p_top), .011, 4, .009, level=0)
        shield.rod(LAMP, tuple(p_b), tuple(p_bot), .011, 4, .009, level=0)

    return shield


# ---------------------------------------------------------------------------
# Main Vanguard Trooper Assembly & Fierce Melee Shock Animations
# ---------------------------------------------------------------------------

def build_vanguard(lod):
    m = Model('Vanguard', 4, lod)
    rig = build_vanguard_body(m)
    hips, yaw, head, arm_r, arm_l = (
        rig['hips'], rig['yaw'], rig['head'], rig['arm_r'], rig['arm_l']
    )

    sword = build_energy_sword(m, arm_r)
    shield = build_energy_shield(m, arm_l)

    # --- 1. Idle & High-Speed Melee Sprint (strictly 1 axis per part per clip) ---
    waves(hips, 'idle_loop', 'z', .014)
    waves(head, 'idle_loop', 'rz', 10)
    waves(arm_r, 'idle_loop', 'rx', 3.5)
    waves(arm_l, 'idle_loop', 'rx', -3.0)

    hips.motion('move_loop', 'z', [(k / 8, .036 * abs(sin(k * pi / 4))) for k in range(9)])
    waves(head, 'move_loop', 'z', .012, 0, 2)
    # Forward aggressive melee sprint stance: sword arm swings ready, shield arm holds forward
    arm_r.motion('move_loop', 'rx', [(0, 10), (.25, -4), (.50, 10), (.75, 22), (1, 10)])
    arm_l.motion('move_loop', 'rx', [(0, -28), (.25, -36), (.50, -28), (.75, -20), (1, -28)])

    # --- 2. Fierce Melee Shock-Blade Cleave (fire_ground) ---
    # Wind-up high overhead (-118 deg) -> explosive downward-forward slash (-20 deg) while bracing shield!
    arm_r.motion('fire_ground', 'rx', [(0, 0), (.20, -118), (.46, -18), (.78, -8), (1, 0)])
    sword.motion('fire_ground', 'rx', [(0, 0), (.20, -24), (.46, 22), (.80, 6), (1, 0)])
    arm_l.motion('fire_ground', 'rx', [(0, 0), (.18, -54), (.62, -50), (1, 0)])
    shield.motion('fire_ground', 'ry', [(0, 0), (.18, -22), (.62, -18), (1, 0)])
    yaw.motion('fire_ground', 'rz', [(0, 0), (.20, -22), (.46, 28), (.82, 6), (1, 0)])

    # --- 3. Phalanx Shock-Shield Guard Stance (deploy / fold) ---
    fold_anim(hips, 'z', -.18)
    for label in ('R', 'L'):
        fold_anim(m.parts['Thigh' + label], 'rx', -26)
        fold_anim(m.parts['Shin' + label], 'rx', 52)
        fold_anim(m.parts['Foot' + label], 'rx', -26)
    fold_anim(arm_l, 'rx', -62)
    fold_anim(shield, 'ry', -28)
    fold_anim(arm_r, 'rx', -34)
    fold_anim(sword, 'rx', -18)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='vanguard',
        build_fn=build_vanguard,
        theme=VANGUARD_THEME,
        accent_cfg=ENERGY_ACCENT,
        ref_image=REF_IMAGE,
        light_scale=1.8,
        cam_views=[('hero', (.56, -1, .34)), ('front', (0, -1, .04)),
                   ('side', (-1, 0, .04)), ('back', (0, 1, .04))],
    )