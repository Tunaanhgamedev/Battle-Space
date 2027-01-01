"""Standalone Mythology Titan: 09. Heracles — Nemean Brawler Titan (Fierce Lion Sculpt + Raised Club).
Strictly aligned to '09. HERACLES (NEMEAN BRAWLER TITAN)' hero & 3-view turnaround sheet.
Upgrades:
  - Fierce Sculpted Nemean Lion Head & Dense 4-Layer Swept Mane:
      * Angular sloped nasal bridge, inverted-triangle dark feline nose, snarling flared
        cheek muzzle pads, aggressive V-furrowed brow overhang & deeply recessed glowing cyan
        predator eye slits (replaces old boxy bear-like snout!).
      * Recessed dark roaring mouth cavity framed by prominent curved saber fangs over the
        glowing cyan inner warrior visor + compact swept-back lion ears.
      * Solid inner mane core wrapped in 4 tightly overlapping curved fur-blade layers
        ('mane_tuft' oriented_prism segments): sweeping crown crest, broad cheek ruff,
        front jaw-framing mane locks & dense 3-tier back mane cape (ZERO stick gaps!).
  - Raised Horizontal-Diagonal War-Club Stance: e_cl = (-0.56, -0.64, -0.53) (~32° below
    horizontal / ~43° diagonal in Front View), with re-tuned 'skill_1', 'skill_2' & 'fold'/'deploy'.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.82m lion mane crown).
"""
from pathlib import Path
from math import cos, sin, pi
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *

# Nemean Brawler palette: ceramic white, deep heroic cobalt, dark gunmetal, bright steel & cyan
HERACLES_THEME = {
    'ink': (.012, .016, .028),
    'dark': (.048, .064, .098),
    'steel': (.20, .26, .35),
    'silver': (.66, .70, .76),   # Bright brushed titanium-steel for club spikes, fangs & hubs
    'bone': (.90, .92, .96),
    'team': (.08, .32, .80),
    'lamp': (.18, .95, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for Club Core, Knuckle Emitters & Rage Aura!
HERACLES_PLASMA = {
    'name': 'BS_HeraclesPlasma',
    'color': (.22, .94, 1.0),
    'metal': .08,
    'rough': .08,
    'alpha': .58,
    'emission': 3.6,
}
REF_IMAGE = 'Gemini_Generated_Image_7dc832b5c5054bac (4).png'

EXTRA_CLIPS = {
    'skill_1': (236, 44),   # Overhead windup -> thunderous Nemean ground cone slam!
    'skill_2': (288, 44),   # Primal Nemean Lion roar & flexing overdrive stance!
}


# ---------------------------------------------------------------------------
# Curved Mane Fur-Blade Helper & Reusable Spiked Plasma War-Club (Shared w/ HQ)
# ---------------------------------------------------------------------------

def mane_tuft(part, p0, p1, p2, w0, t0, w1, t1, w2=.03, t2=.02,
              flat_dir=(0.0, 1.0, 0.0), mat=BONE, level=2):
    """Build a seamless 2-segment curved, broad tapering lion mane fur lock via oriented_prism.
    Guarantees right-handed (e1, e2, e3) with e3 along lock direction, e1 thickness, e2 width.
    """
    fd = Vector(flat_dir).normalized()
    for pa, pb, wa, ta, wb, tb, ov in (
        (Vector(p0), Vector(p1), w0, t0, w1, t1, .02),
        (Vector(p1), Vector(p2), w1, t1, w2, t2, .035),
    ):
        v = pb - pa
        l = v.length
        if l < 1e-4:
            continue
        e3 = v.normalized()
        f_perp = fd - fd.dot(e3) * e3
        if f_perp.length < 1e-4:
            alt = Vector((1.0, 0.0, 0.0)) if abs(e3.x) < .8 else Vector((0.0, 0.0, 1.0))
            f_perp = alt - alt.dot(e3) * e3
        e1 = f_perp.normalized()       # Thickness normal
        e2 = e3.cross(e1).normalized() # Broad blade width axis (e1 × e2 == +e3)
        oriented_prism(
            part, mat, (pa + pb) * .5, e1, e2, e3,
            [(-l * .50 - ov, ta, wa), (l * .50 + ov, tb, wb)],
            chamfer_ratio=.22, level=level,
        )


def build_nemean_war_club(part, p_grip, e_cl, sc=1.0, with_hand=True):
    """Build Heracles's colossal Super Spiked Plasma War-Club along unit vector e_cl from p_grip.
    Returns (p_tip, p_impact) world vectors for Godot impact/muzzle markers.
    """
    e3 = e_cl.normalized()
    hint = Vector((1.0, 0.0, 0.0)) if abs(e3.x) < .85 else Vector((0.0, 1.0, 0.0))
    e1 = (hint - hint.dot(e3) * e3).normalized()
    e2 = e3.cross(e1).normalized()  # Strictly right-handed: e1 × e2 == +e3!

    if with_hand:
        oriented_prism(part, DARK, p_grip - e1 * (.02 * sc), e1, e2, e3,
                       [(-.105 * sc, .18 * sc, .19 * sc), (.105 * sc, .18 * sc, .19 * sc)],
                       chamfer_ratio=.22)
        oriented_prism(part, BONE, p_grip - e1 * (.075 * sc), e1, e2, e3,
                       [(-.095 * sc, .08 * sc, .17 * sc), (.095 * sc, .08 * sc, .17 * sc)],
                       chamfer_ratio=.20)
        for k in range(4):
            sf = (-.072 + k * .048) * sc
            oriented_prism(part, DARK, p_grip + e3 * sf + e1 * (.075 * sc), e1, e2, e3,
                           [(-.019 * sc, .062 * sc, .18 * sc), (.019 * sc, .062 * sc, .18 * sc)],
                           chamfer_ratio=.18)
            orb(part, LAMP, tuple(p_grip + e3 * sf - e1 * (.105 * sc) + e2 * (.03 * sc)),
                .018 * sc, 5, level=0)
        oriented_prism(part, BONE, p_grip + e3 * (.085 * sc) + e2 * (.085 * sc) + e1 * (.02 * sc),
                       e1, e2, e3, [(-.055 * sc, .065 * sc, .055 * sc),
                                    (.055 * sc, .055 * sc, .048 * sc)], chamfer_ratio=.18)

    p_pom = p_grip - e3 * (.58 * sc)
    p_neck0 = p_grip + e3 * (.42 * sc)
    part.rod(DARK, tuple(p_pom), tuple(p_neck0), .062 * sc, 10, .068 * sc)
    for k in range(5):
        pr = p_grip - e3 * ((.12 + k * .085) * sc)
        part.rod(STEEL, tuple(pr - e3 * (.022 * sc)), tuple(pr + e3 * (.022 * sc)),
                 .074 * sc, 10, .074 * sc, level=1)
    part.rod(STEEL, tuple(p_pom - e3 * (.07 * sc)), tuple(p_pom + e3 * (.05 * sc)),
             .105 * sc, 10, .088 * sc)
    part.rod(SILVER, tuple(p_pom - e3 * (.09 * sc)), tuple(p_pom - e3 * (.05 * sc)),
             .082 * sc, 10, .098 * sc, level=1)
    part.rod(STEEL, tuple(p_neck0 - e3 * (.06 * sc)), tuple(p_neck0 + e3 * (.06 * sc)),
             .125 * sc, 12, .148 * sc)

    p_neck1 = p_grip + e3 * (.88 * sc)
    part.rod(LAMP, tuple(p_neck0 + e3 * (.04 * sc)), tuple(p_neck1 - e3 * (.02 * sc)),
             .112 * sc, 12, .118 * sc)
    part.rod(ACCENT, tuple(p_neck0 + e3 * (.04 * sc)), tuple(p_neck1 - e3 * (.02 * sc)),
             .136 * sc, 12, .142 * sc, level=1)
    p_nmid = (p_neck0 + p_neck1) * .5
    part.rod(DARK, tuple(p_nmid - e3 * (.04 * sc)), tuple(p_nmid + e3 * (.04 * sc)),
             .156 * sc, 12, .156 * sc, level=1)
    for k in range(4):
        ang = (k * 90.0 + 45.0) * pi / 180.0
        n_dir = e1 * cos(ang) + e2 * sin(ang)
        c0 = p_neck0 + e3 * (.02 * sc) + n_dir * (.115 * sc)
        c1 = p_neck0 + e3 * (.10 * sc) + n_dir * (.205 * sc)
        c2 = p_neck1 - e3 * (.08 * sc) + n_dir * (.205 * sc)
        c3 = p_neck1 + e3 * (.02 * sc) + n_dir * (.145 * sc)
        part.rod(LAMP, tuple(c0), tuple(c1), .030 * sc, 6, .030 * sc, level=1)
        part.rod(LAMP, tuple(c1), tuple(c2), .032 * sc, 6, .032 * sc, level=1)
        part.rod(LAMP, tuple(c2), tuple(c3), .030 * sc, 6, .030 * sc, level=1)
        part.rod(DARK, tuple((c1 + c2) * .5 - e3 * (.04 * sc)),
                 tuple((c1 + c2) * .5 + e3 * (.04 * sc)), .046 * sc, 6, .046 * sc, level=1)

    p_hd0 = p_neck1
    p_hd1 = p_grip + e3 * (1.68 * sc)
    p_hd_mid = (p_hd0 + p_hd1) * .5
    part.rod(DARK, tuple(p_hd0 - e3 * (.04 * sc)), tuple(p_hd0 + e3 * (.08 * sc)),
             .21 * sc, 8, .24 * sc)
    part.rod(BONE, tuple(p_hd0 + e3 * (.06 * sc)), tuple(p_hd1 - e3 * (.04 * sc)),
             .235 * sc, 8, .285 * sc)
    for s_b in (1.06, 1.32, 1.56):
        pb = p_grip + e3 * (s_b * sc)
        part.rod(STEEL, tuple(pb - e3 * (.025 * sc)), tuple(pb + e3 * (.025 * sc)),
                 .258 * sc if s_b < 1.2 else .288 * sc, 8,
                 .258 * sc if s_b < 1.2 else .288 * sc, level=1)

    spike_rings = [
        (1.06, .240,  0.0, .185, .064),
        (1.32, .264, 30.0, .210, .072),
        (1.56, .280,  0.0, .195, .066),
    ]
    for s_r, r_base, ang_off, sp_len, sp_rad in spike_rings:
        p_ring = p_grip + e3 * (s_r * sc)
        for k in range(6):
            ang = (k * 60.0 + ang_off) * pi / 180.0
            n_dir = e1 * cos(ang) + e2 * sin(ang)
            ps0 = p_ring + n_dir * (r_base * .82 * sc)
            ps1 = p_ring + n_dir * ((r_base + .02) * sc)
            ps2 = p_ring + n_dir * ((r_base + sp_len) * sc)
            part.rod(DARK, tuple(ps0), tuple(ps1), sp_rad * 1.18 * sc, 8, sp_rad * 1.05 * sc, level=1)
            part.rod(SILVER, tuple(ps1), tuple(ps2), sp_rad * sc, 8, .012 * sc)

    p_cap = p_hd1
    p_tip = p_grip + e3 * (1.98 * sc)
    part.rod(STEEL, tuple(p_cap - e3 * (.06 * sc)), tuple(p_cap + e3 * (.05 * sc)),
             .275 * sc, 10, .225 * sc)
    part.rod(LAMP, tuple(p_cap + e3 * (.03 * sc)), tuple(p_cap + e3 * (.09 * sc)),
             .195 * sc, 12, .165 * sc)
    part.rod(ACCENT, tuple(p_cap + e3 * (.04 * sc)), tuple(p_cap + e3 * (.11 * sc)),
             .215 * sc, 12, .185 * sc, level=1)
    part.rod(SILVER, tuple(p_cap + e3 * (.07 * sc)), tuple(p_tip), .125 * sc, 10, .014 * sc)

    return p_tip, p_hd_mid


def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for downward arm segments."""
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_brawler_arm_segments(arm, p_sh, p_elb, p_wrs, side_s):
    """Build thick, heavy muscular mechanical brawler upper arm, elbow drum & vambrace."""
    orb(arm, DARK, tuple(p_sh), .26, 10)
    arm.rod(STEEL, (p_sh.x, p_sh.y - .22, p_sh.z), (p_sh.x, p_sh.y + .22, p_sh.z), .20, 10, .20, level=1)

    l_ua = (p_elb - p_sh).length
    e_ux, e_ufwd, e_ua, e_uout = build_arm_basis(p_sh, p_elb, side_s)
    arm.rod(DARK, tuple(p_sh), tuple(p_elb), .155, 10, .145)
    arm.rod(SILVER, tuple(p_sh + e_ufwd * .14 + e_ua * .06),
            tuple(p_elb + e_ufwd * .13 - e_ua * .06), .045, 8, .042, level=1)
    p_ua_mid = (p_sh + p_elb) * .5
    oriented_prism(arm, BONE, p_ua_mid + e_uout * .02, e_ux, e_ufwd, e_ua,
                   [(-l_ua * .36, .42, .44), (l_ua * .34, .38, .40)], chamfer_ratio=.18)
    oriented_prism(arm, DARK, p_ua_mid + e_uout * .19, e_ux, e_ufwd, e_ua,
                   [(-l_ua * .24, .09, .24), (l_ua * .24, .08, .22)], chamfer_ratio=.14, level=1)

    arm.rod(DARK, (p_elb.x - .21, p_elb.y, p_elb.z), (p_elb.x + .21, p_elb.y, p_elb.z), .20, 12, .20)
    arm.rod(SILVER, (p_elb.x - .24, p_elb.y, p_elb.z), (p_elb.x + .24, p_elb.y, p_elb.z), .105, 10, .105, level=1)
    slab(arm, BONE, (p_elb.x + side_s * .05, p_elb.y + .18, p_elb.z + .02),
         (.28, .16, .32), rot=(16, 0, 0), chamfer=.05, level=1)

    l_fa = (p_wrs - p_elb).length
    e_fx, e_ffwd, e_fa, e_fout = build_arm_basis(p_elb, p_wrs, side_s)
    arm.rod(DARK, tuple(p_elb), tuple(p_wrs), .145, 10, .130)
    p_fa_mid = (p_elb + p_wrs) * .5
    oriented_prism(arm, BONE, p_fa_mid, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .38, .44, .44), (l_fa * .38, .38, .38)], chamfer_ratio=.18)
    oriented_prism(arm, TEAM, p_fa_mid + e_fout * .20, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .32, .12, .30), (l_fa * .32, .11, .26)], chamfer_ratio=.14)
    for off_f in (-.075, 0.0, .075):
        p_c0 = p_fa_mid + e_fout * .25 + e_ffwd * off_f - e_fa * .12
        p_c1 = p_fa_mid + e_fout * .25 + e_ffwd * off_f + e_fa * .12
        arm.rod(LAMP, tuple(p_c0), tuple(p_c1), .024, 6, .024, level=1)
    oriented_prism(arm, DARK, p_wrs - e_fa * .05, e_fx, e_ffwd, e_fa,
                   [(-.05, .36, .36), (.05, .32, .32)], chamfer_ratio=.16)

    return e_fx, e_ffwd, e_fa, e_fout


# ---------------------------------------------------------------------------
# 1. Fierce Sculpted Nemean Lion Head & Dense 4-Layer Swept Mane Builder
# ---------------------------------------------------------------------------

def build_fierce_nemean_lion_head(m, torso):
    """Build fierce angular mechanical Nemean Lion Pelt Hood & dense overlapping swept mane."""
    head = m.part('Head', torso, (0.0, 0.0, 3.92))
    head.rod(DARK, (0.0, .02, 3.80), (0.0, .02, 4.10), .24, 10, .22)

    # 1. Inner Warrior Helmet Faceplate & Glowing Cyan V-Visor tucked inside the roaring jaws!
    slab(head, DARK, (0.0, -.12, 4.06), (.35, .30, .28), chamfer=.07)
    slab(head, BONE, (0.0, -.25, 3.96), (.26, .18, .18), rot=(14, 0, 0),
         chamfer=.045, taper=(.58, .74))
    for s in (-1, 1):
        slab(head, LAMP, (s * .072, -.265, 4.075), (.135, .052, .042),
             rot=(-6, s * 12, -s * 24), chamfer=.010)
        # Compact helmet cheek vents flanking the visor
        slab(head, STEEL, (s * .165, -.19, 4.02), (.07, .12, .14), chamfer=.02, level=1)

    # 2. Fierce Angular Mechanical Nemean Lion Skull & Predator Face (NO boxy bear snout!)
    # Recessed dark mouth cavity right under upper jaw so the white fangs pop violently!
    slab(head, INK, (0.0, -.32, 4.21), (.36, .30, .16), chamfer=.03)
    # Broad angular lion skull cranium sitting low and menacing
    slab(head, BONE, (0.0, -.04, 4.44), (.60, .68, .40), chamfer=.14, taper=(.86, .88))
    # Central forehead furrow seam
    slab(head, DARK, (0.0, -.22, 4.56), (.055, .28, .06), rot=(16, 0, 0), chamfer=.01, level=1)

    # Swept Sloped Nasal Bridge (brow -> feline snout tip)
    p_br0, p_br1 = Vector((0.0, -.16, 4.56)), Vector((0.0, -.58, 4.39))
    v_br = p_br1 - p_br0
    e_br3 = v_br.normalized()
    e_br1 = Vector((1.0, 0.0, 0.0))
    e_br2 = e_br3.cross(e_br1).normalized()
    oriented_prism(head, BONE, (p_br0 + p_br1) * .5, e_br1, e_br2, e_br3,
                   [(-v_br.length * .52, .30, .20), (v_br.length * .52, .23, .14)],
                   chamfer_ratio=.20)
    # Crisp inverted-triangle dark feline nose wedge (NOT a square box!)
    slab(head, DARK, (0.0, -.59, 4.37), (.165, .10, .105),
         rot=(16, 0, 0), chamfer=.025, taper=(.40, .82))
    slab(head, STEEL, (0.0, -.54, 4.43), (.11, .08, .045), rot=(22, 0, 0), chamfer=.01, level=1)

    # Aggressive V-Furrowed Brow Ridges, Deep Recessed Cyan Eyes & Snarling Cheek Muzzle Pads!
    for s in (-1, 1):
        # Sharp V-angled brow ridge scowling straight down toward nose bridge
        mane_tuft(
            head,
            (s * .05, -.38, 4.50), (s * .20, -.31, 4.57), (s * .34, -.18, 4.62),
            w0=.12, t0=.085, w1=.13, t1=.085, w2=.05, t2=.03,
            flat_dir=(0.0, -1.0, .35), mat=BONE, level=2,
        )
        # Deeply recessed dark eye socket bezel + slanted glowing cyan predator eye wedge!
        slab(head, DARK, (s * .17, -.35, 4.455), (.17, .17, .095),
             rot=(-10, s * 22, -s * 26), chamfer=.02)
        slab(head, LAMP, (s * .165, -.42, 4.458), (.14, .056, .044),
             rot=(-10, s * 24, -s * 28), chamfer=.010)
        # Swept snarling upper muzzle cheek pad + dark whisker crease line
        mane_tuft(
            head,
            (s * .08, -.56, 4.33), (s * .22, -.42, 4.34), (s * .34, -.20, 4.36),
            w0=.15, t0=.13, w1=.20, t1=.15, w2=.14, t2=.09,
            flat_dir=(0.0, 0.0, 1.0), mat=BONE, level=2,
        )
        slab(head, DARK, (s * .20, -.46, 4.29), (.18, .08, .026),
             rot=(0, s * 10, -s * 34), level=1)
        # Sculpted angular cheekbones beneath eyes connecting face solidly into side ruff!
        slab(head, BONE, (s * .27, -.22, 4.32), (.22, .26, .20),
             rot=(8, -s * 18, -s * 24), chamfer=.05, taper=(.74, .82))
        # Compact swept-back triangular lion ears tucked snugly into crown mane!
        mane_tuft(
            head,
            (s * .26, -.02, 4.58), (s * .31, .06, 4.70), (s * .35, .14, 4.76),
            w0=.16, t0=.085, w1=.13, t1=.065, w2=.03, t2=.02,
            flat_dir=(0.0, 1.0, .25), mat=BONE, level=2,
        )
        slab(head, DARK, (s * .28, -.03, 4.65), (.085, .055, .10),
             rot=(-20, -s * 22, -s * 18), chamfer=.016, level=1)

    # Roaring Upper Jaw Arch + 6 Menacing Metallic Fangs (2 large curved outer saber canines!)
    slab(head, BONE, (0.0, -.42, 4.26), (.40, .26, .105), chamfer=.035)
    for sx_f, r_f, l_f, y_f in (
        (-.155, .042, .20, -.47),  # Huge left saber canine
        (-.080, .024, .09, -.50),
        (-.025, .022, .08, -.51),
        ( .025, .022, .08, -.51),
        ( .080, .024, .09, -.50),
        ( .155, .042, .20, -.47),  # Huge right saber canine
    ):
        head.rod(SILVER, (sx_f, y_f, 4.27), (sx_f * .96, y_f - .025, 4.27 - l_f),
                 r_f, 8, .007, level=1 if abs(sx_f) < .12 else 2)
    # Two lower outer lion jaw tusks pointing fiercely upward inside cheek locks
    for s in (-1, 1):
        head.rod(SILVER, (s * .17, -.34, 4.02), (s * .18, -.38, 4.14), .028, 6, .007, level=1)

    # 3. FRONT CHIN-FRAMING JAW MANE LOCKS (hug helmet cheeks down to collar!)
    for s in (-1, 1):
        # Inner sweeping curtain lock framing visor
        mane_tuft(
            head,
            (s * .30, -.22, 4.28), (s * .36, -.25, 3.98), (s * .28, -.22, 3.66),
            w0=.22, t0=.14, w1=.20, t1=.12, w2=.04, t2=.025,
            flat_dir=(0.0, -1.0, 0.0), mat=BONE, level=2,
        )
        # Outer slightly flared cheek-mane lock
        mane_tuft(
            head,
            (s * .38, -.12, 4.26), (s * .48, -.10, 3.96), (s * .42, -.04, 3.66),
            w0=.24, t0=.14, w1=.22, t1=.12, w2=.04, t2=.025,
            flat_dir=(0.3 * s, -1.0, 0.0), mat=BONE, level=2,
        )

    # 4. DENSE 4-LAYER SWEPT-BACK NEMEAN LION MANE HALO ('LionManeBack' — ZERO stick gaps!)
    mane = m.part('LionManeBack', head, (0.0, .12, 4.38))

    # Solid sculpted inner mane backing shell + shadow core so NO background peeks through locks!
    slab(mane, BONE, (0.0, .14, 4.36), (.98, .50, .74), chamfer=.20, taper=(.84, .88))
    slab(mane, STEEL, (0.0, .06, 4.24), (.82, .42, .56), chamfer=.14, level=1)

    # Layer A — Dense Crown Crest Fan (7 broad overlapping curved blades sweeping UP & BACK!)
    crown_specs = [
        ( 0.00, -.15, 4.56,  0.00,  .06, 4.86,  0.00,  .46, 4.80, .30, .17, .26, .14),
        (-.17,  -.14, 4.54, -.26,   .08, 4.82, -.38,   .44, 4.72, .28, .16, .24, .13),
        ( .17,  -.14, 4.54,  .26,   .08, 4.82,  .38,   .44, 4.72, .28, .16, .24, .13),
        (-.31,  -.12, 4.46, -.48,   .08, 4.72, -.62,   .40, 4.58, .28, .16, .24, .13),
        ( .31,  -.12, 4.46,  .48,   .08, 4.72,  .62,   .40, 4.58, .28, .16, .24, .13),
        (-.38,  -.08, 4.36, -.60,   .12, 4.56, -.74,   .40, 4.40, .28, .15, .24, .12),
        ( .38,  -.08, 4.36,  .60,   .12, 4.56,  .74,   .40, 4.40, .28, .15, .24, .12),
    ]
    for (x0, y0, z0, x1, y1, z1, x2, y2, z2, w0, t0, w1, t1) in crown_specs:
        mane_tuft(mane, (x0, y0, z0), (x1, y1, z1), (x2, y2, z2),
                  w0=w0, t0=t0, w1=w1, t1=t1, w2=.04, t2=.025,
                  flat_dir=(0.0, 1.0, -.30), mat=BONE, level=2)

    # Layer B — Broad Swept Side Cheekbone Ruff (4 dense overlapping blades per side!)
    for s in (-1, 1):
        ruff_specs = [
            ((s * .36, -.10, 4.40), (s * .64, .06, 4.38), (s * .76, .34, 4.26), .28, .16),
            ((s * .38, -.10, 4.22), (s * .66, .08, 4.18), (s * .74, .34, 4.02), .28, .16),
            ((s * .36, -.08, 4.04), (s * .60, .10, 3.96), (s * .66, .34, 3.78), .26, .15),
            ((s * .34, -.04, 3.88), (s * .52, .14, 3.78), (s * .54, .36, 3.58), .24, .14),
        ]
        for p0, p1, p2, wb, tb in ruff_specs:
            mane_tuft(mane, p0, p1, p2, w0=wb, t0=tb, w1=wb * .86, t1=tb * .84,
                      w2=.04, t2=.025, flat_dir=(.35 * s, -.92, .15), mat=BONE, level=2)

    # Layer C — Dense 3-Tier Back Mane Cape (Back & Side Views!)
    back_specs = [
        # Upper back row
        ( 0.00, .28, 4.54,  0.00, .58, 4.36,  0.00, .66, 3.96, .42, .18),
        (-.30,  .26, 4.50, -.52,  .54, 4.30, -.56,  .60, 3.90, .38, .17),
        ( .30,  .26, 4.50,  .52,  .54, 4.30,  .56,  .60, 3.90, .38, .17),
        # Middle back row
        ( 0.00, .34, 4.22,  0.00, .62, 3.94,  0.00, .60, 3.52, .44, .18),
        (-.32,  .32, 4.20, -.52,  .56, 3.90, -.48,  .52, 3.50, .38, .16),
        ( .32,  .32, 4.20,  .52,  .56, 3.90,  .48,  .52, 3.50, .38, .16),
        # Lower pointed cape tip
        ( 0.00, .38, 3.84,  0.00, .58, 3.56,  0.00, .54, 3.24, .38, .16),
    ]
    for (x0, y0, z0, x1, y1, z1, x2, y2, z2, wb, tb) in back_specs:
        mane_tuft(mane, (x0, y0, z0), (x1, y1, z1), (x2, y2, z2),
                  w0=wb, t0=tb, w1=wb * .82, t1=tb * .80, w2=.04, t2=.025,
                  flat_dir=(0.0, 1.0, 0.0), mat=BONE, level=1 if abs(x0) > .25 else 2)

    waves(head, 'idle_loop', 'rz', 5.0)
    waves(mane, 'idle_loop', 'rx', 2.5)
    waves(mane, 'move_loop', 'rx', 7.0, cycles=2)
    head.motion('skill_2', 'rx', [(0.00, 0.0), (.20, -22.0), (.78, -22.0), (1.00, 0.0)])
    mane.motion('skill_2', 'rx', [(0.00, 0.0), (.20, 16.0), (.50, 24.0), (.78, 16.0), (1.00, 0.0)])
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Massive Brawler Legs & 3-Clawed Nemean Lion-Paw Greave Boots
# ---------------------------------------------------------------------------

def build_heracles_legs(m, pelvis):
    """Build powerful heavy brawler legs with lion-claw greave boots & deep smash/crouch stances."""
    slab(pelvis, DARK, (0.0, 0.0, 2.26), (1.06, .74, .46), chamfer=.10)
    slab(pelvis, BONE, (0.0, -.30, 2.22), (.48, .38, .58), chamfer=.10, taper=(.72, .80))
    slab(pelvis, TEAM, (0.0, -.42, 2.34), (.36, .18, .22), chamfer=.05, level=1)
    for s in (-1, 1):
        slab(pelvis, BONE, (s * .66, -.02, 2.16), (.28, .72, .68),
             rot=(0, -s * 18, 0), chamfer=.10, taper=(.84, .88))
        slab(pelvis, TEAM, (s * .72, -.02, 2.40), (.18, .60, .18),
             rot=(0, -s * 18, 0), chamfer=.04, level=1)

    for s, label, phase in ((-1, 'L', 0.0), (1, 'R', .5)):
        hx, kx, fx = s * .56, s * .66, s * .74

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.16))
        hip.rod(DARK, (hx, 0.0, 2.16), (kx, -.04, 1.22), .26, 10, .24)
        p_th = Vector(((hx + kx) * .5, -.02, 1.70))
        slab(hip, BONE, (p_th.x + s * .02, -.05, 1.72), (.60, .68, .94),
             rot=(2, -s * 5, 0), chamfer=.14, taper=(.86, .88))
        slab(hip, STEEL, (p_th.x + s * .28, -.02, 1.70), (.16, .42, .56),
             rot=(2, -s * 5, 0), chamfer=.05, level=1)

        knee = m.part('Knee' + label, hip, (kx, -.04, 1.22))
        knee.rod(DARK, (kx - .26, -.02, 1.22), (kx + .26, -.02, 1.22), .25, 10, .25)
        knee.rod(SILVER, (kx - .28, -.02, 1.22), (kx + .28, -.02, 1.22), .13, 10, .13, level=1)
        slab(knee, TEAM, (kx, -.34, 1.24), (.48, .30, .52), chamfer=.09, taper=(.78, .86))
        slab(knee, SILVER, (kx, -.40, 1.06), (.34, .12, .14), chamfer=.03, level=1)

        knee.rod(DARK, (kx, 0.0, 1.18), (fx, .02, .26), .25, 10, .22)
        p_sh = Vector(((kx + fx) * .5, -.01, .72))
        slab(knee, BONE, (p_sh.x + s * .02, -.02, .72), (.60, .68, .94),
             rot=(-2, -s * 4, 0), chamfer=.14, taper=(.84, .88))
        slab(knee, TEAM, (p_sh.x + s * .26, .08, .66), (.18, .42, .54), chamfer=.05, level=1)
        slab(knee, BONE, (fx, -.02, .36), (.64, .66, .26), chamfer=.08, taper=(1.08, 1.06), level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .26))
        f_yaw = -s * 11.0
        slab(foot, BONE, (fx, -.04, .20), (.58, .66, .26), rot=(0, 0, f_yaw), chamfer=.08)
        slab(foot, DARK, (fx, .24, .11), (.48, .38, .22), rot=(0, 0, f_yaw), chamfer=.05)
        slab(foot, TEAM, (fx, .26, .16), (.42, .24, .12), rot=(0, 0, f_yaw), chamfer=.03, level=1)
        for t_idx, (dx_t, dy_t, w_t) in enumerate(((-.18, -.40, .17), (0.0, -.46, .20), (.18, -.40, .17))):
            slab(foot, BONE if t_idx == 1 else STEEL, (fx + dx_t, dy_t, .11),
                 (w_t, .38, .20), rot=(0, 0, f_yaw), chamfer=.04, taper=(.72, .82))
            slab(foot, DARK, (fx + dx_t, dy_t - .16, .06),
                 (w_t * .82, .16, .12), rot=(0, 0, f_yaw), chamfer=.02, level=1)

        if phase == 0.0:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, -22), (.50, 0), (.75, 20), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 20), (.50, 8), (.75, 32), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, 4), (.50, -4), (.75, -14), (1, -4)])
        else:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, 20), (.50, 0), (.75, -22), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 32), (.50, 8), (.75, 20), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, -14), (.50, -4), (.75, 4), (1, -4)])

        hip.motion('skill_1', 'rx', [(0.00, 0.0), (.28, 6.0), (.54, -24.0), (.76, -22.0), (1.00, 0.0)])
        knee.motion('skill_1', 'rx', [(0.00, 0.0), (.28, -4.0), (.54, 46.0), (.76, 42.0), (1.00, 0.0)])
        foot.motion('skill_1', 'rx', [(0.00, 0.0), (.28, -2.0), (.54, -22.0), (.76, -20.0), (1.00, 0.0)])

        hip.motion('skill_2', 'rx', [(0.00, 0.0), (.20, -16.0), (.78, -16.0), (1.00, 0.0)])
        knee.motion('skill_2', 'rx', [(0.00, 0.0), (.20, 30.0), (.78, 30.0), (1.00, 0.0)])
        foot.motion('skill_2', 'rx', [(0.00, 0.0), (.20, -14.0), (.78, -14.0), (1.00, 0.0)])

        hip.motion('fold', 'rx', [(0.00, 0.0), (.18, -14.0), (.72, -68.0), (1.00, -68.0)])
        knee.motion('fold', 'rx', [(0.00, 0.0), (.18, 26.0), (.72, 118.0), (1.00, 118.0)])
        foot.motion('fold', 'rx', [(0.00, 0.0), (.18, -12.0), (.72, -50.0), (1.00, -50.0)])

        hip.motion('deploy', 'rx', [(0.00, -68.0), (.22, -64.0), (.76, -4.0), (1.00, 0.0)])
        knee.motion('deploy', 'rx', [(0.00, 118.0), (.22, 112.0), (.76, 8.0), (1.00, 0.0)])
        foot.motion('deploy', 'rx', [(0.00, -50.0), (.22, -48.0), (.76, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 3. Heracles Upper Body: Barrel Chest, Lion Hood, Raised Club & Knuckle Fist
# ---------------------------------------------------------------------------

def build_heracles_upper_body(m, pelvis):
    """Build Broad Brawler Torso, Fierce Lion Head, Raised Spiked Club & Left Brawler Fist."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.46))

    # 1. Massive Barrel Chest Armor, Glowing Cyan Core & Twin Thruster Backpack
    slab(torso, DARK, (0.0, 0.0, 2.74), (.92, .68, .60), chamfer=.10)
    for k in range(3):
        slab(torso, STEEL, (0.0, -.32, 2.56 + k * .14), (.54 + k * .10, .18, .11),
             chamfer=.03, level=1)
    slab(torso, DARK, (0.0, .02, 3.42), (1.56, 1.00, .94), chamfer=.18)
    slab(torso, BONE, (0.0, -.04, 3.46), (1.72, 1.06, .98), chamfer=.22, taper=(1.12, .92))
    slab(torso, TEAM, (0.0, -.02, 3.88), (1.46, .90, .24), chamfer=.12, level=1)
    for s in (-1, 1):
        slab(torso, BONE, (s * .52, -.44, 3.50), (.62, .32, .56),
             rot=(-8, -s * 12, -s * 14), chamfer=.10)
        slab(torso, DARK, (s * .58, -.54, 3.36), (.28, .10, .14),
             rot=(-8, -s * 12, -s * 14), level=1)
    torso.rod(DARK, (0.0, -.48, 3.44), (0.0, -.62, 3.44), .32, 16, .29)
    torso.rod(TEAM, (0.0, -.52, 3.44), (0.0, -.64, 3.44), .27, 16, .25, level=1)
    orb(torso, LAMP, (0.0, -.62, 3.44), .22, 14)

    slab(torso, BONE, (0.0, .68, 3.36), (1.14, .56, .98), chamfer=.14, taper=(.88, .92))
    for s in (-1, 1):
        torso.rod(DARK, (s * .34, .70, 3.04), (s * .42, .98, 2.68), .22, 12, .18)
        torso.rod(STEEL, (s * .38, .86, 2.84), (s * .43, 1.00, 2.66), .24, 12, .20, level=1)
        torso.rod(LAMP, (s * .41, .96, 2.71), (s * .44, 1.02, 2.64), .11, 8, .09, level=0)

    # 2. Fierce Sculpted Nemean Lion Head & Dense 4-Layer Swept Mane!
    build_fierce_nemean_lion_head(m, torso)

    # 3. RIGHT ARM (-X = character's right) + RAISED HORIZONTAL-DIAGONAL SPIKED WAR-CLUB!
    sh_r = (-1.14, 0.0, 3.70)
    arm_r = m.part('ArmR', torso, sh_r)
    orb(arm_r, BONE, (-1.28, 0.0, 3.74), .42, 14)
    slab(arm_r, BONE, (-1.42, 0.0, 3.74), (.74, .92, .56), rot=(0, 26, 0), chamfer=.16, taper=(.86, .90))
    slab(arm_r, TEAM, (-1.52, 0.0, 3.56), (.66, .88, .20), rot=(0, 32, 0), chamfer=.06)
    slab(arm_r, TEAM, (-1.14, 0.0, 3.92), (.26, .86, .26), rot=(0, 14, 0), chamfer=.06, level=1)
    arm_r.rod(DARK, (-1.14, -.44, 3.60), (-1.14, -.54, 3.60), .20, 12, .18)
    arm_r.rod(SILVER, (-1.14, -.48, 3.60), (-1.14, -.56, 3.60), .12, 10, .11, level=1)

    p_sh_r = Vector((-1.18, 0.0, 3.60))
    p_elb_r = Vector((-1.38, -.06, 2.94))
    p_wrs_r = Vector((-1.54, -.34, 2.44))
    build_brawler_arm_segments(arm_r, p_sh_r, p_elb_r, p_wrs_r, side_s=-1)

    # RAISED HORIZONTAL-DIAGONAL SUPER SPIKED WAR-CLUB (~32° below horizontal, ~43° in Front View!)
    club = m.part('ClubPivot', arm_r, tuple(p_wrs_r))
    e_cl = Vector((-.56, -.64, -.53)).normalized()
    p_club_tip, p_club_mid = build_nemean_war_club(club, p_wrs_r, e_cl, sc=1.0, with_hand=True)

    m.part('ClubTip', club, tuple(p_club_tip))
    m.part('ClubImpactOrigin', club, tuple(p_club_mid))
    m.part('GroundMuzzle', club, tuple(p_club_tip))

    # 4. LEFT ARM (+X = character's left) + MASSIVE KNUCKLE-BLASTER BRAWLER GAUNTLET
    sh_l = (1.14, 0.0, 3.70)
    arm_l = m.part('ArmL', torso, sh_l)
    orb(arm_l, BONE, (1.28, 0.0, 3.74), .42, 14)
    slab(arm_l, BONE, (1.42, 0.0, 3.74), (.74, .92, .56), rot=(0, -26, 0), chamfer=.16, taper=(.86, .90))
    slab(arm_l, TEAM, (1.52, 0.0, 3.56), (.66, .88, .20), rot=(0, -32, 0), chamfer=.06)
    slab(arm_l, TEAM, (1.14, 0.0, 3.92), (.26, .86, .26), rot=(0, -14, 0), chamfer=.06, level=1)
    arm_l.rod(DARK, (1.14, -.44, 3.60), (1.14, -.54, 3.60), .20, 12, .18)
    arm_l.rod(SILVER, (1.14, -.48, 3.60), (1.14, -.56, 3.60), .12, 10, .11, level=1)

    p_sh_l = Vector((1.18, 0.0, 3.60))
    p_elb_l = Vector((1.38, -.06, 2.94))
    p_wrs_l = Vector((1.50, -.28, 2.38))
    e_out_l, e_fwd_l, e_len_l, _ = build_brawler_arm_segments(
        arm_l, p_sh_l, p_elb_l, p_wrs_l, side_s=1
    )

    p_fist_l = p_wrs_l + e_len_l * .12
    oriented_prism(arm_l, DARK, p_fist_l, e_out_l, e_fwd_l, e_len_l,
                   [(-.11, .21, .23), (.11, .19, .21)], chamfer_ratio=.22)
    oriented_prism(arm_l, BONE, p_fist_l + e_out_l * .085 + e_fwd_l * .01, e_out_l, e_fwd_l, e_len_l,
                   [(-.095, .08, .20), (.095, .075, .18)], chamfer_ratio=.20)
    for k in range(4):
        sf = -.078 + k * .052
        oriented_prism(arm_l, DARK, p_fist_l + e_fwd_l * sf - e_out_l * .065 + e_len_l * .04,
                       e_out_l, e_fwd_l, e_len_l, [(-.055, .09, .042), (.055, .09, .042)], chamfer_ratio=.18)
        oriented_prism(arm_l, LAMP, p_fist_l + e_fwd_l * sf + e_out_l * .105 + e_len_l * .085,
                       e_out_l, e_fwd_l, e_len_l, [(-.024, .042, .034), (.024, .032, .028)],
                       chamfer_ratio=.12, level=0)
    oriented_prism(arm_l, BONE, p_fist_l + e_fwd_l * .11 - e_out_l * .045,
                   e_out_l, e_fwd_l, e_len_l, [(-.055, .085, .062), (.055, .072, .052)], chamfer_ratio=.18)

    m.part('LeftKnuckleOrigin', arm_l, tuple(p_fist_l + e_len_l * .14))
    m.part('AirMuzzle', arm_l, tuple(p_fist_l + e_len_l * .14))

    # --- Heavy Brawler Combat, Overhead Nemean Smash, Primal Lion Roar & Transform Animations ---
    waves(arm_r, 'idle_loop', 'rx', 2.0)
    waves(arm_l, 'idle_loop', 'rx', -2.0)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 12), (.50, 0), (.75, -12), (1, 0)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -14), (.50, 0), (.75, 14), (1, 0)])

    # BASIC GROUND ATTACK: Sweeping horizontal/diagonal war-club smash across front (-Y)
    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -62.0), (.52, -38.0), (.82, -14.0), (1.00, 0.0)])
    arm_r.motion('fire_ground', 'rz', [(0.00, 0.0), (.22, -38.0), (.52, 54.0), (.82, 18.0), (1.00, 0.0)])
    club.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -10.0), (.52, 14.0), (.82, 4.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.24, -46.0), (.70, -32.0), (1.00, 0.0)])

    # BASIC AIR ATTACK: Elevates left knuckle-blaster fist skyward
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -124.0), (.72, -122.0), (1.00, 0.0)])
    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.24, -76.0), (.62, -56.0), (1.00, 0.0)])

    # SKILL 1 — NEMEAN SMASH (heracles_nemean_smash): High windup -> crushing forward ground slam!
    arm_r.motion('skill_1', 'rx', [
        (0.00, 0.0), (.26, -148.0), (.36, -152.0), (.54, -20.0), (.76, -20.0), (1.00, 0.0),
    ])
    arm_r.motion('skill_1', 'rz', [
        (0.00, 0.0), (.26, -10.0), (.54, 18.0), (.76, 16.0), (1.00, 0.0),
    ])
    club.motion('skill_1', 'rx', [
        (0.00, 0.0), (.26, 12.0), (.36, 16.0), (.54, 48.0), (.76, 44.0), (1.00, 0.0),
    ])
    arm_l.motion('skill_1', 'rx', [
        (0.00, 0.0), (.26, -54.0), (.54, 24.0), (.76, 20.0), (1.00, 0.0),
    ])
    arm_l.motion('skill_1', 'ry', [
        (0.00, 0.0), (.26, -14.0), (.54, -22.0), (.76, -18.0), (1.00, 0.0),
    ])

    # SKILL 2 — TWELVE LABORS RAGE (heracles_twelve_labors_rage)
    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.20, -22.0), (.78, -22.0), (1.00, 0.0)])
    arm_r.motion('skill_2', 'ry', [(0.00, 0.0), (.20, 32.0), (.50, 40.0), (.78, 32.0), (1.00, 0.0)])
    club.motion('skill_2', 'rx', [(0.00, 0.0), (.20, -16.0), (.78, -16.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.20, -34.0), (.78, -34.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'ry', [(0.00, 0.0), (.20, -38.0), (.50, -46.0), (.78, -38.0), (1.00, 0.0)])

    # FULL TRANSFORM: Deep heavy crouch ('fold') keeping raised club well clear above floor!
    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -14.0), (.78, -42.0), (1.00, -42.0)])
    club.motion('fold', 'rx', [(0.00, 0.0), (.22, -4.0), (.78, -10.0), (1.00, -10.0)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -16.0), (.78, -48.0), (1.00, -48.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -42.0), (.24, -36.0), (.78, -4.0), (1.00, 0.0)])
    club.motion('deploy', 'rx', [(0.00, -10.0), (.24, -8.0), (.78, -1.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -48.0), (.24, -42.0), (.78, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Heracles Titan Assembly
# ---------------------------------------------------------------------------

def build_heracles_titan(lod):
    m = Model('HeraclesTitan', 77, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.26))

    build_heracles_legs(m, pelvis)
    build_heracles_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .028)
    waves(pelvis, 'move_loop', 'z', .058, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.28, .08), (.54, -.26), (.76, -.22), (1.00, 0.0)])
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.20, -.16), (.78, -.16), (1.00, 0.0)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.18), (.72, -1.06), (1.00, -1.06)])
    pelvis.motion('deploy', 'z', [(0.00, -1.06), (.22, -1.00), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='heracles',
        build_fn=build_heracles_titan,
        theme=HERACLES_THEME,
        accent_cfg=HERACLES_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )