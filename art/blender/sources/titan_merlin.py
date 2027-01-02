"""Standalone Legendary Titan: 20. Merlin — Arcane Technomancer Titan.
Strictly aligned to '20. MERLIN (ARCANE TECHNOMANCER TITAN)' hero & 3-view turnaround sheet.
Signature Arcane Technomancer Craft, Atomic Crystal Staff & Counter-Rotating Rune Matrix:
  - Hooded Sage Technomancer Head ('Head'): pointed alabaster-white wizard hood with royal
    gold brow peak & mantle drape, shadowed mechanical sage face with blazing cyan eyes, and
    a layered pointed white-silver wizard beard + mustache.
  - Counter-Rotating Double Arcane Rune Halo ('BackRuneHalo' -> 'OuterRuneRing' + 'InnerRuneRing'):
      * Positioned cleanly behind the thruster backpack (y = +1.00m, z = 3.94m, R = 1.46m):
        Outer ring carries 8 glowing circular rune medallions with geometric arcane glyphs
        rotating +360° continuously; Inner ring carries a glowing 6-point hexagram matrix
        counter-rotating -360° continuously across ALL clips (surging to +720° / -1080° in
        'skill_2' Rune Matrix Field)!
  - Arcane Crystal Atom Staff ('ArmR' -> 'ArcaneStaffPivot' -> 'ArcaneStaffSlide' -> 'StaffAtomCore'):
      * Sculpted 5-finger gauntlet permanently anchored to 'ArmR' (zero wrist detachment).
      * Dark circuit-inlaid haft, bronze ferrule (z = 0.06m), twin curved cyan neck conduits,
        ornate golden twin-pronged sunburst cradle enclosing a continuously spinning 3-ring
        glowing cyan Atomic Crystal Core!
  - Open Left Casting Palm & Floating Hexagonal Rune Matrix ('ArmL' -> 'HandRuneMatrix'):
      * 5-finger cupped open palm cradling a continuously spinning cyan hexagonal Star-of-Runes
        projector!
  - Dedicated Skill Clips:
      * 'skill_1' (merlin_arcane_bolt)       : Levels Crystal Staff dead-ahead firing Arcane Bolt!
      * 'skill_2' (merlin_rune_matrix_field) : Raises Staff & Left Palm while BackRuneHalo surges!
      * 'fold' / 'deploy'                    : Deep crouch transform (staff slides cleanly up).
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.56m wizard hood, ~5.40m back rune apex).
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

# Arcane Technomancer palette: alabaster white, astral royal blue, antique Camelot gold & cyan
MERLIN_THEME = {
    'ink': (.010, .015, .026),
    'dark': (.046, .062, .096),
    'steel': (.20, .26, .35),
    'silver': (.85, .71, .37),   # Rich antique Camelot gold for staff cradle, hood trim & runes
    'bone': (.91, .93, .96),
    'team': (.09, .34, .82),     # Astral royal blue mantle & robe lining
    'lamp': (.18, .96, 1.0),
}
# 4th material slot: radiant translucent cyan arcane plasma for Rune Circles, Atom Core & Matrix!
MERLIN_PLASMA = {
    'name': 'BS_MerlinPlasma',
    'color': (.20, .95, 1.0),
    'metal': .05,
    'rough': .06,
    'alpha': .52,
    'emission': 3.8,
}
REF_IMAGE = 'Gemini_Generated_Image_fc7872c1d0779294.png'

# Dedicated Titan skill clips matching merlin_arcane_bolt & merlin_rune_matrix_field
EXTRA_CLIPS = {
    'skill_1': (236, 44),   # Arcane Bolt: levels crystal staff dead-ahead & blasts arcane orb!
    'skill_2': (288, 52),   # Rune Matrix Field: raises staff & palm as back rune halo overdrives!
}


# ---------------------------------------------------------------------------
# Reusable Atomic Crystal Orb, Staff Cradle & Double Rune Circles (Shared w/ HQ)
# ---------------------------------------------------------------------------

def build_arcane_atom_orb(part, center, radius=.26, sc=1.0):
    """Build Merlin's iconic 3-Ring Spinning Cyan Atomic/Astral Crystal Orb (Staff & HQ!)."""
    c = Vector(center)
    r = radius * sc
    # Bright glowing cyan crystal core + translucent plasma aura sphere
    orb(part, LAMP,   tuple(c), r * .44, 12)
    orb(part, ACCENT, tuple(c), r * .72, 14)

    # 3 Intersecting Tilted Translucent Cyan Electron/Astral Orbital Rings!
    ring_tilts = [(32.0, 0.0), (-32.0, 60.0), (58.0, -55.0)]
    n_seg = 16
    for tx_d, tz_d in ring_tilts:
        tx, tz = radians(tx_d), radians(tz_d)
        pts = []
        for k in range(n_seg + 1):
            a = k * (2.0 * pi / n_seg)
            # Ellipse slightly elongated for crisp atomic energy look
            lx = r * 1.15 * cos(a)
            ly = r * .78 * sin(a)
            # Tilt around X then Z
            y1 = ly * cos(tx)
            z1 = ly * sin(tx)
            wx = lx * cos(tz) - y1 * sin(tz)
            wy = lx * sin(tz) + y1 * cos(tz)
            pts.append(c + Vector((wx, wy, z1)))
        for p0, p1 in zip(pts, pts[1:]):
            part.rod(LAMP,   tuple(p0), tuple(p1), .016 * sc, 5, .016 * sc, level=1)
            part.rod(ACCENT, tuple(p0), tuple(p1), .030 * sc, 5, .030 * sc, level=0)


def build_arcane_staff_cradle(part, p_neck, e_up=(0.0, 0.0, 1.0), face_dir=(0.0, -1.0, 0.0), sc=1.0):
    """Build Merlin's Ornate Golden Twin-Pronged Sunburst Staff Cradle (Shared w/ HQ Orrery!).
    Returns p_orb_center world Vector.
    """
    c = Vector(p_neck)
    e3 = Vector(e_up).normalized()
    fd = Vector(face_dir)
    ef = (fd - fd.dot(e3) * e3).normalized()
    es = e3.cross(ef).normalized()  # Strictly right-handed: (ef, es, e3) -> ef × es == +e3!

    def pt(df, ds, du):
        return c + ef * (df * sc) + es * (ds * sc) + e3 * (du * sc)

    # Ornate dark-and-gold neck housing + twin curved glowing cyan energy conduit loops!
    part.rod(STEEL,  tuple(pt(0, 0, -.26)), tuple(pt(0, 0, .06)), .085 * sc, 10, .095 * sc)
    part.rod(LAMP,   tuple(pt(0, 0, -.22)), tuple(pt(0, 0, .00)), .092 * sc, 8, .092 * sc, level=1)
    for s in (-1, 1):
        u_pts = [pt(0, s * .07, -.20), pt(0, s * .19, -.10),
                 pt(0, s * .19,  .06), pt(0, s * .09,  .12)]
        for ua, ub in zip(u_pts, u_pts[1:]):
            part.rod(LAMP, tuple(ua), tuple(ub), .022 * sc, 6, .022 * sc, level=1)

    # Lower Golden Diamond Medallion & Cyan Gem right beneath the orbital cradle!
    oriented_prism(part, SILVER, pt(0, 0, .16), ef, es, e3,
                   [(-.12 * sc, .11 * sc, .14 * sc), (0.0, .13 * sc, .22 * sc),
                    (.12 * sc, .09 * sc, .12 * sc)], chamfer_ratio=.18)
    orb(part, LAMP, tuple(pt(.06, 0, .16)), .052 * sc, 8)
    orb(part, LAMP, tuple(pt(-.06, 0, .16)), .052 * sc, 8, level=1)

    # Ornate Golden Crescent-Star Ring Cradle + 2 Tall Top Prongs + 4 Radial Sunburst Spikes!
    p_orb = pt(0, 0, .58)
    r_cr = .34 * sc
    # Open-top golden U-crescent ring (spans from -152° around bottom to +152°!)
    n_arc = 14
    for k in range(n_arc):
        a0 = radians(-152.0 + k * (304.0 / n_arc))
        a1 = radians(-152.0 + (k + 1) * (304.0 / n_arc))
        q0 = p_orb + (es * sin(a0) - e3 * cos(a0)) * r_cr
        q1 = p_orb + (es * sin(a1) - e3 * cos(a1)) * r_cr
        part.rod(SILVER, tuple(q0), tuple(q1), .054 * sc, 8, .054 * sc)
        part.rod(DARK,   tuple(q0), tuple(q1), .036 * sc, 6, .036 * sc, level=1)

    # Twin Tall Sharp Golden Upper Crown Prongs (Detail Bottom Right!)
    for s in (-1, 1):
        p_t0 = p_orb + (es * sin(radians(s * 150.0)) - e3 * cos(radians(s * 150.0))) * r_cr
        p_t1 = p_t0 + e3 * (.34 * sc) - es * (s * .03 * sc)
        part.rod(SILVER, tuple(p_t0), tuple(p_t1), .056 * sc, 6, .012 * sc)
        # 2 Outer Flared Golden Sunburst Spikes per side!
        for a_sp in (54.0, 108.0):
            ar = radians(s * a_sp)
            u_r = es * sin(ar) - e3 * cos(ar)
            part.rod(SILVER, tuple(p_orb + u_r * (r_cr * .92)),
                     tuple(p_orb + u_r * (r_cr + .17 * sc)), .046 * sc, 6, .010 * sc, level=1)

    return p_orb


def build_rune_ring_geometry(part, center, normal_dir, r_outer=1.46, r_inner=1.02,
                             mode='outer', sc=1.0):
    """Build crisp 3D holographic cyan Arcane Rune Circles (Shared across Titan & HQ!).
    mode='outer': double perimeter circle + 8 circular rune medallions + glyph ticks.
    mode='inner': double inner circle + glowing 6-point hexagram + translucent plasma web.
    """
    c = Vector(center)
    en = Vector(normal_dir).normalized()
    uh = Vector((0.0, 0.0, 1.0)) if abs(en.z) < .9 else Vector((0.0, -1.0, 0.0))
    e1 = uh.cross(en).normalized()
    e2 = en.cross(e1).normalized()

    def _circle(rad, r_th, n_s=28, mat=LAMP, lvl=2, z_off=0.0):
        for k in range(n_s):
            a0 = k * (2.0 * pi / n_s)
            a1 = (k + 1) * (2.0 * pi / n_s)
            p0 = c + en * (z_off * sc) + (e1 * cos(a0) + e2 * sin(a0)) * (rad * sc)
            p1 = c + en * (z_off * sc) + (e1 * cos(a1) + e2 * sin(a1)) * (rad * sc)
            part.rod(mat, tuple(p0), tuple(p1), r_th * sc, 5, r_th * sc, level=lvl)

    if mode == 'outer':
        _circle(r_outer,        .020, 32, LAMP,   2)
        _circle(r_outer,        .034, 32, ACCENT, 1)
        _circle(r_outer * .88,  .014, 32, LAMP,   1)
        # 24 glowing radial ancient rune strokes tucked cleanly between outer twin rings!
        for k in range(24):
            a = k * (2.0 * pi / 24.0)
            u = e1 * cos(a) + e2 * sin(a)
            part.rod(LAMP, tuple(c + u * (r_outer * .89 * sc)),
                     tuple(c + u * (r_outer * .99 * sc)), .009 * sc, 4, .009 * sc, level=0)

        # 8 Iconic Glowing Circular Rune Medallions orbiting the outer ring (Hero & Detail Art!)
        for k in range(8):
            a = k * (2.0 * pi / 8.0)
            cm = c + (e1 * cos(a) + e2 * sin(a)) * (r_outer * 1.02 * sc)
            rm = .21 * sc
            part.rod(ACCENT, tuple(cm - en * (.009 * sc)), tuple(cm + en * (.009 * sc)), rm, 12, rm)
            # Medallion outer ring
            for j in range(12):
                b0, b1 = j * (2.0 * pi / 12.0), (j + 1) * (2.0 * pi / 12.0)
                q0 = cm + (e1 * cos(b0) + e2 * sin(b0)) * rm
                q1 = cm + (e1 * cos(b1) + e2 * sin(b1)) * rm
                part.rod(LAMP, tuple(q0), tuple(q1), .012 * sc, 4, .012 * sc, level=1)
            # Crisp alternating geometric rune glyph inside each medallion (triangle / diamond / square!)
            n_g = 3 if k % 3 == 0 else 4
            rot_g = pi / 4.0 if k % 3 == 2 else 0.0
            g_pts = [cm + (e1 * cos(rot_g + j * 2.0 * pi / n_g) +
                           e2 * sin(rot_g + j * 2.0 * pi / n_g)) * (rm * .68) for j in range(n_g)]
            for ga, gb in zip(g_pts, g_pts[1:] + g_pts[:1]):
                part.rod(LAMP, tuple(ga), tuple(gb), .010 * sc, 4, .010 * sc, level=0)

    elif mode == 'inner':
        _circle(r_inner,       .018, 24, LAMP,   2)
        _circle(r_inner,       .032, 24, ACCENT, 1)
        _circle(r_inner * .84, .012, 24, LAMP,   1)
        # Glowing 6-Point Star / Hexagram (2 overlapping equilateral arcane triangles!)
        for off_a in (0.0, pi / 3.0):
            tri = [c + (e1 * cos(off_a + j * 2.0 * pi / 3.0) +
                        e2 * sin(off_a + j * 2.0 * pi / 3.0)) * (r_inner * .98 * sc) for j in range(3)]
            for ta, tb in zip(tri, tri[1:] + tri[:1]):
                part.rod(LAMP,   tuple(ta), tuple(tb), .014 * sc, 5, .014 * sc, level=1)
                part.rod(ACCENT, tuple(ta), tuple(tb), .026 * sc, 5, .026 * sc, level=0)
        # Subtle translucent arcane core disc at very center
        part.rod(ACCENT, tuple(c - en * (.008 * sc)), tuple(c + en * (.008 * sc)),
                 r_inner * .42 * sc, 6, r_inner * .42 * sc, level=1)


def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for downward arm segments."""
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_sculpted_fist(part, hx, hy, hz, side_s=-1):
    """Build a sculpted heavy armored right fist gripping the Arcane Staff."""
    slab(part, DARK, (hx + side_s * .038, hy + .016, hz), (.076, .136, .154), chamfer=.026)
    slab(part, BONE, (hx + side_s * .064, hy + .018, hz + .01), (.046, .122, .136), chamfer=.020)
    for k in range(4):
        fz = hz - .052 + k * .035
        slab(part, DARK, (hx, hy - .056, fz), (.128, .046, .029), chamfer=.008)
        slab(part, STEEL, (hx - side_s * .046, hy - .014, fz), (.040, .084, .025), chamfer=.006, level=1)
    slab(part, DARK, (hx - side_s * .034, hy - .036, hz + .068), (.094, .056, .034),
         rot=(0, side_s * 16, 0), chamfer=.009)
    slab(part, BONE, (hx + side_s * .016, hy - .048, hz + .072), (.050, .032, .028),
         rot=(0, side_s * 16, 0), chamfer=.007, level=1)


def build_open_casting_palm(part, p_wrs):
    """Build Merlin's Sculpted 5-Finger OPEN LEFT PALM cupped upward under the Hex Rune Matrix."""
    px, py, pz = p_wrs.x, p_wrs.y, p_wrs.z
    slab(part, DARK, (px + .06, py - .08, pz - .02), (.17, .19, .072), rot=(12, 0, -14), chamfer=.022)
    slab(part, BONE, (px + .06, py - .08, pz - .05), (.15, .17, .045), rot=(12, 0, -14), chamfer=.016, level=1)
    orb(part, LAMP,  (px + .07, py - .09, pz + .018), .048, 8)
    for dx_f, dy_f in ((-.065, -.15), (-.020, -.18), (.028, -.18), (.072, -.15)):
        f0 = Vector((px + .06 + dx_f, py - .08 + dy_f * .55, pz - .01))
        f1 = f0 + Vector((dx_f * .45, -.085, .045))
        f2 = f1 + Vector((dx_f * .22, -.045, .078))
        part.rod(DARK,  tuple(f0), tuple(f1), .019, 6, .017)
        part.rod(STEEL, tuple(f1), tuple(f2), .017, 6, .013, level=1)
    t0 = Vector((px - .02, py - .06, pz))
    t1 = t0 + Vector((-.075, -.055, .055))
    t2 = t1 + Vector((-.035, -.045, .062))
    part.rod(DARK,  tuple(t0), tuple(t1), .022, 6, .019)
    part.rod(STEEL, tuple(t1), tuple(t2), .019, 6, .014, level=1)


# ---------------------------------------------------------------------------
# 1. Hooded Wizard Sage Head ('Head' — Pointed Gold-Trimmed Hood + White Beard!)
# ---------------------------------------------------------------------------

def build_merlin_head(m, torso):
    """Build Merlin's Iconic Pointed White Wizard Hood, Glowing Cyan Eyes & Layered Sage Beard."""
    head = m.part('Head', torso, (0.0, 0.0, 3.84))
    head.rod(DARK, (0.0, .01, 3.70), (0.0, .01, 4.00), .185, 10, .165)

    # 1. Shadowed Inner Mechanical Sage Face, Blazing Cyan Eyes & Layered Pointed Beard!
    slab(head, INK,  (0.0, -.04, 4.14), (.34, .34, .36), chamfer=.09)
    slab(head, BONE, (0.0, -.12, 4.15), (.28, .22, .26), chamfer=.07, taper=(.84, .88))
    slab(head, BONE, (0.0, -.23, 4.13), (.050, .07, .12), rot=(8, 0, 0),
         chamfer=.014, taper=(.56, .76))

    # Fierce Glowing Cyan Arcane Sage Eyes recessed cleanly inside the wizard hood!
    for s in (-1, 1):
        p_e0 = Vector((s * .022, -.235, 4.175))
        p_e1 = Vector((s * .148, -.195, 4.210))
        v_e = p_e1 - p_e0
        e_e3 = v_e.normalized()
        e_e1 = Vector((0.0, -1.0, 0.0))
        e_e2 = e_e3.cross(e_e1).normalized()
        if e_e2.z < 0:
            e_e2 = -e_e2
            e_e1 = -e_e1
        oriented_prism(head, LAMP, (p_e0 + p_e1) * .5, e_e1, e_e2, e_e3,
                       [(-v_e.length * .50, .040, .042), (v_e.length * .50, .028, .014)],
                       chamfer_ratio=.14)

    # Sculpted Layered Metallic White-Silver Wizard Beard & Mustache (Detail Middle Right!)
    slab(head, BONE,  (0.0, -.20, 3.98), (.24, .18, .24), rot=(-10, 0, 0),
         chamfer=.055, taper=(.68, .80))
    slab(head, BONE,  (0.0, -.25, 3.84), (.16, .12, .22), rot=(-14, 0, 0),
         chamfer=.045, taper=(.30, .68))
    for s in (-1, 1):
        slab(head, BONE,  (s * .078, -.235, 4.05), (.13, .08, .072),
             rot=(-6, s * 20, -s * 22), chamfer=.02)
        slab(head, STEEL, (s * .065, -.225, 3.92), (.045, .08, .18),
             rot=(-12, -s * 8, 0), chamfer=.012, level=1)

    # 2. ICONIC POINTED WHITE WIZARD HOOD WITH GOLDEN PEAKED BROW BORDER (Front, Side & Back!)
    # Sculpted outer hood shell sweeping back to a dramatic pointed cowl & royal-blue inner lining!
    slab(head, BONE,   (0.0, .10, 4.24), (.54, .56, .48), rot=(-10, 0, 0),
         chamfer=.16, taper=(.68, .76))
    # Pointed upper wizard hood peak rising gracefully to z = 4.58m!
    slab(head, BONE,   (0.0, .04, 4.46), (.34, .46, .28), rot=(-14, 0, 0),
         chamfer=.10, taper=(.20, .48))
    # Rear draped hood tail settling seamlessly onto the blue shoulder mantle (Back View!)
    slab(head, BONE,   (0.0, .30, 4.00), (.58, .24, .44), rot=(22, 0, 0),
         chamfer=.10, taper=(1.14, .88))
    # Swept Side Hood Cheeks framing the shadowed face & beard
    for s in (-1, 1):
        slab(head, BONE,   (s * .23, -.06, 4.14), (.12, .34, .44),
             rot=(4, -s * 16, -s * 12), chamfer=.05, taper=(.78, .86))
        slab(head, TEAM,   (s * .19, -.08, 4.12), (.07, .28, .38),
             rot=(4, -s * 14, -s * 12), chamfer=.03, level=1)
        # Continuous Royal-Gold Wizard Hood Front Trim Arch sweeping from peak down to collar!
        h0 = Vector((0.0, -.21, 4.44))
        h1 = Vector((s * .20, -.22, 4.28))
        h2 = Vector((s * .27, -.16, 4.04))
        h3 = Vector((s * .24, -.12, 3.84))
        for ha, hb in zip((h0, h1, h2), (h1, h2, h3)):
            head.rod(SILVER, tuple(ha), tuple(hb), .036, 8, .034)
    # Central Golden Forehead Diamond Crest at the apex of the hood arch (Hero Art!)
    slab(head, SILVER, (0.0, -.22, 4.40), (.15, .08, .18), rot=(-14, 0, 0),
         chamfer=.03, taper=(.38, .72))

    waves(head, 'idle_loop', 'rz', 4.5)
    head.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -10.0), (.82, -10.0), (1.00, 0.0)])
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Flowing Wizard Robes, Rune-Trimmed Coat Panels & Armored Greaves
# ---------------------------------------------------------------------------

def build_merlin_legs(m, pelvis):
    """Build Merlin's gilded V-belt, pointed front tabard, flowing wizard robes & armored greaves."""
    slab(pelvis, DARK,   (0.0, 0.0, 2.26), (.90, .64, .40), chamfer=.10)
    slab(pelvis, BONE,   (0.0, -.24, 2.24), (.44, .32, .44), chamfer=.09, taper=(.74, .82))
    # V-Shaped Golden Technomancer Belt & Glowing Cyan Diamond Buckle!
    for s in (-1, 1):
        slab(pelvis, SILVER, (s * .24, -.30, 2.38), (.46, .16, .11),
             rot=(0, s * 18, -s * 14), chamfer=.03)
    slab(pelvis, SILVER, (0.0, -.37, 2.28), (.26, .14, .26), chamfer=.05)
    orb(pelvis, LAMP,    (0.0, -.43, 2.28), .072, 10)

    # 1. Long Pointed White & Gold Front Wizard Apron Tabard ('FrontTabard')!
    tab = m.part('FrontTabard', pelvis, (0.0, -.32, 2.18))
    slab(tab, BONE,   (0.0, -.35, 1.56), (.40, .062, 1.24), rot=(-9, 0, 0),
         chamfer=.035, taper=(.38, .82))
    slab(tab, SILVER, (0.0, -.375, 1.12), (.26, .068, .28), rot=(-9, 0, 0),
         chamfer=.02, taper=(.28, .76), level=1)
    waves(tab, 'move_loop', 'rx', -10.0, cycles=2)
    tab.motion('fold', 'rx', [(0.00, 0.0), (.72, -26.0), (1.00, -26.0)])
    tab.motion('deploy', 'rx', [(0.00, -26.0), (.72, 0.0), (1.00, 0.0)])

    # 2. Flowing Alabaster-White & Royal-Blue Rune-Trimmed Wizard Robe Skirt ('RobeBack', 'RobePanelL/R')!
    rb = m.part('RobeBack', pelvis, (0.0, .30, 2.24))
    slab(rb, BONE,   (0.0, .54, 1.44), (1.16, .072, 1.66), rot=(15, 0, 0),
         chamfer=.035, taper=(1.44, .88))
    slab(rb, TEAM,   (0.0, .50, 1.50), (1.08, .055, 1.52), rot=(15, 0, 0),
         chamfer=.03, taper=(1.40, .88), level=1)
    slab(rb, TEAM,   (0.0, .52, 1.98), (.50, .080, .62), rot=(15, 0, 0),
         chamfer=.03, taper=(.66, .86), level=1)
    slab(rb, SILVER, (0.0, .74, .68),  (1.58, .078, .085), rot=(15, 0, 0), chamfer=.02, level=1)
    waves(rb, 'idle_loop', 'rx', 2.4)
    waves(rb, 'move_loop', 'rx', 10.0, cycles=2)
    rb.motion('skill_2', 'rx', [(0.00, 0.0), (.18, 16.0), (.82, 18.0), (1.00, 0.0)])
    rb.motion('fold', 'rx', [(0.00, 0.0), (.72, 24.0), (1.00, 24.0)])
    rb.motion('deploy', 'rx', [(0.00, 24.0), (.72, 0.0), (1.00, 0.0)])

    for s, tag in ((-1, 'R'), (1, 'L')):
        rp = m.part('RobePanel' + tag, pelvis, (s * .44, -.10, 2.24))
        slab(rp, BONE,   (s * .74, .06, 1.44), (.072, .86, 1.66),
             rot=(10, -s * 22, -s * 22), chamfer=.035, taper=(.94, 1.30))
        slab(rp, TEAM,   (s * .70, .04, 1.46), (.054, .78, 1.56),
             rot=(10, -s * 22, -s * 22), chamfer=.025, taper=(.94, 1.26), level=1)
        # Glowing cyan arcane rune border strip running along the front hem of the wizard robe!
        slab(rp, SILVER, (s * .94, .10, .70), (.080, 1.04, .075),
             rot=(10, -s * 22, -s * 22), chamfer=.015, level=1)
        rp.rod(LAMP, (s * .50, -.26, 2.02), (s * .82, -.28, .76), .016, 5, .016, level=0)
        waves(rp, 'idle_loop', 'ry', -s * 2.2)
        waves(rp, 'move_loop', 'rx', 9.0, cycles=2)
        rp.motion('skill_2', 'ry', [(0.00, 0.0), (.18, -s * 14.0), (.82, -s * 16.0), (1.00, 0.0)])
        rp.motion('fold', 'ry', [(0.00, 0.0), (.72, -s * 18.0), (1.00, -s * 18.0)])
        rp.motion('deploy', 'ry', [(0.00, -s * 18.0), (.72, 0.0), (1.00, 0.0)])

    # 3. Sleek Armored Technomancer Legs planted flush at z = 0.00m
    for s, label, phase in ((-1, 'R', 0.0), (1, 'L', .5)):
        hx, kx, fx = s * .46, s * .54, s * .62

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.16))
        hip.rod(DARK, (hx, 0.0, 2.16), (kx, -.04, 1.24), .21, 10, .19)
        p_th = Vector(((hx + kx) * .5, -.02, 1.70))
        slab(hip, BONE, (p_th.x + s * .02, -.04, 1.72), (.48, .56, .90),
             rot=(2, -s * 5, 0), chamfer=.13, taper=(.84, .88))

        knee = m.part('Knee' + label, hip, (kx, -.04, 1.24))
        knee.rod(DARK, (kx - .20, -.02, 1.24), (kx + .20, -.02, 1.24), .20, 10, .20)
        slab(knee, BONE,   (kx, -.30, 1.26), (.40, .24, .46), chamfer=.08, taper=(.70, .84))
        slab(knee, SILVER, (kx, -.34, 1.08), (.30, .12, .12), chamfer=.03, level=1)

        knee.rod(DARK, (kx, 0.0, 1.20), (fx, .02, .24), .20, 10, .18)
        p_sh = Vector(((kx + fx) * .5, -.01, .72))
        slab(knee, BONE,   (p_sh.x + s * .02, -.02, .72), (.48, .56, .90),
             rot=(-2, -s * 4, 0), chamfer=.12, taper=(.82, .86))
        slab(knee, SILVER, (p_sh.x, -.26, .86), (.20, .08, .28), chamfer=.03, level=1)
        slab(knee, BONE,   (fx, -.02, .34), (.54, .56, .22), chamfer=.07, taper=(1.06, 1.06), level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .24))
        f_yaw = -s * 10.0
        slab(foot, BONE,  (fx, -.06, .18), (.48, .64, .24), rot=(0, 0, f_yaw), chamfer=.07)
        slab(foot, STEEL, (fx, -.34, .14), (.40, .34, .16), rot=(0, 0, f_yaw), chamfer=.05, taper=(.76, .84))
        slab(foot, DARK,  (fx, .20, .10),  (.40, .36, .20), rot=(0, 0, f_yaw), chamfer=.04)
        slab(foot, DARK,  (fx, -.38, .07), (.44, .34, .14), rot=(0, 0, f_yaw), chamfer=.04, level=1)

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
# 3. Upper Body: Technomancer Cuirass, Back Rune Halo, Crystal Staff & Matrix
# ---------------------------------------------------------------------------

def build_merlin_upper_body(m, pelvis):
    """Build Cuirass, Wizard Hood, Counter-Rotating Back Rune Halo, Crystal Staff & Left Matrix."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.46))

    # 1. ARCANE TECHNOMANCER CUIRASS, ROYAL-BLUE SHOULDER MANTLE & THRUSTER BACKPACK!
    slab(torso, DARK, (0.0, 0.0, 2.74), (.78, .58, .56), chamfer=.09)
    for k in range(3):
        slab(torso, BONE, (0.0, -.26, 2.56 + k * .14), (.44 + k * .08, .17, .11),
             chamfer=.035, level=1)
    slab(torso, DARK,   (0.0, .02, 3.38), (1.34, .88, .86), chamfer=.16)
    slab(torso, BONE,   (0.0, -.04, 3.42), (1.46, .94, .90), chamfer=.19, taper=(1.10, .92))
    # Royal-blue wizard mantle draped across upper collarbone & shoulders
    slab(torso, TEAM,   (0.0, .00, 3.82), (1.36, .84, .22), chamfer=.11)
    for s in (-1, 1):
        slab(torso, BONE,   (s * .46, -.40, 3.46), (.54, .28, .50),
             rot=(-8, -s * 12, -s * 14), chamfer=.09)
        # Golden filigree chest rune bands & twin circular blue-and-gold clavicle medallions!
        slab(torso, SILVER, (s * .38, -.49, 3.52), (.32, .05, .05),
             rot=(0, -s * 20, -s * 14), level=1)
        slab(torso, LAMP,   (s * .30, -.36, 2.86), (.06, .04, .22),
             rot=(0, s * 14, 0), level=0)
        torso.rod(SILVER, (s * .52, -.42, 3.68), (s * .52, -.51, 3.68), .12, 12, .11)
        torso.rod(TEAM,   (s * .52, -.46, 3.68), (s * .52, -.53, 3.68), .075, 10, .070, level=1)
        # Solid shoulder connection axles bridging torso -> ArmR/ArmL (ZERO air gap!)
        torso.rod(DARK,   (s * .56, 0.0, 3.58), (s * .96, 0.0, 3.58), .185, 12, .165)

    # Central Glowing Cyan Arcane Reactor Core with 4 Golden Clamp Spokes
    torso.rod(DARK,   (0.0, -.44, 3.42), (0.0, -.57, 3.42), .28, 16, .26)
    torso.rod(SILVER, (0.0, -.48, 3.42), (0.0, -.59, 3.42), .24, 16, .22)
    orb(torso, LAMP,  (0.0, -.58, 3.42), .19, 14)

    # Rear Armored Technomancer Thruster Backpack (Back View!)
    slab(torso, BONE,   (0.0, .60, 3.38), (.98, .48, .92), chamfer=.12, taper=(.88, .92))
    slab(torso, SILVER, (0.0, .83, 3.52), (.48, .08, .34), chamfer=.04, level=1)
    for s in (-1, 1):
        torso.rod(DARK, (s * .28, .64, 3.04), (s * .34, .88, 2.72), .19, 10, .15)
        torso.rod(LAMP, (s * .33, .86, 2.76), (s * .35, .90, 2.68), .09, 8, .072, level=0)

    # 2. HOODED WIZARD SAGE HEAD
    build_merlin_head(m, torso)

    # 3. GIANT COUNTER-ROTATING DOUBLE ARCANE RUNE HALO BEHIND BACK ('BackRuneHalo')!
    # Cleared behind backpack at y = +1.00m, z = 3.94m -> zero clipping in any pose!
    c_halo = Vector((0.0, 1.00, 3.94))
    halo_root = m.part('BackRuneHalo', torso, tuple(c_halo))

    outer_ring = m.part('OuterRuneRing', halo_root, tuple(c_halo))
    build_rune_ring_geometry(outer_ring, c_halo, normal_dir=(0.0, -1.0, 0.0),
                             r_outer=1.46, r_inner=1.02, mode='outer', sc=1.0)

    inner_ring = m.part('InnerRuneRing', halo_root, tuple(c_halo))
    build_rune_ring_geometry(inner_ring, c_halo, normal_dir=(0.0, -1.0, 0.0),
                             r_outer=1.46, r_inner=1.02, mode='inner', sc=1.0)

    # Smooth Counter-Rotation across ALL clips (+1/-1 normal; +2/-3 overdrive in 'skill_2'!)
    for clip, t_out, t_in in (('idle_loop', 1, -1), ('move_loop', 1, -1),
                              ('fire_ground', 1, -2), ('fire_air', 2, -2),
                              ('skill_1', 2, -2), ('skill_2', 2, -3),
                              ('fold', 1, -1), ('deploy', 1, -1)):
        outer_ring.motion(clip, 'ry', [(i / 16, 360.0 * t_out * i / 16) for i in range(17)])
        inner_ring.motion(clip, 'ry', [(i / 16, 360.0 * t_in  * i / 16) for i in range(17)])

    # In 'skill_2' (Rune Matrix Field), the giant back rune halo elevates & surges forward!
    waves(halo_root, 'idle_loop', 'z', .028)
    halo_root.motion('skill_2', 'z', [(0.00, 0.0), (.18, .32), (.82, .36), (1.00, 0.0)])
    halo_root.motion('skill_2', 'y', [(0.00, 0.0), (.18, -.22), (.82, -.24), (1.00, 0.0)])

    m.part('RuneFieldOrigin', halo_root, (0.0, .96, 4.10))
    m.part('AirMuzzle', halo_root, (0.0, .96, 4.10))

    # 4. RIGHT ARM (-X) + CONNECTED PAULDRON + ARCANE CRYSTAL ATOM STAFF!
    sh_r = (-.96, 0.0, 3.58)
    arm_r = m.part('ArmR', torso, sh_r)
    orb(arm_r, DARK, sh_r, .20, 12)
    slab(arm_r, BONE,   (-1.16, 0.0, 3.68), (.62, .76, .34), rot=(0, 22, 0), chamfer=.12)
    slab(arm_r, SILVER, (-1.24, 0.0, 3.56), (.60, .76, .09), rot=(0, 26, 0), chamfer=.03)
    slab(arm_r, TEAM,   (-1.04, 0.0, 3.80), (.32, .68, .12), rot=(0, 18, 0), chamfer=.04, level=1)

    p_sh_r  = Vector((-1.00, 0.0, 3.52))
    p_elb_r = Vector((-1.22, .02, 2.94))
    p_wrs_r = Vector((-1.38, -.36, 2.50))
    l_ua_r = (p_elb_r - p_sh_r).length
    e_ux, e_uf, e_ul, _ = build_arm_basis(p_sh_r, p_elb_r, side_s=-1)
    arm_r.rod(DARK, tuple(p_sh_r), tuple(p_elb_r), .12, 10, .11)
    oriented_prism(arm_r, BONE, (p_sh_r + p_elb_r) * .5, e_ux, e_uf, e_ul,
                   [(-l_ua_r * .36, .32, .34), (l_ua_r * .34, .28, .30)], chamfer_ratio=.18)
    arm_r.rod(DARK, (p_elb_r.x - .15, p_elb_r.y, p_elb_r.z),
              (p_elb_r.x + .15, p_elb_r.y, p_elb_r.z), .15, 12, .15)

    v_fa_r = p_wrs_r - p_elb_r
    l_fa_r = v_fa_r.length
    e_fl_r = v_fa_r.normalized()
    e_fu_r = (Vector((0, 0, 1)) - Vector((0, 0, 1)).dot(e_fl_r) * e_fl_r).normalized()
    e_fs_r = e_fu_r.cross(e_fl_r).normalized()
    arm_r.rod(DARK, tuple(p_elb_r), tuple(p_wrs_r), .115, 10, .105)
    oriented_prism(arm_r, BONE, (p_elb_r + p_wrs_r) * .5, e_fs_r, e_fu_r, e_fl_r,
                   [(-l_fa_r * .36, .32, .34), (l_fa_r * .36, .28, .30)], chamfer_ratio=.18)
    oriented_prism(arm_r, SILVER, p_wrs_r - e_fl_r * .05, e_fs_r, e_fu_r, e_fl_r,
                   [(-.045, .30, .32), (.045, .26, .28)], chamfer_ratio=.16)

    sx, sy, sz = p_wrs_r.x, p_wrs_r.y, p_wrs_r.z
    build_sculpted_fist(arm_r, sx, sy, sz, side_s=-1)

    # TWO-STAGE ARCANE CRYSTAL ATOM STAFF ('ArcaneStaffPivot' -> 'ArcaneStaffSlide' -> 'StaffAtomCore')
    st_piv = m.part('ArcaneStaffPivot', arm_r, (sx, sy, sz))
    st_sld = m.part('ArcaneStaffSlide', st_piv, (sx, sy, sz))

    p_butt = Vector((sx, sy, sz - 2.44))
    p_neck = Vector((sx, sy, sz + 1.02))
    st_sld.rod(DARK,   tuple(p_butt + Vector((0, 0, .20))), tuple(p_neck), .042, 10, .046)
    st_sld.rod(LAMP,   tuple(p_butt + Vector((0, 0, .56))), tuple(p_neck - Vector((0, 0, .34))),
               .048, 6, .048, level=1)
    for z_r in (sz - .84, sz - .16, sz + .16, sz + .66):
        st_sld.rod(SILVER, (sx, sy, z_r - .04), (sx, sy, z_r + .04), .058, 10, .058, level=1)
    # Tapered bronze & cyan crystal butt finial (z = 0.06m at rest)
    st_sld.rod(SILVER, tuple(p_butt + Vector((0, 0, .18))), tuple(p_butt + Vector((0, 0, .28))),
               .072, 8, .056)
    st_sld.rod(SILVER, tuple(p_butt), tuple(p_butt + Vector((0, 0, .20))), .012, 8, .062)
    orb(st_sld, LAMP,  tuple(p_butt + Vector((0, 0, .06))), .030, 6, level=0)

    p_atom_c = build_arcane_staff_cradle(st_sld, p_neck, e_up=(0.0, 0.0, 1.0),
                                         face_dir=(-.24, -.97, 0.0), sc=1.0)
    atom = m.part('StaffAtomCore', st_sld, tuple(p_atom_c))
    build_arcane_atom_orb(atom, p_atom_c, radius=.26, sc=1.0)
    for clip, turns in (('idle_loop', 1), ('move_loop', 1), ('fire_ground', 2),
                        ('fire_air', 2), ('skill_1', 3), ('skill_2', 4),
                        ('fold', 1), ('deploy', 1)):
        atom.motion(clip, 'rz', [(k / 16, 360.0 * turns * k / 16) for k in range(17)])
        atom.motion(clip, 'rx', [(k / 16, 180.0 * turns * k / 16) for k in range(17)])

    m.part('StaffOrbMuzzle', st_sld, tuple(p_atom_c))
    m.part('GroundMuzzle', st_sld, tuple(p_atom_c))

    # 5. LEFT ARM (+X) + CONNECTED PAULDRON + OPEN CASTING PALM & HEXAGONAL RUNE MATRIX!
    sh_l = (.96, 0.0, 3.58)
    arm_l = m.part('ArmL', torso, sh_l)
    orb(arm_l, DARK, sh_l, .20, 12)
    slab(arm_l, BONE,   (1.16, 0.0, 3.68), (.62, .76, .34), rot=(0, -22, 0), chamfer=.12)
    slab(arm_l, SILVER, (1.24, 0.0, 3.56), (.60, .76, .09), rot=(0, -26, 0), chamfer=.03)
    slab(arm_l, TEAM,   (1.04, 0.0, 3.80), (.32, .68, .12), rot=(0, -18, 0), chamfer=.04, level=1)

    p_sh_l  = Vector((1.00, 0.0, 3.52))
    p_elb_l = Vector((1.22, -.02, 2.94))
    p_wrs_l = Vector((1.46, -.44, 2.66))
    l_ua_l = (p_elb_l - p_sh_l).length
    e_ux, e_uf, e_ul, _ = build_arm_basis(p_sh_l, p_elb_l, side_s=1)
    arm_l.rod(DARK, tuple(p_sh_l), tuple(p_elb_l), .12, 10, .11)
    oriented_prism(arm_l, BONE, (p_sh_l + p_elb_l) * .5, e_ux, e_uf, e_ul,
                   [(-l_ua_l * .36, .32, .34), (l_ua_l * .34, .28, .30)], chamfer_ratio=.18)
    arm_l.rod(DARK, (p_elb_l.x - .15, p_elb_l.y, p_elb_l.z),
              (p_elb_l.x + .15, p_elb_l.y, p_elb_l.z), .15, 12, .15)

    v_fa_l = p_wrs_l - p_elb_l
    l_fa_l = v_fa_l.length
    e_fl_l = v_fa_l.normalized()
    e_fu_l = (Vector((0, 0, 1)) - Vector((0, 0, 1)).dot(e_fl_l) * e_fl_l).normalized()
    e_fs_l = e_fu_l.cross(e_fl_l).normalized()
    arm_l.rod(DARK, tuple(p_elb_l), tuple(p_wrs_l), .115, 10, .105)
    oriented_prism(arm_l, BONE, (p_elb_l + p_wrs_l) * .5, e_fs_l, e_fu_l, e_fl_l,
                   [(-l_fa_l * .36, .32, .34), (l_fa_l * .36, .28, .30)], chamfer_ratio=.18)
    oriented_prism(arm_l, SILVER, p_wrs_l - e_fl_l * .05, e_fs_l, e_fu_l, e_fl_l,
                   [(-.045, .30, .32), (.045, .26, .28)], chamfer_ratio=.16)
    arm_l.rod(LAMP, tuple(p_elb_l.lerp(p_wrs_l, .72)), tuple(p_elb_l.lerp(p_wrs_l, .84)),
              .162, 12, .162, level=0)

    build_open_casting_palm(arm_l, p_wrs_l)

    # FLOATING SPINNING HEXAGONAL RUNE MATRIX ABOVE LEFT OPEN PALM ('HandRuneMatrix')!
    p_hm = Vector((p_wrs_l.x + .08, p_wrs_l.y - .12, p_wrs_l.z + .38))
    h_mat = m.part('HandRuneMatrix', arm_l, tuple(p_hm))
    build_rune_ring_geometry(h_mat, p_hm, normal_dir=(.16, -.96, .22),
                             r_outer=.42, r_inner=.34, mode='inner', sc=1.0)
    # Outer crisp hexagonal frame around the hand matrix (Detail Bottom Right!)
    en_h = Vector((.16, -.96, .22)).normalized()
    e1_h = Vector((0, 0, 1)).cross(en_h).normalized()
    e2_h = en_h.cross(e1_h).normalized()
    hex_p = [p_hm + (e1_h * cos(k * pi / 3.0) + e2_h * sin(k * pi / 3.0)) * .42 for k in range(6)]
    for ha, hb in zip(hex_p, hex_p[1:] + hex_p[:1]):
        h_mat.rod(LAMP, tuple(ha), tuple(hb), .014, 5, .014)
    orb(h_mat, LAMP, tuple(p_hm), .062, 8)
    waves(h_mat, 'idle_loop', 'z', .042)
    for clip, turns in (('idle_loop', 1), ('move_loop', 1), ('fire_ground', 2),
                        ('fire_air', 2), ('skill_1', 3), ('skill_2', 4),
                        ('fold', 1), ('deploy', 1)):
        h_mat.motion(clip, 'ry', [(k / 16, 360.0 * turns * k / 16) for k in range(17)])

    m.part('HandRuneOrigin', h_mat, tuple(p_hm))

    # --- Arcane Technomancer Combat, Arcane Bolt, Rune Matrix Field & Transform ---
    waves(arm_r, 'idle_loop', 'rx', 1.4)
    waves(st_piv, 'idle_loop', 'rx', -1.4)
    waves(arm_l, 'idle_loop', 'rx', -1.8)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 8), (.50, 0), (.75, -8), (1, 0)])
    st_piv.motion('move_loop', 'rx', [(0, 0), (.25, -8), (.50, 0), (.75, 8), (1, 0)])
    st_sld.motion('move_loop', 'z', [(0, .14), (.50, .16), (1, .14)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -10), (.50, 0), (.75, 10), (1, 0)])

    # BASIC GROUND ATTACK: Extends Arcane Staff forward to launch glowing arcane bolt!
    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.20, -48.0), (.70, -46.0), (1.00, 0.0)])
    st_piv.motion('fire_ground', 'rx', [(0.00, 0.0), (.20, 96.0), (.70, 94.0), (1.00, 0.0)])
    st_sld.motion('fire_ground', 'z', [(0.00, 0.0), (.20, .34), (.70, .30), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -32.0), (.72, -28.0), (1.00, 0.0)])

    # BASIC AIR ATTACK: Elevates Arcane Staff & Hex Matrix skyward!
    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -72.0), (.76, -68.0), (1.00, 0.0)])
    st_piv.motion('fire_air', 'rx', [(0.00, 0.0), (.20, 74.0), (.76, 72.0), (1.00, 0.0)])
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -76.0), (.76, -74.0), (1.00, 0.0)])

    # SKILL 1 — ARCANE BOLT (merlin_arcane_bolt):
    # Aims Crystal Atom Staff dead-ahead (-Y) & thrusts left hex matrix forward to fire!
    arm_r.motion('skill_1', 'rx', [(0.00, 0.0), (.18, -56.0), (.82, -56.0), (1.00, 0.0)])
    st_piv.motion('skill_1', 'rx', [(0.00, 0.0), (.18, 128.0), (.82, 128.0), (1.00, 0.0)])
    st_sld.motion('skill_1', 'z', [(0.00, 0.0), (.18, .44), (.82, .44), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.18, -62.0), (.82, -62.0), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rz', [(0.00, 0.0), (.18, -16.0), (.82, -16.0), (1.00, 0.0)])

    # SKILL 2 — RUNE MATRIX FIELD (merlin_rune_matrix_field):
    # Raises Crystal Staff skyward & sweeps open casting palm while BackRuneHalo surges!
    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -110.0), (.82, -108.0), (1.00, 0.0)])
    arm_r.motion('skill_2', 'ry', [(0.00, 0.0), (.18, 18.0),   (.82, 18.0),   (1.00, 0.0)])
    st_piv.motion('skill_2', 'rx', [(0.00, 0.0), (.18, 84.0), (.82, 82.0), (1.00, 0.0)])
    st_sld.motion('skill_2', 'z', [(0.00, 0.0), (.18, .46), (.82, .48), (1.00, 0.0)])
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -74.0), (.82, -74.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'ry', [(0.00, 0.0), (.18, -24.0), (.82, -24.0), (1.00, 0.0)])

    # FULL TRANSFORM: Compact wizard crouch ('fold') — staff slides cleanly UP +1.04m!
    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -6.0), (.78, -14.0), (1.00, -14.0)])
    st_piv.motion('fold', 'rx', [(0.00, 0.0), (.22, 6.0), (.78, 14.0), (1.00, 14.0)])
    st_sld.motion('fold', 'z', [(0.00, 0.0), (.18, .18), (.72, 1.04), (1.00, 1.04)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -16.0), (.78, -42.0), (1.00, -42.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -14.0), (.24, -12.0), (.78, -2.0), (1.00, 0.0)])
    st_piv.motion('deploy', 'rx', [(0.00, 14.0), (.24, 12.0), (.78, 2.0), (1.00, 0.0)])
    st_sld.motion('deploy', 'z', [(0.00, 1.04), (.22, .98), (.76, .02), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -42.0), (.24, -36.0), (.78, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Merlin Titan Assembly
# ---------------------------------------------------------------------------

def build_merlin_titan(lod):
    m = Model('MerlinTitan', 101, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.26))

    build_merlin_legs(m, pelvis)
    build_merlin_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .026)
    waves(pelvis, 'move_loop', 'z', .052, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.18, -.08), (.82, -.08), (1.00, 0.0)])
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.18, .08), (.82, .08), (1.00, 0.0)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.18), (.72, -1.06), (1.00, -1.06)])
    pelvis.motion('deploy', 'z', [(0.00, -1.06), (.22, -1.00), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='merlin',
        build_fn=build_merlin_titan,
        theme=MERLIN_THEME,
        accent_cfg=MERLIN_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )