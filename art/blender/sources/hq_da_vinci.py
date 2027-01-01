"""Standalone Command Headquarters: Tổng Hành Dinh Da Vinci (Vitruvian Inventor Command HQ).
Architectural Renaissance Inventor identity on the Command Bridge (NO literal robot head!):
  - Crowned by 'VitruvianShrineCrown': stepped brass clockwork astrolabe rings & golden laurel
    arch suspending a floating, spinning Giant Translucent Cyan Vitruvian Icosahedron Sphere
    ('HQVitruvianOrb' -> 'VitruvianDomeOrigin') matching the Da Vinci HQ concept art!
  - Upper Citadel flanks carry Colossal Mechanical Dragon Ornithopter Wings
    ('HQWingInnerL/R' -> 'HQWingOuterL/R') and exposed counter-spinning brass clockwork gears!
  - Perimeter fortified with 2 Front Dual-Barrel Ground Turrets ('TurretFL/R') and 2 Mid-Tier
    Quad-Barrel (2x2) Heavy Defense Batteries ('MidTurretL/R').
  - Exact Commander Skill Clip: 'fire_da_vinci' (matches JSON "hq_anim_clip": "fire_da_vinci")
    — elevates VitruvianShrineCrown & HQVitruvianOrb skyward, spins all brass gears rapidly,
    and spreads the colossal dragon wings wide to project the global Vitruvian Repair Dome!
  - Full Telescoping Transform Clips: 'deploy' / 'deploy_da_vinci' & 'fold' / 'fold_da_vinci'.
Uses shared modules & Blender 5 exporter from unit_core.py + shared parts from titan_da_vinci.py.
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
from titan_da_vinci import (
    DAVINCI_THEME, DAVINCI_PLASMA,
    build_brass_gear, build_vitruvian_icosahedron, build_dragon_ornithopter_wing,
)

REF_IMAGE = 'Gemini_Generated_Image_f7a4d00f49359ec4 (2).png'

# Exact clip name matching JSON commander_skill.hq_anim_clip = "fire_da_vinci"
EXTRA_CLIPS = {
    'fire_da_vinci': (236, 48),
    'deploy_da_vinci': (292, 36),
    'fold_da_vinci': (336, 36),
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
# 2. Telescoping Citadel, Brass Gears, Giant Dragon Wings & Vitruvian Crown
# ---------------------------------------------------------------------------

def build_hq_citadel_and_davinci_crown(m, base):
    """Build telescoping HQ citadel with Dragon Ornithopter Wings, Gears & Vitruvian Orb Crown."""
    # 1. Stationary Lower Citadel Pedestal (z = 1.62..2.84)
    slab(base, BONE, (0.0, .18, 2.22), (2.76, 2.44, 1.24), chamfer=.24, taper=(.92, .92))
    slab(base, TEAM, (0.0, .18, 2.78), (2.56, 2.26, .20), chamfer=.20, level=1)
    base.box(DARK, (0.0, -.98, 2.08), (.76, .20, .86), .04, level=1)
    base.box(SILVER, (0.0, -1.07, 2.08), (.16, .05, .74), level=0)

    # 2. Telescoping Mid Armored Citadel Tier ('MidCitadel') + Spinning Clockwork Gears!
    mid = m.part('MidCitadel', base, (0.0, .20, 2.84))
    slab(mid, DARK, (0.0, .20, 3.04), (2.26, 2.02, .42), chamfer=.20)
    slab(mid, BONE, (0.0, .20, 3.58), (2.68, 2.24, .88), chamfer=.24, taper=(.92, .92))
    mid.box(LAMP, (0.0, -.90, 3.74), (1.36, .08, .12), level=1)
    mid.rod(DARK, (0.0, -.84, 3.44), (0.0, -.98, 3.44), .32, 14, .28)
    mid.rod(SILVER, (0.0, -.90, 3.44), (0.0, -1.01, 3.44), .27, 14, .25, level=1)
    orb(mid, LAMP, (0.0, -1.00, 3.44), .20, 12)

    # Exposed Spinning Brass Clockwork Gears embedded in the lower dark waist of the citadel!
    for s, tag in ((-1, 'L'), (1, 'R')):
        fg = m.part('HQWaistGear' + tag, mid, (s * .48, -.82, 3.04))
        build_brass_gear(fg, s * .48, -.82, 3.04, .24, .12, axis='y', n_teeth=10)
        fg.motion('idle_loop', 'ry', [(k / 16, s * 180.0 * k / 16) for k in range(17)])
        fg.motion('fire_da_vinci', 'ry', [(k / 16, s * 720.0 * k / 16) for k in range(17)])

        # Shoulder gear pods + COLOSSAL DRAGON ORNITHOPTER WINGS ('HQWingInner/OuterL/R')!
        mid.box(BONE, (s * 1.48, .22, 3.62), (.64, 1.04, .80), .08)
        sg = m.part('HQShoulderGear' + tag, mid, (s * 1.82, .22, 3.62))
        build_brass_gear(sg, s * 1.82, .22, 3.62, .28, .12, axis='x', n_teeth=12)
        sg.motion('idle_loop', 'rx', [(k / 16, -s * 180.0 * k / 16) for k in range(17)])
        sg.motion('fire_da_vinci', 'rx', [(k / 16, -s * 720.0 * k / 16) for k in range(17)])

        w_in, w_out = build_dragon_ornithopter_wing(
            m, mid, side_s=s, root_pos=(s * 1.48, .66, 3.96), sc=1.18, prefix='HQ'
        )
        waves(w_in, 'idle_loop', 'rz', s * 4.0)
        waves(w_out, 'idle_loop', 'rz', s * 5.0)
        w_in.motion('fire_da_vinci', 'rz', [(0.00, 0.0), (.18, -s * 24.0), (.82, -s * 22.0), (1.00, 0.0)])
        w_in.motion('fire_da_vinci', 'ry', [(0.00, 0.0), (.24, -s * 16.0), (.78, -s * 14.0), (1.00, 0.0)])
        w_out.motion('fire_da_vinci', 'rz', [(0.00, 0.0), (.18, -s * 16.0), (.82, -s * 14.0), (1.00, 0.0)])
        for c in ('deploy', 'deploy_da_vinci'):
            w_in.motion(c, 'rz', [(0.00, s * 48.0), (.24, s * 44.0), (.80, -s * 6.0), (1.00, 0.0)])
            w_out.motion(c, 'rz', [(0.00, s * 46.0), (.24, s * 42.0), (.80, -s * 4.0), (1.00, 0.0)])
        for c in ('fold', 'fold_da_vinci'):
            w_in.motion(c, 'rz', [(0.00, 0.0), (.18, s * 10.0), (.78, s * 48.0), (1.00, s * 48.0)])
            w_out.motion(c, 'rz', [(0.00, 0.0), (.18, s * 10.0), (.78, s * 46.0), (1.00, s * 46.0)])

    for c in ('deploy', 'deploy_da_vinci'):
        mid.motion(c, 'z', [(0.00, -.44), (.16, -.40), (.74, .04), (1.00, 0.0)])
    for c in ('fold', 'fold_da_vinci'):
        mid.motion(c, 'z', [(0.00, 0.0), (.24, -.04), (.82, -.44), (1.00, -.44)])

    # 3. Telescoping Renaissance Panoramic Observatory Bridge ('CommandBridge')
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
    slab(bridge, BONE, (0.0, .22, 5.00), (1.84, 1.56, .16), chamfer=.24, taper=(.88, .88))
    slab(bridge, SILVER, (0.0, .22, 5.10), (1.46, 1.22, .08), chamfer=.16, level=1)

    # Twin Spinning Parabolic Radar Dishes flanking the Vitruvian Observatory Crown!
    for s, label, spin_dir in ((-1, 'L', 1), (1, 'R', -1)):
        rx, ry, rz = s * .76, .18, 5.12
        bridge.rod(DARK, (rx, ry, rz - .02), (rx, ry, rz + .14), .11, 10, .09)
        dish = m.part('RadarDish' + label, bridge, (rx, ry, rz + .12))
        dish.rod(STEEL, (rx, ry, rz + .10), (rx, ry, rz + .30), .040, 8, .032)
        dish.rod(DARK, (rx, ry + .05, rz + .35), (rx, ry - .02, rz + .42), .065, 12, .25)
        dish.rod(BONE, (rx, ry - .02, rz + .42), (rx, ry - .13, rz + .50), .27, 12, .24)
        orb(dish, LAMP, (rx, ry - .23, rz + .58), .032, 8, level=0)
        for clip, turns in (('idle_loop', 1), ('fire_ground', 1), ('fire_air', 2),
                            ('fire_da_vinci', 3), ('deploy', 1), ('deploy_da_vinci', 1),
                            ('fold', 1), ('fold_da_vinci', 1)):
            dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    for c in ('deploy', 'deploy_da_vinci'):
        bridge.motion(c, 'z', [(0.00, -.46), (.22, -.44), (.78, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_da_vinci'):
        bridge.motion(c, 'z', [(0.00, 0.0), (.18, -.03), (.76, -.46), (1.00, -.46)])

    # 4. VITRUVIAN OBSERVATORY SHRINE CROWN & GIANT FLOATING ICOSAHEDRON (NO robot head!)
    crown = m.part('VitruvianShrineCrown', bridge, (0.0, .20, 5.14))
    cy_c = .20
    # Stepped octagonal brass clockwork projector pedestal
    crown.rod(DARK, (0.0, cy_c, 5.12), (0.0, cy_c, 5.44), .52, 8, .44)
    crown.rod(SILVER, (0.0, cy_c, 5.32), (0.0, cy_c, 5.48), .46, 8, .40, level=1)
    crown.rod(LAMP, (0.0, cy_c, 5.46), (0.0, cy_c, 5.56), .30, 12, .26)

    # Sweeping Brass Astrolabe & Laurel Projector Cradle Arch framing the floating Vitruvian Orb!
    for s in (-1, 1):
        slab(crown, SILVER, (s * .44, cy_c, 5.64), (.12, .16, .48),
             rot=(0, -s * 34, 0), chamfer=.03)
        slab(crown, BONE, (s * .56, cy_c, 5.96), (.11, .16, .44),
             rot=(0, s * 14, 0), chamfer=.03, taper=(.50, .70))
        slab(crown, TEAM, (s * .38, cy_c - .18, 5.52), (.16, .20, .22),
             rot=(0, -s * 24, 0), chamfer=.03, level=1)
        crown.rod(LAMP, (s * .48, cy_c, 6.08), (s * .28, cy_c, 6.26), .016, 6, .010, level=0)

    # Floating, Rotating Giant Translucent Cyan Vitruvian Icosahedron Sphere ('HQVitruvianOrb')!
    hq_orb = m.part('HQVitruvianOrb', crown, (0.0, cy_c, 6.32))
    build_vitruvian_icosahedron(hq_orb, 0.0, cy_c, 6.32, radius=.56, sc=1.0)
    hq_orb.motion('idle_loop', 'rz', [(k / 16, 360.0 * k / 16) for k in range(17)])
    hq_orb.motion('idle_loop', 'ry', [(k / 16, 180.0 * k / 16) for k in range(17)])
    hq_orb.motion('fire_da_vinci', 'rz', [(k / 16, 720.0 * k / 16) for k in range(17)])
    hq_orb.motion('fire_da_vinci', 'ry', [(k / 16, 360.0 * k / 16) for k in range(17)])
    hq_orb.motion('fire_da_vinci', 'z', [(0.00, 0.0), (.18, .48), (.82, .52), (1.00, 0.0)])

    build_antenna(m, bridge, (-.56, .58, 5.14), height=1.34, label='0', beacon=True, sway_deg=2.8)
    build_antenna(m, bridge, ( .56, .58, 5.14), height=.84, label='1', beacon=False, sway_deg=2.4)

    waves(crown, 'idle_loop', 'z', .028)
    crown.motion('fire_da_vinci', 'z', [(0.00, 0.0), (.16, .34), (.82, .38), (1.00, 0.0)])
    for c in ('deploy', 'deploy_da_vinci'):
        crown.motion(c, 'z', [(0.00, -.52), (.26, -.48), (.82, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_da_vinci'):
        crown.motion(c, 'z', [(0.00, 0.0), (.16, -.03), (.74, -.52), (1.00, -.52)])

    # Exact Godot Commander Skill Origin centered on the Floating Vitruvian Sphere!
    m.part('VitruvianDomeOrigin', hq_orb, (0.0, cy_c, 6.92))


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
        for c in ('deploy', 'deploy_da_vinci'):
            tur.motion(c, 'rz', [(0.00, -s * 24.0), (.75, 0.0), (1.00, 0.0)])
        for c in ('fold', 'fold_da_vinci'):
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
        for c in ('deploy', 'deploy_da_vinci'):
            tur.motion(c, 'z', [(0.00, -.24), (.20, -.22), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_da_vinci'):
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
# Main Da Vinci Command HQ Assembly
# ---------------------------------------------------------------------------

def build_hq_da_vinci(lod):
    m = Model('DaVinciCommandHQ', 74, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_hq_base_and_walls(m, base, lod)
    build_hq_citadel_and_davinci_crown(m, base)
    build_hq_defense_turrets(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='hq_da_vinci',
        build_fn=build_hq_da_vinci,
        theme=DAVINCI_THEME,
        accent_cfg=DAVINCI_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.8,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )