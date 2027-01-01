"""Standalone Legendary Titan: 16. Gilgamesh — Babylon King Titan.
Strictly aligned to '16. GILGAMESH (BABYLON KING TITAN)' hero & 3-view turnaround sheet.
Signature Babylonian King Craft & Continuous Orbiting Gate of Babylon:
  - Stepped Ziggurat Bull-Horned Crown Helmet ('Head'): 3-tier Babylonian Ziggurat crown,
    twin curved golden divine bull horns, glowing cyan forehead diamond, fierce cyan V-eyes,
    and sculpted ribbed rectangular Mesopotamian king's beard.
  - Integrated Lion-Head + Lamassu-Wing Pauldrons ('ArmR' / 'ArmL'):
      * Bold high-contrast sculpted white Babylonian Lion Head facing outward-forward on the
        lower pauldron, seamlessly crowned by a sweeping 5-feather gilded Lamassu Wing arch
        mounted directly onto the shoulder armor!
  - Colossal Babylonian Crescent Battle-Axe Halberd ('ArmR' -> 'HalberdPivot' -> 'HalberdSlide'):
      * Asymmetric beveled 6-point 'part.solid' crescent plasma axe blade with deep azure core
        & razor cyan edge, towering top plasma spear spike, sharp rear triangular plasma beak,
        golden cuneiform socket, curved neck power conduit hose & crystal butt spike!
  - Continuously Orbiting 6-Portal Gate of Babylon Sword Halo ('GateHaloPivot' -> 'GateSword0..5'):
      * 6 glowing cyan hexagonal spatial portals + 6 detailed Babylonian plasma swords orbiting
        smoothly 360° behind Gilgamesh's back across ALL clips, accelerating to 720° with
        staggered rapid forward sword-launch volleys in 'skill_2' (Gate of Babylon)!
  - Realistic 3D Interlocking Enkidu Energy Chains ('ArmL' + 'EnkiduChainTail'):
      * 32 authentic alternating-90° interlocking 3D oval chain links wrapped in 2.5 snug helical
        turns around the left vambrace + an 8-link animated dangling chain tail that whips
        forward in 'skill_1' (Enkidu Chains)!
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.68m bull-horn crown, ~5.38m Gate apex).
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

# Babylon King palette: alabaster white, lapis lazuli blue, rich Babylonian gold & cyan plasma
GILG_THEME = {
    'ink': (.010, .015, .026),
    'dark': (.046, .062, .096),
    'steel': (.20, .26, .35),
    'silver': (.85, .71, .36),   # Rich Mesopotamian royal gold for bull horns, trim & sun core
    'bone': (.90, .92, .96),
    'team': (.09, .33, .80),     # Lapis lazuli royal blue
    'lamp': (.18, .95, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for Halberd, Gate Swords & Enkidu Chains!
GILG_PLASMA = {
    'name': 'BS_GilgameshPlasma',
    'color': (.22, .94, 1.0),
    'metal': .06,
    'rough': .08,
    'alpha': .55,
    'emission': 3.6,
}
REF_IMAGE = 'Gemini_Generated_Image_5e17eaea4b08422a (1).png'

# Dedicated Titan skill clips matching gilgamesh_enkidu_chains & gilgamesh_gate_of_babylon
EXTRA_CLIPS = {
    'skill_1': (236, 44),   # Enkidu Chains: left arm thrusts forward whipping glowing chains!
    'skill_2': (288, 52),   # Gate of Babylon: 6 hex portals spin & launch rapid plasma volleys!
}


# ---------------------------------------------------------------------------
# Reusable Babylonian Halberd, Lion+Wing Pauldron, Gate Sword & 3D Chains
# ---------------------------------------------------------------------------

def build_babylon_lion_head(part, origin, forward_dir, up_dir=(0.0, 0.0, 1.0),
                            sc=1.0, mat_main=BONE, mat_trim=SILVER):
    """Build a bold, high-contrast sculpted Babylonian Lion Head (Pauldrons & HQ Flanks)."""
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

    def _tuft(p0, p1, w0, t0, w1, t1, level=2):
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

    # Dark contrast backing collar + 9 sculpted Babylonian lion mane locks
    part.rod(DARK,     tuple(pt(0, .00, -.12)), tuple(pt(0, .00, -.01)), .28 * sc, 12, .26 * sc)
    part.rod(mat_trim, tuple(pt(0, .00, -.14)), tuple(pt(0, .00, -.07)), .30 * sc, 12, .29 * sc, level=1)
    for k in range(9):
        ang = radians(-120.0 + k * 30.0)
        u_m = e_s * sin(ang) + e_u * cos(ang)
        p0 = c + u_m * (.13 * sc) + e_f * (.03 * sc)
        p1 = c + u_m * (.36 * sc) - e_f * (.10 * sc)
        _tuft(p0, p1, .15, .095, .030, .020, level=2 if k % 2 == 0 else 1)

    # Sculpted cranium, sloped feline nose bridge & crisp dark feline nose
    oriented_prism(part, mat_main, pt(0, .05, .11), e_s, e_u, e_f,
                   [(-.13 * sc, .27 * sc, .25 * sc), (.13 * sc, .23 * sc, .21 * sc)],
                   chamfer_ratio=.20)
    p_nb0, p_nb1 = pt(0, .13, .17), pt(0, .00, .36)
    v_nb = p_nb1 - p_nb0
    en3 = v_nb.normalized()
    en2 = en3.cross(e_s).normalized()
    oriented_prism(part, mat_main, (p_nb0 + p_nb1) * .5, e_s, en2, en3,
                   [(-v_nb.length * .50, .14 * sc, .105 * sc),
                    ( v_nb.length * .50, .105 * sc, .082 * sc)], chamfer_ratio=.18)
    oriented_prism(part, DARK, pt(0, -.01, .37), e_s, e_u, e_f,
                   [(-.042 * sc, .100 * sc, .068 * sc), (.042 * sc, .065 * sc, .048 * sc)],
                   chamfer_ratio=.14)

    for s in (-1, 1):
        _tuft(pt(s * .02, .10, .27), pt(s * .16, .16, .15), .08, .068, .06, .048, level=2)
        oriented_prism(part, INK, pt(s * .095, .078, .23), e_s, e_u, e_f,
                       [(-.048 * sc, .090 * sc, .064 * sc), (.048 * sc, .080 * sc, .054 * sc)],
                       chamfer_ratio=.14)
        orb(part, LAMP, pt(s * .095, .078, .265), .034 * sc, 8)
        oriented_prism(part, mat_main, pt(s * .092, -.052, .30), e_s, e_u, e_f,
                       [(-.085 * sc, .130 * sc, .100 * sc), (.075 * sc, .100 * sc, .082 * sc)],
                       chamfer_ratio=.22)
        oriented_prism(part, mat_main, pt(s * .15, .19, .06), e_s, e_u, e_f,
                       [(-.045 * sc, .105 * sc, .120 * sc), (.045 * sc, .075 * sc, .095 * sc)],
                       chamfer_ratio=.22, level=1)

    # Roaring dark mouth cavity, bearded lower jaw & 4 sharp golden fangs
    oriented_prism(part, INK, pt(0, -.11, .24), e_s, e_u, e_f,
                   [(-.095 * sc, .165 * sc, .105 * sc), (.095 * sc, .135 * sc, .085 * sc)],
                   chamfer_ratio=.14)
    oriented_prism(part, mat_main, pt(0, -.19, .23), e_s, e_u, e_f,
                   [(-.095 * sc, .155 * sc, .072 * sc), (.105 * sc, .115 * sc, .062 * sc)],
                   chamfer_ratio=.18)
    for s in (-1, 1):
        part.rod(mat_trim, tuple(pt(s * .065, -.075, .32)), tuple(pt(s * .062, -.155, .33)),
                 .019 * sc, 6, .005 * sc, level=1)
        part.rod(mat_trim, tuple(pt(s * .055, -.170, .29)), tuple(pt(s * .052, -.105, .30)),
                 .015 * sc, 5, .005 * sc, level=1)


def build_lamassu_shoulder_wing(part, root_pt, side_s=1, sc=1.0):
    """Build a sculpted 5-feather Babylonian Lamassu Wing attached directly onto the shoulder!
    Shared between Titan Gilgamesh pauldrons & HQ Gilgamesh citadel flanks.
    """
    r = Vector(root_pt)
    # Curved antique-gold leading-edge wing spar rising outward-upward & slightly back
    p_s0 = r
    p_s1 = r + Vector((side_s * .42 * sc, .10 * sc, .32 * sc))
    p_s2 = r + Vector((side_s * .86 * sc, .24 * sc, .62 * sc))
    part.rod(SILVER, tuple(p_s0), tuple(p_s1), .068 * sc, 8, .056 * sc)
    part.rod(SILVER, tuple(p_s1), tuple(p_s2), .056 * sc, 8, .016 * sc)

    # 5 Layered Swept White Ceramic Feathers fanning gracefully outward-upward from the pauldron!
    # Format: (root_frac, tip_offset_from_root, chord_root, chord_tip, thick)
    feathers = [
        (0.08, Vector((side_s * 1.06, .30, .74)), .19, .055, .058),  # Tallest primary wingtip feather
        (0.24, Vector((side_s * .96,  .28, .50)), .18, .052, .054),
        (0.40, Vector((side_s * .84,  .26, .28)), .17, .050, .050),
        (0.56, Vector((side_s * .70,  .24, .08)), .15, .048, .046),
        (0.72, Vector((side_s * .54,  .20,-.08)), .13, .044, .042),
    ]
    for idx_f, (rf, tip_off, c0, c1, th) in enumerate(feathers):
        pa = p_s0.lerp(p_s1, min(1.0, rf * 1.2)) + Vector((0, .02 * sc, -.05 * idx_f * sc))
        pb = r + tip_off * sc
        v = pb - pa
        l = v.length
        e3 = v.normalized()
        # Keep wing flat face oriented toward front-back (Y) so feathers look broad from Front/Back!
        n_hint = Vector((-side_s * .26, 1.0, 0.0)).normalized()
        e1 = (n_hint - n_hint.dot(e3) * e3).normalized()
        e2 = e3.cross(e1).normalized()  # Strictly right-handed: e1 × e2 == +e3!
        oriented_prism(part, BONE, (pa + pb) * .5, e1, e2, e3,
                       [(-l * .50 - .02 * sc, th * sc, c0 * sc),
                        ( l * .50,            th * .45 * sc, c1 * sc)],
                       chamfer_ratio=.18, level=2 if idx_f < 4 else 1)
        # Subtle golden feather quill highlight on primary feathers
        if idx_f < 3:
            part.rod(SILVER, tuple(pa), tuple(pa.lerp(pb, .52)),
                     .018 * sc, 5, .010 * sc, level=1)


def build_babylon_halberd(part, p_grip, e_ax, edge_hint=(-1.0, 0.0, 0.0),
                          l_below=2.36, l_above=2.32, sc=1.0):
    """Build Gilgamesh's Badass Babylonian Crescent Battle-Axe Halberd (Shared with HQ Spire!).
    Features:
      - Asymmetric beveled 6-point 'part.solid' curved crescent plasma axe blade (+e_edge)
        with deep azure inner core, cuneiform energy accents & razor cyan cutting edge!
      - Towering top translucent cyan plasma spearhead spike!
      - Sharp triangular plasma counter-beak on the rear (-e_edge) of the gilded axe socket!
      - Curved armored power conduit hose looping on the neck & crystal butt-spike at bottom!
    Returns (p_tip, p_blade_mid).
    """
    e3 = e_ax.normalized()
    raw_ed = Vector(edge_hint)
    e_edge = (raw_ed - raw_ed.dot(e3) * e3).normalized()  # Main crescent axe blade side (+e_edge)
    e_flat = e_edge.cross(e3).normalized()                # Strictly right-handed: e_flat × e_edge == +e3!

    def _pt(s_v, b_v=0.0, f_v=0.0):
        return p_grip + e3 * (s_v * sc) + e_edge * (b_v * sc) + e_flat * (f_v * sc)

    s_butt = -l_below
    s_head = l_above - 1.18   # Center of gilded Babylonian halberd socket (at +1.14m for sc=1)
    s_top  = l_above          # Razor top spearhead tip (+2.32m above grip!)

    # 1. Long Reinforced Polearm Haft, Gilded Mesopotamian Collar Sleeves & Crystal Butt-Spike
    part.rod(DARK,   tuple(_pt(s_butt + .34)), tuple(_pt(s_head + .18)), .048 * sc, 10, .054 * sc)
    part.rod(SILVER, tuple(_pt(s_butt + .30)), tuple(_pt(s_butt + .58)), .068 * sc, 10, .062 * sc)
    part.rod(SILVER, tuple(_pt(s_head - .66)), tuple(_pt(s_head - .16)), .076 * sc, 10, .086 * sc)
    for s_ring in (-1.18, -.22, .22, s_head - .68, s_head - .18):
        part.rod(SILVER, tuple(_pt(s_ring - .04)), tuple(_pt(s_ring + .04)),
                 .082 * sc if s_ring > .5 else .064 * sc, 10,
                 .082 * sc if s_ring > .5 else .064 * sc, level=1)
    # Glowing cyan diamond crystal butt-spike at bottom (Detail Breakdown & Hero Art!)
    oriented_prism(part, ACCENT, _pt(s_butt + .16), e_flat, e_edge, e3,
                   [(-.16 * sc, .010 * sc, .012 * sc), (0.0, .052 * sc, .125 * sc),
                    (.16 * sc, .048 * sc, .082 * sc)], chamfer_ratio=.16)
    part.rod(LAMP, tuple(_pt(s_butt)), tuple(_pt(s_butt + .28)), .014 * sc, 6, .030 * sc, level=0)

    # Curved Armored Power Conduit Hose looping on rear side of shaft into the axe socket!
    hose = [
        _pt(s_head - .52, -.07), _pt(s_head - .42, -.19),
        _pt(s_head - .18, -.20), _pt(s_head - .06, -.10),
    ]
    for ha, hb in zip(hose, hose[1:]):
        part.rod(DARK, tuple(ha), tuple(hb), .028 * sc, 8, .028 * sc, level=1)
        part.rod(LAMP, tuple((ha + hb) * .5 - e3 * (.016 * sc)),
                 tuple((ha + hb) * .5 + e3 * (.016 * sc)), .034 * sc, 6, .034 * sc, level=0)

    # 2. HEAVY GILDED BABYLONIAN AXE SOCKET + CYAN DIAMOND CORE + TOP SPEARHEAD SPIKE!
    oriented_prism(part, SILVER, _pt(s_head), e_flat, e_edge, e3,
                   [(-.26 * sc, .19 * sc, .24 * sc), (.26 * sc, .17 * sc, .22 * sc)],
                   chamfer_ratio=.18)
    oriented_prism(part, DARK, _pt(s_head), e_flat, e_edge, e3,
                   [(-.18 * sc, .21 * sc, .14 * sc), (.18 * sc, .20 * sc, .12 * sc)],
                   chamfer_ratio=.14, level=1)
    oriented_prism(part, LAMP, _pt(s_head), e_flat, e_edge, e3,
                   [(-.13 * sc, .23 * sc, .085 * sc), (.13 * sc, .22 * sc, .065 * sc)],
                   chamfer_ratio=.20)

    # Towering Razor Translucent Cyan Top Halberd Spear Spike (s_head+0.20 -> s_top!)
    l_sp = s_top - (s_head + .20)
    oriented_prism(part, ACCENT, _pt(s_head + .20 + l_sp * .5), e_flat, e_edge, e3,
                   [(-l_sp * .50, .052 * sc, .14 * sc), (-l_sp * .26, .048 * sc, .26 * sc),
                    ( l_sp * .50, .008 * sc, .010 * sc)], chamfer_ratio=.14)
    part.rod(LAMP, tuple(_pt(s_head + .22)), tuple(_pt(s_top)), .018 * sc, 6, .005 * sc, level=0)
    for se in (-1, 1):
        part.rod(LAMP, tuple(_pt(s_head + .20 + l_sp * .24, se * .13)),
                 tuple(_pt(s_top)), .012 * sc, 5, .005 * sc, level=0)

    # 3. SHARP TRIANGULAR CYAN PLASMA REAR COUNTER-BEAK (-e_edge side of socket!)
    e_bk = -e_edge
    e_bu = -e3  # Strictly right-handed: e_flat × (-e3) == -e_edge == +e_bk!
    oriented_prism(part, SILVER, _pt(s_head, -.16), e_flat, e_bu, e_bk,
                   [(-.09 * sc, .13 * sc, .22 * sc), (.09 * sc, .09 * sc, .16 * sc)],
                   chamfer_ratio=.16)
    oriented_prism(part, ACCENT, _pt(s_head, -.34), e_flat, e_bu, e_bk,
                   [(-.14 * sc, .046 * sc, .44 * sc), (.18 * sc, .010 * sc, .012 * sc)],
                   chamfer_ratio=.14)
    part.rod(LAMP, tuple(_pt(s_head + .22, -.20)), tuple(_pt(s_head, -.52)), .013 * sc, 5, .005 * sc, level=0)
    part.rod(LAMP, tuple(_pt(s_head - .22, -.20)), tuple(_pt(s_head, -.52)), .013 * sc, 5, .005 * sc, level=0)

    # 4. COLOSSAL SWEEPING CRESCENT BABYLONIAN BATTLE-AXE BLADE (+e_edge side via 'part.solid'!)
    # Heavy gilded & steel beveled inner axe cheek plate anchored to socket
    oriented_prism(part, SILVER, _pt(s_head, .22), e_flat, e3, e_edge,
                   [(-.13 * sc, .15 * sc, .38 * sc), (.14 * sc, .10 * sc, .54 * sc)],
                   chamfer_ratio=.16)
    oriented_prism(part, DARK, _pt(s_head, .24), e_flat, e3, e_edge,
                   [(-.10 * sc, .165 * sc, .26 * sc), (.11 * sc, .12 * sc, .38 * sc)],
                   chamfer_ratio=.14, level=1)

    # 9-Station Seamless Curved Crescent Plasma Axe Blade (sweeping from -0.68m lower horn -> +0.84m upper horn!)
    # Format: (s_offset_from_s_head, inner_edge_b_in, outer_edge_b_out, half_thick_in, half_thick_rg)
    axe_prof = [
        (-.66, .34, .44, .008, .008),   # Razor hooked lower beard horn tip!
        (-.50, .28, .60, .016, .018),
        (-.30, .25, .71, .022, .025),
        (-.10, .24, .77, .024, .027),   # Widest deadly crescent belly!
        ( .10, .24, .77, .024, .027),
        ( .30, .25, .72, .022, .025),
        ( .50, .28, .64, .018, .020),
        ( .68, .32, .56, .014, .015),
        ( .82, .38, .44, .006, .006),   # Soaring razor upper crescent horn tip!
    ]

    def _axe_ring(ds, b_in, b_out, t_in, t_rg):
        b_rg = b_in + .52 * (b_out - b_in)
        t_ct = .004 if abs(ds) < .74 else .002
        pts_2d = [
            (-t_in, b_in), ( t_in, b_in), ( t_rg, b_rg),
            ( t_ct, b_out), (-t_ct, b_out), (-t_rg, b_rg),
        ]
        return [tuple(_pt(s_head + ds, b_v, a_v)) for a_v, b_v in pts_2d]

    part.solid([_axe_ring(*row) for row in axe_prof], ACCENT)

    # Inner Deep Lapis-Azure Core Plate visible through the translucent cyan crescent blade!
    if part.lod <= 1:
        part.solid([
            _axe_ring(ds, b_in + .02, b_in + .58 * (b_out - b_in), t_in * .66, t_rg * .68)
            for ds, b_in, b_out, t_in, t_rg in axe_prof[1:-1]
        ], TEAM)

    # Blazing continuous cyan razor cutting contour & inner plasma-to-gold seam glow!
    out_pts = [_pt(s_head + ds, b_out) for ds, _, b_out, _, _ in axe_prof]
    in_pts  = [_pt(s_head + ds, b_in)  for ds, b_in, _, _, _ in axe_prof]
    for k in range(len(axe_prof) - 1):
        part.rod(LAMP, tuple(out_pts[k]), tuple(out_pts[k + 1]), .015 * sc, 5, .015 * sc, level=0)
        part.rod(LAMP, tuple(in_pts[k]),  tuple(in_pts[k + 1]),  .011 * sc, 5, .011 * sc, level=1)
    # Subtle glowing Babylonian cuneiform-style energy glyphs along the mid crescent face
    for ds_g, b_g in ((-.28, .48), (-.08, .54), (.12, .54), (.32, .49)):
        part.rod(LAMP, tuple(_pt(s_head + ds_g - .05, b_g, .026)),
                 tuple(_pt(s_head + ds_g + .05, b_g + .02, .026)), .008 * sc, 4, .008 * sc, level=0)
        part.rod(LAMP, tuple(_pt(s_head + ds_g - .05, b_g, -.026)),
                 tuple(_pt(s_head + ds_g + .05, b_g + .02, -.026)), .008 * sc, 4, .008 * sc, level=0)

    return _pt(s_top), _pt(s_head, .64)


def build_babylon_gate_sword(part, origin, blade_dir, portal_normal=(0.0, -1.0, 0.0), sc=1.0):
    """Build ONE glowing cyan Hexagonal Gate-of-Babylon Portal + Ornate Babylonian Plasma Sword!
    Shared between Titan Gilgamesh's 6-sword orbiting halo & HQ Gilgamesh's 8-sword halo.
    """
    c = Vector(origin)
    e_b = Vector(blade_dir).normalized()
    pn = Vector(portal_normal).normalized()
    e_p1 = (e_b - e_b.dot(pn) * pn)
    e_p1 = e_p1.normalized() if e_p1.length > 1e-4 else Vector((0.0, 0.0, 1.0))
    e_p2 = pn.cross(e_p1).normalized()

    # 1. Double-Ring Translucent Cyan Hexagonal Gate of Babylon Portal!
    for r_hex, r_th, mat_h, lvl in ((.30 * sc, .016 * sc, LAMP, 2), (.22 * sc, .011 * sc, LAMP, 1)):
        pts = [c + (e_p1 * cos(k * pi / 3.0) + e_p2 * sin(k * pi / 3.0)) * r_hex for k in range(6)]
        for a_p, b_p in zip(pts, pts[1:] + pts[:1]):
            part.rod(mat_h, tuple(a_p), tuple(b_p), r_th, 5, r_th, level=lvl)
    part.rod(ACCENT, tuple(c - pn * (.012 * sc)), tuple(c + pn * (.012 * sc)), .28 * sc, 6, .28 * sc)

    # 2. Ornate Babylonian Plasma Sword emerging proudly out of the Hex Portal!
    e_flat = (pn - pn.dot(e_b) * e_b)
    e_flat = e_flat.normalized() if e_flat.length > 1e-4 else e_p2
    e_w = e_b.cross(e_flat).normalized()  # Strictly right-handed: e_flat × e_w == +e_b!

    def sp(s_v, w_v=0.0):
        return c + e_b * (s_v * sc) + e_w * (w_v * sc)

    # Hilt, pommel & winged royal crossguard positioned cleanly at the portal center
    part.rod(DARK,   tuple(sp(-.28)), tuple(sp(.02)), .026 * sc, 6, .028 * sc)
    orb(part, SILVER, tuple(sp(-.30)), .044 * sc, 6, level=1)
    oriented_prism(part, SILVER, sp(.03), e_flat, e_w, e_b,
                   [(-.032 * sc, .068 * sc, .32 * sc), (.032 * sc, .058 * sc, .26 * sc)],
                   chamfer_ratio=.16)
    orb(part, LAMP, tuple(sp(.05)), .034 * sc, 6, level=0)

    # Razor translucent cyan double-edged plasma sword blade tapering to a sharp tip!
    oriented_prism(part, ACCENT, sp(.44), e_flat, e_w, e_b,
                   [(-.38 * sc, .034 * sc, .145 * sc), (.22 * sc, .028 * sc, .120 * sc),
                    (.42 * sc, .006 * sc, .008 * sc)], chamfer_ratio=.14)
    part.rod(LAMP, tuple(sp(.06)), tuple(sp(.86)), .015 * sc, 5, .005 * sc, level=0)


def build_interlocking_chain(part, pts, link_len=.092, link_w=.048, rod_r=.010, sc=1.0):
    """Build REALISTIC 3D INTERLOCKING OVAL CHAIN LINKS along a 3D polyline `pts`!
    Consecutive links alternate 90° around the curve tangent and overlap inside each other's
    hollow centers so every single link reads as a genuine physical energy chain!
    """
    # Resample polyline into uniformly spaced chain link centers (spacing = 0.66 * link_len!)
    step = link_len * .66 * sc
    vecs = [Vector(p) for p in pts]
    samples = []
    acc = 0.0
    prev = vecs[0]
    for nxt in vecs[1:]:
        seg = nxt - prev
        sl = seg.length
        if sl < 1e-5:
            continue
        u = seg / sl
        pos = step - acc if samples else 0.0
        while pos <= sl:
            samples.append((prev + u * pos, u))
            pos += step
        acc = sl - (pos - step)
        prev = nxt

    hl = link_len * .50 * sc
    hw = link_w * .50 * sc
    rr = rod_r * sc
    n_prev = Vector((0.0, 0.0, 1.0))

    for idx, (c, t_hat) in enumerate(samples):
        # Parallel-transport frame smoothly along the 3D helix so links never twist wildly!
        n_cur = n_prev - n_prev.dot(t_hat) * t_hat
        if n_cur.length < 1e-4:
            alt = Vector((1.0, 0.0, 0.0)) if abs(t_hat.x) < .8 else Vector((0.0, 1.0, 0.0))
            n_cur = alt - alt.dot(t_hat) * t_hat
        n_cur = n_cur.normalized()
        b_cur = t_hat.cross(n_cur).normalized()
        n_prev = n_cur

        # Alternate link plane by 90° on every consecutive link -> true physical interlocking!
        e_lat = n_cur if (idx % 2 == 0) else b_cur

        # 6-point crisp elongated oval/stadium chain link ring!
        loop = [
            c + t_hat * ( hl * .55) + e_lat * ( hw),
            c + t_hat * ( hl),
            c + t_hat * ( hl * .55) + e_lat * (-hw),
            c + t_hat * (-hl * .55) + e_lat * (-hw),
            c + t_hat * (-hl),
            c + t_hat * (-hl * .55) + e_lat * ( hw),
        ]
        for a_p, b_p in zip(loop, loop[1:] + loop[:1]):
            part.rod(LAMP,   tuple(a_p), tuple(b_p), rr,       5, rr,       level=2)
            part.rod(ACCENT, tuple(a_p), tuple(b_p), rr * 1.6, 5, rr * 1.6, level=0)


def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for downward arm segments."""
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_gilg_arm_segments(arm, p_sh, p_elb, p_wrs, side_s):
    """Build Gilgamesh's Integrated Lion-Head + Swept Lamassu-Wing Pauldron & Armored Arm!"""
    orb(arm, DARK, tuple(p_sh), .21, 10)
    arm.rod(STEEL, (p_sh.x, p_sh.y - .18, p_sh.z), (p_sh.x, p_sh.y + .18, p_sh.z), .16, 10, .16, level=1)

    # 1. INTEGRATED LION-HEAD + SWEPT LAMASSU-WING PAULDRON (Matches all 3 Reference Sheets!)
    # Recessed royal-blue & gold lower shoulder base plate
    slab(arm, TEAM,   (side_s * 1.24, 0.0, 3.64), (.62, .78, .32),
         rot=(0, -side_s * 24, 0), chamfer=.12, taper=(.88, .90))
    slab(arm, BONE,   (side_s * 1.32, 0.0, 3.50), (.58, .76, .16),
         rot=(0, -side_s * 30, 0), chamfer=.06)
    slab(arm, SILVER, (side_s * 1.38, 0.0, 3.44), (.60, .80, .07),
         rot=(0, -side_s * 30, 0), chamfer=.025)
    # Front circular golden Babylonian sunburst shoulder hub (Hero & Front Views!)
    arm.rod(DARK,   (side_s * 1.00, -.38, 3.58), (side_s * 1.00, -.48, 3.58), .19, 12, .175)
    arm.rod(SILVER, (side_s * 1.00, -.42, 3.58), (side_s * 1.00, -.50, 3.58), .16, 12, .150)
    arm.rod(TEAM,   (side_s * 1.00, -.46, 3.58), (side_s * 1.00, -.52, 3.58), .09, 10, .085, level=1)

    # A) BOLD SCULPTED BABYLONIAN LION HEAD on outer-lower shoulder!
    lion_o = Vector((side_s * 1.44, -.06, 3.64))
    lion_f = Vector((side_s * .84, -.54, -.04)).normalized()
    build_babylon_lion_head(arm, lion_o, forward_dir=lion_f, up_dir=(0.0, 0.0, 1.0),
                            sc=1.22, mat_main=BONE, mat_trim=SILVER)

    # B) SWEPT 5-FEATHER LAMASSU WING ATTACHED DIRECTLY TO UPPER SHOULDER PAULDRON!
    build_lamassu_shoulder_wing(arm, (side_s * 1.08, .06, 3.84), side_s=side_s, sc=1.02)

    # 2. Collinear Knight Bicep, Elbow Drum & Gilded Forearm Vambrace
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
                   [(-l_fa * .30, .08, .22), (l_fa * .30, .07, .18)], chamfer_ratio=.14, level=1)
    oriented_prism(arm, SILVER, p_wrs - e_fa * .05, e_fx, e_ffwd, e_fa,
                   [(-.045, .32, .34), (.045, .28, .30)], chamfer_ratio=.16)
    return e_fx, e_ffwd, e_fa, e_fout


def build_sculpted_fist(part, hx, hy, hz, side_s=-1):
    """Build a sculpted heavy armored fist gripping the halberd haft or clenched left gauntlet."""
    slab(part, DARK, (hx + side_s * .040, hy + .016, hz), (.078, .138, .158), chamfer=.026)
    slab(part, BONE, (hx + side_s * .068, hy + .018, hz + .01), (.048, .124, .138), chamfer=.020)
    for k in range(4):
        fz = hz - .054 + k * .036
        slab(part, DARK, (hx, hy - .058, fz), (.132, .048, .030), chamfer=.008)
        slab(part, STEEL, (hx - side_s * .048, hy - .014, fz), (.042, .086, .026), chamfer=.006, level=1)
    slab(part, DARK, (hx - side_s * .035, hy - .038, hz + .070), (.098, .058, .035),
         rot=(0, side_s * 16, 0), chamfer=.009)
    slab(part, BONE, (hx + side_s * .016, hy - .050, hz + .074), (.052, .034, .030),
         rot=(0, side_s * 16, 0), chamfer=.007, level=1)


# ---------------------------------------------------------------------------
# 1. Stepped Ziggurat Bull-Horned Crown & Sculpted Babylonian King Beard
# ---------------------------------------------------------------------------

def build_gilgamesh_helmet(m, torso):
    """Build Gilgamesh's Iconic Stepped Ziggurat Crown, Golden Bull Horns & Royal Beard."""
    head = m.part('Head', torso, (0.0, 0.0, 3.86))
    head.rod(DARK, (0.0, .01, 3.74), (0.0, .01, 4.02), .20, 10, .18)

    # 1. Recessed Dark Inner Visor Core & Sculpted Mesopotamian Helmet Cheek/Neck Skirt
    slab(head, INK,  (0.0, -.06, 4.12), (.38, .36, .32), chamfer=.08)
    slab(head, BONE, (0.0,  .04, 4.24), (.46, .48, .28), chamfer=.12)
    slab(head, BONE, (0.0,  .22, 4.04), (.46, .22, .30), rot=(18, 0, 0),
         chamfer=.08, taper=(1.06, .88))

    # Fierce Glowing Cyan Predator Eyes & Angular Babylonian Faceplate Cheeks
    for s in (-1, 1):
        p_e0 = Vector((s * .022, -.245, 4.135))
        p_e1 = Vector((s * .182, -.190, 4.185))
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
        slab(head, BONE, (s * .155, -.140, 4.06), (.145, .22, .20),
             rot=(12, -s * 12, -s * 24), chamfer=.04, taper=(.74, .82))
        slab(head, STEEL, (s * .215, .00, 4.12), (.095, .26, .24),
             rot=(0, -s * 12, -s * 6), chamfer=.03, level=1)

    # 2. SCULPTED MESOPOTAMIAN BRAIDED ROYAL KING'S BEARD (Detail Middle Right!)
    slab(head, STEEL, (0.0, -.22, 3.96), (.26, .16, .28), rot=(-8, 0, 0),
         chamfer=.05, taper=(.78, .84))
    slab(head, DARK,  (0.0, -.25, 3.84), (.21, .12, .16), rot=(-10, 0, 0),
         chamfer=.035, taper=(.84, .86), level=1)
    # 4 crisp vertical Babylonian beard braid ribs & sculpted mustache wings
    for sx_b in (-.075, -.025, .025, .075):
        head.rod(DARK, (sx_b, -.295, 4.02), (sx_b * .90, -.305, 3.78), .012, 4, .010, level=1)
    for s in (-1, 1):
        slab(head, STEEL, (s * .09, -.245, 4.04), (.12, .08, .07),
             rot=(-6, s * 18, -s * 22), chamfer=.02, level=1)

    # 3. STEPPED 3-TIER BABYLONIAN ZIGGURAT CROWN + TWIN CURVED GOLDEN BULL HORNS!
    slab(head, SILVER, (0.0, .02, 4.28), (.48, .50, .10), chamfer=.04)
    # 3 stepped Ziggurat tiers rising proudly atop the royal helmet!
    slab(head, BONE,   (0.0, .03, 4.40), (.40, .42, .14), chamfer=.04)
    slab(head, BONE,   (0.0, .03, 4.53), (.30, .32, .12), chamfer=.035)
    slab(head, BONE,   (0.0, .03, 4.64), (.20, .22, .10), chamfer=.03, level=1)
    slab(head, SILVER, (0.0, .03, 4.47), (.36, .38, .032), chamfer=.01, level=1)
    # Central Golden Forehead Crest & Glowing Cyan Diamond Jewel!
    slab(head, SILVER, (0.0, -.255, 4.35), (.15, .085, .24), rot=(-12, 0, 0),
         chamfer=.03, taper=(.40, .70))
    orb(head, LAMP, (0.0, -.288, 4.34), .046, 10)
    # Twin Curved Golden Mesopotamian Divine Bull Horns sweeping upward!
    for s in (-1, 1):
        h0 = Vector((s * .20, -.12, 4.30))
        h1 = Vector((s * .34, -.10, 4.42))
        h2 = Vector((s * .36, -.06, 4.60))
        h3 = Vector((s * .29, -.02, 4.74))
        for ha, hb, ra, rb in ((h0, h1, .054, .044), (h1, h2, .044, .030), (h2, h3, .030, .009)):
            head.rod(SILVER, tuple(ha), tuple(hb), ra, 8, rb)

    waves(head, 'idle_loop', 'rz', 4.5)
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Babylonian Royal Skirt, Gilded Tassets & Armored Conqueror Legs
# ---------------------------------------------------------------------------

def build_gilg_legs(m, pelvis):
    """Build Gilgamesh's lapis-and-gold Babylonian royal waist armor & powerful legs."""
    slab(pelvis, DARK, (0.0, 0.0, 2.26), (.94, .66, .42), chamfer=.10)
    slab(pelvis, BONE, (0.0, -.26, 2.24), (.46, .34, .44), chamfer=.09, taper=(.74, .82))
    # Golden Babylonian Hexagonal Belt Buckle with Glowing Cyan Core!
    slab(pelvis, SILVER, (0.0, -.37, 2.32), (.48, .16, .20), chamfer=.05, taper=(.76, .84))
    pelvis.rod(LAMP, (0.0, -.42, 2.32), (0.0, -.48, 2.32), .095, 6, .085)

    # Front White & Lapis-Blue Babylonian Tabard Banner
    tab = m.part('FrontTabard', pelvis, (0.0, -.34, 2.18))
    slab(tab, TEAM,   (0.0, -.36, 1.66), (.40, .065, .96), rot=(-9, 0, 0),
         chamfer=.03, taper=(.66, .86))
    slab(tab, BONE,   (0.0, -.385, 1.88), (.28, .06, .46), rot=(-9, 0, 0),
         chamfer=.025, taper=(.70, .86), level=1)
    slab(tab, SILVER, (0.0, -.39, 1.24), (.30, .072, .12), rot=(-9, 0, 0),
         chamfer=.02, taper=(.54, .82), level=1)
    waves(tab, 'move_loop', 'rx', -10.0, cycles=2)
    tab.motion('fold', 'rx', [(0.00, 0.0), (.72, -26.0), (1.00, -26.0)])
    tab.motion('deploy', 'rx', [(0.00, -26.0), (.72, 0.0), (1.00, 0.0)])

    # Gilded Hip Tassets + Flowing Split Lapis-Blue Babylonian Waist Coat Panels!
    for s, tag in ((-1, 'L'), (1, 'R')):
        slab(pelvis, BONE,   (s * .60, -.02, 2.08), (.20, .66, .68),
             rot=(0, -s * 22, 0), chamfer=.07, taper=(.84, .88))
        slab(pelvis, TEAM,   (s * .68, -.02, 1.78), (.14, .62, .16),
             rot=(0, -s * 22, 0), chamfer=.03, level=1)
        slab(pelvis, SILVER, (s * .66, -.02, 2.34), (.15, .58, .10),
             rot=(0, -s * 22, 0), chamfer=.03, level=1)

        # Clean compact split royal-blue skirt tails (stay well clear of orbiting Gate Halo!)
        skirt = m.part('BabylonSkirt' + tag, pelvis, (s * .40, .28, 2.16))
        slab(skirt, TEAM,   (s * .64, .34, 1.44), (.54, .068, 1.38),
             rot=(12, -s * 16, -s * 22), chamfer=.035, taper=(1.22, .88))
        slab(skirt, SILVER, (s * .74, .40, .80), (.68, .078, .085),
             rot=(12, -s * 16, -s * 22), chamfer=.02, level=1)
        waves(skirt, 'idle_loop', 'rx', 2.4)
        waves(skirt, 'move_loop', 'rx', 10.0, cycles=2)
        skirt.motion('fold', 'rx', [(0.00, 0.0), (.72, 22.0), (1.00, 22.0)])
        skirt.motion('deploy', 'rx', [(0.00, 22.0), (.72, 0.0), (1.00, 0.0)])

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
        slab(knee, BONE,   (kx, -.30, 1.26), (.42, .26, .48), chamfer=.08, taper=(.72, .84))
        slab(knee, SILVER, (kx, -.36, 1.10), (.32, .12, .14), chamfer=.03, level=1)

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

        hip.motion('fold', 'rx', [(0.00, 0.0), (.18, -14.0), (.72, -68.0), (1.00, -68.0)])
        knee.motion('fold', 'rx', [(0.00, 0.0), (.18, 26.0), (.72, 118.0), (1.00, 118.0)])
        foot.motion('fold', 'rx', [(0.00, 0.0), (.18, -12.0), (.72, -50.0), (1.00, -50.0)])

        hip.motion('deploy', 'rx', [(0.00, -68.0), (.22, -64.0), (.76, -4.0), (1.00, 0.0)])
        knee.motion('deploy', 'rx', [(0.00, 118.0), (.22, 112.0), (.76, 8.0), (1.00, 0.0)])
        foot.motion('deploy', 'rx', [(0.00, -50.0), (.22, -48.0), (.76, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 3. Upper Body: Shamash Core, Orbiting 6-Sword Gate Halo, Halberd & Enkidu Chains
# ---------------------------------------------------------------------------

def build_gilg_upper_body(m, pelvis):
    """Build Torso, Ziggurat Helm, Orbiting Gate of Babylon, Halberd & 3D Enkidu Chains."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.46))

    # 1. BABYLON KING CUIRASS, 8-POINT SHAMASH SUNBURST REACTOR & THRUSTER BACKPACK!
    slab(torso, DARK, (0.0, 0.0, 2.74), (.82, .60, .58), chamfer=.09)
    for k in range(3):
        slab(torso, BONE, (0.0, -.28, 2.56 + k * .14), (.46 + k * .08, .18, .11),
             chamfer=.035, level=1)
    slab(torso, DARK,   (0.0, .02, 3.38), (1.40, .92, .88), chamfer=.17)
    slab(torso, BONE,   (0.0, -.04, 3.42), (1.54, .98, .92), chamfer=.20, taper=(1.12, .92))
    slab(torso, SILVER, (0.0, -.02, 3.82), (1.28, .82, .16), chamfer=.09, level=1)
    slab(torso, BONE,   (0.0, -.02, 3.88), (.74, .62, .16), chamfer=.09, taper=(.84, .88))
    for s in (-1, 1):
        slab(torso, BONE, (s * .48, -.42, 3.46), (.56, .28, .50),
             rot=(-8, -s * 12, -s * 14), chamfer=.09)
        slab(torso, TEAM, (s * .28, -.49, 3.10), (.32, .05, .07),
             rot=(0, s * 18, -s * 14), level=1)

    # Iconic 8-Point Golden Shamash Sunburst Chest Reactor!
    torso.rod(DARK,   (0.0, -.45, 3.42), (0.0, -.58, 3.42), .29, 16, .27)
    torso.rod(SILVER, (0.0, -.49, 3.42), (0.0, -.60, 3.42), .25, 16, .23)
    orb(torso, LAMP,  (0.0, -.59, 3.42), .19, 14)
    for k in range(8):
        ang = k * (2 * pi / 8)
        r_len = .39 if k % 2 == 0 else .31
        torso.rod(SILVER,
                  (.20 * cos(ang), -.54, 3.42 + .20 * sin(ang)),
                  (r_len * cos(ang), -.54, 3.42 + r_len * sin(ang)),
                  .036 if k % 2 == 0 else .026, 6, .008, level=1)

    # Rear Armored Thruster Backpack (Back View!)
    slab(torso, BONE, (0.0, .62, 3.40), (1.02, .48, .96), chamfer=.13, taper=(.88, .92))
    slab(torso, SILVER, (0.0, .85, 3.54), (.50, .09, .36), chamfer=.04, level=1)
    for s in (-1, 1):
        torso.rod(DARK, (s * .30, .66, 3.04), (s * .36, .92, 2.70), .195, 12, .16)
        torso.rod(LAMP, (s * .35, .90, 2.74), (s * .37, .94, 2.66), .095, 8, .078, level=0)

    # 2. STEPPED ZIGGURAT BULL-HORNED KING HELMET & ROYAL BEARD
    build_gilgamesh_helmet(m, torso)

    # 3. CONTINUOUSLY ORBITING 6-PORTAL GATE OF BABYLON PLASMA SWORD HALO ('GateHaloPivot')!
    # Positioned cleanly behind backpack & wings at y = +1.04m, z = 3.88m (R = 1.44m) so ALL
    # 6 hexagonal portals & plasma swords orbit 360° continuously with ZERO collision!
    c_halo = Vector((0.0, 1.04, 3.88))
    R_halo = 1.44
    gate_halo = m.part('GateHaloPivot', torso, tuple(c_halo))

    for k in range(6):
        ang = k * (2.0 * pi / 6.0)
        u_r = Vector((sin(ang), 0.0, cos(ang)))
        p_port = c_halo + u_r * R_halo
        # Tilt each sword slightly forward (-Y) so it looks ready to shoot out of its hex portal!
        e_sw = (u_r * .92 + Vector((0.0, -.39, 0.0))).normalized()

        g_sw = m.part(f'GateSword{k}', gate_halo, tuple(p_port))
        build_babylon_gate_sword(g_sw, p_port, blade_dir=e_sw, portal_normal=(0.0, -1.0, 0.0), sc=1.02)

        # In 'skill_2' (Gate of Babylon), each sword thrusts forward rapidly out of its hex portal
        # in staggered volleys while the entire 6-portal wheel spins rapidly!
        t0 = .10 + (k % 3) * .08
        vol = [(0.00, 0.0)]
        for wave_i in range(3):
            tw = t0 + wave_i * .26
            if tw + .14 < .96:
                vol.extend([(tw, 0.0), (tw + .06, -.78), (tw + .13, .08), (tw + .17, 0.0)])
        vol.append((1.00, 0.0))
        g_sw.motion('skill_2', 'y', vol)
        g_sw.motion('fire_air', 'y', [(0.00, 0.0), (.24, -.48), (.68, -.36), (1.00, 0.0)])

    # CONTINUOUS 360° ORBITAL ROTATION ACROSS ALL CLIPS (720° overdrive in Gate of Babylon!)
    for clip, turns in (('idle_loop', 1), ('move_loop', 1), ('fire_ground', 1),
                        ('fire_air', 2), ('skill_1', 1), ('skill_2', 2),
                        ('fold', 1), ('deploy', 1)):
        gate_halo.motion(clip, 'ry', [(i / 16, 360.0 * turns * i / 16) for i in range(17)])

    m.part('GateOfBabylonOrigin', gate_halo, (0.0, .96, 4.35))
    m.part('AirMuzzle', gate_halo, (0.0, .96, 4.35))

    # 4. RIGHT ARM (-X) + LION+WING PAULDRON + COLOSSAL BABYLONIAN CRESCENT HALBERD!
    sh_r = (-1.02, 0.0, 3.66)
    arm_r = m.part('ArmR', torso, sh_r)
    p_sh_r = Vector((-1.06, 0.0, 3.56))
    p_elb_r = Vector((-1.26, .04, 2.94))
    p_wrs_r = Vector((-1.42, -.38, 2.48))
    build_gilg_arm_segments(arm_r, p_sh_r, p_elb_r, p_wrs_r, side_s=-1)

    gx, gy, gz = p_wrs_r.x, p_wrs_r.y, p_wrs_r.z
    build_sculpted_fist(arm_r, gx, gy, gz, side_s=-1)

    # TWO-STAGE COLOSSAL BABYLONIAN BATTLE-AXE HALBERD ('HalberdPivot' -> 'HalberdSlide'):
    # Vertical-ready regal stance (crystal butt cleanly at z = 0.08m, crescent axe at z = 3.1..4.8m!)
    hal_piv = m.part('HalberdPivot', arm_r, (gx, gy, gz))
    hal_sld = m.part('HalberdSlide', hal_piv, (gx, gy, gz))
    p_hal_tip, p_hal_mid = build_babylon_halberd(
        hal_sld, Vector((gx, gy, gz)), Vector((0.0, 0.0, 1.0)),
        edge_hint=(-.68, -.73, 0.0), l_below=2.40, l_above=2.36, sc=1.0
    )

    m.part('HalberdTip', hal_sld, tuple(p_hal_tip))
    m.part('HalberdBladeCenter', hal_sld, tuple(p_hal_mid))
    m.part('GroundMuzzle', hal_sld, tuple(p_hal_mid))

    # 5. LEFT ARM (+X) + LION+WING PAULDRON + REALISTIC 3D INTERLOCKING ENKIDU CHAINS!
    sh_l = (1.02, 0.0, 3.66)
    arm_l = m.part('ArmL', torso, sh_l)
    p_sh_l = Vector((1.06, 0.0, 3.56))
    p_elb_l = Vector((1.26, -.04, 2.94))
    p_wrs_l = Vector((1.38, -.26, 2.38))
    e_fx_l, e_ffwd_l, e_fa_l, e_fout_l = build_gilg_arm_segments(
        arm_l, p_sh_l, p_elb_l, p_wrs_l, side_s=1
    )
    build_sculpted_fist(arm_l, p_wrs_l.x, p_wrs_l.y, p_wrs_l.z, side_s=1)

    # Ornate Glowing Cyan Enkidu Chain-Core Emitter mounted on outer left vambrace!
    p_fa_l = (p_elb_l + p_wrs_l) * .5
    p_core_l = p_fa_l + e_fout_l * .19
    oriented_prism(arm_l, SILVER, p_core_l, e_fx_l, e_ffwd_l, e_fa_l,
                   [(-.15, .07, .22), (.15, .06, .18)], chamfer_ratio=.18)
    orb(arm_l, LAMP,   tuple(p_core_l + e_fout_l * .045), .075, 10)
    orb(arm_l, ACCENT, tuple(p_core_l + e_fout_l * .055), .105, 10, level=1)

    # REALISTIC 2.5-TURN HELICAL 3D INTERLOCKING ENKIDU CHAINS WRAPPED SNUGLY AROUND LEFT FOREARM!
    # Builds a smooth 3D spiral around the left forearm axis (p_elb_l -> p_wrs_l) at r = 0.255m
    # so every alternating-90° chain link wraps physically around the vambrace without clipping!
    helix_pts = []
    n_h = 46
    for i in range(n_h):
        u = i / (n_h - 1)
        s_along = .14 + u * .76                      # From upper forearm down to wrist cuff
        ang = radians(-30.0) + u * (2.35 * 2.0 * pi) # 2.35 tight wraps around the vambrace!
        r_rad = .255 + .018 * sin(u * pi)            # Slightly bowed outward around armor bulge
        p_ax = p_elb_l.lerp(p_wrs_l, s_along)
        p_pt = p_ax + (e_fout_l * cos(ang) + e_ffwd_l * sin(ang)) * r_rad
        helix_pts.append(p_pt)
    build_interlocking_chain(arm_l, helix_pts, link_len=.095, link_w=.048, rod_r=.0105, sc=1.0)

    # Articulated Hanging Free Tail of 8 Interlocking Enkidu Chain Links ('EnkiduChainTail')!
    p_tail0 = helix_pts[-1]
    en_tail = m.part('EnkiduChainTail', arm_l, tuple(p_tail0))
    tail_pts = [
        p_tail0,
        p_tail0 + Vector((.12, -.05, -.14)),
        p_tail0 + Vector((.16, -.10, -.32)),
        p_tail0 + Vector((.10, -.08, -.50)),
        p_tail0 + Vector((.06, -.04, -.66)),
    ]
    build_interlocking_chain(en_tail, tail_pts, link_len=.095, link_w=.048, rod_r=.0105, sc=1.0)
    waves(en_tail, 'idle_loop', 'rx', 5.0)
    waves(en_tail, 'move_loop', 'rx', 14.0, cycles=2)
    # Whips straight forward when Gilgamesh casts Enkidu Chains ('skill_1')!
    en_tail.motion('skill_1', 'rx', [(0.00, 0.0), (.18, -76.0), (.78, -82.0), (1.00, 0.0)])

    m.part('EnkiduChainOrigin', arm_l, tuple(p_wrs_l + Vector((.06, -.18, -.06))))

    # --- King of Heroes Combat, Enkidu Chains, Gate of Babylon & Transform Animations ---
    waves(arm_r, 'idle_loop', 'rx', 1.6)
    waves(hal_piv, 'idle_loop', 'rx', -1.6)
    waves(arm_l, 'idle_loop', 'rx', -1.8)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 8), (.50, 0), (.75, -8), (1, 0)])
    hal_piv.motion('move_loop', 'rx', [(0, 0), (.25, -8), (.50, 0), (.75, 8), (1, 0)])
    hal_sld.motion('move_loop', 'z', [(0, .14), (.50, .16), (1, .14)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -12), (.50, 0), (.75, 12), (1, 0)])

    # BASIC GROUND ATTACK: Savage sweeping Babylonian Halberd crescent cleave across -Y!
    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -60.0), (.52, -32.0), (.82, -12.0), (1.00, 0.0)])
    arm_r.motion('fire_ground', 'rz', [(0.00, 0.0), (.22, -38.0), (.52, 54.0), (.82, 18.0), (1.00, 0.0)])
    hal_piv.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, 42.0), (.52, 114.0), (.82, 42.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.24, -40.0), (.74, -32.0), (1.00, 0.0)])

    # BASIC AIR ATTACK: Commands the orbiting Gate of Babylon skyward with open left hand!
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.18, -112.0), (.78, -108.0), (1.00, 0.0)])
    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -48.0), (.74, -44.0), (1.00, 0.0)])
    hal_piv.motion('fire_air', 'rx', [(0.00, 0.0), (.20, 48.0), (.74, 44.0), (1.00, 0.0)])

    # SKILL 1 — ENKIDU CHAINS (gilgamesh_enkidu_chains):
    # Thrusts chain-wrapped Left Arm DEAD-AHEAD (-86° rx) to unleash binding cyan energy chains!
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.18, -86.0), (.80, -86.0), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rz', [(0.00, 0.0), (.18, -12.0), (.80, -12.0), (1.00, 0.0)])
    arm_r.motion('skill_1', 'rx', [(0.00, 0.0), (.20, 14.0), (.80, 14.0), (1.00, 0.0)])
    hal_piv.motion('skill_1', 'rx', [(0.00, 0.0), (.20, -14.0), (.80, -14.0), (1.00, 0.0)])

    # SKILL 2 — GATE OF BABYLON (gilgamesh_gate_of_babylon):
    # Imperious Babylonian King posture: opens BOTH arms regally outward while 6 hex portals fire!
    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.16, -24.0), (.84, -24.0), (1.00, 0.0)])
    arm_r.motion('skill_2', 'ry', [(0.00, 0.0), (.16,  32.0), (.84,  32.0), (1.00, 0.0)])
    hal_piv.motion('skill_2', 'rx', [(0.00, 0.0), (.16, 24.0), (.84, 24.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.16, -42.0), (.84, -42.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'ry', [(0.00, 0.0), (.16, -34.0), (.84, -34.0), (1.00, 0.0)])

    # FULL TRANSFORM: Compact king crouch ('fold') — Halberd slides cleanly UP +1.04m!
    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -6.0), (.78, -14.0), (1.00, -14.0)])
    hal_piv.motion('fold', 'rx', [(0.00, 0.0), (.22, 6.0), (.78, 14.0), (1.00, 14.0)])
    hal_sld.motion('fold', 'z', [(0.00, 0.0), (.18, .18), (.72, 1.04), (1.00, 1.04)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -16.0), (.78, -48.0), (1.00, -48.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -14.0), (.24, -12.0), (.78, -2.0), (1.00, 0.0)])
    hal_piv.motion('deploy', 'rx', [(0.00, 14.0), (.24, 12.0), (.78, 2.0), (1.00, 0.0)])
    hal_sld.motion('deploy', 'z', [(0.00, 1.04), (.22, .98), (.76, .02), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -48.0), (.24, -42.0), (.78, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Gilgamesh Titan Assembly
# ---------------------------------------------------------------------------

def build_gilgamesh_titan(lod):
    m = Model('GilgameshTitan', 92, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.26))

    build_gilg_legs(m, pelvis)
    build_gilg_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .026)
    waves(pelvis, 'move_loop', 'z', .054, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.18, -.08), (.80, -.08), (1.00, 0.0)])
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.16, .06), (.84, .06), (1.00, 0.0)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.18), (.72, -1.06), (1.00, -1.06)])
    pelvis.motion('deploy', 'z', [(0.00, -1.06), (.22, -1.00), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='gilgamesh',
        build_fn=build_gilgamesh_titan,
        theme=GILG_THEME,
        accent_cfg=GILG_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )