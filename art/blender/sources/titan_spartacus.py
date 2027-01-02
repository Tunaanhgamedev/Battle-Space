"""Standalone Legendary Titan: 19. Spartacus — Arena Gladiator Titan.
Strictly aligned to '19. SPARTACUS (ARENA GLADIATOR TITAN)' hero & 3-view turnaround sheet.
Signature Unchained Gladiator Craft, Dual Curved Blades & Shattered Wrist Shackles:
  - Iconic Murmillo Gladiator Helmet ('Head'): domed pearl-white shell with broad protective
    visor brim, recessed dark V-facegrill pierced by 14 glowing cyan eye-grid dots behind a
    vertical steel nose-bar, ear rivet hubs & a sweeping 12-blade royal-blue horsehair crest!
  - Asymmetric Roman Arena Armor:
      * Left Arm (+X): massive 4-tier curved Manica / Galerus gladiator pauldron with tall
        protective neck-shield flange + segmented banded manica bicep & forearm plates!
      * Right Arm (-X): agile low-profile sword-arm shoulder cap for blinding flurry slashes!
      * Chest: sculpted muscular cuirass crossed by a royal-blue & bronze diagonal baldric
        strap around the central glowing cyan reactor core.
  - Dual Curved Serrated Plasma Gladiator Blades ('BladePivotR/L'):
      * Continuous asymmetric single-edged 6-point 'part.solid' falchion/sica-gladius blades
        with 4 crisp dorsal saw-notches, glowing cyan ricasso core, deep azure spine inlay,
        translucent cyan plasma edge & razor sweeping tip!
  - Heavy Iron Wrist Shackles & Realistic Broken 3D Chains on BOTH Wrists ('BrokenChainR/L'):
      * Thick riveted dark-iron manacle cuff encircling each wrist with an outer iron D-ring
        from which hangs a hinged 6-link alternating-90° steel chain ending in a shattered
        open half-link, floating metal shards & crackling 3D cyan electric sparks!
  - Dedicated Skill Clips:
      * 'skill_1' (spartacus_twin_gladius_flurry): Blistering 8-hit alternating twin-blade flurry!
      * 'skill_2' (spartacus_unchained_fury)     : Crosses shackled wrists -> VIOLENTLY RIPS
        arms wide open in a primal unchained roar snapping the broken chains outward!
      * 'fold' / 'deploy'                        : Deep gladiator crouch transform (zero floor clip).
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.88m Murmillo crest apex).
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

# Arena Gladiator palette: alabaster white, arena cobalt blue, Roman bronze-gold & weathered iron
SPARTACUS_THEME = {
    'ink': (.010, .015, .026),
    'dark': (.050, .064, .094),
    'steel': (.24, .29, .37),     # Weathered iron for heavy shackles, broken chains & blade spines
    'silver': (.76, .58, .32),    # Antique Roman gladiator bronze-gold for manica rims & buckles
    'bone': (.89, .91, .95),
    'team': (.09, .34, .82),      # Arena royal cobalt blue
    'lamp': (.18, .96, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for Dual Gladius Blades & Unchained Sparks
SPARTACUS_PLASMA = {
    'name': 'BS_SpartacusPlasma',
    'color': (.20, .95, 1.0),
    'metal': .06,
    'rough': .08,
    'alpha': .54,
    'emission': 3.7,
}
REF_IMAGE = 'Gemini_Generated_Image_5e17eaea4b08422a (4).png'

# Dedicated Titan skill clips matching spartacus_twin_gladius_flurry & spartacus_unchained_fury
EXTRA_CLIPS = {
    'skill_1': (236, 44),   # Blistering 8-hit alternating Twin Gladius Flurry!
    'skill_2': (288, 48),   # Crossed wrists -> explosive Unchained Fury arm-rip roar!
}


# ---------------------------------------------------------------------------
# Reusable Curved Gladiator Blade, Heavy Wrist Shackle & Broken 3D Iron Chain
# ---------------------------------------------------------------------------

def build_gladiator_blade(part, p_grip, e_bl, edge_hint=(0.0, -1.0, 0.0),
                          sc=1.0, with_hand=True):
    """Build ONE fierce curved serrated Roman Gladiator Plasma Blade (Sica-Gladius).
    Uses an asymmetric beveled 6-point single-edged 'part.solid' profile with 4 dorsal saw
    notches, glowing cyan ricasso jewel, steel back spine & translucent cyan plasma edge!
    Shared between Titan Spartacus (dual-wield) and HQ Spartacus (crossed arena monument).
    Returns p_tip world Vector.
    """
    e3 = e_bl.normalized()  # From grip toward razor curved tip
    raw_ed = Vector(edge_hint)
    e_edge = (raw_ed - raw_ed.dot(e3) * e3).normalized()  # Convex sharp cutting edge (+e_edge)
    e_flat = e_edge.cross(e3).normalized()                # Strictly right-handed: e_flat × e_edge == +e3!

    def _pt(s_v, b_v=0.0, f_v=0.0):
        return p_grip + e3 * (s_v * sc) + e_edge * (b_v * sc) + e_flat * (f_v * sc)

    # 1. Sculpted 5-Finger Gladiator Gauntlet locked solidly around the wrapped leather hilt!
    if with_hand:
        oriented_prism(part, DARK, _pt(0.0, 0.0, .016), e_flat, e_edge, e3,
                       [(-.082 * sc, .134 * sc, .146 * sc), (.082 * sc, .134 * sc, .146 * sc)],
                       chamfer_ratio=.22)
        oriented_prism(part, BONE, _pt(0.0, 0.0, .056), e_flat, e_edge, e3,
                       [(-.072 * sc, .056 * sc, .130 * sc), (.072 * sc, .056 * sc, .130 * sc)],
                       chamfer_ratio=.20)
        for k in range(4):
            sf = -.054 + k * .036
            oriented_prism(part, DARK, _pt(sf, 0.0, -.054), e_flat, e_edge, e3,
                           [(-.015 * sc, .046 * sc, .134 * sc), (.015 * sc, .046 * sc, .134 * sc)],
                           chamfer_ratio=.18)
        oriented_prism(part, BONE, _pt(.062, .058, -.016), e_flat, e_edge, e3,
                       [(-.044 * sc, .050 * sc, .046 * sc), (.044 * sc, .042 * sc, .038 * sc)],
                       chamfer_ratio=.18)

    # 2. Ribbed Gladiator Leather-Bronze Grip, Heavy Pommel & Curved Arena Crossguard!
    part.rod(DARK,   tuple(_pt(-.34)), tuple(_pt(.14)), .038 * sc, 8, .040 * sc)
    for k in range(4):
        sr = -.26 + k * .072
        part.rod(SILVER, tuple(_pt(sr - .015)), tuple(_pt(sr + .015)),
                 .045 * sc, 8, .045 * sc, level=1)
    part.rod(STEEL,  tuple(_pt(-.38)), tuple(_pt(-.30)), .064 * sc, 10, .052 * sc)
    orb(part, LAMP,  tuple(_pt(-.39)), .028 * sc, 6, level=0)

    # Heavy Beveled Steel & Bronze Swept Crossguard + Glowing Cyan Core Socket!
    oriented_prism(part, STEEL, _pt(.15), e_flat, e_edge, e3,
                   [(-.044 * sc, .112 * sc, .38 * sc), (.044 * sc, .102 * sc, .34 * sc)],
                   chamfer_ratio=.18)
    oriented_prism(part, SILVER, _pt(.155), e_flat, e_edge, e3,
                   [(-.028 * sc, .120 * sc, .26 * sc), (.028 * sc, .115 * sc, .24 * sc)],
                   chamfer_ratio=.16, level=1)
    orb(part, LAMP, tuple(_pt(.24, -.01, .038)), .036 * sc, 8)
    orb(part, LAMP, tuple(_pt(.24, -.01, -.038)), .036 * sc, 8)

    # 3. ASYMMETRIC CURVED SERRATED SINGLE-EDGED GLADIUS-SICA BLADE (~1.38m blade!)
    # Format: (s_from_grip, back_spine_b_sp [-e_edge], cut_edge_b_ct [+e_edge], t_sp, t_rg)
    gl_prof = [
        (0.18, -.072,  .095, .024, .027),   # Reinforced root out of guard
        (0.42, -.076,  .112, .023, .026),   # Serrated spine zone
        (0.72, -.078,  .138, .022, .026),   # Broad aggressive hacking belly
        (1.00, -.068,  .168, .020, .024),   # Sweeping curved apex belly
        (1.26, -.035,  .152, .016, .020),   # Curved sica sweep toward tip
        (1.44,  .025,  .095, .010, .013),   # Clipped razor false-edge taper
        (1.56,  .062,  .068, .003, .004),   # Wicked lethal curved point!
    ]

    def _blade_ring(s_v, b_sp, b_ct, t_sp, t_rg, t_ct=.004):
        b_rg = b_sp + .54 * (b_ct - b_sp)
        pts_2d = [
            (-t_sp, b_sp), ( t_sp, b_sp), ( t_rg, b_rg),
            ( t_ct, b_ct), (-t_ct, b_ct), (-t_rg, b_rg),
        ]
        return [tuple(_pt(s_v, b_v, a_v)) for a_v, b_v in pts_2d]

    # A) Outer Translucent Cyan Plasma Blade Shell (ACCENT)
    part.solid([
        _blade_ring(s_v, b_sp, b_ct, t_sp, t_rg, .004 if s_v < 1.50 else .002)
        for s_v, b_sp, b_ct, t_sp, t_rg in gl_prof
    ], ACCENT)

    # B) Heavy Forged Steel Back Spine covering rear 52% of the blade (Exact Detail Art!)
    if part.lod <= 1:
        part.solid([
            _blade_ring(s_v, b_sp - .004, b_sp + .52 * (b_ct - b_sp), t_sp * 1.12, t_rg * 1.08, .008)
            for s_v, b_sp, b_ct, t_sp, t_rg in gl_prof[:-1]
        ], STEEL)

    # C) 4 Crisp Serrated Saw-Teeth carved along the lower steel back spine (Detail Breakdown!)
    for k_n in range(4):
        sn = .26 + k_n * .095
        p_n0 = _pt(sn, -.074)
        p_n1 = _pt(sn + .032, -.126)
        p_n2 = _pt(sn + .064, -.076)
        part.rod(DARK,  tuple(p_n0), tuple(p_n1), .022 * sc, 5, .008 * sc, level=1)
        part.rod(STEEL, tuple(p_n1), tuple(p_n2), .010 * sc, 5, .020 * sc, level=1)

    # D) Blazing Continuous Cyan Plasma Razor Cutting Edge & Glowing Energy Fuller!
    ct_pts = [_pt(s_v, b_ct) for s_v, _, b_ct, _, _ in gl_prof]
    for k in range(len(ct_pts) - 1):
        r0 = .013 if k < len(ct_pts) - 2 else .009
        r1 = .012 if k < len(ct_pts) - 2 else .004
        part.rod(LAMP, tuple(ct_pts[k]), tuple(ct_pts[k + 1]), r0 * sc, 5, r1 * sc, level=0)
    # Bright plasma energy channel along the steel-to-plasma seam
    part.rod(LAMP, tuple(_pt(.24, .01)), tuple(_pt(1.22, .05)), .014 * sc, 5, .008 * sc, level=1)

    return _pt(1.56, .065)


def build_broken_iron_chain(part, pts, link_len=.098, link_w=.052, rod_r=.012,
                            sc=1.0, with_sparks=True):
    """Build REALISTIC 3D INTERLOCKING BROKEN IRON SLAVE CHAINS with shattered tip & cyan sparks!
    Every consecutive oval steel link alternates 90° around the chain path so they physically
    interlock; the final link is SHATTERED OPEN with floating metal fragments & crackling arcs!
    Shared between Spartacus's twin wrist shackles & Spartacus HQ's flank shackles!
    """
    step = link_len * .64 * sc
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
    n_prev = Vector((0.0, 1.0, 0.0))

    for idx, (c, t_hat) in enumerate(samples):
        n_cur = n_prev - n_prev.dot(t_hat) * t_hat
        if n_cur.length < 1e-4:
            alt = Vector((1.0, 0.0, 0.0)) if abs(t_hat.x) < .8 else Vector((0.0, 0.0, 1.0))
            n_cur = alt - alt.dot(t_hat) * t_hat
        n_cur = n_cur.normalized()
        b_cur = t_hat.cross(n_cur).normalized()
        n_prev = n_cur
        e_lat = n_cur if (idx % 2 == 0) else b_cur

        is_last = (idx == len(samples) - 1)
        loop = [
            c + t_hat * ( hl * .55) + e_lat * ( hw),
            c + t_hat * ( hl),
            c + t_hat * ( hl * .55) + e_lat * (-hw),
            c + t_hat * (-hl * .55) + e_lat * (-hw),
            c + t_hat * (-hl),
            c + t_hat * (-hl * .55) + e_lat * ( hw),
        ]
        # On the LAST link, omit the bottom-front segments so it looks visibly SNAPPED OPEN!
        edges = list(zip(loop, loop[1:] + loop[:1]))
        if is_last:
            edges = edges[2:5]  # Keeps the upper interlocking U-hook while bottom is shattered!
        for a_p, b_p in edges:
            part.rod(STEEL if idx % 2 == 0 else DARK, tuple(a_p), tuple(b_p), rr, 6, rr)

        # Glowing cyan fracture energy & floating shattered link shards right at the broken end!
        if is_last and with_sparks:
            p_end = c + t_hat * (hl * .95)
            # 2 floating shattered iron shards bursting off the broken link!
            part.rod(STEEL, tuple(p_end + e_lat * (.045 * sc)),
                     tuple(p_end + e_lat * (.085 * sc) + t_hat * (.04 * sc)), rr * .9, 5, rr * .7, level=0)
            part.rod(DARK,  tuple(p_end - e_lat * (.050 * sc) + t_hat * (.03 * sc)),
                     tuple(p_end - e_lat * (.075 * sc) + t_hat * (.08 * sc)), rr * .85, 5, rr * .6, level=0)
            # Crackling 3D electric cyan arcs snapping around the broken chain tip!
            for s_sp in (-1, 1):
                sp0 = c + e_lat * (s_sp * hw)
                sp1 = p_end + e_lat * (s_sp * hw * 2.1) + b_cur * (s_sp * .04 * sc)
                sp2 = p_end + t_hat * (.14 * sc) + e_lat * (s_sp * hw * .7) - b_cur * (s_sp * .03 * sc)
                part.rod(LAMP, tuple(sp0), tuple(sp1), .0085 * sc, 5, .0065 * sc, level=0)
                part.rod(LAMP, tuple(sp1), tuple(sp2), .0065 * sc, 4, .0035 * sc, level=0)
            orb(part, ACCENT, tuple(p_end), .045 * sc, 6, level=0)


def build_wrist_shackle_and_broken_chain(m, arm, p_shk, e_fa, e_fout, e_ffwd, side_s, tag):
    """Build Heavy Riveted Iron Gladiator Wrist Shackle + Hinged Broken 3D Chain ('BrokenChainL/R')."""
    # 1. Heavy Weathered-Iron Slave Shackle Cuff bolted tightly around the wrist!
    p_a = p_shk - e_fa * .068
    p_b = p_shk + e_fa * .068
    arm.rod(DARK,  tuple(p_a), tuple(p_b), .178, 14, .178)
    arm.rod(STEEL, tuple(p_shk - e_fa * .050), tuple(p_shk + e_fa * .050), .186, 14, .186)
    # Lock hinge block & 4 iron perimeter rivets
    p_hinge = p_shk + e_fout * .185
    oriented_prism(arm, DARK, p_hinge, e_fout * side_s, e_ffwd, e_fa,
                   [(-.048, .085, .095), (.048, .085, .095)], chamfer_ratio=.16)
    for k in range(4):
        ang = k * (pi / 2.0) + pi / 4.0
        pr = p_shk + (e_fout * cos(ang) + e_ffwd * sin(ang)) * .190
        orb(arm, SILVER, tuple(pr), .022, 6, level=1)

    # Outer Iron Shackle Staple D-Ring projecting off the cuff
    p_ring = p_shk + e_fout * .245
    arm.rod(STEEL, tuple(p_hinge), tuple(p_ring), .024, 6, .024)

    # 2. Hinged Dangling Broken 3D Iron Chain ('BrokenChainL/R') — swings freely with every slash!
    ch = m.part('BrokenChain' + tag, arm, tuple(p_ring))
    chain_pts = [
        p_ring,
        p_ring + Vector((side_s * .09,  .02, -.11)),
        p_ring + Vector((side_s * .13,  .04, -.26)),
        p_ring + Vector((side_s * .08,  .01, -.42)),
        p_ring + Vector((side_s * .03, -.02, -.54)),
    ]
    build_broken_iron_chain(ch, chain_pts, link_len=.102, link_w=.054, rod_r=.012,
                            sc=1.0, with_sparks=True)

    # Organic chain swing across idle, sprint, flurry & explosive Unchained Fury!
    waves(ch, 'idle_loop', 'rx', 5.0)
    waves(ch, 'move_loop', 'rx', 18.0, cycles=2)
    waves(ch, 'skill_1', 'rx', 34.0, cycles=4)
    ch.motion('skill_2', 'ry', [(0.00, 0.0), (.18, -side_s * 18.0), (.38, side_s * 68.0),
                                (.76, side_s * 54.0), (1.00, 0.0)])
    return ch


def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for downward arm segments."""
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


# ---------------------------------------------------------------------------
# 1. Iconic Murmillo Gladiator Helmet (Perforated Cyan Visor Grid + Blue Crest)
# ---------------------------------------------------------------------------

def build_spartacus_helmet(m, torso):
    """Build Spartacus's Iconic Roman Murmillo Gladiator Helmet with Perforated Cyan Face-Grill."""
    head = m.part('Head', torso, (0.0, 0.0, 3.86))
    head.rod(DARK, (0.0, .01, 3.72), (0.0, .01, 4.02), .20, 10, .18)

    # 1. Smooth Rounded Steel-White Murmillo Helmet Dome + Rear Swept Neck Skirt!
    orb(head, BONE,  (0.0, .03, 4.25), .262, 16)
    slab(head, BONE, (0.0, .20, 4.04), (.46, .26, .30), rot=(20, 0, 0),
         chamfer=.09, taper=(1.06, .88))
    slab(head, DARK, (0.0, .24, 3.96), (.40, .16, .08), rot=(20, 0, 0), chamfer=.02, level=1)

    # Broad Signature Murmillo Curved Visor Brim shading the perforated face-grill (Hero Art!)
    slab(head, BONE,  (0.0, -.16, 4.25), (.56, .38, .082), rot=(-14, 0, 0),
         chamfer=.06, taper=(.86, .88))
    slab(head, STEEL, (0.0, -.18, 4.22), (.54, .36, .042), rot=(-14, 0, 0),
         chamfer=.04, level=1)

    # 2. ICONIC PERFORATED GLOWING CYAN MURMILLO FACE-GRILL VISOR (Detail Middle Right!)
    # Angled dark-steel V-prow faceplate divided by a sharp center vertical steel spine!
    slab(head, INK,   (0.0, -.14, 4.06), (.34, .28, .30), rot=(10, 0, 0),
         chamfer=.06, taper=(.64, .78))
    slab(head, STEEL, (0.0, -.278, 4.06), (.042, .065, .28), rot=(12, 0, 0), chamfer=.012)

    # 14 Glowing Cyan Perforated Visor Holes (7 per cheek in a clean gladiator lattice!)
    dot_coords = [
        (.056, -.260, 4.155), (.112, -.238, 4.155), (.158, -.212, 4.155),
        (.052, -.254, 4.095), (.102, -.232, 4.095),
        (.046, -.246, 4.035), (.088, -.226, 4.035),
    ]
    for s in (-1, 1):
        for dx, dy, dz in dot_coords:
            orb(head, LAMP, (s * dx, dy, dz), .017, 6)
        # Heavy angled white cheek armor flanks framing the perforated visor + ear bolt hubs!
        slab(head, BONE, (s * .19, -.08, 4.05), (.12, .26, .26),
             rot=(10, -s * 14, -s * 20), chamfer=.04, taper=(.74, .82))
        head.rod(DARK,   (s * .218, .02, 4.16), (s * .276, .02, 4.16), .092, 12, .084)
        head.rod(SILVER, (s * .256, .02, 4.16), (s * .290, .02, 4.16), .062, 10, .056, level=1)

    # 3. TALL SWEPT 12-BLADE ROYAL-BLUE GLADIATOR MOHAWK CREST!
    slab(head, BONE,   (0.0, .03, 4.50), (.16, .54, .15), rot=(-8, 0, 0), chamfer=.045, taper=(.78, .86))
    slab(head, SILVER, (0.0, .03, 4.56), (.175, .48, .055), rot=(-8, 0, 0), chamfer=.02, level=1)

    c_cr = Vector((0.0, .04, 4.28))
    for k in range(12):
        frac = k / 11.0
        ang_d = -30.0 + frac * 116.0
        ar = radians(ang_d)
        u_r = Vector((0.0, sin(ar), cos(ar)))
        u_t = Vector((0.0, cos(ar), -sin(ar)))
        r_in = .24
        r_out = .70 - .08 * abs(frac - .34)
        p_mid = c_cr + u_r * ((r_in + r_out) * .5)
        l_rad = r_out - r_in
        oriented_prism(
            head, TEAM, p_mid, Vector((1.0, 0.0, 0.0)), u_t, u_r,
            [(-l_rad * .50, .155, .16 if k == 0 else .18),
             ( l_rad * .50, .118, .14 if k < 10 else .09)],
            chamfer_ratio=.14,
        )

    waves(head, 'idle_loop', 'rz', 4.5)
    head.motion('skill_2', 'rx', [(0.00, 0.0), (.18, 12.0), (.38, -22.0), (.78, -20.0), (1.00, 0.0)])
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Gladiator Pteruges Skirt, Bronze-Trimmed Hip Tassets & Arena Legs
# ---------------------------------------------------------------------------

def build_spartacus_legs(m, pelvis):
    """Build Spartacus's Roman arena pteruges skirt, layered hip armor & athletic gladiator legs."""
    slab(pelvis, DARK,   (0.0, 0.0, 2.26), (.94, .66, .42), chamfer=.10)
    slab(pelvis, BONE,   (0.0, -.26, 2.24), (.46, .34, .44), chamfer=.09, taper=(.74, .82))
    # Heavy bronze-trimmed leather & steel gladiator belt + hexagonal buckle
    slab(pelvis, SILVER, (0.0, -.32, 2.38), (.88, .22, .13), chamfer=.04)
    slab(pelvis, BONE,   (0.0, -.39, 2.32), (.34, .14, .26), chamfer=.06, taper=(.78, .84))

    # 3 Hanging Royal-Blue & Bronze Roman Gladiator Pteruges Strips ('FrontPteruges')!
    pt_f = m.part('FrontPteruges', pelvis, (0.0, -.34, 2.18))
    for dx_p, l_p in ((-.19, .62), (0.0, .74), (.19, .62)):
        slab(pt_f, TEAM,   (dx_p, -.36, 2.14 - l_p * .5), (.15, .062, l_p),
             rot=(-9, 0, 0), chamfer=.024, taper=(.84, .88))
        slab(pt_f, SILVER, (dx_p, -.385, 2.14 - l_p * .92), (.14, .045, .065),
             rot=(-9, 0, 0), chamfer=.012, level=1)
    waves(pt_f, 'move_loop', 'rx', -10.0, cycles=2)
    pt_f.motion('fold', 'rx', [(0.00, 0.0), (.72, -26.0), (1.00, -26.0)])
    pt_f.motion('deploy', 'rx', [(0.00, -26.0), (.72, 0.0), (1.00, 0.0)])

    tab_b = m.part('BackTabard', pelvis, (0.0, .34, 2.16))
    slab(tab_b, TEAM,   (0.0, .42, 1.76), (.64, .09, .82), rot=(12, 0, 0),
         chamfer=.04, taper=(1.10, .88))
    slab(tab_b, SILVER, (0.0, .46, 1.38), (.68, .095, .07), rot=(12, 0, 0), chamfer=.02, level=1)
    waves(tab_b, 'move_loop', 'rx', 8.0, cycles=2)

    # 3-Tier Layered Royal-Blue & Bronze Gladiator Hip Tassets
    for s in (-1, 1):
        for k_t, (zt, ox, td) in enumerate(((2.16, .58, .66), (1.96, .66, .68), (1.78, .72, .64))):
            slab(pelvis, TEAM,   (s * ox, -.02, zt), (.15, td, .18), rot=(0, -s * 24, 0), chamfer=.035)
            slab(pelvis, SILVER, (s * (ox + .04), -.02, zt - .065), (.10, td * .98, .036),
                 rot=(0, -s * 24, 0), chamfer=.01, level=1)

    # Powerful Athletic Arena Gladiator Legs (planted flush at z = 0.00m!)
    for s, label, phase in ((-1, 'R', 0.0), (1, 'L', .5)):
        hx, kx, fx = s * .50, s * .58, s * .66

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.16))
        hip.rod(DARK, (hx, 0.0, 2.16), (kx, -.04, 1.24), .22, 10, .20)
        p_th = Vector(((hx + kx) * .5, -.02, 1.70))
        slab(hip, BONE, (p_th.x + s * .02, -.04, 1.72), (.52, .60, .90),
             rot=(2, -s * 5, 0), chamfer=.13, taper=(.84, .88))
        slab(hip, STEEL, (p_th.x + s * .24, -.02, 1.70), (.12, .36, .50),
             rot=(2, -s * 5, 0), chamfer=.03, level=1)

        knee = m.part('Knee' + label, hip, (kx, -.04, 1.24))
        knee.rod(DARK, (kx - .22, -.02, 1.24), (kx + .22, -.02, 1.24), .21, 10, .21)
        slab(knee, BONE,   (kx, -.30, 1.26), (.42, .26, .48), chamfer=.08, taper=(.72, .84))
        slab(knee, SILVER, (kx, -.36, 1.10), (.32, .12, .14), chamfer=.03, level=1)

        knee.rod(DARK, (kx, 0.0, 1.20), (fx, .02, .24), .21, 10, .18)
        p_sh = Vector(((kx + fx) * .5, -.01, .72))
        slab(knee, BONE,   (p_sh.x + s * .02, -.02, .72), (.50, .58, .90),
             rot=(-2, -s * 4, 0), chamfer=.12, taper=(.82, .86))
        slab(knee, SILVER, (p_sh.x, -.28, .86), (.22, .08, .28), chamfer=.03, level=1)
        slab(knee, BONE,   (fx, -.02, .34), (.56, .58, .22), chamfer=.07, taper=(1.06, 1.06), level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .24))
        f_yaw = -s * 10.0
        slab(foot, BONE,  (fx, -.06, .18), (.50, .64, .24), rot=(0, 0, f_yaw), chamfer=.07)
        slab(foot, STEEL, (fx, -.34, .14), (.42, .34, .16), rot=(0, 0, f_yaw), chamfer=.05, taper=(.76, .84))
        slab(foot, DARK,  (fx, .20, .10),  (.42, .36, .20), rot=(0, 0, f_yaw), chamfer=.04)
        slab(foot, DARK,  (fx, -.38, .07), (.46, .34, .14), rot=(0, 0, f_yaw), chamfer=.04, level=1)

        if phase == 0.0:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, -26), (.50, 0), (.75, 24), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 24), (.50, 8), (.75, 36), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, 4), (.50, -4), (.75, -16), (1, -4)])
        else:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, 24), (.50, 0), (.75, -26), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 36), (.50, 8), (.75, 24), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, -16), (.50, -4), (.75, 4), (1, -4)])

        # SKILL 2 (Unchained Fury): Deep crouch coil (t=0.18) -> explosive rising power stance!
        hip.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -22.0), (.38, -10.0), (.78, -10.0), (1.00, 0.0)])
        knee.motion('skill_2', 'rx', [(0.00, 0.0), (.18, 42.0), (.38, 18.0), (.78, 18.0), (1.00, 0.0)])
        foot.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -20.0), (.38, -8.0), (.78, -8.0), (1.00, 0.0)])

        hip.motion('fold', 'rx', [(0.00, 0.0), (.18, -14.0), (.72, -68.0), (1.00, -68.0)])
        knee.motion('fold', 'rx', [(0.00, 0.0), (.18, 26.0), (.72, 118.0), (1.00, 118.0)])
        foot.motion('fold', 'rx', [(0.00, 0.0), (.18, -12.0), (.72, -50.0), (1.00, -50.0)])

        hip.motion('deploy', 'rx', [(0.00, -68.0), (.22, -64.0), (.76, -4.0), (1.00, 0.0)])
        knee.motion('deploy', 'rx', [(0.00, 118.0), (.22, 112.0), (.76, 8.0), (1.00, 0.0)])
        foot.motion('deploy', 'rx', [(0.00, -50.0), (.22, -48.0), (.76, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 3. Upper Body: Asymmetric Gladiator Armor, Dual Blades & Broken Wrist Chains
# ---------------------------------------------------------------------------

def build_spartacus_upper_body(m, pelvis):
    """Build Torso, Diagonal Baldric, Asymmetric Arms, Dual Blades & Broken Wrist Shackles."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.46))

    # 1. MUSCULAR GLADIATOR CUIRASS, DIAGONAL BALDRIC STRAP & THRUSTER BACKPACK!
    slab(torso, DARK, (0.0, 0.0, 2.74), (.82, .60, .58), chamfer=.09)
    for k in range(3):
        slab(torso, BONE, (0.0, -.28, 2.56 + k * .14), (.48 + k * .08, .18, .11),
             chamfer=.035, level=1)
    slab(torso, DARK, (0.0, .02, 3.38), (1.40, .92, .88), chamfer=.17)
    slab(torso, BONE, (0.0, -.04, 3.42), (1.54, .98, .92), chamfer=.20, taper=(1.12, .92))
    slab(torso, BONE, (0.0, -.02, 3.90), (.74, .62, .16), chamfer=.09, taper=(.84, .88))
    for s in (-1, 1):
        slab(torso, BONE, (s * .48, -.42, 3.46), (.56, .28, .50),
             rot=(-8, -s * 12, -s * 14), chamfer=.09)
        torso.rod(DARK, (s * .56, 0.0, 3.58), (s * 1.00, 0.0, 3.58), .19, 12, .17)

    # Signature Diagonal Royal-Blue & Bronze Gladiator Baldric Sash (Left Shoulder -> Right Ribs!)
    p_s0 = Vector((.64, -.44, 3.74))
    p_s1 = Vector((-.60, -.48, 3.00))
    v_bs = p_s1 - p_s0
    eb3 = v_bs.normalized()
    eb1 = Vector((0.0, -1.0, 0.0))
    eb2 = eb3.cross(eb1).normalized()
    oriented_prism(torso, TEAM, (p_s0 + p_s1) * .5, eb1, eb2, eb3,
                   [(-v_bs.length * .50, .085, .175), (v_bs.length * .50, .085, .175)],
                   chamfer_ratio=.14)
    oriented_prism(torso, SILVER, p_s0.lerp(p_s1, .20), eb1, eb2, eb3,
                   [(-.04, .105, .20), (.04, .105, .20)], chamfer_ratio=.12, level=1)
    # Right shoulder harness strap & bronze buckle
    slab(torso, SILVER, (-.56, -.44, 3.72), (.18, .12, .38), rot=(-12, 12, 0), chamfer=.03, level=1)

    # Glowing Cyan Arena Reactor Core centered on chest
    torso.rod(DARK,   (0.0, -.45, 3.42), (0.0, -.58, 3.42), .28, 16, .26)
    torso.rod(STEEL,  (0.0, -.49, 3.42), (0.0, -.60, 3.42), .24, 16, .22, level=1)
    orb(torso, LAMP,  (0.0, -.59, 3.42), .19, 14)

    # Rear Armored Backpack & Twin Boost Thrusters (Back View!)
    slab(torso, BONE,   (0.0, .64, 3.40), (1.02, .50, .96), chamfer=.13, taper=(.88, .92))
    slab(torso, SILVER, (0.0, .88, 3.54), (.50, .09, .36), chamfer=.04, level=1)
    for s in (-1, 1):
        torso.rod(DARK, (s * .30, .68, 3.04), (s * .36, .94, 2.70), .195, 12, .16)
        torso.rod(LAMP, (s * .35, .92, 2.74), (s * .37, .96, 2.66), .095, 8, .078, level=0)

    # 2. ICONIC PERFORATED MURMILLO GLADIATOR HELMET
    build_spartacus_helmet(m, torso)

    # 3. RIGHT ARM (-X = Agile Sword Arm) + SHACKLE + BROKEN CHAIN + RIGHT GLADIUS BLADE!
    sh_r = (-.98, 0.0, 3.60)
    arm_r = m.part('ArmR', torso, sh_r)
    orb(arm_r, DARK, sh_r, .21, 12)
    # Sleek, agile unencumbered gladiator right shoulder cap (Hero Art!)
    orb(arm_r, BONE,   (-1.12, 0.0, 3.66), .30, 14)
    slab(arm_r, BONE,  (-1.18, 0.0, 3.66), (.42, .58, .30), rot=(0, 22, 0), chamfer=.11)
    slab(arm_r, STEEL, (-1.22, 0.0, 3.54), (.38, .56, .08), rot=(0, 26, 0), chamfer=.03, level=1)

    p_sh_r  = Vector((-1.02, 0.0, 3.52))
    p_elb_r = Vector((-1.26, -.08, 2.94))
    p_wrs_r = Vector((-1.48, -.42, 2.50))
    l_ua_r = (p_elb_r - p_sh_r).length
    e_ux, e_uf, e_ul, e_uo = build_arm_basis(p_sh_r, p_elb_r, side_s=-1)
    arm_r.rod(DARK, tuple(p_sh_r), tuple(p_elb_r), .13, 10, .12)
    oriented_prism(arm_r, BONE, (p_sh_r + p_elb_r) * .5 + e_uo * .02, e_ux, e_uf, e_ul,
                   [(-l_ua_r * .36, .34, .36), (l_ua_r * .34, .30, .32)], chamfer_ratio=.18)
    arm_r.rod(DARK, (p_elb_r.x - .17, p_elb_r.y, p_elb_r.z),
              (p_elb_r.x + .17, p_elb_r.y, p_elb_r.z), .165, 12, .165)

    l_fa_r = (p_wrs_r - p_elb_r).length
    e_fx_r, e_ff_r, e_fl_r, e_fo_r = build_arm_basis(p_elb_r, p_wrs_r, side_s=-1)
    arm_r.rod(DARK, tuple(p_elb_r), tuple(p_wrs_r), .12, 10, .108)
    oriented_prism(arm_r, BONE, (p_elb_r + p_wrs_r) * .5, e_fx_r, e_ff_r, e_fl_r,
                   [(-l_fa_r * .36, .34, .36), (l_fa_r * .36, .28, .30)], chamfer_ratio=.18)

    # Heavy Iron Wrist Shackle & Realistic Broken 3D Iron Chain on Right Wrist!
    build_wrist_shackle_and_broken_chain(
        m, arm_r, p_wrs_r - e_fl_r * .07, e_fl_r, e_fo_r, e_ff_r, side_s=-1, tag='R'
    )

    # RIGHT CURVED GLADIUS PLASMA BLADE ('BladePivotR') poised fiercely forward-outward!
    bl_r = m.part('BladePivotR', arm_r, tuple(p_wrs_r))
    e_br = Vector((-.48, -.82, -.30)).normalized()
    p_tip_r = build_gladiator_blade(bl_r, p_wrs_r, e_br, edge_hint=(-.25, -.42, -.87),
                                    sc=1.0, with_hand=True)
    m.part('RightBladeTip', bl_r, tuple(p_tip_r))
    m.part('GroundMuzzle', bl_r, tuple(p_tip_r))

    # 4. LEFT ARM (+X = Heavy Armored Manica Arm) + 4-TIER GALERUS PAULDRON + SHACKLE + LEFT BLADE!
    sh_l = (.98, 0.0, 3.60)
    arm_l = m.part('ArmL', torso, sh_l)
    orb(arm_l, DARK, sh_l, .22, 12)
    # ICONIC 4-TIER HEAVY ROMAN MANICA / GALERUS GLADIATOR PAULDRON (Hero & Side Views!)
    # High curved royal-blue & bronze Galerus neck-guard shield flange!
    slab(arm_l, TEAM,   (1.00, 0.0, 3.92), (.20, .86, .42), rot=(0, -14, 0), chamfer=.08, taper=(.84, .88))
    slab(arm_l, SILVER, (1.03, 0.0, 3.98), (.22, .88, .08), rot=(0, -14, 0), chamfer=.03, level=1)
    # Front circular bronze shoulder hub boss
    arm_l.rod(DARK,   (.98, -.38, 3.58), (.98, -.48, 3.58), .185, 12, .170)
    arm_l.rod(SILVER, (.98, -.42, 3.58), (.98, -.50, 3.58), .145, 12, .135, level=1)
    # 4 overlapping curved white-blue-bronze gladiator shoulder armor tiers!
    for ox, oz, tw, td, th, ty, mat_m in (
        (1.14, 3.84, .64, .84, .18, -22, TEAM),
        (1.28, 3.68, .66, .86, .17, -30, BONE),
        (1.38, 3.50, .64, .84, .16, -38, TEAM),
        (1.44, 3.32, .58, .78, .14, -46, BONE),
    ):
        slab(arm_l, mat_m,  (ox, 0.0, oz), (tw, td, th), rot=(0, ty, 0), chamfer=.06)
        slab(arm_l, SILVER, (ox + .05, 0.0, oz - .048), (tw * .96, td * .98, .040),
             rot=(0, ty, 0), chamfer=.012, level=1)

    p_sh_l  = Vector((1.02, 0.0, 3.52))
    p_elb_l = Vector((1.26, -.08, 2.94))
    p_wrs_l = Vector((1.46, -.40, 2.48))
    l_ua_l = (p_elb_l - p_sh_l).length
    e_ux, e_uf, e_ul, e_uo = build_arm_basis(p_sh_l, p_elb_l, side_s=1)
    arm_l.rod(DARK, tuple(p_sh_l), tuple(p_elb_l), .13, 10, .12)
    # Segmented Roman Manica bicep bands
    for k_b in range(3):
        p_seg = p_sh_l.lerp(p_elb_l, .26 + k_b * .24)
        oriented_prism(arm_l, BONE if k_b % 2 == 0 else TEAM, p_seg, e_ux, e_uf, e_ul,
                       [(-.07, .38, .40), (.07, .35, .37)], chamfer_ratio=.18)
        oriented_prism(arm_l, SILVER, p_seg + e_ul * .06, e_ux, e_uf, e_ul,
                       [(-.018, .39, .41), (.018, .39, .41)], chamfer_ratio=.14, level=1)
    arm_l.rod(DARK, (p_elb_l.x - .17, p_elb_l.y, p_elb_l.z),
              (p_elb_l.x + .17, p_elb_l.y, p_elb_l.z), .165, 12, .165)

    l_fa_l = (p_wrs_l - p_elb_l).length
    e_fx_l, e_ff_l, e_fl_l, e_fo_l = build_arm_basis(p_elb_l, p_wrs_l, side_s=1)
    arm_l.rod(DARK, tuple(p_elb_l), tuple(p_wrs_l), .12, 10, .108)
    p_fa_l = (p_elb_l + p_wrs_l) * .5
    oriented_prism(arm_l, BONE,   p_fa_l, e_fx_l, e_ff_l, e_fl_l,
                   [(-l_fa_l * .36, .37, .39), (l_fa_l * .36, .31, .33)], chamfer_ratio=.18)
    oriented_prism(arm_l, TEAM,   p_fa_l + e_fo_l * .16, e_fx_l, e_ff_l, e_fl_l,
                   [(-l_fa_l * .28, .10, .28), (l_fa_l * .28, .09, .24)], chamfer_ratio=.14)
    oriented_prism(arm_l, SILVER, p_fa_l + e_fl_l * .04, e_fx_l, e_ff_l, e_fl_l,
                   [(-.024, .39, .41), (.024, .39, .41)], chamfer_ratio=.14, level=1)

    # Heavy Iron Wrist Shackle & Realistic Broken 3D Iron Chain on Left Wrist!
    build_wrist_shackle_and_broken_chain(
        m, arm_l, p_wrs_l - e_fl_l * .07, e_fl_l, e_fo_l, e_ff_l, side_s=1, tag='L'
    )

    # LEFT CURVED GLADIUS PLASMA BLADE ('BladePivotL') poised fiercely forward-outward!
    bl_l = m.part('BladePivotL', arm_l, tuple(p_wrs_l))
    e_bl = Vector((.44, -.82, -.36)).normalized()
    p_tip_l = build_gladiator_blade(bl_l, p_wrs_l, e_bl, edge_hint=(.22, -.40, -.89),
                                    sc=1.0, with_hand=True)
    m.part('LeftBladeTip', bl_l, tuple(p_tip_l))
    m.part('AirMuzzle', torso, (0.0, -1.25, 3.60))
    m.part('UnchainedBurstOrigin', torso, (0.0, -.40, 3.30))

    # --- Arena Gladiator Combat, 8-Hit Twin Gladius Flurry & Unchained Fury Animations ---
    waves(arm_r, 'idle_loop', 'rx', 2.2)
    waves(arm_l, 'idle_loop', 'rx', -2.2)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 16), (.50, 0), (.75, -16), (1, 0)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -16), (.50, 0), (.75, 16), (1, 0)])

    # BASIC GROUND ATTACK: Savage twin-blade scissor X-slash across front (-Y)!
    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -78.0), (.52, 8.0), (.82, -6.0), (1.00, 0.0)])
    arm_r.motion('fire_ground', 'rz', [(0.00, 0.0), (.22, -32.0), (.52, 48.0), (.82, 16.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.26, -74.0), (.58, 8.0), (.84, -6.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rz', [(0.00, 0.0), (.26, 32.0), (.58, -48.0), (.84, -16.0), (1.00, 0.0)])

    # BASIC AIR ATTACK: Rising twin-blade crescent wave slash skyward!
    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -108.0), (.74, -84.0), (1.00, 0.0)])
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.24, -108.0), (.76, -84.0), (1.00, 0.0)])

    # SKILL 1 — TWIN GLADIUS FLURRY (spartacus_twin_gladius_flurry — 8 rapid hits!):
    # 4 blistering alternating left/right slash cycles + final X-cross cleave (8 total hits!)
    arm_r.motion('skill_1', 'rx', [
        (0.00, 0.0), (.10, -86.0), (.20, 8.0), (.31, -86.0), (.42, 8.0),
        (.53, -86.0), (.64, 8.0), (.76, -96.0), (.88, 12.0), (1.00, 0.0),
    ])
    arm_r.motion('skill_1', 'rz', [
        (0.00, 0.0), (.10, -34.0), (.20, 52.0), (.31, -34.0), (.42, 52.0),
        (.53, -34.0), (.64, 52.0), (.76, -40.0), (.88, 56.0), (1.00, 0.0),
    ])
    arm_l.motion('skill_1', 'rx', [
        (0.00, 0.0), (.15, -86.0), (.26, 8.0), (.37, -86.0), (.48, 8.0),
        (.59, -86.0), (.70, 8.0), (.78, -96.0), (.88, 12.0), (1.00, 0.0),
    ])
    arm_l.motion('skill_1', 'rz', [
        (0.00, 0.0), (.15, 34.0), (.26, -52.0), (.37, 34.0), (.48, -52.0),
        (.59, 34.0), (.70, -52.0), (.78, 40.0), (.88, -56.0), (1.00, 0.0),
    ])
    torso.motion('skill_1', 'rz', [
        (0.00, 0.0), (.14, -18.0), (.26, 18.0), (.38, -18.0), (.50, 18.0),
        (.62, -18.0), (.74, 18.0), (.88, 0.0), (1.00, 0.0),
    ])

    # SKILL 2 — UNCHAINED FURY (spartacus_unchained_fury):
    # Crosses BOTH shackled wrists tightly across chest (t=0.18) -> EXPLOSIVELY RIPS BOTH ARMS
    # WIDE OPEN (t=0.38..0.78) shattering all CC & unleashing glowing broken-chain fury!
    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -56.0), (.38, -22.0), (.78, -24.0), (1.00, 0.0)])
    arm_r.motion('skill_2', 'ry', [(0.00, 0.0), (.18, -18.0), (.38,  56.0), (.78,  58.0), (1.00, 0.0)])
    arm_r.motion('skill_2', 'rz', [(0.00, 0.0), (.18,  48.0), (.38, -32.0), (.78, -34.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -56.0), (.38, -22.0), (.78, -24.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'ry', [(0.00, 0.0), (.18,  18.0), (.38, -56.0), (.78, -58.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'rz', [(0.00, 0.0), (.18, -48.0), (.38,  32.0), (.78,  34.0), (1.00, 0.0)])

    # FULL TRANSFORM: Compact gladiator crouch ('fold') — keeps both curved blades well above floor!
    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -10.0), (.78, -28.0), (1.00, -28.0)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -10.0), (.78, -28.0), (1.00, -28.0)])
    arm_r.motion('deploy', 'rx', [(0.00, -28.0), (.24, -24.0), (.78, -3.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -28.0), (.24, -24.0), (.78, -3.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Spartacus Titan Assembly
# ---------------------------------------------------------------------------

def build_spartacus_titan(lod):
    m = Model('SpartacusTitan', 99, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.26))

    build_spartacus_legs(m, pelvis)
    build_spartacus_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .028)
    waves(pelvis, 'move_loop', 'z', .058, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.14, -.10), (.84, -.10), (1.00, 0.0)])
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.18, -.20), (.38, .08), (.78, .06), (1.00, 0.0)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.18), (.72, -1.06), (1.00, -1.06)])
    pelvis.motion('deploy', 'z', [(0.00, -1.06), (.22, -1.00), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='spartacus',
        build_fn=build_spartacus_titan,
        theme=SPARTACUS_THEME,
        accent_cfg=SPARTACUS_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )