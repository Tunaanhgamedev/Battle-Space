"""Standalone Historical Titan: 07. Da Vinci — Renaissance Inventor Titan.
Strictly aligned to '07. DA VINCI (RENAISSANCE INVENTOR TITAN)' hero & 3-view turnaround sheet.
Signature Engineering & Skill Architecture:
  - Colossal Mechanical Dragon Ornithopter Wings (~5.5m wingspan, 2 articulated joints per side:
    'WingInnerL/R' -> 'WingOuterL/R'): brass clockwork gear hubs, dorsal dragon wing-claws,
    5 radiating mechanical wing-fingers, and scalloped translucent cyan plasma membranes!
  - Pro-Grade Right-Hand Clockwork Plasma Gatling ('GatlingPivot' -> 'GatlingBarrels' +
    meshing side gears 'GearMain', 'GearDrive', 'GearAux'):
      * 6 rotary barrels built strictly collinear with local -Y so they spin wobble-free
        (720° in basic attacks, 1800° in 'skill_1' Clockwork Gatling) while 3 toothed brass
        clockwork gears turn in counter-meshing harmony!
      * Underslung cyan plasma canister, glowing coil chamber, brass carry-handle & power hose.
  - Left Forearm Micro Plasma Blaster & Toggleable Vitruvian Plasma Sphere ('LeftPlasmaOrb'):
      * Collinear small wrist plasma gun ('LeftBlasterMuzzle') + 12-vertex icosahedron wireframe
        & translucent crystal core ('LeftPlasmaOrb') that can be toggled ON/OFF cleanly via
        'orb_toggle' or Godot node visibility/scale!
  - Renaissance Inventor Head: brass goggles with asymmetric monocular scope, laurel crown,
    swept brass temple wings & sculpted mechanical beard.
  - Dedicated Skill Clips:
      * 'skill_1'    : Clockwork Gatling (20-bullet rotary plasma stream).
      * 'skill_2'    : Ornithopter Glide (powerful dragon wingbeats + dropping 3 optical mines).
      * 'orb_toggle' : Left wrist plasma orb activation / stow toggle flourish.
      * 'fold'/'deploy' : Synchronized deep crouch transformation.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.62m head, ~5.50m dragon wingspan).
"""
from pathlib import Path
from math import cos, sin, pi, sqrt
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *

# Renaissance Inventor palette: ceramic white, cobalt blue, antique brass (silver slot) & cyan
DAVINCI_THEME = {
    'ink': (.012, .016, .028),
    'dark': (.048, .064, .098),
    'steel': (.20, .26, .34),
    'silver': (.80, .62, .28),   # Authentic Renaissance antique brass/bronze for gears & goggles!
    'bone': (.88, .91, .95),
    'team': (.08, .32, .80),
    'lamp': (.18, .95, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for Dragon Wing membranes & Vitruvian Orb!
DAVINCI_PLASMA = {
    'name': 'BS_DaVinciPlasma',
    'color': (.22, .93, 1.0),
    'metal': .06,
    'rough': .08,
    'alpha': .52,
    'emission': 3.5,
}
REF_IMAGE = 'Gemini_Generated_Image_7dc832b5c5054bac (2).png'

# Dedicated Titan skill clips: Clockwork Gatling, Ornithopter Glide & Left Wrist Orb Toggle
EXTRA_CLIPS = {
    'skill_1': (236, 48),
    'skill_2': (292, 48),
    'orb_toggle': (348, 36),
}


# ---------------------------------------------------------------------------
# Reusable Clockwork Gear, Vitruvian Icosahedron & Colossal Dragon Wings
# ---------------------------------------------------------------------------

def build_brass_gear(part, cx, cy, cz, radius, thick, axis='x', n_teeth=10, sc=1.0):
    """Build a crisp mechanical Renaissance brass clockwork gear centered at (cx, cy, cz)."""
    r = radius * sc
    t = thick * sc
    if axis == 'x':
        part.rod(SILVER, (cx - t * .5, cy, cz), (cx + t * .5, cy, cz), r, 14, r)
        part.rod(DARK, (cx - t * .62, cy, cz), (cx + t * .62, cy, cz), r * .62, 12, r * .62, level=1)
        part.rod(SILVER, (cx - t * .72, cy, cz), (cx + t * .72, cy, cz), r * .34, 10, r * .34, level=1)
        for k in range(n_teeth):
            a = k * (2 * pi / n_teeth)
            ty = cy + r * 1.08 * cos(a)
            tz = cz + r * 1.08 * sin(a)
            slab(part, SILVER, (cx, ty, tz), (t * .86, r * .26, r * .22),
                 rot=(a * 180.0 / pi, 0, 0), chamfer=.006 * sc, level=1)
    else:  # 'y' axis (faces front/back on chest, shoulders, wings & HQ!)
        part.rod(SILVER, (cx, cy - t * .5, cz), (cx, cy + t * .5, cz), r, 14, r)
        part.rod(DARK, (cx, cy - t * .62, cz), (cx, cy + t * .62, cz), r * .62, 12, r * .62, level=1)
        part.rod(SILVER, (cx, cy - t * .72, cz), (cx, cy + t * .72, cz), r * .34, 10, r * .34, level=1)
        for k in range(n_teeth):
            a = k * (2 * pi / n_teeth)
            tx = cx + r * 1.08 * cos(a)
            tz = cz + r * 1.08 * sin(a)
            slab(part, SILVER, (tx, cy, tz), (r * .26, t * .86, r * .22),
                 rot=(0, -a * 180.0 / pi, 0), chamfer=.006 * sc, level=1)


def build_vitruvian_icosahedron(part, cx, cy, cz, radius=.20, sc=1.0):
    """Build a crisp 12-vertex, 30-edge glowing cyan Vitruvian Icosahedron Plasma Sphere!"""
    r = radius * sc
    phi = (1.0 + sqrt(5.0)) * .5
    raw_v = [
        (-1,  phi, 0), ( 1,  phi, 0), (-1, -phi, 0), ( 1, -phi, 0),
        (0, -1,  phi), (0,  1,  phi), (0, -1, -phi), (0,  1, -phi),
        ( phi, 0, -1), ( phi, 0,  1), (-phi, 0, -1), (-phi, 0,  1),
    ]
    c = Vector((cx, cy, cz))
    verts = [c + Vector(v).normalized() * r for v in raw_v]

    # Glowing translucent cyan plasma core + inner bright star nucleus
    orb(part, ACCENT, (cx, cy, cz), r * .84, 12)
    orb(part, LAMP, (cx, cy, cz), r * .34, 10)

    # All 30 geometric icosahedron edges (exact edge length = 2*r / sqrt(1 + phi^2) ≈ 1.051*r)
    thresh = r * 1.18
    for i in range(12):
        for j in range(i + 1, 12):
            if (verts[i] - verts[j]).length < thresh:
                part.rod(LAMP, tuple(verts[i]), tuple(verts[j]), .0085 * sc, 4, .0085 * sc, level=1)
    # Glowing vertex nodes
    for v in verts:
        orb(part, LAMP, tuple(v), .015 * sc, 4, level=0)


def _dragon_web_panel(part, p_hub, p_a, p_b, sc=1.0):
    """Build a clean translucent cyan dragon-wing membrane panel tucked between bones p_hub->p_a & p_b."""
    v_a = p_a - p_hub
    v_b = p_b - p_hub
    p_mid_ab = (p_a + p_b) * .5
    # Pull trailing edge slightly inward for an authentic scalloped bat/dragon wing silhouette!
    e3 = (p_mid_ab - p_hub).normalized()
    l_proj = min(v_a.dot(e3), v_b.dot(e3)) * .95
    p_end = p_hub + e3 * l_proj
    v_span = p_b - p_a
    w_span = v_span.length
    e2 = (v_span - v_span.dot(e3) * e3).normalized()
    e1 = e2.cross(e3).normalized()  # Strictly right-handed: e1 × e2 == +e3!

    oriented_prism(
        part, ACCENT, (p_hub + p_end) * .5, e1, e2, e3,
        [(-l_proj * .50, .022 * sc, .055 * sc), (l_proj * .50, .016 * sc, w_span * .94)],
        chamfer_ratio=.04,
    )
    # Subtle glowing geometric Vitruvian vein cross-bars across the translucent membrane!
    for frac in (.42, .74):
        p_va = p_hub.lerp(p_a, frac)
        p_vb = p_hub.lerp(p_b, frac)
        part.rod(LAMP, tuple(p_va), tuple(p_vb), .009 * sc, 4, .009 * sc, level=0)
    # Glowing scalloped trailing-edge membrane rim
    part.rod(LAMP, tuple(p_a), tuple(p_end), .012 * sc, 5, .010 * sc, level=1)
    part.rod(LAMP, tuple(p_end), tuple(p_b), .010 * sc, 5, .012 * sc, level=1)


def build_dragon_ornithopter_wing(m, parent, side_s, root_pos, sc=1.0, prefix=''):
    """Build ONE colossal 2-joint Renaissance Mechanical Dragon Ornithopter Wing!
    Shared between Titan Da Vinci and HQ Da Vinci.
      - 'WingInnerL/R' at root_pos (sweeps via rz, beats up/down via ry)
      - 'WingOuterL/R' at elevated dragon knuckle (folds outer fan via rz)
    """
    tag = 'L' if side_s > 0 else 'R'
    p_root = Vector(root_pos)

    def wp(dx, dy, dz):
        return p_root + Vector((side_s * dx * sc, dy * sc, dz * sc))

    # Key anatomical dragon wing joints (total span ~5.5m at sc=1.0!)
    p_knk = wp(.78, .22, .86)    # Elevated armored wrist knuckle (brass gear + dragon claw!)
    p_f1_m = wp(1.58, .34, 1.18) # Primary leading-edge outer elbow
    p_f1_t = wp(2.34, .44, 1.32) # Far sweeping dragon wingtip!
    p_f2_t = wp(2.04, .46, .66)  # 2nd dragon wing-finger tip
    p_f3_t = wp(1.66, .44, .12)  # 3rd dragon wing-finger tip
    p_f4_t = wp(1.24, .38, -.26) # 4th dragon wing-finger tip
    p_f5_t = wp(.76,  .28, -.42) # 5th inner wing-finger tip
    p_in_b = wp(.14,  .12, -.34) # Inner root membrane anchor near backpack

    # --- 1. INNER DRAGON WING ARM ('WingInnerL/R') ---
    w_in = m.part(f'{prefix}WingInner{tag}', parent, tuple(p_root))
    # Root brass clockwork gear & hydraulic damper strut
    build_brass_gear(w_in, p_root.x, p_root.y, p_root.z, .17, .12, axis='y', n_teeth=10, sc=sc)
    w_in.rod(SILVER, tuple(p_root + Vector((0, -.04 * sc, -.24 * sc))),
             tuple(p_root.lerp(p_knk, .62) + Vector((0, -.04 * sc, -.10 * sc))),
             .036 * sc, 6, .030 * sc, level=1)
    # Heavy sculpted white-and-dark inner wing arm strut (p_root -> p_knk)
    v_arm = p_knk - p_root
    l_arm = v_arm.length
    e3 = v_arm.normalized()
    e1 = Vector((0.0, 1.0, 0.0))
    e2 = e3.cross(e1).normalized()
    if e2.z < 0:
        e2 = -e2
        e1 = -e1
    oriented_prism(w_in, BONE, (p_root + p_knk) * .5, e1, e2, e3,
                   [(-l_arm * .48, .12 * sc, .20 * sc), (l_arm * .48, .14 * sc, .24 * sc)],
                   chamfer_ratio=.16)
    oriented_prism(w_in, DARK, (p_root + p_knk) * .5 - e2 * (.07 * sc), e1, e2, e3,
                   [(-l_arm * .44, .14 * sc, .08 * sc), (l_arm * .44, .15 * sc, .09 * sc)],
                   chamfer_ratio=.12, level=1)
    # Inner membrane web closing gap between backpack root, knuckle & 5th finger!
    _dragon_web_panel(w_in, p_knk, p_in_b, p_f5_t, sc=sc)
    w_in.rod(DARK, tuple(p_root), tuple(p_in_b), .042 * sc, 6, .036 * sc, level=1)

    # --- 2. OUTER DRAGON WING FAN ('WingOuterL/R' pivoted at knuckle!) ---
    w_out = m.part(f'{prefix}WingOuter{tag}', w_in, tuple(p_knk))
    # Prominent Brass Clockwork Gear Hub & Swept Dragon Thumb-Claw Spike atop knuckle!
    build_brass_gear(w_out, p_knk.x, p_knk.y, p_knk.z, .22, .14, axis='y', n_teeth=12, sc=sc)
    p_claw = p_knk + Vector((-side_s * .14 * sc, -.04 * sc, .44 * sc))
    w_out.rod(BONE, tuple(p_knk + Vector((0, 0, .10 * sc))), tuple(p_claw), .060 * sc, 8, .016 * sc)
    w_out.rod(SILVER, tuple(p_knk + Vector((0, 0, .18 * sc))),
              tuple(p_claw + Vector((0, 0, .06 * sc))), .026 * sc, 6, .010 * sc, level=1)

    # Primary Heavy Leading-Edge Dragon Wing Spar (p_knk -> p_f1_m -> p_f1_t)
    for pa, pb, r0, r1 in ((p_knk, p_f1_m, .090, .072), (p_f1_m, p_f1_t, .070, .022)):
        w_out.rod(BONE, tuple(pa), tuple(pb), r0 * sc, 8, r1 * sc)
        w_out.rod(DARK, tuple(pa + Vector((0, 0, -.05 * sc))),
                  tuple(pb + Vector((0, 0, -.03 * sc))), r0 * .55 * sc, 6, r1 * .55 * sc, level=1)
    orb(w_out, SILVER, tuple(p_f1_m), .085 * sc, 8, level=1)

    # Radiating Mechanical Dragon Wing Fingers (Fingers 2..5) with Mid-Joint Knuckles!
    finger_tips = [p_f1_t, p_f2_t, p_f3_t, p_f4_t, p_f5_t]
    for idx_f, pt in enumerate(finger_tips[1:], start=2):
        p_mid_f = p_knk.lerp(pt, .48)
        w_out.rod(STEEL, tuple(p_knk), tuple(p_mid_f), .046 * sc, 8, .036 * sc)
        orb(w_out, SILVER, tuple(p_mid_f), .054 * sc, 8, level=1)
        w_out.rod(DARK, tuple(p_mid_f), tuple(pt), .036 * sc, 6, .014 * sc)

    # Four Seamless Scalloped Translucent Cyan Dragon-Wing Membranes spanning Fingers 1..5!
    for pa, pb in zip(finger_tips, finger_tips[1:]):
        _dragon_web_panel(w_out, p_knk, pa, pb, sc=sc)

    return w_in, w_out


def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for downward arm segments."""
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_inventor_arm_segments(arm, p_sh, p_elb, p_wrs, side_s):
    """Build detailed collinear Renaissance inventor arm with brass pistons & elbow hubs."""
    orb(arm, DARK, tuple(p_sh), .20, 10)
    arm.rod(STEEL, (p_sh.x, p_sh.y - .18, p_sh.z), (p_sh.x, p_sh.y + .18, p_sh.z), .15, 10, .15, level=1)

    l_ua = (p_elb - p_sh).length
    e_ux, e_ufwd, e_ua, e_uout = build_arm_basis(p_sh, p_elb, side_s)
    arm.rod(DARK, tuple(p_sh), tuple(p_elb), .12, 10, .11)
    arm.rod(SILVER, tuple(p_sh + e_ufwd * .11 + e_ua * .08),
            tuple(p_elb + e_ufwd * .10 - e_ua * .06), .038, 8, .034, level=1)
    p_ua_mid = (p_sh + p_elb) * .5
    oriented_prism(arm, BONE, p_ua_mid + e_uout * .02, e_ux, e_ufwd, e_ua,
                   [(-l_ua * .36, .32, .34), (l_ua * .34, .28, .30)], chamfer_ratio=.18)
    oriented_prism(arm, DARK, p_ua_mid + e_uout * .14, e_ux, e_ufwd, e_ua,
                   [(-l_ua * .24, .08, .20), (l_ua * .22, .07, .18)], chamfer_ratio=.14, level=1)

    arm.rod(DARK, (p_elb.x - .16, p_elb.y, p_elb.z), (p_elb.x + .16, p_elb.y, p_elb.z), .16, 12, .16)
    arm.rod(SILVER, (p_elb.x - .19, p_elb.y, p_elb.z), (p_elb.x + .19, p_elb.y, p_elb.z), .085, 10, .085, level=1)
    slab(arm, BONE, (p_elb.x + side_s * .04, p_elb.y + .14, p_elb.z + .02),
         (.22, .13, .26), rot=(16, 0, 0), chamfer=.04, level=1)

    l_fa = (p_wrs - p_elb).length
    e_fx, e_ffwd, e_fa, e_fout = build_arm_basis(p_elb, p_wrs, side_s)
    arm.rod(DARK, tuple(p_elb), tuple(p_wrs), .11, 10, .095)
    p_fa_mid = (p_elb + p_wrs) * .5
    oriented_prism(arm, BONE, p_fa_mid, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .36, .32, .34), (l_fa * .36, .27, .28)], chamfer_ratio=.18)
    oriented_prism(arm, TEAM, p_fa_mid + e_fout * .14, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .28, .08, .22), (l_fa * .28, .07, .18)], chamfer_ratio=.14, level=1)
    oriented_prism(arm, SILVER, p_wrs - e_fa * .06, e_fx, e_ffwd, e_fa,
                   [(-.048, .29, .30), (.045, .25, .26)], chamfer_ratio=.16)
    return e_fx, e_ffwd, e_fa, e_fout


# ---------------------------------------------------------------------------
# 1. Da Vinci Sculpted Legs & Mine-Drop Glide Rig
# ---------------------------------------------------------------------------

def build_davinci_legs(m, pelvis):
    """Build athletic Renaissance Inventor legs with knee drums, calf fins & glide/crouch poses."""
    slab(pelvis, DARK, (0.0, 0.0, 2.30), (.90, .64, .42), chamfer=.10)
    slab(pelvis, BONE, (0.0, -.26, 2.26), (.40, .34, .54), chamfer=.09, taper=(.72, .80))
    slab(pelvis, TEAM, (0.0, -.38, 2.14), (.24, .14, .26), chamfer=.04, level=1)
    for s in (-1, 1):
        # Sculpted Vitruvian-engraved hip tassets (Hero & Front Views!)
        slab(pelvis, BONE, (s * .58, -.04, 2.16), (.24, .68, .66),
             rot=(0, -s * 18, 0), chamfer=.09, taper=(.84, .88))
        slab(pelvis, TEAM, (s * .64, -.04, 2.40), (.15, .56, .16),
             rot=(0, -s * 18, 0), chamfer=.03, level=1)
        slab(pelvis, SILVER, (s * .64, -.04, 2.04), (.06, .34, .34),
             rot=(0, -s * 18, 0), chamfer=.02, level=0)

    # Rear undercarriage optical mine-drop bay marker for Skill 2 (Ornithopter Glide!)
    m.part('MineDropOrigin', pelvis, (0.0, .24, 1.92))

    for s, label, phase in ((-1, 'L', 0.0), (1, 'R', .5)):
        hx, kx, fx = s * .46, s * .54, s * .61

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.20))
        hip.rod(DARK, (hx, 0.0, 2.20), (kx, -.04, 1.24), .21, 10, .19)
        p_th = Vector(((hx + kx) * .5, -.02, 1.72))
        slab(hip, BONE, (p_th.x + s * .02, -.04, 1.74), (.48, .56, .90),
             rot=(2, -s * 5, 0), chamfer=.12, taper=(.86, .88))
        slab(hip, STEEL, (p_th.x + s * .23, -.02, 1.72), (.13, .36, .52),
             rot=(2, -s * 5, 0), chamfer=.04, level=1)

        knee = m.part('Knee' + label, hip, (kx, -.04, 1.24))
        knee.rod(DARK, (kx - .21, -.02, 1.24), (kx + .21, -.02, 1.24), .20, 10, .20)
        knee.rod(SILVER, (kx - .23, -.02, 1.24), (kx + .23, -.02, 1.24), .11, 10, .11, level=1)
        slab(knee, BONE, (kx, -.28, 1.26), (.38, .24, .46), chamfer=.08, taper=(.78, .86))
        slab(knee, TEAM, (kx, -.34, 1.38), (.24, .12, .14), chamfer=.03, level=1)

        knee.rod(DARK, (kx, 0.0, 1.20), (fx, .02, .24), .20, 10, .18)
        p_sh = Vector(((kx + fx) * .5, -.01, .72))
        slab(knee, BONE, (p_sh.x + s * .02, -.02, .72), (.48, .56, .90),
             rot=(-2, -s * 4, 0), chamfer=.12, taper=(.82, .86))
        # Swept aerodynamic calf fin (Side View!)
        slab(knee, BONE, (p_sh.x, .30, .78), (.14, .22, .38), rot=(26, 0, 0),
             chamfer=.04, taper=(.55, .60), level=1)
        slab(knee, BONE, (fx, -.02, .34), (.52, .54, .22), chamfer=.07, taper=(1.06, 1.06), level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .24))
        f_yaw = -s * 10.0
        slab(foot, BONE, (fx, -.06, .18), (.48, .62, .24), rot=(0, 0, f_yaw), chamfer=.07)
        slab(foot, TEAM, (fx, -.32, .14), (.42, .36, .16), rot=(0, 0, f_yaw), chamfer=.05, taper=(.80, .86))
        slab(foot, DARK, (fx, .20, .10), (.40, .36, .20), rot=(0, 0, f_yaw), chamfer=.04)
        slab(foot, DARK, (fx, -.38, .07), (.44, .34, .14), rot=(0, 0, f_yaw), chamfer=.04, level=1)

        if phase == 0.0:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, -24), (.50, 0), (.75, 22), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 22), (.50, 8), (.75, 34), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, 4), (.50, -4), (.75, -16), (1, -4)])
        else:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, 22), (.50, 0), (.75, -24), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 34), (.50, 8), (.75, 22), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, -16), (.50, -4), (.75, 4), (1, -4)])

        # SKILL 2 (Ornithopter Glide): sleek aerodynamic tucked flight legs trailing behind!
        hip.motion('skill_2', 'rx', [(0.00, 0.0), (.18, 22.0), (.80, 24.0), (1.00, 0.0)])
        knee.motion('skill_2', 'rx', [(0.00, 0.0), (.18, 36.0), (.80, 38.0), (1.00, 0.0)])
        foot.motion('skill_2', 'rx', [(0.00, 0.0), (.18, 28.0), (.80, 28.0), (1.00, 0.0)])

        # FULL TRANSFORM: Deep crouch ('fold') & heroic stand-up ('deploy')
        hip.motion('fold', 'rx', [(0.00, 0.0), (.18, -14.0), (.72, -68.0), (1.00, -68.0)])
        knee.motion('fold', 'rx', [(0.00, 0.0), (.18, 26.0), (.72, 118.0), (1.00, 118.0)])
        foot.motion('fold', 'rx', [(0.00, 0.0), (.18, -12.0), (.72, -50.0), (1.00, -50.0)])

        hip.motion('deploy', 'rx', [(0.00, -68.0), (.22, -64.0), (.76, -4.0), (1.00, 0.0)])
        knee.motion('deploy', 'rx', [(0.00, 118.0), (.22, 112.0), (.76, 8.0), (1.00, 0.0)])
        foot.motion('deploy', 'rx', [(0.00, -50.0), (.22, -48.0), (.76, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Da Vinci Upper Body: Goggles Head, Dragon Wings, Pro Gatling & Orb Gun
# ---------------------------------------------------------------------------

def build_davinci_upper_body(m, pelvis):
    """Build Torso, Inventor Head, Colossal Dragon Wings, Pro Clockwork Gatling & Wrist Orb Gun."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.48))

    # 1. Renaissance Armored Cuirass, Brass Shoulder Gears, Piston Waist & Thruster Backpack
    slab(torso, DARK, (0.0, 0.0, 2.74), (.74, .56, .56), chamfer=.08)
    for k in range(3):
        slab(torso, TEAM, (0.0, -.26, 2.56 + k * .14), (.44 + k * .08, .16, .10),
             chamfer=.03, level=1)
    for s in (-1, 1):
        torso.rod(SILVER, (s * .28, -.22, 2.50), (s * .34, -.20, 2.98), .036, 6, .034, level=1)

    slab(torso, DARK, (0.0, .02, 3.38), (1.30, .86, .84), chamfer=.16)
    slab(torso, BONE, (0.0, -.04, 3.42), (1.44, .92, .88), chamfer=.18, taper=(1.12, .92))
    slab(torso, TEAM, (0.0, -.02, 3.80), (1.24, .78, .22), chamfer=.10, level=1)
    for s in (-1, 1):
        slab(torso, BONE, (s * .44, -.38, 3.46), (.52, .26, .48),
             rot=(-8, -s * 12, -s * 14), chamfer=.08)
        slab(torso, LAMP, (s * .46, -.48, 3.34), (.24, .05, .06),
             rot=(-8, -s * 12, -s * 14), level=0)
        # Signature exposed Brass Clockwork Gears embedded at the upper chest-shoulder joints!
        build_brass_gear(torso, s * .74, -.36, 3.60, .17, .10, axis='y', n_teeth=10)

    # Central Glowing Cyan Vitruvian Chest Core
    torso.rod(DARK, (0.0, -.42, 3.38), (0.0, -.54, 3.38), .27, 14, .25)
    torso.rod(SILVER, (0.0, -.48, 3.38), (0.0, -.56, 3.38), .23, 14, .21, level=1)
    orb(torso, LAMP, (0.0, -.55, 3.38), .19, 12)

    # Heavy Renaissance Thruster Backpack supporting the Dragon Wings (Back View!)
    slab(torso, BONE, (0.0, .66, 3.44), (1.02, .52, .98), chamfer=.12, taper=(.88, .92))
    slab(torso, SILVER, (0.0, .90, 3.58), (.46, .10, .36), chamfer=.04, level=1)
    for s in (-1, 1):
        torso.rod(DARK, (s * .30, .70, 3.04), (s * .36, .92, 2.74), .19, 10, .15)
        torso.rod(LAMP, (s * .35, .90, 2.78), (s * .37, .94, 2.70), .10, 8, .08, level=0)

    # 2. RENAISSANCE INVENTOR HEAD: BRASS GOGGLES + MONOCULAR + LAUREL WREATH + BEARD!
    head = m.part('Head', torso, (0.0, 0.0, 3.90))
    head.rod(DARK, (0.0, 0.0, 3.80), (0.0, 0.0, 4.04), .18, 10, .16)
    slab(head, BONE, (0.0, .02, 4.28), (.42, .48, .44), chamfer=.13, taper=(.84, .84))
    slab(head, DARK, (0.0, -.16, 4.18), (.32, .22, .22), chamfer=.06)
    # Sculpted Mechanical Da Vinci Sage Beard & Cyan Lower Faceplate (Detail middle right!)
    slab(head, LAMP, (0.0, -.25, 4.17), (.20, .05, .065), chamfer=.02)
    slab(head, BONE, (0.0, -.24, 4.04), (.24, .18, .22), rot=(14, 0, 0),
         chamfer=.05, taper=(.50, .72))
    for s in (-1, 1):
        slab(head, BONE, (s * .11, -.21, 4.09), (.11, .16, .18),
             rot=(12, -s * 16, -s * 12), chamfer=.03, level=1)
        # Signature Brass Inventor Goggles (twin thick brass rings + blazing cyan lenses!)
        head.rod(SILVER, (s * .11, -.22, 4.26), (s * .11, -.31, 4.26), .092, 12, .088)
        head.rod(DARK, (s * .11, -.26, 4.26), (s * .11, -.32, 4.26), .074, 12, .072, level=1)
        orb(head, LAMP, (s * .11, -.30, 4.26), .062, 10)
        # Renaissance Royal-Blue Laurel Wreath & Swept Brass Temple Wings (Side & Detail Views!)
        slab(head, TEAM, (s * .20, .02, 4.40), (.09, .34, .12),
             rot=(-16, -s * 14, -s * 10), chamfer=.03, level=1)
        slab(head, SILVER, (s * .24, .12, 4.38), (.06, .30, .14),
             rot=(-32, s * 10, -s * 20), chamfer=.02, taper=(.42, .68))
        head.rod(STEEL, (s * .20, .00, 4.26), (s * .25, .00, 4.26), .075, 10, .068, level=1)
    # Asymmetric Brass Monocular Magnifier Scope perched atop right goggle rim!
    head.rod(SILVER, (-.17, -.21, 4.35), (-.17, -.33, 4.35), .054, 10, .048)
    orb(head, LAMP, (-.17, -.33, 4.35), .036, 8, level=0)

    waves(head, 'idle_loop', 'rz', 5.5)
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])

    # 3. COLOSSAL MECHANICAL DRAGON ORNITHOPTER WINGS (~5.5m SPAN, 2 JOINTS PER SIDE!)
    for s in (-1, 1):
        w_in, w_out = build_dragon_ornithopter_wing(
            m, torso, side_s=s, root_pos=(s * .44, .58, 3.52), sc=1.0, prefix=''
        )
        # Majestic breathing wing sway in idle & stride
        waves(w_in, 'idle_loop', 'rz', s * 4.5)
        waves(w_in, 'idle_loop', 'ry', -s * 3.0)
        waves(w_out, 'idle_loop', 'rz', s * 5.0)
        waves(w_in, 'move_loop', 'rz', s * 8.0, cycles=2)
        waves(w_out, 'move_loop', 'rz', s * 10.0, cycles=2)

        # SKILL 1 (Clockwork Gatling): flares wings braced backward to absorb recoil!
        w_in.motion('skill_1', 'rz', [(0.00, 0.0), (.16, s * 16.0), (.84, s * 14.0), (1.00, 0.0)])
        w_out.motion('skill_1', 'rz', [(0.00, 0.0), (.16, -s * 12.0), (.84, -s * 10.0), (1.00, 0.0)])

        # SKILL 2 (Ornithopter Glide): FULL EPIC DRAGON WINGBEATS & WIDE GLIDE!
        w_in.motion('skill_2', 'rz', [
            (0.00, 0.0), (.16, -s * 22.0), (.45, -s * 14.0), (.74, -s * 22.0), (1.00, 0.0),
        ])
        w_in.motion('skill_2', 'ry', [
            (0.00, 0.0), (.14, -s * 26.0), (.32, s * 22.0),
            (.52, -s * 24.0), (.72, s * 20.0), (.88, -s * 14.0), (1.00, 0.0),
        ])
        w_out.motion('skill_2', 'rz', [
            (0.00, 0.0), (.18, -s * 16.0), (.42, s * 12.0), (.70, -s * 16.0), (1.00, 0.0),
        ])

        # FULL TRANSFORM: Folds colossal dragon wings dramatically tight behind back!
        w_in.motion('fold', 'rz', [(0.00, 0.0), (.20, s * 12.0), (.78, s * 46.0), (1.00, s * 46.0)])
        w_out.motion('fold', 'rz', [(0.00, 0.0), (.20, s * 10.0), (.78, s * 44.0), (1.00, s * 44.0)])
        w_in.motion('deploy', 'rz', [(0.00, s * 46.0), (.22, s * 40.0), (.78, -s * 8.0), (1.00, 0.0)])
        w_out.motion('deploy', 'rz', [(0.00, s * 44.0), (.22, s * 38.0), (.78, -s * 6.0), (1.00, 0.0)])

    # 4. RIGHT ARM (-X = character's right) + PRO-GRADE CLOCKWORK PLASMA GATLING!
    sh_r = (-.98, 0.0, 3.66)
    arm_r = m.part('ArmR', torso, sh_r)
    slab(arm_r, BONE, (-1.14, 0.0, 3.74), (.72, .80, .46), rot=(0, 18, 0), chamfer=.12, taper=(.88, .90))
    slab(arm_r, TEAM, (-1.20, 0.0, 3.84), (.58, .70, .20), rot=(0, 18, 0), chamfer=.06)
    slab(arm_r, SILVER, (-1.28, 0.0, 3.58), (.48, .76, .12), rot=(0, 24, 0), chamfer=.03, level=1)

    p_sh_r = Vector((-1.04, 0.0, 3.56))
    p_elb_r = Vector((-1.24, -.06, 2.94))
    p_wrs_r = Vector((-1.40, -.34, 2.52))
    build_inventor_arm_segments(arm_r, p_sh_r, p_elb_r, p_wrs_r, side_s=-1)

    # GATLING PIVOT at Right Fist -> Entire Gatling built strictly collinear with local -Y!
    #   * In idle/move, GatlingPivot tilts +28° rx -> hangs heroically downward-forward!
    #   * In fire_ground & skill_1, ArmR (-18°) + GatlingPivot (+18°) = 0° DEAD-AHEAD (-Y)!
    #   * Inside GatlingPivot, 'GatlingBarrels' spins WOBBLE-FREE on local 'ry'!
    gx, gy, gz_grip = p_wrs_r.x, p_wrs_r.y, p_wrs_r.z
    gz = gz_grip - .34  # Gun centerline sits cleanly under the top brass carry-handle!
    gat = m.part('GatlingPivot', arm_r, (gx, gy, gz_grip))

    # Sculpted 5-Finger Armored Right Fist wrapped tightly around the top brass carry-handle!
    slab(gat, DARK, (gx, gy, gz_grip), (.16, .17, .14), chamfer=.035)
    slab(gat, BONE, (gx - .06, gy, gz_grip + .02), (.07, .15, .12), chamfer=.025)
    for k in range(4):
        slab(gat, DARK, (gx + .04, gy - .055 + k * .036, gz_grip - .04), (.12, .030, .055), chamfer=.008)
    # Curved Brass Top Carry-Handle & Braided Energy Conduit Hose linking receiver to forearm!
    gat.rod(SILVER, (gx, gy + .18, gz + .18), (gx, gy + .14, gz_grip), .040, 8, .036)
    gat.rod(SILVER, (gx, gy + .14, gz_grip), (gx, gy - .16, gz_grip), .042, 8, .042)
    gat.rod(SILVER, (gx, gy - .16, gz_grip), (gx, gy - .20, gz + .18), .040, 8, .036)
    gat.rod(DARK, (gx - .06, gy + .24, gz + .14), (gx - .10, gy + .18, gz_grip + .14), .032, 6, .030, level=1)
    gat.rod(DARK, (gx - .10, gy + .18, gz_grip + .14), (gx - .04, gy + .08, gz_grip + .24), .030, 6, .028, level=1)

    # 1) Heavy Clockwork Breech Receiver, Brass Frame & Underslung Glowing Cyan Plasma Canister!
    slab(gat, DARK, (gx, gy + .04, gz), (.38, .88, .40), chamfer=.07)
    slab(gat, STEEL, (gx, gy + .02, gz + .04), (.42, .72, .30), chamfer=.06, level=1)
    slab(gat, SILVER, (gx, gy - .36, gz), (.42, .14, .42), chamfer=.05)
    # Rear brass flywheel cap
    gat.rod(DARK, (gx, gy + .46, gz), (gx, gy + .58, gz), .16, 12, .13, level=1)
    # Underslung Cylindrical Glowing Cyan Plasma Feed Canister + Brass End-Caps + Pressure Tube!
    gat.rod(SILVER, (gx, gy + .26, gz - .32), (gx, gy + .16, gz - .32), .165, 12, .165)
    gat.rod(LAMP, (gx, gy + .16, gz - .32), (gx, gy - .22, gz - .32), .142, 12, .142)
    gat.rod(ACCENT, (gx, gy + .14, gz - .32), (gx, gy - .20, gz - .32), .156, 12, .156, level=1)
    gat.rod(SILVER, (gx, gy - .22, gz - .32), (gx, gy - .34, gz - .32), .165, 12, .152)
    gat.rod(STEEL, (gx, gy - .32, gz - .30), (gx, gy - .82, gz - .24), .044, 8, .038, level=1)
    # Lower forward brass tripod/stabilizer skid rod underneath barrel shroud
    gat.rod(SILVER, (gx, gy - .80, gz - .24), (gx, gy - 1.56, gz - .22), .036, 8, .032, level=1)

    # 2) THREE MESHING SPINNING BRASS CLOCKWORK GEARS ON THE OUTER (-X) RECEIVER FLANK!
    g_specs = [
        ('GearMain',  gx - .23, gy + .14, gz + .02, .17, .07, 10,  1.0),
        ('GearDrive', gx - .24, gy - .10, gz - .08, .12, .07,  8, -1.5),
        ('GearAux',   gx - .23, gy - .26, gz + .08, .09, .06,  8,  2.0),
    ]
    for gname, x_g, y_g, z_g, rad_g, th_g, nt_g, mult_g in g_specs:
        gp = m.part(gname, gat, (x_g, y_g, z_g))
        build_brass_gear(gp, x_g, y_g, z_g, rad_g, th_g, axis='x', n_teeth=nt_g)
        for clip, base_deg in (('fire_ground', 360.0), ('fire_air', 360.0), ('skill_1', 1080.0)):
            gp.motion(clip, 'rx', [(k / 16, base_deg * mult_g * k / 16) for k in range(17)])

    # 3) WOBBLE-FREE 6-BARREL ROTARY PLASMA CLUSTER ('GatlingBarrels' spins on local 'ry'!)
    barrels = m.part('GatlingBarrels', gat, (gx, gy - .42, gz))
    # Rear Glowing Cyan Plasma Accelerator Chamber with 4 Brass Ribs (y = -0.44..-0.86)
    barrels.rod(LAMP, (gx, gy - .44, gz), (gx, gy - .86, gz), .165, 14, .165)
    for k in range(4):
        yr = gy - .50 - k * .10
        barrels.rod(SILVER, (gx, yr + .02, gz), (gx, yr - .02, gz), .192, 12, .192, level=1)
    # Central Glowing Cyan Accelerator Core Rod running straight down center of the 6 barrels!
    barrels.rod(LAMP, (gx, gy - .84, gz), (gx, gy - 1.66, gz), .058, 10, .048)
    # Mid & Front Heavy Brass Barrel Clamp Rings (y = -1.16 & -1.58)
    for yc_r, rc_r in ((gy - .88, .21), (gy - 1.24, .195), (gy - 1.58, .205)):
        barrels.rod(SILVER, (gx, yc_r + .045, gz), (gx, yc_r - .045, gz), rc_r, 12, rc_r)
        barrels.rod(DARK, (gx, yc_r + .052, gz), (gx, yc_r - .052, gz), rc_r * .74, 12, rc_r * .74, level=1)
    # 6 Individual Heavy Gunmetal Rotary Barrels arranged in a crisp circle (r = 0.125m)!
    for k in range(6):
        a = k * (2 * pi / 6)
        bx_b = gx + .125 * cos(a)
        bz_b = gz + .125 * sin(a)
        barrels.rod(DARK, (bx_b, gy - .84, bz_b), (bx_b, gy - 1.74, bz_b), .042, 8, .038)
        barrels.rod(STEEL, (bx_b, gy - 1.58, bz_b), (bx_b, gy - 1.76, bz_b), .048, 8, .044, level=1)
        barrels.rod(LAMP, (bx_b, gy - 1.73, bz_b), (bx_b, gy - 1.77, bz_b), .024, 6, .018, level=0)

    # Blazing Wobble-Free Rotary Barrel Spin!
    for clip, turns in (('fire_ground', 2), ('fire_air', 2), ('skill_1', 5)):
        barrels.motion(clip, 'ry', [(k / 20, 360.0 * turns * k / 20) for k in range(21)])

    m.part('GatlingMuzzle', gat, (gx, gy - 1.82, gz))
    m.part('GroundMuzzle', gat, (gx, gy - 1.82, gz))
    m.part('AirMuzzle', gat, (gx, gy - 1.82, gz))

    # 5. LEFT ARM (+X = character's left) + MICRO PLASMA BLASTER + TOGGLEABLE PLASMA ORB!
    sh_l = (.98, 0.0, 3.66)
    arm_l = m.part('ArmL', torso, sh_l)
    slab(arm_l, BONE, (1.14, 0.0, 3.74), (.72, .80, .46), rot=(0, -18, 0), chamfer=.12, taper=(.88, .90))
    slab(arm_l, TEAM, (1.20, 0.0, 3.84), (.58, .70, .20), rot=(0, -18, 0), chamfer=.06)
    slab(arm_l, SILVER, (1.28, 0.0, 3.58), (.48, .76, .12), rot=(0, -24, 0), chamfer=.03, level=1)

    p_sh_l = Vector((1.04, 0.0, 3.56))
    p_elb_l = Vector((1.24, -.06, 2.94))
    p_wrs_l = Vector((1.34, -.26, 2.44))
    e_out_l, e_fwd_l, e_len_l, _ = build_inventor_arm_segments(
        arm_l, p_sh_l, p_elb_l, p_wrs_l, side_s=1
    )

    # Sculpted 5-Finger Armored Left Hand (relaxed open-ready pose matching Hero image!)
    p_fist_l = p_wrs_l + e_len_l * .09
    oriented_prism(arm_l, DARK, p_fist_l, e_out_l, e_fwd_l, e_len_l,
                   [(-.09, .15, .17), (.09, .14, .16)], chamfer_ratio=.22)
    oriented_prism(arm_l, BONE, p_fist_l + e_out_l * .065 + e_fwd_l * .01, e_out_l, e_fwd_l, e_len_l,
                   [(-.075, .06, .15), (.075, .055, .14)], chamfer_ratio=.20)
    for k in range(4):
        s_f = -.06 + k * .04
        oriented_prism(arm_l, DARK, p_fist_l + e_fwd_l * s_f - e_out_l * .045 + e_len_l * .08,
                       e_out_l, e_fwd_l, e_len_l, [(-.055, .065, .032), (.055, .045, .026)], chamfer_ratio=.18)
    oriented_prism(arm_l, BONE, p_fist_l + e_fwd_l * .085 - e_out_l * .035,
                   e_out_l, e_fwd_l, e_len_l, [(-.045, .065, .046), (.045, .055, .040)], chamfer_ratio=.18)

    # SMALL LEFT WRIST PLASMA BLASTER & HOLO-ORB PROJECTOR (matches Detail Breakdown bottom right!)
    p_fa_mid_l = (p_elb_l + p_wrs_l) * .5
    p_pod = p_fa_mid_l + e_out_l * .19
    # White & gunmetal beveled wrist projector cowl + brass clockwork dial
    oriented_prism(arm_l, BONE, p_pod, e_out_l, e_fwd_l, e_len_l,
                   [(-.28, .16, .28), (.26, .14, .24)], chamfer_ratio=.16)
    oriented_prism(arm_l, DARK, p_pod + e_out_l * .05, e_out_l, e_fwd_l, e_len_l,
                   [(-.22, .10, .20), (.22, .09, .18)], chamfer_ratio=.14, level=1)
    # Glowing cyan plasma power cell recessed on outer housing
    oriented_prism(arm_l, LAMP, p_pod + e_out_l * .10 - e_len_l * .02, e_out_l, e_fwd_l, e_len_l,
                   [(-.11, .035, .09), (.11, .035, .08)], chamfer_ratio=.10)
    # Small Compact Twin-Tube Plasma Wrist Pistol Barrels pointing collinearly down forearm (+e_len_l)!
    p_gb0 = p_pod + e_out_l * .05 + e_fwd_l * .04 + e_len_l * .04
    p_gb1 = p_gb0 + e_len_l * .46
    arm_l.rod(DARK, tuple(p_gb0), tuple(p_gb1), .055, 10, .046)
    arm_l.rod(SILVER, tuple(p_gb0 + e_len_l * .08), tuple(p_gb0 + e_len_l * .16), .066, 10, .064, level=1)
    arm_l.rod(LAMP, tuple(p_gb1 - e_len_l * .08), tuple(p_gb1 + e_len_l * .06), .036, 8, .024)
    # Secondary side stabilizer barrel
    p_gb2_0 = p_pod + e_out_l * .07 - e_fwd_l * .08 + e_len_l * .06
    arm_l.rod(STEEL, tuple(p_gb2_0), tuple(p_gb2_0 + e_len_l * .32), .034, 8, .028, level=1)
    m.part('LeftBlasterMuzzle', arm_l, tuple(p_gb1 + e_len_l * .08))

    # TOGGLEABLE VITRUVIAN PLASMA POLYHEDRON SPHERE ('LeftPlasmaOrb' — toggleable ON/OFF!)
    # Projects from upper-outer emitter lens; Godot can toggle LeftPlasmaOrb.visible directly,
    # AND 'orb_toggle' / 'fold' / 'skill_1' animate docking/deploying cleanly!
    p_lens = p_pod + e_out_l * .12 - e_len_l * .14
    arm_l.rod(SILVER, tuple(p_lens - e_out_l * .03), tuple(p_lens + e_out_l * .03), .062, 10, .052, level=1)
    orb(arm_l, LAMP, tuple(p_lens + e_out_l * .03), .038, 8)

    p_orb = p_lens + e_out_l * .24 - e_len_l * .12
    p_orb_node = m.part('LeftPlasmaOrb', arm_l, tuple(p_orb))
    build_vitruvian_icosahedron(p_orb_node, p_orb.x, p_orb.y, p_orb.z, radius=.21, sc=1.0)
    m.part('LeftOrbOrigin', p_orb_node, tuple(p_orb))

    # Smooth continuous spin while ON + toggle/dock motion in 'orb_toggle', 'skill_1' & 'fold'
    for clip in ('idle_loop', 'move_loop', 'fire_air', 'skill_2'):
        p_orb_node.motion(clip, 'rz', [(k / 16, 360.0 * k / 16) for k in range(17)])
        p_orb_node.motion(clip, 'ry', [(k / 16, 180.0 * k / 16) for k in range(17)])
    p_orb_node.motion('skill_2', 'x', [(0.00, 0.0), (.20, .14), (.80, .14), (1.00, 0.0)])
    # Dedicated 'orb_toggle' clip: docks tightly onto emitter (OFF) then projects outward spinning (ON)!
    p_orb_node.motion('orb_toggle', 'x', [(0.00, 0.0), (.28, -.16), (.56, -.16), (.84, .06), (1.00, 0.0)])
    p_orb_node.motion('orb_toggle', 'rz', [(k / 16, 360.0 * k / 16) for k in range(17)])
    p_orb_node.motion('skill_1', 'x', [(0.00, 0.0), (.18, -.14), (.84, -.14), (1.00, 0.0)])
    p_orb_node.motion('fold', 'x', [(0.00, 0.0), (.74, -.16), (1.00, -.16)])
    p_orb_node.motion('deploy', 'x', [(0.00, -.16), (.74, 0.0), (1.00, 0.0)])

    # --- Combat, Gatling Stream, Ornithopter Glide, Orb Toggle & Transform Arm Animations ---
    # Idle / Move: Gatling hangs heroically downward-forward (+28° rx)
    gat.motion('idle_loop', 'rx', [(0.00, 28.0), (.50, 26.0), (1.00, 28.0)])
    gat.motion('move_loop', 'rx', [(0.00, 24.0), (.25, 20.0), (.50, 24.0), (.75, 28.0), (1.00, 24.0)])
    waves(arm_r, 'idle_loop', 'rx', 2.0)
    waves(arm_l, 'idle_loop', 'rx', -2.0)
    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 10), (.50, 0), (.75, -10), (1, 0)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -12), (.50, 0), (.75, 12), (1, 0)])

    # BASIC GROUND ATTACK: Raises Gatling level straight forward (-18° + 18° = 0° dead -Y!)
    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.16, -18.0), (.82, -18.0), (1.00, 0.0)])
    gat.motion('fire_ground', 'rx', [(0.00, 28.0), (.16, 18.0), (.82, 18.0), (1.00, 28.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.18, -32.0), (.80, -30.0), (1.00, 0.0)])

    # BASIC AIR ATTACK: Elevates Gatling & Left Wrist Blaster skyward (-48° + 10° = -38° up!)
    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.16, -48.0), (.82, -48.0), (1.00, 0.0)])
    gat.motion('fire_air', 'rx', [(0.00, 28.0), (.16, 10.0), (.82, 10.0), (1.00, 28.0)])
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.16, -98.0), (.82, -98.0), (1.00, 0.0)])

    # SKILL 1 — CLOCKWORK GATLING (20-bullet plasma stream): Braced firing stance + slight sweep!
    arm_r.motion('skill_1', 'rx', [(0.00, 0.0), (.12, -22.0), (.86, -22.0), (1.00, 0.0)])
    arm_r.motion('skill_1', 'rz', [(0.00, 0.0), (.18, -10.0), (.50, 12.0), (.82, -6.0), (1.00, 0.0)])
    gat.motion('skill_1', 'rx', [(0.00, 28.0), (.12, 22.0), (.86, 22.0), (1.00, 28.0)])
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.14, -46.0), (.84, -44.0), (1.00, 0.0)])

    # SKILL 2 — ORNITHOPTER GLIDE: Swept aerodynamic dive pose, left wrist emitter extended!
    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.18, 16.0), (.80, 16.0), (1.00, 0.0)])
    gat.motion('skill_2', 'rx', [(0.00, 28.0), (.18, 18.0), (.80, 18.0), (1.00, 28.0)])
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -68.0), (.80, -68.0), (1.00, 0.0)])

    # ORB TOGGLE: Lifts left wrist blaster forward to switch the plasma sphere OFF / ON!
    arm_l.motion('orb_toggle', 'rx', [(0.00, 0.0), (.20, -66.0), (.82, -66.0), (1.00, 0.0)])
    gat.motion('orb_toggle', 'rx', [(0.00, 28.0), (1.00, 28.0)])

    # FULL TRANSFORM: Compact crouch-lock ('fold') & heroic rise ('deploy')
    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -10.0), (.78, -28.0), (1.00, -28.0)])
    gat.motion('fold', 'rx', [(0.00, 28.0), (.78, 28.0), (1.00, 28.0)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -14.0), (.78, -42.0), (1.00, -42.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -28.0), (.24, -24.0), (.78, -4.0), (1.00, 0.0)])
    gat.motion('deploy', 'rx', [(0.00, 28.0), (1.00, 28.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -42.0), (.24, -36.0), (.78, -5.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Da Vinci Titan Assembly
# ---------------------------------------------------------------------------

def build_davinci_titan(lod):
    m = Model('DaVinciTitan', 73, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.30))

    build_davinci_legs(m, pelvis)
    build_davinci_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .030)
    waves(pelvis, 'move_loop', 'z', .054, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.14, -.08), (.84, -.08), (1.00, 0.0)])
    # SKILL 2 (Ornithopter Glide): lifts airborne (+0.85m) & pitches forward into dragon glide!
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.18, .82), (.50, .96), (.82, .80), (1.00, 0.0)])
    pelvis.motion('skill_2', 'rx', [(0.00, 0.0), (.18, 18.0), (.80, 18.0), (1.00, 0.0)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.18), (.72, -1.08), (1.00, -1.08)])
    pelvis.motion('deploy', 'z', [(0.00, -1.08), (.22, -1.02), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='da_vinci',
        build_fn=build_davinci_titan,
        theme=DAVINCI_THEME,
        accent_cfg=DAVINCI_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )