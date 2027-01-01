"""Standalone Command Headquarters: Tổng Hành Dinh Thành Cát Tư Hãn (Pure Steppe Khagan HQ).
100% Pure Steppe Khagan Emblem Monument atop the Command Bridge (ZERO Titan head/face!):
  - Crowned by 'KhaganSuldeCrown': fur-rimmed & gilded-lamellar octagonal yurt-fortress
    altar mounting Twin Crossed Mongol Great Sabers (Đại Đao, ±36°) behind a towering
    skyward Great Sulde Trident Banner Spire ('HQ_SuldePole' -> 'HordeRainOrigin') complete
    with the studded antique-gold Tug ring and 3 Giant Continuously Waving Cyan Silk Ribbons!
  - Mid-Citadel flanks carry Twin Heavy 9-Tube (3x3) Horde Rocket Pods ('HordePodL/R' ->
    'HordePodMuzzleL/R') matching the Genghis Khan HQ showcase art!
  - Perimeter fortified with 2 Front Dual-Barrel Ground Turrets ('TurretFL/R') and 2 Mid-Tier
    Quad-Barrel (2x2) Heavy Defense Batteries ('MidTurretL/R').
  - Exact Commander Skill Clip: 'fire_genghis_khan' (matches JSON "hq_anim_clip":
    "fire_genghis_khan") — elevates & surges the Great Sulde Trident Spire, whips all 3 giant
    silk ribbons fiercely, pitches both 9-tube Horde Pods to -48° and fires rapid 5-wave
    alternating barrages to unleash the 25-rocket Horde Rain!
  - Full Telescoping Transform Clips: 'deploy' / 'deploy_genghis_khan' & 'fold' / 'fold_genghis_khan'.
Uses shared modules from unit_core.py + Sulde Trident & Great Saber from titan_genghis_khan.py.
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
from titan_genghis_khan import (
    KHAN_THEME, KHAN_PLASMA,
    build_sulde_trident_banner, animate_sulde_silks,
    build_mongol_great_saber,
)

REF_IMAGE = 'Gemini_Generated_Image_a259b3e36acd0b7c (2).png'

# Exact clip name matching JSON commander_skill.hq_anim_clip = "fire_genghis_khan"
EXTRA_CLIPS = {
    'fire_genghis_khan': (236, 48),
    'deploy_genghis_khan': (292, 36),
    'fold_genghis_khan': (336, 36),
}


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
            base.rod(STEEL, (wx, wy, 2.34), (wx, wy, 2.78), .026, 6, .010, level=1)

    m.part('SpawnPoint', base, (0.0, -2.36, .44))
    m.part('DeployExit', base, (0.0, -3.75, .05))


# ---------------------------------------------------------------------------
# 2. Citadel, Twin 9-Tube Horde Rocket Pods & Pure Sulde Trident Emblem Crown
# ---------------------------------------------------------------------------

def build_hq_citadel_and_khan_crown(m, base):
    """Build telescoping HQ citadel with Twin 9-Tube Horde Pods & Pure Sulde Emblem Crown."""
    # 1. Stationary Lower Citadel Pedestal (z = 1.62..2.84) with Mongol gilded lamellar bands
    slab(base, BONE, (0.0, .18, 2.22), (2.76, 2.44, 1.24), chamfer=.24, taper=(.92, .92))
    for zl in (1.92, 2.24, 2.56):
        slab(base, SILVER, (0.0, .18, zl), (2.74 - (zl - 1.92) * .18, 2.42 - (zl - 1.92) * .16, .05),
             chamfer=.22, level=1)
    slab(base, TEAM, (0.0, .18, 2.78), (2.56, 2.26, .20), chamfer=.20, level=1)
    base.box(DARK, (0.0, -.98, 2.08), (.76, .20, .86), .04, level=1)
    base.box(SILVER, (0.0, -1.07, 2.08), (.16, .05, .74), level=0)

    # 2. Telescoping Mid Armored Citadel Tier ('MidCitadel') + TWIN 9-TUBE (3x3) HORDE PODS!
    mid = m.part('MidCitadel', base, (0.0, .20, 2.84))
    slab(mid, DARK, (0.0, .20, 3.04), (2.26, 2.02, .42), chamfer=.20)
    slab(mid, BONE, (0.0, .20, 3.58), (2.68, 2.24, .88), chamfer=.24, taper=(.92, .92))
    mid.box(LAMP, (0.0, -.90, 3.74), (1.36, .08, .12), level=1)
    mid.rod(DARK, (0.0, -.84, 3.44), (0.0, -.98, 3.44), .34, 14, .30)
    mid.rod(SILVER, (0.0, -.90, 3.44), (0.0, -1.01, 3.44), .28, 14, .25, level=1)
    orb(mid, LAMP, (0.0, -1.00, 3.44), .21, 12)

    # Flanking Shoulder Housings + Twin Heavy 9-Tube (3x3) Horde Rain Rocket Launchers (HQ Art!)
    for s, tag, is_first in ((-1, 'L', True), (1, 'R', False)):
        mid.box(BONE, (s * 1.48, .22, 3.62), (.64, 1.04, .80), .08)
        mid.rod(DARK, (s * 1.48, -.28, 3.62), (s * 1.48, -.38, 3.62), .22, 12, .20, level=1)
        orb(mid, LAMP, (s * 1.48, -.38, 3.62), .12, 10)

        # Articulated 9-Tube (3x3) Horde Rain Rocket Launcher Pod mounted on outer shoulder!
        px_p, py_p, pz_p = s * 1.98, .20, 3.92
        mid.rod(DARK, (s * 1.72, py_p, 3.74), (px_p, py_p, pz_p), .20, 10, .18)
        pod = m.part('HordePod' + tag, mid, (px_p, py_p, pz_p))
        slab(pod, BONE, (px_p, py_p, pz_p + .14), (.82, .96, .74), chamfer=.09)
        slab(pod, TEAM, (px_p, py_p + .04, pz_p + .48), (.72, .80, .11), chamfer=.03, level=1)
        pod.box(DARK, (px_p, py_p - .46, pz_p + .14), (.72, .08, .62), .02, level=1)
        # Exact 3x3 = 9 Rocket Tubes per HQ pod!
        for dx_t in (-.20, 0.0, .20):
            for dz_t in (-.17, 0.0, .17):
                pod.rod(DARK, (px_p + dx_t, py_p - .42, pz_p + .14 + dz_t),
                        (px_p + dx_t, py_p - .54, pz_p + .14 + dz_t), .062, 8, .056, level=1)
                pod.rod(LAMP, (px_p + dx_t, py_p - .50, pz_p + .14 + dz_t),
                        (px_p + dx_t, py_p - .56, pz_p + .14 + dz_t), .038, 6, .030, level=0)

        m.part('HordePodMuzzle' + tag, pod, (px_p, py_p - .62, pz_p + .14))

        # Elevate skyward (-48°) & fire rapid 5-wave alternating barrages in 'fire_genghis_khan'!
        pod.motion('fire_genghis_khan', 'rx', [(0.00, 0.0), (.10, -48.0), (.88, -48.0), (1.00, 0.0)])
        pod.motion('fire_air', 'rx', [(0.00, 0.0), (.16, -34.0), (.78, -34.0), (1.00, 0.0)])
        if is_first:
            hr_y = [
                (0.00, 0.0), (.12, 0.0), (.16, .20), (.23, .02),
                (.28, 0.0), (.32, .20), (.39, .02),
                (.44, 0.0), (.48, .20), (.55, .02),
                (.60, 0.0), (.64, .20), (.71, .02),
                (.76, 0.0), (.80, .20), (.87, .02), (1.00, 0.0),
            ]
        else:
            hr_y = [
                (0.00, 0.0), (.20, 0.0), (.24, .20), (.31, .02),
                (.36, 0.0), (.40, .20), (.47, .02),
                (.52, 0.0), (.56, .20), (.63, .02),
                (.68, 0.0), (.72, .20), (.79, .02),
                (.84, 0.0), (.88, .20), (.94, .02), (1.00, 0.0),
            ]
        pod.motion('fire_genghis_khan', 'y', hr_y)
        for c in ('deploy', 'deploy_genghis_khan'):
            pod.motion(c, 'z', [(0.00, -.26), (.22, -.24), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_genghis_khan'):
            pod.motion(c, 'z', [(0.00, 0.0), (.20, -.02), (.78, -.26), (1.00, -.26)])

    for c in ('deploy', 'deploy_genghis_khan'):
        mid.motion(c, 'z', [(0.00, -.44), (.16, -.40), (.74, .04), (1.00, 0.0)])
    for c in ('fold', 'fold_genghis_khan'):
        mid.motion(c, 'z', [(0.00, 0.0), (.24, -.04), (.82, -.44), (1.00, -.44)])

    # 3. Telescoping Panoramic Steppe Khagan Command Bridge ('CommandBridge')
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
                            ('fire_genghis_khan', 3), ('deploy', 1), ('deploy_genghis_khan', 1),
                            ('fold', 1), ('fold_genghis_khan', 1)):
            dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    for c in ('deploy', 'deploy_genghis_khan'):
        bridge.motion(c, 'z', [(0.00, -.46), (.22, -.44), (.78, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_genghis_khan'):
        bridge.motion(c, 'z', [(0.00, 0.0), (.18, -.03), (.76, -.46), (1.00, -.46)])

    # 4. PURE STEPPE KHAGAN EMBLEM MONUMENT ('KhaganSuldeCrown' — ZERO Titan head/face!)
    # Fur-rimmed gilded yurt altar + Twin Crossed Mongol Great Sabers + Giant Sulde Trident Spire!
    cy_c = .22
    crown = m.part('KhaganSuldeCrown', bridge, (0.0, cy_c, 5.14))

    # Gilded octagonal Mongol yurt-fortress shrine altar + sculpted steppe fur cornice ring!
    crown.rod(DARK, (0.0, cy_c, 5.12), (0.0, cy_c, 5.52), .58, 10, .48)
    crown.rod(SILVER, (0.0, cy_c, 5.34), (0.0, cy_c, 5.52), .52, 10, .46, level=1)
    crown.rod(LAMP, (0.0, cy_c, 5.50), (0.0, cy_c, 5.60), .38, 12, .34)
    for k in range(10):
        ang = k * (2 * pi / 10)
        slab(crown, BONE if k % 2 == 0 else SILVER,
             (.52 * cos(ang), cy_c + .48 * sin(ang), 5.26),
             (.24, .22, .18), rot=(0, 0, ang * 180 / pi), chamfer=.07, level=1)

    # TWIN CROSSED CURVED MONGOL GREAT SABERS (ĐẠI ĐAO, ±36°) framing the Sulde altar!
    p_s_cross = Vector((0.0, cy_c + .12, 5.88))
    ang_s = radians(36.0)
    for s_sw in (-1, 1):
        e_sw = Vector((s_sw * sin(ang_s), 0.0, cos(ang_s))).normalized()
        build_mongol_great_saber(
            crown, p_s_cross - e_sw * .24, e_sw, sc=.72, with_hand=False
        )

    # COLOSSAL SKYWARD SULDE TRIDENT BANNER SPIRE WITH 3 CONTINUOUSLY WAVING SILK RIBBONS!
    hq_sulde, hq_silks = build_sulde_trident_banner(
        m, crown, p_base=(0.0, cy_c - .02, 5.44), p_tip=(0.0, cy_c - .02, 7.64),
        side_s=1, sc=1.24, prefix='HQ_'
    )
    animate_sulde_silks(
        hq_silks,
        extra_clips=[
            ('fire_genghis_khan', 3, 18.0, 29.0, 40.0),
            ('deploy_genghis_khan', 1, 10.0, 16.0, 22.0),
            ('fold_genghis_khan', 1, 7.0, 11.0, 16.0),
        ],
    )
    waves(hq_sulde, 'idle_loop', 'z', .032)
    hq_sulde.motion('fire_genghis_khan', 'z', [(0.00, 0.0), (.18, .50), (.82, .54), (1.00, 0.0)])

    build_antenna(m, bridge, (-.64, .76, 5.14), height=1.52, label='0', beacon=True, sway_deg=2.8)
    build_antenna(m, bridge, ( .64, .76, 5.14), height=1.04, label='1', beacon=False, sway_deg=2.4)

    for c in ('deploy', 'deploy_genghis_khan'):
        crown.motion(c, 'z', [(0.00, -.52), (.26, -.48), (.82, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_genghis_khan'):
        crown.motion(c, 'z', [(0.00, 0.0), (.16, -.03), (.74, -.52), (1.00, -.52)])

    # Exact Godot Commander Skill Origin at the Great Sulde Trident Spire Apex!
    m.part('HordeRainOrigin', hq_sulde, (0.0, cy_c - .02, 7.72))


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
        for c in ('deploy', 'deploy_genghis_khan'):
            tur.motion(c, 'rz', [(0.00, -s * 24.0), (.75, 0.0), (1.00, 0.0)])
        for c in ('fold', 'fold_genghis_khan'):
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
        for c in ('deploy', 'deploy_genghis_khan'):
            tur.motion(c, 'z', [(0.00, -.24), (.20, -.22), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_genghis_khan'):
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
# Main Genghis Khan Command HQ Assembly
# ---------------------------------------------------------------------------

def build_hq_genghis_khan(lod):
    m = Model('GenghisKhanCommandHQ', 86, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_hq_base_and_walls(m, base, lod)
    build_hq_citadel_and_khan_crown(m, base)
    build_hq_defense_turrets(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='hq_genghis_khan',
        build_fn=build_hq_genghis_khan,
        theme=KHAN_THEME,
        accent_cfg=KHAN_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.8,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )