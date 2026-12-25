"""Standalone Titan Hades script (Cold Underworld Sovereign build).
Strictly aligned to Hades_3d.png; uses shared heroic chassis from titan_core.py.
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

# Cold, ominous Underworld palette: frost-white plates, deep obsidian frame, icy soulfire
THEME = {
    'ink': (.010, .014, .024),
    'dark': (.030, .044, .072),
    'steel': (.11, .15, .21),
    'bone': (.73, .79, .85),
    'team': (.035, .19, .64),
    'lamp': (.04, .92, 1.0),
}
# 4th material slot: spectral translucent underworld ice-cyan crystal for Bident & soul-arcs
ACCENT_CFG = {
    'name': 'BS_SoulBlade',
    'color': (.14, .94, 1.0),
    'metal': .08,
    'rough': .10,
    'alpha': .64,
    'emission': 3.4,
}
REF_IMAGE = 'Hades_3d.png'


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


def obsidian_wing_blade(part, root_pt, tip_pt, root_chord, tip_chord, thickness,
                        side, level=2):
    """Dark obsidian skeletal demon wing-blade with jagged spine & icy cyan core seam."""
    if part.lod > level:
        return
    root = Vector(root_pt)
    tip = Vector(tip_pt)
    span_vec = tip - root
    span_len = span_vec.length
    e_span = span_vec.normalized()

    thick_hint = Vector((-side * .20, 1.0, 0.0))
    e_thick = (thick_hint - e_span * thick_hint.dot(e_span)).normalized()
    e_chord = e_span.cross(e_thick).normalized()
    if e_chord.z < 0:
        e_chord = -e_chord

    mid = (root + tip) * .5
    # Pitch-dark obsidian main blade body
    oriented_prism(
        part, DARK, mid, e_chord, e_thick, e_span,
        [(-span_len * .50, root_chord, thickness),
         (span_len * .18, root_chord * .74 + tip_chord * .26, thickness * .82),
         (span_len * .50, tip_chord, thickness * .32)],
        chamfer_ratio=.16, level=level)

    # Cold steel armored leading-edge spine along top (+e_chord)
    oriented_prism(
        part, STEEL, mid + e_chord * (root_chord * .32), e_chord, e_thick, e_span,
        [(-span_len * .46, root_chord * .28, thickness * 1.18),
         (span_len * .22, (root_chord * .22 + tip_chord * .22) * .72, thickness * .92),
         (span_len * .46, tip_chord * .38, thickness * .42)],
        chamfer_ratio=.12, level=min(level, 2))

    # Glowing spectral cyan rift running down the center of the obsidian blade
    oriented_prism(
        part, LAMP, mid - e_chord * (root_chord * .04), e_chord, e_thick, e_span,
        [(-span_len * .38, .042, thickness * 1.26),
         (span_len * .36, .020, thickness * .88)],
        chamfer_ratio=0.0, level=1)


# ---------------------------------------------------------------------------
# Hades Underworld Sovereign Modules (matching Hades_3d.png)
# ---------------------------------------------------------------------------

def build_hades_skull_helmet(head):
    """Menacing mechanized skull-mask faceplate, dark brow crown & twin curved demon horns."""
    # Dark obsidian horned helm brow band & dorsal crest ridge
    slab(head, DARK, (0, -.12, 3.84), (.46, .40, .16), rot=(12, 0, 0), chamfer=.06, taper=(.88, .92))
    slab(head, DARK, (0, .05, 3.94), (.14, .44, .11), rot=(-8, 0, 0), chamfer=.03, level=1)
    # Icy spectral cyan forehead diamond gem
    slab(head, LAMP, (0, -.308, 3.82), (.09, .065, .14), rot=(18, 0, 0), chamfer=.02)

    # --- Mechanized Skull Mask (Detail Breakdown bottom right of Hades_3d.png) ---
    # Deep pitch-black recessed skull mouth & nose cavity
    slab(head, INK, (0, -.322, 3.56), (.23, .05, .17), rot=(-10, 0, 0))
    # Inverted dark nasal cavity notch between cheekbones
    slab(head, INK, (0, -.342, 3.63), (.048, .032, .065), rot=(-8, 0, 0), level=1)
    # Prominent pale frost-white cheekbone & upper skull jaw bridge
    for s in (-1, 1):
        slab(head, BONE, (s * .135, -.305, 3.60), (.11, .11, .14), rot=(-10, 0, s * 14), chamfer=.025)
    # 4 crisp vertical frost-white skull teeth/vent bars over the dark jaw recess!
    for tx in (-.072, -.024, .024, .072):
        slab(head, BONE, (tx, -.346, 3.54), (.028, .036, .125), rot=(-10, 0, 0), level=1)
    # Lower angular chin guard framing the skull teeth
    slab(head, DARK, (0, -.328, 3.475), (.16, .07, .048), rot=(-14, 0, 0), chamfer=.015, level=1)

    # Dark armored ear hubs & twin curved obsidian-to-soulfire Demon Horns!
    for s in (-1, 1):
        head.rod(DARK, (s * .23, -.02, 3.66), (s * .30, -.02, 3.66), .115, 10, .105, level=1)
        head.rod(STEEL, (s * .29, -.02, 3.66), (s * .32, -.02, 3.66), .085, 8, .078, level=1)
        head.rod(LAMP, (s * .315, -.02, 3.66), (s * .335, -.02, 3.66), .045, 8, .038, level=0)

        # Smooth curved demon horns sweeping outward then sharply skyward
        ctrl = [
            Vector((s * .18, -.14, 3.84)),
            Vector((s * .35, -.10, 3.98)),
            Vector((s * .40, -.05, 4.24)),
            Vector((s * .31, -.02, 4.48)),
        ]
        segs = 6 if head.lod == 0 else (4 if head.lod == 1 else 3)
        pts = [catmull_point(ctrl, k / segs) for k in range(segs + 1)]
        for k in range(segs):
            a, b = pts[k], pts[k + 1]
            r0 = .078 * (1.0 - .72 * (k / segs))
            r1 = .078 * (1.0 - .72 * ((k + 1) / segs))
            # Dark obsidian horn base transitioning to glowing spectral ice-cyan tips
            mat = ACCENT if k >= segs - 2 else DARK
            head.rod(mat, tuple(a), tuple(b), r0, 8 if head.lod == 0 else 6, r1)
            if head.lod == 0 and k == segs - 2:
                head.rod(LAMP, tuple(a), tuple(b), r0 * 1.12, 6, r1 * 1.08, level=0)


def build_hades_obsidian_wings(m, yaw):
    """Jagged 3-blade dark obsidian skeletal demon wings with crackling underworld soul-lightning."""
    wings = []
    for s, label in ((-1, 'R'), (1, 'L')):
        # Armored dark shoulder-mount booster pylons behind back
        yaw.rod(DARK, (s * .32, .56, 3.30), (s * .52, .64, 3.64), .16, 8, .13)
        # Intense spectral cyan exhaust plumes from backpack thrusters (LOD 0)
        yaw.rod(ACCENT, (s * .36, .74, 2.48), (s * .48, 1.00, 2.02), .135, 8, .022, level=0)

        # Articulated Demon Wing Assembly (mounted safely behind pauldrons at y >= 0.56)
        pivot = (s * .56, .58, 3.30)
        wing = m.part('Wing' + label, yaw, pivot)

        # Iconic Circular Obsidian Ring-Turbine Wing Root Hub (Front & Back View)
        slab(wing, DARK, (s * .68, .60, 3.30), (.34, .22, .34), rot=(0, -s * 16, s * 10), chamfer=.06)
        wing.rod(DARK, (s * .74, .48, 3.32), (s * .74, .70, 3.32), .22, 12, .22)
        wing.rod(STEEL, (s * .74, .46, 3.32), (s * .74, .72, 3.32), .17, 12, .17, level=1)
        wing.rod(LAMP, (s * .74, .44, 3.32), (s * .74, .74, 3.32), .115, 10, .115)
        wing.rod(INK, (s * .74, .43, 3.32), (s * .74, .75, 3.32), .068, 8, .068, level=0)

        # 3 Menacing Jagged Obsidian Wing Blades fanning upward, outward, and downward
        blade_tips = [
            ((s * .80, .62, 3.40), (s * 2.26, 1.14, 4.72), .38, .07, .082, 2),
            ((s * .84, .64, 3.30), (s * 2.42, 1.22, 3.74), .32, .06, .074, 2),
            ((s * .80, .64, 3.16), (s * 2.04, 1.10, 2.66), .28, .05, .068, 2),
        ]
        for r_pt, t_pt, rc, tc, th, lvl in blade_tips:
            obsidian_wing_blade(wing, r_pt, t_pt, rc, tc, th, side=s, level=lvl)

        # Jagged obsidian secondary barbs jutting from upper wing spine (LOD 1)
        obsidian_wing_blade(wing, (s * 1.28, .80, 3.84), (s * 1.18, .82, 4.38),
                            .16, .035, .055, side=s, level=1)

        # Spectral Underworld Lightning Energy Webs crackling between the 3 dark blades!
        p_hub = Vector((s * .86, .64, 3.30))
        arc_paths = [
            # Between top & middle blade
            [Vector((s * 1.24, .76, 3.80)), Vector((s * 1.56, .88, 3.76)),
             Vector((s * 1.82, .98, 4.18)), Vector((s * 2.10, 1.08, 3.76))],
            # Between middle & bottom blade
            [p_hub, Vector((s * 1.38, .84, 3.24)), Vector((s * 1.70, .96, 3.46)),
             Vector((s * 1.98, 1.06, 3.04))],
            # Under-wing crackling soul-arcs
            [Vector((s * 1.16, .74, 3.04)), Vector((s * 1.48, .88, 2.86)),
             Vector((s * 1.72, .98, 2.94))],
        ]
        for chain in arc_paths:
            for a, b in zip(chain, chain[1:]):
                wing.rod(ACCENT, tuple(a), tuple(b), .024, 5, .016, level=1)
                wing.rod(LAMP, tuple(a), tuple(b), .013, 4, .010, level=0)

        wings.append((wing, s))
    return wings


def build_hades_armor_and_claws(m, yaw, arm_r, arm_l):
    """Dark obsidian collar, spiked demon pauldrons, angular knees & 3-toed armored claws."""
    # Deep obsidian central chest frame & cold glowing hexagonal soul-reactor
    yaw.rod(DARK, (0, -.40, 2.98), (0, -.51, 2.98), .24, 6, .21)
    yaw.rod(TEAM, (0, -.46, 2.98), (0, -.53, 2.98), .19, 6, .17, level=1)
    yaw.rod(LAMP, (0, -.50, 2.98), (0, -.57, 2.98), .15, 6, .13)
    slab(yaw, DARK, (0, -.37, 3.26), (.48, .18, .22), rot=(22, 0, 0), chamfer=.04)
    # Dark jagged gorget armor framing neck
    for s in (-1, 1):
        slab(yaw, DARK, (s * .38, -.26, 3.38), (.26, .18, .10), rot=(12, s * 16, 0), chamfer=.02, level=1)

    # Broad Spiked Demon Pauldrons mounted directly on ArmR / ArmL (zero floating!)
    for arm, s in ((arm_r, -1), (arm_l, 1)):
        slab(arm, DARK, (s * 1.04, 0.0, 3.22), (.70, .74, .34), rot=(0, -s * 20, 0),
             chamfer=.08, taper=(.88, .92))
        slab(arm, BONE, (s * 1.12, 0.0, 3.33), (.76, .70, .24), rot=(0, -s * 24, 0),
             chamfer=.08, taper=(.86, .92))
        slab(arm, TEAM, (s * 1.18, 0.0, 3.44), (.78, .72, .10), rot=(0, -s * 26, 0),
             chamfer=.04, taper=(.88, .94))
        # Outer downward dark obsidian shoulder skirt + glowing cyan side slit
        slab(arm, TEAM, (s * 1.38, 0.0, 3.16), (.18, .62, .26), rot=(0, -s * 16, 0), chamfer=.04)
        slab(arm, LAMP, (s * 1.45, -.04, 3.18), (.05, .26, .12), rot=(0, -s * 16, 0), level=0)

        # Twin Sharp Dark Obsidian Demon Spikes jutting upward from each Pauldron!
        arm.rod(DARK, (s * .96, -.04, 3.42), (s * 1.02, -.02, 3.84), .088, 6, .012)
        arm.rod(DARK, (s * 1.24, .02, 3.48), (s * 1.38, .06, 3.92), .082, 6, .012)
        arm.rod(STEEL, (s * 1.24, -.02, 3.48), (s * 1.34, .02, 3.80), .045, 6, .010, level=1)

    # Dark armored knee prows & menacing 3-toed obsidian foot claws (matches Hero Art)
    for s, label in ((-1, 'R'), (1, 'L')):
        shin = m.parts['Shin' + label]
        foot = m.parts['Foot' + label]
        slab(shin, TEAM, (s * .49, -.36, 1.30), (.31, .16, .38), rot=(15, 0, 0),
             chamfer=.05, taper=(.82, .88))
        slab(shin, LAMP, (s * .49, -.41, 1.40), (.14, .04, .08), rot=(15, 0, 0), level=0)
        # 3 sharp dark obsidian claw toes protruding cleanly from front of each foot
        fx = s * .55
        for dx, dz, length in ((-.11, .08, .24), (0.0, .09, .28), (.11, .08, .24)):
            foot.rod(DARK, (fx + dx, -.40, dz), (fx + dx * 1.15, -.40 - length, .035),
                     .052, 6, .018, level=1)


def build_hades_bident(m, arm_r):
    """Monumental Twin-Pronged Bident of Hades (Song Kich Dia Nguc) in Right Fist."""
    # Right fist center in titan_core.py is (-1.02, -.46, 2.15)
    p_grip = Vector((-1.05, -.48, 2.15))
    # Slight outward-forward lean clears spiked right pauldron cleanly & stays above floor
    u_staff = Vector((-0.13, -0.11, 0.985)).normalized()
    # Keep prong spread axis (e_spread) neatly aligned left-right in front view!
    spread_hint = Vector((1.0, -0.18, 0.0))
    e_spread = (spread_hint - u_staff * spread_hint.dot(u_staff)).normalized()
    e_depth = u_staff.cross(e_spread).normalized()

    bident = m.part('Bident', arm_r, tuple(p_grip))

    # 1. Long Dark Obsidian & Steel Ribbed Shaft (-1.78m to +1.06m around grip)
    bident.rod(DARK, tuple(p_grip - u_staff * 1.72), tuple(p_grip + u_staff * 1.08), .056, 10, .058)
    for k in range(5):
        off = -.34 + k * .17
        bident.rod(STEEL, tuple(p_grip + u_staff * off), tuple(p_grip + u_staff * (off + .05)),
                   .068, 8, .068, level=1)
    # Bottom pommel collar & glowing spectral ice-cyan butt spike (tip z >= 0.16m above ground!)
    p_bot = p_grip - u_staff * 1.66
    bident.rod(STEEL, tuple(p_bot + u_staff * .10), tuple(p_bot - u_staff * .06), .092, 8, .072)
    bident.rod(ACCENT, tuple(p_bot - u_staff * .04), tuple(p_bot - u_staff * .34), .078, 6, .012)
    bident.rod(LAMP, tuple(p_bot - u_staff * .05), tuple(p_bot - u_staff * .26), .046, 6, .010, level=0)

    # 2. Sculpted Dark Metal Winged Crossguard & Central Soul-Diamond Core
    p_guard = p_grip + u_staff * 1.18
    oriented_prism(bident, DARK, p_guard, e_spread, e_depth, u_staff,
                   [(-.20, .18, .15), (0.0, .38, .20), (.24, .22, .16)], chamfer_ratio=.18)
    # Glowing spectral diamond soul-core embedded at the heart of the Bident crossguard
    oriented_prism(bident, LAMP, p_guard + u_staff * .04, e_spread, e_depth, u_staff,
                   [(-.12, .05, .21), (0.0, .14, .23), (.14, .04, .21)], chamfer_ratio=.10)

    # Swept dark metal outer claw-wings flanking the base of the twin prongs
    for s in (-1, 1):
        c0 = p_guard + e_spread * (s * .14) - u_staff * .04
        c1 = p_guard + e_spread * (s * .44) + u_staff * .10
        c2 = p_guard + e_spread * (s * .52) + u_staff * .46
        bident.rod(DARK, tuple(c0), tuple(c1), .078, 8, .062)
        bident.rod(STEEL, tuple(c1), tuple(c2), .062, 6, .016)
        bident.rod(LAMP, tuple(c1 + u_staff * .04), tuple(c2 - u_staff * .08), .024, 5, .010, level=0)

        # 3. Twin Towering Translucent Spectral-Cyan Bident Prong Blades (+1.18m long!)
        p_prong_base = p_guard + e_spread * (s * .22) + u_staff * .16
        # Dark armored emitter socket at base of each prong
        oriented_prism(bident, DARK, p_prong_base, e_spread, e_depth, u_staff,
                       [(-.10, .16, .14), (.12, .14, .12)], chamfer_ratio=.16, level=1)

        # Main towering translucent crystal blade with razor-beveled tip
        p_blade = p_prong_base + u_staff * .64
        oriented_prism(
            bident, ACCENT, p_blade, e_spread, e_depth, u_staff,
            [(-.56, .14, .062), (-.42, .22, .072), (.24, .20, .064), (.62, .025, .018)],
            chamfer_ratio=.16)
        # Intense glowing solid inner plasma core running up each prong
        oriented_prism(
            bident, LAMP, p_blade - u_staff * .04, e_spread, e_depth, u_staff,
            [(-.48, .065, .080), (.20, .055, .074), (.50, .016, .024)],
            chamfer_ratio=0.0, level=1)
        # Rearward-swept sharp outer spectral barb on each prong
        b_root = p_prong_base + e_spread * (s * .09) + u_staff * .14
        b_tip = p_prong_base + e_spread * (s * .28) - u_staff * .04
        bident.rod(ACCENT, tuple(b_root), tuple(b_tip), .054, 6, .012, level=1)

    # 4. Crackling Underworld Soul-Lightning leaping between the twin prongs & down the shaft (LOD 0)
    for z_off in (.44, .76, 1.06):
        q_l = p_guard + u_staff * z_off - e_spread * .16
        q_m = p_guard + u_staff * (z_off + .09) + e_depth * .07
        q_r = p_guard + u_staff * z_off + e_spread * .16
        bident.rod(LAMP, tuple(q_l), tuple(q_m), .017, 4, .012, level=0)
        bident.rod(LAMP, tuple(q_m), tuple(q_r), .016, 4, .011, level=0)

    # Spiraling spectral lightning curling near the crossguard & bottom spike (Hero Art)
    for k in range(3):
        a0, a1 = k * 1.4, (k + 1) * 1.4
        s0 = p_grip - u_staff * (.85 + k * .26) + (e_spread * cos(a0) + e_depth * sin(a0)) * .11
        s1 = p_grip - u_staff * (.85 + (k + 1) * .26) + (e_spread * cos(a1) + e_depth * sin(a1)) * .12
        bident.rod(LAMP, tuple(s0), tuple(s1), .015, 4, .011, level=0)

    m.part('GroundMuzzle', bident, tuple(p_guard + u_staff * 1.42))
    return bident


def build_hades_obsidian_shield(m, arm_l):
    """Heavy Dark Obsidian Coffin/Kite Tactical Shield mounted cleanly on Left Forearm (+X)."""
    # Left forearm midpoint in titan_core.py is (0.99, -.08, 2.29), sloped ~20 deg forward-down.
    pivot = (1.23, -.12, 2.22)
    c_sh = Vector(pivot)
    shield = m.part('HadesShield', arm_l, pivot)

    # Orthonormal shield basis hugging the outer left forearm seamlessly
    e_up = Vector((-0.05, 0.30, 0.95)).normalized()
    out_hint = Vector((0.94, -0.34, 0.0))
    e_out = (out_hint - e_up * out_hint.dot(e_up)).normalized()
    e_wide = e_up.cross(e_out).normalized()

    # Heavy dark mounting bracket bolting shield cleanly to left forearm armor
    shield.rod(DARK, (1.03, -.10, 2.24), tuple(c_sh - e_out * .04), .11, 8, .09)
    shield.rod(STEEL, (1.06, -.10, 2.24), tuple(c_sh - e_out * .02), .085, 8, .085, level=1)

    # 1. Core Dark Obsidian Hexagonal Coffin Armor Hull (Detail Breakdown middle right)
    oriented_prism(
        shield, DARK, c_sh, e_wide, e_out, e_up,
        [(-.54, .26, .085), (-.22, .48, .105), (.28, .54, .110), (.46, .34, .090)],
        chamfer_ratio=.20)
    # Armored raised outer dark-steel face plate
    oriented_prism(
        shield, STEEL, c_sh + e_out * .055, e_wide, e_out, e_up,
        [(-.46, .20, .055), (-.14, .40, .070), (.24, .44, .072), (.38, .26, .055)],
        chamfer_ratio=.18, level=1)

    # 2. Iconic Top Notched Crown Fangs & Bottom Split Obsidian Fangs (Detail Breakdown)
    for s in (-1, 1):
        # Upper twin notched crown plates
        oriented_prism(
            shield, DARK, c_sh + e_wide * (s * .16) + e_up * .46 + e_out * .02,
            e_wide, e_out, e_up,
            [(-.08, .17, .095), (.12, .13, .080), (.20, .06, .055)],
            chamfer_ratio=.16, level=1)
        # Lower twin split obsidian fangs
        oriented_prism(
            shield, DARK, c_sh + e_wide * (s * .13) - e_up * .54 + e_out * .02,
            e_wide, e_out, e_up,
            [(-.18, .05, .055), (-.06, .13, .080), (.10, .16, .090)],
            chamfer_ratio=.16, level=1)
        # Side beveled obsidian wing-guards + royal-blue outer trim
        oriented_prism(
            shield, TEAM, c_sh + e_wide * (s * .26) + e_up * .12 + e_out * .045,
            e_wide, e_out, e_up,
            [(-.24, .09, .055), (.18, .11, .060), (.28, .05, .045)],
            chamfer_ratio=.14, level=1)

    # 3. Recessed Central Hexagonal Glowing Cyan Soul-Core & Lower Energy Veins
    p_core = c_sh + e_up * .14 + e_out * .085
    shield.rod(INK, tuple(p_core - e_out * .02), tuple(p_core + e_out * .04), .16, 6, .14)
    shield.rod(LAMP, tuple(p_core + e_out * .02), tuple(p_core + e_out * .06), .11, 6, .095)
    shield.rod(ACCENT, tuple(p_core + e_out * .05), tuple(p_core + e_out * .075), .075, 6, .065, level=0)

    # Glowing spectral cyan V-channels running down the lower shield face
    for s in (-1, 1):
        v0 = c_sh + e_wide * (s * .15) + e_up * .04 + e_out * .095
        v1 = c_sh + e_wide * (s * .12) - e_up * .38 + e_out * .090
        shield.rod(LAMP, tuple(v0), tuple(v1), .022, 6, .016, level=1)
        # Upper flank energy accent vents (LOD 0)
        u0 = c_sh + e_wide * (s * .21) + e_up * .28 + e_out * .095
        u1 = c_sh + e_wide * (s * .17) + e_up * .40 + e_out * .090
        shield.rod(LAMP, tuple(u0), tuple(u1), .018, 5, .014, level=0)

    return shield


# ---------------------------------------------------------------------------
# Main Hades Model Assembly & Cold Sovereign Combat Animations
# ---------------------------------------------------------------------------

def build_hades(lod):
    m = Model('Hades', 22, lod)
    rig = build_heroic_chassis(m)
    yaw, head, arm_r, arm_l = rig['yaw'], rig['head'], rig['arm_r'], rig['arm_l']

    build_hades_skull_helmet(head)
    wings = build_hades_obsidian_wings(m, yaw)
    build_hades_armor_and_claws(m, yaw, arm_r, arm_l)
    bident = build_hades_bident(m, arm_r)
    shield = build_hades_obsidian_shield(m, arm_l)

    # --- Hades Cold, Commanding Sovereign Animations (strictly 1 axis per part per clip) ---
    # Ground judgment strike: deliberate lethal Bident thrust while raising Obsidian Shield
    arm_r.motion('fire_ground', 'rx', [(0, 0), (.20, 36), (.46, -74), (.78, -18), (1, 0)])
    bident.motion('fire_ground', 'rx', [(0, 0), (.20, 22), (.46, -42), (.78, -10), (1, 0)])
    arm_l.motion('fire_ground', 'rx', [(0, 0), (.18, -38), (.64, -34), (1, 0)])
    shield.motion('fire_ground', 'ry', [(0, 0), (.18, -18), (.64, -16), (1, 0)])
    yaw.motion('fire_ground', 'rz', [(0, 0), (.20, 16), (.46, -24), (.82, -5), (1, 0)])

    # Anti-air underworld soul-bolt: raise Bident skyward to unleash lightning storm
    arm_r.motion('fire_air', 'rx', [(0, 0), (.20, -62), (.66, -62), (.88, -14), (1, 0)])
    bident.motion('fire_air', 'rx', [(0, 0), (.20, -18), (.66, -18), (1, 0)])
    arm_l.motion('fire_air', 'rx', [(0, 0), (.22, -26), (.66, -22), (1, 0)])
    yaw.motion('fire_air', 'rz', [(0, 0), (.20, -12), (.66, -10), (1, 0)])

    # Tilt Bident safely upward-forward during crouch deploy/fold so bottom spike clears floor
    fold_anim(bident, 'rx', 32)

    # Menacing dark obsidian wings: slow predatory breathing, violent flare on attack & tight fold
    for wing, s in wings:
        waves(wing, 'idle_loop', 'rz', -s * 2.4)
        waves(wing, 'move_loop', 'rz', -s * 4.8)
        wing.motion('fire_ground', 'rz', [(0, 0), (.20, s * 18), (.62, s * 12), (1, 0)])
        wing.motion('fire_air', 'rz', [(0, 0), (.20, s * 22), (.66, s * 16), (1, 0)])
        fold_anim(wing, 'rz', -s * 46)

    return m


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument('--no-render', action='store_true')
    args = parser.parse_args(argv)

    end_frame = reset_clips()
    run_build(
        slug='hades',
        blend_name='BattleSpace_Hades.blend',
        build_fn=build_hades,
        theme=THEME,
        accent_cfg=ACCENT_CFG,
        frame_end=end_frame,
        light_scale=2.2,
        ref_image=REF_IMAGE,
        do_render=not args.no_render,
    )