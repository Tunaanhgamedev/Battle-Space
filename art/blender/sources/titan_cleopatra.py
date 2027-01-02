"""Standalone Legendary Titan: 18. Cleopatra — Nile Empress Titan (Anatomical Sculpt Upgrade).
Strictly aligned to '18. CLEOPATRA (NILE EMPRESS TITAN)' hero & 3-view turnaround sheet.
Key Anatomical & Rigging Fixes:
  - 100% Connected Shoulders & Arms (ZERO floating gap!):
      * Sculpted clavicle bridge + recessed dark-steel & gold shoulder socket housings inside
        torso bridging smoothly to x = ±0.74m, matched with solid rotating shoulder ball joints
        (r = 0.175m) at ArmR/ArmL = (±0.74, 0.0, 3.52) and fitted curved Egyptian pauldrons!
  - Continuous Sculpted Hourglass Feminine Torso (ZERO boxy chest / cut-out waist!):
      * 9-station continuous 'part.solid' anatomical hourglass torso seamlessly transitioning
        from curved feminine hips -> slender waist -> flared ribcage -> sculpted upper chest ->
        sloping collarbone, layered with segmented white abdominal plates & smooth curved hip
        skirt drapes (no sharp triangular hip fins!).
  - Refined, Alluring Sculpted Feminine Breastplate & Curved Usekh Collar:
      * Twin smooth cosine-contoured teardrop bust armor domes ('_build_bust_cup', 16-gon x 6
        rings) organically blended into the sternum with curved Pharaoh-gold under-bust trim,
        cyan filigree, and a curved 9-segment horseshoe Usekh collar hugging the shoulders!
  - Preserves all shared functions ('build_scarab_drone', 'build_cobra_scepter_head') for
    'hq_cleopatra.py' and 'unit_scarab_drone.py'.
Local -Y is forward, +Z is up. Blender 5, metres (~4.48m Uraeus crown, ~4.58m Scarabs).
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

# Nile Empress palette: alabaster white, royal Nile lapis blue, Pharaoh gold (silver) & cyan
CLEO_THEME = {
    'ink': (.010, .015, .026),
    'dark': (.048, .062, .096),
    'steel': (.20, .26, .35),
    'silver': (.86, .72, .36),   # Rich Egyptian Pharaoh gold for Uraeus, Usekh collar & cobra hood
    'bone': (.91, .93, .96),
    'team': (.09, .34, .82),     # Royal Nile lapis blue
    'lamp': (.18, .96, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for Scarab Wings, Thrusters & Cobra Throat!
CLEO_PLASMA = {
    'name': 'BS_CleopatraPlasma',
    'color': (.20, .95, 1.0),
    'metal': .05,
    'rough': .06,
    'alpha': .54,
    'emission': 3.7,
}
REF_IMAGE = 'Gemini_Generated_Image_5e17eaea4b08422a (3)_2.png'

# Dedicated Titan skill clips matching cleopatra_cobra_venom_beam & cleopatra_scarab_overdrive
EXTRA_CLIPS = {
    'skill_1': (236, 44),   # Cobra Venom Beam: aims cobra scepter dead-ahead + Scarabs focus-fire!
    'skill_2': (288, 52),   # Scarab Overdrive: raises scepter + 3 Scarabs surge into 720° overdrive!
}


# ---------------------------------------------------------------------------
# Anatomical Sculpting Helpers: Smooth Lofted Hourglass Body & Contoured Bust
# ---------------------------------------------------------------------------

def _ellipse_ring(z, rx, ry, yc=0.0, n=16, front_boost=0.0):
    """Build a strictly CCW oval ring around +Z (guaranteed outward normals for part.solid)."""
    pts = []
    for k in range(n):
        a = k * (2.0 * pi / n)
        ca, sa = cos(a), sin(a)
        # Optional subtle front (-Y) fullness without breaking smooth oval silhouette
        fb = front_boost * max(0.0, -sa)
        pts.append((rx * ca, yc + ry * sa - fb, z))
    return pts


def _build_bust_cup(part, center, side_s, rx=.195, ry=.185, depth=.205, mat=BONE):
    """Build ONE smooth, organically contoured feminine breastplate dome via cosine loft!
    Blends seamlessly into the sculpted ribcage & sternum with zero crude sphere seams!
    """
    c = Vector(center)
    # Outward-forward dome normal angled gracefully slightly outward (±13°) and gently upward
    e3 = Vector((side_s * .22, -.97, .08)).normalized()
    e2 = (Vector((0.0, 0.0, 1.0)) - Vector((0.0, 0.0, 1.0)).dot(e3) * e3).normalized()
    e1 = e2.cross(e3).normalized()  # Strictly right-handed: e1 × e2 == +e3!

    n_seg = 16 if part.lod < 2 else 10
    # 6 smooth cosine depth stations from embedded base (t=0) to smooth rounded apex (t=1)
    t_vals = (0.00, .24, .48, .70, .88, .98) if part.lod < 2 else (0.00, .45, .82, .98)
    rings = []
    for t in t_vals:
        sc_r = max(.10, cos(t * pi * .5))
        d_f = depth * sin(t * pi * .5)
        # Subtle feminine teardrop contour: fuller lower curve, softly tapered upper slope!
        z_drop = -.026 * sin(t * pi * .5)
        ring = []
        for k in range(n_seg):
            a = k * (2.0 * pi / n_seg)
            ca, sa = cos(a), sin(a)
            # Slightly fuller lower half (sa < 0) & sleeker upper slope (sa > 0)
            y_scale = 1.06 if sa < 0.0 else .94
            p = c + e1 * (rx * sc_r * ca) + e2 * (ry * sc_r * y_scale * sa + z_drop) + e3 * d_f
            ring.append((p.x, p.y, p.z))
        rings.append(ring)
    part.solid(rings, mat)

    # Graceful curved Pharaoh-gold under-bust contour arc hugging the lower edge of the dome!
    arc_pts = []
    for k in range(7):
        ang = radians(-152.0 + k * 21.0)
        p_a = (c + e1 * (rx * .94 * cos(ang))
                 + e2 * (ry * 1.04 * sin(ang) - .015)
                 + e3 * (depth * .36))
        arc_pts.append(p_a)
    for pa, pb in zip(arc_pts, arc_pts[1:]):
        part.rod(SILVER, tuple(pa), tuple(pb), .017, 6, .017, level=1)


# ---------------------------------------------------------------------------
# Reusable Mechanical Royal Scarab Drone & Cobra-Head Scepter (Shared w/ HQ)
# ---------------------------------------------------------------------------

def build_scarab_drone(m, parent, name, origin, yaw_deg=0.0, sc=1.0,
                       flap_clips=None, with_muzzle=True):
    """Build ONE highly detailed Mechanical Royal Scarab Guard Drone with 4 flapping wings!
    Shared across Titan Cleopatra, HQ Cleopatra, and standalone 'unit_scarab_drone.py'.
    """
    c = Vector(origin)
    yr = radians(yaw_deg)
    e_f = Vector((sin(yr), -cos(yr), 0.0)).normalized()
    e_u = Vector((0.0, 0.0, 1.0))
    e_r = e_f.cross(e_u).normalized()

    def pt(dr, df, du):
        return c + e_r * (dr * sc) + e_f * (df * sc) + e_u * (du * sc)

    drone = m.part(name, parent, tuple(c))

    oriented_prism(drone, DARK, pt(0, -.02, -.05), e_r, e_f, e_u,
                   [(-.09 * sc, .32 * sc, .44 * sc), (.06 * sc, .36 * sc, .50 * sc)],
                   chamfer_ratio=.22)
    oriented_prism(drone, BONE, pt(0, -.04, .06), e_r, e_f, e_u,
                   [(-.06 * sc, .42 * sc, .52 * sc), (.08 * sc, .38 * sc, .46 * sc),
                    (.15 * sc, .24 * sc, .30 * sc)], chamfer_ratio=.26)
    oriented_prism(drone, SILVER, pt(0, .14, .08), e_r, e_f, e_u,
                   [(-.05 * sc, .40 * sc, .10 * sc), (.09 * sc, .32 * sc, .08 * sc)],
                   chamfer_ratio=.20, level=1)
    oriented_prism(drone, SILVER, pt(0, -.12, .12), e_r, e_f, e_u,
                   [(-.03 * sc, .055 * sc, .38 * sc), (.05 * sc, .042 * sc, .32 * sc)],
                   chamfer_ratio=.14, level=1)
    oriented_prism(drone, TEAM, pt(0, -.28, .03), e_r, e_f, e_u,
                   [(-.06 * sc, .24 * sc, .12 * sc), (.06 * sc, .18 * sc, .08 * sc)],
                   chamfer_ratio=.18, level=1)

    oriented_prism(drone, BONE, pt(0, .24, .00), e_r, e_f, e_u,
                   [(-.08 * sc, .28 * sc, .18 * sc), (.08 * sc, .22 * sc, .15 * sc)],
                   chamfer_ratio=.22)
    oriented_prism(drone, DARK, pt(0, .30, -.03), e_r, e_f, e_u,
                   [(-.06 * sc, .22 * sc, .12 * sc), (.05 * sc, .18 * sc, .10 * sc)],
                   chamfer_ratio=.18)
    orb(drone, LAMP, tuple(pt(0, .35, -.02)), .052 * sc, 8)

    for s in (-1, 1):
        orb(drone, LAMP, tuple(pt(s * .115, .26, .01)), .046 * sc, 8)
        m0 = pt(s * .10, .28, -.06)
        m1 = pt(s * .14, .42, -.15)
        m2 = pt(s * .05, .49, -.23)
        drone.rod(STEEL, tuple(m0), tuple(m1), .030 * sc, 6, .024 * sc)
        drone.rod(DARK,  tuple(m1), tuple(m2), .024 * sc, 6, .008 * sc)
        l0 = pt(s * .18, .02, -.10)
        l1 = pt(s * .23, .08, -.24)
        drone.rod(DARK, tuple(l0), tuple(l1), .022 * sc, 5, .012 * sc, level=1)

        t0 = pt(s * .12, -.16, -.08)
        t1 = pt(s * .14, -.26, -.20)
        t2 = pt(s * .18, -.44, -.46)
        drone.rod(DARK,   tuple(t0), tuple(t1), .068 * sc, 8, .054 * sc)
        drone.rod(SILVER, tuple(t0.lerp(t1, .70)), tuple(t1), .072 * sc, 8, .062 * sc, level=1)
        drone.rod(ACCENT, tuple(t1), tuple(t2), .058 * sc, 8, .008 * sc)
        drone.rod(LAMP,   tuple(t1), tuple(t1.lerp(t2, .65)), .034 * sc, 6, .006 * sc, level=0)

    default_flaps = [
        ('idle_loop', 4, 20.0), ('move_loop', 5, 26.0),
        ('fire_ground', 3, 24.0), ('fire_air', 3, 26.0),
        ('fold', 2, 12.0), ('deploy', 3, 22.0),
    ]
    if flap_clips:
        default_flaps.extend(flap_clips)

    for s, wtag in ((-1, 'L'), (1, 'R')):
        p_hinge = pt(s * .16, .02, .11)
        wing = m.part(f'{name}_Wing{wtag}', drone, tuple(p_hinge))

        for idx_w, (tip_r, tip_f, tip_u, ch_r, ch_t) in enumerate((
            (s * .76, -.36, .48, .17, .048),
            (s * .58, -.44, .10, .13, .036),
        )):
            p_root = p_hinge + e_f * (-.04 * idx_w * sc)
            p_tip = c + e_r * (tip_r * sc) + e_f * (tip_f * sc) + e_u * (tip_u * sc)
            v_w = p_tip - p_root
            l_w = v_w.length
            ew3 = v_w.normalized()
            ew1 = (e_u - e_u.dot(ew3) * ew3).normalized()
            ew2 = ew3.cross(ew1).normalized()

            oriented_prism(wing, ACCENT, (p_root + p_tip) * .5, ew1, ew2, ew3,
                           [(-l_w * .50, .016 * sc, ch_r * sc),
                            ( l_w * .15, .014 * sc, (ch_r * .92) * sc),
                            ( l_w * .50, .006 * sc, ch_t * sc)], chamfer_ratio=.14)
            wing.rod(SILVER, tuple(p_root + ew2 * (ch_r * .38 * sc)),
                     tuple(p_tip + ew2 * (ch_t * .30 * sc)), .020 * sc, 6, .008 * sc)
            wing.rod(LAMP, tuple(p_root), tuple(p_tip), .010 * sc, 4, .004 * sc, level=0)

        for clip, cyc, amp in default_flaps:
            n_k = 16
            ax = 'ry' if abs(e_f.y) >= abs(e_f.x) else 'rx'
            pts_f = [(k / n_k, s * amp * sin(2.0 * pi * cyc * (k / n_k))) for k in range(n_k + 1)]
            wing.motion(clip, ax, pts_f)

    if with_muzzle:
        m.part(f'{name}Muzzle', drone, tuple(pt(0, .46, -.04)))
    return drone


def build_cobra_scepter_head(part, p_collar, e_up=(0.0, 0.0, 1.0),
                             face_dir=(0.0, -1.0, 0.0), sc=1.0):
    """Build Cleopatra's Iconic Raised Golden & Cyan-Plasma Cobra Head (Staff & HQ!)."""
    c = Vector(p_collar)
    e3 = Vector(e_up).normalized()
    fd = Vector(face_dir)
    ef = (fd - fd.dot(e3) * e3).normalized()
    es = e3.cross(ef).normalized()  # Strictly right-handed: (ef, es, e3) -> ef × es == +e3!

    def pt(df, ds, du):
        return c + ef * (df * sc) + es * (ds * sc) + e3 * (du * sc)

    part.rod(SILVER, tuple(pt(0, 0, -.16)), tuple(pt(0, 0, .06)), .085 * sc, 10, .125 * sc)
    part.rod(TEAM,   tuple(pt(0, 0, -.12)), tuple(pt(0, 0, -.02)), .098 * sc, 10, .108 * sc, level=1)
    part.rod(SILVER, tuple(pt(0, 0, .04)),  tuple(pt(0, 0, .12)), .135 * sc, 12, .110 * sc)

    hood_prof = [
        (0.10,  .00, .085, .080),
        (0.24, -.04, .120, .090),
        (0.40, -.09, .185, .098),
        (0.56, -.12, .255, .100),
        (0.70, -.10, .265, .098),
        (0.84, -.04, .220, .092),
        (0.96,  .05, .135, .086),
    ]

    def _hood_ring(du, df, hw, nd):
        pts_ccw = [
            (df + nd * .44, -hw * .42),
            (df + nd * .44,  hw * .42),
            (df + nd * .10,  hw),
            (df - nd * .58,  hw * .65),
            (df - nd * .78,  0.0),
            (df - nd * .58, -hw * .65),
            (df + nd * .10, -hw),
        ]
        return [tuple(pt(a_f, a_s, du)) for a_f, a_s in pts_ccw]

    part.solid([_hood_ring(*row) for row in hood_prof], SILVER)

    for k in range(len(hood_prof) - 1):
        du0, df0, hw0, nd0 = hood_prof[k]
        du1, df1, hw1, nd1 = hood_prof[k + 1]
        p_t0 = pt(df0 + nd0 * .48, 0.0, du0)
        p_t1 = pt(df1 + nd1 * .48, 0.0, du1)
        v_t = p_t1 - p_t0
        lt = v_t.length
        et3 = v_t.normalized()
        et1 = (ef - ef.dot(et3) * et3).normalized()
        et2 = et3.cross(et1).normalized()
        oriented_prism(part, ACCENT, (p_t0 + p_t1) * .5, et1, et2, et3,
                       [(-lt * .50 - .01 * sc, .042 * sc, hw0 * 1.18 * sc),
                        ( lt * .50 + .01 * sc, .042 * sc, hw1 * 1.18 * sc)],
                       chamfer_ratio=.18)
        pm = (p_t0 + p_t1) * .5 + ef * (.025 * sc)
        w_rib = (hw0 + hw1) * .32
        part.rod(LAMP, tuple(pm - es * (w_rib * sc)), tuple(pm + es * (w_rib * sc)),
                 .016 * sc, 5, .016 * sc, level=1)

    oriented_prism(part, SILVER, pt(.22, 0.0, .98), es, e3, ef,
                   [(-.14 * sc, .19 * sc, .11 * sc), (.14 * sc, .11 * sc, .085 * sc)],
                   chamfer_ratio=.20)
    oriented_prism(part, BONE, pt(.24, 0.0, 1.01), es, e3, ef,
                   [(-.10 * sc, .15 * sc, .055 * sc), (.12 * sc, .09 * sc, .045 * sc)],
                   chamfer_ratio=.16, level=1)
    orb(part, LAMP,   tuple(pt(.28, 0.0, .90)), .065 * sc, 8)
    orb(part, ACCENT, tuple(pt(.31, 0.0, .89)), .092 * sc, 8, level=1)
    oriented_prism(part, SILVER, pt(.24, 0.0, .83), es, e3, ef,
                   [(-.10 * sc, .12 * sc, .050 * sc), (.10 * sc, .08 * sc, .042 * sc)],
                   chamfer_ratio=.16)
    for s in (-1, 1):
        orb(part, LAMP, tuple(pt(.24, s * .078, .98)), .032 * sc, 6)
        part.rod(BONE, tuple(pt(.33, s * .042, .94)), tuple(pt(.35, s * .040, .84)),
                 .014 * sc, 5, .004 * sc, level=1)

    p_tg0 = pt(.30, 0.0, .89)
    p_tg1 = pt(.45, 0.0, .82)
    part.rod(LAMP, tuple(p_tg0), tuple(p_tg1), .012 * sc, 5, .009 * sc, level=0)
    for s in (-1, 1):
        part.rod(LAMP, tuple(p_tg1), tuple(pt(.54, s * .048, .75)), .009 * sc, 4, .004 * sc, level=0)

    return pt(.46, 0.0, .89)


def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for downward arm segments."""
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_sleek_empress_fist(part, hx, hy, hz, side_s=-1):
    """Build a sleek sculpted feminine armored right hand gripping the Cobra Scepter."""
    slab(part, DARK, (hx + side_s * .034, hy + .014, hz), (.068, .120, .138), chamfer=.024)
    slab(part, BONE, (hx + side_s * .058, hy + .016, hz + .01), (.042, .108, .122), chamfer=.018)
    for k in range(4):
        fz = hz - .046 + k * .031
        slab(part, DARK, (hx, hy - .050, fz), (.114, .042, .026), chamfer=.007)
        slab(part, STEEL, (hx - side_s * .042, hy - .012, fz), (.036, .074, .022), chamfer=.005, level=1)
    slab(part, DARK, (hx - side_s * .030, hy - .034, hz + .060), (.084, .050, .030),
         rot=(0, side_s * 16, 0), chamfer=.008)
    slab(part, BONE, (hx + side_s * .014, hy - .044, hz + .064), (.044, .028, .026),
         rot=(0, side_s * 16, 0), chamfer=.006, level=1)


# ---------------------------------------------------------------------------
# 1. Cleopatra Pharaoh Nemes Headdress & Raised Golden Uraeus Crown ('Head')
# ---------------------------------------------------------------------------

def build_cleopatra_head(m, torso):
    """Build Cleopatra's Refined Feminine Face, Striped Nemes Headdress & Golden Uraeus Cobra."""
    head = m.part('Head', torso, (0.0, 0.0, 3.82))
    head.rod(DARK, (0.0, .01, 3.68), (0.0, .01, 3.98), .150, 12, .135)
    head.rod(STEEL, (0.0, -.04, 3.76), (0.0, -.04, 3.92), .115, 10, .105, level=1)

    # 1. Graceful Sculpted Pearl-White Feminine Face & Delicate Pointed Chin
    slab(head, BONE, (0.0, -.03, 4.13), (.32, .38, .38), chamfer=.10, taper=(.84, .88))
    slab(head, BONE, (0.0, -.12, 3.95), (.21, .24, .18), rot=(14, 0, 0),
         chamfer=.055, taper=(.48, .74))
    slab(head, BONE, (0.0, -.215, 4.10), (.046, .07, .11), rot=(8, 0, 0),
         chamfer=.014, taper=(.56, .74))
    slab(head, DARK, (0.0, -.205, 3.975), (.082, .035, .016), level=1)

    for s in (-1, 1):
        p_e0 = Vector((s * .022, -.220, 4.135))
        p_e1 = Vector((s * .148, -.180, 4.178))
        v_e = p_e1 - p_e0
        e_e3 = v_e.normalized()
        e_e1 = Vector((0.0, -1.0, 0.0))
        e_e2 = e_e3.cross(e_e1).normalized()
        if e_e2.z < 0:
            e_e2 = -e_e2
            e_e1 = -e_e1
        oriented_prism(head, INK, (p_e0 + p_e1) * .5 + Vector((0, .012, 0)), e_e1, e_e2, e_e3,
                       [(-v_e.length * .54, .036, .060), (v_e.length * .54, .026, .026)],
                       chamfer_ratio=.14, level=1)
        oriented_prism(head, LAMP, (p_e0 + p_e1) * .5, e_e1, e_e2, e_e3,
                       [(-v_e.length * .50, .038, .042), (v_e.length * .50, .026, .014)],
                       chamfer_ratio=.14)
        head.rod(DARK,   (s * .162, .00, 4.11), (s * .206, .00, 4.11), .068, 10, .062)
        head.rod(SILVER, (s * .190, .00, 4.11), (s * .216, .00, 4.11), .044, 8, .040, level=1)

    # 2. Iconic Striped Royal-Blue & Alabaster Nemes Pharaoh Headdress
    slab(head, BONE,   (0.0, .06, 4.29), (.48, .50, .24), rot=(-10, 0, 0), chamfer=.10, taper=(.88, .90))
    slab(head, TEAM,   (0.0, .06, 4.34), (.44, .46, .09), rot=(-10, 0, 0), chamfer=.06, level=1)
    slab(head, BONE,   (0.0, .24, 4.01), (.54, .18, .56), rot=(16, 0, 0), chamfer=.08, taper=(1.12, .88))
    for sx_s in (-.16, 0.0, .16):
        slab(head, TEAM, (sx_s, .30, 4.01), (.085, .09, .54), rot=(16, 0, 0), chamfer=.02, level=1)
    slab(head, SILVER, (0.0, -.12, 4.23), (.46, .24, .095), rot=(-12, 0, 0), chamfer=.035)
    for s in (-1, 1):
        slab(head, BONE,   (s * .24, .04, 4.03), (.15, .36, .48),
             rot=(6, -s * 18, -s * 10), chamfer=.05, taper=(1.10, .88))
        for j_st, zs in enumerate((4.15, 4.01, 3.87)):
            slab(head, TEAM, (s * (.25 + j_st * .018), .03, zs), (.165, .35, .062),
                 rot=(6, -s * 18, -s * 10), chamfer=.015)
        slab(head, SILVER, (s * .22, -.12, 4.01), (.045, .075, .44),
             rot=(6, -s * 18, -s * 10), chamfer=.012, level=1)

    # 3. Raised Golden Royal Uraeus Cobra crowning forehead
    slab(head, SILVER, (0.0, -.22, 4.37), (.13, .08, .22), rot=(-12, 0, 0),
         chamfer=.035, taper=(.86, .82))
    slab(head, TEAM,   (0.0, -.245, 4.36), (.06, .05, .14), rot=(-12, 0, 0), chamfer=.015, level=1)
    slab(head, SILVER, (0.0, -.24, 4.49), (.09, .14, .09), rot=(12, 0, 0), chamfer=.025)
    orb(head, LAMP,    (0.0, -.29, 4.48), .022, 6, level=0)

    waves(head, 'idle_loop', 'rz', 4.5)
    head.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -10.0), (.82, -10.0), (1.00, 0.0)])
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Smooth Curved Feminine Pelvis, Flowing Open Skirt & Sleek Heeled Boots
# ---------------------------------------------------------------------------

def build_cleopatra_legs(m, pelvis):
    """Build smooth hourglass pelvic armor, contoured flowing skirt drapes & heeled boots."""
    # 1. CONTINUOUS SCULPTED FEMININE PELVIS & HIP CRADLE (flows seamlessly into waist at z=2.48!)
    n_p = 16 if pelvis.lod < 2 else 10
    pel_rings = [
        _ellipse_ring(2.04, .26, .21, yc=.02, n=n_p),
        _ellipse_ring(2.18, .42, .27, yc=.01, n=n_p),  # Graceful feminine hip curve!
        _ellipse_ring(2.34, .41, .26, yc=.00, n=n_p),  # Upper hip crest
        _ellipse_ring(2.48, .33, .22, yc=.00, n=n_p),  # Blends seamlessly into torso waist!
    ]
    pelvis.solid(pel_rings, BONE)
    # Recessed dark inner pelvis joint core at hip sockets
    slab(pelvis, DARK, (0.0, .01, 2.16), (.66, .42, .26), chamfer=.08, level=1)

    # Iconic Curved V-Shaped Golden Pharaoh Waist Belt with Royal-Blue Diamond Buckle!
    for s in (-1, 1):
        p_b0 = Vector((0.0, -.25, 2.29))
        p_b1 = Vector((s * .28, -.21, 2.38))
        p_b2 = Vector((s * .43,  .00, 2.42))
        p_b3 = Vector((s * .30,  .22, 2.42))
        p_b4 = Vector((0.0,      .25, 2.42))
        for ba, bb in zip((p_b0, p_b1, p_b2, p_b3), (p_b1, p_b2, p_b3, p_b4)):
            pelvis.rod(SILVER, tuple(ba), tuple(bb), .052, 8, .052)
    slab(pelvis, SILVER, (0.0, -.28, 2.28), (.20, .12, .24), chamfer=.04)
    slab(pelvis, TEAM,   (0.0, -.32, 2.28), (.11, .07, .15), chamfer=.02, level=1)

    # 2. Layered Striped Royal Egyptian Shendyt Front Apron ('FrontApron')
    apron = m.part('FrontApron', pelvis, (0.0, -.26, 2.24))
    slab(apron, SILVER, (0.0, -.30, 1.80), (.38, .055, .86), rot=(-8, 0, 0),
         chamfer=.03, taper=(.78, .86))
    slab(apron, BONE,   (0.0, -.315, 1.82), (.31, .048, .76), rot=(-8, 0, 0),
         chamfer=.025, taper=(.78, .86), level=1)
    slab(apron, TEAM,   (0.0, -.330, 1.82), (.15, .044, .70), rot=(-8, 0, 0),
         chamfer=.02, taper=(.72, .84), level=1)
    waves(apron, 'move_loop', 'rx', -10.0, cycles=2)
    apron.motion('fold', 'rx', [(0.00, 0.0), (.72, -26.0), (1.00, -26.0)])
    apron.motion('deploy', 'rx', [(0.00, -26.0), (.72, 0.0), (1.00, 0.0)])

    # 3. SMOOTH FLOWING CONTOURED EMPRESS SKIRT DRAPES (NO sharp triangular hip planks!)
    # Rear royal drape
    sk_b = m.part('EmpressSkirtBack', pelvis, (0.0, .24, 2.34))
    slab(sk_b, BONE,   (0.0, .50, 1.48), (.92, .062, 1.64), rot=(14, 0, 0),
         chamfer=.035, taper=(1.42, .88))
    slab(sk_b, TEAM,   (0.0, .46, 1.54), (.84, .048, 1.52), rot=(14, 0, 0),
         chamfer=.03, taper=(1.38, .88), level=1)
    slab(sk_b, TEAM,   (0.0, .50, 1.98), (.42, .072, .64), rot=(14, 0, 0),
         chamfer=.03, taper=(.66, .86), level=1)
    slab(sk_b, SILVER, (0.0, .70, .72),  (1.30, .070, .075), rot=(14, 0, 0), chamfer=.02, level=1)
    waves(sk_b, 'idle_loop', 'rx', 2.4)
    waves(sk_b, 'move_loop', 'rx', 10.0, cycles=2)
    sk_b.motion('skill_2', 'rx', [(0.00, 0.0), (.18, 16.0), (.82, 18.0), (1.00, 0.0)])
    sk_b.motion('fold', 'rx', [(0.00, 0.0), (.72, 24.0), (1.00, 24.0)])
    sk_b.motion('deploy', 'rx', [(0.00, 24.0), (.72, 0.0), (1.00, 0.0)])

    # Curved Wrap-Around Side Skirt Panels built via 'part.solid' hugging the hips seamlessly!
    for s, tag in ((-1, 'R'), (1, 'L')):
        sk = m.part('EmpressSkirt' + tag, pelvis, (s * .40, .00, 2.34))
        # Smooth curved ribbon arc sweeping from hip (z=2.36) gracefully out to hem (z=0.68)!
        # Format: (z, r_x, r_y, ang_start_deg, ang_end_deg) around pelvis center
        skirt_prof = [
            (2.36, .43, .27, -56.0,  62.0),  # Hugs right under golden V-belt!
            (1.94, .54, .34, -52.0,  66.0),  # Smoothly curves over upper thighs
            (1.32, .69, .45, -46.0,  70.0),  # Mid graceful flare
            (0.68, .84, .56, -40.0,  74.0),  # Wide regal Empress hem!
        ]
        # Build thin curved shell using paired outer/inner rings (6 arc samples per station)
        def _skirt_shell(part_p, prof, mat_s, r_off=0.0, th=.026):
            rings = []
            for zs, rx, ry, a0, a1 in prof:
                out_p, in_p = [], []
                for j in range(6):
                    a = radians(a0 + (a1 - a0) * (j / 5.0))
                    # Mirror cleanly for s = -1 vs +1
                    px_o = s * (rx + r_off + th) * cos(a)
                    py_o = (ry + r_off + th) * sin(a)
                    px_i = s * (rx + r_off) * cos(a)
                    py_i = (ry + r_off) * sin(a)
                    out_p.append((px_o, py_o, zs))
                    in_p.append((px_i, py_i, zs))
                # Ensure strictly CCW loop when viewed from +Z for both sides s = ±1!
                if s > 0:
                    ring = out_p + list(reversed(in_p))
                else:
                    ring = list(reversed(out_p)) + in_p
                rings.append(ring)
            # Reverse vertical order so z increases from bottom (0.68) to top (2.36) -> outward normals!
            part_p.solid(list(reversed(rings)), mat_s)

        _skirt_shell(sk, skirt_prof, BONE, r_off=0.0, th=.032)
        # Royal-blue inner lining & hip sash band + golden bottom hem trim!
        _skirt_shell(sk, skirt_prof[:2], TEAM, r_off=.012, th=.026)
        _skirt_shell(sk, [skirt_prof[2], skirt_prof[3]], TEAM, r_off=-.018, th=.022)
        # Golden outer border & hem rod accent
        for zs, rx, ry, a0, a1 in (skirt_prof[0], skirt_prof[3]):
            pts_g = [(s * (rx + .035) * cos(radians(a0 + (a1 - a0) * (j / 5.0))),
                      (ry + .035) * sin(radians(a0 + (a1 - a0) * (j / 5.0))), zs)
                     for j in range(6)]
            for ga, gb in zip(pts_g, pts_g[1:]):
                sk.rod(SILVER, ga, gb, .024, 6, .024, level=1)

        waves(sk, 'idle_loop', 'ry', -s * 2.0)
        waves(sk, 'move_loop', 'rx', 8.5, cycles=2)
        sk.motion('skill_2', 'ry', [(0.00, 0.0), (.18, -s * 12.0), (.82, -s * 14.0), (1.00, 0.0)])
        sk.motion('fold', 'ry', [(0.00, 0.0), (.72, -s * 16.0), (1.00, -s * 16.0)])
        sk.motion('deploy', 'ry', [(0.00, -s * 16.0), (.72, 0.0), (1.00, 0.0)])

    # 4. Slender Athletic Feminine Empress Legs & Sculpted Armored Heeled Boots (z = 0.00m)
    for s, label, phase in ((-1, 'R', 0.0), (1, 'L', .5)):
        hx, kx, fx = s * .36, s * .42, s * .48

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.16))
        orb(hip, DARK, (hx, 0.0, 2.16), .165, 10)
        hip.rod(DARK, (hx, 0.0, 2.16), (kx, -.04, 1.26), .180, 10, .160)
        p_th = Vector(((hx + kx) * .5, -.02, 1.71))
        slab(hip, BONE, (p_th.x + s * .01, -.03, 1.73), (.38, .44, .92),
             rot=(2, -s * 4, 0), chamfer=.12, taper=(.80, .86))

        knee = m.part('Knee' + label, hip, (kx, -.04, 1.26))
        knee.rod(DARK, (kx - .16, -.02, 1.26), (kx + .16, -.02, 1.26), .165, 10, .165)
        slab(knee, BONE,   (kx, -.23, 1.26), (.31, .20, .40), chamfer=.07, taper=(.68, .82))
        slab(knee, SILVER, (kx, -.27, 1.12), (.25, .10, .10), chamfer=.025, level=1)

        knee.rod(DARK, (kx, 0.0, 1.22), (fx, .02, .26), .160, 10, .135)
        p_sh = Vector(((kx + fx) * .5, -.01, .74))
        slab(knee, BONE,   (p_sh.x + s * .01, -.02, .74), (.35, .40, .94),
             rot=(-2, -s * 3, 0), chamfer=.11, taper=(.76, .84))
        slab(knee, SILVER, (p_sh.x, -.21, .86), (.17, .07, .32), chamfer=.025, level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .26))
        f_yaw = -s * 9.0
        slab(foot, BONE,   (fx, -.14, .18), (.29, .48, .22), rot=(18, 0, f_yaw), chamfer=.06, taper=(.74, .82))
        slab(foot, BONE,   (fx, -.36, .08), (.25, .28, .15), rot=(0, 0, f_yaw), chamfer=.05, taper=(.62, .78))
        slab(foot, SILVER, (fx, -.44, .04), (.21, .14, .08), rot=(0, 0, f_yaw), chamfer=.025, level=1)
        slab(foot, SILVER, (fx,  .12, .11), (.17, .16, .22), rot=(0, 0, f_yaw), chamfer=.03, taper=(.74, .80))
        slab(foot, DARK,   (fx, -.30, .03), (.25, .34, .06), rot=(0, 0, f_yaw), chamfer=.02, level=1)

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
# 3. Upper Body: Sculpted Hourglass Cuirass, Connected Shoulders & 3 Scarabs
# ---------------------------------------------------------------------------

def build_cleopatra_upper_body(m, pelvis):
    """Build Seamless Hourglass Empress Torso, Connected Arms, Cobra Scepter & 3 Scarabs."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.46))

    # 1. CONTINUOUS 9-STATION HOURGLASS FEMININE TORSO LOFT (ZERO boxy chest / ZERO cut waist!)
    n_t = 18 if torso.lod < 2 else 10
    # Smooth ergonomic dark-steel inner mechanical core from pelvis (2.42) to neck (3.78)
    inner_prof = [
        (2.42, .32, .21,  .00),
        (2.58, .28, .195, .00),
        (2.74, .265,.190, .00),   # Graceful slender hourglass waist
        (2.94, .32, .22,  .00),   # Smoothly flaring lower ribcage
        (3.14, .40, .255, .00),   # Under-bust ribcage
        (3.34, .48, .285, .00),   # Upper chest / sternum
        (3.52, .54, .265, .00),   # Broad sculpted clavicle/shoulder line!
        (3.66, .42, .235, .01),   # Graceful sloping upper trapezius
        (3.78, .24, .185, .01),   # Neck base
    ]
    torso.solid([_ellipse_ring(z, rx, ry, yc=yc, n=n_t) for z, rx, ry, yc in inner_prof], DARK)

    # Outer Pearl-White Sculpted Hourglass Cuirass Shell (z = 2.94..3.66) + Front Segmented Abs!
    cuirass_prof = [
        (2.94, .335, .232, -.01),
        (3.12, .420, .268, -.01),
        (3.34, .498, .296, -.01),
        (3.52, .538, .276,  .00),
        (3.65, .430, .245,  .01),
    ]
    torso.solid([_ellipse_ring(z, rx, ry, yc=yc, n=n_t) for z, rx, ry, yc in cuirass_prof], BONE)

    # Smooth sculpted white abdominal armor plates flowing cleanly from ribcage down to V-belt!
    ab_plates = [
        (2.52, .30, .14, .12, -.175),
        (2.67, .27, .14, .13, -.170),
        (2.83, .31, .15, .14, -.185),
        (2.98, .38, .16, .14, -.215),
    ]
    for za, wa, da, ha, ya in ab_plates:
        slab(torso, BONE, (0.0, ya, za), (wa, da, ha), chamfer=.045, taper=(.84, .88))
    # Contoured oblique side armor fillets eliminating any dark waist notch
    for s in (-1, 1):
        torso.rod(BONE, (s * .28, -.02, 2.46), (s * .37, -.02, 3.04), .095, 10, .125, level=1)
        torso.rod(SILVER, (s * .24, -.16, 2.52), (s * .33, -.20, 3.02), .018, 6, .018, level=1)

    # 2. SMOOTH, ALLURING SCULPTED FEMININE BUST ARMOR (Cosine Teardrop Domes, ZERO crude orbs!)
    for s in (-1, 1):
        _build_bust_cup(torso, center=(s * .215, -.225, 3.28), side_s=s,
                        rx=.205, ry=.192, depth=.215, mat=BONE)
        # Glowing cyan filigree curves linking upper Solar Core -> lower Solar Gem (Hero Art!)
        torso.rod(LAMP, (s * .10, -.37, 3.40), (s * .16, -.36, 3.22), .016, 6, .014, level=0)
        torso.rod(LAMP, (s * .16, -.36, 3.22), (s * .07, -.34, 3.09), .014, 6, .012, level=0)

    # Twin Vertical Glowing Cyan Solar Chest Gems (Upper Solar Disc + Lower Solar Gem)
    torso.rod(DARK,   (0.0, -.28, 3.46), (0.0, -.39, 3.46), .185, 16, .165)
    torso.rod(SILVER, (0.0, -.32, 3.46), (0.0, -.41, 3.46), .160, 16, .145)
    orb(torso, LAMP,  (0.0, -.40, 3.46), .118, 14)
    torso.rod(SILVER, (0.0, -.26, 3.07), (0.0, -.36, 3.07), .105, 12, .095, level=1)
    orb(torso, LAMP,  (0.0, -.36, 3.07), .072, 10)

    # 3. CURVED 9-SEGMENT EGYPTIAN HORSESHOE USEKH COLLAR (hugs collarbone & shoulders smoothly!)
    for k in range(9):
        ang = radians(-112.0 + k * 28.0)  # Wraps smoothly around front & sides of collarbone!
        sa, ca = sin(ang), cos(ang)
        p_in  = Vector((.24 * sa, -.21 * ca, 3.74))
        p_out = Vector((.60 * sa, -.36 * ca, 3.56))
        v_c = p_out - p_in
        lc = v_c.length
        ec3 = v_c.normalized()
        ec1 = Vector((0.0, 0.0, 1.0))
        ec2 = ec3.cross(ec1).normalized()
        ec1 = ec2.cross(ec3).normalized()
        # Layered Pharaoh-gold outer rim + royal lapis-blue inner bead band!
        oriented_prism(torso, SILVER, (p_in + p_out) * .5, ec1, ec2, ec3,
                       [(-lc * .50, .062, .12), (lc * .50, .052, .22)], chamfer_ratio=.16)
        oriented_prism(torso, TEAM, p_in.lerp(p_out, .58) + ec1 * .022, ec1, ec2, ec3,
                       [(-lc * .32, .036, .11), (lc * .32, .034, .17)], chamfer_ratio=.14, level=1)

    # 4. SOLID CONNECTED SHOULDER SOCKETS & CLAVICLE AXLES (x = ±0.42 -> ±0.76, ZERO AIR GAP!)
    for s in (-1, 1):
        # Heavy dark-steel shoulder socket cylinder extending solidly out of upper chest
        torso.rod(DARK,   (s * .42, 0.0, 3.52), (s * .74, 0.0, 3.52), .190, 14, .172)
        torso.rod(STEEL,  (s * .56, 0.0, 3.52), (s * .76, 0.0, 3.52), .140, 12, .135, level=1)
        torso.rod(SILVER, (s * .60, 0.0, 3.52), (s * .68, 0.0, 3.52), .185, 14, .185, level=1)

    # Compact Sleek Empress Thruster Backpack (Back View!)
    slab(torso, BONE,   (0.0, .44, 3.36), (.76, .38, .78), chamfer=.12, taper=(.88, .92))
    slab(torso, SILVER, (0.0, .63, 3.48), (.36, .07, .26), chamfer=.03, level=1)
    for s in (-1, 1):
        torso.rod(DARK, (s * .22, .48, 3.04), (s * .28, .72, 2.74), .15, 10, .12)
        torso.rod(LAMP, (s * .27, .70, 2.78), (s * .29, .74, 2.70), .075, 8, .060, level=0)

    # 5. STRIPED NEMES PHARAOH HEADDRESS & GOLDEN URAEUS CROWN
    build_cleopatra_head(m, torso)

    # 6. ALL 3 ORBITING MECHANICAL ROYAL SCARAB GUARD DRONES (R = 2.22m -> clears scepter cleanly!)
    c_orb = Vector((0.0, .02, 3.92))
    scarab_orbit = m.part('ScarabOrbit', torso, tuple(c_orb))
    R_sc = 2.22
    sc_angles = [35.0, 155.0, 275.0]
    sc_zoffs  = [.46, .24, .38]
    sc_flap_extras = [('skill_1', 6, 30.0), ('skill_2', 7, 34.0)]

    for k, (adeg, z_off) in enumerate(zip(sc_angles, sc_zoffs)):
        ar = radians(adeg)
        px_s = R_sc * cos(ar)
        py_s = c_orb.y + R_sc * sin(ar)
        pz_s = c_orb.z + z_off
        sd = build_scarab_drone(
            m, scarab_orbit, f'ScarabDrone{k}', (px_s, py_s, pz_s),
            yaw_deg=-adeg * .15, sc=.96, flap_clips=sc_flap_extras, with_muzzle=True
        )
        waves(sd, 'idle_loop', 'z', .09 * (1 if k % 2 == 0 else -1))
        waves(sd, 'move_loop', 'z', .12, cycles=2)
        sd.motion('skill_1', 'rx', [(0.00, 0.0), (.18, 16.0), (.82, 16.0), (1.00, 0.0)])
        sd.motion('skill_1', 'y',  [(0.00, 0.0), (.18, -.42), (.82, -.42), (1.00, 0.0)])
        sd.motion('skill_2', 'z',  [(0.00, 0.0), (.16, .34), (.84, .38), (1.00, 0.0)])

    for clip, turns in (('idle_loop', 1), ('move_loop', 1), ('fire_ground', 1),
                        ('fire_air', 1), ('skill_1', 1), ('skill_2', 2),
                        ('fold', 1), ('deploy', 1)):
        scarab_orbit.motion(clip, 'rz', [(i / 16, 360.0 * turns * i / 16) for i in range(17)])

    m.part('ScarabOverdriveOrigin', scarab_orbit, (0.0, .02, 4.00))
    m.part('AirMuzzle', scarab_orbit, (0.0, -.80, 4.20))

    # 7. RIGHT ARM (-X) — CONNECTED SEAMLESSLY AT x = -0.74 + COBRA-HEAD PLASMA SCEPTER!
    sh_r = (-.74, 0.0, 3.52)
    arm_r = m.part('ArmR', torso, sh_r)
    # Solid rotating shoulder ball joint nested inside torso socket + fitted curved pauldron!
    orb(arm_r, DARK, sh_r, .178, 12)
    orb(arm_r, BONE, (-.84, 0.0, 3.58), .225, 14)
    slab(arm_r, BONE,   (-.88, 0.0, 3.58), (.42, .52, .26), rot=(0, 28, 0), chamfer=.10)
    slab(arm_r, SILVER, (-.95, 0.0, 3.47), (.42, .54, .075), rot=(0, 32, 0), chamfer=.025)
    slab(arm_r, TEAM,   (-.86, 0.0, 3.66), (.26, .42, .06), rot=(0, 26, 0), chamfer=.02, level=1)

    p_sh_r = Vector((-.78, 0.0, 3.48))
    p_elb_r = Vector((-.96, .02, 2.94))
    p_wrs_r = Vector((-1.16, -.34, 2.50))
    l_ua_r = (p_elb_r - p_sh_r).length
    e_ux, e_uf, e_ul, _ = build_arm_basis(p_sh_r, p_elb_r, side_s=-1)
    arm_r.rod(DARK, tuple(p_sh_r), tuple(p_elb_r), .098, 10, .090)
    oriented_prism(arm_r, BONE, (p_sh_r + p_elb_r) * .5, e_ux, e_uf, e_ul,
                   [(-l_ua_r * .38, .23, .25), (l_ua_r * .36, .20, .22)], chamfer_ratio=.20)
    arm_r.rod(DARK, (p_elb_r.x - .12, p_elb_r.y, p_elb_r.z),
              (p_elb_r.x + .12, p_elb_r.y, p_elb_r.z), .12, 10, .12)

    v_fa_r = p_wrs_r - p_elb_r
    l_fa_r = v_fa_r.length
    e_fl_r = v_fa_r.normalized()
    e_fu_r = (Vector((0, 0, 1)) - Vector((0, 0, 1)).dot(e_fl_r) * e_fl_r).normalized()
    e_fs_r = e_fu_r.cross(e_fl_r).normalized()
    arm_r.rod(DARK, tuple(p_elb_r), tuple(p_wrs_r), .090, 10, .080)
    oriented_prism(arm_r, BONE, (p_elb_r + p_wrs_r) * .5, e_fs_r, e_fu_r, e_fl_r,
                   [(-l_fa_r * .38, .23, .25), (l_fa_r * .38, .19, .21)], chamfer_ratio=.20)
    oriented_prism(arm_r, SILVER, p_wrs_r - e_fl_r * .05, e_fs_r, e_fu_r, e_fl_r,
                   [(-.045, .23, .25), (.045, .20, .22)], chamfer_ratio=.16)

    sx, sy, sz = p_wrs_r.x, p_wrs_r.y, p_wrs_r.z
    build_sleek_empress_fist(arm_r, sx, sy, sz, side_s=-1)

    cs_piv = m.part('CobraStaffPivot', arm_r, (sx, sy, sz))
    cs_sld = m.part('CobraStaffSlide', cs_piv, (sx, sy, sz))

    p_butt = Vector((sx, sy, sz - 2.42))
    p_col  = Vector((sx, sy, sz + .94))
    cs_sld.rod(DARK,   tuple(p_butt + Vector((0, 0, .24))), tuple(p_col), .038, 10, .044)
    for z_r in (sz - .88, sz - .16, sz + .16, sz + .64):
        cs_sld.rod(SILVER, (sx, sy, z_r - .04), (sx, sy, z_r + .04), .054, 10, .054, level=1)
    cs_sld.rod(SILVER, tuple(p_butt + Vector((0, 0, .20))), tuple(p_butt + Vector((0, 0, .30))),
               .066, 8, .050)
    cs_sld.rod(ACCENT, tuple(p_butt), tuple(p_butt + Vector((0, 0, .22))), .010, 8, .054)
    cs_sld.rod(LAMP,   tuple(p_butt + Vector((0, 0, .04))), tuple(p_butt + Vector((0, 0, .20))),
               .014, 6, .032, level=0)

    p_cobra_muzzle = build_cobra_scepter_head(
        cs_sld, p_col, e_up=(0.0, 0.0, 1.0), face_dir=(-.22, -.98, 0.0), sc=.96
    )

    m.part('CobraBeamMuzzle', cs_sld, tuple(p_cobra_muzzle))
    m.part('GroundMuzzle', cs_sld, tuple(p_cobra_muzzle))

    # 8. LEFT ARM (+X) — CONNECTED SEAMLESSLY AT x = +0.74 + HOLO WRIST & GRACEFUL HAND!
    sh_l = (.74, 0.0, 3.52)
    arm_l = m.part('ArmL', torso, sh_l)
    orb(arm_l, DARK, sh_l, .178, 12)
    orb(arm_l, BONE, (.84, 0.0, 3.58), .225, 14)
    slab(arm_l, BONE,   (.88, 0.0, 3.58), (.42, .52, .26), rot=(0, -28, 0), chamfer=.10)
    slab(arm_l, SILVER, (.95, 0.0, 3.47), (.42, .54, .075), rot=(0, -32, 0), chamfer=.025)
    slab(arm_l, TEAM,   (.86, 0.0, 3.66), (.26, .42, .06), rot=(0, -26, 0), chamfer=.02, level=1)

    p_sh_l = Vector((.78, 0.0, 3.48))
    p_elb_l = Vector((.96, -.02, 2.94))
    p_wrs_l = Vector((1.10, -.18, 2.40))
    l_ua_l = (p_elb_l - p_sh_l).length
    e_ux, e_uf, e_ul, _ = build_arm_basis(p_sh_l, p_elb_l, side_s=1)
    arm_l.rod(DARK, tuple(p_sh_l), tuple(p_elb_l), .098, 10, .090)
    oriented_prism(arm_l, BONE, (p_sh_l + p_elb_l) * .5, e_ux, e_uf, e_ul,
                   [(-l_ua_l * .38, .23, .25), (l_ua_l * .36, .20, .22)], chamfer_ratio=.20)
    arm_l.rod(DARK, (p_elb_l.x - .12, p_elb_l.y, p_elb_l.z),
              (p_elb_l.x + .12, p_elb_l.y, p_elb_l.z), .12, 10, .12)

    l_fa_l = (p_wrs_l - p_elb_l).length
    e_fx, e_ff, e_fl, e_fo = build_arm_basis(p_elb_l, p_wrs_l, side_s=1)
    arm_l.rod(DARK, tuple(p_elb_l), tuple(p_wrs_l), .090, 10, .080)
    p_fa_l = (p_elb_l + p_wrs_l) * .5
    oriented_prism(arm_l, BONE,   p_fa_l, e_fx, e_ff, e_fl,
                   [(-l_fa_l * .38, .23, .25), (l_fa_l * .38, .19, .21)], chamfer_ratio=.20)
    oriented_prism(arm_l, SILVER, p_fa_l + e_fo * .115, e_fx, e_ff, e_fl,
                   [(-l_fa_l * .28, .055, .14), (l_fa_l * .28, .050, .12)], chamfer_ratio=.14, level=1)
    oriented_prism(arm_l, SILVER, p_wrs_l - e_fl * .05, e_fx, e_ff, e_fl,
                   [(-.045, .23, .25), (.045, .20, .22)], chamfer_ratio=.16)
    orb(arm_l, LAMP, tuple(p_fa_l + e_fo * .135), .044, 8)

    p_wh = p_wrs_l + e_fo * .185 - e_fl * .06
    wh_part = m.part('WristHoloGlyph', arm_l, tuple(p_wh))
    oriented_prism(wh_part, ACCENT, p_wh, e_ff, e_fl, e_fo,
                   [(-.012, .20, .22), (.012, .20, .22)], chamfer_ratio=.10)
    orb(wh_part, LAMP, tuple(p_wh + e_fo * .014), .042, 6, level=0)
    waves(wh_part, 'idle_loop', 'x', .015)

    # Refined sculpted feminine left hand (palm + 4 curved fingers + opposing thumb)
    p_hl = p_wrs_l + e_fl * .085
    oriented_prism(arm_l, DARK, p_hl, e_fx, e_ff, e_fl,
                   [(-.072, .078, .135), (.072, .068, .120)], chamfer_ratio=.22)
    oriented_prism(arm_l, BONE, p_hl + e_fo * .032, e_fx, e_ff, e_fl,
                   [(-.062, .042, .122), (.062, .036, .108)], chamfer_ratio=.20)
    for k in range(4):
        sf = -.046 + k * .031
        f0 = p_hl + e_ff * sf + e_fl * .06
        f1 = f0 + e_fl * .075 - e_fo * .012
        f2 = f1 + e_fl * .065 - e_fo * .038
        arm_l.rod(DARK,  tuple(f0), tuple(f1), .017, 5, .015)
        arm_l.rod(STEEL, tuple(f1), tuple(f2), .015, 5, .011, level=1)
    t0 = p_hl + e_ff * .068 - e_fo * .015
    t1 = t0 + e_ff * .055 + e_fl * .055 - e_fo * .030
    arm_l.rod(BONE, tuple(t0), tuple(t1), .020, 5, .014, level=1)

    # --- Nile Empress Combat, Cobra Venom Beam, Scarab Overdrive & Transform Animations ---
    waves(arm_r, 'idle_loop', 'rx', 1.4)
    waves(cs_piv, 'idle_loop', 'rx', -1.4)
    waves(arm_l, 'idle_loop', 'rx', -1.8)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 8), (.50, 0), (.75, -8), (1, 0)])
    cs_piv.motion('move_loop', 'rx', [(0, 0), (.25, -8), (.50, 0), (.75, 8), (1, 0)])
    cs_sld.motion('move_loop', 'z', [(0, .14), (.50, .16), (1, .14)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -12), (.50, 0), (.75, 12), (1, 0)])

    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.20, -48.0), (.70, -46.0), (1.00, 0.0)])
    cs_piv.motion('fire_ground', 'rx', [(0.00, 0.0), (.20, 92.0), (.70, 90.0), (1.00, 0.0)])
    cs_sld.motion('fire_ground', 'z', [(0.00, 0.0), (.20, .32), (.70, .28), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -32.0), (.72, -28.0), (1.00, 0.0)])

    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -68.0), (.76, -64.0), (1.00, 0.0)])
    cs_piv.motion('fire_air', 'rx', [(0.00, 0.0), (.20, 74.0), (.76, 72.0), (1.00, 0.0)])
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -86.0), (.76, -84.0), (1.00, 0.0)])

    arm_r.motion('skill_1', 'rx', [(0.00, 0.0), (.18, -56.0), (.82, -56.0), (1.00, 0.0)])
    cs_piv.motion('skill_1', 'rx', [(0.00, 0.0), (.18, 124.0), (.82, 124.0), (1.00, 0.0)])
    cs_sld.motion('skill_1', 'z', [(0.00, 0.0), (.18, .44), (.82, .44), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.18, -76.0), (.82, -76.0), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rz', [(0.00, 0.0), (.18, -14.0), (.82, -14.0), (1.00, 0.0)])

    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -112.0), (.82, -110.0), (1.00, 0.0)])
    arm_r.motion('skill_2', 'ry', [(0.00, 0.0), (.18, 18.0),   (.82, 18.0),   (1.00, 0.0)])
    cs_piv.motion('skill_2', 'rx', [(0.00, 0.0), (.18, 86.0), (.82, 84.0), (1.00, 0.0)])
    cs_sld.motion('skill_2', 'z', [(0.00, 0.0), (.18, .42), (.82, .44), (1.00, 0.0)])
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -102.0), (.82, -100.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'ry', [(0.00, 0.0), (.18, -22.0),  (.82, -22.0),  (1.00, 0.0)])

    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -6.0), (.78, -14.0), (1.00, -14.0)])
    cs_piv.motion('fold', 'rx', [(0.00, 0.0), (.22, 6.0), (.78, 14.0), (1.00, 14.0)])
    cs_sld.motion('fold', 'z', [(0.00, 0.0), (.18, .18), (.72, 1.04), (1.00, 1.04)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -16.0), (.78, -46.0), (1.00, -46.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -14.0), (.24, -12.0), (.78, -2.0), (1.00, 0.0)])
    cs_piv.motion('deploy', 'rx', [(0.00, 14.0), (.24, 12.0), (.78, 2.0), (1.00, 0.0)])
    cs_sld.motion('deploy', 'z', [(0.00, 1.04), (.22, .98), (.76, .02), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -46.0), (.24, -40.0), (.78, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Cleopatra Titan Assembly
# ---------------------------------------------------------------------------

def build_cleopatra_titan(lod):
    m = Model('CleopatraTitan', 96, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.26))

    build_cleopatra_legs(m, pelvis)
    build_cleopatra_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .026)
    waves(pelvis, 'move_loop', 'z', .052, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.18, -.08), (.82, -.08), (1.00, 0.0)])
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.18, .08), (.82, .08), (1.00, 0.0)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.18), (.72, -1.06), (1.00, -1.06)])
    pelvis.motion('deploy', 'z', [(0.00, -1.06), (.22, -1.00), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='cleopatra',
        build_fn=build_cleopatra_titan,
        theme=CLEO_THEME,
        accent_cfg=CLEO_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )