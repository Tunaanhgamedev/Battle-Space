"""Standalone Legendary Titan: 15. King Arthur — Excalibur Sovereign Titan (+60° Sword & Clear Lions).
Strictly aligned to '15. KING ARTHUR (EXCALIBUR SOVEREIGN TITAN)' hero & 3-view turnaround sheet.
Key Upgrades:
  - Excalibur Raised +60° Forward-Ready Stance:
      * e_ex = (-0.26, -0.88, -0.395) (exact +60.3° upward lift from previous straight-down
        pose -> ~23° below horizontal, tip at z = 1.60m), with vertical cutting plane
        (edge_hint = (0, 0, -1)) and re-tuned 'fire_ground', 'fire_air', 'skill_1', 'skill_2'
        & 'fold'/'deploy' animations!
  - Bold, High-Contrast Sculpted Royal Lion Heads on Both Pauldrons ('build_royal_lion_relief'):
      * Enlarged to sc = 1.48 and angled forward-outward (0.72, -0.68, 0.12) over a recessed
        royal-blue/dark collar backing so the sculpted white lion silhouette POPS clearly!
      * 11 beveled radial mane blades, dark recessed shadow bezel, V-furrowed brow ridges,
        deep INK eye sockets with glowing cyan eyes, sloped feline nose, flared snarling
        muzzle pads, dark-hollowed ears, and roaring dark maw with 4 golden fangs!
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.82m golden crown apex).
"""
from pathlib import Path
from math import cos, sin, pi, radians
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *

# Camelot Sovereign palette: pure pearl white, Camelot royal blue, rich royal gold & cyan plasma
ARTHUR_THEME = {
    'ink': (.010, .015, .026),
    'dark': (.048, .064, .100),
    'steel': (.20, .26, .35),
    'silver': (.85, .71, .36),   # Rich sovereign royal gold for crown, Excalibur guard & trim
    'bone': (.91, .93, .96),
    'team': (.09, .34, .82),
    'lamp': (.18, .95, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for Excalibur Blade & Round Table Aegis!
ARTHUR_PLASMA = {
    'name': 'BS_ArthurPlasma',
    'color': (.22, .94, 1.0),
    'metal': .06,
    'rough': .08,
    'alpha': .55,
    'emission': 3.6,
}
REF_IMAGE = 'Gemini_Generated_Image_5e17eaea4b08422a.png'

# Dedicated Titan skill clips matching arthur_excalibur_beam & arthur_round_table_aegis
EXTRA_CLIPS = {
    'skill_1': (236, 48),   # Heroic overhead charge -> vertical Excalibur Beam ground wave!
    'skill_2': (292, 48),   # Round Table Aegis shield bulwark + expanding holographic barrier!
}


# ---------------------------------------------------------------------------
# Reusable Excalibur Greatsword, Bold Royal Lion Head & Round Table Holo Ring
# ---------------------------------------------------------------------------

def build_excalibur_sword(part, p_grip, e_bl, edge_hint=(0.0, 0.0, -1.0),
                          sc=1.0, with_hand=True):
    """Build King Arthur's Legendary EXCALIBUR Plasma Greatsword (Shared with HQ Spire!).
    Uses a continuous beveled 6-point hexagonal 'part.solid' mesh with barbed plasma shoulders,
    ornate golden ricasso filigree cage, deep glowing core & razor cyan cutting edges!
    Returns (p_tip, p_blade_mid).
    """
    e3 = e_bl.normalized()  # From hilt toward razor sword tip
    raw_ed = Vector(edge_hint)
    e_edge = (raw_ed - raw_ed.dot(e3) * e3).normalized()  # Double-edge width axis (±e_edge)
    e_flat = e_edge.cross(e3).normalized()                # Strictly right-handed: e_flat × e_edge == +e3!

    def _pt(s_v, b_v=0.0, f_v=0.0):
        return p_grip + e3 * (s_v * sc) + e_edge * (b_v * sc) + e_flat * (f_v * sc)

    # 1. Sculpted Heavy 5-Finger Sovereign Knight Gauntlet locked solidly to the Excalibur hilt!
    if with_hand:
        oriented_prism(part, DARK, _pt(0.0, 0.0, .018), e_flat, e_edge, e3,
                       [(-.086 * sc, .138 * sc, .150 * sc), (.086 * sc, .138 * sc, .150 * sc)],
                       chamfer_ratio=.22)
        oriented_prism(part, BONE, _pt(0.0, 0.0, .058), e_flat, e_edge, e3,
                       [(-.076 * sc, .058 * sc, .134 * sc), (.076 * sc, .058 * sc, .134 * sc)],
                       chamfer_ratio=.20)
        for k in range(4):
            sf = -.058 + k * .038
            oriented_prism(part, DARK, _pt(sf, 0.0, -.056), e_flat, e_edge, e3,
                           [(-.016 * sc, .048 * sc, .140 * sc), (.016 * sc, .048 * sc, .140 * sc)],
                           chamfer_ratio=.18)
        oriented_prism(part, BONE, _pt(.066, -.062, -.016), e_flat, e_edge, e3,
                       [(-.046 * sc, .052 * sc, .048 * sc), (.046 * sc, .044 * sc, .040 * sc)],
                       chamfer_ratio=.18)

    # 2. Ribbed Two-Handed Sovereign Hilt, Glowing Diamond Pommel & Winged Royal-Gold Crossguard!
    p_pom = _pt(-.42)
    p_xg  = _pt(.17)
    part.rod(DARK, tuple(p_pom), tuple(p_xg), .040 * sc, 10, .042 * sc)
    for k in range(5):
        s_r = -.32 + k * .085
        part.rod(STEEL, tuple(_pt(s_r - .018)), tuple(_pt(s_r + .018)),
                 .048 * sc, 8, .048 * sc, level=1)
    oriented_prism(part, SILVER, _pt(-.44), e_flat, e_edge, e3,
                   [(-.09 * sc, .095 * sc, .095 * sc), (0.0, .125 * sc, .125 * sc),
                    (.07 * sc, .072 * sc, .072 * sc)], chamfer_ratio=.22)
    orb(part, LAMP, tuple(_pt(-.45)), .046 * sc, 8)

    # Ornate Winged Royal-Gold Excalibur Crossguard + Central Cyan Diamond Jewel!
    oriented_prism(part, SILVER, p_xg, e_flat, e_edge, e3,
                   [(-.056 * sc, .125 * sc, .68 * sc), (.056 * sc, .110 * sc, .60 * sc)],
                   chamfer_ratio=.20)
    oriented_prism(part, DARK, _pt(.17), e_flat, e_edge, e3,
                   [(-.032 * sc, .135 * sc, .24 * sc), (.032 * sc, .135 * sc, .22 * sc)],
                   chamfer_ratio=.16, level=1)
    oriented_prism(part, LAMP, _pt(.19), e_flat, e_edge, e3,
                   [(-.065 * sc, .148 * sc, .095 * sc), (.065 * sc, .140 * sc, .070 * sc)],
                   chamfer_ratio=.22)
    for sq in (-1, 1):
        q0 = _pt(.16, sq * .24)
        q1 = _pt(.11, sq * .38)
        q2 = _pt(.18, sq * .46)
        part.rod(SILVER, tuple(q0), tuple(q1), .044 * sc, 6, .034 * sc)
        part.rod(SILVER, tuple(q1), tuple(q2), .036 * sc, 6, .016 * sc)
        orb(part, LAMP, tuple(_pt(.15, sq * .41)), .026 * sc, 6, level=0)

    # 3. ORNATE GOLDEN RICASSO FILIGREE LANCE-CAGE HUGGING UPPER BLADE
    p_ric_tip = _pt(.98)
    oriented_prism(part, SILVER, _pt(.58), e_flat, e_edge, e3,
                   [(-.38 * sc, .076 * sc, .19 * sc), (-.12 * sc, .072 * sc, .16 * sc),
                    (.38 * sc, .032 * sc, .014 * sc)], chamfer_ratio=.18)
    oriented_prism(part, DARK, _pt(.54), e_flat, e_edge, e3,
                   [(-.28 * sc, .084 * sc, .092 * sc), (.28 * sc, .042 * sc, .018 * sc)],
                   chamfer_ratio=.16, level=1)
    part.rod(LAMP, tuple(_pt(.24)), tuple(p_ric_tip), .020 * sc, 6, .008 * sc, level=1)

    # 4. CONTINUOUS BEVELED 6-POINT HEXAGONAL EXCALIBUR PLASMA GREATSWORD BLADE (~2.14m blade!)
    ex_prof = [
        (0.20, .145, .036),
        (0.32, .205, .035),
        (0.38, .155, .034),
        (0.48, .215, .034),
        (0.56, .165, .033),
        (0.76, .180, .032),
        (1.36, .165, .029),
        (1.94, .148, .024),
        (2.18, .082, .015),
        (2.34, .006, .004),
    ]

    def _hex_ring(s_v, w_e, t_c):
        t_b = t_c * .86
        pts_2d = [
            (0.0, -w_e),
            ( t_b, -w_e * .46),
            ( t_b,  w_e * .46),
            (0.0,  w_e),
            (-t_b,  w_e * .46),
            (-t_b, -w_e * .46),
        ]
        return [tuple(_pt(s_v, b_v, a_v)) for a_v, b_v in pts_2d]

    outer_rings = [_hex_ring(s_v, w_e, t_c) for s_v, w_e, t_c in ex_prof]
    part.solid(outer_rings, ACCENT)

    if part.lod <= 1:
        core_rings = [_hex_ring(s_v, w_e * .34, t_c * 1.06) for s_v, w_e, t_c in ex_prof[:-1]]
        part.solid(core_rings, LAMP)

    for se in (-1, 1):
        edge_pts = [_pt(s_v, se * w_e) for s_v, w_e, _ in ex_prof]
        for k in range(len(edge_pts) - 1):
            r0 = .012 if k < len(edge_pts) - 2 else .008
            r1 = .011 if k < len(edge_pts) - 2 else .004
            part.rod(LAMP, tuple(edge_pts[k]), tuple(edge_pts[k + 1]), r0 * sc, 5, r1 * sc, level=0)

    return _pt(2.34), _pt(1.36)


def build_royal_lion_relief(part, origin, forward_dir, up_dir=(0.0, 0.0, 1.0),
                            sc=1.0, mat_main=BONE, mat_trim=SILVER, roaring=True):
    """Build a BOLD, unmistakably clear sculpted Camelot Royal Lion Head (Pauldrons, Knee & HQ)!
    Features dark contrast shadow bezel, 11 beveled radial mane blades, V-furrowed brow ridges,
    deep INK sockets with glowing cyan eyes, flared snarling cheek pads & fanged roaring jaw!
    """
    c = Vector(origin)
    e_f = Vector(forward_dir).normalized()
    uh = Vector(up_dir)
    e_u = uh - uh.dot(e_f) * e_f
    if e_u.length < 1e-4:
        e_u = Vector((1.0, 0.0, 0.0)).cross(e_f)
    e_u = e_u.normalized()
    e_s = e_u.cross(e_f).normalized()  # Strictly right-handed: e_s × e_u == +e_f!

    def pt(ds, du, df):
        return c + e_s * (ds * sc) + e_u * (du * sc) + e_f * (df * sc)

    def _mane_blade(p0, p1, w0, t0, w1, t1, level=2):
        v = p1 - p0
        l = v.length
        if l < 1e-4:
            return
        em3 = v.normalized()
        fp = e_f - e_f.dot(em3) * em3
        if fp.length < 1e-4:
            fp = e_u - e_u.dot(em3) * em3
        em1 = fp.normalized()
        em2 = em3.cross(em1).normalized()
        oriented_prism(part, mat_main, (p0 + p1) * .5, em1, em2, em3,
                       [(-l * .50 - .01 * sc, t0 * sc, w0 * sc),
                        ( l * .50,            t1 * sc, w1 * sc)],
                       chamfer_ratio=.20, level=level)

    # 1. Dark Contrast Shadow Collar Backing + 11 Crisp Sculpted Radial Lion Mane Blades!
    part.rod(DARK, tuple(pt(0, .01, -.14)), tuple(pt(0, .01, -.02)), .30 * sc, 14, .28 * sc)
    part.rod(mat_trim, tuple(pt(0, .01, -.16)), tuple(pt(0, .01, -.09)), .32 * sc, 14, .31 * sc, level=1)
    # 11 overlapping beveled mane plumes framing the entire lion head like a royal sunburst!
    for k in range(11):
        ang = radians(-130.0 + k * 26.0)
        u_m = e_s * sin(ang) + e_u * cos(ang)
        is_top = abs(ang) < radians(75.0)
        p0 = c + u_m * (.14 * sc) + e_f * (.04 * sc)
        p1 = c + u_m * ((.40 if is_top else .36) * sc) - e_f * (.12 * sc)
        _mane_blade(p0, p1, .16, .10, .032, .022, level=2 if k % 2 == 0 else 1)

    # 2. Prominent Sculpted Lion Cranium, Deep V-Brow, Sloped Nasal Bridge & Feline Nose!
    oriented_prism(part, mat_main, pt(0, .06, .12), e_s, e_u, e_f,
                   [(-.14 * sc, .28 * sc, .26 * sc), (.14 * sc, .24 * sc, .22 * sc)],
                   chamfer_ratio=.20)
    # Distinct sloped feline nasal bridge tapering to a bold inverted-triangle DARK nose!
    p_nb0, p_nb1 = pt(0, .14, .18), pt(0, .00, .38)
    v_nb = p_nb1 - p_nb0
    en3 = v_nb.normalized()
    en2 = en3.cross(e_s).normalized()
    oriented_prism(part, mat_main, (p_nb0 + p_nb1) * .5, e_s, en2, en3,
                   [(-v_nb.length * .50, .15 * sc, .11 * sc),
                    ( v_nb.length * .50, .11 * sc, .085 * sc)], chamfer_ratio=.18)
    # Crisp dark feline nose wedge (instantly readable lion silhouette!)
    oriented_prism(part, DARK, pt(0, -.01, .39), e_s, e_u, e_f,
                   [(-.045 * sc, .105 * sc, .072 * sc), (.045 * sc, .068 * sc, .052 * sc)],
                   chamfer_ratio=.14)

    # 3. Fierce V-Brow Ridges, Deep INK Eye Sockets, Glowing Cyan Eyes, Cheek Pads & Ears!
    for s in (-1, 1):
        # Heavy scowling V-brow ridge sloping fiercely down toward the nose bridge
        _mane_blade(pt(s * .02, .11, .28), pt(s * .17, .17, .16), .085, .072, .065, .052, level=2)
        # Deeply recessed INK eye socket + slanted blazing cyan predator eye slit!
        oriented_prism(part, INK, pt(s * .098, .082, .24), e_s, e_u, e_f,
                       [(-.05 * sc, .095 * sc, .068 * sc), (.05 * sc, .085 * sc, .058 * sc)],
                       chamfer_ratio=.14)
        orb(part, LAMP if roaring else DARK, pt(s * .098, .082, .275), .036 * sc, 8)
        # Flared snarling upper muzzle cheek pad + dark whisker crease!
        oriented_prism(part, mat_main, pt(s * .095, -.055, .31), e_s, e_u, e_f,
                       [(-.09 * sc, .135 * sc, .105 * sc), (.08 * sc, .105 * sc, .088 * sc)],
                       chamfer_ratio=.22)
        part.rod(DARK, tuple(pt(s * .04, -.09, .36)), tuple(pt(s * .15, -.07, .26)),
                 .016 * sc, 5, .014 * sc, level=1)
        # Sculpted rounded lion ear with dark inner ear hollow peeking above brow!
        oriented_prism(part, mat_main, pt(s * .16, .21, .06), e_s, e_u, e_f,
                       [(-.05 * sc, .11 * sc, .13 * sc), (.05 * sc, .08 * sc, .10 * sc)],
                       chamfer_ratio=.22)
        oriented_prism(part, DARK, pt(s * .16, .20, .10), e_s, e_u, e_f,
                       [(-.02 * sc, .058 * sc, .072 * sc), (.02 * sc, .048 * sc, .058 * sc)],
                       chamfer_ratio=.16, level=1)

    # 4. Roaring Dark Open Mouth Cavity, Sculpted Chin/Jaw & 4 Golden/Steel Fangs!
    if roaring:
        oriented_prism(part, INK, pt(0, -.12, .25), e_s, e_u, e_f,
                       [(-.10 * sc, .17 * sc, .11 * sc), (.10 * sc, .14 * sc, .09 * sc)],
                       chamfer_ratio=.14)
        # Articulated-look roaring lower lion jaw & bearded chin mane lock
        oriented_prism(part, mat_main, pt(0, -.20, .24), e_s, e_u, e_f,
                       [(-.10 * sc, .16 * sc, .075 * sc), (.11 * sc, .12 * sc, .065 * sc)],
                       chamfer_ratio=.18)
        _mane_blade(pt(0, -.22, .24), pt(0, -.36, .10), .13, .08, .03, .02, level=1)
        # 4 crisp sharp metallic/golden lion fangs inside the dark maw!
        for s in (-1, 1):
            part.rod(mat_trim, tuple(pt(s * .068, -.08, .33)), tuple(pt(s * .065, -.16, .34)),
                     .020 * sc, 6, .005 * sc, level=1)
            part.rod(mat_trim, tuple(pt(s * .058, -.18, .30)), tuple(pt(s * .055, -.11, .31)),
                     .016 * sc, 5, .005 * sc, level=1)
    else:
        # Compact closed noble chin (used on small knee shield relief)
        oriented_prism(part, mat_main, pt(0, -.14, .24), e_s, e_u, e_f,
                       [(-.08 * sc, .14 * sc, .085 * sc), (.09 * sc, .10 * sc, .070 * sc)],
                       chamfer_ratio=.18)


def build_camelot_cross(part, origin, normal_dir, up_dir=(0.0, 0.0, 1.0), sc=1.0, mat=SILVER):
    """Build a crisp embossed golden Camelot Crusader Cross on hips & knees."""
    c = Vector(origin)
    e_n = Vector(normal_dir).normalized()
    uh = Vector(up_dir)
    e_u = (uh - uh.dot(e_n) * e_n).normalized()
    e_s = e_u.cross(e_n).normalized()
    oriented_prism(part, mat, c, e_s, e_u, e_n,
                   [(-.02 * sc, .065 * sc, .28 * sc), (.02 * sc, .055 * sc, .26 * sc)],
                   chamfer_ratio=.14, level=1)
    oriented_prism(part, mat, c + e_u * (.04 * sc), e_s, e_u, e_n,
                   [(-.02 * sc, .20 * sc, .065 * sc), (.02 * sc, .18 * sc, .055 * sc)],
                   chamfer_ratio=.14, level=1)


def build_round_table_holo_ring(part, cx, cy, cz, normal_dir, radius=.64, sc=1.0):
    """Build the glowing translucent cyan Holographic Round Table Aegis Barrier Ring!"""
    c = Vector((cx, cy, cz))
    e_n = Vector(normal_dir).normalized()
    uh = Vector((0.0, 0.0, 1.0)) if abs(e_n.z) < .9 else Vector((0.0, -1.0, 0.0))
    e_l = uh.cross(e_n).normalized()
    e_u = e_n.cross(e_l).normalized()
    r = radius * sc

    part.rod(ACCENT, tuple(c - e_n * (.010 * sc)), tuple(c + e_n * (.010 * sc)), r * .94, 24, r * .94)

    for r_f, r_th, lvl in ((.32, .022, 2), (.64, .016, 1), (.94, .020, 2)):
        n_seg = 24
        for k in range(n_seg):
            a0 = k * (2 * pi / n_seg)
            a1 = (k + 1) * (2 * pi / n_seg)
            q0 = c + e_n * (.014 * sc) + (e_l * cos(a0) + e_u * sin(a0)) * (r * r_f)
            q1 = c + e_n * (.014 * sc) + (e_l * cos(a1) + e_u * sin(a1)) * (r * r_f)
            part.rod(LAMP, tuple(q0), tuple(q1), r_th * sc, 5, r_th * sc, level=lvl)

    for k in range(8):
        ang = k * (2 * pi / 8)
        is_card = (k % 2 == 0)
        u_r = (e_l * cos(ang) + e_u * sin(ang)).normalized()
        p0 = c + e_n * (.016 * sc) + u_r * (r * .32)
        p1 = c + e_n * (.016 * sc) + u_r * (r * (1.08 if is_card else .78))
        part.rod(LAMP, tuple(p0), tuple(p1), (.026 if is_card else .016) * sc, 5, .006 * sc, level=1)
        if is_card:
            orb(part, LAMP, tuple(p1), .028 * sc, 5, level=0)

    orb(part, LAMP, tuple(c + e_n * (.016 * sc)), r * .20, 12)


def build_camelot_heater_shield(m, parent, lhx, lhy, lhz, shx, shy, shz, yaw_deg=-32.0, sc=1.0):
    """Build King Arthur's Armored Camelot Heater Shield + Spinning 'AegisHoloRing'."""
    yr = radians(yaw_deg)
    e_out = Vector((cos(yr), sin(yr), 0.0))
    e_lat = Vector((-sin(yr), cos(yr), 0.0))
    e_up  = Vector((0.0, 0.0, 1.0))
    c = Vector((shx, shy, shz))

    def pt(ox, oy, oz):
        return tuple(c + e_out * (ox * sc) + e_lat * (oy * sc) + e_up * (oz * sc))

    shield = m.part('AegisShieldPivot', parent, (lhx, lhy, lhz))

    slab(shield, DARK,   pt(-.02, 0.0,  .06), (.10 * sc, 1.06 * sc, 1.24 * sc),
         rot=(0, 0, yaw_deg), chamfer=.16 * sc, taper=(.90, .82))
    slab(shield, SILVER, pt( .02, 0.0,  .06), (.10 * sc, 1.04 * sc, 1.22 * sc),
         rot=(0, 0, yaw_deg), chamfer=.15 * sc, taper=(.90, .82))
    slab(shield, BONE,   pt( .05, 0.0,  .06), (.08 * sc,  .90 * sc, 1.08 * sc),
         rot=(0, 0, yaw_deg), chamfer=.12 * sc, taper=(.90, .82))
    slab(shield, SILVER, pt( .02, 0.0, -.68), (.10 * sc,  .74 * sc,  .58 * sc),
         rot=(0, 0, yaw_deg), chamfer=.10 * sc, taper=(.12, .68))
    slab(shield, BONE,   pt( .05, 0.0, -.66), (.08 * sc,  .62 * sc,  .50 * sc),
         rot=(0, 0, yaw_deg), chamfer=.08 * sc, taper=(.14, .70))
    slab(shield, SILVER, pt( .03, 0.0,  .72), (.10 * sc,  .66 * sc,  .28 * sc),
         rot=(0, 0, yaw_deg), chamfer=.08 * sc, taper=(.36, .74))
    orb(shield, LAMP, pt(.09, 0.0, .74), .045 * sc, 6, level=0)
    for sl in (-1, 1):
        slab(shield, TEAM, pt(.07, sl * .34, .34), (.05 * sc, .16 * sc, .44 * sc),
             rot=(sl * 12, 0, yaw_deg), chamfer=.03 * sc, level=1)

    shield.rod(DARK,   pt(.07, 0.0, .02), pt(.14, 0.0, .02), .26 * sc, 16, .24 * sc)
    shield.rod(SILVER, pt(.10, 0.0, .02), pt(.16, 0.0, .02), .23 * sc, 16, .21 * sc)
    shield.rod(LAMP,   pt(.14, 0.0, .02), pt(.18, 0.0, .02), .15 * sc, 14, .13 * sc)
    for k in range(8):
        ang = k * (2 * pi / 8)
        u_r = e_lat * cos(ang) + e_up * sin(ang)
        r_len = (.46 if k % 2 == 0 else .34) * sc
        p_b0 = Vector(pt(.10, 0.0, .02)) + u_r * (.18 * sc)
        p_b1 = Vector(pt(.10, 0.0, .02)) + u_r * r_len
        shield.rod(SILVER, tuple(p_b0), tuple(p_b1), (.042 if k % 2 == 0 else .028) * sc,
                   6, .009 * sc, level=1)

    p_sh_back = c - e_out * (.06 * sc)
    shield.rod(DARK,   (1.32, -.16, 2.66), tuple(p_sh_back + Vector((0, 0, .08))), .078, 8, .066)
    shield.rod(SILVER, (1.31, -.14, 2.68), (1.34, -.19, 2.58), .175, 10, .165, level=1)
    shield.rod(DARK,   (lhx, lhy, lhz - .15), (lhx, lhy, lhz + .16), .046, 8, .046)
    shield.rod(STEEL,  (lhx, lhy, lhz + .15), tuple(p_sh_back + Vector((0, 0, -.04))), .044, 6, .044)
    shield.rod(STEEL,  (lhx, lhy, lhz - .14), tuple(p_sh_back + Vector((0, 0, -.24))), .042, 6, .042)

    p_holo = c + e_out * (.20 * sc) + e_up * (.02 * sc)
    holo = m.part('AegisHoloRing', shield, tuple(p_holo))
    build_round_table_holo_ring(holo, p_holo.x, p_holo.y, p_holo.z, normal_dir=e_out,
                                radius=.56, sc=sc)

    waves(holo, 'idle_loop', 'x', .015)
    holo.motion('skill_2', 'x', [(0.00, 0.0), (.16, e_out.x * .22), (.84, e_out.x * .22), (1.00, 0.0)])
    holo.motion('skill_2', 'y', [(0.00, 0.0), (.16, e_out.y * .22), (.84, e_out.y * .22), (1.00, 0.0)])

    m.part('AegisBarrierOrigin', holo, tuple(p_holo + e_out * (.12 * sc)))
    return shield, holo


def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for downward arm segments."""
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_arthur_arm_segments(arm, p_sh, p_elb, p_wrs, side_s):
    """Build King Arthur's BOLD Sculpted Lion-Head Pauldron & Gilded Camelot Knight Arm."""
    orb(arm, DARK, tuple(p_sh), .21, 10)
    arm.rod(STEEL, (p_sh.x, p_sh.y - .18, p_sh.z), (p_sh.x, p_sh.y + .18, p_sh.z), .16, 10, .16, level=1)

    # 1. BOLD HIGH-CONTRAST ROYAL LION-HEAD PAULDRON!
    # Royal-blue & dark recessed under-shell makes the sculpted white lion head POP clearly!
    slab(arm, TEAM,   (side_s * 1.24, 0.0, 3.68), (.62, .80, .34),
         rot=(0, -side_s * 24, 0), chamfer=.12, taper=(.88, .90))
    slab(arm, BONE,   (side_s * 1.32, 0.0, 3.54), (.58, .78, .16),
         rot=(0, -side_s * 30, 0), chamfer=.06)
    slab(arm, SILVER, (side_s * 1.38, 0.0, 3.48), (.60, .82, .07),
         rot=(0, -side_s * 30, 0), chamfer=.025)
    # High curved royal-gold sovereign neck-guard arch framing the inner shoulder!
    slab(arm, SILVER, (side_s * 1.02, 0.0, 3.92), (.22, .82, .22),
         rot=(0, -side_s * 14, 0), chamfer=.06, level=1)
    # Front circular golden royal sunburst shoulder boss
    arm.rod(DARK,   (side_s * 1.02, -.38, 3.58), (side_s * 1.02, -.48, 3.58), .185, 12, .17)
    arm.rod(SILVER, (side_s * 1.02, -.42, 3.58), (side_s * 1.02, -.50, 3.58), .155, 12, .145)

    # LARGE, UNMISTAKABLE SCULPTED ROYAL LION HEAD crowning each shoulder (sc = 1.48)!
    lion_o = Vector((side_s * 1.32, -.06, 3.84))
    lion_f = Vector((side_s * .72, -.68, .12)).normalized()
    build_royal_lion_relief(arm, lion_o, forward_dir=lion_f, up_dir=(0.0, 0.0, 1.0),
                            sc=1.48, mat_main=BONE, mat_trim=SILVER, roaring=True)

    # 2. Collinear Knight Bicep, Elbow Drum & Gold-Trimmed Forearm Vambrace
    l_ua = (p_elb - p_sh).length
    e_ux, e_ufwd, e_ua, e_uout = build_arm_basis(p_sh, p_elb, side_s)
    arm.rod(DARK, tuple(p_sh), tuple(p_elb), .13, 10, .12)
    oriented_prism(arm, BONE, (p_sh + p_elb) * .5 + e_uout * .02, e_ux, e_ufwd, e_ua,
                   [(-l_ua * .36, .34, .36), (l_ua * .34, .30, .32)], chamfer_ratio=.18)

    arm.rod(DARK, (p_elb.x - .17, p_elb.y, p_elb.z), (p_elb.x + .17, p_elb.y, p_elb.z), .165, 12, .165)
    arm.rod(SILVER, (p_elb.x - .20, p_elb.y, p_elb.z), (p_elb.x + .20, p_elb.y, p_elb.z), .088, 10, .088, level=1)

    l_fa = (p_wrs - p_elb).length
    e_fx, e_ffwd, e_fa, e_fout = build_arm_basis(p_elb, p_wrs, side_s)
    arm.rod(DARK, tuple(p_elb), tuple(p_wrs), .12, 10, .105)
    p_fa_mid = (p_elb + p_wrs) * .5
    oriented_prism(arm, BONE, p_fa_mid, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .38, .35, .37), (l_fa * .38, .29, .31)], chamfer_ratio=.18)
    oriented_prism(arm, SILVER, p_fa_mid + e_fout * .17, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .30, .075, .20), (l_fa * .30, .065, .16)], chamfer_ratio=.14, level=1)
    oriented_prism(arm, SILVER, p_wrs - e_fa * .05, e_fx, e_ffwd, e_fa,
                   [(-.045, .32, .34), (.045, .28, .30)], chamfer_ratio=.16)
    return e_fx, e_ffwd, e_fa, e_fout


def build_sculpted_left_fist(part, hx, hy, hz):
    """Build a sculpted heavy armored left knight fist gripping the shield bar at (hx, hy, hz)."""
    slab(part, DARK, (hx + .040, hy + .016, hz), (.078, .138, .158), chamfer=.026)
    slab(part, BONE, (hx + .068, hy + .018, hz + .01), (.048, .124, .138), chamfer=.020)
    for k in range(4):
        fz = hz - .054 + k * .036
        slab(part, DARK, (hx, hy - .058, fz), (.132, .048, .030), chamfer=.008)
        slab(part, STEEL, (hx - .048, hy - .014, fz), (.042, .086, .026), chamfer=.006, level=1)
    slab(part, DARK, (hx - .035, hy - .038, hz + .070), (.098, .058, .035),
         rot=(0, 16, 0), chamfer=.009)
    slab(part, BONE, (hx + .016, hy - .050, hz + .074), (.052, .034, .030),
         rot=(0, 16, 0), chamfer=.007, level=1)


# ---------------------------------------------------------------------------
# 1. Sovereign Crowned Knight Helmet ('Head' — 5-Prong Royal Gold Crown)
# ---------------------------------------------------------------------------

def build_king_arthur_helmet(m, torso):
    """Build King Arthur's Noble Crowned Knight Armet Helmet with 5-Prong Royal Gold Crown."""
    head = m.part('Head', torso, (0.0, 0.0, 3.86))
    head.rod(DARK, (0.0, .01, 3.74), (0.0, .01, 4.02), .20, 10, .18)

    slab(head, INK,  (0.0, -.06, 4.12), (.38, .36, .34), chamfer=.09)
    orb(head, BONE,  (0.0,  .03, 4.26), .252, 16)
    slab(head, BONE, (0.0,  .21, 4.06), (.44, .24, .28), rot=(18, 0, 0),
         chamfer=.09, taper=(1.04, .88))
    slab(head, SILVER, (0.0, .26, 3.96), (.38, .12, .06), rot=(18, 0, 0), chamfer=.02, level=1)

    slab(head, BONE, (0.0, -.20, 3.99), (.24, .20, .20), rot=(16, 0, 0),
         chamfer=.05, taper=(.48, .72))
    slab(head, DARK, (0.0, -.265, 3.97), (.042, .06, .12), rot=(16, 0, 0), level=1)
    for s in (-1, 1):
        p_e0 = Vector((s * .018, -.245, 4.115))
        p_e1 = Vector((s * .182, -.190, 4.175))
        v_e = p_e1 - p_e0
        e_e3 = v_e.normalized()
        e_e1 = Vector((0.0, -1.0, 0.0))
        e_e2 = e_e3.cross(e_e1).normalized()
        if e_e2.z < 0:
            e_e2 = -e_e2
            e_e1 = -e_e1
        oriented_prism(head, LAMP, (p_e0 + p_e1) * .5, e_e1, e_e2, e_e3,
                       [(-v_e.length * .50, .046, .044), (v_e.length * .50, .030, .012)],
                       chamfer_ratio=.14)
        slab(head, BONE, (s * .145, -.145, 4.04), (.145, .22, .20),
             rot=(12, -s * 12, -s * 26), chamfer=.045, taper=(.72, .82))
        head.rod(DARK,   (s * .215, .02, 4.16), (s * .270, .02, 4.16), .088, 12, .080)
        head.rod(SILVER, (s * .250, .02, 4.16), (s * .284, .02, 4.16), .064, 10, .058, level=1)

    head.rod(SILVER, (0.0, .02, 4.24), (0.0, .02, 4.38), .265, 16, .278)
    head.rod(DARK,   (0.0, .02, 4.26), (0.0, .02, 4.35), .258, 16, .265, level=1)
    slab(head, SILVER, (0.0, -.235, 4.54), (.16, .10, .54), rot=(-10, 0, 0),
         chamfer=.035, taper=(.22, .62))
    slab(head, BONE,   (0.0, -.245, 4.52), (.095, .08, .36), rot=(-10, 0, 0),
         chamfer=.025, taper=(.30, .66), level=1)
    orb(head, LAMP, (0.0, -.278, 4.34), .046, 10)

    prong_specs = [
        (-48.0, .44, .06),
        ( 48.0, .44, .06),
        (-115.0, .38, .05),
        ( 115.0, .38, .05),
        ( 180.0, .34, .04),
    ]
    for a_deg, h_pr, fl in prong_specs:
        ar = radians(a_deg)
        p0 = Vector((.24 * sin(ar), .02 - .24 * cos(ar), 4.32))
        p1 = Vector(((.24 + fl) * sin(ar), .02 - (.24 + fl) * cos(ar), 4.32 + h_pr))
        head.rod(SILVER, tuple(p0), tuple(p1), .058, 6, .012)
        head.rod(BONE, tuple(p0 + Vector((0, 0, .04))), tuple(p0.lerp(p1, .75)),
                 .036, 6, .014, level=1)

    waves(head, 'idle_loop', 'rz', 4.5)
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Camelot Royal Knight Legs, Cross Tassets & Lion/Cross Knee Guards
# ---------------------------------------------------------------------------

def build_arthur_legs(m, pelvis):
    """Build King Arthur's gilded knight hip tassets, royal blue tabard & armored greaves."""
    slab(pelvis, DARK, (0.0, 0.0, 2.26), (.94, .66, .42), chamfer=.10)
    slab(pelvis, BONE, (0.0, -.26, 2.24), (.46, .34, .46), chamfer=.09, taper=(.74, .82))
    slab(pelvis, SILVER, (0.0, -.37, 2.34), (.46, .16, .14), chamfer=.04, taper=(.64, .82))
    slab(pelvis, BONE,   (0.0, -.40, 2.32), (.26, .12, .22), chamfer=.04, taper=(.46, .76), level=1)

    tab = m.part('FrontTabard', pelvis, (0.0, -.34, 2.18))
    slab(tab, TEAM,   (0.0, -.36, 1.66), (.38, .065, .94), rot=(-9, 0, 0),
         chamfer=.03, taper=(.64, .86))
    slab(tab, SILVER, (0.0, -.39, 1.24), (.28, .072, .12), rot=(-9, 0, 0),
         chamfer=.02, taper=(.50, .82), level=1)
    waves(tab, 'move_loop', 'rx', -10.0, cycles=2)
    tab.motion('fold', 'rx', [(0.00, 0.0), (.72, -26.0), (1.00, -26.0)])
    tab.motion('deploy', 'rx', [(0.00, -26.0), (.72, 0.0), (1.00, 0.0)])

    for s in (-1, 1):
        slab(pelvis, BONE,   (s * .60, -.02, 2.08), (.22, .66, .72),
             rot=(0, -s * 20, 0), chamfer=.08, taper=(.84, .88))
        slab(pelvis, SILVER, (s * .66, -.02, 2.34), (.15, .58, .12),
             rot=(0, -s * 20, 0), chamfer=.03, level=1)
        slab(pelvis, SILVER, (s * .68, -.02, 1.76), (.14, .56, .08),
             rot=(0, -s * 20, 0), chamfer=.02, level=1)
        build_camelot_cross(pelvis, (s * .73, -.04, 2.06), normal_dir=(s * .94, -.16, -.30),
                            up_dir=(0, 0, 1), sc=1.05, mat=SILVER)

    for s, label, phase in ((-1, 'R', 0.0), (1, 'L', .5)):
        hx, kx, fx = s * .50, s * .58, s * .66

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.16))
        hip.rod(DARK, (hx, 0.0, 2.16), (kx, -.04, 1.24), .22, 10, .20)
        p_th = Vector(((hx + kx) * .5, -.02, 1.70))
        slab(hip, BONE, (p_th.x + s * .02, -.04, 1.72), (.52, .60, .90),
             rot=(2, -s * 5, 0), chamfer=.13, taper=(.84, .88))
        slab(hip, SILVER, (p_th.x + s * .24, -.02, 1.70), (.12, .36, .50),
             rot=(2, -s * 5, 0), chamfer=.03, level=1)

        knee = m.part('Knee' + label, hip, (kx, -.04, 1.24))
        knee.rod(DARK, (kx - .22, -.02, 1.24), (kx + .22, -.02, 1.24), .21, 10, .21)
        slab(knee, BONE,   (kx, -.30, 1.26), (.42, .26, .50), chamfer=.08, taper=(.74, .84))
        slab(knee, SILVER, (kx, -.35, 1.08), (.32, .12, .12), chamfer=.03, level=1)
        if s < 0:
            build_royal_lion_relief(knee, (kx, -.40, 1.28), forward_dir=(0, -1, 0),
                                    up_dir=(0, 0, 1), sc=.54, mat_main=BONE, mat_trim=SILVER,
                                    roaring=False)
        else:
            build_camelot_cross(knee, (kx, -.43, 1.28), normal_dir=(0, -1, 0),
                                up_dir=(0, 0, 1), sc=.88, mat=SILVER)

        knee.rod(DARK, (kx, 0.0, 1.20), (fx, .02, .24), .21, 10, .18)
        p_sh = Vector(((kx + fx) * .5, -.01, .72))
        slab(knee, BONE, (p_sh.x + s * .02, -.02, .72), (.50, .58, .90),
             rot=(-2, -s * 4, 0), chamfer=.12, taper=(.82, .86))
        slab(knee, SILVER, (p_sh.x, -.28, .86), (.22, .08, .28), chamfer=.03, level=1)
        slab(knee, BONE, (fx, -.02, .34), (.56, .58, .22), chamfer=.07, taper=(1.06, 1.06), level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .24))
        f_yaw = -s * 10.0
        slab(foot, BONE,  (fx, -.06, .18), (.50, .64, .24), rot=(0, 0, f_yaw), chamfer=.07)
        slab(foot, STEEL, (fx, -.34, .14), (.42, .34, .16), rot=(0, 0, f_yaw), chamfer=.05, taper=(.76, .84))
        slab(foot, DARK,  (fx, .20, .10),  (.42, .36, .20), rot=(0, 0, f_yaw), chamfer=.04)
        slab(foot, DARK,  (fx, -.38, .07), (.46, .34, .14), rot=(0, 0, f_yaw), chamfer=.04, level=1)

        if phase == 0.0:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, -24), (.50, 0), (.75, 22), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 22), (.50, 8), (.75, 34), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, 4), (.50, -4), (.75, -16), (1, -4)])
        else:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, 22), (.50, 0), (.75, -24), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 34), (.50, 8), (.75, 22), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, -16), (.50, -4), (.75, 4), (1, -4)])

        hip.motion('skill_2', 'rx', [(0.00, 0.0), (.16, -16.0), (.84, -16.0), (1.00, 0.0)])
        knee.motion('skill_2', 'rx', [(0.00, 0.0), (.16, 30.0), (.84, 30.0), (1.00, 0.0)])
        foot.motion('skill_2', 'rx', [(0.00, 0.0), (.16, -14.0), (.84, -14.0), (1.00, 0.0)])

        hip.motion('fold', 'rx', [(0.00, 0.0), (.18, -14.0), (.72, -68.0), (1.00, -68.0)])
        knee.motion('fold', 'rx', [(0.00, 0.0), (.18, 26.0), (.72, 118.0), (1.00, 118.0)])
        foot.motion('fold', 'rx', [(0.00, 0.0), (.18, -12.0), (.72, -50.0), (1.00, -50.0)])

        hip.motion('deploy', 'rx', [(0.00, -68.0), (.22, -64.0), (.76, -4.0), (1.00, 0.0)])
        knee.motion('deploy', 'rx', [(0.00, 118.0), (.22, 112.0), (.76, 8.0), (1.00, 0.0)])
        foot.motion('deploy', 'rx', [(0.00, -50.0), (.22, -48.0), (.76, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 3. Upper Body: Sovereign Cuirass, Royal Cape, +60° Excalibur & Aegis Shield
# ---------------------------------------------------------------------------

def build_arthur_upper_body(m, pelvis):
    """Build Sovereign Cuirass, Crowned Helm, Flowing Cape, +60° Excalibur & Aegis Shield."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.46))

    # 1. Sculpted Camelot Sovereign Cuirass, Golden Filigree & Twin Thruster Backpack
    slab(torso, DARK, (0.0, 0.0, 2.74), (.82, .60, .58), chamfer=.09)
    for k in range(3):
        slab(torso, BONE, (0.0, -.28, 2.56 + k * .14), (.46 + k * .08, .18, .11),
             chamfer=.035, level=1)
    slab(torso, DARK,   (0.0, .02, 3.38), (1.40, .92, .88), chamfer=.17)
    slab(torso, BONE,   (0.0, -.04, 3.42), (1.54, .98, .92), chamfer=.20, taper=(1.12, .92))
    slab(torso, TEAM,   (0.0, -.02, 3.84), (1.30, .84, .22), chamfer=.11, level=1)
    slab(torso, BONE,   (0.0, -.02, 3.90), (.76, .64, .18), chamfer=.10, taper=(.84, .88))
    for s in (-1, 1):
        slab(torso, BONE, (s * .48, -.42, 3.46), (.56, .28, .50),
             rot=(-8, -s * 12, -s * 14), chamfer=.09)
        slab(torso, SILVER, (s * .38, -.51, 3.58), (.34, .05, .06),
             rot=(0, -s * 20, -s * 14), chamfer=.015, level=1)
        slab(torso, SILVER, (s * .42, -.51, 3.26), (.38, .05, .05),
             rot=(0, s * 16, -s * 14), chamfer=.015, level=1)
        torso.rod(SILVER, (s * .56, -.44, 3.74), (s * .56, -.52, 3.74), .11, 12, .10, level=1)

    torso.rod(DARK,   (0.0, -.45, 3.42), (0.0, -.58, 3.42), .29, 16, .27)
    torso.rod(SILVER, (0.0, -.49, 3.42), (0.0, -.60, 3.42), .25, 16, .23, level=1)
    orb(torso, LAMP,  (0.0, -.59, 3.42), .19, 14)

    slab(torso, BONE, (0.0, .64, 3.40), (1.02, .50, .96), chamfer=.13, taper=(.88, .92))
    slab(torso, SILVER, (0.0, .88, 3.54), (.50, .09, .36), chamfer=.04, level=1)
    for s in (-1, 1):
        torso.rod(DARK, (s * .30, .68, 3.04), (s * .36, .94, 2.70), .195, 12, .16)
        torso.rod(LAMP, (s * .35, .92, 2.74), (s * .37, .96, 2.66), .095, 8, .078, level=0)

    # 2. Majestic 3-Panel Camelot Sovereign Cape
    cape_c = m.part('CapeCenter', torso, (0.0, .48, 3.66))
    slab(cape_c, BONE,   (0.0, .88, 1.98), (1.30, .065, 2.52), rot=(13, 0, 0),
         chamfer=.035, taper=(1.46, .88))
    slab(cape_c, TEAM,   (0.0, .91, 1.94), (.46, .048, 2.36), rot=(13, 0, 0),
         chamfer=.02, taper=(1.40, .88), level=1)
    slab(cape_c, TEAM,   (0.0, .83, 2.10), (1.20, .052, 2.24), rot=(13, 0, 0),
         chamfer=.03, taper=(1.42, .88), level=1)
    slab(cape_c, SILVER, (0.0, 1.15, .80), (1.80, .075, .10), rot=(13, 0, 0), chamfer=.02, level=1)
    waves(cape_c, 'idle_loop', 'rx', 2.8)
    waves(cape_c, 'move_loop', 'rx', 10.5, cycles=2)
    cape_c.motion('skill_1', 'rx', [(0.00, 0.0), (.26, 16.0), (.56, 28.0), (1.00, 0.0)])
    cape_c.motion('skill_2', 'rx', [(0.00, 0.0), (.20, 12.0), (.80, 14.0), (1.00, 0.0)])
    cape_c.motion('fold', 'rx', [(0.00, 0.0), (.72, 28.0), (1.00, 28.0)])
    cape_c.motion('deploy', 'rx', [(0.00, 28.0), (.72, 0.0), (1.00, 0.0)])

    for s, tag in ((-1, 'L'), (1, 'R')):
        cp_s = m.part('CapeSide' + tag, torso, (s * .52, .38, 3.64))
        slab(cp_s, TEAM,   (s * .98, .58, 2.08), (.065, .88, 2.42),
             rot=(12, -s * 18, -s * 22), chamfer=.03, taper=(.94, 1.32))
        slab(cp_s, BONE,   (s * 1.04, .62, 2.08), (.052, .80, 2.36),
             rot=(12, -s * 18, -s * 22), chamfer=.025, taper=(.94, 1.30), level=1)
        slab(cp_s, SILVER, (s * 1.26, .74, .90), (.072, 1.06, .09),
             rot=(12, -s * 18, -s * 22), chamfer=.02, level=1)
        waves(cp_s, 'idle_loop', 'ry', -s * 2.4)
        waves(cp_s, 'move_loop', 'rx', 9.0, cycles=2)
        cp_s.motion('fold', 'ry', [(0.00, 0.0), (.72, -s * 20.0), (1.00, -s * 20.0)])
        cp_s.motion('deploy', 'ry', [(0.00, -s * 20.0), (.72, 0.0), (1.00, 0.0)])

    # 3. Sovereign Crowned Knight Helmet
    build_king_arthur_helmet(m, torso)

    # 4. RIGHT ARM (-X) + BOLD LION PAULDRON + +60° RAISED EXCALIBUR GREATSWORD!
    sh_r = (-1.02, 0.0, 3.66)
    arm_r = m.part('ArmR', torso, sh_r)
    p_sh_r = Vector((-1.06, 0.0, 3.56))
    p_elb_r = Vector((-1.28, -.10, 2.96))
    p_wrs_r = Vector((-1.48, -.36, 2.52))
    build_arthur_arm_segments(arm_r, p_sh_r, p_elb_r, p_wrs_r, side_s=-1)

    # RAISED +60° EXCALIBUR GREATSWORD (~23° below horizontal, tip cleanly at z = 1.60m,
    # vertical cutting edges in Y–Z plane, pommel clear behind forearm!)
    ex_piv = m.part('ExcaliburPivot', arm_r, tuple(p_wrs_r))
    e_ex = Vector((-.26, -.88, -.395)).normalized()
    p_ex_tip, p_ex_mid = build_excalibur_sword(
        ex_piv, p_wrs_r, e_ex, edge_hint=(0.0, 0.0, -1.0), sc=1.0, with_hand=True
    )

    m.part('ExcaliburTip', ex_piv, tuple(p_ex_tip))
    m.part('ExcaliburBeamOrigin', ex_piv, tuple(p_ex_mid))
    m.part('GroundMuzzle', ex_piv, tuple(p_ex_tip))
    m.part('AirMuzzle', ex_piv, tuple(p_ex_tip))

    # 5. LEFT ARM (+X) + BOLD LION PAULDRON + ROUND TABLE AEGIS SHIELD!
    sh_l = (1.02, 0.0, 3.66)
    arm_l = m.part('ArmL', torso, sh_l)
    p_sh_l = Vector((1.06, 0.0, 3.56))
    p_elb_l = Vector((1.26, -.04, 2.94))
    p_wrs_l = Vector((1.36, -.26, 2.40))
    build_arthur_arm_segments(arm_l, p_sh_l, p_elb_l, p_wrs_l, side_s=1)

    lhx, lhy, lhz = p_wrs_l.x, p_wrs_l.y, p_wrs_l.z
    build_sculpted_left_fist(arm_l, lhx, lhy, lhz)

    shield, holo = build_camelot_heater_shield(
        m, arm_l, lhx, lhy, lhz, shx=1.56, shy=-.28, shz=2.56, yaw_deg=-32.0, sc=1.0
    )

    # --- Re-Tuned Sovereign Combat, Excalibur Beam, Round Table Aegis & Transform Animations ---
    waves(arm_r, 'idle_loop', 'rx', 1.6)
    waves(ex_piv, 'idle_loop', 'rx', -1.2)
    waves(arm_l, 'idle_loop', 'rx', -1.8)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 10), (.50, 0), (.75, -10), (1, 0)])
    ex_piv.motion('move_loop', 'rx', [(0, 0), (.25, -5), (.50, 0), (.75, 5), (1, 0)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -12), (.50, 0), (.75, 12), (1, 0)])

    # BASIC GROUND ATTACK: High overhead windup -> crisp edge-first diagonal cleave across -Y!
    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.24, -82.0), (.52, 10.0), (.80, 4.0), (1.00, 0.0)])
    arm_r.motion('fire_ground', 'rz', [(0.00, 0.0), (.24, -24.0), (.52, 46.0), (.80, 16.0), (1.00, 0.0)])
    ex_piv.motion('fire_ground', 'rx', [(0.00, 0.0), (.24, -14.0), (.52, 16.0), (.80, 6.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.24, -44.0), (.76, -38.0), (1.00, 0.0)])

    # BASIC AIR ATTACK: Elevates +60° Excalibur high skyward to launch a rising light wave!
    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.22, -78.0), (.68, -56.0), (1.00, 0.0)])
    ex_piv.motion('fire_air', 'rx', [(0.00, 0.0), (.22, -16.0), (.68, -10.0), (1.00, 0.0)])
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.22, -56.0), (.74, -50.0), (1.00, 0.0)])

    # SKILL 1 — EXCALIBUR BEAM (arthur_excalibur_beam):
    # Heroic overhead charge (t=0.30, blade straight up!) -> vertical downward Excalibur Beam slam!
    arm_r.motion('skill_1', 'rx', [
        (0.00, 0.0), (.28, -112.0), (.38, -116.0), (.56, 4.0), (.80, 2.0), (1.00, 0.0),
    ])
    arm_r.motion('skill_1', 'rz', [
        (0.00, 0.0), (.28, -10.0), (.38, -10.0), (.56, 18.0), (.80, 16.0), (1.00, 0.0),
    ])
    ex_piv.motion('skill_1', 'rx', [
        (0.00, 0.0), (.28, -18.0), (.38, -20.0), (.56, 22.0), (.80, 20.0), (1.00, 0.0),
    ])
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.28, -56.0), (.56, -34.0), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rz', [(0.00, 0.0), (.28, -26.0), (.56, -18.0), (1.00, 0.0)])

    # SKILL 2 — ROUND TABLE AEGIS (arthur_round_table_aegis)
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.16, -62.0), (.84, -62.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'rz', [(0.00, 0.0), (.16, -34.0), (.84, -34.0), (1.00, 0.0)])
    shield.motion('skill_2', 'rz', [(0.00, 0.0), (.16, -24.0), (.84, -24.0), (1.00, 0.0)])
    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -16.0), (.84, -14.0), (1.00, 0.0)])
    ex_piv.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -8.0), (.84, -6.0), (1.00, 0.0)])

    # FULL TRANSFORM: Deep knight crouch ('fold') — raised Excalibur stays high above floor (z > 0.85m)!
    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -6.0), (.78, -18.0), (1.00, -18.0)])
    ex_piv.motion('fold', 'rx', [(0.00, 0.0), (.22, -4.0), (.78, -10.0), (1.00, -10.0)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -16.0), (.78, -50.0), (1.00, -50.0)])
    arm_l.motion('fold', 'rz', [(0.00, 0.0), (.22, -10.0), (.78, -28.0), (1.00, -28.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -18.0), (.24, -16.0), (.78, -2.0), (1.00, 0.0)])
    ex_piv.motion('deploy', 'rx', [(0.00, -10.0), (.24, -8.0), (.78, -1.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -50.0), (.24, -44.0), (.78, -5.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rz', [(0.00, -28.0), (.24, -24.0), (.78, -3.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main King Arthur Titan Assembly
# ---------------------------------------------------------------------------

def build_king_arthur_titan(lod):
    m = Model('KingArthurTitan', 90, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.26))

    build_arthur_legs(m, pelvis)
    build_arthur_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .026)
    waves(pelvis, 'move_loop', 'z', .052, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.30, .06), (.56, -.16), (.80, -.14), (1.00, 0.0)])
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.16, -.14), (.84, -.14), (1.00, 0.0)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.18), (.72, -1.06), (1.00, -1.06)])
    pelvis.motion('deploy', 'z', [(0.00, -1.06), (.22, -1.00), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='king_arthur',
        build_fn=build_king_arthur_titan,
        theme=ARTHUR_THEME,
        accent_cfg=ARTHUR_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )