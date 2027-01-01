"""Standalone Command Headquarters: Tổng Hành Dinh King Arthur (Pure Camelot Crown & Excalibur HQ).
100% Pure Royal Camelot Emblem Monument atop the Command Bridge (ZERO Titan head/face!):
  - Crowned by 'CamelotExcaliburCrown': gilded octagonal stone-altar ringed by a Monumental
    8-Prong Royal Gold Sovereign Crown framing a colossal skyward Excalibur Plasma Greatsword
    Spire ('ExcaliburSpire' -> 'CamelotJudgmentOrigin')!
  - Mid-Citadel flanks carry Sculpted White Royal Lion Reliefs on the front shoulder faces,
    Twin Spinning Translucent Cyan Round Table Aegis Discs ('HQAegisDiscL/R') on the outer
    flanks, and Twin Skyward Plasma Sword Pylons ('HQBladePylonL/R') matching the Arthur HQ art!
  - Perimeter fortified with 2 Front Dual-Barrel Ground Turrets ('TurretFL/R') and 2 Mid-Tier
    Quad-Barrel (2x2) Heavy Defense Batteries ('MidTurretL/R').
  - Exact Commander Skill Clip: 'fire_king_arthur' (matches JSON "hq_anim_clip":
    "fire_king_arthur") — elevates & spins the giant Excalibur Spire skyward, surges both
    shoulder plasma blade pylons & spins both Round Table Aegis Discs rapidly to summon
    Judgment of Camelot!
  - Full Telescoping Transform Clips: 'deploy' / 'deploy_king_arthur' & 'fold' / 'fold_king_arthur'.
Uses shared modules from unit_core.py + Excalibur/Lion/Aegis builders from titan_king_arthur.py.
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
from titan_king_arthur import (
    ARTHUR_THEME, ARTHUR_PLASMA,
    build_excalibur_sword, build_royal_lion_relief,
    build_round_table_holo_ring,
)

REF_IMAGE = 'Gemini_Generated_Image_f5c1d7550d43a22d.png'

# Exact clip name matching JSON commander_skill.hq_anim_clip = "fire_king_arthur"
EXTRA_CLIPS = {
    'fire_king_arthur': (236, 48),
    'deploy_king_arthur': (292, 36),
    'fold_king_arthur': (336, 36),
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
            base.rod(SILVER, (wx, wy, 2.34), (wx, wy, 2.76), .026, 6, .012, level=1)

    m.part('SpawnPoint', base, (0.0, -2.36, .44))
    m.part('DeployExit', base, (0.0, -3.75, .05))


# ---------------------------------------------------------------------------
# 2. Camelot Citadel, Flank Aegis Discs, Blade Pylons & Pure Excalibur Crown
# ---------------------------------------------------------------------------

def build_hq_citadel_and_arthur_crown(m, base):
    """Build Camelot HQ citadel with Lion Bastions, Aegis Discs, Blade Pylons & Excalibur Crown."""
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
    mid.rod(DARK,   (0.0, -.84, 3.44), (0.0, -.98, 3.44), .34, 14, .30)
    mid.rod(SILVER, (0.0, -.90, 3.44), (0.0, -1.01, 3.44), .28, 14, .25, level=1)
    orb(mid, LAMP,  (0.0, -1.00, 3.44), .21, 12)

    # Flanking Lion Bastions + SPINNING HOLO AEGIS DISCS + TWIN SKYWARD PLASMA SWORD PYLONS!
    for s, tag in ((-1, 'L'), (1, 'R')):
        mid.box(BONE, (s * 1.48, .22, 3.62), (.64, 1.04, .80), .08)
        mid.rod(DARK, (s * 1.78, .22, 3.62), (s * 1.92, .22, 3.62), .22, 12, .20, level=1)
        # Sculpted White Royal Lion Relief embossed on each front shoulder bastion (HQ Art!)
        build_royal_lion_relief(mid, (s * 1.48, -.32, 3.62), forward_dir=(0.0, -1.0, 0.0),
                                up_dir=(0.0, 0.0, 1.0), sc=.84, mat_main=BONE, mat_trim=SILVER)

        # Spinning Translucent Cyan Holographic Round Table Aegis Disc on each outer flank!
        disc = m.part('HQAegisDisc' + tag, mid, (s * 1.98, .22, 3.62))
        build_round_table_holo_ring(disc, s * 1.98, .22, 3.62, normal_dir=(s, 0.0, 0.0),
                                    radius=.86, sc=1.0)
        disc.motion('idle_loop', 'rx', [(k / 16, s * 180.0 * k / 16) for k in range(17)])
        disc.motion('fire_king_arthur', 'rx', [(k / 16, s * 720.0 * k / 16) for k in range(17)])

        # Skyward Plasma Sword Pylon rising above each shoulder bastion (Exact HQ Art Match!)
        px_b, py_b, pz_b = s * 1.46, .22, 4.02
        pylon = m.part('HQBladePylon' + tag, mid, (px_b, py_b, pz_b))
        pylon.rod(DARK,   (px_b, py_b, pz_b), (px_b, py_b, pz_b + .28), .22, 8, .18)
        pylon.rod(SILVER, (px_b, py_b, pz_b + .18), (px_b, py_b, pz_b + .34), .24, 8, .20, level=1)
        build_excalibur_sword(
            pylon, Vector((px_b, py_b, pz_b + .26)), Vector((0.0, 0.0, 1.0)),
            edge_hint=(0.0, -1.0, 0.0), sc=.58, with_hand=False
        )
        waves(pylon, 'idle_loop', 'z', .022)
        pylon.motion('fire_king_arthur', 'z', [(0.00, 0.0), (.18, .38), (.82, .42), (1.00, 0.0)])
        for c in ('deploy', 'deploy_king_arthur'):
            pylon.motion(c, 'z', [(0.00, -.32), (.22, -.28), (.78, .03), (1.00, 0.0)])
        for c in ('fold', 'fold_king_arthur'):
            pylon.motion(c, 'z', [(0.00, 0.0), (.20, -.03), (.78, -.32), (1.00, -.32)])

    for c in ('deploy', 'deploy_king_arthur'):
        mid.motion(c, 'z', [(0.00, -.44), (.16, -.40), (.74, .04), (1.00, 0.0)])
    for c in ('fold', 'fold_king_arthur'):
        mid.motion(c, 'z', [(0.00, 0.0), (.24, -.04), (.82, -.44), (1.00, -.44)])

    # 3. Telescoping Panoramic Camelot Sovereign Command Bridge ('CommandBridge')
    bridge = m.part('CommandBridge', mid, (0.0, .22, 4.00))
    slab(bridge, DARK, (0.0, .22, 4.18), (1.78, 1.56, .34), chamfer=.20)
    slab(bridge, BONE, (0.0, .22, 4.42), (1.98, 1.72, .22), chamfer=.26, taper=(1.06, 1.06))
    slab(bridge, INK,  (0.0, .22, 4.66), (1.94, 1.68, .28), chamfer=.26)
    slab(bridge, LAMP, (0.0, .22, 4.66), (1.98, 1.72, .21), chamfer=.26)
    slab(bridge, BONE, (0.0, -.68, 4.66), (.24, .18, .32), rot=(12, 0, 0), chamfer=.04)
    for sx_m in (-.54, .54):
        bridge.box(DARK, (sx_m, -.64, 4.66), (.09, .08, .30), level=1)
        bridge.box(DARK, (sx_m, 1.08, 4.66), (.09, .08, .30), level=1)

    slab(bridge, TEAM,   (0.0, .22, 4.86), (2.10, 1.82, .18), chamfer=.28, taper=(.94, .94))
    slab(bridge, BONE,   (0.0, .22, 5.00), (1.88, 1.60, .16), chamfer=.24, taper=(.88, .88))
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
                            ('fire_king_arthur', 3), ('deploy', 1), ('deploy_king_arthur', 1),
                            ('fold', 1), ('fold_king_arthur', 1)):
            dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    for c in ('deploy', 'deploy_king_arthur'):
        bridge.motion(c, 'z', [(0.00, -.46), (.22, -.44), (.78, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_king_arthur'):
        bridge.motion(c, 'z', [(0.00, 0.0), (.18, -.03), (.76, -.46), (1.00, -.46)])

    # 4. PURE ROYAL CAMELOT CROWN & EXCALIBUR SPIRE MONUMENT ('CamelotExcaliburCrown' — ZERO head!)
    cy_c = .22
    crown = m.part('CamelotExcaliburCrown', bridge, (0.0, cy_c, 5.14))

    # Octagonal white-and-gold "Sword in the Stone" Camelot altar
    crown.rod(DARK,   (0.0, cy_c, 5.12), (0.0, cy_c, 5.54), .60, 8, .50)
    crown.rod(BONE,   (0.0, cy_c, 5.18), (0.0, cy_c, 5.50), .56, 8, .48)
    crown.rod(SILVER, (0.0, cy_c, 5.44), (0.0, cy_c, 5.66), .58, 16, .62)
    crown.rod(LAMP,   (0.0, cy_c, 5.56), (0.0, cy_c, 5.68), .40, 14, .36)

    # Monumental 8-Prong Royal Gold Sovereign Crown encircling the altar rim (pure royal emblem!)
    for k in range(8):
        ang = k * (2 * pi / 8)
        is_maj = (k % 2 == 0)
        p0 = Vector((.54 * cos(ang), cy_c + .54 * sin(ang), 5.58))
        p1 = Vector((.64 * cos(ang), cy_c + .64 * sin(ang), 5.58 + (.64 if is_maj else .42)))
        crown.rod(SILVER, tuple(p0), tuple(p1), (.085 if is_maj else .058), 6, .016)
        if is_maj:
            orb(crown, LAMP, tuple(p0.lerp(p1, .30) + Vector((.04 * cos(ang), .04 * sin(ang), 0))),
                .048, 8, level=0)

    # COLOSSAL SKYWARD EXCALIBUR PLASMA GREATSWORD SPIRE ('ExcaliburSpire' -> 'CamelotJudgmentOrigin')!
    spire = m.part('ExcaliburSpire', crown, (0.0, cy_c, 5.56))
    p_sp_tip, _ = build_excalibur_sword(
        spire, Vector((0.0, cy_c, 5.68)), Vector((0.0, 0.0, 1.0)),
        edge_hint=(1.0, 0.0, 0.0), sc=.94, with_hand=False
    )
    waves(spire, 'idle_loop', 'z', .032)
    spire.motion('fire_king_arthur', 'z', [(0.00, 0.0), (.18, .58), (.82, .62), (1.00, 0.0)])
    spire.motion('fire_king_arthur', 'rz', [(k / 16, 360.0 * k / 16) for k in range(17)])

    build_antenna(m, bridge, (-.64, .76, 5.14), height=1.54, label='0', beacon=True, sway_deg=2.8)
    build_antenna(m, bridge, ( .64, .76, 5.14), height=1.04, label='1', beacon=False, sway_deg=2.4)

    for c in ('deploy', 'deploy_king_arthur'):
        crown.motion(c, 'z', [(0.00, -.52), (.26, -.48), (.82, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_king_arthur'):
        crown.motion(c, 'z', [(0.00, 0.0), (.16, -.03), (.74, -.52), (1.00, -.52)])

    # Exact Godot Commander Skill Origin at the Skyward Excalibur Spire Apex!
    m.part('CamelotJudgmentOrigin', spire, tuple(p_sp_tip + Vector((0.0, 0.0, .06))))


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
        for c in ('deploy', 'deploy_king_arthur'):
            tur.motion(c, 'rz', [(0.00, -s * 24.0), (.75, 0.0), (1.00, 0.0)])
        for c in ('fold', 'fold_king_arthur'):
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
        for c in ('deploy', 'deploy_king_arthur'):
            tur.motion(c, 'z', [(0.00, -.24), (.20, -.22), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_king_arthur'):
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
# Main King Arthur Command HQ Assembly
# ---------------------------------------------------------------------------

def build_hq_king_arthur(lod):
    m = Model('KingArthurCommandHQ', 91, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_hq_base_and_walls(m, base, lod)
    build_hq_citadel_and_arthur_crown(m, base)
    build_hq_defense_turrets(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='hq_king_arthur',
        build_fn=build_hq_king_arthur,
        theme=ARTHUR_THEME,
        accent_cfg=ARTHUR_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.8,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )