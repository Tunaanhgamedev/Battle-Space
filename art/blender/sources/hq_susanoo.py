"""Standalone Command Headquarters: Tổng Hành Dinh Susanoo (Tempest Samurai Command HQ).
Architectural Samurai Tempest identity on the Command Bridge (NO literal robot head on roof!):
  - Crowned by 'TempestShrineCrown': sweeping V-shaped ceramic/silver Samurai Kuwagata crest
    horns framing a towering vertical translucent cyan Heavenly Severance Blade Spire
    ('HeavenlyBladeOrigin') atop the panoramic Command Bridge.
  - Back Giant 8-Orb Raijin Storm Ring ('HQStormRing' -> 'HQStormOrb1..8' + 'HQRingLightning').
  - Mid-tier defense batteries built as Twin 6-Tube (3x2) Heavy Missile/Plasma Pods
    ('MidPodL', 'MidPodR' -> 'AirMuzzleL/R') matching the Susanoo HQ concept art!
  - Exact Commander Skill Clip: 'fire_susanoo' (matches JSON "hq_anim_clip": "fire_susanoo")
    — surges TempestShrineCrown & HQStormRing skyward, spins the 8-orb ring at high speed
    to summon the giant Heavenly Severance divine slash & wind-blade shockwave!
  - Full Telescoping Transform Clips: 'deploy' / 'deploy_susanoo' & 'fold' / 'fold_susanoo'.
Uses shared modules & Blender 5 exporter from unit_core.py + shared Storm Ring from titan_susanoo.py.
Local -Y is forward, +Z is up. Blender 5, metres.
"""
from pathlib import Path
from math import cos, sin, pi
import sys

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *
from titan_susanoo import SUSANOO_THEME, SUSANOO_PLASMA, build_storm_ring

REF_IMAGE = 'Gemini_Generated_Image_a259b3e36acd0b7c (1).png'

# Exact clip name matching JSON commander_skill.hq_anim_clip = "fire_susanoo"
EXTRA_CLIPS = {
    'fire_susanoo': (236, 48),
    'deploy_susanoo': (292, 36),
    'fold_susanoo': (336, 36),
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
            base.rod(STEEL, (wx, wy, 2.34), (wx, wy, 2.74), .024, 6, .012, level=1)

    m.part('SpawnPoint', base, (0.0, -2.36, .44))
    m.part('DeployExit', base, (0.0, -3.75, .05))


# ---------------------------------------------------------------------------
# 2. Telescoping Citadel, Samurai Tempest Shrine Crown & Giant 8-Orb Ring
# ---------------------------------------------------------------------------

def build_hq_citadel_and_susanoo_crown(m, base):
    """Build telescoping HQ citadel with Samurai Kuwagata Blade Crown & Giant 8-Orb Storm Ring."""
    # 1. Stationary Lower Citadel Pedestal (z = 1.62..2.84)
    slab(base, BONE, (0.0, .18, 2.22), (2.76, 2.44, 1.24), chamfer=.24, taper=(.92, .92))
    slab(base, TEAM, (0.0, .18, 2.78), (2.56, 2.26, .20), chamfer=.20, level=1)
    base.box(DARK, (0.0, -.98, 2.08), (.76, .20, .86), .04, level=1)
    base.box(SILVER, (0.0, -1.07, 2.08), (.16, .05, .74), level=0)

    # 2. Telescoping Mid Armored Citadel Chest Tier ('MidCitadel', drops -0.44m in fold)
    mid = m.part('MidCitadel', base, (0.0, .20, 2.84))
    slab(mid, DARK, (0.0, .20, 3.04), (2.26, 2.02, .42), chamfer=.20)
    slab(mid, BONE, (0.0, .20, 3.58), (2.68, 2.24, .88), chamfer=.24, taper=(.92, .92))
    mid.box(LAMP, (0.0, -.90, 3.74), (1.36, .08, .12), level=1)
    mid.rod(DARK, (0.0, -.84, 3.44), (0.0, -.98, 3.44), .32, 14, .28)
    mid.rod(STEEL, (0.0, -.90, 3.44), (0.0, -1.01, 3.44), .26, 14, .24, level=1)
    orb(mid, LAMP, (0.0, -1.00, 3.44), .20, 12)

    # Flanking Armored Shoulder Pods + Spinning Tactical Radar Dishes (concept art!)
    for s, label, spin_dir in ((-1, 'L', 1), (1, 'R', -1)):
        mid.box(BONE, (s * 1.48, .22, 3.62), (.62, 1.02, .78), .08)
        mid.rod(DARK, (s * 1.76, .22, 3.62), (s * 1.88, .22, 3.62), .24, 12, .22, level=1)
        orb(mid, LAMP, (s * 1.86, .22, 3.62), .15, 10, level=1)

        rx, ry, rz = s * 1.46, .16, 4.02
        mid.rod(DARK, (rx, ry, rz - .04), (rx, ry, rz + .16), .15, 10, .12)
        dish = m.part('RadarDish' + label, mid, (rx, ry, rz + .14))
        dish.rod(STEEL, (rx, ry, rz + .12), (rx, ry, rz + .36), .046, 8, .038)
        dish.rod(DARK, (rx, ry + .05, rz + .42), (rx, ry - .03, rz + .50), .072, 12, .28)
        dish.rod(BONE, (rx, ry - .03, rz + .50), (rx, ry - .15, rz + .60), .30, 12, .26)
        dish.rod(LAMP, (rx, ry - .25, rz + .68), (rx, ry - .28, rz + .71), .028, 6, .018, level=0)
        for clip, turns in (('idle_loop', 1), ('fire_ground', 1), ('fire_air', 2),
                            ('fire_susanoo', 3), ('deploy', 1), ('deploy_susanoo', 1),
                            ('fold', 1), ('fold_susanoo', 1)):
            dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    for c in ('deploy', 'deploy_susanoo'):
        mid.motion(c, 'z', [(0.00, -.44), (.16, -.40), (.74, .04), (1.00, 0.0)])
    for c in ('fold', 'fold_susanoo'):
        mid.motion(c, 'z', [(0.00, 0.0), (.24, -.04), (.82, -.44), (1.00, -.44)])

    # 3. Telescoping Samurai Castle-Style Panoramic Command Bridge ('CommandBridge')
    bridge = m.part('CommandBridge', mid, (0.0, .22, 4.00))
    slab(bridge, DARK, (0.0, .22, 4.18), (1.78, 1.56, .34), chamfer=.20)
    slab(bridge, BONE, (0.0, .22, 4.42), (1.98, 1.72, .22), chamfer=.26, taper=(1.06, 1.06))
    slab(bridge, INK, (0.0, .22, 4.66), (1.94, 1.68, .28), chamfer=.26)
    slab(bridge, LAMP, (0.0, .22, 4.66), (1.98, 1.72, .21), chamfer=.26)
    slab(bridge, BONE, (0.0, -.68, 4.66), (.24, .18, .32), rot=(12, 0, 0), chamfer=.04)
    for sx_m in (-.54, .54):
        bridge.box(DARK, (sx_m, -.64, 4.66), (.09, .08, .30), level=1)
        bridge.box(DARK, (sx_m, 1.08, 4.66), (.09, .08, .30), level=1)

    # Architectural Samurai Castle Eave Roof (Shikoro-tiered cobalt eaves!)
    slab(bridge, TEAM, (0.0, .22, 4.86), (2.20, 1.90, .16), chamfer=.28, taper=(.90, .90))
    slab(bridge, BONE, (0.0, .22, 5.00), (1.88, 1.60, .16), chamfer=.24, taper=(.88, .88))
    slab(bridge, DARK, (0.0, .22, 5.10), (1.42, 1.18, .10), chamfer=.16, level=1)

    for c in ('deploy', 'deploy_susanoo'):
        bridge.motion(c, 'z', [(0.00, -.46), (.22, -.44), (.78, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_susanoo'):
        bridge.motion(c, 'z', [(0.00, 0.0), (.18, -.03), (.76, -.46), (1.00, -.46)])

    # 4. TEMPEST SAMURAI SHRINE CROWN ('TempestShrineCrown' — Architectural Kuwagata + Blade Spire!)
    # Unmistakably Susanoo — NO literal robot face/head on roof!
    crown = m.part('TempestShrineCrown', bridge, (0.0, .20, 5.14))
    cy_c = .20
    # Octagonal Samurai Shrine Pedestal & Front Glowing Maedate Emblem
    crown.rod(DARK, (0.0, cy_c, 5.12), (0.0, cy_c, 5.38), .48, 8, .40)
    crown.rod(TEAM, (0.0, cy_c, 5.28), (0.0, cy_c, 5.42), .42, 8, .36, level=1)
    slab(crown, BONE, (0.0, cy_c - .38, 5.52), (.34, .16, .38), chamfer=.06, taper=(.66, .74))
    slab(crown, LAMP, (0.0, cy_c - .46, 5.54), (.14, .04, .22), chamfer=.02, level=1)

    # Sweeping Monumental Samurai Kuwagata Crescent Crest Horns flanking the Divine Sword Spire!
    for s in (-1, 1):
        slab(crown, BONE, (s * .42, cy_c - .04, 5.62), (.18, .16, .52),
             rot=(-12, -s * 42, 0), chamfer=.04, taper=(.74, .80))
        slab(crown, SILVER, (s * .72, cy_c - .06, 6.08), (.15, .14, .60),
             rot=(-16, -s * 24, 0), chamfer=.04, taper=(.34, .48))
        slab(crown, TEAM, (s * .42, cy_c + .12, 5.48), (.14, .28, .28),
             rot=(0, -s * 28, 0), chamfer=.03, level=1)
        # Cyan plasma feeder struts into the Heavenly Blade Spire
        crown.rod(STEEL, (0.0, cy_c, 5.48), (s * .28, cy_c, 5.66), .048, 8, .038, level=1)
        orb(crown, LAMP, (s * .31, cy_c, 5.68), .056, 8, level=1)

    # Central Skyward Glowing Heavenly Severance Divine Blade Spire (calls down Heavenly Severance!)
    crown.rod(DARK, (0.0, cy_c, 5.36), (0.0, cy_c, 5.68), .16, 10, .14)
    # Rectangular divine tsuba collar + towering translucent cyan blade spire
    slab(crown, STEEL, (0.0, cy_c, 5.66), (.46, .22, .09), chamfer=.02)
    slab(crown, ACCENT, (0.0, cy_c, 6.32), (.32, .11, 1.46), chamfer=.06, taper=(.12, .42))
    slab(crown, LAMP, (0.0, cy_c, 6.26), (.12, .13, 1.24), chamfer=.03, taper=(.16, .48))

    build_antenna(m, bridge, (-.54, .58, 5.14), height=1.24, label='0', beacon=True, sway_deg=2.8)
    build_antenna(m, bridge, ( .54, .58, 5.14), height=.80, label='1', beacon=False, sway_deg=2.4)

    waves(crown, 'idle_loop', 'z', .028)
    crown.motion('fire_susanoo', 'z', [(0.00, 0.0), (.16, .44), (.80, .48), (1.00, 0.0)])
    for c in ('deploy', 'deploy_susanoo'):
        crown.motion(c, 'z', [(0.00, -.46), (.26, -.42), (.82, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_susanoo'):
        crown.motion(c, 'z', [(0.00, 0.0), (.16, -.03), (.74, -.46), (1.00, -.46)])

    # 5. BACK GIANT 8-ORB RAIJIN STORM RING ('HQStormRing' -> 'HQStormOrb1..8')!
    ring, _orbs, arc_ring = build_storm_ring(m, bridge, 0.0, 1.12, 5.38, sc=1.34, prefix='HQ')

    waves(ring, 'idle_loop', 'z', .035)
    ring.motion('fire_susanoo', 'z', [(0.00, 0.0), (.16, .38), (.80, .42), (1.00, 0.0)])
    ring.motion('fire_susanoo', 'ry', [(k / 16, 360.0 * k / 16) for k in range(17)])
    arc_ring.motion('fire_susanoo', 'ry', [(k / 16, -720.0 * k / 16) for k in range(17)])

    for c in ('deploy', 'deploy_susanoo'):
        ring.motion(c, 'z', [(0.00, -.64), (.26, -.60), (.84, .06), (1.00, 0.0)])
    for c in ('fold', 'fold_susanoo'):
        ring.motion(c, 'z', [(0.00, 0.0), (.18, -.04), (.76, -.64), (1.00, -.64)])

    # Exact Godot Commander Skill Origin at the Heavenly Blade Spire Apex!
    m.part('HeavenlyBladeOrigin', crown, (0.0, cy_c, 7.08))


# ---------------------------------------------------------------------------
# 3. Defense Batteries: 2 Lower Dual-Barrel Turrets + 2 Mid 6-Tube Missile Pods
# ---------------------------------------------------------------------------

def build_hq_defense_turrets(m, base):
    """Build 2 front dual-barrel ground turrets & 2 mid-tier twin 6-tube missile/AA pods!"""
    burst_a = [(0, 0), (.10, .14), (.28, .02), (.55, 0), (.65, .14), (.82, .02), (1, 0)]
    burst_b = [(0, 0), (.26, 0), (.36, .14), (.52, .02), (.74, 0), (.84, .14), (.96, .02), (1, 0)]

    # 1. Two Forward Dual-Barrel Ground Defense Turrets (x = ±1.48, y = -1.62, z = 1.66)
    for s, label, keys in ((-1, 'L', burst_a), (1, 'R', burst_b)):
        tx, ty, tz = s * 1.48, -1.62, 1.66
        base.rod(DARK, (tx, ty, tz - .06), (tx, ty, tz + .10), .36, 12, .32)
        tur = m.part('TurretF' + label, base, (tx, ty, tz + .08))
        slab(tur, BONE, (tx, ty + .04, tz + .26), (.56, .62, .34), chamfer=.10, taper=(.84, .88))
        tur.box(TEAM, (tx, ty + .08, tz + .44), (.38, .36, .07), .02, level=1)
        waves(tur, 'idle_loop', 'rz', s * 20.0)
        for c in ('deploy', 'deploy_susanoo'):
            tur.motion(c, 'rz', [(0.00, -s * 24.0), (.75, 0.0), (1.00, 0.0)])
        for c in ('fold', 'fold_susanoo'):
            tur.motion(c, 'rz', [(0.00, 0.0), (.75, -s * 24.0), (1.00, -s * 24.0)])

        slide = m.part('GroundSlide' + label, tur, (tx, ty - .24, tz + .28))
        for dx_b in (-.10, .10):
            slide.rod(DARK, (tx + dx_b, ty - .20, tz + .28),
                      (tx + dx_b, ty - .82, tz + .28), .048, 8, .042)
            slide.rod(LAMP, (tx + dx_b, ty - .80, tz + .28),
                      (tx + dx_b, ty - .84, tz + .28), .026, 6, .020, level=0)
        slide.motion('fire_ground', 'y', keys)
        m.part('GroundMuzzle' + label, slide, (tx, ty - .88, tz + .28))

    # 2. Two Mid-Tier Twin-Box 6-Tube Missile/AA Batteries (matches Susanoo HQ concept art!)
    for s, label, keys in ((-1, 'L', burst_b), (1, 'R', burst_a)):
        tx, ty, tz = s * 1.86, -.18, 1.98
        base.box(BONE, (tx, ty, tz - .16), (.98, .98, .44), .08)
        base.rod(DARK, (tx, ty, tz + .04), (tx, ty, tz + .22), .44, 12, .40)

        tur = m.part('MidPod' + label, base, (tx, ty, tz + .20))
        tur.box(DARK, (tx, ty + .06, tz + .34), (.54, .60, .28), .06)
        waves(tur, 'idle_loop', 'rz', -s * 16.0)
        for c in ('deploy', 'deploy_susanoo'):
            tur.motion(c, 'z', [(0.00, -.24), (.20, -.22), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_susanoo'):
            tur.motion(c, 'z', [(0.00, 0.0), (.20, -.02), (.78, -.24), (1.00, -.24)])

        pitch = m.part('MidPitch' + label, tur, (tx, ty + .02, tz + .48))
        pitch.motion('fire_air', 'rx', [(0, 0), (.14, -36), (.82, -36), (1, 0)])

        # Twin rectangular armored 3x2 missile launcher pods flanking the central hinge
        slide = m.part('MidSlide' + label, pitch, (tx, ty, tz + .48))
        for sp_x in (-.28, .28):
            slab(slide, BONE, (tx + sp_x, ty, tz + .52), (.36, .82, .50), chamfer=.06)
            slab(slide, TEAM, (tx + sp_x, ty + .04, tz + .74), (.32, .68, .10), chamfer=.03, level=1)
            slide.box(DARK, (tx + sp_x, ty - .40, tz + .52), (.30, .06, .42), .02, level=1)
            # 2x2 glowing missile tubes per pod box (4 per box = 8 tubes total per battery!)
            for dx_t in (-.075, .075):
                for dz_t in (-.10, .10):
                    slide.rod(DARK, (tx + sp_x + dx_t, ty - .36, tz + .52 + dz_t),
                              (tx + sp_x + dx_t, ty - .46, tz + .52 + dz_t), .058, 8, .054, level=1)
                    slide.rod(LAMP, (tx + sp_x + dx_t, ty - .43, tz + .52 + dz_t),
                              (tx + sp_x + dx_t, ty - .47, tz + .52 + dz_t), .036, 6, .028, level=0)

        slide.motion('fire_air', 'y', keys)
        slide.motion('fire_ground', 'y', keys)
        m.part('AirMuzzle' + label, slide, (tx, ty - .54, tz + .52))

    m.part('GroundMuzzle', base, (0.0, -2.50, 1.94))
    m.part('AirMuzzle', base, (0.0, -1.32, 2.46))


# ---------------------------------------------------------------------------
# Main Susanoo Command HQ Assembly
# ---------------------------------------------------------------------------

def build_hq_susanoo(lod):
    m = Model('SusanooCommandHQ', 68, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_hq_base_and_walls(m, base, lod)
    build_hq_citadel_and_susanoo_crown(m, base)
    build_hq_defense_turrets(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='hq_susanoo',
        build_fn=build_hq_susanoo,
        theme=SUSANOO_THEME,
        accent_cfg=SUSANOO_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.8,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )