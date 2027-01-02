"""Standalone Command Headquarters: Tổng Hành Dinh Robin Hood — Sherwood Tri-Wing Watchtower HQ.
Bespoke 3-Wing Y-Shaped Ranger Outpost Silhouette (ZERO generic square box / NO literal head!):
  - Instantly recognizable from RTS top-down view as Robin Hood's Sherwood Sniper Bastion:
      * Circular illuminated plinth etched with a Glowing Cyan Sniper Target-Reticle Floor Seal!
      * Bold 3-Wing Y-Shaped Ranger Fortress footprint: Grand Front Gatehouse Bastion (-Y)
        + Two Tall Swept Rear-Flank Forest Watchtowers (±126°) connected by recessed arched
        scout galleries & open triangular courtyard decks!
  - Central Telescoping Cylindrical Ranger Watchtower ('MidCitadel' -> 'CommandBridge' ->
    'SherwoodBowCrown'):
      * Asymmetric Mid-Citadel Flanks matching Robin Hood HQ concept art:
          - Left flank (-X): Elevated 6-Tube Smoke-Jamming Ambush Pod ('AmbushPodL').
          - Right flank (+X): Elevated 5-Arrow Glowing Cyan Plasma Quiver Launcher ('HQQuiverRack').
      * 360° Scout Watchtower Deck ('CommandBridge') crowned by a Pure Sherwood Ranger Emblem:
        Monumental Skyward Compound Rail-Bow & Nocked Piercing Rail-Arrow ('SherwoodBowSpire'
        -> 'OutlawAmbushOrigin') flanked by Twin Swept Royal-Blue Ranger Feather Arches!
  - Exact Commander Skill Clip: 'fire_robin_hood' (matches JSON "hq_anim_clip":
    "fire_robin_hood") — elevates & draws the giant rooftop Rail-Bow string releasing its
    giant rail-arrow while pitching AmbushPodL & HQQuiverRack skyward for Outlaw Ambush!
  - Full Telescoping Transform Clips: 'deploy' / 'deploy_robin_hood' & 'fold' / 'fold_robin_hood'.
Uses shared modules from unit_core.py + Bow/Arrow builders from titan_robin_hood.py.
Local -Y is forward, +Z is up. Blender 5, metres.
"""
from pathlib import Path
from math import cos, sin, atan2, sqrt, pi, radians, degrees
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *
from titan_robin_hood import (
    ROBIN_THEME, ROBIN_PLASMA,
    build_plasma_rail_arrow,
)

REF_IMAGE = 'Gemini_Generated_Image_f5c1d7550d43a22d (9).png'

# Exact clip name matching JSON commander_skill.hq_anim_clip = "fire_robin_hood"
EXTRA_CLIPS = {
    'fire_robin_hood': (236, 48),
    'deploy_robin_hood': (292, 36),
    'fold_robin_hood': (336, 36),
}


# ---------------------------------------------------------------------------
# 1. Sniper-Reticle Floor Plinth & 3-Wing Y-Shaped Sherwood Watchtower Perimeter
# ---------------------------------------------------------------------------

def build_sherwood_triwing_perimeter(m, base, lod):
    """Build Sniper-Reticle plinth & bespoke 3-Wing Y-Shaped Sherwood Ranger Outpost walls."""
    # 1. Illuminated Circular Plinth (r = 3.46m standard footprint)
    base.rod(DARK,  (0.0, 0.0, .00), (0.0, 0.0, .34), 3.46, 32, 3.40)
    base.rod(LAMP,  (0.0, 0.0, .14), (0.0, 0.0, .24), 3.47, 32, 3.45)
    base.rod(STEEL, (0.0, 0.0, .32), (0.0, 0.0, .42), 3.22, 32, 3.20)

    # Signature Glowing Cyan Concentric Sniper Target-Reticle Etched on Courtyard Deck!
    base.rod(DARK, (0.0, 0.0, .40), (0.0, 0.0, .45), 2.76, 24, 2.76)
    for r_ret in (1.76, 2.66):
        for k in range(24):
            a0, a1 = k * (2.0 * pi / 24.0), (k + 1) * (2.0 * pi / 24.0)
            base.rod(LAMP, (r_ret * cos(a0), r_ret * sin(a0), .455),
                     (r_ret * cos(a1), r_ret * sin(a1), .455), .024, 5, .024, level=1)
    for ang in (0.0, pi / 2.0, pi, 3.0 * pi / 2.0):
        base.rod(LAMP, (1.50 * cos(ang), 1.50 * sin(ang), .456),
                 (2.84 * cos(ang), 2.84 * sin(ang), .456), .028, 5, .028, level=1)

    # Front Spawn Runway Exit (-Y)
    base.box(DARK, (0.0, -2.62, .42), (1.38, 1.48, .04), .01)
    for sx in (-.52, .52):
        base.box(LAMP, (sx, -2.68, .445), (.06, 1.24, .015), level=1)

    # 2. THREE-WING Y-SHAPED SHERWOOD RANGER OUTPOST FOOTPRINT!
    # Rear-Left (-126°) & Rear-Right (+126°) Tall Ranger Forest Watchtowers + Swept Wing Bastions!
    R_tw = 2.48
    for s in (-1, 1):
        ar = radians(s * 126.0)
        tx, ty = R_tw * sin(ar), -R_tw * cos(ar)
        # Tall Hexagonal Sherwood Scout Watchtower with pointed Ranger canopy roof!
        base.rod(DARK,   (tx, ty, .40),  (tx, ty, .72),  .68, 6, .62)
        base.rod(BONE,   (tx, ty, .66),  (tx, ty, 2.26), .60, 6, .52)
        base.rod(INK,    (tx, ty, 2.18), (tx, ty, 2.52), .54, 6, .54)
        base.rod(LAMP,   (tx, ty, 2.24), (tx, ty, 2.46), .56, 6, .56)
        base.rod(TEAM,   (tx, ty, 2.50), (tx, ty, 2.94), .68, 6, .10)  # Pointed woodland tower cap!
        base.rod(SILVER, (tx, ty, 2.90), (tx, ty, 3.24), .036, 6, .010, level=1)

        # Swept Angled Curtain Wing linking Central Keep -> Rear Watchtower!
        mx, my = tx * .54, ty * .54
        w_len = Vector((tx, ty, 0)).length * .68
        wyaw = s * 126.0 + 90.0
        slab(base, BONE,   (mx, my, .96),  (w_len, .62, 1.12), rot=(0, 0, wyaw), chamfer=.06)
        slab(base, TEAM,   (mx, my, 1.58), (w_len * .96, .66, .18), rot=(0, 0, wyaw), chamfer=.04)
        slab(base, SILVER, (mx, my, 1.48), (w_len * .98, .68, .05), rot=(0, 0, wyaw), level=1)

        # Diagonal Forward Flanking Archery Parapet Wall bridging Watchtower -> Front Gatehouse!
        fx, fy = s * 1.42, -1.86
        p_mid = (Vector((tx, ty, 0)) + Vector((fx, fy, 0))) * .5
        v_fw = Vector((fx - tx, fy - ty, 0))
        fw_yaw = degrees(atan2(v_fw.y, v_fw.x))
        slab(base, BONE,   (p_mid.x, p_mid.y, .90),  (v_fw.length, .44, .98), rot=(0, 0, fw_yaw), chamfer=.05)
        slab(base, TEAM,   (p_mid.x, p_mid.y, 1.44), (v_fw.length * .96, .48, .16), rot=(0, 0, fw_yaw), chamfer=.03)
        slab(base, LAMP,   (p_mid.x, p_mid.y, 1.06), (v_fw.length * .54, .47, .075), rot=(0, 0, fw_yaw), level=1)

    # Rear Connecting Ranger Rampart bridging Left Watchtower <-> Right Watchtower!
    slab(base, BONE,   (0.0, 1.66, .96),  (3.60, .48, 1.08), chamfer=.06)
    slab(base, TEAM,   (0.0, 1.66, 1.56), (3.48, .52, .16), chamfer=.04)
    slab(base, SILVER, (0.0, 1.66, 1.46), (3.54, .54, .048), level=1)

    # 3. GRAND FRONT POINTED-GABLE SHERWOOD GATEHOUSE (-Y)!
    slab(base, BONE,   (0.0, -2.14, 1.24), (2.78, .72, 1.64), chamfer=.10)
    slab(base, TEAM,   (0.0, -2.16, 2.12), (2.56, .68, .28), chamfer=.06, taper=(.84, .88))
    slab(base, SILVER, (0.0, -2.52, 1.98), (.52, .14, .28), chamfer=.03, level=1)
    base.box(DARK, (0.0, -2.24, 1.02), (1.36, .52, 1.20), .04)
    base.box(LAMP, (0.0, -2.42, .98),  (1.06, .16, 1.02), .02)

    m.part('SpawnPoint', base, (0.0, -2.44, .44))
    m.part('DeployExit', base, (0.0, -3.75, .05))


# ---------------------------------------------------------------------------
# 2. Cylindrical Ranger Keep, Asymmetric Pod/Quiver & Pure Sherwood Bow Crown
# ---------------------------------------------------------------------------

def build_sherwood_keep_and_bow_crown(m, base):
    """Build Ranger Keep with Ambush Pod, Quiver Rack & Giant Animated Rooftop Rail-Bow."""
    # 1. Stationary Lower 12-Sided Ranger Keep Base (z = 0.45..2.54m)
    base.rod(DARK,   (0.0, .06, .45),  (0.0, .06, 1.56), 1.64, 12, 1.52)
    base.rod(BONE,   (0.0, .06, .58),  (0.0, .06, 2.34), 1.56, 12, 1.38)
    base.rod(TEAM,   (0.0, .06, 2.28), (0.0, .06, 2.52), 1.44, 12, 1.40)
    base.rod(SILVER, (0.0, .06, 2.48), (0.0, .06, 2.58), 1.46, 12, 1.42, level=1)

    # 2. Telescoping Mid Watchtower Tier ('MidCitadel') + ASYMMETRIC AMBUSH POD & QUIVER RACK!
    mid = m.part('MidCitadel', base, (0.0, .06, 2.54))
    mid.rod(DARK,   (0.0, .06, 2.52), (0.0, .06, 2.96), 1.24, 12, 1.22)
    mid.rod(BONE,   (0.0, .06, 2.90), (0.0, .06, 3.88), 1.40, 12, 1.30)
    mid.rod(TEAM,   (0.0, .06, 3.72), (0.0, .06, 3.96), 1.36, 12, 1.32)
    mid.rod(SILVER, (0.0, .06, 3.92), (0.0, .06, 4.02), 1.38, 12, 1.34, level=1)
    mid.rod(DARK,   (0.0, -1.24, 3.40), (0.0, -1.42, 3.40), .34, 16, .30)
    mid.rod(SILVER, (0.0, -1.30, 3.40), (0.0, -1.45, 3.40), .28, 16, .25, level=1)
    orb(mid, LAMP,  (0.0, -1.44, 3.40), .21, 12)

    # LEFT FLANK (-X): Elevated 6-Tube Smoke-Jamming Ambush Pod ('AmbushPodL', Exact HQ Art!)
    mid.box(BONE, (-1.44, .06, 3.56), (.58, .94, .76), .08)
    px_l, py_l, pz_l = -1.66, .06, 4.02
    mid.rod(DARK, (-1.48, py_l, 3.88), (px_l, py_l, pz_l), .20, 10, .18)
    pod_l = m.part('AmbushPodL', mid, (px_l, py_l, pz_l))
    slab(pod_l, BONE,   (px_l, py_l, pz_l + .18), (.76, .88, .50), chamfer=.08)
    slab(pod_l, TEAM,   (px_l, py_l + .04, pz_l + .40), (.66, .74, .10), chamfer=.03, level=1)
    pod_l.box(DARK, (px_l, py_l - .42, pz_l + .18), (.66, .06, .36), .02, level=1)
    for dx_t in (-.19, 0.0, .19):
        for dz_t in (-.085, .085):
            pod_l.rod(DARK, (px_l + dx_t, py_l - .38, pz_l + .18 + dz_t),
                      (px_l + dx_t, py_l - .49, pz_l + .18 + dz_t), .060, 8, .054, level=1)
            pod_l.rod(LAMP, (px_l + dx_t, py_l - .46, pz_l + .18 + dz_t),
                      (px_l + dx_t, py_l - .51, pz_l + .18 + dz_t), .036, 6, .028, level=0)
    m.part('AmbushPodMuzzle', pod_l, (px_l, py_l - .56, pz_l + .18))
    pod_l.motion('fire_robin_hood', 'rx', [(0.00, 0.0), (.14, -46.0), (.84, -46.0), (1.00, 0.0)])
    pod_l.motion('fire_robin_hood', 'y',  [(0.00, 0.0), (.20, 0.0), (.26, .18), (.38, .02),
                                           (.52, 0.0), (.58, .18), (.70, .02), (1.00, 0.0)])

    # RIGHT FLANK (+X): Angled 5-Arrow Glowing Cyan Plasma Quiver Rack ('HQQuiverRack', HQ Art!)
    mid.box(BONE, (1.44, .06, 3.56), (.58, .94, .76), .08)
    qr = m.part('HQQuiverRack', mid, (1.58, .06, 3.86))
    p_q0 = Vector((1.50, .06, 3.74))
    p_q1 = Vector((2.06, .06, 4.38))
    vq = p_q1 - p_q0
    eq3 = vq.normalized()
    eq1 = Vector((0.0, 1.0, 0.0))
    eq2 = eq3.cross(eq1).normalized()
    oriented_prism(qr, BONE, (p_q0 + p_q1) * .5, eq1, eq2, eq3,
                   [(-vq.length * .50, .48, .44), (vq.length * .50, .54, .50)], chamfer_ratio=.16)
    for da, db in ((0.0, 0.0), (.14, .12), (-.14, .12), (.14, -.12), (-.14, -.12)):
        pa0 = p_q1 + eq1 * da + eq2 * db - eq3 * .08
        build_plasma_rail_arrow(qr, pa0, dir_fwd=eq3, length=1.18, sc=.86)
    qr.motion('fire_robin_hood', 'ry', [(0.00, 0.0), (.16, -24.0), (.84, -24.0), (1.00, 0.0)])
    qr.motion('fire_robin_hood', 'z',  [(0.00, 0.0), (.16, .24), (.84, .28), (1.00, 0.0)])

    for c in ('deploy', 'deploy_robin_hood'):
        mid.motion(c, 'z', [(0.00, -.44), (.16, -.40), (.74, .04), (1.00, 0.0)])
    for c in ('fold', 'fold_robin_hood'):
        mid.motion(c, 'z', [(0.00, 0.0), (.24, -.04), (.82, -.44), (1.00, -.44)])

    # 3. 360° Panoramic Sherwood Scout Watchtower Deck ('CommandBridge')
    bridge = m.part('CommandBridge', mid, (0.0, .06, 3.98))
    bridge.rod(DARK,   (0.0, .06, 3.96), (0.0, .06, 4.24), 1.08, 16, 1.06)
    bridge.rod(BONE,   (0.0, .06, 4.20), (0.0, .06, 4.44), 1.28, 16, 1.32)
    bridge.rod(INK,    (0.0, .06, 4.42), (0.0, .06, 4.84), 1.20, 16, 1.20)
    bridge.rod(LAMP,   (0.0, .06, 4.48), (0.0, .06, 4.78), 1.23, 16, 1.23)
    for k in range(6):
        ang = k * (2.0 * pi / 6.0)
        px, py = 1.24 * sin(ang), .06 - 1.24 * cos(ang)
        bridge.rod(BONE, (px, py, 4.40), (px, py, 4.90), .075, 6, .070)

    bridge.rod(TEAM,   (0.0, .06, 4.86), (0.0, .06, 5.06), 1.36, 16, 1.26)
    bridge.rod(BONE,   (0.0, .06, 5.02), (0.0, .06, 5.18), 1.18, 16, 1.06)
    bridge.rod(SILVER, (0.0, .06, 5.16), (0.0, .06, 5.24), .94,  16, .90, level=1)

    for s, label, spin_dir in ((-1, 'L', 1), (1, 'R', -1)):
        rx, ry, rz = s * .84, -.34, 5.18
        bridge.rod(DARK, (rx, ry, rz - .02), (rx, ry, rz + .14), .11, 10, .09)
        dish = m.part('RadarDish' + label, bridge, (rx, ry, rz + .12))
        dish.rod(STEEL, (rx, ry, rz + .10), (rx, ry, rz + .30), .040, 8, .032)
        dish.rod(DARK,  (rx, ry + .05, rz + .35), (rx, ry - .02, rz + .42), .065, 12, .25)
        dish.rod(BONE,  (rx, ry - .02, rz + .42), (rx, ry - .13, rz + .50), .27, 12, .24)
        orb(dish, LAMP, (rx, ry - .23, rz + .58), .032, 8, level=0)
        for clip, turns in (('idle_loop', 1), ('fire_ground', 1), ('fire_air', 2),
                            ('fire_robin_hood', 3), ('deploy', 1), ('deploy_robin_hood', 1),
                            ('fold', 1), ('fold_robin_hood', 1)):
            dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    for c in ('deploy', 'deploy_robin_hood'):
        bridge.motion(c, 'z', [(0.00, -.46), (.22, -.44), (.78, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_robin_hood'):
        bridge.motion(c, 'z', [(0.00, 0.0), (.18, -.03), (.76, -.46), (1.00, -.46)])

    # 4. PURE SHERWOOD SKY-BOW & FEATHER ARCH EMBLEM CROWN ('SherwoodBowCrown' — ZERO head!)
    # Monumental Skyward Compound Rail-Bow Monument aimed vertically (+Z) with Twin Blue Feathers!
    cy_c = .06
    crown = m.part('SherwoodBowCrown', bridge, (0.0, cy_c, 5.22))

    crown.rod(DARK,   (0.0, cy_c, 5.20), (0.0, cy_c, 5.64), .60, 12, .50)
    crown.rod(SILVER, (0.0, cy_c, 5.42), (0.0, cy_c, 5.64), .54, 12, .48, level=1)
    crown.rod(LAMP,   (0.0, cy_c, 5.58), (0.0, cy_c, 5.68), .38, 12, .34)

    # Twin Swept Royal-Blue Sherwood Feather Arches framing the Sky-Bow pedestal!
    for s in (-1, 1):
        f0 = Vector((s * .34, cy_c + .12, 5.56))
        f1 = Vector((s * .76, cy_c + .22, 6.08))
        f2 = Vector((s * .96, cy_c + .32, 6.66))
        for fa, fb, wa, wb in ((f0, f1, .16, .22), (f1, f2, .22, .03)):
            vf = fb - fa
            lf = vf.length
            ef3 = vf.normalized()
            ef1 = Vector((0.0, 1.0, 0.0))
            ef2 = ef3.cross(ef1).normalized()
            oriented_prism(crown, TEAM, (fa + fb) * .5, ef1, ef2, ef3,
                           [(-lf * .50 - .01, .055, wa), (lf * .50 + .01, .025, wb)], chamfer_ratio=.18)
        crown.rod(SILVER, tuple(f0), tuple(f2), .022, 6, .008, level=1)

    # MONUMENTAL HORIZONTAL-LIMB SKY-FIRING COMPOUND RAIL-BOW ('SherwoodBowSpire')!
    # Bow arch arches UPWARD (+Z) spanning ±1.28m along ±X; giant plasma arrow aims straight SKYWARD!
    spire = m.part('SherwoodBowSpire', crown, (0.0, cy_c, 5.66))
    z_riser = 6.26
    z_str   = 5.92
    H_hq    = 1.24
    # Central bronze/blue sky-bow riser pedestal
    spire.rod(DARK,   (0.0, cy_c, 5.62), (0.0, cy_c, z_riser), .11, 10, .09)
    slab(spire, SILVER, (0.0, cy_c, z_riser), (.56, .20, .18), chamfer=.05)
    for s in (-1, 1):
        p0 = Vector((s * .26, cy_c, z_riser))
        p1 = Vector((s * .76, cy_c, z_riser + .04))
        p2 = Vector((s * H_hq, cy_c, z_str))
        for pa, pb, r0, r1, mat_l in ((p0, p1, .095, .078, BONE), (p1, p2, .078, .052, TEAM)):
            spire.rod(mat_l, tuple(pa), tuple(pb), r0, 8, r1)
        # Giant Pulley Cam Wheels at ±1.24m bowtips!
        spire.rod(DARK,   (s * H_hq, cy_c - .07, z_str), (s * H_hq, cy_c + .07, z_str), .18, 12, .18)
        spire.rod(SILVER, (s * H_hq, cy_c - .08, z_str), (s * H_hq, cy_c + .08, z_str), .09, 10, .09, level=1)
        orb(spire, LAMP,  (s * H_hq, cy_c, z_str), .055, 6, level=0)

    # Elastic Sky-Bow String Halves drawing downward (-Z) in 'fire_robin_hood'!
    d_hq = .38
    a_hq = degrees(atan2(d_hq, H_hq))
    hq_sl = m.part('HQBowStrL', spire, (-H_hq, cy_c, z_str))
    hq_sl.rod(LAMP,   (-H_hq, cy_c, z_str), (0.0, cy_c, z_str), .018, 6, .018)
    hq_sl.rod(ACCENT, (-H_hq, cy_c, z_str), (0.0, cy_c, z_str), .032, 6, .032, level=1)
    hq_sr = m.part('HQBowStrR', spire, ( H_hq, cy_c, z_str))
    hq_sr.rod(LAMP,   ( H_hq, cy_c, z_str), (0.0, cy_c, z_str), .018, 6, .018)
    hq_sr.rod(ACCENT, ( H_hq, cy_c, z_str), (0.0, cy_c, z_str), .032, 6, .032, level=1)

    hq_sl.motion('fire_robin_hood', 'ry', [(0.00, 0.0), (.18, 0.0), (.56,  a_hq), (.62, 0.0), (1.00, 0.0)])
    hq_sr.motion('fire_robin_hood', 'ry', [(0.00, 0.0), (.18, 0.0), (.56, -a_hq), (.62, 0.0), (1.00, 0.0)])

    # Giant Skyward Piercing Rail-Arrow launching straight up in 'fire_robin_hood'!
    hq_arr = m.part('HQSkyArrow', spire, (0.0, cy_c, z_str))
    build_plasma_rail_arrow(hq_arr, (0.0, cy_c, z_str), dir_fwd=(0.0, 0.0, 1.0), length=2.04, sc=1.18)
    hq_arr.motion('fire_robin_hood', 'z', [
        (0.00, 0.0), (.18, 0.0), (.56, -d_hq), (.70, 2.20), (.84, 0.0), (1.00, 0.0),
    ])

    waves(spire, 'idle_loop', 'z', .032)
    spire.motion('fire_robin_hood', 'z', [(0.00, 0.0), (.16, .46), (.84, .50), (1.00, 0.0)])

    build_antenna(m, bridge, (-.66, .74, 5.20), height=1.56, label='0', beacon=True, sway_deg=2.8)
    build_antenna(m, bridge, ( .66, .74, 5.20), height=1.06, label='1', beacon=False, sway_deg=2.4)

    for c in ('deploy', 'deploy_robin_hood'):
        crown.motion(c, 'z', [(0.00, -.52), (.26, -.48), (.82, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_robin_hood'):
        crown.motion(c, 'z', [(0.00, 0.0), (.16, -.03), (.74, -.52), (1.00, -.52)])

    m.part('OutlawAmbushOrigin', spire, (0.0, cy_c, 8.20))


# ---------------------------------------------------------------------------
# 3. Sherwood Outpost Defense Batteries (Gatehouse Duals + Courtyard Quad AAs)
# ---------------------------------------------------------------------------

def build_sherwood_defense_turrets(m, base):
    """Build 2 front Gatehouse dual turrets & 2 mid-courtyard Quad AA batteries."""
    burst_a = [(0, 0), (.10, .14), (.28, .02), (.55, 0), (.65, .14), (.82, .02), (1, 0)]
    burst_b = [(0, 0), (.26, 0), (.36, .14), (.52, .02), (.74, 0), (.84, .14), (.96, .02), (1, 0)]

    for s, label, keys in ((-1, 'L', burst_a), (1, 'R', burst_b)):
        tx, ty, tz = s * 1.18, -2.06, 2.04
        base.rod(DARK, (tx, ty, tz - .06), (tx, ty, tz + .10), .34, 12, .30)
        tur = m.part('TurretF' + label, base, (tx, ty, tz + .08))
        slab(tur, BONE, (tx, ty + .04, tz + .26), (.54, .60, .34), chamfer=.10, taper=(.84, .88))
        tur.box(TEAM, (tx, ty + .08, tz + .44), (.36, .34, .07), .02, level=1)
        waves(tur, 'idle_loop', 'rz', s * 20.0)
        for c in ('deploy', 'deploy_robin_hood'):
            tur.motion(c, 'rz', [(0.00, -s * 24.0), (.75, 0.0), (1.00, 0.0)])
        for c in ('fold', 'fold_robin_hood'):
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
        tx, ty, tz = s * 2.04, -.44, 1.72
        base.rod(BONE,   (tx, ty, .44), (tx, ty, tz + .08), .60, 6, .54)
        base.rod(SILVER, (tx, ty, tz),  (tx, ty, tz + .12), .58, 6, .54, level=1)
        base.rod(DARK,   (tx, ty, tz + .08), (tx, ty, tz + .24), .44, 12, .40)

        tur = m.part('MidTurret' + label, base, (tx, ty, tz + .22))
        slab(tur, BONE, (tx, ty + .08, tz + .48), (.82, .86, .52), chamfer=.12, taper=(.88, .88))
        tur.box(TEAM, (tx, ty + .12, tz + .74), (.58, .52, .10), .03, level=1)
        waves(tur, 'idle_loop', 'rz', -s * 16.0)
        for c in ('deploy', 'deploy_robin_hood'):
            tur.motion(c, 'z', [(0.00, -.24), (.20, -.22), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_robin_hood'):
            tur.motion(c, 'z', [(0.00, 0.0), (.20, -.02), (.78, -.24), (1.00, -.24)])

        pitch = m.part('MidPitch' + label, tur, (tx, ty - .22, tz + .50))
        pitch.motion('fire_air', 'rx', [(0, 0), (.14, -38), (.82, -38), (1, 0)])

        slide = m.part('MidSlide' + label, pitch, (tx, ty - .28, tz + .50))
        for dx_b in (-.16, .16):
            for dz_b in (-.11, .11):
                slide.rod(DARK, (tx + dx_b, ty - .22, tz + .50 + dz_b),
                          (tx + dx_b, ty - 1.04, tz + .50 + dz_b), .058, 8, .052)
                slide.rod(STEEL, (tx + dx_b, ty - .88, tz + .50 + dz_b),
                          (tx + dx_b, ty - 1.08, tz + .50 + dz_b), .068, 8, .062, level=1)
                slide.rod(LAMP, (tx + dx_b, ty - 1.06, tz + .50 + dz_b),
                          (tx + dx_b, ty - 1.10, tz + .50 + dz_b), .030, 6, .024, level=0)
        slide.motion('fire_air', 'y', keys)
        slide.motion('fire_ground', 'y', keys)
        m.part('AirMuzzle' + label, slide, (tx, ty - 1.14, tz + .50))

    m.part('GroundMuzzle', base, (0.0, -2.94, 2.32))
    m.part('AirMuzzle', base, (0.0, -1.58, 2.22))


# ---------------------------------------------------------------------------
# Main Robin Hood Sherwood Command HQ Assembly
# ---------------------------------------------------------------------------

def build_hq_robin_hood(lod):
    m = Model('RobinHoodCommandHQ', 107, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_sherwood_triwing_perimeter(m, base, lod)
    build_sherwood_keep_and_bow_crown(m, base)
    build_sherwood_defense_turrets(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='hq_robin_hood',
        build_fn=build_hq_robin_hood,
        theme=ROBIN_THEME,
        accent_cfg=ROBIN_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.8,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )