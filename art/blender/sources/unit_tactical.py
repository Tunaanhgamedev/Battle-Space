"""Standalone factory unit: Tactical Commander (Unit 05 - Command & Elite Mech).
Strictly aligned to 'Tactical Commander ... 3d.png'.
Factory infantry scale (~2.30m tall) — NOT a Titan and NOT the HQ Commander!
Default slug is 'tactical' so it NEVER overwrites 'commander_lod0..2.glb'.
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

# Elite Officer palette: ceramic white, royal navy blue, cyan optics + metallic gold trim
TACTICAL_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .110),
    'steel': (.17, .22, .30),
    'silver': (.44, .52, .61),
    'bone': (.84, .88, .92),
    'team': (.03, .23, .82),
    'lamp': (.05, .95, 1.0),
}
OFFICER_GOLD = {
    'name': 'BS_Gold',
    'color': (.95, .72, .18),
    'metal': .82,
    'rough': .22,
    'alpha': 1.0,
    'emission': 0.0,
}
REF_IMAGE = 'Tactical Commander — Chỉ Huy Chiến Thuật Command & Elite Mech — đơn vị chỉ huy tinh nhuệ trang bị súng trường chiến thuật và balo radar 3d.png'


# ---------------------------------------------------------------------------
# Elite Infantry-Scale Bipedal IK Legs (Gold Officer Trim)
# ---------------------------------------------------------------------------

def build_officer_leg(m, parent, side, label, phase):
    """Factory infantry-scale leg (~2.30m unit height) with officer gold knee & shin trims."""
    s = side  # -1 = Right leg, +1 = Left leg
    hip = (s * .22, 0.0, 1.14)
    knee = (s * .25, -.10, .65)
    foot = (s * .28, .01, .13)
    x, y, z = hip
    i, j, k = knee
    a, b, c = foot

    thigh = m.part('Thigh' + label, parent, hip)
    shin = m.part('Shin' + label, thigh, knee)
    sole = m.part('Foot' + label, shin, foot)

    # Thigh armor
    thigh.rod(DARK, hip, knee, .082, 8, .072)
    mx, my, mz = (x + i) * .5, (y + j) * .5, (z + k) * .5
    slab(thigh, BONE, (mx, my - .02, mz + .02), (.175, .20, .40), rot=(-10, -s * 4, 0),
         chamfer=.036, taper=(.88, .92))
    slab(thigh, BONE, (mx + s * .07, my + .01, mz + .03), (.075, .17, .32), rot=(-10, -s * 8, 0),
         chamfer=.018, level=1)
    slab(thigh, DARK, (mx, my + .08, mz - .02), (.12, .08, .28), rot=(-10, 0, 0),
         chamfer=.015, level=1)
    thigh.hub(x + s * .09, y, z, .082, s, 1)

    # Knee armor (white core + officer gold rim trim matching Front & Side views)
    shin.rod(INK, knee, foot, .076, 8, .064)
    shin.hub(i + s * .095, j, k, .088, s)
    shin.hub(i - s * .088, j, k, .072, -s, 1)
    slab(shin, BONE, (i, j - .10, k + .03), (.14, .09, .18), rot=(16, 0, 0),
         chamfer=.028, taper=(.80, .86))
    slab(shin, ACCENT, (i, j - .12, k - .04), (.145, .045, .042), rot=(12, 0, 0),
         chamfer=.012, level=1)
    slab(shin, BONE, (i, j - .07, k - .08), (.145, .095, .11), rot=(-10, 0, 0),
         chamfer=.022, level=1)

    # Athletic shin greave with royal-blue & gold officer accents
    sx, sy, sz = (i + a) * .5, (j + b) * .5, (k + c) * .5
    slab(shin, BONE, (sx, sy - .015, sz + .01), (.195, .225, .43), rot=(10, -s * 3, 0),
         chamfer=.042, taper=(.86, .90))
    slab(shin, BONE, (sx + s * .08, sy + .015, sz - .02), (.085, .20, .38), rot=(10, -s * 6, 0),
         chamfer=.022, level=1)
    slab(shin, TEAM, (a, b - .075, c + .085), (.175, .115, .115), rot=(18, 0, 0), chamfer=.022)
    slab(shin, ACCENT, (sx, sy - .12, sz + .06), (.075, .026, .12), rot=(10, 0, 0), level=0)
    slab(shin, DARK, (sx, sy + .11, sz + .03), (.125, .095, .28), rot=(12, 0, 0),
         chamfer=.020, level=1)

    # Grounded Armored Officer Boot
    sole.box(INK, (a, b - .03, .035), (.23, .40, .07), .04)
    slab(sole, BONE, (a, b - .09, .085), (.195, .27, .095), rot=(12, 0, 0),
         chamfer=.036, taper=(.84, .88))
    slab(sole, TEAM, (a, b - .20, .062), (.155, .145, .075), rot=(22, 0, 0),
         chamfer=.026, taper=(.78, .82))
    slab(sole, BONE, (a, b + .125, .072), (.165, .145, .082), rot=(-16, 0, 0), chamfer=.026)
    slab(sole, TEAM, (a, b + .175, .048), (.125, .085, .056), rot=(-12, 0, 0), chamfer=.016, level=1)
    sole.hub(a + s * .10, b + .01, c, .068, s, 1)

    # Two-link IK tactical stride cycle
    d1 = sqrt((j - y) ** 2 + (k - z) ** 2)
    d2 = sqrt((b - j) ** 2 + (c - k) ** 2)
    t1, t2 = atan2(j - y, z - k), atan2(b - j, k - c)
    direction = 1 if t1 > t2 else -1
    keys = [[], [], []]
    for n in range(25):
        t = n / 24
        u = (t + phase) % 1
        dy = b - y + .120 * (4 * u - 1 if u < .5 else cos((u - .5) * 2 * pi))
        dz = z - c - (.074 * sin((u - .5) * 2 * pi) ** 2 if u > .5 else 0)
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
# Officer Body, Gold-Trimmed Cape & Tassets, Crown Helmet & Radar Backpack
# ---------------------------------------------------------------------------

def build_tactical_body(m):
    """Build Tactical Commander infantry chassis, gold-trimmed cloak & officer helmet."""
    # 1. Pelvis, Gold-Trimmed Officer Tassets, Pouches & Split Officer Cloak
    hips = m.part('Pelvis', m.root, (0, 0, 1.14))
    hips.box(DARK, (0, 0, 1.15), (.44, .26, .17), .05)
    # Front white-and-gold officer groin plate (Front View)
    slab(hips, BONE, (0, -.145, 1.06), (.17, .085, .24), rot=(-10, 0, 0),
         chamfer=.03, taper=(.72, .86))
    slab(hips, ACCENT, (0, -.162, 1.00), (.15, .04, .045), rot=(-10, 0, 0), chamfer=.01, level=1)
    # Rear royal-blue coat-tail tab with metallic gold border (Back View)
    slab(hips, TEAM, (0, .148, 1.01), (.24, .08, .32), rot=(12, 0, 0), chamfer=.03, taper=(.76, .90))
    slab(hips, ACCENT, (0, .168, .88), (.22, .038, .042), rot=(12, 0, 0), chamfer=.01, level=1)
    slab(hips, BONE, (0, .156, 1.15), (.28, .08, .12), rot=(10, 0, 0), chamfer=.03, level=1)

    capes = []
    for s, slabel in ((-1, 'R'), (1, 'L')):
        # Royal-blue hip skirt tassets rimmed in officer gold + tactical ammo pouch
        slab(hips, TEAM, (s * .16, -.12, 1.05), (.15, .07, .24), rot=(-14, -s * 12, s * 14),
             chamfer=.025, level=1)
        slab(hips, ACCENT, (s * .16, -.14, .95), (.14, .035, .038), rot=(-14, -s * 12, s * 14), level=0)
        slab(hips, TEAM, (s * .275, .02, 1.02), (.10, .24, .28), rot=(0, -s * 16, 0), chamfer=.025)
        slab(hips, ACCENT, (s * .315, .02, .91), (.045, .24, .038), rot=(0, -s * 16, 0), level=1)
        # Tactical side belt pouch (Side & Back Views)
        hips.box(DARK, (s * .29, -.03, 1.07), (.08, .11, .14), .02, level=1)

        # Flowing Split Officer Half-Cape Panels (swept clear behind legs so zero leg clipping!)
        c_piv = (s * .24, .16, 1.10)
        cape = m.part('Cape' + slabel, hips, c_piv)
        c_top = Vector((s * .24, .17, 1.10))
        c_bot = Vector((s * .45, .36, .34))
        e_len = (c_bot - c_top).normalized()
        c_len = (c_bot - c_top).length
        w_hint = Vector((s * .30, -.95, 0.0))
        e_wide = (w_hint - e_len * w_hint.dot(e_len)).normalized()
        e_thick = e_len.cross(e_wide).normalized()
        c_mid = (c_top + c_bot) * .5
        # Main royal-blue armored fabric cape panel
        oriented_prism(cape, TEAM, c_mid, e_wide, e_thick, e_len,
                       [(-c_len * .50, .22, .036), (c_len * .20, .32, .032), (c_len * .50, .36, .024)],
                       chamfer_ratio=.10)
        # Officer metallic gold hem & outer border trim!
        oriented_prism(cape, ACCENT, c_bot - e_len * .03, e_wide, e_thick, e_len,
                       [(-.035, .36, .034), (.035, .37, .028)], chamfer_ratio=.08, level=1)
        oriented_prism(cape, ACCENT, c_mid + e_wide * (s * .14), e_wide, e_thick, e_len,
                       [(-c_len * .46, .038, .042), (c_len * .46, .040, .034)], chamfer_ratio=0.0, level=0)
        capes.append((cape, s))

    # Segmented dark waist abdomen
    hips.shell(DARK, [(-.13, 0, 1.31, .26, .22), (0.0, 0, 1.32, .30, .23), (.13, 0, 1.31, .27, .21)])
    slab(hips, BONE, (0, -.13, 1.35), (.24, .09, .10), rot=(-6, 0, 0), chamfer=.02, level=1)

    build_officer_leg(m, hips, -1, 'R', 0.0)
    build_officer_leg(m, hips, 1, 'L', 0.5)

    # 2. Upper Torso, Officer Gorget & Glowing Central Arc Core (GroundYaw -> GroundPitch)
    yaw, pitch = m.gun(hips, 'Ground', (0, 0, 1.40))
    yaw.shell(DARK, [(-.19, 0, 1.56, .40, .32), (-.03, 0, 1.60, .62, .40),
                     (.19, 0, 1.59, .55, .38), (.26, 0, 1.58, .38, .28)])
    slab(yaw, BONE, (0, -.17, 1.60), (.46, .20, .26), rot=(12, 0, 0),
         chamfer=.05, taper=(.88, .92))
    # Royal-blue officer gorget collar rimmed with metallic gold
    slab(yaw, TEAM, (0, -.17, 1.73), (.34, .14, .12), rot=(20, 0, 0), chamfer=.03)
    slab(yaw, ACCENT, (0, -.21, 1.69), (.30, .06, .04), rot=(20, 0, 0), chamfer=.01, level=1)
    # Glowing cyan central chest Arc Core
    yaw.rod(TEAM, (0, -.23, 1.56), (0, -.28, 1.56), .095, 6, .085)
    yaw.rod(LAMP, (0, -.27, 1.56), (0, -.305, 1.56), .068, 6, .060)
    for s in (-1, 1):
        slab(yaw, BONE, (s * .21, -.13, 1.60), (.22, .19, .24), rot=(10, s * 10, -s * 16),
             chamfer=.035, level=1)
        slab(yaw, TEAM, (s * .22, -.05, 1.76), (.17, .24, .08), rot=(8, s * 14, 0),
             chamfer=.02, level=1)
        # Officer chest medal/clasp & circular gold-rimmed shoulder joints
        yaw.rod(DARK, (s * .34, -.12, 1.64), (s * .36, -.19, 1.64), .075, 10, .068, level=1)
        yaw.rod(ACCENT, (s * .35, -.17, 1.64), (s * .36, -.21, 1.64), .054, 8, .048, level=1)
    yaw.box(DARK, (0, -.02, 1.77), (.18, .18, .12), .04)

    # 3. Officer Crown Helmet (Detail Breakdown middle right: Golden V-Crest + Dual Antennae)
    head = m.part('Head', yaw, (0, -.02, 1.80))
    head.rod(DARK, (0, -.02, 1.77), (0, -.02, 1.86), .068, 8)
    head.shell(BONE, [(-.16, 0, 1.92, .13, .16), (-.07, 0, 1.94, .25, .23),
                      (.09, 0, 1.95, .24, .22), (.16, 0, 1.94, .16, .15)], .11)
    head.box(INK, (0, -.13, 1.92), (.18, .065, .085), .015)
    # Sharp glowing cyan officer visor eyes
    for s in (-1, 1):
        slab(head, LAMP, (s * .048, -.158, 1.93), (.075, .025, .028), rot=(0, -s * 14, -s * 14))
    slab(head, BONE, (0, -.135, 1.865), (.11, .085, .085), rot=(-14, 0, 0),
         chamfer=.02, taper=(.72, .85))
    slab(head, ACCENT, (0, -.162, 1.855), (.065, .035, .032), rot=(-14, 0, 0), level=0)

    # Iconic Metallic Gold V-Brow Officer Crown + Glowing Cyan Forehead Diamond!
    slab(head, ACCENT, (0, -.155, 1.98), (.20, .06, .055), rot=(16, 0, 0), chamfer=.015)
    slab(head, LAMP, (0, -.168, 1.99), (.045, .035, .065), rot=(18, 0, 0), level=1)
    slab(head, TEAM, (0, -.02, 2.04), (.07, .24, .055), rot=(-8, 0, 0), chamfer=.015, level=1)
    for s in (-1, 1):
        # Gold brow crown wings flaring up-outward
        head.rod(ACCENT, (s * .04, -.15, 1.98), (s * .14, -.12, 2.04), .028, 6, .012)
        # Tall twin vertical forehead comms antennae + swept side ear wing blades
        head.rod(BONE, (s * .078, -.10, 1.99), (s * .165, -.05, 2.26), .030, 6, .007)
        head.hub(s * .135, -.01, 1.92, .058, s, 1)
        head.rod(TEAM, (s * .145, -.01, 1.92), (s * .165, -.01, 1.92), .038, 8, .032, level=0)
        head.rod(BONE, (s * .125, -.01, 1.94), (s * .235, .13, 2.18), .028, 6, .007, level=1)

    # 4. Tactical Radar & Comms Backpack (Detail Breakdown bottom right)
    # Main blocky white-and-blue tactical field command backpack mounted on GroundYaw
    yaw.box(BONE, (0, .34, 1.59), (.48, .28, .44), .055, bevel=.02)
    yaw.box(TEAM, (0, .44, 1.56), (.22, .12, .22), .035, level=1)
    yaw.box(DARK, (0, .48, 1.72), (.16, .05, .14), .02, level=1)
    yaw.box(LAMP, (0, .505, 1.72), (.095, .025, .075), level=0)
    for s in (-1, 1):
        # Side intake vents & twin angled bottom thruster nozzles
        yaw.box(DARK, (s * .245, .34, 1.66), (.035, .14, .18), .015, level=1)
        yaw.rod(DARK, (s * .14, .34, 1.39), (s * .17, .44, 1.28), .078, 10, .092)
        yaw.rod(TEAM, (s * .16, .41, 1.31), (s * .18, .45, 1.26), .088, 10, .080, level=1)
        yaw.rod(LAMP, (s * .165, .43, 1.29), (s * .185, .47, 1.24), .054, 8, .042, level=0)

    # Twin Tall Comms Whip Antennae on Left-Top (+X) of Backpack (Front & Back Views)
    build_antenna(m, yaw, (.06, .34, 1.81), height=.64, label='0', beacon=False, sway_deg=8.0)
    build_antenna(m, yaw, (.14, .40, 1.81), height=.26, label='1', beacon=False, sway_deg=4.5)

    # Rotating Parabolic Radar Dish on Left-Top (+X) of Backpack (Detail Breakdown bottom right!)
    rd_pos = (.20, .33, 1.84)
    rx, ry, rz = rd_pos
    yaw.rod(DARK, (rx, ry, 1.79), (rx, ry, 1.86), .068, 8, .056)
    radar = m.part('RadarDish', yaw, rd_pos)
    radar.rod(STEEL, (rx, ry, 1.85), (rx, ry, 1.98), .036, 8, .030)
    # Tilted parabolic dish cup facing forward-outward (-Y, +X)
    p_back = (rx - .03, ry + .04, 2.02)
    p_mid = (rx + .02, ry - .02, 2.06)
    p_rim = (rx + .08, ry - .09, 2.10)
    p_tip = (rx + .15, ry - .18, 2.16)
    radar.rod(DARK, p_back, p_mid, .048, 12, .165)
    radar.rod(BONE, p_mid, p_rim, .170, 12, .145)
    radar.rod(TEAM, p_mid, (rx + .05, ry - .055, 2.08), .142, 12, .125, level=1)
    radar.rod(STEEL, p_mid, p_tip, .018, 6, .010, level=1)
    radar.rod(LAMP, p_tip, (rx + .165, ry - .20, 2.175), .024, 6, .014, level=0)

    # 5. Tiered Royal-Blue & Gold Officer Pauldrons + Articulated Arms
    arm_r = m.part('ArmR', pitch, (-.44, 0.0, 1.66))
    arm_l = m.part('ArmL', pitch, (.44, 0.0, 1.66))
    for arm, s in ((arm_r, -1), (arm_l, 1)):
        # Iconic Royal-Blue Officer Pauldrons with Gold Trim Borders (Front / Side / Back Views)
        slab(arm, DARK, (s * .49, 0.0, 1.66), (.24, .30, .18), rot=(0, -s * 16, 0), chamfer=.04)
        slab(arm, TEAM, (s * .55, 0.0, 1.72), (.34, .36, .16), rot=(0, -s * 22, 0),
             chamfer=.045, taper=(.86, .92))
        slab(arm, ACCENT, (s * .56, 0.0, 1.64), (.36, .38, .045), rot=(0, -s * 22, 0),
             chamfer=.035, level=1)
        slab(arm, ACCENT, (s * .59, 0.0, 1.79), (.22, .26, .032), rot=(0, -s * 22, 0),
             chamfer=.02, level=1)
        # Lower tiered blue & gold pauldron skirt
        slab(arm, TEAM, (s * .66, 0.0, 1.58), (.11, .30, .12), rot=(0, -s * 18, 0), chamfer=.02, level=1)
        slab(arm, ACCENT, (s * .69, 0.0, 1.52), (.08, .31, .035), rot=(0, -s * 18, 0), level=0)
        # Upper arm & gold-rimmed elbow joint
        arm.rod(DARK, (s * .46, 0.0, 1.63), (s * .50, .02, 1.35), .072, 8, .062)
        slab(arm, BONE, (s * .49, -.01, 1.49), (.135, .145, .23), rot=(0, -s * 6, 0), chamfer=.026)
        arm.hub(s * .555, .02, 1.34, .064, s, 1)
        arm.rod(ACCENT, (s * .55, .02, 1.34), (s * .58, .02, 1.34), .046, 8, .042, level=0)

    # Short tactical shoulder stub antenna on Right Pauldron (-X, matches Front View)
    arm_r.rod(DARK, (-.56, .02, 1.78), (-.56, .02, 1.98), .016, 6, .009, level=1)

    # Right Forearm: angled cleanly forward-down to wrist/hand gripping the rifle pistol grip!
    arm_r.rod(DARK, (-.50, .02, 1.34), (-.52, -.16, 1.13), .064, 8, .056)
    slab(arm_r, BONE, (-.51, -.07, 1.24), (.15, .16, .27), rot=(-40, 4, 0), chamfer=.03)
    slab(arm_r, TEAM, (-.518, -.11, 1.19), (.16, .17, .075), rot=(-40, 4, 0), chamfer=.018, level=1)
    slab(arm_r, ACCENT, (-.522, -.14, 1.15), (.162, .172, .032), rot=(-40, 4, 0), level=0)
    # Sculpted closed Right Hand / Fist wrapping distinctly around the rifle's pistol grip
    arm_r.box(DARK, (-.52, -.19, 1.095), (.098, .105, .105), .022)
    arm_r.box(STEEL, (-.56, -.20, 1.095), (.032, .085, .082), .012, level=0)  # armored fingers/knuckles

    # Left Forearm: tactical ready posture + wrist command holo-emitter
    arm_l.rod(DARK, (.50, .02, 1.34), (.50, -.16, 1.11), .064, 8, .056)
    slab(arm_l, BONE, (.50, -.07, 1.23), (.15, .16, .27), rot=(-36, -4, 0), chamfer=.03)
    slab(arm_l, TEAM, (.50, -.11, 1.18), (.16, .17, .075), rot=(-36, -4, 0), chamfer=.018, level=1)
    slab(arm_l, ACCENT, (.50, -.14, 1.14), (.162, .172, .032), rot=(-36, -4, 0), level=0)
    # Glowing cyan wrist command holo-pad emitter on outer left cuff
    slab(arm_l, LAMP, (.575, -.10, 1.19), (.024, .09, .055), rot=(-36, -4, 0), level=0)
    arm_l.box(DARK, (.50, -.19, 1.08), (.098, .105, .105), .022)

    return {
        'hips': hips, 'yaw': yaw, 'pitch': pitch, 'head': head,
        'arm_r': arm_r, 'arm_l': arm_l, 'radar': radar, 'capes': capes,
    }


# ---------------------------------------------------------------------------
# Precision Hand-Held Tactical Assault Rifle (Clearly Gripped at Pistol Grip!)
# ---------------------------------------------------------------------------

def build_tactical_rifle(m, arm_r):
    """Sci-Fi Tactical Assault Rifle with scope & box mag, distinctly gripped in Right Hand."""
    # Pivot right at the center of the closed Right Hand (-0.52, -0.19, 1.095).
    # rest_angle=26 gives a clear wrist angle separating the hand-held rifle from the forearm!
    pivot = (-.52, -.19, 1.095)
    gx, gy, gz = pivot
    rifle = m.part('TacticalRifle', arm_r, pivot)
    rifle.rest_angle = 26

    # 1. Distinct Angled Pistol Grip Passing Cleanly Through the Closed Right Fist!
    rifle.rod(INK, (gx, gy + .02, gz - .07), (gx, gy - .015, gz + .095), .036, 8, .038)
    # Trigger guard & grip baseplate protruding visibly below the hand
    rifle.box(DARK, (gx, gy + .02, gz - .075), (.052, .062, .026), .008, level=1)
    rifle.box(DARK, (gx, gy - .055, gz + .035), (.030, .095, .022), .006, level=0)

    # 2. Tactical Buttstock Extending Rearward (+Y) Under/Beside Forearm
    rifle.box(DARK, (gx, gy + .18, gz + .105), (.068, .28, .092), .018)
    rifle.box(STEEL, (gx, gy + .32, gz + .085), (.076, .065, .145), .016, level=1)
    rifle.box(DARK, (gx, gy + .14, gz + .045), (.042, .18, .040), .01, level=1)

    # 3. Main Armored Upper & Lower Rifle Receiver (Sits Clearly Above the Hand!)
    rifle.box(DARK, (gx, gy - .16, gz + .115), (.088, .44, .128), .022)
    rifle.box(STEEL, (gx, gy - .14, gz + .160), (.074, .40, .052), .014, level=1)
    # Glowing cyan ammo-counter / tactical link strip on outer receiver flank
    rifle.box(LAMP, (gx - .046, gy - .10, gz + .135), (.014, .11, .024), level=0)

    # Detachable Curved Box Magazine Dropping Cleanly Forward of the Fist!
    slab(rifle, DARK, (gx, gy - .20, gz - .025), (.058, .105, .195), rot=(-12, 0, 0), chamfer=.012)
    slab(rifle, STEEL, (gx, gy - .22, gz - .115), (.064, .112, .030), rot=(-12, 0, 0), level=1)

    # 4. Top Picatinny Rail & Optical Sniper/Tactical Scope with Glowing Cyan Lenses!
    rifle.box(DARK, (gx, gy - .10, gz + .202), (.048, .24, .038), .008, level=1)
    rifle.rod(DARK, (gx, gy + .02, gz + .238), (gx, gy - .26, gz + .238), .036, 10, .042)
    rifle.rod(STEEL, (gx, gy - .04, gz + .238), (gx, gy - .18, gz + .238), .044, 10, .044, level=1)
    # Front & rear glowing cyan optical scope lenses (matches Front & Side Views!)
    rifle.rod(LAMP, (gx, gy - .255, gz + .238), (gx, gy - .272, gz + .238), .032, 8, .028, level=0)
    rifle.rod(LAMP, (gx, gy + .018, gz + .238), (gx, gy + .030, gz + .238), .024, 8, .022, level=0)

    # 5. Slotted Tactical Handguard Shroud & Underbarrel Grip
    rifle.box(DARK, (gx, gy - .50, gz + .118), (.082, .30, .108), .020)
    rifle.box(STEEL, (gx, gy - .50, gz + .156), (.066, .28, .036), .010, level=1)
    for k in range(3):
        rifle.box(INK, (gx - .042, gy - .41 - k * .085, gz + .120), (.014, .052, .034), level=0)
    # Compact angled vertical foregrip under handguard
    rifle.rod(DARK, (gx, gy - .48, gz + .065), (gx, gy - .50, gz - .025), .024, 6, .022, level=1)

    # 6. Recoiling Precision Barrel & Tactical Muzzle Brake (3-Round Burst Slide)
    slide = m.part('RifleSlide', rifle, pivot)
    slide.rod(STEEL, (gx, gy - .62, gz + .120), (gx, gy - .86, gz + .120), .028, 8, .024)
    slide.rod(DARK, (gx, gy - .82, gz + .120), (gx, gy - .96, gz + .120), .038, 8, .034)
    slide.rod(LAMP, (gx, gy - .955, gz + .120), (gx, gy - .980, gz + .120), .020, 6, .016, level=0)
    m.part('GroundMuzzle', slide, (gx, gy - 1.02, gz + .120))

    # Crisp 3-round tactical assault rifle burst recoil!
    burst = [(0, 0), (.08, .055), (.18, .005),
             (.30, 0), (.38, .055), (.48, .005),
             (.60, 0), (.68, .055), (.82, .005), (1, 0)]
    slide.motion('fire_ground', 'y', burst)
    slide.motion('fire_air', 'y', burst)
    return rifle


# ---------------------------------------------------------------------------
# Main Tactical Commander Assembly & Elite Officer Animations
# ---------------------------------------------------------------------------

def build_tactical_commander(lod):
    m = Model('TacticalCmd', 5, lod)
    rig = build_tactical_body(m)
    hips, yaw, head, arm_r, arm_l, radar, capes = (
        rig['hips'], rig['yaw'], rig['head'], rig['arm_r'],
        rig['arm_l'], rig['radar'], rig['capes']
    )

    build_tactical_rifle(m, arm_r)

    # --- 1. Idle & Tactical Run (strictly 1 axis per part per clip) ---
    waves(hips, 'idle_loop', 'z', .012)
    waves(head, 'idle_loop', 'rz', 11)
    waves(arm_r, 'idle_loop', 'rx', 2.5)
    waves(arm_l, 'idle_loop', 'rx', -2.5)

    hips.motion('move_loop', 'z', [(k / 8, .032 * abs(sin(k * pi / 4))) for k in range(9)])
    waves(head, 'move_loop', 'z', .010, 0, 2)
    # Controlled combat-ready sprint: rifle held steady forward, left arm swings smoothly
    arm_r.motion('move_loop', 'rx', [(0, -6), (.25, -12), (.50, -6), (.75, 0), (1, -6)])
    arm_l.motion('move_loop', 'rx', [(0, -14), (.25, -28), (.50, -14), (.75, 2), (1, -14)])

    # --- 2. Precision 3-Round Burst Aiming (fire_ground & fire_air) ---
    # Raise Right Arm -26 deg to snap Tactical Rifle dead-horizontal (-Y) at ground targets!
    arm_r.motion('fire_ground', 'rx', [(0, 0), (.12, -26), (.80, -26), (.94, -8), (1, 0)])
    arm_l.motion('fire_ground', 'rx', [(0, 0), (.14, -36), (.80, -34), (1, 0)])
    yaw.motion('fire_ground', 'rz', [(0, 0), (.14, -10), (.80, -8), (1, 0)])

    # Anti-air rifle aim: elevate -58 deg skyward
    arm_r.motion('fire_air', 'rx', [(0, 0), (.14, -58), (.80, -58), (.94, -16), (1, 0)])
    arm_l.motion('fire_air', 'rx', [(0, 0), (.16, -48), (.80, -46), (1, 0)])
    yaw.motion('fire_air', 'rz', [(0, 0), (.14, -8), (.80, -6), (1, 0)])

    # --- 3. Officer Command Aura / Tactical Signal Stance (deploy / fold) ---
    fold_anim(hips, 'z', -.12)
    for label in ('R', 'L'):
        fold_anim(m.parts['Thigh' + label], 'rx', -18)
        fold_anim(m.parts['Shin' + label], 'rx', 36)
        fold_anim(m.parts['Foot' + label], 'rx', -18)
    # Left arm raises holographic wrist command relay; right arm holds rifle steady at ready
    fold_anim(arm_l, 'rx', -78)
    fold_anim(arm_r, 'rx', -18)
    fold_anim(head, 'rz', -12)

    # --- 4. Continuous Spinning Radar Dish & Flowing Officer Split Cape ---
    for clip, turns in (('idle_loop', 1), ('move_loop', 2), ('fire_ground', 1), ('fire_air', 1)):
        radar.motion(clip, 'rz', [(k / 24, 360.0 * turns * k / 24) for k in range(25)])
    # Radar dish elevates cleanly during tactical command deploy!
    fold_anim(radar, 'z', .09)

    for cape, s in capes:
        waves(cape, 'idle_loop', 'rx', 3.0, phase=0.0 if s < 0 else .4)
        waves(cape, 'move_loop', 'rx', 12.0, phase=0.0 if s < 0 else .25)
        cape.motion('fire_ground', 'rx', [(0, 0), (.20, 7), (.80, 5), (1, 0)])
        fold_anim(cape, 'rx', 14)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='tactical',
        build_fn=build_tactical_commander,
        theme=TACTICAL_THEME,
        accent_cfg=OFFICER_GOLD,
        ref_image=REF_IMAGE,
        light_scale=1.8,
        cam_views=[('hero', (.56, -1, .34)), ('front', (0, -1, .04)),
                   ('side', (-1, 0, .04)), ('back', (0, 1, .04))],
    )