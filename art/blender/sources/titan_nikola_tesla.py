"""Standalone Legendary Titan: 17. Nikola Tesla — Arc Lightning Titan.
Strictly aligned to '17. NIKOLA TESLA (ARC LIGHTNING TITAN)' hero & 3-view turnaround sheet.
Signature AC Induction & Arc Lightning Engineering:
  - Iconic Mechanical Nikola Tesla Visage ('Head'): refined pearl-white mechanical face,
    blazing cyan eyes, sculpted dark Victorian pointed handlebar mustache, and dark-steel
    center-parted swept-back gentleman hair!
  - Victorian Inventor Trenchcoat Armor & Twin Wardenclyffe Back Coils ('BackCoilL/R'):
    high popped collar with copper conduits, double-breasted royal-blue waistcoat with 8
    copper buttons, glowing cyan AC dynamo chest core, flowing split white-and-blue lab
    trenchcoat ('CoatTailL/R', 'CoatBack'), hip utility pouches, and twin angled 5-disc
    copper-wound Wardenclyffe Tesla Coil Towers crowned with blazing cyan discharge spheres
    and crackling 3D lightning arcs!
  - Alternating Current (AC) Induction Staff ('ArmR' -> 'StaffPivot' -> 'StaffSlide' ->
    'StaffTorusRing'):
      * Copper-wound haft, 6-disc mini induction coil framed by twin curved copper conduits,
        a CONTINUOUSLY SPINNING horizontal translucent cyan AC plasma torus ring, apex
        discharge orb & crackling 3D electric arcs!
  - Open-Palm Left Gauntlet & Throwable Ball Lightning ('ArmL' -> 'BallLightningOrb'):
      * Copper-wrapped induction vambrace ending in a sculpted 5-finger OPEN PALM cradling a
        levitating, spinning cyan Ball Lightning plasma sphere with 3D arcs leaping to the
        fingertips!
      * 'skill_1' (tesla_ball_lightning)       : Draws left arm back & HURLS BallLightningOrb
        dead-ahead horizontally along -Y!
      * 'skill_2' (tesla_wardenclyffe_overload): Raises AC Staff & flares twin back coils skyward
        while spinning StaffTorusRing & BallLightningOrb at 1080° overdrive!
      * 'fold' / 'deploy'                      : Deep crouch transform (staff slides cleanly up).
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.48m hair crown, ~5.06m back coil spheres).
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

# Nikola Tesla AC Inventor palette: ceramic white, Victorian cobalt, warm metallic copper & cyan
TESLA_THEME = {
    'ink': (.010, .015, .026),
    'dark': (.046, .060, .092),
    'steel': (.20, .25, .34),
    'silver': (.78, .48, .24),   # Rich warm metallic copper-bronze for Tesla coils, wires & studs
    'bone': (.90, .92, .96),
    'team': (.09, .33, .80),     # Victorian royal-blue waistcoat & coat lining
    'lamp': (.18, .96, 1.0),
}
# 4th material slot: radiant translucent electric cyan plasma for AC Torus, Ball Lightning & Arcs
TESLA_PLASMA = {
    'name': 'BS_TeslaPlasma',
    'color': (.20, .95, 1.0),
    'metal': .05,
    'rough': .06,
    'alpha': .52,
    'emission': 3.8,
}
REF_IMAGE = 'Gemini_Generated_Image_5e17eaea4b08422a (2).png'

# Dedicated Titan skill clips matching tesla_ball_lightning & tesla_wardenclyffe_overload
EXTRA_CLIPS = {
    'skill_1': (236, 44),   # Ball Lightning: charges & hurls glowing plasma orb forward!
    'skill_2': (288, 52),   # Wardenclyffe Overload: twin back coils + AC staff surge & chain EMP!
}


# ---------------------------------------------------------------------------
# Reusable 3D Electric Arc, Wardenclyffe Coil, AC Staff & Ball Lightning
# ---------------------------------------------------------------------------

def draw_electric_arc(part, pts, r_base=.012, sc=1.0, level=1):
    """Draw a jagged crackling 3D cyan lightning bolt along world points `pts`."""
    vecs = [Vector(p) for p in pts]
    n = len(vecs) - 1
    for i in range(n):
        t0 = 1.0 - .45 * (i / max(1, n))
        t1 = 1.0 - .45 * ((i + 1) / max(1, n))
        part.rod(LAMP, tuple(vecs[i]), tuple(vecs[i + 1]),
                 r_base * t0 * sc, 5, r_base * t1 * sc, level=level)


def build_wardenclyffe_coil(part, p_base, p_tip, n_discs=5, r_orb=.21,
                            with_arcs=True, sc=1.0):
    """Build a detailed copper-wound Wardenclyffe Tesla Coil Tower (Shared w/ HQ!).
    Includes dark generator base, copper winding core, N stacked white/copper insulator
    discs, curved copper feeder conduit, glowing cyan discharge sphere & 3D lightning arcs!
    Returns p_orb_center world Vector.
    """
    pb = Vector(p_base)
    pt = Vector(p_tip)
    v = pt - pb
    l_tot = v.length
    e3 = v.normalized()
    hint = Vector((1.0, 0.0, 0.0)) if abs(e3.x) < .85 else Vector((0.0, 1.0, 0.0))
    e1 = (hint - hint.dot(e3) * e3).normalized()
    e2 = e3.cross(e1).normalized()

    p_orb = pt - e3 * (r_orb * .60 * sc)
    p_base_top = pb + e3 * (l_tot * .24)
    p_coil_top = p_orb - e3 * (r_orb * 1.05 * sc)

    # 1. Armored Cylindrical Coil Base & Copper-Wound Primary Core
    part.rod(DARK,   tuple(pb), tuple(p_base_top), .21 * sc, 12, .19 * sc)
    part.rod(SILVER, tuple(pb + e3 * (l_tot * .19)), tuple(p_base_top + e3 * (.04 * sc)),
             .225 * sc, 12, .205 * sc, level=1)
    part.rod(SILVER, tuple(p_base_top), tuple(p_coil_top), .092 * sc, 10, .064 * sc)
    part.rod(DARK,   tuple(p_coil_top), tuple(p_orb), .058 * sc, 8, .052 * sc)

    # 2. Stacked Ceramic-White & Copper Induction Insulator Discs (taper cleanly up the coil!)
    for k in range(n_discs):
        frac = (k + .5) / n_discs
        pc = p_base_top.lerp(p_coil_top, frac)
        r_d = (.195 - .055 * frac) * sc
        part.rod(BONE,   tuple(pc - e3 * (.028 * sc)), tuple(pc + e3 * (.028 * sc)), r_d, 14, r_d)
        part.rod(SILVER, tuple(pc - e3 * (.038 * sc)), tuple(pc - e3 * (.022 * sc)),
                 r_d * .74, 12, r_d * .74, level=1)

    # Curved Copper Feeder Conduit looping from coil base up into the upper insulator ring
    c0 = pb + e3 * (l_tot * .14) + e1 * (.19 * sc)
    c1 = pb + e3 * (l_tot * .26) + e1 * (.30 * sc)
    c2 = p_base_top.lerp(p_coil_top, .45) + e1 * (.24 * sc)
    c3 = p_base_top.lerp(p_coil_top, .60) + e1 * (.10 * sc)
    for ca, cb in zip((c0, c1, c2), (c1, c2, c3)):
        part.rod(SILVER, tuple(ca), tuple(cb), .028 * sc, 6, .028 * sc, level=1)

    # 3. Blazing Multi-Layer Cyan Wardenclyffe Discharge Orb + Crackling 3D Lightning Arcs!
    orb(part, LAMP,   tuple(p_orb), r_orb * .66 * sc, 12)
    orb(part, ACCENT, tuple(p_orb), r_orb * 1.00 * sc, 14)

    if with_arcs:
        for k in range(3):
            ang = k * (2.0 * pi / 3.0) + .4
            u_a = e1 * cos(ang) + e2 * sin(ang)
            u_b = e1 * cos(ang + .9) + e2 * sin(ang + .9)
            a0 = p_orb + u_a * (r_orb * .88 * sc)
            a1 = p_orb + u_a * (r_orb * 1.48 * sc) - e3 * (.08 * sc)
            a2 = p_coil_top + u_b * (.28 * sc) + e3 * (.04 * sc)
            a3 = p_base_top.lerp(p_coil_top, .55) + u_a * (.24 * sc)
            draw_electric_arc(part, [a0, a1, a2, a3], r_base=.012, sc=sc, level=1 if k < 2 else 0)

    return p_orb


def build_ac_torus_crown(part, center, normal_dir=(0.0, 0.0, 1.0), radius=.34, sc=1.0):
    """Build the glowing translucent cyan Alternating Current (AC) Plasma Torus Ring + Spokes!"""
    c = Vector(center)
    e3 = Vector(normal_dir).normalized()
    hint = Vector((1.0, 0.0, 0.0)) if abs(e3.x) < .85 else Vector((0.0, 1.0, 0.0))
    e1 = (hint - hint.dot(e3) * e3).normalized()
    e2 = e3.cross(e1).normalized()
    r = radius * sc

    # 16-Segment Glowing Translucent Cyan Torus Ring (Inner LAMP filament + Outer ACCENT shell!)
    n_seg = 16
    for k in range(n_seg):
        a0 = k * (2.0 * pi / n_seg)
        a1 = (k + 1) * (2.0 * pi / n_seg)
        p0 = c + (e1 * cos(a0) + e2 * sin(a0)) * r
        p1 = c + (e1 * cos(a1) + e2 * sin(a1)) * r
        part.rod(ACCENT, tuple(p0), tuple(p1), .062 * sc, 8, .062 * sc)
        part.rod(LAMP,   tuple(p0), tuple(p1), .028 * sc, 6, .028 * sc, level=1)

    # 4 Steel/Copper Radial Clamp Spokes + Outer Induction Cap Sleeves (Detail Bottom Right!)
    for k in range(4):
        ang = k * (pi / 2.0)
        u_r = e1 * cos(ang) + e2 * sin(ang)
        part.rod(STEEL,  tuple(c + u_r * (.06 * sc)), tuple(c + u_r * (r * .92)),
                 .028 * sc, 6, .024 * sc, level=1)
        part.rod(SILVER, tuple(c + u_r * (r * .82)), tuple(c + u_r * (r * 1.12)),
                 .052 * sc, 8, .042 * sc, level=1)

    # 4 Crackling 3D Electric Arcs leaping between the spinning AC torus ring & apex orb!
    p_apex = c + e3 * (.34 * sc)
    for k in range(4):
        ang = k * (pi / 2.0) + .42
        u_a = e1 * cos(ang) + e2 * sin(ang)
        u_b = e1 * cos(ang + .55) + e2 * sin(ang + .55)
        draw_electric_arc(part, [
            c + u_a * (r * 1.05),
            c + u_b * (r * 1.24) + e3 * (.16 * sc),
            p_apex + u_a * (.14 * sc),
        ], r_base=.011, sc=sc, level=1 if k % 2 == 0 else 0)


def build_ac_tesla_staff(m, parent, p_grip, l_below=2.46, sc=1.0):
    """Build Nikola Tesla's Alternating Current (AC) Induction Staff ('StaffPivot' -> 'StaffSlide' ->
    'StaffTorusRing'). Vertical along (0, 0, +1) so 'StaffSlide' glides cleanly with zero clip!
    Returns (staff_piv, staff_sld, torus_ring, p_apex).
    """
    pg = Vector(p_grip)
    st_piv = m.part('StaffPivot', parent, tuple(pg))
    st_sld = m.part('StaffSlide', st_piv, tuple(pg))

    # 1. Long Dark-Steel & Copper-Wound Staff Shaft + Base Ferrule (z = 0.04m at rest!)
    p_butt = pg - Vector((0.0, 0.0, l_below * sc))
    p_c0   = pg + Vector((0.0, 0.0, .62 * sc))
    p_c1   = pg + Vector((0.0, 0.0, 1.44 * sc))
    p_tor  = pg + Vector((0.0, 0.0, 1.66 * sc))
    p_apex = pg + Vector((0.0, 0.0, 2.00 * sc))

    st_sld.rod(DARK,   tuple(p_butt + Vector((0, 0, .14 * sc))), tuple(p_c0), .044 * sc, 10, .048 * sc)
    st_sld.rod(SILVER, tuple(p_butt + Vector((0, 0, .12 * sc))), tuple(p_butt + Vector((0, 0, .24 * sc))),
               .076 * sc, 10, .062 * sc)
    st_sld.rod(STEEL,  tuple(p_butt), tuple(p_butt + Vector((0, 0, .14 * sc))), .034 * sc, 8, .066 * sc)
    # Ribbed copper coil grip wrap below the fist (matches Hero & Front Views!)
    st_sld.rod(SILVER, tuple(pg - Vector((0, 0, .92 * sc))), tuple(pg - Vector((0, 0, .16 * sc))),
               .056 * sc, 10, .056 * sc)
    for k in range(8):
        z_w = pg.z - (.86 - k * .09) * sc
        st_sld.rod(DARK, (pg.x, pg.y, z_w - .012 * sc), (pg.x, pg.y, z_w + .012 * sc),
                   .060 * sc, 8, .060 * sc, level=1)
    st_sld.rod(SILVER, tuple(pg - Vector((0, 0, .98 * sc))), tuple(pg - Vector((0, 0, .90 * sc))),
               .076 * sc, 10, .076 * sc, level=1)

    # 2. Upper 6-Disc Mini Tesla Induction Coil + Twin Curved Copper Conduit Loops (Detail Art!)
    st_sld.rod(STEEL,  tuple(p_c0 - Vector((0, 0, .08 * sc))), tuple(p_c0 + Vector((0, 0, .12 * sc))),
               .115 * sc, 12, .105 * sc)
    st_sld.rod(SILVER, tuple(p_c0 + Vector((0, 0, .10 * sc))), tuple(p_c1), .068 * sc, 10, .058 * sc)
    st_sld.rod(STEEL,  tuple(p_c1 - Vector((0, 0, .04 * sc))), tuple(p_c1 + Vector((0, 0, .12 * sc))),
               .115 * sc, 12, .115 * sc)
    st_sld.rod(DARK,   tuple(p_c1 + Vector((0, 0, .10 * sc))), tuple(p_apex), .046 * sc, 8, .042 * sc)

    for k in range(6):
        frac = (k + .5) / 6.0
        zc = p_c0.z + (.14 + frac * .66) * sc
        st_sld.rod(BONE,   (pg.x, pg.y, zc - .022 * sc), (pg.x, pg.y, zc + .022 * sc),
                   .135 * sc, 12, .135 * sc)
        st_sld.rod(SILVER, (pg.x, pg.y, zc - .030 * sc), (pg.x, pg.y, zc - .016 * sc),
                   .102 * sc, 10, .102 * sc, level=1)

    # Twin symmetrical copper feeder conduit tubes arching on ±X sides of the staff coil!
    for sc_s in (-1, 1):
        u_pts = [
            Vector((pg.x + sc_s * .10 * sc, pg.y, p_c0.z + .04 * sc)),
            Vector((pg.x + sc_s * .23 * sc, pg.y, p_c0.z + .24 * sc)),
            Vector((pg.x + sc_s * .22 * sc, pg.y, p_c1.z - .14 * sc)),
            Vector((pg.x + sc_s * .10 * sc, pg.y, p_c1.z + .02 * sc)),
        ]
        for ua, ub in zip(u_pts, u_pts[1:]):
            st_sld.rod(SILVER, tuple(ua), tuple(ub), .024 * sc, 6, .024 * sc, level=1)
        # Crackling mini arc jumping from coil up to torus ring
        draw_electric_arc(st_sld, [
            Vector((pg.x + sc_s * .14 * sc, pg.y, p_c0.z + .38 * sc)),
            Vector((pg.x + sc_s * .29 * sc, pg.y - .06 * sc, p_c1.z - .08 * sc)),
            Vector((pg.x + sc_s * .30 * sc, pg.y + .04 * sc, p_tor.z - .04 * sc)),
        ], r_base=.010, sc=sc, level=0)

    # 3. Blazing Cyan Plasma Apex Discharge Sphere + Continuously Spinning AC Torus Ring!
    orb(st_sld, LAMP,   tuple(p_apex), .125 * sc, 12)
    orb(st_sld, ACCENT, tuple(p_apex), .185 * sc, 14)

    tor_ring = m.part('StaffTorusRing', st_sld, tuple(p_tor))
    build_ac_torus_crown(tor_ring, p_tor, normal_dir=(0.0, 0.0, 1.0), radius=.34, sc=sc)

    for clip, turns in (('idle_loop', 1), ('move_loop', 1), ('fire_ground', 2),
                        ('fire_air', 2), ('skill_1', 2), ('skill_2', 4),
                        ('fold', 1), ('deploy', 1)):
        tor_ring.motion(clip, 'rz', [(k / 16, 360.0 * turns * k / 16) for k in range(17)])

    return st_piv, st_sld, tor_ring, p_apex


def build_ball_lightning_orb(m, parent, origin, radius=.34, sc=1.0):
    """Build Nikola Tesla's Levitating, Crackling Cyan Ball Lightning Orb ('BallLightningOrb')!"""
    c = Vector(origin)
    ball = m.part('BallLightningOrb', parent, tuple(c))
    r = radius * sc

    # Bright incandescent white-cyan inner plasma core + translucent electric outer sphere
    orb(ball, LAMP,   tuple(c), r * .52, 12)
    orb(ball, ACCENT, tuple(c), r * .94, 16)

    # 3 Tilted Internal & External High-Voltage Lightning Arc Loops dancing around the sphere!
    for tilt_x, tilt_y, r_a in ((28.0, 18.0, r * 1.18), (-34.0, 52.0, r * 1.24), (62.0, -40.0, r * 1.14)):
        n_a = 10
        arc_pts = []
        rx_r, ry_r = radians(tilt_x), radians(tilt_y)
        for k in range(n_a + 1):
            a = k * (2.0 * pi / n_a)
            jag = 1.0 + (.22 if k % 2 == 1 else -.08)
            lx = r_a * jag * cos(a)
            ly = r_a * jag * sin(a) * cos(rx_r)
            lz = r_a * jag * sin(a) * sin(rx_r)
            # Secondary yaw tilt
            wx = lx * cos(ry_r) + lz * sin(ry_r)
            wz = -lx * sin(ry_r) + lz * cos(ry_r)
            arc_pts.append(c + Vector((wx, ly, wz)))
        draw_electric_arc(ball, arc_pts, r_base=.013, sc=sc, level=1)

    # 3 Crackling Tendrils arcing downward toward Tesla's open left fingertips!
    for k in range(3):
        ang = k * (2.0 * pi / 3.0) + .3
        draw_electric_arc(ball, [
            c + Vector((r * .75 * cos(ang), r * .75 * sin(ang), -r * .55)),
            c + Vector((r * .95 * cos(ang + .3), r * .95 * sin(ang + .3), -r * 1.02)),
            c + Vector((r * .45 * cos(ang), r * .45 * sin(ang), -r * 1.32)),
        ], r_base=.010, sc=sc, level=0)

    return ball


def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for downward arm segments."""
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_sculpted_fist(part, hx, hy, hz, side_s=-1):
    """Build a sculpted heavy armored right fist locked tightly around the AC staff."""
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


def build_open_casting_palm(part, p_wrs):
    """Build Tesla's Sculpted 5-Finger OPEN LEFT PALM cupped upward under Ball Lightning!"""
    px, py, pz = p_wrs.x, p_wrs.y, p_wrs.z
    # Cupped mechanical palm facing upward (+Z)
    slab(part, DARK, (px + .06, py - .08, pz - .02), (.17, .19, .072), rot=(12, 0, -14), chamfer=.022)
    slab(part, BONE, (px + .06, py - .08, pz - .05), (.15, .17, .045), rot=(12, 0, -14), chamfer=.016, level=1)
    # Glowing cyan induction emitter pad in the center of the open palm!
    orb(part, LAMP, (px + .07, py - .09, pz + .018), .046, 8)
    # 4 gracefully curled upward mechanical fingers cradling the electric sphere
    for k, (dx_f, dy_f, spread_z) in enumerate(((-.065, -.15, -10), (-.020, -.18, -3),
                                               (.028, -.18, 5), (.072, -.15, 14))):
        f0 = Vector((px + .06 + dx_f, py - .08 + dy_f * .55, pz - .01))
        f1 = f0 + Vector((dx_f * .45, -.085, .045))
        f2 = f1 + Vector((dx_f * .22, -.045, .078))
        part.rod(DARK,  tuple(f0), tuple(f1), .019, 6, .017)
        part.rod(STEEL, tuple(f1), tuple(f2), .017, 6, .013, level=1)
    # Opposing thumb curving inward-upward
    t0 = Vector((px - .02, py - .06, pz + .00))
    t1 = t0 + Vector((-.075, -.055, .055))
    t2 = t1 + Vector((-.035, -.045, .062))
    part.rod(DARK,  tuple(t0), tuple(t1), .022, 6, .019)
    part.rod(STEEL, tuple(t1), tuple(t2), .019, 6, .014, level=1)


# ---------------------------------------------------------------------------
# 1. Iconic Mechanical Nikola Tesla Head (Parted Hair + Mustache + Cyan Eyes!)
# ---------------------------------------------------------------------------

def build_nikola_tesla_head(m, torso):
    """Build Nikola Tesla's Iconic Mechanical Gentleman Head: Parted Hair, Mustache & Cyan Eyes."""
    head = m.part('Head', torso, (0.0, 0.0, 3.84))
    head.rod(DARK,   (0.0, .01, 3.70), (0.0, .01, 4.00), .185, 10, .165)
    head.rod(SILVER, (0.0, -.08, 3.82), (0.0, -.08, 3.94), .14, 10, .13, level=1)

    # 1. Refined Pearl-White Sculpted Mechanical Gentleman Faceplate & Angular Jawline!
    slab(head, BONE, (0.0, -.02, 4.16), (.38, .44, .44), chamfer=.11, taper=(.88, .90))
    # Tapered noble chin & lower jaw armor
    slab(head, BONE, (0.0, -.12, 3.96), (.26, .28, .20), rot=(12, 0, 0),
         chamfer=.06, taper=(.60, .78))
    # Sculpted nose bridge & recessed dark brow visor channel
    slab(head, BONE, (0.0, -.245, 4.13), (.058, .08, .13), rot=(8, 0, 0),
         chamfer=.016, taper=(.62, .78))
    slab(head, INK,  (0.0, -.205, 4.185), (.30, .11, .082), chamfer=.02)
    slab(head, BONE, (0.0, -.185, 4.265), (.34, .18, .095), rot=(-10, 0, 0), chamfer=.03)

    # Blazing Electric Cyan Eyes, Sculpted Cheekbones & Ear Sensor Bosses
    for s in (-1, 1):
        p_e0 = Vector((s * .028, -.248, 4.172))
        p_e1 = Vector((s * .152, -.215, 4.198))
        v_e = p_e1 - p_e0
        e_e3 = v_e.normalized()
        e_e1 = Vector((0.0, -1.0, 0.0))
        e_e2 = e_e3.cross(e_e1).normalized()
        if e_e2.z < 0:
            e_e2 = -e_e2
            e_e1 = -e_e1
        oriented_prism(head, LAMP, (p_e0 + p_e1) * .5, e_e1, e_e2, e_e3,
                       [(-v_e.length * .50, .042, .044), (v_e.length * .50, .028, .026)],
                       chamfer_ratio=.14)
        # Mechanical cheek seam & circular side ear acoustic discs
        slab(head, STEEL, (s * .185, -.04, 4.10), (.07, .22, .18), chamfer=.02, level=1)
        head.rod(DARK,   (s * .185, .02, 4.14), (s * .238, .02, 4.14), .078, 12, .072)
        head.rod(SILVER, (s * .220, .02, 4.14), (s * .248, .02, 4.14), .046, 10, .042, level=1)

    # 2. ICONIC SCULPTED VICTORIAN POINTED MUSTACHE (Instantly Recognizable Nikola Tesla!)
    for s in (-1, 1):
        p_m0 = Vector((s * .008, -.255, 4.048))
        p_m1 = Vector((s * .082, -.238, 4.032))
        p_m2 = Vector((s * .135, -.208, 4.020))
        head.rod(INK, tuple(p_m0), tuple(p_m1), .024, 6, .018)
        head.rod(INK, tuple(p_m1), tuple(p_m2), .018, 6, .006)
    # Subtle recessed mechanical mouth line right beneath mustache
    slab(head, DARK, (0.0, -.235, 3.998), (.11, .04, .016), level=1)

    # 3. ICONIC CENTER-PARTED SWEPT-BACK VICTORIAN GENTLEMAN HAIR (Detail Right!)
    # Sculpted dark-steel crown mass with crisp center part at forehead & sweeping side waves!
    slab(head, DARK, (0.0, .08, 4.30), (.41, .44, .22), rot=(-10, 0, 0), chamfer=.09)
    slab(head, DARK, (0.0, .20, 4.16), (.40, .22, .28), rot=(12, 0, 0), chamfer=.08)
    for s in (-1, 1):
        # Sweeping center-parted front hair wave arching gracefully outward & back over temple!
        h0 = Vector((s * .02, -.19, 4.36))
        h1 = Vector((s * .14, -.12, 4.44))
        h2 = Vector((s * .21,  .06, 4.40))
        h3 = Vector((s * .19,  .22, 4.26))
        for ha, hb, wa, wb in ((h0, h1, .11, .13), (h1, h2, .13, .12), (h2, h3, .12, .08)):
            v_h = hb - ha
            e_h3 = v_h.normalized()
            e_h1 = Vector((0.0, 0.0, 1.0))
            e_h2 = e_h3.cross(e_h1).normalized()
            e_h1 = e_h2.cross(e_h3).normalized()
            oriented_prism(head, DARK, (ha + hb) * .5, e_h1, e_h2, e_h3,
                           [(-v_h.length * .50 - .015, .095, wa),
                            ( v_h.length * .50 + .015, .085, wb)], chamfer_ratio=.22)
        # Subtle swept metallic hair sheen streak & sideburn temple lock
        head.rod(STEEL, (s * .09, -.14, 4.45), (s * .19, .08, 4.42), .024, 6, .016, level=1)
        slab(head, DARK, (s * .20, -.06, 4.24), (.065, .18, .16), chamfer=.02, level=1)

    waves(head, 'idle_loop', 'rz', 4.5)
    head.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -10.0), (.82, -10.0), (1.00, 0.0)])
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Flowing Victorian Scientist Trenchcoat Tails, Pouches & Copper-Coil Legs
# ---------------------------------------------------------------------------

def build_tesla_legs(m, pelvis):
    """Build Tesla's belted utility pouches, split Victorian trenchcoat & insulated legs."""
    slab(pelvis, DARK, (0.0, 0.0, 2.26), (.90, .64, .40), chamfer=.10)
    slab(pelvis, BONE, (0.0, -.24, 2.22), (.42, .34, .44), chamfer=.09, taper=(.72, .80))
    # Heavy industrial inventor leather-steel utility belt & buckle
    slab(pelvis, STEEL, (0.0, -.32, 2.38), (.76, .18, .12), chamfer=.03)
    slab(pelvis, DARK,  (0.0, -.38, 2.38), (.22, .10, .14), chamfer=.02, level=1)

    # 1. Flowing Split White-and-Blue Victorian Scientist Trenchcoat ('CoatTailL/R', 'CoatBack')!
    coat_b = m.part('CoatBack', pelvis, (0.0, .30, 2.28))
    slab(coat_b, BONE,   (0.0, .54, 1.48), (1.16, .072, 1.62), rot=(15, 0, 0),
         chamfer=.035, taper=(1.42, .88))
    slab(coat_b, TEAM,   (0.0, .50, 1.54), (1.08, .055, 1.48), rot=(15, 0, 0),
         chamfer=.03, taper=(1.38, .88), level=1)
    slab(coat_b, TEAM,   (0.0, .74, .74),  (1.56, .080, .12), rot=(15, 0, 0), chamfer=.02, level=1)
    slab(coat_b, SILVER, (0.0, .72, .82),  (1.52, .082, .036), rot=(15, 0, 0), chamfer=.01, level=1)
    waves(coat_b, 'idle_loop', 'rx', 2.4)
    waves(coat_b, 'move_loop', 'rx', 10.0, cycles=2)
    coat_b.motion('skill_2', 'rx', [(0.00, 0.0), (.18, 16.0), (.82, 18.0), (1.00, 0.0)])
    coat_b.motion('fold', 'rx', [(0.00, 0.0), (.72, 24.0), (1.00, 24.0)])
    coat_b.motion('deploy', 'rx', [(0.00, 24.0), (.72, 0.0), (1.00, 0.0)])

    for s, tag in ((-1, 'R'), (1, 'L')):
        # Side hip utility pouch & copper conduit wire looping from belt!
        slab(pelvis, BONE,   (s * .56, -.10, 2.22), (.20, .34, .32), rot=(0, -s * 14, 0), chamfer=.05, level=1)
        slab(pelvis, STEEL,  (s * .62, -.10, 2.30), (.14, .30, .10), rot=(0, -s * 14, 0), chamfer=.02, level=1)
        pelvis.rod(SILVER, (s * .44, -.26, 2.36), (s * .58, -.16, 2.10), .022, 6, .022, level=1)

        # Swept open front-side lab trenchcoat panels with royal-blue lining & copper trim!
        ct = m.part('CoatTail' + tag, pelvis, (s * .44, -.12, 2.24))
        slab(ct, BONE,   (s * .76, .04, 1.44), (.072, .86, 1.66),
             rot=(10, -s * 22, -s * 24), chamfer=.035, taper=(.94, 1.30))
        slab(ct, TEAM,   (s * .71, .02, 1.46), (.054, .78, 1.56),
             rot=(10, -s * 22, -s * 24), chamfer=.025, taper=(.94, 1.26), level=1)
        slab(ct, SILVER, (s * .96, .08, .72), (.080, 1.02, .065),
             rot=(10, -s * 22, -s * 24), chamfer=.015, level=1)
        waves(ct, 'idle_loop', 'ry', -s * 2.2)
        waves(ct, 'move_loop', 'rx', 9.0, cycles=2)
        ct.motion('skill_2', 'ry', [(0.00, 0.0), (.18, -s * 14.0), (.82, -s * 16.0), (1.00, 0.0)])
        ct.motion('fold', 'ry', [(0.00, 0.0), (.72, -s * 18.0), (1.00, -s * 18.0)])
        ct.motion('deploy', 'ry', [(0.00, -s * 18.0), (.72, 0.0), (1.00, 0.0)])

    # 2. Sleek Armored Inventor Legs with Royal-Blue Knee Shields & Copper Shin Coils!
    for s, label, phase in ((-1, 'R', 0.0), (1, 'L', .5)):
        hx, kx, fx = s * .46, s * .54, s * .62

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.16))
        hip.rod(DARK, (hx, 0.0, 2.16), (kx, -.04, 1.24), .21, 10, .19)
        p_th = Vector(((hx + kx) * .5, -.02, 1.70))
        slab(hip, BONE, (p_th.x + s * .02, -.04, 1.72), (.48, .56, .90),
             rot=(2, -s * 5, 0), chamfer=.13, taper=(.84, .88))

        knee = m.part('Knee' + label, hip, (kx, -.04, 1.24))
        knee.rod(DARK, (kx - .21, -.02, 1.24), (kx + .21, -.02, 1.24), .20, 10, .20)
        slab(knee, TEAM,   (kx, -.30, 1.24), (.40, .26, .48), chamfer=.08, taper=(.72, .84))
        slab(knee, SILVER, (kx, -.34, 1.06), (.28, .12, .12), chamfer=.03, level=1)

        knee.rod(DARK, (kx, 0.0, 1.20), (fx, .02, .24), .20, 10, .18)
        p_sh = Vector(((kx + fx) * .5, -.01, .72))
        slab(knee, BONE, (p_sh.x + s * .02, -.02, .72), (.48, .56, .90),
             rot=(-2, -s * 4, 0), chamfer=.12, taper=(.82, .86))
        slab(knee, TEAM, (p_sh.x, -.28, .82), (.26, .09, .46), chamfer=.03, level=1)
        # Signature copper mini-coil shin capacitor on outer calf (matches Hero Art!)
        knee.rod(SILVER, (p_sh.x + s * .22, -.06, .92), (p_sh.x + s * .24, -.06, 1.12),
                 .088, 10, .088, level=1)
        slab(knee, BONE, (fx, -.02, .34), (.54, .56, .22), chamfer=.07, taper=(1.06, 1.06), level=1)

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
# 3. Upper Body: Victorian Jacket, Back Tesla Coils, AC Staff & Ball Lightning
# ---------------------------------------------------------------------------

def build_tesla_upper_body(m, pelvis):
    """Build Inventor Jacket, Tesla Head, Twin Wardenclyffe Coils, AC Staff & Ball Lightning."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.46))

    # 1. VICTORIAN DOUBLE-BREASTED SCIENTIST JACKET, POPPED COLLAR & AC DYNAMO CORE!
    slab(torso, DARK, (0.0, 0.0, 2.74), (.78, .58, .56), chamfer=.09)
    slab(torso, TEAM, (0.0, -.26, 2.80), (.58, .22, .62), chamfer=.06)  # Royal-blue waistcoat!
    slab(torso, DARK, (0.0, .02, 3.38), (1.34, .88, .86), chamfer=.16)
    slab(torso, BONE, (0.0, -.04, 3.42), (1.46, .94, .90), chamfer=.18, taper=(1.10, .92))

    # High Popped White-and-Blue Lab Trenchcoat Collar cradling Tesla's neck!
    slab(torso, BONE, (0.0, .14, 3.92), (.78, .44, .34), rot=(-12, 0, 0), chamfer=.08)
    slab(torso, TEAM, (0.0, .10, 3.92), (.70, .38, .28), rot=(-12, 0, 0), chamfer=.06, level=1)
    for s in (-1, 1):
        # Swept white Victorian coat lapels + royal-blue inner trim + 4 copper jacket buttons!
        slab(torso, BONE, (s * .46, -.44, 3.46), (.48, .20, .62),
             rot=(-6, -s * 12, -s * 16), chamfer=.06)
        slab(torso, TEAM, (s * .32, -.46, 3.46), (.16, .16, .58),
             rot=(-6, -s * 12, -s * 16), chamfer=.03, level=1)
        for k_b in range(4):
            orb(torso, SILVER, (s * .28, -.46, 2.66 + k_b * .16), .044, 8, level=1)
        # Signature ribbed copper induction conduits arching over collar bone!
        torso.rod(SILVER, (s * .38, -.32, 3.74), (s * .54, -.12, 3.92), .062, 8, .056, level=1)
        torso.rod(DARK,   (s * .46, -.22, 3.83), (s * .48, -.20, 3.85), .068, 8, .068, level=1)

    # Glowing Cyan AC Dynamo Chest Core with 4 Copper Clamps!
    torso.rod(DARK,   (0.0, -.45, 3.42), (0.0, -.58, 3.42), .28, 16, .26)
    torso.rod(SILVER, (0.0, -.49, 3.42), (0.0, -.60, 3.42), .24, 16, .22)
    orb(torso, LAMP,  (0.0, -.59, 3.42), .19, 14)
    for k in range(4):
        ang = k * (pi / 2.0) + pi / 4.0
        torso.rod(SILVER, (.20 * cos(ang), -.54, 3.42 + .20 * sin(ang)),
                  (.32 * cos(ang), -.52, 3.42 + .32 * sin(ang)), .034, 6, .024, level=1)

    # Rear Armored AC Generator Backpack + Twin Lower Cooling Vents (Back View!)
    slab(torso, BONE,   (0.0, .64, 3.38), (1.00, .52, .94), chamfer=.13, taper=(.88, .92))
    slab(torso, SILVER, (0.0, .89, 3.52), (.48, .08, .34), chamfer=.04, level=1)
    for s in (-1, 1):
        torso.rod(DARK, (s * .28, .66, 3.04), (s * .34, .92, 2.70), .19, 10, .15)
        torso.rod(LAMP, (s * .33, .90, 2.74), (s * .35, .94, 2.66), .09, 8, .072, level=0)

    # 2. ICONIC MECHANICAL NIKOLA TESLA HEAD (PARTED HAIR + MUSTACHE + CYAN EYES!)
    build_nikola_tesla_head(m, torso)

    # 3. TWIN MASSIVE ANGLED BACK-MOUNTED WARDENCLYFFE TESLA COIL TOWERS ('BackCoilL/R')!
    for s, tag in ((-1, 'R'), (1, 'L')):
        p_cb = (s * .44, .58, 3.66)
        p_ct = (s * 1.18, .96, 5.06)
        coil = m.part('BackCoil' + tag, torso, p_cb)
        p_orb_c = build_wardenclyffe_coil(coil, p_cb, p_ct, n_discs=5, r_orb=.21,
                                          with_arcs=True, sc=1.0)
        m.part('BackCoilTip' + tag, coil, tuple(p_orb_c))

        waves(coil, 'idle_loop', 'rx', 1.8)
        # Wardenclyffe Overload ('skill_2'): coils surge upward & flare outward discharging chain EMP!
        coil.motion('skill_2', 'z',  [(0.00, 0.0), (.16, .20), (.84, .22), (1.00, 0.0)])
        coil.motion('skill_2', 'ry', [(0.00, 0.0), (.16, s * 10.0), (.84, s * 10.0), (1.00, 0.0)])
        coil.motion('fold',    'ry', [(0.00, 0.0), (.76, -s * 16.0), (1.00, -s * 16.0)])
        coil.motion('deploy',  'ry', [(0.00, -s * 16.0), (.76, s * 2.0), (1.00, 0.0)])

    m.part('WardenclyffeOrigin', torso, (0.0, .86, 4.96))
    m.part('AirMuzzle', torso, (0.0, .86, 4.96))

    # 4. RIGHT ARM (-X) + AC ALTERNATING CURRENT INDUCTION STAFF ('StaffPivot' -> 'StaffSlide')!
    sh_r = (-.98, 0.0, 3.64)
    arm_r = m.part('ArmR', torso, sh_r)
    slab(arm_r, BONE,   (-1.18, 0.0, 3.70), (.60, .74, .40), rot=(0, 22, 0), chamfer=.12)
    slab(arm_r, TEAM,   (-1.26, 0.0, 3.56), (.56, .72, .12), rot=(0, 26, 0), chamfer=.04)
    arm_r.rod(SILVER, (-1.00, -.36, 3.56), (-1.00, -.46, 3.56), .15, 12, .14)

    p_sh_r = Vector((-1.02, 0.0, 3.54))
    p_elb_r = Vector((-1.24, .04, 2.94))
    p_wrs_r = Vector((-1.42, -.38, 2.50))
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
    # Copper wrist induction coil cuff & cobalt sleeve trim!
    arm_r.rod(SILVER, tuple(p_elb_r.lerp(p_wrs_r, .42)), tuple(p_elb_r.lerp(p_wrs_r, .76)),
              .165, 12, .160, level=1)
    arm_r.rod(TEAM, tuple(p_elb_r.lerp(p_wrs_r, .76)), tuple(p_elb_r.lerp(p_wrs_r, .94)),
              .175, 12, .165)

    # Right Fist permanently locked onto ArmR -> ZERO wrist detachment!
    sx, sy, sz = p_wrs_r.x, p_wrs_r.y, p_wrs_r.z
    build_sculpted_fist(arm_r, sx, sy, sz, side_s=-1)

    st_piv, st_sld, tor_ring, p_st_apex = build_ac_tesla_staff(m, arm_r, (sx, sy, sz), l_below=2.46, sc=1.0)
    m.part('StaffApex', st_sld, tuple(p_st_apex))
    m.part('GroundMuzzle', st_sld, tuple(p_st_apex))

    # 5. LEFT ARM (+X) + OPEN CASTING PALM + LEVITATING THROWABLE BALL LIGHTNING ORB!
    sh_l = (.98, 0.0, 3.64)
    arm_l = m.part('ArmL', torso, sh_l)
    slab(arm_l, BONE,   (1.18, 0.0, 3.70), (.60, .74, .40), rot=(0, -22, 0), chamfer=.12)
    slab(arm_l, TEAM,   (1.26, 0.0, 3.56), (.56, .72, .12), rot=(0, -26, 0), chamfer=.04)
    arm_l.rod(SILVER, (1.00, -.36, 3.56), (1.00, -.46, 3.56), .15, 12, .14)

    # Heroic open-palm casting pose: elbow slightly out, forearm angled forward-up!
    p_sh_l = Vector((1.02, 0.0, 3.54))
    p_elb_l = Vector((1.26, -.02, 2.94))
    p_wrs_l = Vector((1.54, -.42, 2.74))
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
    # Copper induction cuff + glowing cyan energy ring + under-arm copper wire loop!
    arm_l.rod(SILVER, tuple(p_elb_l.lerp(p_wrs_l, .42)), tuple(p_elb_l.lerp(p_wrs_l, .76)),
              .165, 12, .160, level=1)
    arm_l.rod(LAMP,   tuple(p_elb_l.lerp(p_wrs_l, .74)), tuple(p_elb_l.lerp(p_wrs_l, .84)),
              .172, 12, .172, level=0)
    arm_l.rod(TEAM,   tuple(p_elb_l.lerp(p_wrs_l, .82)), tuple(p_elb_l.lerp(p_wrs_l, .96)),
              .175, 12, .165)
    arm_l.rod(SILVER, tuple(p_elb_l + Vector((.06, .02, -.14))),
              tuple(p_elb_l.lerp(p_wrs_l, .65) + Vector((.04, -.04, -.16))), .024, 6, .024, level=1)

    # Sculpted 5-finger OPEN CASTING PALM cradling the levitating Ball Lightning Orb!
    build_open_casting_palm(arm_l, p_wrs_l)

    p_ball0 = Vector((p_wrs_l.x + .08, p_wrs_l.y - .12, p_wrs_l.z + .44))
    ball = build_ball_lightning_orb(m, arm_l, p_ball0, radius=.32, sc=1.0)
    m.part('BallLightningOrigin', arm_l, tuple(p_ball0))

    # --- Tesla Arc Combat, Ball Lightning Throw, Wardenclyffe Overload & Transform ---
    waves(arm_r, 'idle_loop', 'rx', 1.4)
    waves(st_piv, 'idle_loop', 'rx', -1.4)
    waves(arm_l, 'idle_loop', 'rx', -2.0)
    waves(ball, 'idle_loop', 'z', .045)
    for clip, turns in (('idle_loop', 1), ('move_loop', 1), ('fire_ground', 2),
                        ('fire_air', 2), ('skill_1', 3), ('skill_2', 4),
                        ('fold', 1), ('deploy', 1)):
        ball.motion(clip, 'rz', [(k / 16, 360.0 * turns * k / 16) for k in range(17)])
        ball.motion(clip, 'rx', [(k / 16, 180.0 * turns * k / 16) for k in range(17)])

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 8), (.50, 0), (.75, -8), (1, 0)])
    st_piv.motion('move_loop', 'rx', [(0, 0), (.25, -8), (.50, 0), (.75, 8), (1, 0)])
    st_sld.motion('move_loop', 'z', [(0, .14), (.50, .16), (1, .14)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -10), (.50, 0), (.75, 10), (1, 0)])

    # BASIC GROUND ATTACK: Aims AC Induction Staff forward to discharge high-voltage arc bolt!
    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -46.0), (.68, -44.0), (1.00, 0.0)])
    st_piv.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, 110.0), (.68, 108.0), (1.00, 0.0)])
    st_sld.motion('fire_ground', 'z', [(0.00, 0.0), (.22, .36), (.68, .32), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.24, -28.0), (.74, -24.0), (1.00, 0.0)])

    # BASIC AIR ATTACK: Elevates AC Staff & Ball Lightning skyward to zap aerial targets!
    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -68.0), (.76, -64.0), (1.00, 0.0)])
    st_piv.motion('fire_air', 'rx', [(0.00, 0.0), (.20, 82.0), (.76, 80.0), (1.00, 0.0)])
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -72.0), (.76, -70.0), (1.00, 0.0)])

    # SKILL 1 — BALL LIGHTNING (tesla_ball_lightning):
    # Draws left hand back charging orb (t=0.22) -> HURLS BallLightningOrb dead-ahead (t=0.46->0.72)!
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.22, 26.0), (.44, -62.0), (.74, -62.0), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rz', [(0.00, 0.0), (.22, 22.0), (.44, -18.0), (.74, -18.0), (1.00, 0.0)])
    # Dead-level forward launch along world -Y while arm_l holds rx = -62°!
    ball.motion('skill_1', 'y', [(0.00, 0.0), (.42, 0.0), (.72, -.95), (.78, 0.0), (1.00, 0.0)])
    ball.motion('skill_1', 'z', [(0.00, 0.0), (.42, 0.0), (.72, -1.75), (.78, 0.0), (1.00, 0.0)])
    # Right AC staff braces & conducts surge power
    arm_r.motion('skill_1', 'rx', [(0.00, 0.0), (.22, -20.0), (.74, -18.0), (1.00, 0.0)])
    st_piv.motion('skill_1', 'rx', [(0.00, 0.0), (.22, 20.0), (.74, 18.0), (1.00, 0.0)])

    # SKILL 2 — WARDENCLYFFE OVERLOAD (tesla_wardenclyffe_overload):
    # Raises AC Staff high skyward & spreads open left hand while back coils fire 10-target EMP!
    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -82.0), (.82, -80.0), (1.00, 0.0)])
    arm_r.motion('skill_2', 'ry', [(0.00, 0.0), (.18, 22.0),  (.82, 22.0),  (1.00, 0.0)])
    st_piv.motion('skill_2', 'rx', [(0.00, 0.0), (.18, 56.0), (.82, 54.0), (1.00, 0.0)])
    st_sld.motion('skill_2', 'z', [(0.00, 0.0), (.18, .44),  (.82, .46),  (1.00, 0.0)])
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -44.0), (.82, -44.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'ry', [(0.00, 0.0), (.18, -28.0), (.82, -28.0), (1.00, 0.0)])

    # FULL TRANSFORM: Compact crouch ('fold') — AC Staff slides cleanly UP +1.04m!
    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -6.0), (.78, -14.0), (1.00, -14.0)])
    st_piv.motion('fold', 'rx', [(0.00, 0.0), (.22, 6.0), (.78, 14.0), (1.00, 14.0)])
    st_sld.motion('fold', 'z', [(0.00, 0.0), (.18, .18), (.72, 1.04), (1.00, 1.04)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -16.0), (.78, -42.0), (1.00, -42.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -14.0), (.24, -12.0), (.78, -2.0), (1.00, 0.0)])
    st_piv.motion('deploy', 'rx', [(0.00, 14.0), (.24, 12.0), (.78, 2.0), (1.00, 0.0)])
    st_sld.motion('deploy', 'z', [(0.00, 1.04), (.22, .98), (.76, .02), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -42.0), (.24, -36.0), (.78, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Nikola Tesla Titan Assembly
# ---------------------------------------------------------------------------

def build_nikola_tesla_titan(lod):
    m = Model('NikolaTeslaTitan', 94, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.26))

    build_tesla_legs(m, pelvis)
    build_tesla_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .026)
    waves(pelvis, 'move_loop', 'z', .052, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.22, .04), (.44, -.12), (.74, -.10), (1.00, 0.0)])
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.18, .08), (.82, .08), (1.00, 0.0)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.18), (.72, -1.06), (1.00, -1.06)])
    pelvis.motion('deploy', 'z', [(0.00, -1.06), (.22, -1.00), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='nikola_tesla',
        build_fn=build_nikola_tesla_titan,
        theme=TESLA_THEME,
        accent_cfg=TESLA_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )