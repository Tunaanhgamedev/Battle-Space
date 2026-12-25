"""Standalone Titan Achilles script (Ancient Hoplite Vanguard Juggernaut).
Strictly aligned to Achilles_3d.png; uses shared heroic chassis from titan_core.py.
Local -Y is forward, +Z is up. Blender 5, metres.
"""
from pathlib import Path
from math import cos, sin, pi
import argparse
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from titan_core import *

# Crisp Spartan ceramic-white, Athenian cobalt-blue & blazing cyan plasma
THEME = {
    'ink': (.012, .018, .032),
    'dark': (.044, .068, .112),
    'steel': (.16, .22, .30),
    'bone': (.83, .87, .92),
    'team': (.025, .24, .86),
    'lamp': (.04, .95, 1.0),
}
# 4th material slot: translucent radiant cyan plasma crystal for Spear-Lance blades & exhaust flares
ACCENT_CFG = {
    'name': 'BS_SpearBlade',
    'color': (.14, .95, 1.0),
    'metal': .08,
    'rough': .10,
    'alpha': .62,
    'emission': 3.4,
}
REF_IMAGE = 'Achilles_3d.png'


# ---------------------------------------------------------------------------
# Precision orthonormal & spline geometry helpers (guaranteed outward normals)
# ---------------------------------------------------------------------------

def ortho_basis(axis, up_hint=Vector((0, 0, 1))):
    """Return guaranteed right-handed orthonormal basis (e1, e2, e3) with e3 = unit(axis)."""
    e3 = axis.normalized()
    ref = up_hint if abs(e3.dot(up_hint.normalized())) < .92 else Vector((0, 1, 0))
    e1 = ref.cross(e3).normalized()
    e2 = e3.cross(e1).normalized()
    return e1, e2, e3


def oriented_prism(part, m, center, e1, e2, e3, sections, chamfer_ratio=.18, level=2):
    """Sweep strictly convex cross-sections along right-handed (e1, e2, e3).
    sections: [(pos_along_e3, size_e1, size_e2)] in strictly increasing pos order.
    """
    if part.lod > level:
        return
    if e1.cross(e2).dot(e3) < 0:
        e2 = -e2
    if part.lod == 2 and len(sections) > 2:
        sections = [sections[0], sections[-1]]
    use_chamfer = chamfer_ratio > 0 and part.lod < 2
    rings = []
    for k, s1, s2 in sections:
        c = chamfer_ratio * min(s1, s2) if use_chamfer else 0.0
        ring = []
        for a, b in corners(s1, s2, c):
            p = center + e1 * a + e2 * b + e3 * k
            ring.append((p.x, p.y, p.z))
        rings.append(ring)
    part.solid(rings, m)


def catmull_point(pts, t):
    """Smooth piecewise cubic interpolation along control points for t in [0, 1]."""
    n = len(pts) - 1
    u = max(0.0, min(1.0, t)) * n
    i = min(int(u), n - 1)
    f = u - i
    p0 = pts[max(0, i - 1)]
    p1 = pts[i]
    p2 = pts[min(n, i + 1)]
    p3 = pts[min(n, i + 2)]
    f2, f3 = f * f, f * f * f
    return (0.5 * ((2 * p1) + (-p0 + p2) * f
                   + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f2
                   + (-p0 + 3 * p1 - 3 * p2 + p3) * f3))


# ---------------------------------------------------------------------------
# Achilles Spartan-Hoplite Signature Modules (matching Achilles_3d.png)
# ---------------------------------------------------------------------------

def build_achilles_corinthian_helmet(head):
    """Iconic Corinthian Hoplite helmet with T-slit cheek guards & sweeping armored crest."""
    # 1. Corinthian T-Slit Faceplate & Fierce Brow (Detail Breakdown bottom right)
    # Recessed dark center T-slit between heavy cheek guards
    slab(head, INK, (0, -.328, 3.56), (.054, .055, .175), rot=(-10, 0, 0))
    # Sculpted Corinthian nasal guard & arched royal-blue brow bridge
    slab(head, BONE, (0, -.330, 3.74), (.062, .075, .145), rot=(12, 0, 0), chamfer=.012)
    slab(head, TEAM, (0, -.22, 3.84), (.38, .28, .10), rot=(16, 0, 0), chamfer=.04)
    # Heavy inward-swept angular white cheek guards framing the center T-slit
    for s in (-1, 1):
        slab(head, BONE, (s * .115, -.302, 3.57), (.145, .135, .185),
             rot=(-12, 0, s * 18), chamfer=.03, taper=(.84, .90))
        slab(head, DARK, (s * .165, -.255, 3.54), (.07, .12, .12),
             rot=(-10, 0, s * 14), level=1)
        # Circular armored ear comms hubs
        head.rod(DARK, (s * .23, -.02, 3.66), (s * .30, -.02, 3.66), .115, 10, .105, level=1)
        head.rod(BONE, (s * .29, -.02, 3.66), (s * .325, -.02, 3.66), .092, 10, .084, level=1)
        head.rod(TEAM, (s * .32, -.02, 3.66), (s * .34, -.02, 3.66), .055, 8, .048, level=0)

    # 2. Towering Sweeping Corinthian Hoplite Plume Crest (Front / Side / Back Views)
    # Smooth sagittal arc from forehead crown over skull down to neck back
    arc_ctrl = [
        Vector((0.0, -.25, 3.87)),
        Vector((0.0, -.06, 4.02)),
        Vector((0.0, .16, 3.98)),
        Vector((0.0, .34, 3.74)),
    ]
    segs = 7 if head.lod == 0 else (5 if head.lod == 1 else 3)
    base_pts = [catmull_point(arc_ctrl, k / segs) for k in range(segs + 1)]
    e_side = Vector((1.0, 0.0, 0.0))

    for k in range(segs):
        a, b = base_pts[k], base_pts[k + 1]
        seg_vec = b - a
        seg_len = seg_vec.length
        e_tan = seg_vec.normalized()
        # Outward radial normal pointing UP/OUT from the helmet crown
        e_rad = e_tan.cross(e_side).normalized()
        if e_rad.z < -.35:
            e_rad = -e_rad
        mid = (a + b) * .5
        frac = (k + .5) / segs

        # Royal-blue arched metallic crest holder base
        oriented_prism(
            head, TEAM, mid + e_rad * .055, e_side, e_tan, e_rad,
            [(-.055, .115, seg_len * .56), (.055, .098, seg_len * .54)],
            chamfer_ratio=.14)

        # Tall ceramic-white segmented Hoplite plume fin fanning high off the crest holder!
        fin_h = .30 + .08 * sin(frac * pi)
        w_fin = .092 if head.lod == 0 else .102
        oriented_prism(
            head, BONE, mid + e_rad * (.10 + fin_h * .50), e_side, e_tan, e_rad,
            [(-fin_h * .50, w_fin, seg_len * .46),
             (fin_h * .28, w_fin * .84, seg_len * .52),
             (fin_h * .50, w_fin * .52, seg_len * .48)],
            chamfer_ratio=.14)
        # Subtle dark segment rib line between plume vanes (LOD 0)
        if head.lod == 0 and k < segs - 1:
            oriented_prism(
                head, DARK, b + e_rad * (.10 + fin_h * .46), e_side, e_tan, e_rad,
                [(-fin_h * .44, .062, .016), (fin_h * .44, .042, .016)],
                chamfer_ratio=0.0, level=0)


def build_achilles_armor_and_pods(m, yaw, arm_r, arm_l):
    """Heavy Spartan pauldrons, calf fins & twin recoiling 6-tube shoulder missile pods."""
    # Reinforced chest reactor & heroic royal-blue collar
    yaw.rod(TEAM, (0, -.42, 2.98), (0, -.51, 2.98), .24, 6, .21)
    yaw.rod(LAMP, (0, -.49, 2.98), (0, -.56, 2.98), .165, 6, .14)
    slab(yaw, TEAM, (0, -.37, 3.26), (.48, .18, .22), rot=(22, 0, 0), chamfer=.04)

    # Broad Layered Spartan Pauldrons mounted directly on ArmR / ArmL (zero floating!)
    for arm, s in ((arm_r, -1), (arm_l, 1)):
        slab(arm, DARK, (s * 1.04, 0.0, 3.22), (.70, .74, .34), rot=(0, -s * 18, 0),
             chamfer=.08, taper=(.88, .92))
        slab(arm, BONE, (s * 1.12, 0.0, 3.33), (.76, .72, .24), rot=(0, -s * 22, 0),
             chamfer=.08, taper=(.86, .92))
        slab(arm, TEAM, (s * 1.17, 0.0, 3.44), (.74, .74, .10), rot=(0, -s * 24, 0),
             chamfer=.04, taper=(.88, .94))
        slab(arm, TEAM, (s * 1.38, 0.0, 3.15), (.18, .64, .24), rot=(0, -s * 14, 0), chamfer=.04)
        slab(arm, LAMP, (s * 1.44, -.04, 3.24), (.05, .24, .08), rot=(0, -s * 14, 0), level=0)
        # Forward circular mechanical shoulder disc (matches Front View)
        arm.rod(DARK, (s * .96, -.28, 3.18), (s * .96, -.36, 3.18), .15, 10, .14, level=1)
        arm.rod(STEEL, (s * .96, -.35, 3.18), (s * .96, -.38, 3.18), .09, 8, .082, level=0)

    # Prominent armored knee plates & rear calf stabilizer fins (Side View)
    for s, label in ((-1, 'R'), (1, 'L')):
        shin = m.parts['Shin' + label]
        slab(shin, TEAM, (s * .49, -.36, 1.30), (.31, .16, .38), rot=(15, 0, 0),
             chamfer=.05, taper=(.82, .88))

    # --- Backpack Radiators, Exhaust Plumes & Twin 6-Tube Shoulder Missile Pods ---
    mounts, pods = [], []
    for s, label in ((-1, 'R'), (1, 'L')):
        # Vertical radiator vent blocks on upper back (Back View)
        p_base = Vector((s * .38, .58, 3.20))
        p_top = Vector((s * .44, .64, 3.74))
        e1, e2, e3 = ortho_basis(p_top - p_base, Vector((0, -1, 0)))
        h_len = (p_top - p_base).length
        mid = (p_base + p_top) * .5
        oriented_prism(yaw, BONE, mid, e1, e2, e3,
                       [(-h_len * .5, .26, .26), (h_len * .5, .22, .22)], chamfer_ratio=.18)
        oriented_prism(yaw, DARK, mid + Vector((0, .11, 0)), e1, e2, e3,
                       [(-h_len * .38, .15, .08), (h_len * .38, .14, .08)], chamfer_ratio=.10, level=1)
        for j in range(4):
            fz = -h_len * .26 + j * (h_len * .17)
            oriented_prism(yaw, STEEL, mid + e3 * fz + Vector((0, .145, 0)), e1, e2, e3,
                           [(-.02, .12, .035), (.02, .12, .035)], chamfer_ratio=0.0, level=0)
        # Main lower dual jet-thruster plasma plumes (LOD 0)
        yaw.rod(ACCENT, (s * .36, .74, 2.48), (s * .48, 1.00, 2.02), .13, 8, .022, level=0)

        # Articulated Shoulder Missile Pod Mount (pitches -Y launch face upward by 16 deg!)
        pivot = (s * .76, .48, 3.96)
        px, py, pz = pivot
        mount = m.part('MissileMount' + label, yaw, pivot)
        mount.rest_angle = -16
        # Heavy support pylon connecting backpack to missile pod
        mount.rod(DARK, (s * .46, .58, 3.60), (px, py + .08, pz - .14), .13, 8, .11)
        mount.hub(px + s * .24, py + .08, pz, .12, s, 1)

        # Recoiling 6-Tube (2x3) Missile Pod Housing (slides straight along local +Y on fire_air!)
        pod = m.part('MissilePod' + label, mount, pivot)
        # Outer white beveled pod shell & royal-blue front launch bezel
        pod.box(BONE, (px, py + .06, pz), (.46, .76, .58), .07, bevel=.03)
        pod.box(TEAM, (px, py - .28, pz), (.49, .18, .61), .06)
        pod.box(INK, (px, py - .36, pz), (.41, .08, .53), .03)
        # Rear exhaust housing & glowing cyan afterburner vent
        pod.box(DARK, (px, py + .44, pz), (.38, .14, .48), .05, level=1)
        pod.rod(LAMP, (px, py + .48, pz), (px, py + .54, pz), .11, 8, .09, level=0)
        pod.slits(px, py + .08, pz + .30, .28, 3, .12)

        # 2 columns x 3 rows = 6 recessed missile launch tubes & metallic warhead tips
        for col in (-1, 1):
            mx = px + col * .095
            for row in (-1, 0, 1):
                mz = pz + row * .145
                pod.rod(DARK, (mx, py - .35, mz), (mx, py - .41, mz), .056, 8, .054, level=1)
                pod.rod(SILVER, (mx, py - .39, mz), (mx, py - .45, mz), .044, 8, .022)

        # Swept aerodynamic winglet fin jutting outward-backward from each missile pod (matches Achilles_3d.png!)
        f_root = Vector((px + s * .20, py + .22, pz - .14))
        f_tip = Vector((px + s * .66, py + .56, pz - .44))
        fe1, fe2, fe3 = ortho_basis(f_tip - f_root, Vector((0, 0, 1)))
        f_len = (f_tip - f_root).length
        oriented_prism(pod, BONE, (f_root + f_tip) * .5, fe1, fe2, fe3,
                       [(-f_len * .50, .06, .20), (f_len * .20, .05, .16), (f_len * .50, .025, .05)],
                       chamfer_ratio=.14, level=1)
        oriented_prism(pod, TEAM, (f_root + f_tip) * .5 + fe2 * .05, fe1, fe2, fe3,
                       [(-f_len * .44, .072, .07), (f_len * .26, .062, .06)],
                       chamfer_ratio=.10, level=1)

        m.part('AirMuzzle' + label, pod, (px, py - .49, pz))
        delay = .28 if s == 1 else 0.0
        pod.motion('fire_air', 'y', [(0, 0)] + ([(delay, 0)] if delay else []) +
                   [(delay + .10, .20), (delay + .24, .14), (delay + .52, .02), (1, 0)])
        mounts.append(mount)
        pods.append(pod)

    return mounts


def build_achilles_spear_lance(m, arm_r):
    """Heavy Hoplite Plasma Spear-Lance (~2.9m) in Right Fist (-X), with recoiling blade barrel."""
    # Right fist center is (-1.02, -.46, 2.15). Lance spine sits at (-1.14, -.46, 2.02)
    # so rear counterweight shaft cleanly clears outer forearm & bicep in all frames!
    pivot = (-1.14, -.46, 2.02)
    gx, gy, gz = pivot
    lance = m.part('SpearLance', arm_r, pivot)
    lance.rest_angle = 32  # Heroic angled forward-down stance (tip stays ~0.95m above ground!)

    # Pistol Grip & Reinforced Handguard cleanly connecting Lance to Right Fist (-1.02, -.46, 2.15)
    lance.box(DARK, (gx + .08, gy, gz + .11), (.15, .18, .22), .02)
    lance.box(TEAM, (gx + .05, gy - .03, gz + .19), (.20, .30, .06), .02, level=1)
    lance.box(DARK, (gx + .04, gy - .16, gz + .10), (.06, .05, .20), .01, level=1)

    # 1. Rear Counterweight Polearm Shaft (+Y behind grip)
    lance.rod(DARK, (gx, gy + .06, gz), (gx, gy + .86, gz), .068, 10, .058)
    lance.rod(STEEL, (gx, gy + .32, gz), (gx, gy + .74, gz), .078, 10, .072, level=1)
    lance.rod(TEAM, (gx, gy + .74, gz), (gx, gy + .88, gz), .088, 10, .076)
    lance.rod(LAMP, (gx, gy + .87, gz), (gx, gy + .92, gz), .058, 8, .042, level=1)

    # 2. Heavy Plasma Accelerator Receiver & Underside Twin Fuel Drums (Detail Breakdown top right)
    lance.box(DARK, (gx, gy - .24, gz + .02), (.22, .68, .27), .045)
    slab(lance, BONE, (gx, gy - .24, gz + .05), (.26, .58, .22), chamfer=.05, taper=(.90, .94))
    lance.box(TEAM, (gx, gy - .26, gz + .17), (.16, .46, .065), .02, level=1)
    # Glowing cyan side capacitor cells on receiver
    for sx in (-1, 1):
        lance.box(LAMP, (gx + sx * .135, gy - .28, gz + .03), (.028, .28, .075), level=0)
    # Twin cylindrical underside plasma capacitor drums (clearly shown in Achilles_3d.png!)
    for dy, r_d in ((-.28, .085), (-.46, .076)):
        lance.rod(STEEL, (gx, gy + dy + .08, gz - .15), (gx, gy + dy - .09, gz - .15), r_d, 10, r_d, level=1)
        lance.rod(DARK, (gx, gy + dy - .09, gz - .15), (gx, gy + dy - .12, gz - .15), r_d * .86, 8, r_d * .80, level=1)
        lance.rod(LAMP, (gx, gy + dy - .11, gz - .15), (gx, gy + dy - .135, gz - .15), r_d * .52, 8, r_d * .46, level=0)

    # 3. Recoiling Segmented Plasma Coil & Split Twin-Blade Translucent Energy Spearhead
    slide = m.part('SpearSlide', lance, pivot)
    # Central dark barrel core & 6 blazing cyan segmented accelerator coil rings!
    slide.rod(DARK, (gx, gy - .54, gz + .02), (gx, gy - 1.56, gz + .02), .088, 10, .062)
    for k in range(6):
        yc = gy - .62 - k * .082
        slide.rod(LAMP, (gx, yc, gz + .02), (gx, yc - .046, gz + .02), .112, 10, .112, level=1 if k % 2 else 2)
        slide.rod(DARK, (gx, yc - .046, gz + .02), (gx, yc - .074, gz + .02), .120, 10, .120, level=0)
    # Central glowing plasma lance emitter rod extending down the split blade gap
    slide.rod(STEEL, (gx, gy - 1.12, gz + .02), (gx, gy - 1.48, gz + .02), .078, 8, .066, level=1)
    slide.rod(LAMP, (gx, gy - 1.46, gz + .02), (gx, gy - 1.80, gz + .02), .054, 8, .024)

    # Twin Outer Armored Blade Mounts & Razor-Sharp Translucent Crystal Spear-Blades!
    for sz in (-1, 1):
        # Ceramic-white structural blade root clamping around the plasma coil
        z_root = gz + .02 + sz * .135
        slab(slide, BONE, (gx, gy - 1.16, z_root), (.095, .42, .11), chamfer=.025, taper=(.84, .92))
        slab(slide, TEAM, (gx, gy - 1.06, z_root + sz * .045), (.082, .28, .055), chamfer=.015, level=1)

        # Sweeping translucent cyan plasma spearhead blade (vertical plane YZ, slicing cleanly!)
        # Build with convex polygon in XY then rotate 90 deg around Y -> lies cleanly in YZ plane!
        blade_pts = [
            (0.0, 0.0),
            (sz * .18, -.20),
            (sz * .13, -.78),
            (sz * .018, -1.08),
            (sz * .045, -.24),
        ]
        poly_slab(slide, ACCENT, blade_pts, .044, (gx, gy - 1.14, gz + .02), rot=(0, 90, 0))
        # Blazing solid inner plasma cutting edge along outer rim of each blade
        edge_pts = [
            (sz * .05, -.08),
            (sz * .15, -.22),
            (sz * .10, -.76),
            (sz * .022, -.98),
        ]
        poly_slab(slide, LAMP, edge_pts, .058, (gx, gy - 1.14, gz + .02), rot=(0, 90, 0), level=1)

    m.part('GroundMuzzleR', slide, (gx, gy - 2.26, gz + .02))
    # Thrust forward slightly then crisp recoil on fire_ground
    slide.motion('fire_ground', 'y', [(0, 0), (.10, -.12), (.24, .22), (.58, .08), (1, 0)])
    slide.motion('fire_air', 'y', [(0, 0), (.12, .20), (.32, .12), (1, 0)])
    return lance


def build_achilles_hoplite_shield(m, arm_l):
    """Colossal Round Greek Hoplite Energy Shield (Aspis) + Recoiling Twin Under-Shield Cannons."""
    # Left forearm midpoint in titan_core.py is (0.99, -.08, 2.29), sloped ~72 deg down from -Y.
    pivot = (1.27, -.12, 2.24)
    c_sh = Vector(pivot)
    shield = m.part('HopliteShield', arm_l, pivot)

    # Orthonormal basis matching left forearm slope (72 deg) with heroic slight forward cant
    e_up = Vector((-0.05, 0.309, 0.950)).normalized()
    out_hint = Vector((0.95, -0.31, 0.0))
    e_out = (out_hint - e_up * out_hint.dot(e_up)).normalized()
    e_wide = e_up.cross(e_out).normalized()

    # Heavy circular mounting clamp bolting Aspis shield solidly to left forearm armor
    shield.rod(DARK, (1.03, -.10, 2.25), tuple(c_sh - e_out * .03), .14, 10, .12)
    shield.rod(STEEL, (1.07, -.10, 2.25), tuple(c_sh - e_out * .01), .11, 10, .10, level=1)

    # 1. Layered 16-Sided Circular Greek Aspis Shield Hull (r = 0.64m -> 1.28m diameter!)
    # Dark armored backing rim
    shield.rod(DARK, tuple(c_sh - e_out * .055), tuple(c_sh + e_out * .015), .62, 16, .64)
    # Ceramic-white outer beveled armored rim
    shield.rod(BONE, tuple(c_sh + e_out * .010), tuple(c_sh + e_out * .048), .64, 16, .60)
    # Full Glowing Cyan Circular Energy Ring inlaid around the shield perimeter!
    shield.rod(LAMP, tuple(c_sh + e_out * .042), tuple(c_sh + e_out * .062), .555, 16, .545)
    # Inner domed white armor face sitting proud inside the cyan ring (creates crisp glowing halo!)
    shield.rod(BONE, tuple(c_sh + e_out * .058), tuple(c_sh + e_out * .096), .485, 16, .455)
    # Inner dark mechanical recess seam ring (LOD 1)
    shield.rod(DARK, tuple(c_sh + e_out * .090), tuple(c_sh + e_out * .102), .30, 16, .29, level=1)
    shield.rod(SILVER, tuple(c_sh + e_out * .098), tuple(c_sh + e_out * .110), .275, 16, .265, level=1)

    # 2. Iconic 4 Cardinal Royal-Blue Hoplite Cross Struts + Glowing Cyan Energy Bars!
    for ang_deg in (0, 90, 180, 270):
        rad = radians(ang_deg)
        dir_v = e_up * cos(rad) + e_wide * sin(rad)
        tan_v = -e_up * sin(rad) + e_wide * cos(rad)
        # Main royal-blue beveled cross-arm strut extending from boss to rim
        p_strut = c_sh + dir_v * .42 + e_out * .095
        oriented_prism(shield, TEAM, p_strut, tan_v, e_out, dir_v,
                       [(-.21, .145, .052), (.16, .165, .058), (.23, .115, .048)],
                       chamfer_ratio=.18)
        # Outer white corner bracket cap at shield perimeter (matches Detail Breakdown!)
        p_cap = c_sh + dir_v * .595 + e_out * .078
        oriented_prism(shield, BONE, p_cap, tan_v, e_out, dir_v,
                       [(-.07, .20, .062), (.05, .17, .056), (.09, .12, .045)],
                       chamfer_ratio=.16, level=1)
        # Glowing cyan crystal bar inlaid on the outer half of each cardinal cross strut
        p_glow = c_sh + dir_v * .55 + e_out * .115
        oriented_prism(shield, LAMP, p_glow, tan_v, e_out, dir_v,
                       [(-.09, .052, .028), (.07, .046, .026)],
                       chamfer_ratio=0.0, level=1)

    # 8 Metallic Armor Rivets / Segmented Seam Accents in the 4 diagonal quadrants (LOD 0)
    for k in range(4):
        ang = (k + .5) * pi / 2
        d_diag = e_up * cos(ang) + e_wide * sin(ang)
        t_diag = -e_up * sin(ang) + e_wide * cos(ang)
        p_riv = c_sh + d_diag * .38 + e_out * .098
        oriented_prism(shield, STEEL, p_riv, t_diag, e_out, d_diag,
                       [(-.06, .035, .022), (.06, .035, .022)], chamfer_ratio=0.0, level=0)

    # 3. Heavy Domed Circular Central Shield Boss (3-Tier Hoplite Umbo)
    shield.rod(DARK, tuple(c_sh + e_out * .095), tuple(c_sh + e_out * .130), .225, 16, .205)
    shield.rod(BONE, tuple(c_sh + e_out * .125), tuple(c_sh + e_out * .165), .190, 16, .130)
    shield.rod(STEEL, tuple(c_sh + e_out * .160), tuple(c_sh + e_out * .182), .120, 12, .085, level=1)
    shield.rod(LAMP, tuple(c_sh + e_out * .178), tuple(c_sh + e_out * .192), .068, 10, .058, level=0)

    # 4. Twin Parallel Under-Shield Autocannon Barrels (Detail Breakdown middle right!)
    # Parented to HopliteShield with rest_angle=72 so local -Y runs dead-parallel down the shield face!
    gun_pivot = (1.20, -.12, 2.24)
    gx, gy, gz = gun_pivot
    s_gun = m.part('ShieldGun', shield, gun_pivot)
    s_gun.rest_angle = 72
    s_gun.box(DARK, (gx, gy - .44, gz), (.22, .36, .14), .03, level=1)

    s_slide = m.part('ShieldGunSlide', s_gun, gun_pivot)
    for dz in (-.058, .058):
        bz = gz + dz
        s_slide.rod(DARK, (gx, gy - .48, bz), (gx, gy - .96, bz), .044, 8, .040)
        s_slide.rod(STEEL, (gx, gy - .64, bz), (gx, gy - .86, bz), .054, 8, .050, level=1)
        s_slide.rod(DARK, (gx, gy - .88, bz), (gx, gy - .98, bz), .056, 8, .052)
        s_slide.rod(LAMP, (gx, gy - .97, bz), (gx, gy - 1.01, bz), .032, 6, .026, level=0)

    m.part('GroundMuzzleL', s_slide, (gx, gy - 1.04, gz))
    # Staggered twin-cannon recoil synced with Spear-Lance
    keys = [(0, 0), (.24, 0), (.36, .16), (.54, .10), (.80, .02), (1, 0)]
    s_slide.motion('fire_ground', 'y', keys)
    s_slide.motion('fire_air', 'y', keys)

    return shield


# ---------------------------------------------------------------------------
# Main Achilles Model Assembly & Fierce Spartan Combat Animations
# ---------------------------------------------------------------------------

def build_achilles(lod):
    m = Model('Achilles', 20, lod)
    rig = build_heroic_chassis(m)
    yaw, head, arm_r, arm_l = rig['yaw'], rig['head'], rig['arm_r'], rig['arm_l']

    build_achilles_corinthian_helmet(head)
    mounts = build_achilles_armor_and_pods(m, yaw, arm_r, arm_l)
    lance = build_achilles_spear_lance(m, arm_r)
    shield = build_achilles_hoplite_shield(m, arm_l)

    # --- Achilles Aggressive Phalanx Combat Animations (strictly 1 axis per part per clip) ---
    # Ground assault: drive Spear-Lance horizontal (-32 deg) & brace Round Hoplite Shield forward
    arm_r.motion('fire_ground', 'rx', [(0, 0), (.16, -32), (.54, -32), (.82, -10), (1, 0)])
    arm_l.motion('fire_ground', 'rx', [(0, 0), (.18, -58), (.66, -54), (.88, -16), (1, 0)])
    shield.motion('fire_ground', 'ry', [(0, 0), (.18, -22), (.66, -18), (1, 0)])
    yaw.motion('fire_ground', 'rz', [(0, 0), (.16, -16), (.46, 12), (.82, 4), (1, 0)])

    # Anti-air full barrage: shoulder 12-tube missile salvo + under-shield cannons + skyward lance
    arm_r.motion('fire_air', 'rx', [(0, 0), (.18, -58), (.66, -58), (.88, -16), (1, 0)])
    arm_l.motion('fire_air', 'rx', [(0, 0), (.18, -94), (.68, -94), (.88, -22), (1, 0)])
    shield.motion('fire_air', 'ry', [(0, 0), (.18, -14), (.68, -12), (1, 0)])
    yaw.motion('fire_air', 'rz', [(0, 0), (.18, -8), (.50, 8), (1, 0)])

    # Lift Spear-Lance safely upward & tuck shoulder missile pods during crouch deploy/fold
    fold_anim(lance, 'rx', -24)
    for mount in mounts:
        fold_anim(mount, 'z', -.34)

    return m


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument('--no-render', action='store_true')
    args = parser.parse_args(argv)

    end_frame = reset_clips()
    run_build(
        slug='achilles',
        blend_name='BattleSpace_Achilles.blend',
        build_fn=build_achilles,
        theme=THEME,
        accent_cfg=ACCENT_CFG,
        frame_end=end_frame,
        light_scale=2.2,
        ref_image=REF_IMAGE,
        do_render=not args.no_render,
    )