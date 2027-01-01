"""Standalone Command Headquarters: Tổng Hành Dinh Heracles (Pure Nemean Lion Command HQ).
Pure sculpted Mechanical Nemean Lion Monument atop the Command Bridge (ZERO humanoid face/head!):
  - Crowned by 'NemeanLionCrown' -> 'LionLowerJaw' + 'HQLionManeHalo' + 'SeismicManeRing':
      * 100% pure fierce mechanical Nemean Lion Head: sloped feline nasal bridge, dark
        inverted-triangle nose, V-furrowed brow, recessed glowing cyan predator eyes,
        6 sharp upper metallic fangs, and swept-back lion ears.
      * Articulated 'LionLowerJaw' with 4 upward-pointing lower fangs & armored lion chin —
        NO human/robot face inside the mouth! Inside the dark roaring throat sits a blazing
        cyan Seismic Plasma Core ('LionRoarOrigin').
      * Lush radiating sunburst mane halo: solid inner backing core + 11 outer radiating
        curved fur blades (-105°..+105°) + 10 staggered inner ruff blades + chin-framing
        mane locks + 8 cheek ruff blades + 9 back mane cape blades + spinning 'SeismicManeRing'.
  - Mid-Citadel flanks carry Twin Spinning Circular Seismic Discs ('HQSeismicDiscL/R') and
    Twin Elevated 6-Tube (3x2) Seismic Bombardment Pods ('SeismicPodL/R').
  - Exact Commander Skill Clip: 'fire_heracles' (matches JSON "hq_anim_clip": "fire_heracles")
    — elevates & tilts the Nemean Lion Head skyward (-14°), snaps 'LionLowerJaw' wide open
    (+30°) in a seismic plasma roar, spins halo & discs rapidly, and fires SeismicPodL/R!
  - Full Telescoping Transform Clips: 'deploy' / 'deploy_heracles' & 'fold' / 'fold_heracles'.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres.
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
from titan_heracles import HERACLES_THEME, HERACLES_PLASMA

REF_IMAGE = 'Gemini_Generated_Image_f7a4d00f49359ec4 (4).png'

# Exact clip name matching JSON commander_skill.hq_anim_clip = "fire_heracles"
EXTRA_CLIPS = {
    'fire_heracles': (236, 48),
    'deploy_heracles': (292, 36),
    'fold_heracles': (336, 36),
}


# ---------------------------------------------------------------------------
# Self-Contained Curved Fur-Blade Helper for Radiating Lion Mane Halo
# ---------------------------------------------------------------------------

def hq_mane_tuft(part, p0, p1, p2, w0, t0, w1, t1, w2=.04, t2=.025,
                 flat_dir=(0.0, 1.0, 0.0), mat=BONE, level=2):
    """Build a seamless 2-segment curved, broad tapering lion mane fur blade via oriented_prism.
    Guarantees right-handed (e1, e2, e3) with e3 along lock direction, e1 thickness, e2 width.
    """
    fd = Vector(flat_dir).normalized()
    for pa, pb, wa, ta, wb, tb, ov in (
        (Vector(p0), Vector(p1), w0, t0, w1, t1, .028),
        (Vector(p1), Vector(p2), w1, t1, w2, t2, .042),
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
        e1 = f_perp.normalized()
        e2 = e3.cross(e1).normalized()
        oriented_prism(
            part, mat, (pa + pb) * .5, e1, e2, e3,
            [(-l * .50 - ov, ta, wa), (l * .50 + ov, tb, wb)],
            chamfer_ratio=.22, level=level,
        )


# ---------------------------------------------------------------------------
# 1. Circular Illuminated Plinth, Perimeter Walls, 4 Watchtowers & Hangar Gate
# ---------------------------------------------------------------------------

def build_hq_base_and_walls(m, base, lod):
    """Build circular illuminated HQ plinth, fortified perimeter walls, watchtowers & hangar."""
    base.rod(DARK, (0.0, 0.0, .00), (0.0, 0.0, .34), 3.46, 32, 3.40)
    base.rod(LAMP, (0.0, 0.0, .14), (0.0, 0.0, .24), 3.47, 32, 3.45)
    base.rod(STEEL, (0.0, 0.0, .32), (0.0, 0.0, .42), 3.16, 32, 3.14)

    base.box(DARK, (0.0, -2.55, .42), (1.36, 1.48, .04), .01)
    for sx in (-.52, .52):
        base.box(LAMP, (sx, -2.62, .445), (.06, 1.24, .015), level=1)

    base.box(BONE, (0.0, .05, 1.02), (4.60, 4.10, 1.20), .14)
    base.box(DARK, (0.0, .05, .52), (4.72, 4.22, .24), .06, level=1)
    base.box(STEEL, (0.0, .05, 1.64), (4.30, 3.80, .08), .06, level=1)
    for sx in (-2.28, -1.10, 1.10, 2.28):
        base.box(TEAM, (sx, -2.06, 1.06), (.34, .22, 1.18), .04, level=1)
        base.box(TEAM, (sx,  2.14, 1.06), (.34, .22, 1.18), .04, level=1)
    for sy in (-1.20, .05, 1.25):
        base.box(TEAM, (-2.34, sy, 1.06), (.22, .34, 1.18), .04, level=1)
        base.box(TEAM, ( 2.34, sy, 1.06), (.22, .34, 1.18), .04, level=1)

    base.box(BONE, (0.0, -2.08, 1.16), (1.76, .42, 1.38), .08)
    base.box(TEAM, (0.0, -2.14, 1.78), (1.82, .44, .20), .05)
    base.box(DARK, (0.0, -2.22, 1.00), (1.26, .24, 1.12), .04)
    base.box(LAMP, (0.0, -2.28, .96), (.98, .12, .94), .02)
    base.box(LAMP, (0.0, -2.30, 1.56), (.84, .05, .07), level=1)

    for s in (-1, 1):
        base.box(DARK, (s * 1.56, -2.12, .86), (.82, .16, .82), .03, level=1)
        base.box(STEEL, (s * 1.56, -2.18, .86), (.64, .06, .68), .02, level=0)
    if lod <= 1:
        base.box(BONE, (-1.92, -2.36, .58), (.34, .56, .24), .04, level=1)
        base.box(TEAM, (-1.92, -2.42, .68), (.26, .24, .12), .02, level=0)
        base.box(BONE, (1.88, -2.32, .56), (.56, .46, .14), .04, level=1)
        base.box(TEAM, (1.88, -2.34, .64), (.18, .36, .10), .02, level=0)

    for sx in (-1, 1):
        for sy in (-1, 1):
            wx, wy = sx * 2.28, sy * 2.02
            base.box(BONE, (wx, wy, 1.38), (.68, .68, 1.88), .08)
            base.box(TEAM, (wx, wy, 1.98), (.72, .72, .18), .04, level=1)
            base.box(LAMP, (wx, wy, 2.12), (.64, .64, .14), .03)
            base.box(BONE, (wx, wy, 2.28), (.74, .74, .16), .05)
            base.rod(STEEL, (wx, wy, 2.34), (wx, wy, 2.74), .024, 6, .012, level=1)

    m.part('SpawnPoint', base, (0.0, -2.36, .44))
    m.part('DeployExit', base, (0.0, -3.75, .05))


# ---------------------------------------------------------------------------
# 2. Pure Mechanical Nemean Lion Head, Articulated Jaw & Radiating Mane Halo
# ---------------------------------------------------------------------------

def build_nemean_lion_commander_head(m, bridge):
    """Build pure sculpted Mechanical Nemean Lion Head with roaring plasma maw & radiating mane.
    ZERO humanoid head/face inside the jaws — pure feline predator crest + glowing throat cannon!
    """
    cy = .16
    crown = m.part('NemeanLionCrown', bridge, (0.0, cy, 5.14))

    # 1. Heavy Armored Fortress Neck Base Pedestal (no human neck/chin!)
    crown.rod(DARK, (0.0, cy, 5.10), (0.0, cy, 5.44), .60, 10, .50)
    crown.rod(TEAM, (0.0, cy, 5.26), (0.0, cy, 5.44), .56, 10, .48, level=1)
    crown.rod(SILVER, (0.0, cy, 5.42), (0.0, cy, 5.49), .50, 10, .46, level=1)
    slab(crown, BONE, (0.0, cy - .28, 5.34), (.70, .30, .26), chamfer=.06, taper=(.86, .90))
    slab(crown, TEAM, (0.0, cy - .41, 5.34), (.38, .08, .12), chamfer=.02, level=1)

    # 2. Dark Roaring Lion Throat Cavity & Blazing Cyan Seismic Plasma Cannon Core!
    # Replaces any humanoid face with a fierce mechanical beast throat core!
    slab(crown, INK, (0.0, cy - .24, 5.76), (.56, .62, .38), chamfer=.06)
    crown.rod(DARK, (0.0, cy - .08, 5.76), (0.0, cy - .50, 5.76), .20, 12, .18)
    crown.rod(STEEL, (0.0, cy - .28, 5.76), (0.0, cy - .52, 5.76), .16, 12, .14, level=1)
    orb(crown, LAMP, (0.0, cy - .46, 5.76), .14, 12)
    orb(crown, ACCENT, (0.0, cy - .50, 5.76), .18, 12, level=1)

    # 3. ARTICULATED LOWER LION JAW ('LionLowerJaw' — opens wide +30° rx in 'fire_heracles'!)
    jaw = m.part('LionLowerJaw', crown, (0.0, cy - .14, 5.60))
    # Armored lower feline mandible & swept pointed lion chin plate
    slab(jaw, BONE, (0.0, cy - .44, 5.56), (.48, .58, .14), rot=(4, 0, 0),
         chamfer=.045, taper=(.72, .88))
    slab(jaw, DARK, (0.0, cy - .44, 5.62), (.38, .48, .07), rot=(4, 0, 0), chamfer=.02, level=1)
    # Sculpted lower feline chin beard / armored jaw keel
    slab(jaw, BONE, (0.0, cy - .64, 5.47), (.28, .26, .14), rot=(18, 0, 0),
         chamfer=.04, taper=(.56, .74))
    slab(jaw, TEAM, (0.0, cy - .46, 5.47), (.32, .36, .08), rot=(8, 0, 0), chamfer=.02, level=1)
    # Jaw hinge side armor struts connecting lower mandible cleanly into lion cheeks
    for s in (-1, 1):
        slab(jaw, STEEL, (s * .27, cy - .26, 5.62), (.10, .30, .14),
             rot=(12, 0, -s * 12), chamfer=.02, level=1)
    # 4 Sharp Upward-Pointing Lower Metallic Lion Fangs (2 fierce outer canines + 2 incisors)
    for sx_f, r_f, l_f, y_f in (
        (-.165, .046, .20, cy - .62),
        (-.060, .026, .10, cy - .68),
        ( .060, .026, .10, cy - .68),
        ( .165, .046, .20, cy - .62),
    ):
        jaw.rod(SILVER, (sx_f, y_f, 5.60), (sx_f * .96, y_f - .025, 5.60 + l_f),
                r_f, 8, .008, level=1 if abs(sx_f) < .12 else 2)

    # Subtle breathing jaw motion in idle; snaps wide open (+30°) during 'fire_heracles' roar!
    jaw.motion('idle_loop', 'rx', [(0.00, 6.0), (.50, 10.0), (1.00, 6.0)])
    jaw.motion('fire_heracles', 'rx', [
        (0.00, 6.0), (.18, 28.0), (.32, 32.0), (.78, 26.0), (1.00, 6.0),
    ])

    # 4. Fierce Angular Upper Nemean Lion Skull, Snout, Eyes, Ears & Upper Saber Fangs
    slab(crown, BONE, (0.0, cy - .02, 6.16), (.88, .96, .56), chamfer=.18, taper=(.86, .88))
    slab(crown, DARK, (0.0, cy - .30, 6.32), (.075, .38, .08), rot=(16, 0, 0), chamfer=.015, level=1)

    # Swept Sloped Nasal Bridge (brow -> feline snout tip)
    p_br0, p_br1 = Vector((0.0, cy - .22, 6.34)), Vector((0.0, cy - .84, 6.08))
    v_br = p_br1 - p_br0
    e_br3 = v_br.normalized()
    e_br1 = Vector((1.0, 0.0, 0.0))
    e_br2 = e_br3.cross(e_br1).normalized()
    oriented_prism(crown, BONE, (p_br0 + p_br1) * .5, e_br1, e_br2, e_br3,
                   [(-v_br.length * .52, .44, .28), (v_br.length * .52, .34, .20)],
                   chamfer_ratio=.20)
    # Inverted-triangle dark feline nose + metallic bridge highlight
    slab(crown, DARK, (0.0, cy - .86, 6.06), (.24, .14, .15),
         rot=(16, 0, 0), chamfer=.03, taper=(.38, .82))
    slab(crown, SILVER, (0.0, cy - .79, 6.14), (.15, .11, .065), rot=(22, 0, 0), chamfer=.015, level=1)

    for s in (-1, 1):
        # Aggressive V-furrowed brow ridge scowling down toward nose bridge
        hq_mane_tuft(
            crown,
            (s * .07, cy - .54, 6.26), (s * .29, cy - .42, 6.36), (s * .50, cy - .22, 6.44),
            w0=.18, t0=.12, w1=.20, t1=.12, w2=.07, t2=.04,
            flat_dir=(0.0, -1.0, .35), mat=BONE, level=2,
        )
        # Deeply recessed dark eye socket + slanted glowing cyan predator eye wedge
        slab(crown, DARK, (s * .25, cy - .49, 6.19), (.25, .24, .14),
             rot=(-10, s * 22, -s * 26), chamfer=.03)
        slab(crown, LAMP, (s * .245, cy - .60, 6.19), (.21, .085, .066),
             rot=(-10, s * 24, -s * 28), chamfer=.014)
        # Snarling flared upper cheek muzzle pads + whisker crease
        hq_mane_tuft(
            crown,
            (s * .12, cy - .82, 6.00), (s * .32, cy - .60, 6.01), (s * .50, cy - .26, 6.04),
            w0=.22, t0=.19, w1=.29, t1=.22, w2=.20, t2=.13,
            flat_dir=(0.0, 0.0, 1.0), mat=BONE, level=2,
        )
        slab(crown, DARK, (s * .29, cy - .66, 5.94), (.26, .11, .036),
             rot=(0, s * 10, -s * 34), level=1)
        # Angular armored cheekbones bridging face seamlessly into side mane ruff
        slab(crown, BONE, (s * .39, cy - .28, 5.98), (.32, .38, .28),
             rot=(8, -s * 18, -s * 24), chamfer=.07, taper=(.74, .82))
        # Swept-back fierce lion ears tucked cleanly into the radiating crown
        hq_mane_tuft(
            crown,
            (s * .38, cy - .02, 6.38), (s * .46, cy + .10, 6.56), (s * .52, cy + .22, 6.66),
            w0=.24, t0=.12, w1=.19, t1=.095, w2=.045, t2=.028,
            flat_dir=(0.0, 1.0, .25), mat=BONE, level=2,
        )
        slab(crown, DARK, (s * .41, cy - .04, 6.48), (.125, .08, .15),
             rot=(-20, -s * 22, -s * 18), chamfer=.02, level=1)

    # Roaring Upper Jaw Arch + 6 Metallic Upper Fangs (2 large curved outer saber canines!)
    slab(crown, BONE, (0.0, cy - .60, 5.90), (.58, .38, .15), chamfer=.05)
    for sx_f, r_f, l_f, y_f in (
        (-.225, .060, .28, cy - .67),
        (-.115, .035, .12, cy - .72),
        (-.038, .032, .11, cy - .73),
        ( .038, .032, .11, cy - .73),
        ( .115, .035, .12, cy - .72),
        ( .225, .060, .28, cy - .67),
    ):
        crown.rod(SILVER, (sx_f, y_f, 5.92), (sx_f * .96, y_f - .036, 5.92 - l_f),
                  r_f, 8, .010, level=1 if abs(sx_f) < .17 else 2)

    # 5. Swept Chin-Framing Side Mane Locks framing the lower jaw down to the bridge roof
    for s in (-1, 1):
        hq_mane_tuft(
            crown,
            (s * .44, cy - .26, 5.92), (s * .54, cy - .28, 5.52), (s * .42, cy - .22, 5.10),
            w0=.32, t0=.20, w1=.29, t1=.17, w2=.06, t2=.035,
            flat_dir=(0.0, -1.0, 0.0), mat=BONE, level=2,
        )
        hq_mane_tuft(
            crown,
            (s * .56, cy - .12, 5.92), (s * .70, cy - .06, 5.48), (s * .58, cy + .04, 5.08),
            w0=.35, t0=.20, w1=.31, t1=.17, w2=.06, t2=.035,
            flat_dir=(0.3 * s, -1.0, 0.0), mat=BONE, level=2,
        )

    # 6. RADIATING SUNBURST NEMEAN LION MANE HALO ('HQLionManeHalo')
    c_halo = Vector((0.0, cy + .24, 6.02))
    mane_halo = m.part('HQLionManeHalo', crown, tuple(c_halo))

    # Solid inner mane backing core & dark armored shadow ruff (ZERO gaps peeking through!)
    slab(mane_halo, BONE, (0.0, c_halo.y + .06, c_halo.z - .02), (1.36, .64, 1.04),
         chamfer=.28, taper=(.84, .88))
    slab(mane_halo, STEEL, (0.0, c_halo.y - .06, c_halo.z - .14), (1.12, .52, .78),
         chamfer=.18, level=1)

    # Spinning Radiant Cyan Seismic Halo Ring tucked cleanly behind the radiating mane crest!
    halo_ring = m.part('SeismicManeRing', mane_halo, (0.0, c_halo.y + .06, c_halo.z))
    hy_r = c_halo.y + .06
    n_hr = 16
    r_st, r_pl = .90, .97
    for k in range(n_hr):
        a0 = k * (2 * pi / n_hr)
        a1 = (k + 1) * (2 * pi / n_hr)
        halo_ring.rod(STEEL, (r_st * cos(a0), hy_r, c_halo.z + r_st * sin(a0)),
                      (r_st * cos(a1), hy_r, c_halo.z + r_st * sin(a1)), .042, 6, .042, level=1)
        halo_ring.rod(ACCENT, (r_pl * cos(a0), hy_r, c_halo.z + r_pl * sin(a0)),
                      (r_pl * cos(a1), hy_r, c_halo.z + r_pl * sin(a1)), .034, 6, .034, level=1)
        if k % 2 == 0:
            ra0, ra1 = r_pl, r_pl + .22
            halo_ring.rod(LAMP, (ra0 * cos(a0), hy_r, c_halo.z + ra0 * sin(a0)),
                          (ra1 * cos(a0), hy_r, c_halo.z + ra1 * sin(a0)), .030, 6, .009, level=0)

    halo_ring.motion('idle_loop', 'ry', [(k / 16, 360.0 * k / 16) for k in range(17)])
    halo_ring.motion('fire_heracles', 'ry', [(k / 16, 1440.0 * k / 16) for k in range(17)])

    # Layer A — 11 HUGE Dramatic Outer Radiating Sunburst Mane Blades (-105° .. +105°)
    for k in range(11):
        ang_deg = -105.0 + k * 21.0
        ar = ang_deg * pi / 180.0
        u_r = Vector((sin(ar), 0.0, cos(ar)))
        ca = max(0.0, cos(ar))
        p0 = c_halo + u_r * .44 + Vector((0.0, -.14, 0.0))
        p1 = c_halo + u_r * (.94 + .06 * ca) + Vector((0.0, .06, 0.0))
        p2 = c_halo + u_r * (1.30 + .10 * ca) + Vector((0.0, .32, 0.0))
        hq_mane_tuft(mane_halo, p0, p1, p2,
                     w0=.40, t0=.22, w1=.32, t1=.17, w2=.045, t2=.025,
                     flat_dir=(0.0, 1.0, 0.0), mat=BONE, level=2)

    # Layer B — 10 Staggered Inner Ruff Blades filling every gap between outer sunburst spikes
    for k in range(10):
        ang_deg = -94.5 + k * 21.0
        ar = ang_deg * pi / 180.0
        u_r = Vector((sin(ar), 0.0, cos(ar)))
        ca = max(0.0, cos(ar))
        p0 = c_halo + u_r * .40 + Vector((0.0, -.24, 0.0))
        p1 = c_halo + u_r * (.82 + .06 * ca) + Vector((0.0, -.06, 0.0))
        p2 = c_halo + u_r * (1.10 + .08 * ca) + Vector((0.0, .14, 0.0))
        hq_mane_tuft(mane_halo, p0, p1, p2,
                     w0=.38, t0=.20, w1=.28, t1=.15, w2=.042, t2=.024,
                     flat_dir=(0.0, 1.0, 0.0), mat=BONE, level=2)

    # Layer C — 4 Layered Swept Side Cheek Ruff Blades per side
    for s in (-1, 1):
        side_ruff = [
            ((s * .50, cy - .16, 6.18), (s * .86, cy + .06, 6.12), (s * 1.04, cy + .42, 5.96), .38, .22),
            ((s * .52, cy - .16, 5.94), (s * .88, cy + .08, 5.86), (s * 1.02, cy + .44, 5.68), .36, .21),
            ((s * .50, cy - .12, 5.70), (s * .82, cy + .12, 5.58), (s * .92, cy + .44, 5.38), .34, .19),
            ((s * .46, cy - .08, 5.48), (s * .72, cy + .16, 5.34), (s * .78, cy + .46, 5.14), .30, .18),
        ]
        for p0, p1, p2, wb, tb in side_ruff:
            hq_mane_tuft(mane_halo, p0, p1, p2, w0=wb, t0=tb, w1=wb * .84, t1=tb * .82,
                         w2=.045, t2=.026, flat_dir=(.35 * s, -.92, .12), mat=BONE, level=2)

    # Layer D — Dense 3-Tier Flowing Back Mane Cape across rear bridge roof
    back_specs = [
        ( 0.00, cy + .40, 6.28,  0.00, cy + .78, 5.98,  0.00, cy + .88, 5.44, .58, .24),
        (-.44,  cy + .36, 6.22, -.74,  cy + .74, 5.90, -.80,  cy + .84, 5.36, .52, .22),
        ( .44,  cy + .36, 6.22,  .74,  cy + .74, 5.90,  .80,  cy + .84, 5.36, .52, .22),
        ( 0.00, cy + .46, 5.88,  0.00, cy + .82, 5.52,  0.00, cy + .86, 5.06, .60, .24),
        (-.46,  cy + .42, 5.84, -.72,  cy + .76, 5.48, -.68,  cy + .78, 5.06, .52, .22),
        ( .46,  cy + .42, 5.84,  .72,  cy + .76, 5.48,  .68,  cy + .78, 5.06, .52, .22),
        (-.24,  cy + .52, 5.50, -.32,  cy + .78, 5.24, -.26,  cy + .82, 5.02, .44, .20),
        ( .24,  cy + .52, 5.50,  .32,  cy + .78, 5.24,  .26,  cy + .82, 5.02, .44, .20),
        ( 0.00, cy + .54, 5.48,  0.00, cy + .84, 5.20,  0.00, cy + .88, 4.98, .50, .22),
    ]
    for (x0, y0, z0, x1, y1, z1, x2, y2, z2, wb, tb) in back_specs:
        hq_mane_tuft(mane_halo, (x0, y0, z0), (x1, y1, z1), (x2, y2, z2),
                     w0=wb, t0=tb, w1=wb * .82, t1=tb * .80, w2=.05, t2=.03,
                     flat_dir=(0.0, 1.0, 0.0), mat=BONE, level=1 if abs(x0) > .35 else 2)

    # Idle breathing & heroic 'fire_heracles' roaring animation!
    waves(crown, 'idle_loop', 'z', .028)
    waves(mane_halo, 'idle_loop', 'rx', 2.0)
    crown.motion('fire_heracles', 'z', [
        (0.00, 0.0), (.18, .34), (.32, .38), (.78, .36), (1.00, 0.0),
    ])
    crown.motion('fire_heracles', 'rx', [
        (0.00, 0.0), (.18, -12.0), (.32, -14.0), (.78, -12.0), (1.00, 0.0),
    ])
    mane_halo.motion('fire_heracles', 'rx', [
        (0.00, 0.0), (.18, 12.0), (.32, 16.0), (.78, 12.0), (1.00, 0.0),
    ])

    for c in ('deploy', 'deploy_heracles'):
        crown.motion(c, 'z', [(0.00, -.52), (.26, -.48), (.82, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_heracles'):
        crown.motion(c, 'z', [(0.00, 0.0), (.16, -.03), (.74, -.52), (1.00, -.52)])

    # Exact Godot Commander Skill Origins: top crown beacon & roaring mouth plasma core!
    m.part('SeismicOrigin', crown, (0.0, cy + .12, 7.52))
    m.part('LionRoarOrigin', crown, (0.0, cy - .78, 5.74))


# ---------------------------------------------------------------------------
# 3. Telescoping Citadel, Seismic Discs, 6-Tube Pods & Radiating Lion Bridge
# ---------------------------------------------------------------------------

def build_hq_citadel_and_heracles_crown(m, base):
    """Build telescoping HQ citadel with Seismic Discs, 6-Tube Pods & Pure Lion Head."""
    # 1. Stationary Lower Citadel Pedestal (z = 1.62..2.84)
    slab(base, BONE, (0.0, .18, 2.22), (2.76, 2.44, 1.24), chamfer=.24, taper=(.92, .92))
    slab(base, TEAM, (0.0, .18, 2.78), (2.56, 2.26, .20), chamfer=.20, level=1)
    base.box(DARK, (0.0, -.98, 2.08), (.76, .20, .86), .04, level=1)
    base.box(SILVER, (0.0, -1.07, 2.08), (.16, .05, .74), level=0)

    # 2. Telescoping Mid Armored Citadel Tier ('MidCitadel')
    mid = m.part('MidCitadel', base, (0.0, .20, 2.84))
    slab(mid, DARK, (0.0, .20, 3.04), (2.26, 2.02, .42), chamfer=.20)
    slab(mid, BONE, (0.0, .20, 3.58), (2.68, 2.24, .88), chamfer=.24, taper=(.92, .92))
    mid.box(LAMP, (0.0, -.90, 3.74), (1.36, .08, .12), level=1)
    mid.rod(DARK, (0.0, -.84, 3.44), (0.0, -.98, 3.44), .34, 14, .30)
    mid.rod(TEAM, (0.0, -.90, 3.44), (0.0, -1.01, 3.44), .28, 14, .25, level=1)
    orb(mid, LAMP, (0.0, -1.00, 3.44), .21, 12)

    # Flanking Shoulder Pods + Twin Spinning Seismic Discs + Twin 6-Tube Bombardment Pods
    for s, tag, is_first in ((-1, 'L', True), (1, 'R', False)):
        mid.box(BONE, (s * 1.48, .22, 3.62), (.64, 1.04, .80), .08)
        mid.rod(DARK, (s * 1.78, .22, 3.62), (s * 1.90, .22, 3.62), .24, 12, .22, level=1)

        disc = m.part('HQSeismicDisc' + tag, mid, (s * 1.96, .22, 3.62))
        disc.rod(BONE, (s * 1.90, .22, 3.62), (s * 2.00, .22, 3.62), .68, 16, .66)
        disc.rod(ACCENT, (s * 1.94, .22, 3.62), (s * 2.03, .22, 3.62), .56, 16, .56)
        disc.rod(DARK, (s * 1.96, .22, 3.62), (s * 2.05, .22, 3.62), .34, 12, .34, level=1)
        orb(disc, LAMP, (s * 2.04, .22, 3.62), .18, 10)
        for k in range(4):
            ang = k * (pi / 2)
            disc.rod(STEEL, (s * 1.98, .22 + .32 * cos(ang), 3.62 + .32 * sin(ang)),
                     (s * 1.98, .22 + .84 * cos(ang), 3.62 + .84 * sin(ang)),
                     .058, 6, .044, level=1)
        disc.motion('idle_loop', 'rx', [(k / 16, s * 180.0 * k / 16) for k in range(17)])
        disc.motion('fire_heracles', 'rx', [(k / 16, s * 720.0 * k / 16) for k in range(17)])

        px_p, py_p, pz_p = s * 1.46, .20, 4.24
        mid.rod(DARK, (px_p, py_p, 4.00), (px_p, py_p, pz_p), .24, 10, .22)
        pod = m.part('SeismicPod' + tag, mid, (px_p, py_p, pz_p))
        slab(pod, BONE, (px_p, py_p, pz_p + .20), (.78, .86, .50), chamfer=.08)
        slab(pod, TEAM, (px_p, py_p + .04, pz_p + .42), (.68, .72, .10), chamfer=.03, level=1)
        pod.box(DARK, (px_p, py_p - .41, pz_p + .20), (.68, .06, .38), .02, level=1)
        for dx_t in (-.20, 0.0, .20):
            for dz_t in (-.09, .09):
                pod.rod(DARK, (px_p + dx_t, py_p - .38, pz_p + .20 + dz_t),
                        (px_p + dx_t, py_p - .48, pz_p + .20 + dz_t), .062, 8, .056, level=1)
                pod.rod(LAMP, (px_p + dx_t, py_p - .45, pz_p + .20 + dz_t),
                        (px_p + dx_t, py_p - .50, pz_p + .20 + dz_t), .038, 6, .030, level=0)

        m.part('SeismicPodMuzzle' + tag, pod, (px_p, py_p - .54, pz_p + .20))

        pod.motion('fire_heracles', 'rx', [(0.00, 0.0), (.12, -46.0), (.86, -46.0), (1.00, 0.0)])
        pod.motion('fire_air', 'rx', [(0.00, 0.0), (.16, -34.0), (.78, -34.0), (1.00, 0.0)])
        if is_first:
            vp_y = [(0.00, 0.0), (.18, 0.0), (.24, .18), (.36, .02), (.50, 0.0), (.56, .18), (.68, .02), (1.00, 0.0)]
        else:
            vp_y = [(0.00, 0.0), (.32, 0.0), (.38, .18), (.50, .02), (.64, 0.0), (.70, .18), (.82, .02), (1.00, 0.0)]
        pod.motion('fire_heracles', 'y', vp_y)
        for c in ('deploy', 'deploy_heracles'):
            pod.motion(c, 'z', [(0.00, -.26), (.22, -.24), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_heracles'):
            pod.motion(c, 'z', [(0.00, 0.0), (.20, -.02), (.78, -.26), (1.00, -.26)])

    for c in ('deploy', 'deploy_heracles'):
        mid.motion(c, 'z', [(0.00, -.44), (.16, -.40), (.74, .04), (1.00, 0.0)])
    for c in ('fold', 'fold_heracles'):
        mid.motion(c, 'z', [(0.00, 0.0), (.24, -.04), (.82, -.44), (1.00, -.44)])

    # 3. Telescoping Panoramic Nemean Fortress Command Bridge ('CommandBridge')
    bridge = m.part('CommandBridge', mid, (0.0, .22, 4.00))
    slab(bridge, DARK, (0.0, .22, 4.18), (1.78, 1.56, .34), chamfer=.20)
    slab(bridge, BONE, (0.0, .22, 4.42), (1.98, 1.72, .22), chamfer=.26, taper=(1.06, 1.06))
    slab(bridge, INK, (0.0, .22, 4.66), (1.94, 1.68, .28), chamfer=.26)
    slab(bridge, LAMP, (0.0, .22, 4.66), (1.98, 1.72, .21), chamfer=.26)
    slab(bridge, BONE, (0.0, -.68, 4.66), (.24, .18, .32), rot=(12, 0, 0), chamfer=.04)
    for sx_m in (-.54, .54):
        bridge.box(DARK, (sx_m, -.64, 4.66), (.09, .08, .30), level=1)
        bridge.box(DARK, (sx_m, 1.08, 4.66), (.09, .08, .30), level=1)

    slab(bridge, TEAM, (0.0, .22, 4.86), (2.10, 1.82, .18), chamfer=.28, taper=(.94, .94))
    slab(bridge, BONE, (0.0, .22, 5.00), (1.88, 1.60, .16), chamfer=.24, taper=(.88, .88))
    slab(bridge, SILVER, (0.0, .22, 5.10), (1.46, 1.22, .08), chamfer=.16, level=1)

    for s, label, spin_dir in ((-1, 'L', 1), (1, 'R', -1)):
        rx, ry, rz = s * .84, -.22, 5.12
        bridge.rod(DARK, (rx, ry, rz - .02), (rx, ry, rz + .14), .11, 10, .09)
        dish = m.part('RadarDish' + label, bridge, (rx, ry, rz + .12))
        dish.rod(STEEL, (rx, ry, rz + .10), (rx, ry, rz + .30), .040, 8, .032)
        dish.rod(DARK, (rx, ry + .05, rz + .35), (rx, ry - .02, rz + .42), .065, 12, .25)
        dish.rod(BONE, (rx, ry - .02, rz + .42), (rx, ry - .13, rz + .50), .27, 12, .24)
        orb(dish, LAMP, (rx, ry - .23, rz + .58), .032, 8, level=0)
        for clip, turns in (('idle_loop', 1), ('fire_ground', 1), ('fire_air', 2),
                            ('fire_heracles', 3), ('deploy', 1), ('deploy_heracles', 1),
                            ('fold', 1), ('fold_heracles', 1)):
            dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    for c in ('deploy', 'deploy_heracles'):
        bridge.motion(c, 'z', [(0.00, -.46), (.22, -.44), (.78, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_heracles'):
        bridge.motion(c, 'z', [(0.00, 0.0), (.18, -.03), (.76, -.46), (1.00, -.46)])

    # 4. Pure Fierce Radiating Nemean Lion Commander Head atop the Command Bridge!
    build_nemean_lion_commander_head(m, bridge)

    build_antenna(m, bridge, (-.64, .78, 5.14), height=1.54, label='0', beacon=True, sway_deg=2.8)
    build_antenna(m, bridge, ( .64, .78, 5.14), height=1.08, label='1', beacon=False, sway_deg=2.4)


# ---------------------------------------------------------------------------
# 4. Defense Batteries: 2 Lower Dual-Barrel Ground Turrets + 2 Retracting Quad AA
# ---------------------------------------------------------------------------

def build_hq_defense_turrets(m, base):
    """Build 2 front dual-barrel ground turrets & 2 mid quad-barrel AA batteries."""
    burst_a = [(0, 0), (.10, .14), (.28, .02), (.55, 0), (.65, .14), (.82, .02), (1, 0)]
    burst_b = [(0, 0), (.26, 0), (.36, .14), (.52, .02), (.74, 0), (.84, .14), (.96, .02), (1, 0)]

    for s, label, keys in ((-1, 'L', burst_a), (1, 'R', burst_b)):
        tx, ty, tz = s * 1.48, -1.62, 1.66
        base.rod(DARK, (tx, ty, tz - .06), (tx, ty, tz + .10), .36, 12, .32)
        tur = m.part('TurretF' + label, base, (tx, ty, tz + .08))
        slab(tur, BONE, (tx, ty + .04, tz + .26), (.56, .62, .34), chamfer=.10, taper=(.84, .88))
        tur.box(TEAM, (tx, ty + .08, tz + .44), (.38, .36, .07), .02, level=1)
        waves(tur, 'idle_loop', 'rz', s * 20.0)
        for c in ('deploy', 'deploy_heracles'):
            tur.motion(c, 'rz', [(0.00, -s * 24.0), (.75, 0.0), (1.00, 0.0)])
        for c in ('fold', 'fold_heracles'):
            tur.motion(c, 'rz', [(0.00, 0.0), (.75, -s * 24.0), (1.00, -s * 24.0)])

        slide = m.part('GroundSlide' + label, tur, (tx, ty - .24, tz + .28))
        for dx_b in (-.10, .10):
            slide.rod(DARK, (tx + dx_b, ty - .20, tz + .28),
                      (tx + dx_b, ty - .82, tz + .28), .048, 8, .042)
            slide.rod(LAMP, (tx + dx_b, ty - .80, tz + .28),
                      (tx + dx_b, ty - .84, tz + .28), .026, 6, .020, level=0)
        slide.motion('fire_ground', 'y', keys)
        m.part('GroundMuzzle' + label, slide, (tx, ty - .88, tz + .28))

    for s, label, keys in ((-1, 'L', burst_b), (1, 'R', burst_a)):
        tx, ty, tz = s * 1.86, -.18, 1.98
        base.box(BONE, (tx, ty, tz - .16), (.98, .98, .44), .08)
        base.rod(DARK, (tx, ty, tz + .04), (tx, ty, tz + .22), .44, 12, .40)

        tur = m.part('MidTurret' + label, base, (tx, ty, tz + .20))
        slab(tur, BONE, (tx, ty + .08, tz + .46), (.84, .88, .54), chamfer=.12, taper=(.88, .88))
        tur.box(TEAM, (tx, ty + .12, tz + .72), (.60, .54, .10), .03, level=1)
        waves(tur, 'idle_loop', 'rz', -s * 16.0)
        for c in ('deploy', 'deploy_heracles'):
            tur.motion(c, 'z', [(0.00, -.24), (.20, -.22), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_heracles'):
            tur.motion(c, 'z', [(0.00, 0.0), (.20, -.02), (.78, -.24), (1.00, -.24)])

        pitch = m.part('MidPitch' + label, tur, (tx, ty - .22, tz + .48))
        pitch.motion('fire_air', 'rx', [(0, 0), (.14, -38), (.82, -38), (1, 0)])

        slide = m.part('MidSlide' + label, pitch, (tx, ty - .28, tz + .48))
        for dx_b in (-.16, .16):
            for dz_b in (-.11, .11):
                slide.rod(DARK, (tx + dx_b, ty - .22, tz + .48 + dz_b),
                          (tx + dx_b, ty - 1.04, tz + .48 + dz_b), .058, 8, .052)
                slide.rod(STEEL, (tx + dx_b, ty - .88, tz + .48 + dz_b),
                          (tx + dx_b, ty - 1.08, tz + .48 + dz_b), .068, 8, .062, level=1)
                slide.rod(LAMP, (tx + dx_b, ty - 1.06, tz + .48 + dz_b),
                          (tx + dx_b, ty - 1.10, tz + .48 + dz_b), .030, 6, .024, level=0)
        slide.motion('fire_air', 'y', keys)
        slide.motion('fire_ground', 'y', keys)
        m.part('AirMuzzle' + label, slide, (tx, ty - 1.14, tz + .48))

    m.part('GroundMuzzle', base, (0.0, -2.50, 1.94))
    m.part('AirMuzzle', base, (0.0, -1.32, 2.46))


# ---------------------------------------------------------------------------
# Main Heracles Command HQ Assembly
# ---------------------------------------------------------------------------

def build_hq_heracles(lod):
    m = Model('HeraclesCommandHQ', 78, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_hq_base_and_walls(m, base, lod)
    build_hq_citadel_and_heracles_crown(m, base)
    build_hq_defense_turrets(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='hq_heracles',
        build_fn=build_hq_heracles,
        theme=HERACLES_THEME,
        accent_cfg=HERACLES_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.8,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )