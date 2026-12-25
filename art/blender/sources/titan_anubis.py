"""Standalone Titan Anubis script (Monumental Ancient Egyptian God-King build).
Strictly aligned to Anubis_3d.png; uses shared heroic chassis from titan_core.py.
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

# Royal Egyptian alabaster-white, lapis-lazuli cobalt blue & sacred cyan plasma
THEME = {
    'ink': (.012, .017, .030),
    'dark': (.042, .064, .105),
    'steel': (.15, .21, .28),
    'bone': (.82, .87, .91),
    'team': (.03, .24, .82),
    'lamp': (.04, .95, 1.0),
}
# 4th material slot: radiant translucent sacred-cyan crystal for Khopesh blade & thruster flares
ACCENT_CFG = {
    'name': 'BS_Khopesh',
    'color': (.14, .95, 1.0),
    'metal': .08,
    'rough': .10,
    'alpha': .62,
    'emission': 3.4,
}
REF_IMAGE = 'Anubis_3d.png'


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


def build_ankh_emblem(part, center, e_wide, e_out, e_up, scale=1.0, mat=LAMP, level=1):
    """Sculpted sacred Egyptian Ankh symbol oriented cleanly on any armor/shield plane."""
    if part.lod > level:
        return
    c = Vector(center)
    s = scale
    # Lower vertical pillar
    part.rod(mat, tuple(c - e_up * (.13 * s)), tuple(c + e_up * (.01 * s)),
             .022 * s, 6, .022 * s, level=level)
    # Horizontal crossbar
    part.rod(mat, tuple(c - e_wide * (.095 * s) + e_up * (.01 * s)),
             tuple(c + e_wide * (.095 * s) + e_up * (.01 * s)),
             .020 * s, 6, .020 * s, level=level)
    # Upper Ankh teardrop loop (6-segment ring)
    loop_pts = [
        c + e_up * (.01 * s),
        c + e_wide * (.058 * s) + e_up * (.075 * s),
        c + e_wide * (.042 * s) + e_up * (.135 * s),
        c + e_up * (.155 * s),
        c - e_wide * (.042 * s) + e_up * (.135 * s),
        c - e_wide * (.058 * s) + e_up * (.075 * s),
        c + e_up * (.01 * s),
    ]
    for a, b in zip(loop_pts, loop_pts[1:]):
        part.rod(mat, tuple(a + e_out * (.005 * s)), tuple(b + e_out * (.005 * s)),
                 .018 * s, 5, .018 * s, level=level)


# ---------------------------------------------------------------------------
# Anubis Ancient Egyptian God-King Modules (matching Anubis_3d.png)
# ---------------------------------------------------------------------------

def build_anubis_jackal_head(head):
    """Elongated mechanical Jackal head, towering pointed ears & striped Nemes crown."""
    # 1. Sculpted Elongated Mechanical Jackal Snout protruding forward (-Y)
    # Upper ceramic-white tapered snout bridge (from brow y=-.22 to nose y=-.61)
    head.shell(BONE, [
        (-.60, 0.0, 3.60, .15, .13),
        (-.44, 0.0, 3.66, .25, .21),
        (-.22, 0.0, 3.74, .42, .34),
        (.06, 0.0, 3.78, .44, .34),
    ], cut=.20)
    # Royal-blue Pharaoh forehead ridge & central glowing cyan third-eye crest
    slab(head, TEAM, (0, -.26, 3.85), (.18, .30, .10), rot=(18, 0, 0), chamfer=.03)
    slab(head, LAMP, (0, -.39, 3.79), (.07, .12, .05), rot=(22, 0, 0), chamfer=.015)
    # Dark obsidian nose tip & sculpted lower mechanical canine jaw
    slab(head, INK, (0, -.61, 3.59), (.11, .07, .09), rot=(-12, 0, 0), chamfer=.02)
    slab(head, DARK, (0, -.42, 3.51), (.18, .34, .11), rot=(-6, 0, 0), chamfer=.03)
    slab(head, BONE, (0, -.40, 3.54), (.21, .28, .08), rot=(-6, 0, 0), chamfer=.02, level=1)

    # Fierce slanted glowing cyan Jackal eyes on the outer brow slopes
    for s in (-1, 1):
        slab(head, INK, (s * .145, -.35, 3.71), (.13, .10, .075), rot=(8, -s * 12, -s * 34))
        slab(head, LAMP, (s * .152, -.365, 3.715), (.105, .065, .042), rot=(8, -s * 12, -s * 34))
        # Armored circular ear temple rings
        head.rod(DARK, (s * .23, -.02, 3.68), (s * .30, -.02, 3.68), .11, 10, .10, level=1)
        head.rod(TEAM, (s * .29, -.02, 3.68), (s * .32, -.02, 3.68), .085, 10, .078, level=1)
        head.rod(LAMP, (s * .315, -.02, 3.68), (s * .335, -.02, 3.68), .048, 8, .042, level=0)

    # 2. Towering Pointed Jackal Ears (rising cleanly to z=4.56m!)
    for s in (-1, 1):
        e_base = Vector((s * .16, -.02, 3.84))
        e_tip = Vector((s * .29, .08, 4.56))
        e1, e2, e3 = ortho_basis(e_tip - e_base, Vector((0, -1, 0)))
        e_len = (e_tip - e_base).length
        e_mid = (e_base + e_tip) * .5
        # Ceramic white outer ear shell
        oriented_prism(
            head, BONE, e_mid, e1, e2, e3,
            [(-e_len * .50, .16, .20), (e_len * .08, .13, .16), (e_len * .50, .025, .03)],
            chamfer_ratio=.16)
        # Royal-blue outer ear edge trim
        oriented_prism(
            head, TEAM, e_mid + e1 * (s * .03), e1, e2, e3,
            [(-e_len * .44, .11, .14), (e_len * .22, .08, .10), (e_len * .46, .018, .02)],
            chamfer_ratio=.12, level=1)
        # Dark recessed inner ear trough + glowing cyan inner sensory circuit strip!
        oriented_prism(
            head, DARK, e_mid - e2 * .055, e1, e2, e3,
            [(-e_len * .40, .10, .08), (e_len * .26, .06, .05)],
            chamfer_ratio=.08, level=1)
        oriented_prism(
            head, LAMP, e_mid - e2 * .085, e1, e2, e3,
            [(-e_len * .34, .055, .032), (e_len * .28, .024, .020)],
            chamfer_ratio=0.0, level=0)

    # 3. Striped Pharaoh Nemes Crown Hood (Back & Upper Sides on Head; matches Back & Side Views)
    # Alternating royal-blue and alabaster-white curved horizontal bands over the rear skull
    for j in range(6):
        mat = TEAM if j % 2 == 0 else BONE
        z_b = 3.84 - j * .082
        y_b = .10 + j * .042
        w_b = .48 + j * .035
        slab(head, mat, (0, y_b, z_b), (w_b, .28, .084), rot=(-18, 0, 0),
             chamfer=.08, level=2 if j % 2 == 0 else 1)
        # Upper side temples of Nemes flanking the cheeks
        if j < 4:
            for s in (-1, 1):
                slab(head, mat, (s * (.25 + j * .026), -.02 + j * .018, z_b - .04),
                     (.13, .28, .082), rot=(-10, -s * 14, 0), chamfer=.02, level=1)


def build_anubis_chest_and_nemes_lappets(yaw):
    """Striped Pharaoh Nemes lappets on collarbone, Usekh neck ribs & glowing chest Ankh."""
    # Curved Egyptian Usekh broad collar at throat with glowing cyan segments
    slab(yaw, DARK, (0, -.34, 3.32), (.54, .22, .18), rot=(22, 0, 0), chamfer=.05)
    for k in range(5):
        kx = (k - 2) * .085
        slab(yaw, LAMP, (kx, -.42, 3.30 - abs(kx) * .12), (.038, .05, .10),
             rot=(22, 0, -kx * 45), level=0)

    # Iconic Striped Nemes Lappets draping over both sides of the upper chest (Front View)
    for s in (-1, 1):
        for j in range(5):
            mat = TEAM if j % 2 == 0 else BONE
            lz = 3.44 - j * .078
            lx = s * (.36 - j * .014)
            ly = -.24 - j * .048
            slab(yaw, mat, (lx, ly, lz), (.23, .14, .080), rot=(18, s * 10, -s * 14),
                 chamfer=.02, level=2 if j % 2 == 0 else 1)

    # Central Sacred Medallion housing the Glowing Cyan ANKH Emblem on Chest!
    slab(yaw, DARK, (0, -.44, 2.98), (.36, .16, .42), rot=(10, 0, 0), chamfer=.06, taper=(.84, .92))
    slab(yaw, TEAM, (0, -.49, 2.98), (.28, .08, .34), rot=(10, 0, 0), chamfer=.04, taper=(.86, .92))
    e_wide = Vector((1, 0, 0))
    e_out = Vector((0, -0.985, 0.174)).normalized()
    e_up = Vector((0, 0.174, 0.985)).normalized()
    build_ankh_emblem(yaw, (0, -.535, 2.97), e_wide, e_out, e_up, scale=.98, mat=LAMP, level=2)


def build_anubis_pauldrons_and_claws(m, arm_r, arm_l):
    """Wide stepped Pharaoh pauldrons etched with glowing cyan hieroglyphs & jackal foot claws."""
    for arm, s in ((arm_r, -1), (arm_l, 1)):
        # Broad flat-topped stepped Egyptian Pauldron (monumental shoulder width)
        slab(arm, DARK, (s * 1.06, 0.0, 3.22), (.74, .76, .34), rot=(0, -s * 18, 0),
             chamfer=.07, taper=(.88, .92))
        slab(arm, BONE, (s * 1.18, 0.0, 3.35), (.88, .76, .24), rot=(0, -s * 24, 0),
             chamfer=.07, taper=(.90, .94))
        # Recessed lapis-blue panel on the front-outer slope carrying glowing hieroglyphic runes
        slab(arm, TEAM, (s * 1.24, -.04, 3.43), (.72, .56, .10), rot=(0, -s * 24, 0),
             chamfer=.03, level=1)
        # Raised ceramic-white Egyptian architectural cornice border along upper pauldron ridge
        slab(arm, BONE, (s * 1.26, -.32, 3.46), (.84, .10, .09), rot=(0, -s * 24, 0),
             chamfer=.02, level=1)
        slab(arm, BONE, (s * 1.26, .32, 3.46), (.84, .10, .09), rot=(0, -s * 24, 0),
             chamfer=.02, level=1)
        # Lower royal-blue skirt plate + glowing cyan vent
        slab(arm, TEAM, (s * 1.38, 0.0, 3.14), (.22, .64, .22), rot=(0, -s * 14, 0), chamfer=.04)
        slab(arm, LAMP, (s * 1.46, -.04, 3.16), (.05, .24, .09), rot=(0, -s * 14, 0), level=0)

        # Glowing Cyan Ancient Hieroglyphic Glyphs inscribed across each shoulder slope (LOD 0)
        for j, (dx, dy, w_g, d_g) in enumerate([
            (s * 1.04, -.12, .12, .035),
            (s * 1.18, -.02, .04, .16),
            (s * 1.28, .08, .14, .035),
            (s * 1.38, -.08, .09, .09),
        ]):
            gz = 3.44 + (abs(dx) - 1.18) * .42 + .04
            slab(arm, LAMP, (dx, dy, gz), (w_g, d_g, .025), rot=(0, -s * 24, 0), level=0)

    # Prominent royal-blue marine/desert knee armor & 3-toed canine Jackal foot claws!
    for s, label in ((-1, 'R'), (1, 'L')):
        shin = m.parts['Shin' + label]
        foot = m.parts['Foot' + label]
        slab(shin, TEAM, (s * .49, -.36, 1.30), (.31, .16, .38), rot=(15, 0, 0),
             chamfer=.05, taper=(.82, .88))
        # Sculpted 3-toed armored jackal paw claws protruding cleanly at foot front
        fx = s * .55
        for dx, dz, length in ((-.115, .085, .22), (0.0, .095, .28), (.115, .085, .22)):
            foot.rod(BONE, (fx + dx, -.38, dz), (fx + dx * 1.12, -.38 - length * .68, .06),
                     .056, 6, .040, level=1)
            foot.rod(DARK, (fx + dx * 1.12, -.38 - length * .68, .06),
                     (fx + dx * 1.18, -.38 - length, .028), .040, 6, .016, level=1)


def build_anubis_obelisk_pack(m, yaw):
    """Monumental 6-Pylon Radial Obelisk Crown-Pack (3 towering pylons per side) + plasma jets."""
    wings = []
    for s, label in ((-1, 'R'), (1, 'L')):
        # Main lower dual thruster plasma jet plumes (LOD 0)
        yaw.rod(ACCENT, (s * .36, .74, 2.48), (s * .48, 1.04, 1.98), .135, 8, .022, level=0)

        # Articulated 3-Obelisk Radiant Fan Wing per side (clearly visible Front / Side / Back)
        pivot = (s * .48, .58, 3.22)
        wing = m.part('Wing' + label, yaw, pivot)
        # Armored cylindrical pylon manifold hub
        slab(wing, DARK, (s * .58, .62, 3.22), (.32, .26, .38), rot=(0, -s * 14, s * 10), chamfer=.06)
        wing.rod(STEEL, (s * .68, .62, 3.22), (s * .76, .62, 3.22), .14, 10, .12, level=1)

        # 3 Tapered Egyptian Obelisk Energy Spires fanning upward & outward!
        obelisk_specs = [
            # (root_pt, tip_pt, base_w, base_d, level)
            ((s * .48, .64, 3.36), (s * .86, .98, 4.76), .24, .22, 2),   # Inner towering spire
            ((s * .62, .66, 3.30), (s * 1.62, 1.16, 4.34), .23, .20, 2), # Middle sweeping spire
            ((s * .64, .64, 3.10), (s * 1.68, 1.14, 3.16), .20, .18, 2), # Lower flanking spire
        ]
        for r_pt, t_pt, bw, bd, lvl in obelisk_specs:
            p0, p1 = Vector(r_pt), Vector(t_pt)
            e1, e2, e3 = ortho_basis(p1 - p0, Vector((0, -1, 0)))
            o_len = (p1 - p0).length
            o_mid = (p0 + p1) * .5
            # Ceramic-white tapered obelisk body with sharp pyramidion tip
            oriented_prism(
                wing, BONE, o_mid, e1, e2, e3,
                [(-o_len * .50, bw, bd),
                 (o_len * .36, bw * .64, bd * .64),
                 (o_len * .50, bw * .24, bd * .24)],
                chamfer_ratio=.18, level=lvl)
            # Royal-blue dark armored collar near base
            oriented_prism(
                wing, TEAM, p0 + e3 * (o_len * .20), e1, e2, e3,
                [(-o_len * .14, bw * .98, bd * .98), (o_len * .14, bw * .88, bd * .88)],
                chamfer_ratio=.16, level=1)
            # Glowing sacred cyan energy strip inlaid along the front & outer faces of the obelisk
            oriented_prism(
                wing, LAMP, o_mid + e3 * (o_len * .16), e1, e2, e3,
                [(-o_len * .18, bw * .34, bd * .96), (o_len * .22, bw * .22, bd * .72)],
                chamfer_ratio=0.0, level=1)
            # Glowing cyan crystal capstone tip (LOD 0)
            oriented_prism(
                wing, ACCENT, p1 - e3 * .04, e1, e2, e3,
                [(-.06, bw * .42, bd * .42), (.07, bw * .14, bd * .14)],
                chamfer_ratio=.12, level=0)

        # Twin secondary jet-booster nozzles & radiant cyan plumes blasting between the obelisks!
        n_base = Vector((s * .68, .72, 3.30))
        n_tip = Vector((s * 1.18, 1.04, 3.68))
        wing.rod(DARK, tuple(n_base), tuple(n_base + (n_tip - n_base) * .42), .12, 8, .14, level=1)
        wing.rod(ACCENT, tuple(n_base + (n_tip - n_base) * .40), tuple(n_tip + (n_tip - n_base) * .55),
                 .10, 8, .018, level=0)

        wings.append((wing, s))
    return wings


def build_anubis_khopesh_halberd(m, arm_r):
    """Colossal Crescent Khopesh-Halberd of Anubis (~3.45m) in Right Fist, zero clipping."""
    # Right fist center in titan_core.py is (-1.02, -.46, 2.15)
    p_grip = Vector((-1.05, -.48, 2.15))
    # Outward-forward lean clears broad right pauldron cleanly (+0.29m forward clearance!)
    u_staff = Vector((-0.20, -0.15, 0.968)).normalized()
    # Blade sweep plane (e_blade) faces outward-left (-X) & forward so crescent reads dramatically in Front View!
    blade_hint = Vector((-0.94, -0.34, 0.0))
    e_blade = (blade_hint - u_staff * blade_hint.dot(u_staff)).normalized()
    e_thick = u_staff.cross(e_blade).normalized()

    halberd = m.part('Halberd', arm_r, tuple(p_grip))

    # 1. Long Dark-Metal Polearm Shaft with Recessed Glowing Cyan Energy Channel
    halberd.rod(DARK, tuple(p_grip - u_staff * 1.72), tuple(p_grip + u_staff * 1.24), .055, 10, .058)
    for k in range(5):
        off = -.34 + k * .17
        halberd.rod(STEEL, tuple(p_grip + u_staff * off), tuple(p_grip + u_staff * (off + .05)),
                    .066, 8, .066, level=1)
    # Glowing cyan conduit bar inlaid along lower half of shaft (matches Anubis_3d.png!)
    p_strip = p_grip - u_staff * 1.02
    oriented_prism(halberd, LAMP, p_strip, e_blade, e_thick, u_staff,
                   [(-.46, .036, .124), (.46, .036, .124)], chamfer_ratio=0.0, level=1)

    # Bottom weighted Egyptian diamond counterweight spearhead (tip z >= 0.18m above ground!)
    p_bot = p_grip - u_staff * 1.66
    halberd.rod(BONE, tuple(p_bot + u_staff * .10), tuple(p_bot - u_staff * .05), .092, 8, .078)
    oriented_prism(halberd, BONE, p_bot - u_staff * .16, e_blade, e_thick, u_staff,
                   [(-.18, .028, .024), (-.02, .16, .082), (.12, .085, .070)], chamfer_ratio=.14)
    oriented_prism(halberd, LAMP, p_bot - u_staff * .16, e_blade, e_thick, u_staff,
                   [(-.11, .020, .096), (-.01, .075, .098), (.07, .025, .090)],
                   chamfer_ratio=0.0, level=0)

    # 2. Sculpted Ceremonial Halberd Emitter Housing & Glowing Curved Plasma Conduit Tube
    p_neck = p_grip + u_staff * 1.16
    oriented_prism(halberd, BONE, p_neck, e_blade, e_thick, u_staff,
                   [(-.26, .17, .15), (0.0, .24, .18), (.28, .20, .16)], chamfer_ratio=.18)
    oriented_prism(halberd, DARK, p_neck + u_staff * .04, e_blade, e_thick, u_staff,
                   [(-.18, .22, .12), (.20, .22, .12)], chamfer_ratio=.14, level=1)
    # Glowing cyan vertical plasma core window on emitter body
    oriented_prism(halberd, LAMP, p_neck + u_staff * .06, e_blade, e_thick, u_staff,
                   [(-.16, .085, .195), (.16, .085, .195)], chamfer_ratio=.08)
    # Apex glowing cyan pyramidion crystal finial above the emitter head
    p_apex = p_neck + u_staff * .40
    oriented_prism(halberd, ACCENT, p_apex, e_blade, e_thick, u_staff,
                   [(-.14, .12, .072), (-.04, .15, .082), (.18, .022, .018)], chamfer_ratio=.14)
    oriented_prism(halberd, LAMP, p_apex - u_staff * .02, e_blade, e_thick, u_staff,
                   [(-.10, .055, .092), (.12, .015, .028)], chamfer_ratio=0.0, level=0)

    # Iconic Curved Glowing Cyan Plasma Conduit Tube looping around the Halberd neck (Hero Art!)
    tube_ctrl = [
        p_grip + u_staff * .68 + e_blade * .04,
        p_grip + u_staff * .76 + e_blade * .26,
        p_grip + u_staff * .98 + e_blade * .28,
        p_grip + u_staff * 1.14 + e_blade * .14,
    ]
    t_steps = 6 if halberd.lod == 0 else 4
    t_pts = [catmull_point(tube_ctrl, k / t_steps) for k in range(t_steps + 1)]
    for a, b in zip(t_pts, t_pts[1:]):
        halberd.rod(LAMP, tuple(a), tuple(b), .028, 6, .028, level=1)

    # Rear Ceremonial Crescent Counter-Axe Blade (on -e_blade side)
    r_base = p_neck - e_blade * .10 + u_staff * .08
    r_ctrl = [
        r_base - u_staff * .22 - e_blade * .10,
        r_base - u_staff * .04 - e_blade * .28,
        r_base + u_staff * .22 - e_blade * .26,
        r_base + u_staff * .38 - e_blade * .14,
    ]
    for k in range(len(r_ctrl) - 1):
        a, b = r_ctrl[k], r_ctrl[k + 1]
        se1, se2, se3 = ortho_basis(b - a, e_thick)
        seg_l = (b - a).length
        oriented_prism(halberd, ACCENT, (a + b) * .5, se1, se2, se3,
                       [(-seg_l * .56, .052, .14), (seg_l * .56, .042, .12)],
                       chamfer_ratio=.14, level=1)

    # 3. Colossal Sweeping Crescent KHOPESH Energy Blade (+e_blade side, towering +1.28m!)
    # Sweeps downward to a menacing lower beard hook, arches wide outward, then curves sharply skyward!
    k_ctrl = [
        p_neck - u_staff * .34 + e_blade * .32,
        p_neck - u_staff * .10 + e_blade * .50,
        p_neck + u_staff * .26 + e_blade * .58,
        p_neck + u_staff * .68 + e_blade * .52,
        p_neck + u_staff * 1.06 + e_blade * .32,
        p_neck + u_staff * 1.38 + e_blade * .04,
    ]
    b_segs = 8 if halberd.lod == 0 else (6 if halberd.lod == 1 else 4)
    b_pts = [catmull_point(k_ctrl, k / b_segs) for k in range(b_segs + 1)]

    # Dual structural dark-steel mounting struts clamping the crescent blade to the emitter
    halberd.rod(STEEL, tuple(p_neck - u_staff * .10 + e_blade * .10),
                tuple(b_pts[1] - e_blade * .06), .062, 6, .048)
    halberd.rod(STEEL, tuple(p_neck + u_staff * .24 + e_blade * .10),
                tuple(b_pts[max(2, b_segs // 2)] - e_blade * .08), .065, 6, .048)

    for k in range(b_segs):
        a, b = b_pts[k], b_pts[k + 1]
        seg_vec = b - a
        seg_len = seg_vec.length
        e_seg = seg_vec.normalized()
        # Keep blade width strictly in the (e_blade, u_staff) plane and thickness along e_thick!
        e_rad = e_thick.cross(e_seg).normalized()
        if e_rad.dot(e_blade) < 0:
            e_rad = -e_rad
        f0 = k / b_segs
        f1 = (k + 1) / b_segs
        # Broad intimidating crescent width peaking along the mid-upper curve, tapering to razor point
        w0 = .08 if k == 0 else (.29 * sin(pi * (0.14 + 0.78 * f0)) + .07)
        w1 = .028 if k == b_segs - 1 else (.29 * sin(pi * (0.14 + 0.78 * f1)) + .07)
        th0 = .056 * (1.0 - .55 * f0)
        th1 = .056 * (1.0 - .55 * f1)
        mid = (a + b) * .5

        # Translucent glowing sacred-cyan Khopesh crystal blade segment
        oriented_prism(halberd, ACCENT, mid, e_rad, e_thick, e_seg,
                       [(-seg_len * .55, w0, th0), (seg_len * .55, w1, th1)],
                       chamfer_ratio=.16)
        # Blazing solid cyan cutting edge along outer crescent rim (LOD 0-1)
        oriented_prism(halberd, LAMP, mid + e_rad * ((w0 + w1) * .20), e_rad, e_thick, e_seg,
                       [(-seg_len * .52, w0 * .34, th0 * 1.24), (seg_len * .52, w1 * .34, th1 * 1.24)],
                       chamfer_ratio=0.0, level=1)
        # Inner dark armored spine backing the lower half of the blade (LOD 1)
        if k < b_segs - 2:
            oriented_prism(halberd, STEEL, mid - e_rad * ((w0 + w1) * .26), e_rad, e_thick, e_seg,
                           [(-seg_len * .50, w0 * .26, th0 * 1.32), (seg_len * .50, w1 * .26, th1 * 1.32)],
                           chamfer_ratio=.10, level=1)

    m.part('GroundMuzzle', halberd, tuple(b_pts[-1] + u_staff * .08))
    return halberd


def build_anubis_ankh_shield(m, arm_l):
    """Sacred Egyptian Ankh Buckler-Blaster Shield mounted cleanly on Left Forearm (+X)."""
    pivot = (1.23, -.12, 2.22)
    c_sh = Vector(pivot)
    shield = m.part('AnkhShield', arm_l, pivot)

    # Orthonormal shield basis aligned cleanly to titan_core left forearm slope
    e_up = Vector((-0.05, 0.30, 0.95)).normalized()
    out_hint = Vector((0.94, -0.34, 0.0))
    e_out = (out_hint - e_up * out_hint.dot(e_up)).normalized()
    e_wide = e_up.cross(e_out).normalized()

    # Heavy mounting clamp bolting shield directly onto left forearm
    shield.rod(DARK, (1.03, -.10, 2.24), tuple(c_sh - e_out * .04), .11, 8, .09)

    # 1. Alabaster-White & Dark-Frame Tapered Egyptian Buckler Hull (Detail Breakdown middle right)
    oriented_prism(
        shield, DARK, c_sh, e_wide, e_out, e_up,
        [(-.44, .24, .085), (-.14, .44, .105), (.28, .48, .105), (.44, .30, .085)],
        chamfer_ratio=.20)
    oriented_prism(
        shield, BONE, c_sh + e_out * .05, e_wide, e_out, e_up,
        [(-.38, .20, .062), (-.10, .42, .078), (.26, .46, .078), (.40, .28, .060)],
        chamfer_ratio=.18)

    # Central Royal-Blue Pentagonal Medallion Boss bearing the Glowing Cyan ANKH!
    c_boss = c_sh + e_up * .12 + e_out * .088
    oriented_prism(
        shield, TEAM, c_boss, e_wide, e_out, e_up,
        [(-.18, .14, .048), (.06, .26, .054), (.20, .18, .046)],
        chamfer_ratio=.14)
    build_ankh_emblem(shield, c_boss + e_out * .032, e_wide, e_out, e_up,
                      scale=1.08, mat=LAMP, level=2)

    # Twin Top Notched Plates & Twin Lower Armored Blade-Fangs flanking Forearm Plasma Cannon!
    for s in (-1, 1):
        # Upper notched shield crown tabs
        oriented_prism(
            shield, BONE, c_sh + e_wide * (s * .14) + e_up * .45 + e_out * .03,
            e_wide, e_out, e_up,
            [(-.07, .14, .075), (.11, .10, .060), (.16, .05, .042)],
            chamfer_ratio=.14, level=1)
        # Lower twin sharp white blade-fangs extending past left fist
        oriented_prism(
            shield, BONE, c_sh + e_wide * (s * .14) - e_up * .54 + e_out * .03,
            e_wide, e_out, e_up,
            [(-.24, .035, .042), (-.06, .12, .068), (.16, .14, .078)],
            chamfer_ratio=.14)
        # Side dark exhaust louvers (LOD 0)
        for k in range(3):
            oriented_prism(
                shield, DARK, c_sh + e_wide * (s * .20) + e_up * (.05 + k * .065) + e_out * .088,
                e_wide, e_out, e_up,
                [(-.015, .055, .025), (.015, .055, .025)], chamfer_ratio=0.0, level=0)

    # Recessed Central Forearm Plasma Blaster Barrel tucked between the twin lower fangs
    b_top = c_sh - e_up * .20 + e_out * .05
    b_tip = c_sh - e_up * .62 + e_out * .05
    shield.rod(DARK, tuple(b_top), tuple(b_tip), .068, 8, .058)
    shield.rod(LAMP, tuple(b_top - e_up * .08 + e_out * .035),
               tuple(b_tip + e_up * .08 + e_out * .035), .036, 6, .032, level=1)
    shield.rod(ACCENT, tuple(b_tip), tuple(b_tip - e_up * .06), .050, 8, .036, level=0)
    m.part('BlasterMuzzle', shield, tuple(b_tip - e_up * .09))

    return shield


# ---------------------------------------------------------------------------
# Main Anubis Model Assembly & Monumental Pharaoh-God Animations
# ---------------------------------------------------------------------------

def build_anubis(lod):
    m = Model('Anubis', 21, lod)
    rig = build_heroic_chassis(m)
    yaw, head, arm_r, arm_l = rig['yaw'], rig['head'], rig['arm_r'], rig['arm_l']

    build_anubis_jackal_head(head)
    build_anubis_chest_and_nemes_lappets(yaw)
    build_anubis_pauldrons_and_claws(m, arm_r, arm_l)
    wings = build_anubis_obelisk_pack(m, yaw)
    halberd = build_anubis_khopesh_halberd(m, arm_r)
    shield = build_anubis_ankh_shield(m, arm_l)

    # --- Anubis Imperious, Monumental Combat Animations (strictly 1 axis per part per clip) ---
    # Ground judgment cleave: towering Khopesh slash while leveling Left Ankh Buckler-Blaster
    arm_r.motion('fire_ground', 'rx', [(0, 0), (.20, 42), (.46, -78), (.80, -18), (1, 0)])
    halberd.motion('fire_ground', 'rx', [(0, 0), (.20, 26), (.46, -48), (.80, -12), (1, 0)])
    arm_l.motion('fire_ground', 'rx', [(0, 0), (.18, -54), (.64, -50), (1, 0)])
    shield.motion('fire_ground', 'ry', [(0, 0), (.18, -16), (.64, -14), (1, 0)])
    yaw.motion('fire_ground', 'rz', [(0, 0), (.20, 18), (.46, -26), (.82, -6), (1, 0)])

    # Anti-air solar judgment: raise Khopesh skyward & aim Ankh Blaster upward
    arm_r.motion('fire_air', 'rx', [(0, 0), (.20, -56), (.66, -56), (.88, -14), (1, 0)])
    halberd.motion('fire_air', 'rx', [(0, 0), (.20, -18), (.66, -18), (1, 0)])
    arm_l.motion('fire_air', 'rx', [(0, 0), (.20, -92), (.66, -92), (.88, -20), (1, 0)])
    shield.motion('fire_air', 'ry', [(0, 0), (.20, -12), (.66, -12), (1, 0)])
    yaw.motion('fire_air', 'rz', [(0, 0), (.20, -10), (.66, -8), (1, 0)])

    # Tilt Halberd cleanly upward-forward during crouch deploy/fold so bottom spearhead clears floor
    fold_anim(halberd, 'rx', 34)

    # Monumental 6-Obelisk Crown-Pack: stately breathing, dramatic radiant flare on attack & fold
    for wing, s in wings:
        waves(wing, 'idle_loop', 'rz', -s * 2.2)
        waves(wing, 'move_loop', 'rz', -s * 4.5)
        wing.motion('fire_ground', 'rz', [(0, 0), (.20, s * 16), (.64, s * 12), (1, 0)])
        wing.motion('fire_air', 'rz', [(0, 0), (.20, s * 22), (.66, s * 16), (1, 0)])
        fold_anim(wing, 'rz', -s * 40)

    return m


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument('--no-render', action='store_true')
    args = parser.parse_args(argv)

    end_frame = reset_clips()
    run_build(
        slug='anubis',
        blend_name='BattleSpace_Anubis.blend',
        build_fn=build_anubis,
        theme=THEME,
        accent_cfg=ACCENT_CFG,
        frame_end=end_frame,
        light_scale=2.2,
        ref_image=REF_IMAGE,
        do_render=not args.no_render,
    )