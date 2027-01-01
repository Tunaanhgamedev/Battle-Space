"""Standalone Mythology Titan: 10. Ares — Warlord Berserker Titan (+30° Raised Downward Axe).
Strictly aligned to '10. ARES (WARLORD BERSERKER TITAN)' hero art & 3-view turnaround sheet.
Key Adjustment:
  - Raised Battle Axe Stance (+30° higher than straight-down):
      * e_ax = (-0.35, -0.70, -0.62) (~38° below horizontal, lifted +32.9° upward from
        previous straight-down pose) so the heavy double-bladed plasma axe points cleanly
        downward-forward in a commanding combat-ready grip with apex tip at z ~ 1.36m.
      * Compact rear pommel (-0.66m) & slightly forward-set right forearm clear the spiked
        vambrace cleanly with ZERO clipping.
      * Re-tuned 'fire_ground', 'fire_air', 'skill_1', 'skill_2' & 'fold'/'deploy' to match
        the raised +30° resting angle with natural wrist arcs and edge-first chops.
  - Preserves the Re-Sculpted Badass Spartan Corinthian Helmet (sharp V-chevron brow, fierce
    triangular cyan eyes, clean angular cheek-guards & 12-blade royal-blue mohawk crest).
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.92m Spartan plume crest).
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

# Warlord Berserker palette: ceramic white, Spartan royal blue, dark gunmetal, bright steel & cyan
ARES_THEME = {
    'ink': (.012, .016, .028),
    'dark': (.048, .064, .098),
    'steel': (.21, .26, .35),
    'silver': (.66, .71, .78),   # Bright brushed titanium-steel for spikes, axe cheeks & shield
    'bone': (.89, .91, .95),
    'team': (.09, .33, .82),
    'lamp': (.16, .95, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for Double Battle Axe Blades & Energy Core
ARES_PLASMA = {
    'name': 'BS_AresPlasma',
    'color': (.22, .94, 1.0),
    'metal': .08,
    'rough': .08,
    'alpha': .56,
    'emission': 3.6,
}
REF_IMAGE = 'Gemini_Generated_Image_f476205bcaf89840 (5)_3.png'

EXTRA_CLIPS = {
    'skill_1': (236, 44),   # 8-missile shoulder salvo + overhead downward plasma axe cleave!
    'skill_2': (288, 44),   # Forward spiked-shield berserker ramming charge!
}


# ---------------------------------------------------------------------------
# Reusable Warlord Arm, Double Plasma Axe, Spiked Shield & Shoulder Pods
# ---------------------------------------------------------------------------

def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for downward arm segments."""
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_warlord_arm_segments(arm, p_sh, p_elb, p_wrs, side_s):
    """Build ultra-detailed spiked Warlord upper arm, spiked elbow drum & badass vambrace."""
    orb(arm, DARK, tuple(p_sh), .24, 10)
    arm.rod(STEEL, (p_sh.x, p_sh.y - .20, p_sh.z), (p_sh.x, p_sh.y + .20, p_sh.z), .18, 10, .18, level=1)

    # Massive Layered Spiked Warlord Pauldron (4 conical steel spikes!)
    orb(arm, BONE, (side_s * 1.20, 0.0, 3.74), .38, 14)
    slab(arm, BONE, (side_s * 1.32, 0.0, 3.74), (.68, .88, .50),
         rot=(0, -side_s * 26, 0), chamfer=.15, taper=(.86, .90))
    slab(arm, TEAM, (side_s * 1.42, 0.0, 3.58), (.62, .84, .18),
         rot=(0, -side_s * 32, 0), chamfer=.06)
    slab(arm, TEAM, (side_s * 1.08, 0.0, 3.92), (.24, .82, .22),
         rot=(0, -side_s * 16, 0), chamfer=.05, level=1)
    arm.rod(DARK, (side_s * 1.06, -.40, 3.58), (side_s * 1.06, -.50, 3.58), .19, 12, .17)
    arm.rod(SILVER, (side_s * 1.06, -.44, 3.58), (side_s * 1.06, -.52, 3.58), .11, 10, .10, level=1)

    sp_specs = [
        ((side_s * 1.18,  .00, 3.98), (side_s * 1.24,  .00, 4.30), .068),
        ((side_s * 1.42, -.16, 3.84), (side_s * 1.66, -.22, 4.02), .062),
        ((side_s * 1.46,  .16, 3.84), (side_s * 1.70,  .22, 4.00), .062),
        ((side_s * 1.54,  .00, 3.64), (side_s * 1.84,  .00, 3.70), .066),
    ]
    for p0_s, p1_s, r_s in sp_specs:
        arm.rod(DARK, p0_s, tuple(Vector(p0_s).lerp(Vector(p1_s), .25)), r_s * 1.25, 8, r_s * 1.05, level=1)
        arm.rod(SILVER, p0_s, p1_s, r_s, 8, .012)

    # Collinear Heavy Bicep Armor with Hydraulic Piston
    l_ua = (p_elb - p_sh).length
    e_ux, e_ufwd, e_ua, e_uout = build_arm_basis(p_sh, p_elb, side_s)
    arm.rod(DARK, tuple(p_sh), tuple(p_elb), .145, 10, .135)
    arm.rod(SILVER, tuple(p_sh + e_ufwd * .13 + e_ua * .06),
            tuple(p_elb + e_ufwd * .12 - e_ua * .06), .042, 8, .038, level=1)
    p_ua_mid = (p_sh + p_elb) * .5
    oriented_prism(arm, BONE, p_ua_mid + e_uout * .02, e_ux, e_ufwd, e_ua,
                   [(-l_ua * .36, .38, .40), (l_ua * .34, .34, .36)], chamfer_ratio=.18)
    oriented_prism(arm, DARK, p_ua_mid + e_uout * .17, e_ux, e_ufwd, e_ua,
                   [(-l_ua * .24, .09, .24), (l_ua * .24, .08, .22)], chamfer_ratio=.14, level=1)

    # Circular Elbow Drum + Silver Hub Caps + Rear Elbow Blade-Spike
    arm.rod(DARK, (p_elb.x - .19, p_elb.y, p_elb.z), (p_elb.x + .19, p_elb.y, p_elb.z), .185, 12, .185)
    arm.rod(SILVER, (p_elb.x - .22, p_elb.y, p_elb.z), (p_elb.x + .22, p_elb.y, p_elb.z), .095, 10, .095, level=1)
    slab(arm, BONE, (p_elb.x + side_s * .06, p_elb.y + .16, p_elb.z + .02),
         (.26, .16, .30), rot=(16, 0, 0), chamfer=.05, level=1)
    arm.rod(SILVER, (p_elb.x + side_s * .10, p_elb.y + .16, p_elb.z + .04),
            (p_elb.x + side_s * .32, p_elb.y + .34, p_elb.z + .10), .055, 8, .010, level=1)

    # Badass Spiked Warlord Forearm Vambrace (Gauntlet)
    l_fa = (p_wrs - p_elb).length
    e_fx, e_ffwd, e_fa, e_fout = build_arm_basis(p_elb, p_wrs, side_s)
    arm.rod(DARK, tuple(p_elb), tuple(p_wrs), .135, 10, .120)
    p_fa_mid = (p_elb + p_wrs) * .5

    oriented_prism(arm, BONE, p_fa_mid, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .42, .42, .44), (l_fa * .36, .34, .36)], chamfer_ratio=.18)
    oriented_prism(arm, TEAM, p_fa_mid + e_fout * .19, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .34, .11, .30), (l_fa * .32, .10, .24)], chamfer_ratio=.14)
    oriented_prism(arm, STEEL, p_fa_mid + e_ffwd * .17, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .32, .22, .08), (l_fa * .32, .18, .07)], chamfer_ratio=.12, level=1)
    oriented_prism(arm, LAMP, p_fa_mid + e_fout * .23 - e_fa * .02, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .20, .035, .075), (l_fa * .18, .030, .065)], chamfer_ratio=.08, level=0)
    for s_sp in (-.14, .10):
        ps0 = p_fa_mid + e_fout * .20 + e_fa * s_sp
        ps1 = ps0 + e_fout * .22 - e_fa * .05
        arm.rod(DARK, tuple(ps0), tuple(ps0.lerp(ps1, .28)), .058, 8, .048, level=1)
        arm.rod(SILVER, tuple(ps0), tuple(ps1), .048, 8, .009)
    oriented_prism(arm, DARK, p_wrs - e_fa * .05, e_fx, e_ffwd, e_fa,
                   [(-.048, .34, .35), (.048, .30, .31)], chamfer_ratio=.16)
    oriented_prism(arm, SILVER, p_wrs - e_fa * .09, e_fx, e_ffwd, e_fa,
                   [(-.024, .38, .39), (.024, .36, .37)], chamfer_ratio=.14, level=1)

    return e_fx, e_ffwd, e_fa, e_fout


def build_double_plasma_battle_axe(m, parent, p_grip, e_ax, sc=1.0):
    """Build Ares's +30° Raised Downward-Forward Double-Headed Plasma Battle Axe ('AxePivot').
    e_ax points downward-forward (~38° below horizontal); blades lie vertically front-to-back
    so every chop slices edge-first straight through the target!
    """
    e3 = e_ax.normalized()  # Downward-forward along haft toward the double plasma axe head
    raw_bl = Vector((-.24, -.97, 0.0))
    e_bl = (raw_bl - raw_bl.dot(e3) * e3).normalized()
    e_flat = e_bl.cross(e3).normalized()  # Strictly right-handed: e_flat × e_bl == +e3!

    axe_piv = m.part('AxePivot', parent, tuple(p_grip))

    # 1. Sculpted Heavy 5-Finger Warlord Gauntlet wrapped DEAD-TIGHT around the axe haft!
    oriented_prism(axe_piv, DARK, p_grip - e_flat * (.02 * sc), e_flat, e_bl, e3,
                   [(-.095 * sc, .165 * sc, .175 * sc), (.095 * sc, .165 * sc, .175 * sc)],
                   chamfer_ratio=.22)
    oriented_prism(axe_piv, BONE, p_grip - e_flat * (.072 * sc), e_flat, e_bl, e3,
                   [(-.085 * sc, .072 * sc, .155 * sc), (.085 * sc, .072 * sc, .155 * sc)],
                   chamfer_ratio=.20)
    for k in range(4):
        sf = (-.066 + k * .044) * sc
        oriented_prism(axe_piv, DARK, p_grip + e3 * sf + e_flat * (.068 * sc), e_flat, e_bl, e3,
                       [(-.018 * sc, .056 * sc, .165 * sc), (.018 * sc, .056 * sc, .165 * sc)],
                       chamfer_ratio=.18)
        oriented_prism(axe_piv, STEEL, p_grip + e3 * sf + e_bl * (.072 * sc), e_flat, e_bl, e3,
                       [(-.016 * sc, .11 * sc, .048 * sc), (.016 * sc, .11 * sc, .048 * sc)],
                       chamfer_ratio=.14, level=1)
    oriented_prism(axe_piv, BONE, p_grip + e3 * (.080 * sc) + e_bl * (.068 * sc) + e_flat * (.02 * sc),
                   e_flat, e_bl, e3,
                   [(-.050 * sc, .058 * sc, .052 * sc), (.050 * sc, .050 * sc, .044 * sc)],
                   chamfer_ratio=.18)

    # 2. Reinforced Warlord Battle-Axe Haft (compact -0.66m pommel -> +1.08m head, +1.68m tip)
    p_butt = p_grip - e3 * (.66 * sc)
    p_col  = p_grip + e3 * (.52 * sc)
    p_head = p_grip + e3 * (1.08 * sc)
    p_top  = p_grip + e3 * (1.68 * sc)

    axe_piv.rod(DARK, tuple(p_butt + e3 * (.14 * sc)), tuple(p_head + e3 * (.32 * sc)),
                .054 * sc, 10, .060 * sc)
    for k in range(4):
        pr = p_grip + e3 * ((-.36 + k * .115) * sc)
        axe_piv.rod(STEEL, tuple(pr - e3 * (.022 * sc)), tuple(pr + e3 * (.022 * sc)),
                    .066 * sc, 10, .066 * sc, level=1)
    axe_piv.rod(SILVER, tuple(p_butt + e3 * (.10 * sc)), tuple(p_butt + e3 * (.22 * sc)),
                .102 * sc, 10, .078 * sc, level=1)
    axe_piv.rod(STEEL, tuple(p_butt), tuple(p_butt + e3 * (.12 * sc)), .016 * sc, 8, .086 * sc)

    # Armored Shaft Collar + Curved Power Conduit Hose looping cleanly into rear of axe head!
    axe_piv.rod(STEEL, tuple(p_col - e3 * (.08 * sc)), tuple(p_col + e3 * (.12 * sc)),
                .096 * sc, 10, .088 * sc)
    axe_piv.rod(SILVER, tuple(p_col + e3 * (.10 * sc)), tuple(p_col + e3 * (.22 * sc)),
                .086 * sc, 10, .100 * sc, level=1)
    hose_pts = [
        p_col + e3 * (.12 * sc) - e_bl * (.07 * sc),
        p_col + e3 * (.24 * sc) - e_bl * (.20 * sc),
        p_head - e3 * (.20 * sc) - e_bl * (.22 * sc),
        p_head - e3 * (.06 * sc) - e_bl * (.12 * sc),
    ]
    for hp0, hp1 in zip(hose_pts, hose_pts[1:]):
        axe_piv.rod(DARK, tuple(hp0), tuple(hp1), .032 * sc, 8, .032 * sc, level=1)
        axe_piv.rod(LAMP, tuple((hp0 + hp1) * .5 - e3 * (.02 * sc)),
                    tuple((hp0 + hp1) * .5 + e3 * (.02 * sc)), .038 * sc, 6, .038 * sc, level=0)

    # 3. HEAVY CENTRAL AXE SOCKET + VERTICAL GLOWING CYAN CORE + FORWARD SPEAR SPIKE!
    oriented_prism(axe_piv, DARK, p_head, e_flat, e_bl, e3,
                   [(-.36 * sc, .22 * sc, .28 * sc), (.36 * sc, .20 * sc, .24 * sc)],
                   chamfer_ratio=.16)
    oriented_prism(axe_piv, STEEL, p_head, e_flat, e_bl, e3,
                   [(-.30 * sc, .25 * sc, .22 * sc), (.30 * sc, .23 * sc, .19 * sc)],
                   chamfer_ratio=.14, level=1)
    oriented_prism(axe_piv, LAMP, p_head, e_flat, e_bl, e3,
                   [(-.24 * sc, .28 * sc, .086 * sc), (.24 * sc, .27 * sc, .078 * sc)],
                   chamfer_ratio=.10)
    axe_piv.rod(DARK, tuple(p_head + e3 * (.32 * sc)), tuple(p_head + e3 * (.44 * sc)),
                .125 * sc, 8, .098 * sc)
    axe_piv.rod(SILVER, tuple(p_head + e3 * (.40 * sc)), tuple(p_top), .092 * sc, 8, .012 * sc)

    # 4. SYMMETRIC TWIN SMOOTH 7-SEGMENT CRESCENT PLASMA AXE BLADES
    for sb in (-1, 1):
        eb_s = e_bl * sb
        e_cu = e3 * sb
        p_chk = p_head + eb_s * (.26 * sc)
        oriented_prism(axe_piv, STEEL, p_chk, e_flat, e_cu, eb_s,
                       [(-.16 * sc, .16 * sc, .42 * sc), (.18 * sc, .095 * sc, .64 * sc)],
                       chamfer_ratio=.16)
        oriented_prism(axe_piv, SILVER, p_chk + eb_s * (.04 * sc), e_flat, e_cu, eb_s,
                       [(-.12 * sc, .18 * sc, .30 * sc), (.14 * sc, .12 * sc, .48 * sc)],
                       chamfer_ratio=.14, level=1)
        oriented_prism(axe_piv, LAMP, p_chk + eb_s * (.05 * sc), e_flat, e_cu, eb_s,
                       [(-.11 * sc, .20 * sc, .068 * sc), (.12 * sc, .15 * sc, .060 * sc)],
                       chamfer_ratio=.08, level=0)

        arc_pts = [
            (-58.0, .40, .76),
            (-38.0, .37, .70),
            (-18.0, .35, .67),
            (  0.0, .35, .66),
            ( 20.0, .35, .68),
            ( 40.0, .37, .73),
            ( 54.0, .40, .80),
            ( 66.0, .43, .88),
        ]
        in_pts = []
        out_pts = []
        for ang_d, r_in, r_out in arc_pts:
            ar = radians(ang_d)
            u_rad = (eb_s * cos(ar) + e3 * sin(ar))
            in_pts.append(p_head + u_rad * (r_in * sc))
            out_pts.append(p_head + u_rad * (r_out * sc))

        for k in range(len(arc_pts) - 1):
            pi0, pi1 = in_pts[k], in_pts[k + 1]
            po0, po1 = out_pts[k], out_pts[k + 1]
            pm_in = (pi0 + pi1) * .5
            pm_out = (po0 + po1) * .5
            v_r = pm_out - pm_in
            l_r = v_r.length
            e_r3 = v_r.normalized()
            e_t2 = e_r3.cross(e_flat).normalized()
            w_in = (pi1 - pi0).length + .012 * sc
            w_out = (po1 - po0).length + .006 * sc
            if k == 0 or k == len(arc_pts) - 2:
                w_out *= .84
            oriented_prism(axe_piv, ACCENT, (pm_in + pm_out) * .5, e_flat, e_t2, e_r3,
                           [(-l_r * .50 - .018 * sc, .052 * sc, w_in),
                            ( l_r * .50,             .010 * sc, w_out)],
                           chamfer_ratio=.06)
            axe_piv.rod(LAMP, tuple(po0), tuple(po1), .016 * sc, 6, .016 * sc, level=0)
            axe_piv.rod(LAMP, tuple(pi0), tuple(pi1), .013 * sc, 6, .013 * sc, level=1)

        axe_piv.rod(LAMP, tuple(in_pts[0]), tuple(out_pts[0]), .015 * sc, 6, .007 * sc, level=0)
        axe_piv.rod(LAMP, tuple(in_pts[-1]), tuple(out_pts[-1]), .015 * sc, 6, .007 * sc, level=0)

    m.part('AxeHeadOrigin', axe_piv, tuple(p_head))
    m.part('AxeBladeTip', axe_piv, tuple(p_head + e_bl * (.72 * sc)))
    m.part('GroundMuzzle', axe_piv, tuple(p_head + e_bl * (.72 * sc)))
    return axe_piv


def build_ares_spiked_shield(part, cx, cy, cz, yaw_deg=-32.0, sc=1.0):
    """Build Ares's Colossal Spiked Armored Kite Shield with central ramming spike & 6 cyan crystals."""
    yr = radians(yaw_deg)
    e_out = Vector((cos(yr), sin(yr), 0.0))
    e_lat = Vector((-sin(yr), cos(yr), 0.0))
    e_up  = Vector((0.0, 0.0, 1.0))
    c = Vector((cx, cy, cz))

    def pt(ox, oy, oz):
        return tuple(c + e_out * (ox * sc) + e_lat * (oy * sc) + e_up * (oz * sc))

    slab(part, DARK, pt(-.02, 0.0, .02), (.10 * sc, 1.02 * sc, 1.46 * sc),
         rot=(0, 0, yaw_deg), chamfer=.18 * sc, taper=(.88, .72))
    slab(part, SILVER, pt(.03, 0.0, .04), (.09 * sc, .96 * sc, 1.40 * sc),
         rot=(0, 0, yaw_deg), chamfer=.16 * sc, taper=(.88, .74))
    slab(part, DARK, pt(-.01, 0.0, -.72), (.09 * sc, .62 * sc, .56 * sc),
         rot=(0, 0, yaw_deg), chamfer=.12 * sc, taper=(.14, .64))
    slab(part, SILVER, pt(.03, 0.0, -.70), (.08 * sc, .56 * sc, .52 * sc),
         rot=(0, 0, yaw_deg), chamfer=.10 * sc, taper=(.16, .66))
    for sl in (-1, 1):
        slab(part, SILVER, pt(.04, sl * .24, .76), (.09 * sc, .32 * sc, .38 * sc),
             rot=(sl * 14, 0, yaw_deg), chamfer=.06 * sc, taper=(.22, .68))
        slab(part, BONE, pt(.06, sl * .38, .12), (.07 * sc, .24 * sc, 1.04 * sc),
             rot=(0, 0, yaw_deg), chamfer=.05 * sc, taper=(.74, .82), level=1)
        part.rod(SILVER, pt(.02, sl * .46, .48), pt(.14, sl * .62, .56), .044 * sc, 6, .009 * sc, level=1)

    slab(part, DARK, pt(.08, 0.0, 0.0), (.12 * sc, .44 * sc, .54 * sc),
         rot=(0, 0, yaw_deg), chamfer=.10 * sc)
    slab(part, STEEL, pt(.13, 0.0, 0.0), (.10 * sc, .34 * sc, .42 * sc),
         rot=(0, 0, yaw_deg), chamfer=.08 * sc, level=1)
    part.rod(DARK, pt(.14, 0.0, 0.0), pt(.24, 0.0, 0.0), .155 * sc, 10, .130 * sc)
    part.rod(SILVER, pt(.20, 0.0, 0.0), pt(.56, 0.0, 0.0), .132 * sc, 10, .014 * sc)

    crystal_specs = [
        ( 0.00,  .46,  0.0, .09, .30),
        ( 0.00, -.48,  0.0, .09, .32),
        (-.26,   .22, -48.0, .08, .24),
        ( .26,   .22,  48.0, .08, .24),
        (-.24,  -.22,  48.0, .08, .24),
        ( .24,  -.22, -48.0, .08, .24),
    ]
    for cy_o, cz_o, r_x, cw, ch in crystal_specs:
        slab(part, DARK, pt(.085, cy_o, cz_o), (.045 * sc, (cw + .05) * sc, (ch + .06) * sc),
             rot=(r_x, 0, yaw_deg), chamfer=.02 * sc, level=1)
        slab(part, LAMP, pt(.108, cy_o, cz_o), (.036 * sc, cw * sc, ch * sc),
             rot=(r_x, 0, yaw_deg), chamfer=.02 * sc)
        slab(part, ACCENT, pt(.118, cy_o, cz_o), (.028 * sc, (cw * 1.18) * sc, (ch * 1.08) * sc),
             rot=(r_x, 0, yaw_deg), chamfer=.02 * sc, level=0)


def build_sculpted_left_fist(part, hx, hy, hz):
    """Build a sculpted heavy armored left fist gripping the shield handle bar at (hx, hy, hz)."""
    slab(part, DARK, (hx + .042, hy + .016, hz), (.082, .145, .165), chamfer=.028)
    slab(part, BONE, (hx + .072, hy + .018, hz + .01), (.052, .132, .145), chamfer=.022)
    for k in range(4):
        fz = hz - .058 + k * .039
        slab(part, DARK, (hx, hy - .062, fz), (.140, .050, .032), chamfer=.008)
        slab(part, STEEL, (hx - .052, hy - .014, fz), (.046, .092, .028), chamfer=.006, level=1)
    slab(part, DARK, (hx - .038, hy - .040, hz + .074), (.105, .062, .038),
         rot=(0, 16, 0), chamfer=.010)
    slab(part, BONE, (hx + .018, hy - .054, hz + .078), (.056, .036, .032),
         rot=(0, 16, 0), chamfer=.008, level=1)


def build_shoulder_4tube_pod(m, parent, name, px, py, pz, side_s=1, sc=1.0):
    """Build one articulated 4-tube (2x2) shoulder missile launcher pod."""
    pod = m.part(name, parent, (px, py, pz))
    slab(pod, DARK, (px, py + .08 * sc, pz + .14 * sc), (.44 * sc, .74 * sc, .44 * sc),
         rot=(-16, 0, 0), chamfer=.06 * sc)
    slab(pod, STEEL, (px, py + .10 * sc, pz + .16 * sc), (.48 * sc, .58 * sc, .38 * sc),
         rot=(-16, 0, 0), chamfer=.05 * sc, level=1)
    for dx_t in (-.10, .10):
        for dz_t in (-.09, .09):
            p_t0 = Vector((px + dx_t * sc, py - .18 * sc, pz + (.14 + dz_t) * sc))
            p_t1 = p_t0 + Vector((0.0, -.16 * sc, .045 * sc))
            pod.rod(DARK, tuple(p_t0), tuple(p_t1), .078 * sc, 8, .072 * sc, level=1)
            pod.rod(LAMP, tuple(p_t0.lerp(p_t1, .55)), tuple(p_t1 + Vector((0, -.02 * sc, .005 * sc))),
                    .048 * sc, 6, .036 * sc, level=0)
    m.part(f'{name}Muzzle', pod, (px, py - .38 * sc, pz + .20 * sc))
    return pod


# ---------------------------------------------------------------------------
# 1. Re-Sculpted Badass Spartan Corinthian Warlord Helmet
# ---------------------------------------------------------------------------

def build_fierce_spartan_helmet(m, torso):
    """Build Ares's badass wide-domed Spartan Corinthian Warlord Helmet & bold 12-blade crest."""
    head = m.part('Head', torso, (0.0, 0.0, 3.86))

    head.rod(DARK, (0.0, .01, 3.74), (0.0, .01, 4.02), .22, 10, .20)
    for s in (-1, 1):
        head.rod(STEEL, (s * .14, -.06, 3.80), (s * .12, -.05, 4.00), .045, 6, .040, level=1)

    # Deep Recessed Dark T-Visor Core & Subtle Vertical Spartan Respirator Ribs
    slab(head, INK, (0.0, -.07, 4.14), (.42, .40, .38), chamfer=.10)
    for sx_g in (-.020, .020):
        head.rod(DARK, (sx_g, -.245, 3.96), (sx_g, -.245, 4.16), .010, 4, .010, level=1)

    # Wide, Compact Muscular Spartan Helmet Dome + Rear Nape Skirt
    orb(head, BONE, (0.0, .03, 4.27), .268, 16)
    slab(head, BONE, (0.0, .20, 4.06), (.48, .28, .32), rot=(18, 0, 0),
         chamfer=.10, taper=(1.04, .88))
    slab(head, TEAM, (0.0, .26, 3.96), (.40, .14, .10), rot=(18, 0, 0), chamfer=.03, level=1)
    for s in (-1, 1):
        slab(head, BONE, (s * .218, -.01, 4.18), (.115, .36, .30),
             rot=(0, -s * 8, -s * 10), chamfer=.045)

    # Razor Downward-Pointing Spartan V-Chevron Brow Shield
    p_brow_top = Vector((0.0, -.12, 4.44))
    p_brow_tip = Vector((0.0, -.288, 4.16))
    v_br = p_brow_tip - p_brow_top
    e_br3 = v_br.normalized()
    e_br1 = Vector((1.0, 0.0, 0.0))
    e_br2 = e_br3.cross(e_br1).normalized()
    oriented_prism(head, BONE, (p_brow_top + p_brow_tip) * .5, e_br1, e_br2, e_br3,
                   [(-v_br.length * .50, .42, .135), (v_br.length * .50, .048, .046)],
                   chamfer_ratio=.14)
    oriented_prism(head, SILVER, (p_brow_top + p_brow_tip) * .5 + e_br2 * .035, e_br1, e_br2, e_br3,
                   [(-v_br.length * .46, .062, .055), (v_br.length * .46, .028, .030)],
                   chamfer_ratio=.12, level=1)

    # Fierce Slanted Triangular Cyan Predator Eyes + Sleek Angular Spartan Cheek Plates
    for s in (-1, 1):
        p_e0 = Vector((s * .045, -.258, 4.178))
        p_e1 = Vector((s * .202, -.200, 4.248))
        v_e = p_e1 - p_e0
        e_e3 = v_e.normalized()
        e_e1 = Vector((0.0, -1.0, 0.0))
        e_e2 = e_e3.cross(e_e1).normalized()
        if e_e2.z < 0:
            e_e2 = -e_e2
            e_e1 = -e_e1
        oriented_prism(head, LAMP, (p_e0 + p_e1) * .5, e_e1, e_e2, e_e3,
                       [(-v_e.length * .50, .048, .046), (v_e.length * .50, .032, .012)],
                       chamfer_ratio=.14)

        p_ch_top = Vector((s * .168, -.165, 4.155))
        p_ch_bot = Vector((s * .128, -.212, 3.925))
        v_ch = p_ch_bot - p_ch_top
        e_c3 = v_ch.normalized()
        raw_cf = Vector((s * .44, -.90, 0.0)).normalized()
        e_c1 = (raw_cf - raw_cf.dot(e_c3) * e_c3).normalized()
        e_c2 = e_c3.cross(e_c1).normalized()
        oriented_prism(head, BONE, (p_ch_top + p_ch_bot) * .5, e_c1, e_c2, e_c3,
                       [(-v_ch.length * .52, .125, .178), (v_ch.length * .52, .110, .155)],
                       chamfer_ratio=.14)
        slab(head, STEEL, (s * .195, -.095, 4.02), (.095, .20, .20),
             rot=(12, -s * 10, -s * 18), chamfer=.03, level=1)

        head.rod(DARK, (s * .225, .02, 4.18), (s * .282, .02, 4.18), .098, 12, .090)
        head.rod(BONE, (s * .260, .02, 4.18), (s * .298, .02, 4.18), .078, 10, .072, level=1)
        head.rod(DARK, (s * .288, .02, 4.18), (s * .308, .02, 4.18), .036, 8, .034, level=1)

    # Bold 12-Blade Royal-Blue Spartan Mohawk Crest
    slab(head, BONE, (0.0, .03, 4.50), (.165, .56, .16), rot=(-8, 0, 0), chamfer=.045, taper=(.78, .86))
    slab(head, SILVER, (0.0, .03, 4.56), (.185, .50, .06), rot=(-8, 0, 0), chamfer=.02, level=1)

    c_cr = Vector((0.0, .04, 4.28))
    for k in range(12):
        frac = k / 11.0
        ang_d = -32.0 + frac * 118.0
        ar = radians(ang_d)
        u_r = Vector((0.0, sin(ar), cos(ar)))
        u_t = Vector((0.0, cos(ar), -sin(ar)))
        r_in = .24
        r_out = .72 - .09 * abs(frac - .34)
        p_mid = c_cr + u_r * ((r_in + r_out) * .5)
        l_rad = r_out - r_in
        w_b = .16 if k == 0 else .18
        w_t = .14 if k < 10 else .09
        oriented_prism(
            head, TEAM, p_mid, Vector((1.0, 0.0, 0.0)), u_t, u_r,
            [(-l_rad * .50, .165, w_b), (l_rad * .50, .125, w_t)],
            chamfer_ratio=.14,
        )
        if k % 2 == 0 and k < 11:
            p_rib = c_cr + u_r * (r_out - .02)
            head.rod(DARK, tuple(p_rib - u_t * .04), tuple(p_rib + u_t * .04),
                     .018, 4, .018, level=0)

    waves(head, 'idle_loop', 'rz', 5.0)
    head.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -14.0), (.80, -14.0), (1.00, 0.0)])
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Spiked Warlord Legs, Hip Tassets & Heavy 3-Toed Boots
# ---------------------------------------------------------------------------

def build_ares_legs(m, pelvis):
    """Build powerful spiked Warlord Berserker legs, hip tassets & heavy armored boots."""
    slab(pelvis, DARK, (0.0, 0.0, 2.28), (1.02, .72, .44), chamfer=.10)
    slab(pelvis, BONE, (0.0, -.28, 2.26), (.46, .34, .48), chamfer=.09, taper=(.72, .80))
    slab(pelvis, TEAM, (0.0, -.38, 2.34), (.32, .16, .20), chamfer=.04, level=1)

    tab_f = m.part('TabardFront', pelvis, (0.0, -.34, 2.16))
    slab(tab_f, TEAM, (0.0, -.38, 1.78), (.34, .08, .76), rot=(-10, 0, 0),
         chamfer=.04, taper=(.62, .84))
    slab(tab_f, BONE, (0.0, -.41, 1.88), (.20, .07, .48), rot=(-10, 0, 0),
         chamfer=.03, taper=(.66, .84), level=1)
    waves(tab_f, 'move_loop', 'rx', -10.0, cycles=2)
    tab_f.motion('fold', 'rx', [(0.00, 0.0), (.72, -26.0), (1.00, -26.0)])
    tab_f.motion('deploy', 'rx', [(0.00, -26.0), (.72, 0.0), (1.00, 0.0)])

    tab_b = m.part('TabardBack', pelvis, (0.0, .34, 2.16))
    slab(tab_b, TEAM, (0.0, .42, 1.76), (.66, .10, .82), rot=(12, 0, 0),
         chamfer=.04, taper=(1.12, .88))
    waves(tab_b, 'move_loop', 'rx', 8.0, cycles=2)

    for s in (-1, 1):
        slab(pelvis, BONE, (s * .64, -.02, 2.12), (.26, .68, .74),
             rot=(0, -s * 20, 0), chamfer=.09, taper=(.84, .88))
        slab(pelvis, TEAM, (s * .70, -.02, 2.36), (.16, .58, .18),
             rot=(0, -s * 20, 0), chamfer=.04, level=1)
        for dz_h, dy_h in ((.08, -.10), (-.08, -.06), (-.24, -.02)):
            pelvis.rod(SILVER, (s * .72, dy_h, 2.14 + dz_h),
                       (s * .94, dy_h - .04, 2.18 + dz_h), .044, 6, .009, level=1)

    for s, label, phase in ((-1, 'L', 0.0), (1, 'R', .5)):
        hx, kx, fx = s * .52, s * .60, s * .68

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.18))
        hip.rod(DARK, (hx, 0.0, 2.18), (kx, -.04, 1.24), .24, 10, .22)
        p_th = Vector(((hx + kx) * .5, -.02, 1.72))
        slab(hip, BONE, (p_th.x + s * .02, -.05, 1.74), (.54, .62, .92),
             rot=(2, -s * 5, 0), chamfer=.13, taper=(.86, .88))
        slab(hip, STEEL, (p_th.x + s * .26, -.02, 1.72), (.15, .40, .54),
             rot=(2, -s * 5, 0), chamfer=.04, level=1)

        knee = m.part('Knee' + label, hip, (kx, -.04, 1.24))
        knee.rod(DARK, (kx - .24, -.02, 1.24), (kx + .24, -.02, 1.24), .23, 10, .23)
        slab(knee, TEAM, (kx, -.32, 1.26), (.44, .28, .50), chamfer=.08, taper=(.76, .84))
        slab(knee, BONE, (kx, -.36, 1.32), (.32, .16, .24), chamfer=.05, level=1)
        knee.rod(SILVER, (kx, -.36, 1.28), (kx, -.58, 1.32), .054, 8, .010)
        knee.rod(SILVER, (kx + s * .14, -.30, 1.18), (kx + s * .26, -.44, 1.18), .036, 6, .008, level=1)

        knee.rod(DARK, (kx, 0.0, 1.20), (fx, .02, .26), .23, 10, .20)
        p_sh = Vector(((kx + fx) * .5, -.01, .72))
        slab(knee, BONE, (p_sh.x + s * .02, -.02, .72), (.54, .62, .92),
             rot=(-2, -s * 4, 0), chamfer=.13, taper=(.84, .88))
        slab(knee, TEAM, (p_sh.x + s * .24, .08, .66), (.17, .40, .54), chamfer=.04, level=1)
        slab(knee, BONE, (fx, -.02, .36), (.58, .60, .24), chamfer=.08, taper=(1.08, 1.06), level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .26))
        f_yaw = -s * 10.0
        slab(foot, BONE, (fx, -.04, .20), (.54, .64, .25), rot=(0, 0, f_yaw), chamfer=.08)
        slab(foot, DARK, (fx, .22, .11), (.46, .36, .22), rot=(0, 0, f_yaw), chamfer=.05)
        for t_idx, (dx_t, dy_t, w_t) in enumerate(((-.16, -.38, .16), (0.0, -.44, .19), (.16, -.38, .16))):
            slab(foot, TEAM if t_idx == 1 else STEEL, (fx + dx_t, dy_t, .11),
                 (w_t, .36, .19), rot=(0, 0, f_yaw), chamfer=.04, taper=(.72, .82))
            slab(foot, DARK, (fx + dx_t, dy_t - .14, .06),
                 (w_t * .82, .16, .12), rot=(0, 0, f_yaw), chamfer=.02, level=1)

        if phase == 0.0:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, -24), (.50, 0), (.75, 22), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 22), (.50, 8), (.75, 34), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, 4), (.50, -4), (.75, -16), (1, -4)])
        else:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, 22), (.50, 0), (.75, -24), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 34), (.50, 8), (.75, 22), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, -16), (.50, -4), (.75, 4), (1, -4)])

        if phase == 0.0:
            hip.motion('skill_2', 'rx', [(0, 0), (.18, -32), (.45, 26), (.72, -32), (1, 0)])
            knee.motion('skill_2', 'rx', [(0, 8), (.18, 36), (.45, 22), (.72, 36), (1, 8)])
            foot.motion('skill_2', 'rx', [(0, -4), (.18, -10), (.45, -14), (.72, -10), (1, -4)])
        else:
            hip.motion('skill_2', 'rx', [(0, 0), (.18, 26), (.45, -32), (.72, 26), (1, 0)])
            knee.motion('skill_2', 'rx', [(0, 8), (.18, 22), (.45, 36), (.72, 22), (1, 8)])
            foot.motion('skill_2', 'rx', [(0, -4), (.18, -14), (.45, -10), (.72, -14), (1, -4)])

        hip.motion('fold', 'rx', [(0.00, 0.0), (.18, -14.0), (.72, -68.0), (1.00, -68.0)])
        knee.motion('fold', 'rx', [(0.00, 0.0), (.18, 26.0), (.72, 118.0), (1.00, 118.0)])
        foot.motion('fold', 'rx', [(0.00, 0.0), (.18, -12.0), (.72, -50.0), (1.00, -50.0)])

        hip.motion('deploy', 'rx', [(0.00, -68.0), (.22, -64.0), (.76, -4.0), (1.00, 0.0)])
        knee.motion('deploy', 'rx', [(0.00, 118.0), (.22, 112.0), (.76, 8.0), (1.00, 0.0)])
        foot.motion('deploy', 'rx', [(0.00, -50.0), (.22, -48.0), (.76, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 3. Ares Upper Body: Cuirass, Fierce Helmet, Twin Pods, +30° Axe & Shield
# ---------------------------------------------------------------------------

def build_ares_upper_body(m, pelvis):
    """Build Spartan Warlord Torso, Fierce Helmet, Twin Pods, +30° Raised Axe & Shield."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.46))

    # 1. HEAVY WARLORD CUIRASS, GLOWING CHEST CORE + TWIN LOWER CHEST CONDUITS
    slab(torso, DARK, (0.0, 0.0, 2.74), (.84, .64, .58), chamfer=.10)
    for k in range(3):
        slab(torso, STEEL, (0.0, -.30, 2.56 + k * .14), (.50 + k * .10, .18, .11),
             chamfer=.03, level=1)
    slab(torso, DARK, (0.0, .02, 3.40), (1.46, .96, .90), chamfer=.18)
    slab(torso, BONE, (0.0, -.04, 3.44), (1.60, 1.02, .94), chamfer=.20, taper=(1.12, .92))
    slab(torso, TEAM, (0.0, -.02, 3.84), (1.36, .86, .24), chamfer=.11, level=1)
    slab(torso, BONE, (0.0, -.02, 3.92), (.78, .66, .18), chamfer=.10, taper=(.84, .88))
    for s in (-1, 1):
        slab(torso, BONE, (s * .48, -.42, 3.48), (.58, .30, .52),
             rot=(-8, -s * 12, -s * 14), chamfer=.09)
        torso.rod(DARK, (s * .20, -.54, 3.30), (s * .46, -.46, 3.24), .062, 8, .054, level=1)
        torso.rod(LAMP, (s * .22, -.55, 3.30), (s * .44, -.47, 3.24), .042, 8, .036, level=0)
        slab(torso, LAMP, (s * .44, -.51, 3.60), (.20, .04, .032),
             rot=(0, -s * 18, -s * 14), level=0)

    torso.rod(DARK, (0.0, -.46, 3.42), (0.0, -.59, 3.42), .30, 16, .28)
    torso.rod(SILVER, (0.0, -.50, 3.42), (0.0, -.61, 3.42), .25, 16, .23, level=1)
    orb(torso, LAMP, (0.0, -.60, 3.42), .20, 14)

    slab(torso, BONE, (0.0, .66, 3.40), (1.06, .54, .98), chamfer=.14, taper=(.88, .92))
    slab(torso, SILVER, (0.0, .90, 3.54), (.52, .10, .38), chamfer=.04, level=1)
    for s in (-1, 1):
        torso.rod(DARK, (s * .32, .68, 3.04), (s * .38, .94, 2.70), .20, 12, .16)
        torso.rod(LAMP, (s * .37, .92, 2.74), (s * .39, .96, 2.66), .10, 8, .08, level=0)
        torso.rod(DARK, (s * .48, .66, 3.68), (s * .84, .58, 4.30), .12, 10, .11)

    # 2. RE-SCULPTED BADASS SPARTAN CORINTHIAN WARLORD HELMET & BOLD 12-BLADE CREST
    build_fierce_spartan_helmet(m, torso)

    # 3. TWIN 4-TUBE (2x2) SHOULDER MISSILE LAUNCHERS ('MissilePodL/R' -> 8-Missile Salvo)
    for s, tag, is_first in ((-1, 'R', True), (1, 'L', False)):
        pod = build_shoulder_4tube_pod(m, torso, 'MissilePod' + tag, s * .86, .58, 4.34, side_s=s, sc=1.0)
        waves(pod, 'idle_loop', 'rx', 2.0)
        pod.motion('fire_air', 'rx', [(0.00, 0.0), (.16, -32.0), (.80, -32.0), (1.00, 0.0)])
        pod.motion('fire_air', 'y', [(0.00, 0.0), (.26, 0.0), (.32, .16), (.48, .02), (.62, .16), (.78, .02), (1.00, 0.0)])

        pod.motion('skill_1', 'rx', [(0.00, 0.0), (.12, 10.0), (.82, 10.0), (1.00, 0.0)])
        if is_first:
            salvo_y = [
                (0.00, 0.0), (.14, 0.0), (.18, .18), (.25, .02),
                (.32, 0.0), (.36, .18), (.43, .02),
                (.50, 0.0), (.54, .18), (.61, .02),
                (.68, 0.0), (.72, .18), (.79, .02), (1.00, 0.0),
            ]
        else:
            salvo_y = [
                (0.00, 0.0), (.22, 0.0), (.26, .18), (.33, .02),
                (.40, 0.0), (.44, .18), (.51, .02),
                (.58, 0.0), (.62, .18), (.69, .02),
                (.76, 0.0), (.80, .18), (.87, .02), (1.00, 0.0),
            ]
        pod.motion('skill_1', 'y', salvo_y)
        pod.motion('fold', 'rx', [(0.00, 0.0), (.76, 26.0), (1.00, 26.0)])
        pod.motion('deploy', 'rx', [(0.00, 26.0), (.76, -2.0), (1.00, 0.0)])

    m.part('AirMuzzle', torso, (0.0, .20, 4.60))

    # 4. RIGHT ARM (-X) + SPIKED VAMBRACE + +30° RAISED DOUBLE-BLADED PLASMA BATTLE AXE!
    sh_r = (-1.06, 0.0, 3.68)
    arm_r = m.part('ArmR', torso, sh_r)
    p_sh_r = Vector((-1.10, 0.0, 3.58))
    p_elb_r = Vector((-1.32, -.12, 2.94))
    p_wrs_r = Vector((-1.48, -.36, 2.40))
    build_warlord_arm_segments(arm_r, p_sh_r, p_elb_r, p_wrs_r, side_s=-1)

    # RAISED +30° BATTLE AXE (~38° below horizontal, cleanly forward-downward, zero forearm clip!)
    e_ax = Vector((-.35, -.70, -.62)).normalized()
    axe_piv = build_double_plasma_battle_axe(m, arm_r, p_wrs_r, e_ax, sc=1.0)

    # 5. LEFT ARM (+X) + SPIKED VAMBRACE + CLAMPED & GRIPPED SPIKED FORTRESS SHIELD
    sh_l = (1.06, 0.0, 3.68)
    arm_l = m.part('ArmL', torso, sh_l)
    p_sh_l = Vector((1.10, 0.0, 3.58))
    p_elb_l = Vector((1.30, -.06, 2.94))
    p_wrs_l = Vector((1.42, -.28, 2.38))
    build_warlord_arm_segments(arm_l, p_sh_l, p_elb_l, p_wrs_l, side_s=1)

    lhx, lhy, lhz = p_wrs_l.x, p_wrs_l.y, p_wrs_l.z
    build_sculpted_left_fist(arm_l, lhx, lhy, lhz)

    sh_yaw = -32.0
    sh_rad = radians(sh_yaw)
    sh_out = Vector((cos(sh_rad), sin(sh_rad), 0.0))
    shx, shy, shz = 1.62, -.30, 2.58
    p_sh_back = Vector((shx, shy, shz)) - sh_out * .06

    shield = m.part('SpikedShieldPivot', arm_l, (lhx, lhy, lhz))
    build_ares_spiked_shield(shield, shx, shy, shz, yaw_deg=sh_yaw, sc=1.0)

    shield.rod(DARK, (1.36, -.18, 2.66), tuple(p_sh_back + Vector((0, 0, .08))), .080, 8, .068)
    shield.rod(STEEL, (1.35, -.16, 2.68), (1.38, -.21, 2.58), .19, 10, .18, level=1)
    shield.rod(DARK, (lhx, lhy, lhz - .15), (lhx, lhy, lhz + .16), .048, 8, .048)
    shield.rod(STEEL, (lhx, lhy, lhz + .15), tuple(p_sh_back + Vector((0, 0, -.04))), .046, 6, .046)
    shield.rod(STEEL, (lhx, lhy, lhz - .14), tuple(p_sh_back + Vector((0, 0, -.26))), .044, 6, .044)

    m.part('SpikedShieldCenter', shield, tuple(Vector((shx, shy, shz)) + sh_out * .56))

    # --- Overhead-to-Downward Edge-First Axe Chop & Berserker Shield Charge Animations ---
    waves(arm_r, 'idle_loop', 'rx', 2.0)
    waves(axe_piv, 'idle_loop', 'rx', -2.0)
    waves(arm_l, 'idle_loop', 'rx', -2.0)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 12), (.50, 0), (.75, -12), (1, 0)])
    axe_piv.motion('move_loop', 'rx', [(0, 0), (.25, -6), (.50, 0), (.75, 6), (1, 0)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -12), (.50, 0), (.75, 12), (1, 0)])

    # BASIC GROUND ATTACK: High overhead windup -> crisp downward-diagonal edge-first chop across -Y!
    arm_r.motion('fire_ground', 'rx', [
        (0.00, 0.0), (.24, -92.0), (.50, -14.0), (.78, -6.0), (1.00, 0.0),
    ])
    arm_r.motion('fire_ground', 'rz', [
        (0.00, 0.0), (.24, -26.0), (.50, 44.0), (.78, 16.0), (1.00, 0.0),
    ])
    axe_piv.motion('fire_ground', 'rx', [
        (0.00, 0.0), (.24, -16.0), (.50, 18.0), (.78, 6.0), (1.00, 0.0),
    ])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.24, -40.0), (.74, -34.0), (1.00, 0.0)])

    # BASIC AIR ATTACK: Raises battle axe forward-skyward while shoulder pods fire flak missiles
    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.22, -72.0), (.72, -68.0), (1.00, 0.0)])
    axe_piv.motion('fire_air', 'rx', [(0.00, 0.0), (.22, -14.0), (.72, -12.0), (1.00, 0.0)])
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.22, -52.0), (.72, -48.0), (1.00, 0.0)])

    # SKILL 1 — WARLORD SALVO (ares_warlord_salvo):
    # Massive high overhead windup (t=0.26) -> devastating downward-across plasma cleave (t=0.56)!
    arm_r.motion('skill_1', 'rx', [
        (0.00, 0.0), (.26, -112.0), (.34, -114.0), (.56, -16.0), (.82, -8.0), (1.00, 0.0),
    ])
    arm_r.motion('skill_1', 'ry', [
        (0.00, 0.0), (.26, 22.0), (.34, 22.0), (.56, -12.0), (.82, -4.0), (1.00, 0.0),
    ])
    arm_r.motion('skill_1', 'rz', [
        (0.00, 0.0), (.26, -36.0), (.34, -36.0), (.56, 56.0), (.82, 28.0), (1.00, 0.0),
    ])
    axe_piv.motion('skill_1', 'rx', [
        (0.00, 0.0), (.26, -18.0), (.56, 22.0), (.82, 8.0), (1.00, 0.0),
    ])
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.20, -48.0), (.80, -44.0), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rz', [(0.00, 0.0), (.20, -24.0), (.80, -22.0), (1.00, 0.0)])

    # SKILL 2 — BERSERKER CHARGE (ares_berserker_charge):
    # Locks Spiked Shield DEAD-AHEAD while trailing axe back, finishing with forward cleave!
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.16, -64.0), (.76, -64.0), (.86, -84.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'rz', [(0.00, 0.0), (.16, -38.0), (.76, -38.0), (.86, -18.0), (1.00, 0.0)])
    shield.motion('skill_2', 'rz', [(0.00, 0.0), (.16, -20.0), (.76, -20.0), (.86, -10.0), (1.00, 0.0)])
    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.16, 26.0), (.72, 28.0), (.86, -42.0), (1.00, 0.0)])
    arm_r.motion('skill_2', 'rz', [(0.00, 0.0), (.16, -16.0), (.72, -18.0), (.86, 42.0), (1.00, 0.0)])
    axe_piv.motion('skill_2', 'rx', [(0.00, 0.0), (.16, 12.0), (.72, 12.0), (.86, 16.0), (1.00, 0.0)])

    # FULL TRANSFORM: Deep crouch ('fold') — lifts axe cleanly horizontal above floor (z ~ 1.25m)!
    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -12.0), (.78, -34.0), (1.00, -34.0)])
    axe_piv.motion('fold', 'rx', [(0.00, 0.0), (.22, -6.0), (.78, -14.0), (1.00, -14.0)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -16.0), (.78, -50.0), (1.00, -50.0)])
    arm_l.motion('fold', 'rz', [(0.00, 0.0), (.22, -10.0), (.78, -28.0), (1.00, -28.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -34.0), (.24, -30.0), (.78, -3.0), (1.00, 0.0)])
    axe_piv.motion('deploy', 'rx', [(0.00, -14.0), (.24, -12.0), (.78, -2.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -50.0), (.24, -44.0), (.78, -5.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rz', [(0.00, -28.0), (.24, -24.0), (.78, -3.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Ares Titan Assembly
# ---------------------------------------------------------------------------

def build_ares_titan(lod):
    m = Model('AresTitan', 79, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.28))

    build_ares_legs(m, pelvis)
    build_ares_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .028)
    waves(pelvis, 'move_loop', 'z', .056, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.26, .08), (.56, -.16), (1.00, 0.0)])
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.16, -.16), (.76, -.18), (1.00, 0.0)])
    pelvis.motion('skill_2', 'rx', [(0.00, 0.0), (.16, 16.0), (.76, 16.0), (.88, 6.0), (1.00, 0.0)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.18), (.72, -1.06), (1.00, -1.06)])
    pelvis.motion('deploy', 'z', [(0.00, -1.06), (.22, -1.00), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='ares',
        build_fn=build_ares_titan,
        theme=ARES_THEME,
        accent_cfg=ARES_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )