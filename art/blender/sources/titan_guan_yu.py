"""Standalone Historical Titan: 14. Guan Yu (Quan Vũ) — War Saint Glaive Titan (Human Form).
Strictly aligned to '14. GUAN YU (WAR SAINT GLAIVE TITAN)' hero & 3-view turnaround sheet.
Upgraded Green Dragon Crescent Blade ('build_guandao_glaive' — shared with Mounted & HQ!):
  - Authentic Asymmetric Single-Edged Crescent Half-Blade ('nửa lưỡi đao' via beveled 6-point
    'part.solid' profile): narrow root emerging from the roaring dragon's jaws, crisp stepped
    Guandao beard flare, sweeping convex razor cutting edge curving cleanly back into a hooked
    scimitar tip, and 2 deeply sculpted concave dragon-fin scallops carved into the back spine
    (ZERO symmetrical diamond/rhombus distortion!).
  - Layered Deep-Azure Core + Translucent Cyan Plasma Shell + Blazing Cutting Edge Bevel.
  - 3D Crackling Electric Lightning Arcs & Forked Sparks erupting out of the dragon's mouth
    and dancing across both blade faces, dorsal scallops, and the sweeping cutting edge!
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.78m topknot, ~5.48m Guandao tip).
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

# War Saint palette: pearl white, Imperial cobalt blue, antique gold (silver) & cyan plasma
GUAN_THEME = {
    'ink': (.010, .015, .026),
    'dark': (.046, .060, .092),
    'steel': (.20, .26, .35),
    'silver': (.83, .69, .38),   # Rich antique War-Saint bronze-gold for dragon horns & trim
    'bone': (.90, .92, .96),
    'team': (.08, .33, .82),
    'lamp': (.18, .95, 1.0),
}
# 4th material slot: radiant translucent cyan dragon plasma for Guandao Blade & Red Hare Mane/Tail
GUAN_PLASMA = {
    'name': 'BS_GuanYuPlasma',
    'color': (.22, .94, 1.0),
    'metal': .06,
    'rough': .08,
    'alpha': .55,
    'emission': 3.6,
}
REF_IMAGE = 'Gemini_Generated_Image_96f94924ab494827 (3).png'

# Dedicated Titan skill clips matching guanyu_thanh_long_tram & guanyu_vo_thanh_uy_ap
EXTRA_CLIPS = {
    'skill_1': (236, 44),   # Thanh Long Trảm: massive 120° sweeping dragon crescent cleave!
    'skill_2': (288, 44),   # Võ Thánh Uy Áp: overhead lift -> ground-slam shockwave!
}


# ---------------------------------------------------------------------------
# Reusable Eastern Dragon Head, Electrified Single-Edge Guandao & Ribbons
# ---------------------------------------------------------------------------

def ribbon_wave(part, clip, amp_deg, phase_deg, cycles=1, axis='rz'):
    """Apply seamless periodic traveling-wave flutter to a ribbon or tail segment."""
    n = 16
    pts = [(k / n, amp_deg * sin(2.0 * pi * cycles * (k / n) + radians(phase_deg)))
           for k in range(n + 1)]
    part.motion(clip, axis, pts)


def _ribbon_strip(part, mat, pa, pb, w0, w1, up_hint, sc=1.0, ov=.014):
    """Build one strictly right-handed flowing ribbon strip between pa and pb."""
    v = pb - pa
    l = v.length
    e_seg = v.normalized()
    uh = Vector(up_hint)
    e_up = uh - uh.dot(e_seg) * e_seg
    if e_up.length < 1e-4:
        e_up = Vector((0.0, 0.0, 1.0)).cross(e_seg)
    e_up = e_up.normalized()
    e_n = e_up.cross(e_seg).normalized()
    oriented_prism(
        part, mat, (pa + pb) * .5, e_n, e_up, e_seg,
        [(-l * .50 - ov * sc, .016 * sc, w0), (l * .50 + ov * sc, .012 * sc, w1)],
        chamfer_ratio=.10,
    )


def build_dragon_head(part, origin, forward_dir, up_dir=(0.0, 0.0, 1.0),
                      sc=1.0, mat_main=BONE, mat_horn=SILVER, open_jaw=True):
    """Build a fierce sculpted Eastern Mechanical Dragon Head oriented along (forward_dir, up_dir).
    Shared across Guan Yu's twin pauldrons, Guandao collar, belt buckle, Red Hare chest & HQ flanks!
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

    # 1. Sculpted Dragon Cranium & Stepped Upper Snout tapering to flared nostrils
    oriented_prism(part, mat_main, pt(0, .06, .02), e_s, e_u, e_f,
                   [(-.18 * sc, .32 * sc, .24 * sc), (.16 * sc, .28 * sc, .22 * sc)],
                   chamfer_ratio=.20)
    oriented_prism(part, mat_main, pt(0, .05, .28), e_s, e_u, e_f,
                   [(-.14 * sc, .24 * sc, .16 * sc), (.18 * sc, .17 * sc, .13 * sc)],
                   chamfer_ratio=.18)
    oriented_prism(part, mat_main, pt(0, .14, .42), e_s, e_u, e_f,
                   [(-.06 * sc, .14 * sc, .08 * sc), (.07 * sc, .10 * sc, .12 * sc)],
                   chamfer_ratio=.16, level=1)

    # 2. Recessed Dark Roaring Mouth Interior, Lower Jaw & Razor Metallic Fangs
    if open_jaw:
        oriented_prism(part, INK, pt(0, -.04, .22), e_s, e_u, e_f,
                       [(-.14 * sc, .18 * sc, .12 * sc), (.14 * sc, .14 * sc, .10 * sc)],
                       chamfer_ratio=.14)
        j0, j1 = pt(0, -.12, .06), pt(0, -.20, .38)
        vj = j1 - j0
        ej3 = vj.normalized()
        ej2 = ej3.cross(e_s).normalized()
        oriented_prism(part, mat_main, (j0 + j1) * .5, e_s, ej2, ej3,
                       [(-vj.length * .50, .20 * sc, .09 * sc), (vj.length * .50, .13 * sc, .07 * sc)],
                       chamfer_ratio=.16)
        for s in (-1, 1):
            part.rod(SILVER, tuple(pt(s * .075, -.01, .36)), tuple(pt(s * .072, -.12, .38)),
                     .020 * sc, 5, .005 * sc, level=1)
            part.rod(SILVER, tuple(pt(s * .065, -.14, .32)), tuple(pt(s * .062, -.05, .34)),
                     .016 * sc, 5, .005 * sc, level=1)

    # 3. Fierce Glowing Cyan Eyes, Swept Brow Ridges, Branching Golden Antlers & Mane Fins
    for s in (-1, 1):
        part.rod(mat_main, tuple(pt(s * .06, .14, .18)), tuple(pt(s * .16, .18, .02)),
                 .048 * sc, 6, .034 * sc, level=1)
        orb(part, LAMP, tuple(pt(s * .135, .10, .14)), .042 * sc, 8)
        h0 = pt(s * .10, .16, -.02)
        h1 = pt(s * .17, .34, -.20)
        h2 = pt(s * .22, .50, -.36)
        h_br = pt(s * .16, .48, -.16)
        part.rod(mat_horn, tuple(h0), tuple(h1), .038 * sc, 6, .026 * sc)
        part.rod(mat_horn, tuple(h1), tuple(h2), .026 * sc, 6, .008 * sc)
        part.rod(mat_horn, tuple(h1), tuple(h_br), .022 * sc, 5, .007 * sc, level=1)
        part.rod(mat_main, tuple(pt(s * .16, .04, .02)), tuple(pt(s * .26, .08, -.26)),
                 .052 * sc, 6, .012 * sc, level=1)
        part.rod(mat_main, tuple(pt(s * .15, -.06, .04)), tuple(pt(s * .24, -.12, -.22)),
                 .044 * sc, 6, .010 * sc, level=1)
        part.rod(mat_horn, tuple(pt(s * .10, .00, .36)), tuple(pt(s * .22, -.04, .22)),
                 .014 * sc, 5, .006 * sc, level=0)


def build_guandao_glaive(part, p_grip, e_gl, edge_hint=(-1.0, 0.0, 0.0),
                         l_below=2.42, l_above=2.98, sc=1.0):
    """Build Guan Yu's Electrified Single-Edged Green Dragon Crescent Blade (Thanh Long Đao).
    Uses a continuous 11-station beveled asymmetric 6-point mesh ('part.solid') for a true
    curved single-edged half-blade silhouette with 2 sculpted dorsal scallops, stepped beard
    flare, layered azure/cyan plasma core, and crackling 3D cyan lightning arcs around the blade!
    Returns (p_tip, p_blade_mid).
    """
    e3 = e_gl.normalized()
    raw_ed = Vector(edge_hint)
    e_edge = (raw_ed - raw_ed.dot(e3) * e3).normalized()  # Convex cutting edge side (+e_edge)
    e_flat = e_edge.cross(e3).normalized()                # Strictly right-handed: e_flat × e_edge == +e3!

    p_butt = p_grip - e3 * (l_below * sc)
    p_drg  = p_grip + e3 * ((l_above - 1.62) * sc)  # Roaring dragon collar base
    p_b0   = p_drg  + e3 * (.18 * sc)               # Blade erupts directly out of dragon jaws!

    # 1. Long Reinforced Glaive Shaft, Gold Collars & Crystal Pommel Spike
    part.rod(DARK, tuple(p_butt + e3 * (.22 * sc)), tuple(p_drg + e3 * (.06 * sc)),
             .046 * sc, 10, .052 * sc)
    for s_g in (-.96, -.20, .20, .86):
        pg = p_grip + e3 * (s_g * sc)
        part.rod(SILVER, tuple(pg - e3 * (.048 * sc)), tuple(pg + e3 * (.048 * sc)),
                 .062 * sc, 10, .062 * sc, level=1)
    part.rod(SILVER, tuple(p_butt + e3 * (.18 * sc)), tuple(p_butt + e3 * (.28 * sc)),
             .078 * sc, 8, .060 * sc)
    part.rod(ACCENT, tuple(p_butt), tuple(p_butt + e3 * (.20 * sc)), .012 * sc, 8, .064 * sc)
    part.rod(LAMP, tuple(p_butt + e3 * (.04 * sc)), tuple(p_butt + e3 * (.18 * sc)),
             .016 * sc, 6, .036 * sc, level=0)

    # 2. ICONIC ROARING EASTERN DRAGON HEAD SWALLOWING THE BLADE ROOT
    part.rod(SILVER, tuple(p_drg - e3 * (.14 * sc)), tuple(p_drg + e3 * (.04 * sc)),
             .088 * sc, 10, .105 * sc)
    build_dragon_head(part, p_drg + e3 * (.10 * sc), forward_dir=e3, up_dir=-e_edge,
                      sc=.94 * sc, mat_main=BONE, mat_horn=SILVER, open_jaw=True)
    # Blazing cyan dragon-breath plasma core inside the open jaws
    orb(part, LAMP, tuple(p_b0 + e3 * (.05 * sc)), .092 * sc, 8)

    # 3. ASYMMETRIC SINGLE-EDGED CRESCENT HALF-BLADE ('Nửa Lưỡi Đao', ZERO diamond distortion!)
    # Format: (s_along_e3, back_spine_b_sp [-e_edge], cut_edge_b_ct [+e_edge], half_thick_spine, half_thick_ridge)
    #   * Back spine (-e_edge): 2 razor dragon-fin peaks & concave scallops curving back to tip.
    #   * Cutting edge (+e_edge): straight lower root -> crisp stepped Guandao beard -> wide
    #     sweeping convex crescent belly curving back into a lethal hooked scimitar tip!
    gd_prof = [
        (0.00, -.040,  .090, .022, .026),  # Inside roaring dragon jaws
        (0.24, -.048,  .102, .021, .025),  # Sleek narrow lower blade
        (0.42, -.068,  .112, .021, .025),  # Just before stepped beard flare
        (0.47, -.088,  .228, .021, .026),  # Crisp Guandao beard step!
        (0.56, -.162,  .262, .020, .026),  # Dorsal Dragon-Fin Peak 1 + wide belly
        (0.70, -.086,  .284, .019, .025),  # Concave Scallop 1 + maximum crescent sweep
        (0.84, -.104,  .272, .018, .024),  # Deep Scallop 1 rise
        (0.94, -.200,  .232, .017, .023),  # Dorsal Dragon-Fin Peak 2!
        (1.10, -.156,  .138, .015, .020),  # Concave Scallop 2 curving backward
        (1.28, -.218, -.036, .011, .015),  # Sweeping curved scimitar taper
        (1.44, -.342, -.316, .004, .005),  # Needle-sharp curved single-edge tip!
    ]

    def _pt(s_v, b_v, f_v=0.0):
        return p_b0 + e3 * (s_v * sc) + e_edge * (b_v * sc) + e_flat * (f_v * sc)

    def _blade_ring(s_v, b_sp, b_ct, t_sp, t_rg, t_ct=.004):
        """Strictly CCW 6-vertex beveled single-edged blade cross-section in (e_flat, e_edge)."""
        b_rg = b_sp + .58 * (b_ct - b_sp)
        pts_2d = [
            (-t_sp, b_sp),   # Back-left spine
            ( t_sp, b_sp),   # Back-right spine
            ( t_rg, b_rg),   # Right bevel ridge
            ( t_ct, b_ct),   # Right razor edge
            (-t_ct, b_ct),   # Left razor edge
            (-t_rg, b_rg),   # Left bevel ridge
        ]
        return [tuple(_pt(s_v, b_v, a_v)) for a_v, b_v in pts_2d]

    # A) Outer Translucent Cyan Plasma Crescent Blade Shell (ACCENT)
    outer_rings = [
        _blade_ring(s_v, b_sp, b_ct, t_sp, t_rg, .004 if s_v < 1.35 else .002)
        for s_v, b_sp, b_ct, t_sp, t_rg in gd_prof
    ]
    part.solid(outer_rings, ACCENT)

    # B) Inner Deep Azure-Blue Metallic Energy Core visible through the translucent cyan plasma!
    if part.lod <= 1:
        core_rings = [
            _blade_ring(
                s_v,
                b_sp + .012,
                b_sp + .58 * (b_ct - b_sp),
                t_sp * .64,
                t_rg * .66,
                .003,
            )
            for s_v, b_sp, b_ct, t_sp, t_rg in gd_prof[:-1]
        ]
        part.solid(core_rings, TEAM)

    # C) Blazing Cyan Razor Cutting Edge Contour & Dorsal Scallop Rim Highlights!
    sp_pts = [_pt(s_v, b_sp) for s_v, b_sp, _, _, _ in gd_prof]
    ct_pts = [_pt(s_v, b_ct) for s_v, _, b_ct, _, _ in gd_prof]
    for k in range(len(gd_prof) - 1):
        # Razor glowing cutting edge (+e_edge convex sweep)
        r_c0 = .014 if k >= 3 else .010
        r_c1 = .013 if k < len(gd_prof) - 2 else .004
        part.rod(LAMP, tuple(ct_pts[k]), tuple(ct_pts[k + 1]), r_c0 * sc, 5, r_c1 * sc, level=0)
        # Crisp glowing outline along the 2 sculpted dorsal dragon-fin scallops (-e_edge)
        r_s0 = .010 if k >= 3 else .008
        r_s1 = .009 if k < len(gd_prof) - 2 else .004
        part.rod(LAMP, tuple(sp_pts[k]), tuple(sp_pts[k + 1]), r_s0 * sc, 5, r_s1 * sc, level=1)

    # 4. CRACKLING 3D ELECTRIC LIGHTNING ARCS WRAPPING AROUND THE PLASMA BLADE!
    def _draw_lightning(pts_local, r_base=.012, level=1):
        world_pts = [_pt(s_v, b_v, f_v) for s_v, b_v, f_v in pts_local]
        n_seg = len(world_pts) - 1
        for i in range(n_seg):
            t0 = 1.0 - .55 * (i / max(1, n_seg))
            t1 = 1.0 - .55 * ((i + 1) / max(1, n_seg))
            part.rod(LAMP, tuple(world_pts[i]), tuple(world_pts[i + 1]),
                     r_base * t0 * sc, 5, r_base * t1 * sc, level=level)

    # Bolt 1: Main front-face (+e_flat) dragon lightning erupting from jaws across the wide belly!
    _draw_lightning([
        (.04,  .02,  .032), (.16,  .07,  .055), (.28, -.01,  .042),
        (.42,  .12,  .068), (.54,  .04,  .050), (.68,  .22,  .074),
        (.82,  .10,  .052), (.98,  .20,  .064), (1.14, .03,  .046),
        (1.30, -.12, .034), (1.42, -.31, .010),
    ], r_base=.014, level=1)
    # Forked offshoots from Bolt 1
    _draw_lightning([(.42, .12, .068), (.52, .27, .048), (.62, .32, .020)], r_base=.009, level=0)
    _draw_lightning([(.68, .22, .074), (.76, .34, .038), (.86, .31, .012)], r_base=.009, level=0)

    # Bolt 2: Rear-face (-e_flat) & dorsal dragon-fin scallop lightning jumping across Peaks 1 & 2!
    _draw_lightning([
        (.05, -.02, -.032), (.18, -.07, -.054), (.32,  .04, -.044),
        (.48, -.10, -.068), (.58, -.21, -.045), (.72, -.07, -.062),
        (.86, -.16, -.052), (.96, -.25, -.036), (1.12, -.12, -.054),
        (1.28, -.24, -.028), (1.42, -.33, -.008),
    ], r_base=.013, level=1)
    # Forked offshoots dancing over the dorsal notches
    _draw_lightning([(.58, -.21, -.045), (.66, -.24, .012), (.74, -.16, .038)], r_base=.008, level=0)
    _draw_lightning([(.96, -.25, -.036), (1.06, -.26, .018), (1.16, -.20, .032)], r_base=.008, level=0)

    # Bolt 3: Outer sweeping cutting-edge halo arc leaping in 3D around the curved plasma belly!
    _draw_lightning([
        (.40,  .12,  .025), (.48,  .28, -.042), (.60,  .33,  .045),
        (.76,  .35, -.038), (.92,  .30,  .042), (1.08, .19, -.035),
        (1.24, .02,  .030), (1.38, -.22, -.016),
    ], r_base=.010, level=0)

    tip_pt = _pt(1.44, -.33)
    belly_mid = _pt(.74, .12)
    return tip_pt, belly_mid


def build_guan_yu_head(m, parent, z_base=3.86, y_off=0.0, sc=1.0, extra_ribbon_clips=None):
    """Build Guan Yu's Noble War Saint Helmet, Long Flowing Beard & 2 Fluttering Blue Ribbons."""
    head = m.part('Head', parent, (0.0, y_off, z_base))
    z0 = z_base

    def hp(dx, dy, dz):
        return (dx * sc, y_off + dy * sc, z0 + dz * sc)

    head.rod(DARK, hp(0, .01, -.12), hp(0, .01, .16), .20 * sc, 10, .18 * sc)

    slab(head, INK,  hp(0, -.06, .26), (.36 * sc, .34 * sc, .30 * sc), chamfer=.08 * sc)
    orb(head, BONE,  hp(0,  .03, .40), .245 * sc, 16)
    slab(head, BONE, hp(0,  .21, .20), (.42 * sc, .22 * sc, .28 * sc), rot=(18, 0, 0),
         chamfer=.08 * sc, taper=(1.04, .88))
    slab(head, TEAM, hp(0,  .26, .10), (.36 * sc, .12 * sc, .08 * sc), rot=(18, 0, 0),
         chamfer=.02 * sc, level=1)

    for s in (-1, 1):
        p_e0 = Vector(hp(s * .022, -.236, .268))
        p_e1 = Vector(hp(s * .168, -.186, .316))
        v_e = p_e1 - p_e0
        e_e3 = v_e.normalized()
        e_e1 = Vector((0.0, -1.0, 0.0))
        e_e2 = e_e3.cross(e_e1).normalized()
        if e_e2.z < 0:
            e_e2 = -e_e2
            e_e1 = -e_e1
        oriented_prism(head, LAMP, (p_e0 + p_e1) * .5, e_e1, e_e2, e_e3,
                       [(-v_e.length * .50, .044 * sc, .042 * sc),
                        ( v_e.length * .50, .030 * sc, .012 * sc)], chamfer_ratio=.14)
        slab(head, BONE, hp(s * .145, -.135, .19), (.14 * sc, .22 * sc, .20 * sc),
             rot=(12, -s * 12, -s * 24), chamfer=.04 * sc, taper=(.74, .82))
        slab(head, SILVER, hp(s * .195, -.04, .22), (.07 * sc, .20 * sc, .16 * sc),
             rot=(0, -s * 14, -s * 8), chamfer=.02 * sc, level=1)

    p_d0 = Vector(hp(0, -.252, .33))
    for s in (-1, 1):
        p_d1 = Vector(hp(s * .215, -.145, .41))
        v_d = p_d1 - p_d0
        e_d3 = v_d.normalized()
        e_d1 = Vector((0.0, -1.0, 0.0))
        e_d2 = e_d3.cross(e_d1).normalized()
        if e_d2.z < 0:
            e_d2 = -e_d2
            e_d1 = -e_d1
        oriented_prism(head, SILVER, (p_d0 + p_d1) * .5, e_d1, e_d2, e_d3,
                       [(-v_d.length * .50, .068 * sc, .085 * sc),
                        ( v_d.length * .50, .052 * sc, .062 * sc)], chamfer_ratio=.16)
        head.rod(BONE, hp(s * .14, -.16, .43), hp(s * .26, -.08, .62), .040 * sc, 6, .010 * sc)
    slab(head, SILVER, hp(0, -.252, .41), (.125 * sc, .075 * sc, .185 * sc), rot=(-14, 0, 0),
         chamfer=.03 * sc, taper=(.46, .72))
    orb(head, LAMP, hp(0, -.280, .40), .040 * sc, 10)
    slab(head, BONE,   hp(0, .02, .72), (.18 * sc, .20 * sc, .26 * sc), chamfer=.05 * sc, taper=(.78, .82))
    slab(head, SILVER, hp(0, .02, .62), (.21 * sc, .22 * sc, .08 * sc), chamfer=.025 * sc)
    for s in (-1, 1):
        slab(head, SILVER, hp(s * .10, .00, .78), (.05 * sc, .14 * sc, .20 * sc),
             rot=(0, -s * 16, 0), chamfer=.015 * sc, level=1)

    beard = m.part('GuanBeard', head, hp(0, -.21, .16))
    slab(beard, DARK, hp(0, -.23, .08), (.24 * sc, .14 * sc, .24 * sc), rot=(-10, 0, 0),
         chamfer=.05 * sc, taper=(.78, .82))
    slab(beard, DARK, hp(0, -.29, -.14), (.21 * sc, .11 * sc, .32 * sc), rot=(-16, 0, 0),
         chamfer=.05 * sc, taper=(.56, .76))
    slab(beard, DARK, hp(0, -.36, -.36), (.14 * sc, .08 * sc, .26 * sc), rot=(-20, 0, 0),
         chamfer=.04 * sc, taper=(.28, .66), level=1)
    for s in (-1, 1):
        slab(beard, STEEL, hp(s * .09, -.23, .14), (.12 * sc, .08 * sc, .08 * sc),
             rot=(-8, s * 18, -s * 20), chamfer=.02 * sc, level=1)
    waves(beard, 'idle_loop', 'rx', 2.5)
    waves(beard, 'move_loop', 'rx', 8.0, cycles=2)

    e_z = Vector((0.0, 0.0, 1.0))
    rib_specs = [
        ('A',  .04, .64, .18, .28,  .06),
        ('B', -.04, .60, -.04, .14, -.06),
    ]
    rib_wave_clips = [
        ('idle_loop',   1,  8.0, 14.0, 20.0),
        ('move_loop',   2, 13.0, 21.0, 28.0),
        ('fire_ground', 1, 11.0, 18.0, 25.0),
        ('fire_air',    1, 11.0, 18.0, 25.0),
        ('fold',        1,  7.0, 11.0, 16.0),
        ('deploy',      1, 10.0, 16.0, 22.0),
    ]
    if extra_ribbon_clips:
        rib_wave_clips.extend(extra_ribbon_clips)

    for idx_r, (r_tag, ox, oz, dz1, dz2, lat) in enumerate(rib_specs):
        r0 = Vector(hp(ox, .14, oz))
        r1 = r0 + Vector((lat * sc, .38 * sc, dz1 * .45 * sc))
        r2 = r0 + Vector(((-lat * .6) * sc, .80 * sc, dz2 * .65 * sc))
        r3 = r0 + Vector((lat * sc, 1.24 * sc, (dz2 - .12) * sc))

        s1 = m.part(f'HeadRibbon{r_tag}1', head, tuple(r0))
        _ribbon_strip(s1, TEAM, r0, r1, .11 * sc, .10 * sc, e_z, sc)
        s2 = m.part(f'HeadRibbon{r_tag}2', s1, tuple(r1))
        _ribbon_strip(s2, TEAM, r1, r2, .10 * sc, .085 * sc, e_z, sc)
        s3 = m.part(f'HeadRibbon{r_tag}3', s2, tuple(r2))
        _ribbon_strip(s3, TEAM, r2, r3, .085 * sc, .016 * sc, e_z, sc, ov=.010)

        ph = idx_r * 65.0
        for clip, cyc, a1, a2, a3 in rib_wave_clips:
            ribbon_wave(s1, clip, a1,    0.0 + ph, cycles=cyc, axis='rz')
            ribbon_wave(s2, clip, a2,  -85.0 + ph, cycles=cyc, axis='rz')
            ribbon_wave(s3, clip, a3, -170.0 + ph, cycles=cyc, axis='rz')
            ribbon_wave(s2, clip, a2 * .35, -45.0 + ph, cycles=cyc, axis='rx')
            ribbon_wave(s3, clip, a3 * .45, -130.0 + ph, cycles=cyc, axis='rx')

    waves(head, 'idle_loop', 'rz', 4.5)
    return head


def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for downward arm segments."""
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_guan_yu_pauldron(arm, sh_c, side_s=1, sc=1.0):
    """Build Guan Yu's Iconic Roaring Eastern Dragon-Head Shoulder Pauldron + Gilded Scale Trim."""
    sx, sy, sz = sh_c
    arm.rod(DARK, (sx, sy - .34 * sc, sz - .12 * sc), (sx, sy - .44 * sc, sz - .12 * sc),
            .16 * sc, 12, .145 * sc)
    arm.rod(SILVER, (sx, sy - .38 * sc, sz - .12 * sc), (sx, sy - .46 * sc, sz - .12 * sc),
            .105 * sc, 10, .098 * sc, level=1)
    slab(arm, TEAM, (sx + side_s * .28 * sc, sy, sz - .12 * sc),
         (.56 * sc, .74 * sc, .24 * sc), rot=(0, -side_s * 32, 0), chamfer=.06 * sc)
    slab(arm, BONE, (sx + side_s * .36 * sc, sy, sz - .26 * sc),
         (.52 * sc, .70 * sc, .14 * sc), rot=(0, -side_s * 38, 0), chamfer=.04 * sc)
    slab(arm, SILVER, (sx + side_s * .40 * sc, sy, sz - .32 * sc),
         (.54 * sc, .72 * sc, .042 * sc), rot=(0, -side_s * 38, 0), chamfer=.012 * sc, level=1)

    drg_o = Vector((sx + side_s * .26 * sc, sy - .02 * sc, sz + .14 * sc))
    drg_f = Vector((side_s * .90, -.44, -.04)).normalized()
    build_dragon_head(arm, drg_o, forward_dir=drg_f, up_dir=(0.0, 0.0, 1.0),
                      sc=1.08 * sc, mat_main=BONE, mat_horn=SILVER, open_jaw=True)


def build_guan_yu_arm_segments(arm, p_sh, p_elb, p_wrs, side_s, sc=1.0):
    """Build sleek armored War Saint upper arm, elbow drum & cyan-lit gilded vambrace."""
    orb(arm, DARK, tuple(p_sh), .20 * sc, 10)
    l_ua = (p_elb - p_sh).length
    e_ux, e_ufwd, e_ua, e_uout = build_arm_basis(p_sh, p_elb, side_s)
    arm.rod(DARK, tuple(p_sh), tuple(p_elb), .125 * sc, 10, .115 * sc)
    oriented_prism(arm, BONE, (p_sh + p_elb) * .5 + e_uout * (.02 * sc), e_ux, e_ufwd, e_ua,
                   [(-l_ua * .36, .32 * sc, .34 * sc), (l_ua * .34, .28 * sc, .30 * sc)],
                   chamfer_ratio=.18)

    arm.rod(DARK, (p_elb.x - .16 * sc, p_elb.y, p_elb.z),
            (p_elb.x + .16 * sc, p_elb.y, p_elb.z), .155 * sc, 12, .155 * sc)
    arm.rod(SILVER, (p_elb.x - .19 * sc, p_elb.y, p_elb.z),
            (p_elb.x + .19 * sc, p_elb.y, p_elb.z), .085 * sc, 10, .085 * sc, level=1)

    l_fa = (p_wrs - p_elb).length
    e_fx, e_ffwd, e_fa, e_fout = build_arm_basis(p_elb, p_wrs, side_s)
    arm.rod(DARK, tuple(p_elb), tuple(p_wrs), .115 * sc, 10, .100 * sc)
    p_fa_mid = (p_elb + p_wrs) * .5
    oriented_prism(arm, BONE, p_fa_mid, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .38, .34 * sc, .36 * sc), (l_fa * .38, .28 * sc, .30 * sc)],
                   chamfer_ratio=.18)
    oriented_prism(arm, SILVER, p_fa_mid + e_fout * (.16 * sc), e_fx, e_ffwd, e_fa,
                   [(-l_fa * .30, .08 * sc, .24 * sc), (l_fa * .30, .07 * sc, .20 * sc)],
                   chamfer_ratio=.14, level=1)
    oriented_prism(arm, LAMP, p_fa_mid + e_fout * (.20 * sc), e_fx, e_ffwd, e_fa,
                   [(-l_fa * .20, .032 * sc, .08 * sc), (l_fa * .20, .028 * sc, .07 * sc)],
                   chamfer_ratio=.08, level=0)
    oriented_prism(arm, SILVER, p_wrs - e_fa * (.05 * sc), e_fx, e_ffwd, e_fa,
                   [(-.045 * sc, .30 * sc, .32 * sc), (.045 * sc, .26 * sc, .28 * sc)],
                   chamfer_ratio=.16)
    return e_fx, e_ffwd, e_fa, e_fout


def build_sculpted_fist(part, hx, hy, hz, side_s=-1, sc=1.0):
    """Build a sculpted heavy armored War Saint fist gripping a vertical pole or rein."""
    slab(part, DARK, (hx + side_s * .038 * sc, hy + .016 * sc, hz),
         (.076 * sc, .136 * sc, .156 * sc), chamfer=.026 * sc)
    slab(part, BONE, (hx + side_s * .066 * sc, hy + .018 * sc, hz + .01 * sc),
         (.046 * sc, .122 * sc, .136 * sc), chamfer=.020 * sc)
    for k in range(4):
        fz = hz + (-.054 + k * .036) * sc
        slab(part, DARK, (hx, hy - .056 * sc, fz), (.130 * sc, .046 * sc, .029 * sc), chamfer=.008 * sc)
        slab(part, STEEL, (hx - side_s * .046 * sc, hy - .014 * sc, fz),
             (.040 * sc, .084 * sc, .025 * sc), chamfer=.006 * sc, level=1)
    slab(part, DARK, (hx - side_s * .034 * sc, hy - .036 * sc, hz + .068 * sc),
         (.096 * sc, .056 * sc, .034 * sc), rot=(0, side_s * 16, 0), chamfer=.009 * sc)
    slab(part, BONE, (hx + side_s * .016 * sc, hy - .048 * sc, hz + .072 * sc),
         (.050 * sc, .032 * sc, .028 * sc), rot=(0, side_s * 16, 0), chamfer=.007 * sc, level=1)


def build_guan_yu_torso_core(torso, z_waist=2.46, y_off=0.0, sc=1.0):
    """Build Guan Yu's Armored Chest, Cyan Reactor Core, Golden Dragon Belt & Thruster Backpack."""
    def tp(dx, dy, dz):
        return (dx * sc, y_off + dy * sc, z_waist + dz * sc)

    slab(torso, DARK, tp(0, 0, .28), (.80 * sc, .60 * sc, .56 * sc), chamfer=.09 * sc)
    for k in range(3):
        slab(torso, BONE, tp(0, -.26, .10 + k * .14),
             ((.46 + k * .08) * sc, .18 * sc, .11 * sc), chamfer=.035 * sc, level=1)
    slab(torso, DARK, tp(0, .02, .92), (1.38 * sc, .90 * sc, .86 * sc), chamfer=.16 * sc)
    slab(torso, BONE, tp(0, -.04, .96), (1.52 * sc, .96 * sc, .90 * sc),
         chamfer=.19 * sc, taper=(1.12, .92))
    slab(torso, SILVER, tp(0, -.02, 1.36), (1.28 * sc, .82 * sc, .16 * sc), chamfer=.09 * sc, level=1)
    slab(torso, BONE, tp(0, -.02, 1.42), (.74 * sc, .62 * sc, .16 * sc),
         chamfer=.09 * sc, taper=(.84, .88))
    for s in (-1, 1):
        slab(torso, BONE, tp(s * .46, -.40, 1.00), (.54 * sc, .28 * sc, .50 * sc),
             rot=(-8, -s * 12, -s * 14), chamfer=.08 * sc)
        slab(torso, SILVER, tp(s * .42, -.49, .86), (.42 * sc, .05 * sc, .05 * sc),
             rot=(0, s * 16, -s * 14), level=1)
        slab(torso, LAMP, tp(s * .44, -.49, .78), (.20 * sc, .04 * sc, .035 * sc),
             rot=(0, s * 12, -s * 14), level=0)

    torso.rod(DARK,   tp(0, -.45, .94), tp(0, -.57, .94), .28 * sc, 16, .26 * sc)
    torso.rod(SILVER, tp(0, -.49, .94), tp(0, -.59, .94), .24 * sc, 16, .22 * sc, level=1)
    orb(torso, LAMP,  tp(0, -.58, .94), .19 * sc, 14)

    build_dragon_head(torso, tp(0, -.38, -.08), forward_dir=(0.0, -1.0, -.06),
                      up_dir=(0.0, 0.0, 1.0), sc=.58 * sc, mat_main=SILVER, mat_horn=SILVER, open_jaw=True)

    slab(torso, BONE, tp(0, .62, .94), (1.00 * sc, .50 * sc, .96 * sc),
         chamfer=.12 * sc, taper=(.88, .92))
    slab(torso, SILVER, tp(0, .86, 1.08), (.48 * sc, .09 * sc, .36 * sc), chamfer=.04 * sc, level=1)
    for s in (-1, 1):
        torso.rod(DARK, tp(s * .28, .66, .58), tp(s * .35, .92, .26), .19 * sc, 10, .15 * sc)
        torso.rod(LAMP, tp(s * .34, .90, .30), tp(s * .36, .94, .22), .095 * sc, 8, .075 * sc, level=0)


# ---------------------------------------------------------------------------
# 1. Human-Form Guan Yu Legs, Flowing War-Saint Robes & Lamellar Tassets
# ---------------------------------------------------------------------------

def build_guan_yu_legs(m, pelvis):
    """Build gilded lamellar hip armor, flowing 4-panel War-Saint robes & heroic legs."""
    slab(pelvis, DARK, (0.0, 0.0, 2.26), (.94, .66, .42), chamfer=.10)
    slab(pelvis, BONE, (0.0, -.26, 2.24), (.44, .34, .44), chamfer=.09, taper=(.74, .82))

    apron = m.part('FrontRobe', pelvis, (0.0, -.32, 2.18))
    slab(apron, BONE, (0.0, -.36, 1.54), (.40, .065, 1.18), rot=(-9, 0, 0),
         chamfer=.03, taper=(.72, .86))
    slab(apron, TEAM, (0.0, -.39, 1.00), (.32, .072, .14), rot=(-9, 0, 0), chamfer=.02, level=1)
    for k, (za, wa) in enumerate(((2.04, .42), (1.88, .40), (1.72, .38))):
        slab(apron, BONE, (0.0, -.37 - k * .014, za), (wa, .075, .15), rot=(-9, 0, 0), chamfer=.025, level=1)
        slab(apron, SILVER, (0.0, -.395 - k * .014, za - .055), (wa * .98, .05, .03),
             rot=(-9, 0, 0), chamfer=.01, level=1)
    waves(apron, 'move_loop', 'rx', -10.0, cycles=2)
    apron.motion('fold', 'rx', [(0.00, 0.0), (.72, -26.0), (1.00, -26.0)])
    apron.motion('deploy', 'rx', [(0.00, -26.0), (.72, 0.0), (1.00, 0.0)])

    for s, tag in ((-1, 'L'), (1, 'R')):
        tas = m.part('HipScale' + tag, pelvis, (s * .52, -.02, 2.22))
        slab(tas, BONE, (s * .64, -.02, 1.90), (.15, .66, .64), rot=(0, -s * 22, 0), chamfer=.04)
        slab(tas, TEAM, (s * .72, -.02, 1.62), (.13, .66, .12), rot=(0, -s * 22, 0), chamfer=.025)
        slab(tas, SILVER, (s * .70, -.02, 1.70), (.10, .64, .038), rot=(0, -s * 22, 0), level=1)
        waves(tas, 'move_loop', 'rx', 6.0, cycles=2)

        coat = m.part('WarRobe' + tag, pelvis, (s * .38, .32, 2.16))
        slab(coat, BONE, (s * .58, .48, 1.38), (.74, .072, 1.56),
             rot=(16, -s * 14, -s * 18), chamfer=.035, taper=(1.28, .88))
        slab(coat, TEAM, (s * .66, .58, .66), (.90, .082, .14),
             rot=(16, -s * 14, -s * 18), chamfer=.025, level=1)
        slab(coat, SILVER, (s * .64, .56, .74), (.88, .085, .04),
             rot=(16, -s * 14, -s * 18), chamfer=.01, level=1)
        waves(coat, 'idle_loop', 'rx', 2.4)
        waves(coat, 'move_loop', 'rx', 10.0, cycles=2)
        coat.motion('skill_2', 'rx', [(0.00, 0.0), (.24, 14.0), (.56, 22.0), (1.00, 0.0)])
        coat.motion('fold', 'rx', [(0.00, 0.0), (.72, 24.0), (1.00, 24.0)])
        coat.motion('deploy', 'rx', [(0.00, 24.0), (.72, 0.0), (1.00, 0.0)])

    for s, label, phase in ((-1, 'L', 0.0), (1, 'R', .5)):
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
        slab(knee, BONE, (kx, -.30, 1.26), (.42, .26, .48), chamfer=.08, taper=(.72, .84))
        slab(knee, SILVER, (kx, -.36, 1.10), (.32, .12, .14), chamfer=.03, level=1)

        knee.rod(DARK, (kx, 0.0, 1.20), (fx, .02, .24), .21, 10, .18)
        p_sh = Vector(((kx + fx) * .5, -.01, .72))
        slab(knee, BONE, (p_sh.x + s * .02, -.02, .72), (.50, .58, .90),
             rot=(-2, -s * 4, 0), chamfer=.12, taper=(.82, .86))
        slab(knee, TEAM, (p_sh.x + s * .22, .06, .66), (.15, .36, .48), chamfer=.04, level=1)
        slab(knee, BONE, (fx, -.02, .34), (.56, .58, .22), chamfer=.07, taper=(1.06, 1.06), level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .24))
        f_yaw = -s * 10.0
        slab(foot, BONE, (fx, -.06, .18), (.50, .64, .24), rot=(0, 0, f_yaw), chamfer=.07)
        slab(foot, TEAM, (fx, -.34, .14), (.42, .34, .16), rot=(0, 0, f_yaw), chamfer=.05, taper=(.76, .84))
        slab(foot, DARK, (fx, .20, .10), (.42, .36, .20), rot=(0, 0, f_yaw), chamfer=.04)
        slab(foot, DARK, (fx, -.38, .07), (.46, .34, .14), rot=(0, 0, f_yaw), chamfer=.04, level=1)

        if phase == 0.0:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, -24), (.50, 0), (.75, 22), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 22), (.50, 8), (.75, 34), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, 4), (.50, -4), (.75, -16), (1, -4)])
        else:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, 22), (.50, 0), (.75, -24), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 34), (.50, 8), (.75, 22), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, -16), (.50, -4), (.75, 4), (1, -4)])

        hip.motion('skill_2', 'rx', [(0.00, 0.0), (.24, 6.0), (.48, -20.0), (.80, -18.0), (1.00, 0.0)])
        knee.motion('skill_2', 'rx', [(0.00, 0.0), (.24, -4.0), (.48, 38.0), (.80, 34.0), (1.00, 0.0)])
        foot.motion('skill_2', 'rx', [(0.00, 0.0), (.24, -2.0), (.48, -18.0), (.80, -16.0), (1.00, 0.0)])

        hip.motion('fold', 'rx', [(0.00, 0.0), (.18, -14.0), (.72, -68.0), (1.00, -68.0)])
        knee.motion('fold', 'rx', [(0.00, 0.0), (.18, 26.0), (.72, 118.0), (1.00, 118.0)])
        foot.motion('fold', 'rx', [(0.00, 0.0), (.18, -12.0), (.72, -50.0), (1.00, -50.0)])

        hip.motion('deploy', 'rx', [(0.00, -68.0), (.22, -64.0), (.76, -4.0), (1.00, 0.0)])
        knee.motion('deploy', 'rx', [(0.00, 118.0), (.22, 112.0), (.76, 8.0), (1.00, 0.0)])
        foot.motion('deploy', 'rx', [(0.00, -50.0), (.22, -48.0), (.76, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Human-Form Upper Body: Twin Dragon Pauldrons & Electrified Guandao
# ---------------------------------------------------------------------------

def build_guan_yu_upper_body(m, pelvis):
    """Build Torso, War Saint Helm, Twin Dragon Pauldrons & Electrified Green Dragon Blade."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.46))

    build_guan_yu_torso_core(torso, z_waist=2.46, y_off=0.0, sc=1.0)
    head = build_guan_yu_head(
        m, torso, z_base=3.86, y_off=0.0, sc=1.0,
        extra_ribbon_clips=[
            ('skill_1', 2, 14.0, 22.0, 30.0),
            ('skill_2', 2, 16.0, 25.0, 34.0),
        ],
    )
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])

    sh_r = (-1.00, 0.0, 3.66)
    arm_r = m.part('ArmR', torso, sh_r)
    build_guan_yu_pauldron(arm_r, sh_r, side_s=-1, sc=1.0)

    p_sh_r = Vector((-1.04, 0.0, 3.54))
    p_elb_r = Vector((-1.26, .04, 2.94))
    p_wrs_r = Vector((-1.42, -.38, 2.48))
    build_guan_yu_arm_segments(arm_r, p_sh_r, p_elb_r, p_wrs_r, side_s=-1, sc=1.0)

    gx, gy, gz = p_wrs_r.x, p_wrs_r.y, p_wrs_r.z
    build_sculpted_fist(arm_r, gx, gy, gz, side_s=-1, sc=1.0)

    gl_piv = m.part('GlaivePivot', arm_r, (gx, gy, gz))
    gl_sld = m.part('GlaiveSlide', gl_piv, (gx, gy, gz))
    p_gl_tip, p_gl_mid = build_guandao_glaive(
        gl_sld, Vector((gx, gy, gz)), Vector((0.0, 0.0, 1.0)),
        edge_hint=(-.38, -.92, 0.0), l_below=2.44, l_above=3.00, sc=1.0
    )

    m.part('GlaiveTip', gl_sld, tuple(p_gl_tip))
    m.part('GlaiveArcOrigin', gl_sld, tuple(p_gl_mid))
    m.part('GlaiveButtOrigin', gl_sld, (gx, gy, .08))
    m.part('GroundMuzzle', gl_sld, tuple(p_gl_tip))

    sh_l = (1.00, 0.0, 3.66)
    arm_l = m.part('ArmL', torso, sh_l)
    build_guan_yu_pauldron(arm_l, sh_l, side_s=1, sc=1.0)

    p_sh_l = Vector((1.04, 0.0, 3.54))
    p_elb_l = Vector((1.24, -.04, 2.92))
    p_wrs_l = Vector((1.36, -.24, 2.38))
    build_guan_yu_arm_segments(arm_l, p_sh_l, p_elb_l, p_wrs_l, side_s=1, sc=1.0)
    build_sculpted_fist(arm_l, p_wrs_l.x, p_wrs_l.y, p_wrs_l.z, side_s=1, sc=1.0)

    m.part('AirMuzzle', torso, (0.0, -.80, 4.10))

    waves(arm_r, 'idle_loop', 'rx', 1.5)
    waves(gl_piv, 'idle_loop', 'rx', -1.5)
    waves(arm_l, 'idle_loop', 'rx', -1.8)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 8), (.50, 0), (.75, -8), (1, 0)])
    gl_piv.motion('move_loop', 'rx', [(0, 0), (.25, -8), (.50, 0), (.75, 8), (1, 0)])
    gl_sld.motion('move_loop', 'z', [(0, .16), (.50, .18), (1, .16)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -12), (.50, 0), (.75, 12), (1, 0)])

    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -62.0), (.52, -34.0), (.82, -12.0), (1.00, 0.0)])
    arm_r.motion('fire_ground', 'rz', [(0.00, 0.0), (.22, -40.0), (.52, 56.0), (.82, 18.0), (1.00, 0.0)])
    gl_piv.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, 42.0), (.52, 118.0), (.82, 46.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.24, -44.0), (.74, -32.0), (1.00, 0.0)])

    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -86.0), (.62, -56.0), (1.00, 0.0)])
    gl_piv.motion('fire_air', 'rx', [(0.00, 0.0), (.20, 66.0), (.62, 42.0), (1.00, 0.0)])
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -64.0), (.74, -52.0), (1.00, 0.0)])

    arm_r.motion('skill_1', 'rx', [
        (0.00, 0.0), (.24, -52.0), (.32, -54.0), (.56, -44.0), (.82, -20.0), (1.00, 0.0),
    ])
    arm_r.motion('skill_1', 'rz', [
        (0.00, 0.0), (.24, -60.0), (.32, -62.0), (.56, 72.0), (.82, 42.0), (1.00, 0.0),
    ])
    gl_piv.motion('skill_1', 'rx', [
        (0.00, 0.0), (.24, 68.0), (.32, 74.0), (.56, 124.0), (.82, 64.0), (1.00, 0.0),
    ])
    gl_sld.motion('skill_1', 'z', [(0.00, 0.0), (.24, .28), (.56, .46), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.24, -54.0), (.78, -44.0), (1.00, 0.0)])

    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.24, -36.0), (.48, 8.0), (.80, 8.0), (1.00, 0.0)])
    gl_piv.motion('skill_2', 'rx', [(0.00, 0.0), (.24, 36.0), (.48, -8.0), (.80, -8.0), (1.00, 0.0)])
    gl_sld.motion('skill_2', 'z', [(0.00, 0.0), (.24, .44), (.48, .18), (.80, .18), (1.00, 0.0)])
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.24, -48.0), (.48, -28.0), (.80, -28.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'ry', [(0.00, 0.0), (.24, -18.0), (.48, -36.0), (.80, -34.0), (1.00, 0.0)])

    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -6.0), (.78, -14.0), (1.00, -14.0)])
    gl_piv.motion('fold', 'rx', [(0.00, 0.0), (.22, 6.0), (.78, 14.0), (1.00, 14.0)])
    gl_sld.motion('fold', 'z', [(0.00, 0.0), (.18, .18), (.72, 1.04), (1.00, 1.04)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -16.0), (.78, -48.0), (1.00, -48.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -14.0), (.24, -12.0), (.78, -2.0), (1.00, 0.0)])
    gl_piv.motion('deploy', 'rx', [(0.00, 14.0), (.24, 12.0), (.78, 2.0), (1.00, 0.0)])
    gl_sld.motion('deploy', 'z', [(0.00, 1.04), (.22, .98), (.76, .02), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -48.0), (.24, -42.0), (.78, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Guan Yu (Human Titan) Assembly
# ---------------------------------------------------------------------------

def build_guan_yu_titan(lod):
    m = Model('GuanYuTitan', 87, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.26))

    build_guan_yu_legs(m, pelvis)
    build_guan_yu_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .028)
    waves(pelvis, 'move_loop', 'z', .054, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.24, .06), (.56, -.12), (1.00, 0.0)])
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.24, .06), (.48, -.22), (.80, -.18), (1.00, 0.0)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.18), (.72, -1.06), (1.00, -1.06)])
    pelvis.motion('deploy', 'z', [(0.00, -1.06), (.22, -1.00), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='guan_yu',
        build_fn=build_guan_yu_titan,
        theme=GUAN_THEME,
        accent_cfg=GUAN_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )