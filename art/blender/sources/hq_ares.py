"""Standalone Command Headquarters: Tổng Hành Dinh Ares (Pure Warlord Emblem Monument HQ).
100% Pure Military Emblem atop the Command Bridge (ZERO Titan head, helmet, visor, or face!):
  - Crowned by 'AresWarlordCrown': an armored octagonal siege pedestal carrying Ares's iconic
    Warlord Insignia — a bold forward-facing Spiked Kite Shield Emblem (central ramming spike
    + 6 radiating cyan crystals) backed by Twin Crossed Double-Bladed Plasma Battle Axes (±38°)
    and a floating cyan tactical targeting diamond ('BloodlustOrigin')!
  - Mid-Citadel flanks carry Twin Spinning Spiked Warlord Shield Discs ('HQSpikedDiscL/R')
    and Twin Elevated 6-Tube (3x2) Siege Missile Pods ('SiegePodL/R' -> 'SiegePodMuzzleL/R').
  - Fortified perimeter with spiked battlements atop all 4 corner watchtowers, 2 Front Dual-Barrel
    Ground Turrets ('TurretFL/R'), and 2 Mid-Tier Quad-Barrel (2x2) Heavy AA Batteries ('MidTurretL/R').
  - Exact Commander Skill Clip: 'fire_ares' (matches JSON "hq_anim_clip": "fire_ares")
    — elevates the Crossed-Axes & Spiked-Shield Monument skyward, spins both Spiked Discs
    rapidly, pitches SiegePodL/R to -48° and fires alternating salvos for Bloodlust Bombard!
  - Full Telescoping Transform Clips: 'deploy' / 'deploy_ares' & 'fold' / 'fold_ares'.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres.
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
from titan_ares import ARES_THEME, ARES_PLASMA

REF_IMAGE = 'Gemini_Generated_Image_f7a4d00f49359ec4 (5).png'

# Exact clip name matching JSON commander_skill.hq_anim_clip = "fire_ares"
EXTRA_CLIPS = {
    'fire_ares': (236, 48),
    'deploy_ares': (292, 36),
    'fold_ares': (336, 36),
}


# ---------------------------------------------------------------------------
# Emblem Helpers: Crossed Double-Bladed Plasma Axes & Forward Spiked Shield
# ---------------------------------------------------------------------------

def build_emblem_plasma_axe(part, p_cross, e_ax, sc=.62):
    """Build one clean frontal Double-Bladed Plasma Battle Axe lying in the X-Z plane."""
    e3 = e_ax.normalized()                       # Along haft toward axe head (X-Z plane)
    e_flat = Vector((0.0, 1.0, 0.0))             # Blade face normal (+Y)
    e_bl = e3.cross(e_flat).normalized()         # Blade spread axis; strictly e_flat × e_bl == +e3!

    p_butt = p_cross - e3 * (.96 * sc)
    p_head = p_cross + e3 * (.92 * sc)
    p_top  = p_cross + e3 * (1.46 * sc)

    # Reinforced dark-steel haft & flared pommel cap anchored to pedestal
    part.rod(DARK, tuple(p_butt + e3 * (.12 * sc)), tuple(p_head + e3 * (.26 * sc)),
             .058 * sc, 10, .064 * sc)
    part.rod(SILVER, tuple(p_butt + e3 * (.08 * sc)), tuple(p_butt + e3 * (.20 * sc)),
             .096 * sc, 8, .078 * sc, level=1)
    part.rod(STEEL, tuple(p_butt), tuple(p_butt + e3 * (.10 * sc)), .020 * sc, 8, .084 * sc)

    # Central axe socket, glowing cyan vertical core & top piercing spear spike
    oriented_prism(part, DARK, p_head, e_flat, e_bl, e3,
                   [(-.34 * sc, .20 * sc, .26 * sc), (.34 * sc, .18 * sc, .22 * sc)],
                   chamfer_ratio=.16)
    oriented_prism(part, LAMP, p_head, e_flat, e_bl, e3,
                   [(-.22 * sc, .24 * sc, .085 * sc), (.22 * sc, .23 * sc, .078 * sc)],
                   chamfer_ratio=.10)
    part.rod(DARK, tuple(p_head + e3 * (.28 * sc)), tuple(p_head + e3 * (.40 * sc)),
             .115 * sc, 8, .092 * sc)
    part.rod(SILVER, tuple(p_head + e3 * (.36 * sc)), tuple(p_top), .088 * sc, 8, .012 * sc)

    # Symmetric Twin Curved Crescent Translucent Cyan Plasma Axe Blades
    for sb in (-1, 1):
        eb_s = e_bl * sb
        e_cu = -e3 * sb  # Strictly right-handed: e_flat × (-e3 * sb) == +eb_s!
        p_chk = p_head + eb_s * (.25 * sc)
        oriented_prism(part, STEEL, p_chk, e_flat, e_cu, eb_s,
                       [(-.15 * sc, .15 * sc, .40 * sc), (.16 * sc, .09 * sc, .60 * sc)],
                       chamfer_ratio=.16)
        oriented_prism(part, LAMP, p_chk + eb_s * (.04 * sc), e_flat, e_cu, eb_s,
                       [(-.10 * sc, .18 * sc, .065 * sc), (.10 * sc, .14 * sc, .058 * sc)],
                       chamfer_ratio=.08, level=0)

        arc_pts = [
            (-58.0, .38, .74),
            (-30.0, .35, .68),
            (  0.0, .34, .65),
            ( 30.0, .35, .69),
            ( 52.0, .38, .76),
            ( 66.0, .42, .86),
        ]
        in_pts = [p_head + (eb_s * cos(radians(a)) + e3 * sin(radians(a))) * (ri * sc)
                  for a, ri, _ in arc_pts]
        out_pts = [p_head + (eb_s * cos(radians(a)) + e3 * sin(radians(a))) * (ro * sc)
                   for a, _, ro in arc_pts]

        for k in range(len(arc_pts) - 1):
            pi0, pi1 = in_pts[k], in_pts[k + 1]
            po0, po1 = out_pts[k], out_pts[k + 1]
            pm_in = (pi0 + pi1) * .5
            pm_out = (po0 + po1) * .5
            v_r = pm_out - pm_in
            l_r = v_r.length
            e_r3 = v_r.normalized()
            e_t2 = e_r3.cross(e_flat).normalized()  # Strictly e_flat × e_t2 == +e_r3!
            w_in = (pi1 - pi0).length + .012 * sc
            w_out = (po1 - po0).length + .006 * sc
            if k == 0 or k == len(arc_pts) - 2:
                w_out *= .84
            oriented_prism(part, ACCENT, (pm_in + pm_out) * .5, e_flat, e_t2, e_r3,
                           [(-l_r * .50 - .016 * sc, .048 * sc, w_in),
                            ( l_r * .50,             .010 * sc, w_out)],
                           chamfer_ratio=.06)
            part.rod(LAMP, tuple(po0), tuple(po1), .016 * sc, 6, .016 * sc, level=0)
            part.rod(LAMP, tuple(pi0), tuple(pi1), .013 * sc, 6, .013 * sc, level=1)

        part.rod(LAMP, tuple(in_pts[0]), tuple(out_pts[0]), .015 * sc, 6, .007 * sc, level=0)
        part.rod(LAMP, tuple(in_pts[-1]), tuple(out_pts[-1]), .015 * sc, 6, .007 * sc, level=0)


def build_emblem_spiked_shield(part, cx, cy, cz, sc=.84):
    """Build Ares's bold forward-facing (-Y) Spiked Kite Shield Emblem (NO face/visor!)."""
    # Faceted dark-steel backing + silver armored kite shield body + pointed lower blade tail
    slab(part, DARK, (cx, cy + .02 * sc, cz + .02 * sc), (1.02 * sc, .11 * sc, 1.32 * sc),
         chamfer=.16 * sc, taper=(.88, .74))
    slab(part, SILVER, (cx, cy - .03 * sc, cz + .04 * sc), (.94 * sc, .10 * sc, 1.24 * sc),
         chamfer=.14 * sc, taper=(.88, .76))
    slab(part, DARK, (cx, cy + .01 * sc, cz - .64 * sc), (.62 * sc, .10 * sc, .50 * sc),
         chamfer=.10 * sc, taper=(.14, .66))
    slab(part, SILVER, (cx, cy - .03 * sc, cz - .62 * sc), (.54 * sc, .09 * sc, .46 * sc),
         chamfer=.09 * sc, taper=(.16, .68))

    # Royal-blue Spartan crest chevron bar across top rim + twin upper armored shield horns
    slab(part, TEAM, (cx, cy - .06 * sc, cz + .52 * sc), (.78 * sc, .09 * sc, .18 * sc),
         chamfer=.04 * sc, level=1)
    for sl in (-1, 1):
        slab(part, SILVER, (cx + sl * .24 * sc, cy - .04 * sc, cz + .70 * sc),
             (.30 * sc, .09 * sc, .32 * sc), rot=(0, -sl * 14, 0),
             chamfer=.05 * sc, taper=(.24, .68))
        slab(part, BONE, (cx + sl * .37 * sc, cy - .06 * sc, cz + .10 * sc),
             (.22 * sc, .07 * sc, .94 * sc), chamfer=.04 * sc, taper=(.74, .82), level=1)
        part.rod(SILVER, (cx + sl * .44 * sc, cy - .02 * sc, cz + .42 * sc),
                 (cx + sl * .62 * sc, cy - .14 * sc, cz + .50 * sc), .044 * sc, 6, .009 * sc, level=1)

    # Raised Central Diamond Boss + Prominent Forward Conical Battering-Ram Spike (-Y)!
    slab(part, DARK, (cx, cy - .08 * sc, cz), (.42 * sc, .12 * sc, .50 * sc), chamfer=.09 * sc)
    slab(part, STEEL, (cx, cy - .12 * sc, cz), (.32 * sc, .10 * sc, .38 * sc), chamfer=.07 * sc, level=1)
    part.rod(DARK, (cx, cy - .13 * sc, cz), (cx, cy - .23 * sc, cz), .155 * sc, 10, .128 * sc)
    part.rod(SILVER, (cx, cy - .19 * sc, cz), (cx, cy - .56 * sc, cz), .130 * sc, 10, .014 * sc)

    # 6 Radiating Glowing Cyan Energy Crystals inlaid symmetrically around the shield boss!
    crystal_specs = [
        ( 0.00,  .40,   0.0, .09, .26),
        ( 0.00, -.44,   0.0, .09, .28),
        (-.26,   .20,  48.0, .08, .22),
        ( .26,   .20, -48.0, .08, .22),
        (-.24,  -.20, -48.0, .08, .22),
        ( .24,  -.20,  48.0, .08, .22),
    ]
    for dx_c, dz_c, r_y, cw, ch in crystal_specs:
        slab(part, DARK, (cx + dx_c * sc, cy - .085 * sc, cz + dz_c * sc),
             ((cw + .05) * sc, .045 * sc, (ch + .06) * sc), rot=(0, r_y, 0),
             chamfer=.02 * sc, level=1)
        slab(part, LAMP, (cx + dx_c * sc, cy - .108 * sc, cz + dz_c * sc),
             (cw * sc, .036 * sc, ch * sc), rot=(0, r_y, 0), chamfer=.02 * sc)
        slab(part, ACCENT, (cx + dx_c * sc, cy - .118 * sc, cz + dz_c * sc),
             ((cw * 1.18) * sc, .028 * sc, (ch * 1.08) * sc), rot=(0, r_y, 0),
             chamfer=.02 * sc, level=0)


# ---------------------------------------------------------------------------
# 1. Circular Illuminated Plinth, Spiked Perimeter Walls, Watchtowers & Gate
# ---------------------------------------------------------------------------

def build_hq_base_and_walls(m, base, lod):
    """Build circular illuminated HQ plinth, spiked fortified walls, 4 spiked watchtowers & gate."""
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
            for ox in (-.24, .24):
                for oy in (-.24, .24):
                    base.rod(SILVER, (wx + ox, wy + oy, 2.34), (wx + ox, wy + oy, 2.54),
                             .032, 6, .007, level=1)
            base.rod(STEEL, (wx, wy, 2.34), (wx, wy, 2.82), .024, 6, .010, level=1)

    m.part('SpawnPoint', base, (0.0, -2.36, .44))
    m.part('DeployExit', base, (0.0, -3.75, .05))


# ---------------------------------------------------------------------------
# 2. Telescoping Citadel, Spiked Discs, 6-Tube Siege Pods & Pure Emblem Crown
# ---------------------------------------------------------------------------

def build_hq_citadel_and_ares_crown(m, base):
    """Build telescoping HQ citadel with Spiked Discs, 6-Tube Siege Pods & Pure Emblem Crown."""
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
    mid.rod(SILVER, (0.0, -.90, 3.44), (0.0, -1.01, 3.44), .28, 14, .25, level=1)
    orb(mid, LAMP, (0.0, -1.00, 3.44), .21, 12)

    # Flanking Spiked Shoulder Pods + Twin Spinning Spiked Discs + Twin 6-Tube Siege Pods
    for s, tag, is_first in ((-1, 'L', True), (1, 'R', False)):
        mid.box(BONE, (s * 1.48, .22, 3.62), (.64, 1.04, .80), .08)
        mid.rod(DARK, (s * 1.78, .22, 3.62), (s * 1.90, .22, 3.62), .24, 12, .22, level=1)
        mid.rod(SILVER, (s * 1.48, -.28, 3.62), (s * 1.48, -.54, 3.62), .068, 8, .012, level=1)

        disc = m.part('HQSpikedDisc' + tag, mid, (s * 1.96, .22, 3.62))
        disc.rod(SILVER, (s * 1.90, .22, 3.62), (s * 2.00, .22, 3.62), .68, 16, .66)
        disc.rod(ACCENT, (s * 1.94, .22, 3.62), (s * 2.03, .22, 3.62), .56, 16, .56)
        disc.rod(DARK, (s * 1.96, .22, 3.62), (s * 2.05, .22, 3.62), .34, 12, .34, level=1)
        disc.rod(SILVER, (s * 2.02, .22, 3.62), (s * 2.48, .22, 3.62), .16, 10, .016)
        for k in range(4):
            ang = k * (pi / 2)
            disc.rod(SILVER, (s * 1.98, .22 + .60 * cos(ang), 3.62 + .60 * sin(ang)),
                     (s * 1.98, .22 + .98 * cos(ang), 3.62 + .98 * sin(ang)),
                     .072, 6, .012, level=1)
        disc.motion('idle_loop', 'rx', [(k / 16, s * 180.0 * k / 16) for k in range(17)])
        disc.motion('fire_ares', 'rx', [(k / 16, s * 720.0 * k / 16) for k in range(17)])

        px_p, py_p, pz_p = s * 1.46, .20, 4.24
        mid.rod(DARK, (px_p, py_p, 4.00), (px_p, py_p, pz_p), .24, 10, .22)
        pod = m.part('SiegePod' + tag, mid, (px_p, py_p, pz_p))
        slab(pod, BONE, (px_p, py_p, pz_p + .20), (.78, .88, .52), chamfer=.08)
        slab(pod, TEAM, (px_p, py_p + .04, pz_p + .43), (.68, .74, .10), chamfer=.03, level=1)
        pod.box(DARK, (px_p, py_p - .42, pz_p + .20), (.68, .06, .38), .02, level=1)
        for dx_t in (-.20, 0.0, .20):
            for dz_t in (-.09, .09):
                pod.rod(DARK, (px_p + dx_t, py_p - .38, pz_p + .20 + dz_t),
                        (px_p + dx_t, py_p - .49, pz_p + .20 + dz_t), .064, 8, .058, level=1)
                pod.rod(LAMP, (px_p + dx_t, py_p - .46, pz_p + .20 + dz_t),
                        (px_p + dx_t, py_p - .51, pz_p + .20 + dz_t), .040, 6, .032, level=0)

        m.part('SiegePodMuzzle' + tag, pod, (px_p, py_p - .56, pz_p + .20))

        pod.motion('fire_ares', 'rx', [(0.00, 0.0), (.12, -48.0), (.86, -48.0), (1.00, 0.0)])
        pod.motion('fire_air', 'rx', [(0.00, 0.0), (.16, -34.0), (.78, -34.0), (1.00, 0.0)])
        if is_first:
            sp_y = [
                (0.00, 0.0), (.14, 0.0), (.19, .18), (.29, .02),
                (.40, 0.0), (.45, .18), (.55, .02),
                (.66, 0.0), (.71, .18), (.81, .02), (1.00, 0.0),
            ]
        else:
            sp_y = [
                (0.00, 0.0), (.27, 0.0), (.32, .18), (.42, .02),
                (.53, 0.0), (.58, .18), (.68, .02),
                (.79, 0.0), (.84, .18), (.94, .02), (1.00, 0.0),
            ]
        pod.motion('fire_ares', 'y', sp_y)
        for c in ('deploy', 'deploy_ares'):
            pod.motion(c, 'z', [(0.00, -.26), (.22, -.24), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_ares'):
            pod.motion(c, 'z', [(0.00, 0.0), (.20, -.02), (.78, -.26), (1.00, -.26)])

    for c in ('deploy', 'deploy_ares'):
        mid.motion(c, 'z', [(0.00, -.44), (.16, -.40), (.74, .04), (1.00, 0.0)])
    for c in ('fold', 'fold_ares'):
        mid.motion(c, 'z', [(0.00, 0.0), (.24, -.04), (.82, -.44), (1.00, -.44)])

    # 3. Telescoping Spiked Panoramic Warlord Command Bridge ('CommandBridge')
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

    # Spiked Iron Parapet Ring encircling the Bridge Roof
    for k in range(12):
        ang = k * (2 * pi / 12)
        spx = .92 * cos(ang)
        spy = .22 + .78 * sin(ang)
        bridge.rod(SILVER, (spx, spy, 5.06), (spx * 1.08, spy + .06 * sin(ang), 5.28),
                   .038, 6, .008, level=1)

    # Twin Spinning Parabolic Fire-Control Radar Dishes at front bridge roof corners
    for s, label, spin_dir in ((-1, 'L', 1), (1, 'R', -1)):
        rx, ry, rz = s * .84, -.26, 5.12
        bridge.rod(DARK, (rx, ry, rz - .02), (rx, ry, rz + .14), .11, 10, .09)
        dish = m.part('RadarDish' + label, bridge, (rx, ry, rz + .12))
        dish.rod(STEEL, (rx, ry, rz + .10), (rx, ry, rz + .30), .040, 8, .032)
        dish.rod(DARK, (rx, ry + .05, rz + .35), (rx, ry - .02, rz + .42), .065, 12, .25)
        dish.rod(BONE, (rx, ry - .02, rz + .42), (rx, ry - .13, rz + .50), .27, 12, .24)
        orb(dish, LAMP, (rx, ry - .23, rz + .58), .032, 8, level=0)
        for clip, turns in (('idle_loop', 1), ('fire_ground', 1), ('fire_air', 2),
                            ('fire_ares', 3), ('deploy', 1), ('deploy_ares', 1),
                            ('fold', 1), ('fold_ares', 1)):
            dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    for c in ('deploy', 'deploy_ares'):
        bridge.motion(c, 'z', [(0.00, -.46), (.22, -.44), (.78, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_ares'):
        bridge.motion(c, 'z', [(0.00, 0.0), (.18, -.03), (.76, -.46), (1.00, -.46)])

    # 4. PURE ARES WARLORD EMBLEM MONUMENT ('AresWarlordCrown' — ZERO Titan head/face!)
    # Crossed Double-Bladed Plasma Battle Axes (±38°) + Forward Spiked Kite Shield Emblem!
    cy_c = .22
    crown = m.part('AresWarlordCrown', bridge, (0.0, cy_c, 5.14))

    # Armored octagonal siege pedestal & glowing cyan energy collar
    crown.rod(DARK, (0.0, cy_c, 5.12), (0.0, cy_c, 5.50), .52, 8, .44)
    crown.rod(TEAM, (0.0, cy_c, 5.34), (0.0, cy_c, 5.50), .48, 8, .42, level=1)
    crown.rod(LAMP, (0.0, cy_c, 5.48), (0.0, cy_c, 5.56), .36, 12, .34)
    # Central dark-steel pylon mounting both the crossed axes and forward shield cleanly
    slab(crown, DARK, (0.0, cy_c + .02, 5.96), (.34, .34, .88), chamfer=.06)
    slab(crown, STEEL, (0.0, cy_c + .12, 6.08), (.42, .16, .42), chamfer=.05, level=1)

    # TWIN CROSSED DOUBLE-BLADED PLASMA BATTLE AXES (±38°) framing the shield monument!
    p_cross = Vector((0.0, cy_c + .14, 6.08))
    ang_x = radians(38.0)
    for s_ax in (-1, 1):
        e_ax = Vector((s_ax * sin(ang_x), 0.0, cos(ang_x))).normalized()
        build_emblem_plasma_axe(crown, p_cross, e_ax, sc=.62)
        # Mounting bracket clamping each lower haft butt solidly onto the octagonal pedestal
        crown.rod(STEEL, (s_ax * .24, cy_c + .10, 5.46),
                  (s_ax * .38, cy_c + .14, 5.60), .055, 8, .048, level=1)

    # FORWARD-FACING SPIKED WARLORD KITE SHIELD EMBLEM (6 cyan crystals + ramming spike!)
    build_emblem_spiked_shield(crown, 0.0, cy_c - .16, 6.10, sc=.84)

    # Floating Glowing Cyan Siege Targeting Diamond above the emblem intersection
    beacon = m.part('AresEmblemBeacon', crown, (0.0, cy_c + .04, 6.96))
    slab(beacon, ACCENT, (0.0, cy_c + .04, 6.96), (.22, .22, .32),
         rot=(0, 0, 45), chamfer=.06)
    orb(beacon, LAMP, (0.0, cy_c + .04, 6.96), .11, 10)
    beacon.motion('idle_loop', 'rz', [(k / 16, 360.0 * k / 16) for k in range(17)])
    beacon.motion('fire_ares', 'rz', [(k / 16, 1080.0 * k / 16) for k in range(17)])
    beacon.motion('fire_ares', 'z', [(0.00, 0.0), (.18, .28), (.82, .30), (1.00, 0.0)])

    build_antenna(m, bridge, (-.66, .78, 5.14), height=1.54, label='0', beacon=True, sway_deg=2.8)
    build_antenna(m, bridge, ( .66, .78, 5.14), height=1.06, label='1', beacon=False, sway_deg=2.4)

    waves(crown, 'idle_loop', 'z', .028)
    crown.motion('fire_ares', 'z', [(0.00, 0.0), (.16, .42), (.82, .46), (1.00, 0.0)])
    for c in ('deploy', 'deploy_ares'):
        crown.motion(c, 'z', [(0.00, -.52), (.26, -.48), (.82, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_ares'):
        crown.motion(c, 'z', [(0.00, 0.0), (.16, -.03), (.74, -.52), (1.00, -.52)])

    # Exact Godot Commander Skill Origin at the Emblem Targeting Beacon!
    m.part('BloodlustOrigin', beacon, (0.0, cy_c + .04, 7.16))


# ---------------------------------------------------------------------------
# 3. Defense Batteries: 2 Lower Dual-Barrel Ground Turrets + 2 Retracting Quad AA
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
        for c in ('deploy', 'deploy_ares'):
            tur.motion(c, 'rz', [(0.00, -s * 24.0), (.75, 0.0), (1.00, 0.0)])
        for c in ('fold', 'fold_ares'):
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
        for c in ('deploy', 'deploy_ares'):
            tur.motion(c, 'z', [(0.00, -.24), (.20, -.22), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_ares'):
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
# Main Ares Command HQ Assembly
# ---------------------------------------------------------------------------

def build_hq_ares(lod):
    m = Model('AresCommandHQ', 80, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_hq_base_and_walls(m, base, lod)
    build_hq_citadel_and_ares_crown(m, base)
    build_hq_defense_turrets(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='hq_ares',
        build_fn=build_hq_ares,
        theme=ARES_THEME,
        accent_cfg=ARES_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.8,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )