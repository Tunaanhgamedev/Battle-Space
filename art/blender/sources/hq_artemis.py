"""Standalone Command Headquarters: Tổng Hành Dinh Artemis (Lunar Huntress Command HQ).
Architectural Lunar Sanctuary identity on the Command Bridge (NO literal robot head on roof!):
  - Crowned by 'LunarShrineCrown': monumental radiant Silver & Cyan Lunar Crescent Monument
    cradling a skyward translucent cyan Lunar Rail-Arrow Spire ('SilverVolleyOrigin') atop
    the panoramic Command Bridge.
  - Mid-Citadel front features Artemis's glowing cyan Crescent Core; outer shoulders mount
    Twin Circular Lunar Disc Emitters ('HQLunarDiscL/R') & Twin Elevated 6-Tube Silver Volley
    Arrow/Missile Pods ('VolleyPodL/R') matching the Artemis HQ concept art!
  - Perimeter fortified with 2 Front Dual-Barrel Ground Turrets ('TurretFL/R') and 2 Mid-Tier
    Quad-Barrel (2x2) Heavy Defense Batteries ('MidTurretL/R').
  - Exact Commander Skill Clip: 'fire_artemis' (matches JSON "hq_anim_clip": "fire_artemis")
    — elevates LunarShrineCrown skyward, pitches both 6-tube Volley Pods to -48° and fires
    alternating rapid sky-volley recoils to call down the 6s Silver Volley cyan arrow rain!
  - Full Telescoping Transform Clips: 'deploy' / 'deploy_artemis' & 'fold' / 'fold_artemis'.
Uses shared modules & Blender 5 exporter from unit_core.py + shared crescent from titan_artemis.py.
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
from titan_artemis import (
    ARTEMIS_THEME, ARTEMIS_PLASMA,
    build_lunar_crescent, build_energy_arrow,
)

REF_IMAGE = 'Gemini_Generated_Image_f7a4d00f49359ec4 (3).png'

# Exact clip name matching JSON commander_skill.hq_anim_clip = "fire_artemis"
EXTRA_CLIPS = {
    'fire_artemis': (236, 48),
    'deploy_artemis': (292, 36),
    'fold_artemis': (336, 36),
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
# 2. Telescoping Citadel, Lunar Discs, 6-Tube Volley Pods & Crescent Crown
# ---------------------------------------------------------------------------

def build_hq_citadel_and_artemis_crown(m, base):
    """Build telescoping HQ citadel with Lunar Discs, Twin 6-Tube Volley Pods & Crescent Crown."""
    # 1. Stationary Lower Citadel Pedestal (z = 1.62..2.84)
    slab(base, BONE, (0.0, .18, 2.22), (2.76, 2.44, 1.24), chamfer=.24, taper=(.92, .92))
    slab(base, TEAM, (0.0, .18, 2.78), (2.56, 2.26, .20), chamfer=.20, level=1)
    base.box(DARK, (0.0, -.98, 2.08), (.76, .20, .86), .04, level=1)
    base.box(SILVER, (0.0, -1.07, 2.08), (.16, .05, .74), level=0)

    # 2. Telescoping Mid Armored Citadel Tier ('MidCitadel') with Front Crescent Moon Core!
    mid = m.part('MidCitadel', base, (0.0, .20, 2.84))
    slab(mid, DARK, (0.0, .20, 3.04), (2.26, 2.02, .42), chamfer=.20)
    slab(mid, BONE, (0.0, .20, 3.58), (2.68, 2.24, .88), chamfer=.24, taper=(.92, .92))
    mid.box(LAMP, (0.0, -.90, 3.74), (1.36, .08, .12), level=1)
    # Recessed dark lunar basin framing a bold glowing Crescent Moon Core (matches HQ concept art!)
    mid.rod(DARK, (0.0, -.84, 3.44), (0.0, -.99, 3.44), .36, 16, .34)
    build_lunar_crescent(mid, 0.0, -.99, 3.46, r_out=.24, thick=.058, sc=1.0, mat=LAMP)

    # Flanking Shoulder Pods + TWIN LUNAR DISCS ('HQLunarDiscL/R') + TWIN 6-TUBE VOLLEY PODS!
    for s, tag, is_first in ((-1, 'L', True), (1, 'R', False)):
        mid.box(BONE, (s * 1.48, .22, 3.62), (.64, 1.04, .80), .08)
        mid.rod(DARK, (s * 1.78, .22, 3.62), (s * 1.90, .22, 3.62), .24, 12, .22, level=1)

        # Circular Spinning Lunar Disc Stabilizer & Energy Shield Ring on outer flank (HQ concept!)
        disc = m.part('HQLunarDisc' + tag, mid, (s * 1.96, .22, 3.62))
        disc.rod(BONE, (s * 1.90, .22, 3.62), (s * 2.00, .22, 3.62), .68, 16, .66)
        disc.rod(ACCENT, (s * 1.94, .22, 3.62), (s * 2.03, .22, 3.62), .56, 16, .56)
        disc.rod(DARK, (s * 1.96, .22, 3.62), (s * 2.05, .22, 3.62), .34, 12, .34, level=1)
        orb(disc, LAMP, (s * 2.04, .22, 3.62), .18, 10)
        for k in range(4):
            ang = k * (pi / 2)
            disc.rod(STEEL, (s * 1.98, .22 + .32 * cos(ang), 3.62 + .32 * sin(ang)),
                     (s * 1.98, .22 + .82 * cos(ang), 3.62 + .82 * sin(ang)),
                     .055, 6, .042, level=1)
        disc.motion('idle_loop', 'rx', [(k / 16, s * 180.0 * k / 16) for k in range(17)])
        disc.motion('fire_artemis', 'rx', [(k / 16, s * 720.0 * k / 16) for k in range(17)])

        # Elevated 6-Tube (3x2) Silver Volley Plasma Arrow/Missile Pod atop each shoulder!
        px_p, py_p, pz_p = s * 1.46, .20, 4.24
        mid.rod(DARK, (px_p, py_p, 4.00), (px_p, py_p, pz_p), .24, 10, .22)
        pod = m.part('VolleyPod' + tag, mid, (px_p, py_p, pz_p))
        slab(pod, BONE, (px_p, py_p, pz_p + .20), (.78, .86, .50), chamfer=.08)
        slab(pod, TEAM, (px_p, py_p + .04, pz_p + .42), (.68, .72, .10), chamfer=.03, level=1)
        pod.box(DARK, (px_p, py_p - .41, pz_p + .20), (.68, .06, .38), .02, level=1)
        for dx_t in (-.20, 0.0, .20):
            for dz_t in (-.09, .09):
                pod.rod(DARK, (px_p + dx_t, py_p - .38, pz_p + .20 + dz_t),
                        (px_p + dx_t, py_p - .48, pz_p + .20 + dz_t), .062, 8, .056, level=1)
                pod.rod(LAMP, (px_p + dx_t, py_p - .45, pz_p + .20 + dz_t),
                        (px_p + dx_t, py_p - .50, pz_p + .20 + dz_t), .038, 6, .030, level=0)

        m.part('VolleyMuzzle' + tag, pod, (px_p, py_p - .54, pz_p + .20))

        # Elevate skyward (-48°) & pulse in 'fire_artemis' (Silver Volley)!
        pod.motion('fire_artemis', 'rx', [(0.00, 0.0), (.12, -48.0), (.86, -48.0), (1.00, 0.0)])
        pod.motion('fire_air', 'rx', [(0.00, 0.0), (.16, -34.0), (.78, -34.0), (1.00, 0.0)])
        if is_first:
            vp_y = [(0.00, 0.0), (.16, 0.0), (.22, .16), (.34, .02), (.48, 0.0), (.54, .16), (.66, .02), (1.00, 0.0)]
        else:
            vp_y = [(0.00, 0.0), (.32, 0.0), (.38, .16), (.50, .02), (.64, 0.0), (.70, .16), (.82, .02), (1.00, 0.0)]
        pod.motion('fire_artemis', 'y', vp_y)
        for c in ('deploy', 'deploy_artemis'):
            pod.motion(c, 'z', [(0.00, -.26), (.22, -.24), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_artemis'):
            pod.motion(c, 'z', [(0.00, 0.0), (.20, -.02), (.78, -.26), (1.00, -.26)])

    for c in ('deploy', 'deploy_artemis'):
        mid.motion(c, 'z', [(0.00, -.44), (.16, -.40), (.74, .04), (1.00, 0.0)])
    for c in ('fold', 'fold_artemis'):
        mid.motion(c, 'z', [(0.00, 0.0), (.24, -.04), (.82, -.44), (1.00, -.44)])

    # 3. Telescoping Panoramic Lunar Sanctuary Command Bridge ('CommandBridge')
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

    # Twin Spinning Parabolic Tracking Radar Dishes flanking the Lunar Shrine Crown!
    for s, label, spin_dir in ((-1, 'L', 1), (1, 'R', -1)):
        rx, ry, rz = s * .74, .18, 5.12
        bridge.rod(DARK, (rx, ry, rz - .02), (rx, ry, rz + .14), .11, 10, .09)
        dish = m.part('RadarDish' + label, bridge, (rx, ry, rz + .12))
        dish.rod(STEEL, (rx, ry, rz + .10), (rx, ry, rz + .30), .040, 8, .032)
        dish.rod(DARK, (rx, ry + .05, rz + .35), (rx, ry - .02, rz + .42), .065, 12, .25)
        dish.rod(BONE, (rx, ry - .02, rz + .42), (rx, ry - .13, rz + .50), .27, 12, .24)
        orb(dish, LAMP, (rx, ry - .23, rz + .58), .032, 8, level=0)
        for clip, turns in (('idle_loop', 1), ('fire_ground', 1), ('fire_air', 2),
                            ('fire_artemis', 3), ('deploy', 1), ('deploy_artemis', 1),
                            ('fold', 1), ('fold_artemis', 1)):
            dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    for c in ('deploy', 'deploy_artemis'):
        bridge.motion(c, 'z', [(0.00, -.46), (.22, -.44), (.78, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_artemis'):
        bridge.motion(c, 'z', [(0.00, 0.0), (.18, -.03), (.76, -.46), (1.00, -.46)])

    # 4. LUNAR CRESCENT SANCTUARY CROWN ('LunarShrineCrown' — Architectural Crescent + Rail-Arrow, NO head!)
    crown = m.part('LunarShrineCrown', bridge, (0.0, .20, 5.14))
    cy_c = .20
    # Stepped octagonal white-and-silver sanctuary altar
    crown.rod(DARK, (0.0, cy_c, 5.12), (0.0, cy_c, 5.42), .50, 8, .42)
    crown.rod(SILVER, (0.0, cy_c, 5.30), (0.0, cy_c, 5.44), .44, 8, .38, level=1)
    # Sweeping ceramic-white architectural huntress hood-arch framing the Lunar Crescent!
    for s in (-1, 1):
        slab(crown, BONE, (s * .46, cy_c + .08, 5.66), (.16, .42, .48),
             rot=(-14, -s * 24, 0), chamfer=.06, taper=(.66, .76))
        slab(crown, TEAM, (s * .40, cy_c + .04, 5.64), (.10, .34, .38),
             rot=(-14, -s * 24, 0), chamfer=.04, level=1)

    # Monumental Radiant Cyan & Silver Lunar Crescent Cradle on Bridge Roof!
    build_lunar_crescent(crown, 0.0, cy_c - .08, 6.06, r_out=.58, thick=.095, sc=1.0, mat=LAMP)
    build_lunar_crescent(crown, 0.0, cy_c + .04, 6.06, r_out=.62, thick=.075, sc=1.0, mat=SILVER)

    # Central Skyward Glowing Lunar Rail-Arrow Spire rising cleanly through the Crescent!
    build_energy_arrow(crown, 0.0, cy_c, 6.26, Vector((0.0, 0.0, 1.0)), length=1.78, sc=1.08)

    build_antenna(m, bridge, (-.56, .58, 5.14), height=1.32, label='0', beacon=True, sway_deg=2.8)
    build_antenna(m, bridge, ( .56, .58, 5.14), height=.84, label='1', beacon=False, sway_deg=2.4)

    waves(crown, 'idle_loop', 'z', .028)
    crown.motion('fire_artemis', 'z', [(0.00, 0.0), (.16, .44), (.82, .48), (1.00, 0.0)])
    for c in ('deploy', 'deploy_artemis'):
        crown.motion(c, 'z', [(0.00, -.52), (.26, -.48), (.82, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_artemis'):
        crown.motion(c, 'z', [(0.00, 0.0), (.16, -.03), (.74, -.52), (1.00, -.52)])

    # Exact Godot Commander Skill Origin at the Lunar Rail-Arrow Spire Apex!
    m.part('SilverVolleyOrigin', crown, (0.0, cy_c, 7.26))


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
        for c in ('deploy', 'deploy_artemis'):
            tur.motion(c, 'rz', [(0.00, -s * 24.0), (.75, 0.0), (1.00, 0.0)])
        for c in ('fold', 'fold_artemis'):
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
        for c in ('deploy', 'deploy_artemis'):
            tur.motion(c, 'z', [(0.00, -.24), (.20, -.22), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_artemis'):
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
# Main Artemis Command HQ Assembly
# ---------------------------------------------------------------------------

def build_hq_artemis(lod):
    m = Model('ArtemisCommandHQ', 76, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_hq_base_and_walls(m, base, lod)
    build_hq_citadel_and_artemis_crown(m, base)
    build_hq_defense_turrets(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='hq_artemis',
        build_fn=build_hq_artemis,
        theme=ARTEMIS_THEME,
        accent_cfg=ARTEMIS_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.8,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )