"""Standalone Mythology Titan: 04. Susanoo — Tempest Samurai Titan (Seamless Wrist Blade Fix).
Strictly aligned to '04. SUSANOO (TEMPEST SAMURAI TITAN)' hero & 3-view turnaround sheet.
Fixes:
  - Corrected Left Forearm Plasma Tanto Orientation & Seamless Geometry:
      * Straight edge sits on the FRONT (+e_fwd_l / -Y, next to the fist); curved glowing
        cyan cutting bevel sits on the REAR (-e_fwd_l / +Y, under the pod) and sweeps
        forward to meet the straight front edge at ONE single razor-sharp tip!
      * Uses an exact angle-bisector wedge so Prism 1 (straight body) and Prism 2 (swept
        tip) share a flush front edge and exact rear transition vertex with ZERO kink,
        ZERO crack, and ZERO split prongs.
  - Right-hand Plasma Odachi segments slightly overlap and converge cleanly to a single tip.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.68m head, ~5.58m Storm Ring apex).
"""
from pathlib import Path
from math import cos, sin, tan, atan2, pi
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *

# Tempest Samurai Titan palette: ceramic white, deep samurai cobalt, dark gunmetal & electric cyan
SUSANOO_THEME = {
    'ink': (.012, .016, .028),
    'dark': (.048, .064, .098),
    'steel': (.19, .24, .32),
    'silver': (.54, .60, .68),
    'bone': (.88, .91, .95),
    'team': (.08, .32, .82),
    'lamp': (.16, .95, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for Odachi edge, wrist blade & ring lightning
SUSANOO_PLASMA = {
    'name': 'BS_SusanooPlasma',
    'color': (.22, .93, 1.0),
    'metal': .08,
    'rough': .08,
    'alpha': .58,
    'emission': 3.6,
}
REF_IMAGE = 'Gemini_Generated_Image_2ef8fc7312147351 (2).png'

EXTRA_CLIPS = {
    'skill_1': (236, 36),
    'skill_2_charge': (280, 48),
    'skill_2': (336, 48),
}


# ---------------------------------------------------------------------------
# Reusable 8-Orb Raijin Storm Ring Builder — Shared with hq_susanoo.py
# ---------------------------------------------------------------------------

def build_storm_ring(m, parent, cx, cy, cz, sc=1.0, prefix=''):
    """Build circular Raijin Storm Ring with 8 discrete orb nodes ('StormOrb1..8') & lightning."""
    ring = m.part(f'{prefix}StormRing', parent, (cx, cy, cz))

    n_seg = 24
    r_ring = 1.18 * sc
    sw = 2.0 * r_ring * sin(pi / n_seg) * 1.12
    for k in range(n_seg):
        ang = k * (2 * pi / n_seg)
        rx = cx + r_ring * cos(ang)
        rz = cz + r_ring * sin(ang)
        rot_y = -ang * 180.0 / pi + 90.0
        slab(ring, STEEL, (rx, cy, rz), (sw, .14 * sc, .14 * sc), rot=(0, rot_y, 0), chamfer=.02 * sc)
        slab(ring, DARK, (cx + (r_ring + .05 * sc) * cos(ang), cy, cz + (r_ring + .05 * sc) * sin(ang)),
             (sw * .92, .12 * sc, .055 * sc), rot=(0, rot_y, 0), level=1)
        slab(ring, LAMP, (cx + (r_ring - .05 * sc) * cos(ang), cy, cz + (r_ring - .05 * sc) * sin(ang)),
             (sw * 1.04, .16 * sc, .05 * sc), rot=(0, rot_y, 0))

    orbs = []
    for idx in range(8):
        ang_deg = 90.0 - idx * 45.0
        rad = ang_deg * pi / 180.0
        ox = cx + r_ring * cos(rad)
        oz = cz + r_ring * sin(rad)
        nx, nz = cos(rad), sin(rad)

        orb_node = m.part(f'{prefix}StormOrb{idx + 1}', ring, (ox, cy, oz))
        orb_node.rod(DARK, (ox, cy - .12 * sc, oz), (ox, cy + .12 * sc, oz),
                     .21 * sc, 12, .21 * sc)
        orb_node.rod(STEEL, (ox, cy - .13 * sc, oz), (ox, cy + .13 * sc, oz),
                     .175 * sc, 12, .175 * sc, level=1)
        orb_node.rod(LAMP, (ox, cy - .145 * sc, oz), (ox, cy + .145 * sc, oz),
                     .13 * sc, 12, .13 * sc)
        p_in = (ox + nx * .16 * sc, cy, oz + nz * .16 * sc)
        p_out = (ox + nx * .34 * sc, cy, oz + nz * .34 * sc)
        orb_node.rod(STEEL, p_in, (ox + nx * .23 * sc, cy, oz + nz * .23 * sc),
                     .10 * sc, 8, .09 * sc, level=1)
        orb_node.rod(ACCENT, (ox + nx * .22 * sc, cy, oz + nz * .22 * sc), p_out,
                     .085 * sc, 8, .078 * sc)
        orb_node.rod(LAMP, (ox + nx * .28 * sc, cy, oz + nz * .28 * sc),
                     (ox + nx * .36 * sc, cy, oz + nz * .36 * sc),
                     .065 * sc, 8, .055 * sc, level=0)

        m.part(f'{prefix}StormOrbOrigin{idx + 1}', orb_node, (ox, cy - .16 * sc, oz))
        orbs.append(orb_node)

    arc_ring = m.part(f'{prefix}RingLightning', ring, (cx, cy, cz))
    for k in range(8):
        a0 = (90.0 - k * 45.0 - 12.0) * pi / 180.0
        am = (90.0 - k * 45.0 - 22.5) * pi / 180.0
        a1 = (90.0 - k * 45.0 - 33.0) * pi / 180.0
        r_a = r_ring + .17 * sc
        r_j = r_ring + (.27 if k % 2 == 0 else .08) * sc
        p0 = (cx + r_a * cos(a0), cy, cz + r_a * sin(a0))
        pm = (cx + r_j * cos(am), cy - .04 * sc, cz + r_j * sin(am))
        p1 = (cx + r_a * cos(a1), cy, cz + r_a * sin(a1))
        arc_ring.rod(ACCENT, p0, pm, .028 * sc, 6, .022 * sc, level=1)
        arc_ring.rod(ACCENT, pm, p1, .028 * sc, 6, .022 * sc, level=1)

    return ring, orbs, arc_ring


# ---------------------------------------------------------------------------
# Reusable Samurai Lamellar Armor & Right-Handed Collinear Arm Builders
# ---------------------------------------------------------------------------

def build_lamellar_panel(part, cx, cy, cz, w, d, h, n_tiers=4, rot=(0, 0, 0), trim_top=True):
    """Build overlapping horizontal Japanese samurai lamellar plates (blue/steel/white)."""
    step_z = h / n_tiers
    for k in range(n_tiers):
        zk = cz + h * .5 - (k + .5) * step_z
        if k == 0 and trim_top:
            slab(part, BONE, (cx, cy, zk), (w * 1.04, d * 1.06, step_z * .92), rot=rot, chamfer=.025)
        else:
            slab(part, TEAM, (cx, cy, zk), (w * (1.0 + k * .02), d, step_z * .84), rot=rot, chamfer=.02)
            slab(part, DARK, (cx, cy, zk - step_z * .38), (w * (.96 + k * .02), d * .88, step_z * .18),
                 rot=rot, level=1)


def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for oriented_prism(..., e1, e2, e3):
      - e_len (e3): unit vector from p_start -> p_end (extrusion axis DOWN the arm)
      - e_fwd (e2): unit vector pointing FORWARD (-Y)
      - e_out     : unit vector pointing OUTWARD (±X based on side_s)
      - e_x   (e1): e_out * side_s (+X) so e_x × e_fwd == +e_len for both arms!
    """
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_detailed_samurai_arm_segments(arm, p_sh, p_elb, p_wrs, side_s):
    """Build high-detail collinear samurai upper arm, circular elbow joint & Kote forearm."""
    orb(arm, DARK, tuple(p_sh), .21, 10)
    arm.rod(STEEL, (p_sh.x, p_sh.y - .18, p_sh.z), (p_sh.x, p_sh.y + .18, p_sh.z), .16, 10, .16, level=1)

    # 1. Collinear Upper Arm (Bicep): e3 = e_ua runs shoulder -> elbow
    l_ua = (p_elb - p_sh).length
    e_ux, e_ufwd, e_ua, e_uout = build_arm_basis(p_sh, p_elb, side_s)
    arm.rod(DARK, tuple(p_sh), tuple(p_elb), .125, 10, .115)
    arm.rod(SILVER, tuple(p_sh + e_ufwd * .11 + e_ua * .08),
            tuple(p_elb + e_ufwd * .10 - e_ua * .06), .036, 8, .034, level=1)
    p_ua_mid = (p_sh + p_elb) * .5
    oriented_prism(arm, BONE, p_ua_mid + e_uout * .02, e_ux, e_ufwd, e_ua,
                   [(-l_ua * .36, .34, .36), (l_ua * .34, .30, .32)], chamfer_ratio=.18)
    oriented_prism(arm, DARK, p_ua_mid + e_uout * .15, e_ux, e_ufwd, e_ua,
                   [(-l_ua * .26, .08, .22), (l_ua * .24, .07, .20)], chamfer_ratio=.14, level=1)
    oriented_prism(arm, TEAM, p_ua_mid - e_ufwd * .14, e_ux, e_ufwd, e_ua,
                   [(-l_ua * .28, .24, .10), (l_ua * .26, .20, .09)], chamfer_ratio=.12, level=1)

    # 2. Mechanical Circular Elbow Drum Joint + Silver Hub Caps + Rear Elbow Guard
    arm.rod(DARK, (p_elb.x - .17, p_elb.y, p_elb.z), (p_elb.x + .17, p_elb.y, p_elb.z), .165, 12, .165)
    arm.rod(STEEL, (p_elb.x - .19, p_elb.y, p_elb.z), (p_elb.x + .19, p_elb.y, p_elb.z), .115, 10, .115, level=1)
    arm.rod(SILVER, (p_elb.x - .205, p_elb.y, p_elb.z), (p_elb.x + .205, p_elb.y, p_elb.z), .068, 8, .068, level=1)
    slab(arm, BONE, (p_elb.x + side_s * .04, p_elb.y + .15, p_elb.z + .02),
         (.24, .14, .28), rot=(16, 0, 0), chamfer=.04, level=1)

    # 3. Collinear Layered Samurai Forearm Vambrace (Kote) + Flared Wrist Cuff: e3 = e_fa
    l_fa = (p_wrs - p_elb).length
    e_fx, e_ffwd, e_fa, e_fout = build_arm_basis(p_elb, p_wrs, side_s)
    arm.rod(DARK, tuple(p_elb), tuple(p_wrs), .115, 10, .100)

    p_fa_mid = (p_elb + p_wrs) * .5
    oriented_prism(arm, BONE, p_fa_mid, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .36, .34, .34), (l_fa * .36, .28, .29)], chamfer_ratio=.18)
    oriented_prism(arm, TEAM, p_fa_mid + e_fout * .15, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .30, .09, .24), (l_fa * .30, .08, .20)], chamfer_ratio=.14, level=1)
    oriented_prism(arm, DARK, p_fa_mid + e_ffwd * .14, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .32, .20, .07), (l_fa * .32, .16, .06)], chamfer_ratio=.10, level=1)
    oriented_prism(arm, DARK, p_wrs - e_fa * .05, e_fx, e_ffwd, e_fa,
                   [(-.045, .28, .28), (.045, .24, .24)], chamfer_ratio=.16)
    oriented_prism(arm, SILVER, p_wrs - e_fa * .09, e_fx, e_ffwd, e_fa,
                   [(-.022, .31, .31), (.022, .30, .30)], chamfer_ratio=.14, level=1)

    return e_fx, e_ffwd, e_fa, e_fout


def build_heavy_left_wrist_blade_pod(m, arm_l, p_elb_l, p_wrs_l, e_out_l, e_fwd_l, e_len_l):
    """Build collinear Left Forearm Plasma Tanto Gauntlet matching Hero, Side View & Detail Breakdown:
      - e_out_l (e1): outward (+X)
      - e_fwd_l (e2): forward (-Y, toward fist)
      - e_len_l (e3): DOWNWARD along forearm axis
      - Blade orientation matches reference 1:1:
          * Straight edge sits on the FRONT (+e_fwd_l, next to fist).
          * Curved glowing cyan cutting bevel sits on the REAR (-e_fwd_l, under pod) and
            sweeps smoothly FORWARD to meet the straight front edge at ONE needle-sharp point!
    """
    p_fa_mid_l = (p_elb_l + p_wrs_l) * .5
    p_pod = p_fa_mid_l + e_out_l * .20 - e_fwd_l * .04

    # 1. Twin Bolted Forearm Mounting Straps clamping the pod tightly onto the left vambrace
    for s_st in (-.17, .17):
        p_st = p_fa_mid_l + e_len_l * s_st + e_out_l * .03
        oriented_prism(arm_l, DARK, p_st, e_out_l, e_fwd_l, e_len_l,
                       [(-.042, .38, .36), (.042, .38, .36)], chamfer_ratio=.14)
        oriented_prism(arm_l, SILVER, p_st + e_out_l * .17, e_out_l, e_fwd_l, e_len_l,
                       [(-.022, .06, .20), (.022, .06, .20)], chamfer_ratio=.12, level=1)

    # 2. Sleek Multi-Layered Armored Receiver Pod (0.68m long collinear along e_len_l)
    oriented_prism(arm_l, DARK, p_pod, e_out_l, e_fwd_l, e_len_l,
                   [(-.34, .18, .32), (.34, .16, .28)], chamfer_ratio=.15)
    oriented_prism(arm_l, STEEL, p_pod + e_out_l * .06, e_out_l, e_fwd_l, e_len_l,
                   [(-.28, .10, .26), (.28, .09, .22)], chamfer_ratio=.14, level=1)
    oriented_prism(arm_l, BONE, p_pod + e_out_l * .02 + e_fwd_l * .14, e_out_l, e_fwd_l, e_len_l,
                   [(-.26, .16, .09), (.30, .14, .08)], chamfer_ratio=.14)
    oriented_prism(arm_l, TEAM, p_pod + e_out_l * .04 - e_fwd_l * .14, e_out_l, e_fwd_l, e_len_l,
                   [(-.30, .14, .08), (.24, .12, .07)], chamfer_ratio=.14, level=1)

    # 3. Three Circular Recessed Vent Ports vertically aligned down the outer pod flank
    for k in range(3):
        p_v = p_pod + e_out_l * .115 + e_len_l * (-.14 + k * .11) - e_fwd_l * .01
        arm_l.rod(DARK, tuple(p_v - e_out_l * .02), tuple(p_v + e_out_l * .022), .036, 10, .034, level=1)
        arm_l.rod(SILVER, tuple(p_v), tuple(p_v + e_out_l * .026), .028, 10, .026, level=1)
        arm_l.rod(LAMP, tuple(p_v + e_out_l * .012), tuple(p_v + e_out_l * .030), .017, 8, .015, level=0)

    # 4. Twin Compact Parallel Stabilizer Barrels pointing UPWARD along forearm (-e_len_l)
    for off_f, l_top, rad_b in ((-.075, .58, .046), (.045, .50, .040)):
        pb0 = p_pod + e_fwd_l * off_f + e_out_l * .01 - e_len_l * .16
        pb1 = p_pod + e_fwd_l * off_f + e_out_l * .01 - e_len_l * l_top
        arm_l.rod(DARK, tuple(pb0), tuple(pb1), rad_b, 10, rad_b * .88, level=1)
        arm_l.rod(STEEL, tuple(pb1 + e_len_l * .11), tuple(pb1 - e_len_l * .02),
                  rad_b * 1.16, 10, rad_b * 1.04, level=1)
        arm_l.rod(LAMP, tuple(pb1 + e_len_l * .02), tuple(pb1 - e_len_l * .03),
                  rad_b * .56, 8, rad_b * .44, level=0)

    # 5. Armored Blade-Projector Collar & Twin Clamp Jaws at bottom end of pod (+e_len_l)
    p_emit = p_pod + e_len_l * .34
    oriented_prism(arm_l, TEAM, p_emit, e_out_l, e_fwd_l, e_len_l,
                   [(-.06, .18, .28), (.08, .14, .24)], chamfer_ratio=.16)
    for s_j in (-1, 1):
        p_jaw = p_emit + e_len_l * .12 + e_out_l * (s_j * .058) + e_fwd_l * .01
        oriented_prism(arm_l, DARK, p_jaw, e_out_l, e_fwd_l, e_len_l,
                       [(-.08, .038, .22), (.12, .024, .12)], chamfer_ratio=.14)

    # 6. SEAMLESS, RIGHT-SIDE-UP PLASMA TANTO BLADE (Exact Angle-Bisector Miter Geometry!)
    #   - Straight front edge at f_front = +0.105 (next to fist, runs dead-straight to tip!)
    #   - Rear cutting edge at f_rear = -0.135 (under pod), sweeping forward from s_belly -> s_tip
    #   - ZERO kink, ZERO crack, ZERO split prongs — all edges converge on ONE single point p_tip_l!
    p_b0 = p_emit + e_len_l * .02
    f_front = .105
    f_rear = -.135
    w_blade = f_front - f_rear     # 0.240m full blade width
    f_mid = (f_front + f_rear) * .5
    s_belly = .46                  # Straight body length
    h_sweep = .58                  # Swept Kissaki tip length
    s_tip = s_belly + h_sweep      # 1.04m total blade length past emitter

    # Exact angle bisector for Prism 2 so its front edge is 100% coplanar with f_front
    # and its rear edge meets (f_rear, s_belly) with 0.000m step!
    theta = atan2(w_blade, h_sweep) * .5
    ct, st = cos(theta), sin(theta)
    r_max = w_blade / (2.0 * st)
    w_base = 2.0 * r_max * tan(theta)

    e_bis = (ct * e_len_l + st * e_fwd_l).normalized()
    e_perp = (-st * e_len_l + ct * e_fwd_l).normalized()

    p_root_f = p_b0 + e_fwd_l * f_front
    p_root_r = p_b0 + e_fwd_l * f_rear
    p_belly_r = p_b0 + e_fwd_l * f_rear + e_len_l * s_belly
    p_tip_l = p_b0 + e_fwd_l * f_front + e_len_l * s_tip

    # Translucent Cyan Blade Body — Prism 1 (straight root -> s_belly) + Prism 2 (exact mitered tip!)
    p_c1 = p_b0 + e_fwd_l * f_mid + e_len_l * (s_belly * .5)
    oriented_prism(arm_l, ACCENT, p_c1, e_out_l, e_fwd_l, e_len_l,
                   [(-s_belly * .5, .036, w_blade), (s_belly * .5, .032, w_blade)],
                   chamfer_ratio=.08)

    p_c2 = p_tip_l - e_bis * (r_max * .5)
    oriented_prism(arm_l, ACCENT, p_c2, e_out_l, e_perp, e_bis,
                   [(-r_max * .5, .031, w_base), (r_max * .5, .008, .008)],
                   chamfer_ratio=.08)

    # Sleek Metallic Steel Inner Spine Core tucked along the straight front root (matches Hero & Detail!)
    p_sp_mid = p_b0 + e_fwd_l * (f_front - .042) + e_len_l * .20
    oriented_prism(arm_l, STEEL, p_sp_mid, e_out_l, e_fwd_l, e_len_l,
                   [(-.20, .048, .072), (.20, .026, .022)], chamfer_ratio=.12, level=1)

    # Crisp Continuous Glowing Cyan Cutting Perimeter Rods converging DEAD-ON p_tip_l!
    arm_l.rod(LAMP, tuple(p_root_f), tuple(p_tip_l), .016, 8, .006)
    arm_l.rod(LAMP, tuple(p_root_r), tuple(p_belly_r), .016, 8, .016)
    arm_l.rod(LAMP, tuple(p_belly_r), tuple(p_tip_l), .016, 8, .006)
    # Bright cyan inner energy vein tracing straight down the blade centerline toward the tip
    arm_l.rod(LAMP, tuple(p_b0 + e_fwd_l * (f_front - .055) + e_len_l * .06),
              tuple(p_tip_l - e_len_l * .08 - e_fwd_l * .012), .012, 6, .005, level=1)

    m.part('LeftBladeTip', arm_l, tuple(p_tip_l))
    m.part('AirMuzzle', arm_l, tuple(p_tip_l))


# ---------------------------------------------------------------------------
# 1. Susanoo Samurai Legs, 4-Panel Kusazuri Waist Armor & Transform Crouch
# ---------------------------------------------------------------------------

def build_susanoo_legs(m, pelvis):
    """Build heroic Samurai Titan legs, 4-panel lamellar Kusazuri & fold/deploy crouch."""
    slab(pelvis, DARK, (0.0, 0.0, 2.30), (.92, .66, .42), chamfer=.10)
    slab(pelvis, BONE, (0.0, -.26, 2.32), (.54, .30, .28), chamfer=.06)
    slab(pelvis, TEAM, (0.0, -.36, 2.32), (.26, .14, .16), chamfer=.03, level=1)

    k_front = m.part('KusazuriFront', pelvis, (0.0, -.34, 2.20))
    build_lamellar_panel(k_front, 0.0, -.38, 1.84, .46, .12, .72, n_tiers=4, rot=(-10, 0, 0))
    waves(k_front, 'move_loop', 'rx', -10.0, cycles=2)
    k_front.motion('fold', 'rx', [(0.00, 0.0), (.72, -28.0), (1.00, -28.0)])
    k_front.motion('deploy', 'rx', [(0.00, -28.0), (.72, 0.0), (1.00, 0.0)])

    k_back = m.part('KusazuriBack', pelvis, (0.0, .34, 2.20))
    build_lamellar_panel(k_back, 0.0, .42, 1.82, .72, .12, .76, n_tiers=4, rot=(12, 0, 0))
    waves(k_back, 'move_loop', 'rx', 8.0, cycles=2)

    for s, tag in ((-1, 'L'), (1, 'R')):
        ks = m.part('Kusazuri' + tag, pelvis, (s * .52, 0.0, 2.22))
        build_lamellar_panel(ks, s * .64, -.02, 1.88, .16, .66, .74, n_tiers=4, rot=(0, -s * 18, 0))
        waves(ks, 'move_loop', 'ry', -s * 5.0, cycles=2)
        ks.motion('fold', 'ry', [(0.00, 0.0), (.72, -s * 22.0), (1.00, -s * 22.0)])
        ks.motion('deploy', 'ry', [(0.00, -s * 22.0), (.72, 0.0), (1.00, 0.0)])

    for s, label, phase in ((-1, 'L', 0.0), (1, 'R', .5)):
        hx, kx, fx = s * .48, s * .56, s * .63

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.20))
        hip.rod(DARK, (hx, 0.0, 2.20), (kx, -.04, 1.24), .22, 10, .20)
        p_th = Vector(((hx + kx) * .5, -.02, 1.72))
        slab(hip, BONE, (p_th.x + s * .02, -.05, 1.74), (.50, .58, .92),
             rot=(2, -s * 5, 0), chamfer=.12, taper=(.86, .88))
        slab(hip, DARK, (p_th.x + s * .24, -.02, 1.72), (.14, .36, .54),
             rot=(2, -s * 5, 0), chamfer=.04, level=1)

        knee = m.part('Knee' + label, hip, (kx, -.04, 1.24))
        knee.rod(DARK, (kx - .22, -.02, 1.24), (kx + .22, -.02, 1.24), .21, 10, .21)
        slab(knee, TEAM, (kx, -.30, 1.26), (.40, .26, .48), chamfer=.08, taper=(.76, .84))
        slab(knee, LAMP, (kx, -.36, 1.06), (.10, .05, .18), chamfer=.02, level=0)

        knee.rod(DARK, (kx, 0.0, 1.20), (fx, .02, .24), .21, 10, .19)
        p_sh = Vector(((kx + fx) * .5, -.01, .72))
        slab(knee, BONE, (p_sh.x + s * .02, -.02, .72), (.50, .58, .92),
             rot=(-2, -s * 4, 0), chamfer=.12, taper=(.84, .88))
        slab(knee, TEAM, (p_sh.x + s * .22, .08, .66), (.16, .38, .54), chamfer=.04, level=1)
        slab(knee, BONE, (fx, -.02, .34), (.54, .56, .24), chamfer=.07, taper=(1.08, 1.06), level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .24))
        f_yaw = -s * 10.0
        slab(foot, BONE, (fx, -.06, .18), (.50, .62, .24), rot=(0, 0, f_yaw), chamfer=.07)
        slab(foot, TEAM, (fx, -.28, .16), (.44, .32, .18), rot=(0, 0, f_yaw), chamfer=.05, level=1)
        slab(foot, DARK, (fx, .20, .10), (.42, .36, .20), rot=(0, 0, f_yaw), chamfer=.04)
        slab(foot, DARK, (fx, -.38, .09), (.44, .34, .18), rot=(0, 0, f_yaw), chamfer=.04)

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
# 2. Susanoo Upper Body: Kabuto, 8-Orb Storm Ring, Odachi & Seamless Wrist Blade
# ---------------------------------------------------------------------------

def build_susanoo_upper_body(m, pelvis):
    """Build Samurai Torso, Kabuto, 8-Orb Storm Ring, Detailed Arms, Odachi & Wrist Tanto."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.48))

    # 1. Samurai Do Chest Armor, Circular Cyan Core & Thruster Backpack
    slab(torso, DARK, (0.0, 0.0, 2.74), (.74, .56, .56), chamfer=.08)
    for k in range(3):
        slab(torso, TEAM, (0.0, -.26, 2.56 + k * .14), (.44 + k * .08, .16, .10),
             chamfer=.03, level=1)
    slab(torso, DARK, (0.0, .02, 3.38), (1.30, .86, .84), chamfer=.16)
    slab(torso, BONE, (0.0, -.04, 3.42), (1.44, .92, .88), chamfer=.18, taper=(1.12, .92))
    slab(torso, TEAM, (0.0, -.02, 3.80), (1.26, .78, .22), chamfer=.10, level=1)
    for s in (-1, 1):
        slab(torso, BONE, (s * .44, -.38, 3.46), (.52, .26, .48),
             rot=(-8, -s * 12, -s * 14), chamfer=.08)
        slab(torso, DARK, (s * .48, -.48, 3.38), (.30, .10, .12),
             rot=(-8, -s * 12, -s * 14), level=1)
        slab(torso, LAMP, (s * .48, -.49, 3.30), (.20, .04, .045),
             rot=(-8, -s * 12, -s * 14), level=0)

    torso.rod(DARK, (0.0, -.42, 3.38), (0.0, -.54, 3.38), .27, 14, .25)
    torso.rod(STEEL, (0.0, -.48, 3.38), (0.0, -.56, 3.38), .23, 14, .21, level=1)
    orb(torso, LAMP, (0.0, -.55, 3.38), .19, 12)

    slab(torso, BONE, (0.0, .64, 3.42), (.98, .50, .96), chamfer=.12, taper=(.88, .92))
    slab(torso, DARK, (0.0, .86, 3.46), (.54, .14, .54), chamfer=.05, level=1)
    for s in (-1, 1):
        torso.rod(DARK, (s * .28, .68, 3.04), (s * .34, .88, 2.74), .19, 10, .15)
        torso.rod(LAMP, (s * .33, .86, 2.78), (s * .35, .90, 2.70), .10, 8, .08, level=0)

    # 2. Samurai Kabuto Helmet with Solidly Anchored V-Shaped Kuwagata Horns & Shikoro
    head = m.part('Head', torso, (0.0, 0.0, 3.90))
    head.rod(DARK, (0.0, 0.0, 3.80), (0.0, 0.0, 4.04), .19, 10, .17)
    slab(head, BONE, (0.0, .02, 4.34), (.44, .48, .42), chamfer=.12, taper=(.84, .84))
    slab(head, DARK, (0.0, -.16, 4.22), (.32, .22, .26), chamfer=.06)
    slab(head, BONE, (0.0, -.24, 4.10), (.24, .18, .18), rot=(12, 0, 0), chamfer=.04)
    slab(head, LAMP, (0.0, -.26, 4.26), (.28, .05, .065), chamfer=.02)
    slab(head, TEAM, (0.0, -.23, 4.44), (.22, .14, .20), chamfer=.03)
    slab(head, LAMP, (0.0, -.29, 4.46), (.08, .04, .11), level=0)
    for s in (-1, 1):
        p_h0 = Vector((s * .07, -.22, 4.44))
        p_h1 = Vector((s * .26, -.20, 4.64))
        p_h2 = Vector((s * .42, -.16, 4.98))
        e1, e2, e3 = ortho_basis(p_h1 - p_h0, Vector((0, 1, 0)))
        oriented_prism(head, BONE, (p_h0 + p_h1) * .5, e1, e2, e3,
                       [(-(p_h1 - p_h0).length * .54, .095, .11),
                        ((p_h1 - p_h0).length * .54, .085, .10)], chamfer_ratio=.14)
        e1, e2, e3 = ortho_basis(p_h2 - p_h1, Vector((0, 1, 0)))
        oriented_prism(head, SILVER, (p_h1 + p_h2) * .5, e1, e2, e3,
                       [(-(p_h2 - p_h1).length * .52, .082, .10),
                        ((p_h2 - p_h1).length * .52, .035, .03)], chamfer_ratio=.14)
        slab(head, TEAM, (s * .28, .08, 4.18), (.10, .36, .30),
             rot=(0, -s * 22, 0), chamfer=.03, level=1)
    for k in range(3):
        slab(head, TEAM, (0.0, .28 + k * .04, 4.24 - k * .11), (.52 + k * .08, .12, .09),
             rot=(18, 0, 0), chamfer=.02, level=1)

    waves(head, 'idle_loop', 'rz', 5.5)
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])

    # 3. BACK 8-ORB RAIJIN STORM RING ('StormRing' -> 'StormOrb1..8' + 'RingLightning')
    ring, orbs, arc_ring = build_storm_ring(m, torso, 0.0, .86, 4.26, sc=1.08, prefix='')
    waves(ring, 'idle_loop', 'z', .03)
    ring.motion('skill_1', 'z', [(0.00, 0.0), (.22, .16), (.72, .14), (1.00, 0.0)])
    ring.motion('skill_2_charge', 'z', [(0.00, .14), (.50, .26), (1.00, .14)])
    for idx, orb_n in enumerate(orbs):
        t_start = idx / 8.0
        t_peak = min(.98, t_start + .08)
        orb_n.motion('skill_2_charge', 'y', [
            (0.00, 0.0), (t_start, 0.0), (t_peak, -.14), (1.00, -.14),
        ])
    ring.motion('skill_2', 'z', [(0.00, .26), (.20, .38), (.80, .36), (1.00, .26)])
    ring.motion('skill_2', 'ry', [(k / 16, 360.0 * k / 16) for k in range(17)])
    arc_ring.motion('skill_2_charge', 'ry', [(k / 12, -360.0 * k / 12) for k in range(13)])
    arc_ring.motion('skill_2', 'ry', [(k / 16, -720.0 * k / 16) for k in range(17)])
    ring.motion('fold', 'z', [(0.00, 0.0), (.22, -.05), (.80, -.42), (1.00, -.42)])
    ring.motion('deploy', 'z', [(0.00, -.42), (.24, -.36), (.80, .05), (1.00, 0.0)])

    # 4. RIGHT ARM (-X = character's right) + DETAILED ARM + CURVED PLASMA ODACHI
    sh_r = (-.98, 0.0, 3.66)
    arm_r = m.part('ArmR', torso, sh_r)
    build_lamellar_panel(arm_r, -1.24, 0.0, 3.60, .34, .84, .82, n_tiers=4, rot=(0, 24, 0))
    arm_r.rod(STEEL, (-1.00, -.36, 3.58), (-1.00, -.46, 3.58), .16, 12, .14, level=1)

    p_sh_r = Vector((-1.04, 0.0, 3.56))
    p_elb_r = Vector((-1.24, -.06, 2.94))
    p_wrs_r = Vector((-1.40, -.32, 2.48))
    build_detailed_samurai_arm_segments(arm_r, p_sh_r, p_elb_r, p_wrs_r, side_s=-1)

    odachi = m.part('OdachiPivot', arm_r, tuple(p_wrs_r))
    e_bl = Vector((-.46, -.58, -.67)).normalized()
    sp_raw = Vector((-.20, -.55, .80))
    e_spine = (sp_raw - sp_raw.dot(e_bl) * e_bl).normalized()
    e_edge = -e_spine
    e_side = e_bl.cross(e_spine).normalized()
    p_grip = p_wrs_r + e_bl * .04

    # Sculpted 5-Finger Armored Samurai Gauntlet gripping the Odachi hilt right behind the Tsuba
    oriented_prism(odachi, DARK, p_grip - e_side * .02, e_side, e_spine, e_bl,
                   [(-.095, .15, .16), (.095, .15, .16)], chamfer_ratio=.22)
    oriented_prism(odachi, BONE, p_grip - e_side * .065 + e_spine * .02, e_side, e_spine, e_bl,
                   [(-.085, .07, .14), (.085, .07, .14)], chamfer_ratio=.20)
    for k in range(4):
        s_f = -.066 + k * .044
        oriented_prism(odachi, DARK, p_grip + e_bl * s_f + e_edge * .062, e_side, e_spine, e_bl,
                       [(-.017, .15, .052), (.017, .15, .052)], chamfer_ratio=.18)
        oriented_prism(odachi, STEEL, p_grip + e_bl * s_f + e_side * .062, e_side, e_spine, e_bl,
                       [(-.016, .042, .11), (.016, .042, .11)], chamfer_ratio=.14, level=1)
    oriented_prism(odachi, BONE, p_grip + e_bl * .075 + e_spine * .065 + e_side * .035,
                   e_side, e_spine, e_bl, [(-.055, .055, .048), (.055, .048, .042)], chamfer_ratio=.18)

    p_pommel = p_grip - e_bl * .64
    p_tsuba = p_grip + e_bl * .16
    odachi.rod(DARK, tuple(p_pommel), tuple(p_tsuba), .046, 8, .046)
    for k in range(6):
        p_w = p_grip - e_bl * (.12 + k * .085)
        odachi.rod(STEEL, tuple(p_w - e_bl * .02), tuple(p_w + e_bl * .02), .055, 8, .055, level=0)
    odachi.rod(SILVER, tuple(p_pommel - e_bl * .05), tuple(p_pommel + e_bl * .04), .060, 8, .052, level=1)
    oriented_prism(odachi, DARK, p_tsuba, e_side, e_spine, e_bl,
                   [(-.032, .15, .28), (.032, .15, .28)], chamfer_ratio=.16)
    oriented_prism(odachi, SILVER, p_tsuba + e_bl * .04, e_side, e_spine, e_bl,
                   [(-.024, .11, .18), (.024, .11, .18)], chamfer_ratio=.14, level=1)

    prev_p = p_tsuba + e_bl * .04
    blade_segs = [
        (.54, .00, .145, .135),
        (.58, .06, .135, .122),
        (.58, .14, .122, .100),
        (.54, .22, .100, .016),
    ]
    for idx_s, (seg_l, curve_o, w0, w1) in enumerate(blade_segs):
        d_seg = (e_bl + e_spine * curve_o).normalized()
        e_sp_s = e_side.cross(d_seg).normalized()
        e_ed_s = -e_sp_s
        next_p = prev_p + d_seg * seg_l
        mid_p = (prev_p + next_p) * .5
        ov = .02 if idx_s > 0 else 0.0

        sp_thick0 = .068 if idx_s == 0 else .044
        sp_thick1 = .054 if idx_s == 0 else (.012 if idx_s == 3 else .032)
        oriented_prism(odachi, DARK if idx_s == 0 else STEEL, mid_p + e_sp_s * (w0 * .22),
                       e_side, e_sp_s, d_seg,
                       [(-seg_l * .50 - ov, sp_thick0, w0 * .56),
                        ( seg_l * .50, sp_thick1, w1 * .52)], chamfer_ratio=.14)
        if idx_s == 0:
            for j in range(3):
                pv = prev_p + d_seg * (.14 + j * .12) + e_sp_s * (w0 * .32)
                oriented_prism(odachi, SILVER, pv, e_side, e_sp_s, d_seg,
                               [(-.035, .078, .055), (.035, .078, .055)], chamfer_ratio=.10, level=1)
        oriented_prism(odachi, ACCENT, mid_p + e_ed_s * (w0 * .28),
                       e_side, e_ed_s, d_seg,
                       [(-seg_l * .50 - ov, .030, w0 * .66), (seg_l * .50, .012, w1 * .68)],
                       chamfer_ratio=.16)
        odachi.rod(LAMP, tuple(prev_p + e_ed_s * (w0 * .56)),
                   tuple(next_p + e_ed_s * (w1 * .50)),
                   .015 if idx_s < 3 else .012, 6, .006 if idx_s == 3 else .014, level=0)
        prev_p = next_p

    m.part('OdachiTip', odachi, tuple(prev_p))
    m.part('SlashOrigin', torso, (0.0, -1.65, 2.85))
    m.part('GroundMuzzle', odachi, tuple(prev_p))

    # 5. LEFT ARM (+X = character's left) + DETAILED ARM + SEAMLESS WRIST PLASMA TANTO!
    sh_l = (.98, 0.0, 3.66)
    arm_l = m.part('ArmL', torso, sh_l)
    build_lamellar_panel(arm_l, 1.24, 0.0, 3.60, .34, .84, .82, n_tiers=4, rot=(0, -24, 0))
    arm_l.rod(STEEL, (1.00, -.36, 3.58), (1.00, -.46, 3.58), .16, 12, .14, level=1)

    p_sh_l = Vector((1.04, 0.0, 3.56))
    p_elb_l = Vector((1.24, -.06, 2.94))
    p_wrs_l = Vector((1.34, -.26, 2.44))
    e_out_l, e_fwd_l, e_len_l, _ = build_detailed_samurai_arm_segments(
        arm_l, p_sh_l, p_elb_l, p_wrs_l, side_s=1
    )

    # Detailed Clenched Armored Left Fist seated cleanly at wrist end (+e_len_l)
    p_fist_l = p_wrs_l + e_len_l * .09
    oriented_prism(arm_l, DARK, p_fist_l, e_out_l, e_fwd_l, e_len_l,
                   [(-.09, .15, .17), (.09, .14, .16)], chamfer_ratio=.22)
    oriented_prism(arm_l, BONE, p_fist_l + e_out_l * .065 + e_fwd_l * .01, e_out_l, e_fwd_l, e_len_l,
                   [(-.075, .06, .15), (.075, .055, .14)], chamfer_ratio=.20)
    for k in range(4):
        s_f = -.06 + k * .04
        oriented_prism(arm_l, DARK, p_fist_l + e_fwd_l * s_f - e_out_l * .055 + e_len_l * .03,
                       e_out_l, e_fwd_l, e_len_l, [(-.045, .07, .034), (.045, .07, .034)], chamfer_ratio=.18)
    oriented_prism(arm_l, BONE, p_fist_l + e_fwd_l * .085 - e_out_l * .035,
                   e_out_l, e_fwd_l, e_len_l, [(-.045, .065, .048), (.045, .055, .042)], chamfer_ratio=.18)

    # Seamless, Right-Side-Up Left Wrist Plasma Tanto Gauntlet Pod
    build_heavy_left_wrist_blade_pod(m, arm_l, p_elb_l, p_wrs_l, e_out_l, e_fwd_l, e_len_l)

    # --- Fluid Samurai Combat, Crescent Slash, Eightfold Execution & Transform Animations ---
    waves(arm_r, 'idle_loop', 'rx', 2.2)
    waves(arm_l, 'idle_loop', 'rx', -2.2)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 14), (.50, 0), (.75, -14), (1, 0)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -14), (.50, 0), (.75, 14), (1, 0)])

    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.20, -64.0), (.52, -46.0), (.82, -16.0), (1.00, 0.0)])
    arm_r.motion('fire_ground', 'rz', [(0.00, 0.0), (.20, -34.0), (.52, 54.0), (.82, 18.0), (1.00, 0.0)])
    odachi.motion('fire_ground', 'rx', [(0.00, 0.0), (.20, -18.0), (.52, -32.0), (.82, -10.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -28.0), (.72, -22.0), (1.00, 0.0)])

    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.18, -108.0), (.72, -108.0), (1.00, 0.0)])
    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.22, -82.0), (.58, -68.0), (1.00, 0.0)])
    arm_r.motion('fire_air', 'rz', [(0.00, 0.0), (.22, -28.0), (.58, 38.0), (1.00, 0.0)])

    arm_r.motion('skill_1', 'rx', [
        (0.00, 0.0), (.24, -76.0), (.36, -74.0), (.58, -56.0), (.82, -28.0), (1.00, 0.0),
    ])
    arm_r.motion('skill_1', 'rz', [
        (0.00, 0.0), (.24, -54.0), (.36, -54.0), (.58, 68.0), (.82, 48.0), (1.00, 0.0),
    ])
    odachi.motion('skill_1', 'rx', [
        (0.00, 0.0), (.24, -12.0), (.58, -38.0), (.82, -24.0), (1.00, 0.0),
    ])
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.24, -46.0), (.58, -22.0), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rz', [(0.00, 0.0), (.24, -22.0), (.58, 28.0), (1.00, 0.0)])

    arm_r.motion('skill_2_charge', 'rx', [(0.00, -32.0), (.50, -38.0), (1.00, -32.0)])
    arm_r.motion('skill_2_charge', 'rz', [(0.00, -24.0), (.50, -28.0), (1.00, -24.0)])
    arm_l.motion('skill_2_charge', 'rx', [(0.00, -52.0), (.50, -58.0), (1.00, -52.0)])

    arm_r.motion('skill_2', 'rx', [
        (0.00, -58.0), (.16, -78.0), (.34, -48.0), (.52, -82.0),
        (.70, -46.0), (.86, -74.0), (1.00, -58.0),
    ])
    arm_r.motion('skill_2', 'rz', [
        (0.00, -48.0), (.18, 62.0), (.36, -52.0), (.54, 66.0),
        (.72, -48.0), (.88, 58.0), (1.00, -48.0),
    ])
    odachi.motion('skill_2', 'rx', [
        (0.00, -22.0), (.18, -42.0), (.36, -14.0), (.54, -44.0),
        (.72, -16.0), (.88, -38.0), (1.00, -22.0),
    ])
    arm_l.motion('skill_2', 'rx', [
        (0.00, -68.0), (.18, -44.0), (.36, -78.0), (.54, -46.0),
        (.72, -74.0), (.88, -44.0), (1.00, -68.0),
    ])
    arm_l.motion('skill_2', 'rz', [
        (0.00, 36.0), (.18, -42.0), (.36, 40.0), (.54, -44.0),
        (.72, 36.0), (.88, -38.0), (1.00, 36.0),
    ])

    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -12.0), (.78, -38.0), (1.00, -38.0)])
    arm_r.motion('fold', 'rz', [(0.00, 0.0), (.22, 8.0), (.78, 28.0), (1.00, 28.0)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -14.0), (.78, -44.0), (1.00, -44.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -38.0), (.24, -34.0), (.78, -4.0), (1.00, 0.0)])
    arm_r.motion('deploy', 'rz', [(0.00, 28.0), (.24, 24.0), (.78, 3.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -44.0), (.24, -38.0), (.78, -5.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Susanoo Titan Assembly
# ---------------------------------------------------------------------------

def build_susanoo_titan(lod):
    m = Model('SusanooTitan', 67, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.30))

    build_susanoo_legs(m, pelvis)
    build_susanoo_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .030)
    waves(pelvis, 'move_loop', 'z', .056, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.24, .06), (.58, -.10), (1.00, 0.0)])
    pelvis.motion('skill_2_charge', 'z', [(0.00, -.12), (.50, -.16), (1.00, -.12)])
    pelvis.motion('skill_2', 'z', [(0.00, -.06), (.25, .08), (.50, -.08), (.75, .08), (1.00, -.06)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.18), (.72, -1.08), (1.00, -1.08)])
    pelvis.motion('deploy', 'z', [(0.00, -1.08), (.22, -1.02), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='susanoo',
        build_fn=build_susanoo_titan,
        theme=SUSANOO_THEME,
        accent_cfg=SUSANOO_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.2,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )