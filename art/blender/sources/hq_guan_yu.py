"""Standalone Command Headquarters: Tổng Hành Dinh Quan Vũ (Pure War Saint Dragon Emblem HQ).
100% Pure War Saint Monument atop the Command Bridge (ZERO literal human face on roof!):
  - Crowned by 'WarSaintGlaiveCrown': gilded imperial octagonal shrine flanked by golden
    dragon-crest wing arches, 2 long continuously fluttering royal-blue War Saint ribbons
    ('HQRibbonA/B'), and a colossal skyward Green Dragon Crescent Blade Spire
    ('GuandaoSpire' -> 'WarSaintDropOrigin')!
  - Mid-Citadel flanks carry Twin Colossal Roaring Mechanical Eastern Dragon Heads
    ('HQDragonL/R') surging outward from the fortress shoulders — exact match to the Guan Yu HQ art!
  - Perimeter fortified with 2 Front Dual-Barrel Ground Turrets ('TurretFL/R') and 2 Mid-Tier
    Quad-Barrel (2x2) Heavy Defense Batteries ('MidTurretL/R').
  - Exact Commander Skill Clip: 'fire_guan_yu' (matches JSON "hq_anim_clip": "fire_guan_yu")
    — elevates & spins the giant Green Dragon Glaive Spire skyward, whips both royal-blue
    War Saint ribbons, and flares both flank Dragon Heads to summon Võ Thánh Hàng Lâm!
  - Full Telescoping Transform Clips: 'deploy' / 'deploy_guan_yu' & 'fold' / 'fold_guan_yu'.
Uses shared modules from unit_core.py + Dragon Head & Guandao builders from titan_guan_yu.py.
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
from titan_guan_yu import (
    GUAN_THEME, GUAN_PLASMA,
    ribbon_wave, _ribbon_strip,
    build_dragon_head, build_guandao_glaive,
)

REF_IMAGE = 'Gemini_Generated_Image_f5c1d7550d43a22d (6).png'

# Exact clip name matching JSON commander_skill.hq_anim_clip = "fire_guan_yu"
EXTRA_CLIPS = {
    'fire_guan_yu': (236, 48),
    'deploy_guan_yu': (292, 36),
    'fold_guan_yu': (336, 36),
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
# 2. Citadel, Twin Flank Dragon Heads & Pure War-Saint Guandao Emblem Crown
# ---------------------------------------------------------------------------

def build_hq_citadel_and_guan_crown(m, base):
    """Build telescoping HQ citadel with Twin Flank Dragon Heads & Pure Guandao Emblem Crown."""
    # 1. Stationary Lower Citadel Pedestal (z = 1.62..2.84) with gilded imperial scale bands
    slab(base, BONE, (0.0, .18, 2.22), (2.76, 2.44, 1.24), chamfer=.24, taper=(.92, .92))
    for zl in (1.92, 2.24, 2.56):
        slab(base, SILVER, (0.0, .18, zl), (2.74 - (zl - 1.92) * .18, 2.42 - (zl - 1.92) * .16, .05),
             chamfer=.22, level=1)
    slab(base, TEAM, (0.0, .18, 2.78), (2.56, 2.26, .20), chamfer=.20, level=1)
    base.box(DARK, (0.0, -.98, 2.08), (.76, .20, .86), .04, level=1)
    base.box(SILVER, (0.0, -1.07, 2.08), (.16, .05, .74), level=0)

    # 2. Telescoping Mid Armored Citadel Tier ('MidCitadel') + TWIN ROARING FLANK DRAGONS!
    mid = m.part('MidCitadel', base, (0.0, .20, 2.84))
    slab(mid, DARK, (0.0, .20, 3.04), (2.26, 2.02, .42), chamfer=.20)
    slab(mid, BONE, (0.0, .20, 3.58), (2.68, 2.24, .88), chamfer=.24, taper=(.92, .92))
    mid.box(LAMP, (0.0, -.90, 3.74), (1.36, .08, .12), level=1)
    mid.rod(DARK, (0.0, -.84, 3.44), (0.0, -.98, 3.44), .34, 14, .30)
    mid.rod(SILVER, (0.0, -.90, 3.44), (0.0, -1.01, 3.44), .28, 14, .25, level=1)
    orb(mid, LAMP, (0.0, -1.00, 3.44), .21, 12)

    # Flanking Shoulder Housings + TWIN COLOSSAL ROARING EASTERN DRAGON HEADS (HQ Art!)
    for s, tag in ((-1, 'L'), (1, 'R')):
        mid.box(BONE, (s * 1.48, .22, 3.62), (.64, 1.04, .80), .08)
        mid.rod(DARK, (s * 1.48, -.28, 3.62), (s * 1.48, -.38, 3.62), .22, 12, .20, level=1)
        orb(mid, LAMP, (s * 1.48, -.38, 3.62), .12, 10)

        drg_p = (s * 1.88, .16, 3.92)
        drg = m.part('HQDragon' + tag, mid, drg_p)
        build_dragon_head(
            drg, drg_p, forward_dir=(s * .92, -.38, .08), up_dir=(0.0, 0.0, 1.0),
            sc=1.65, mat_main=BONE, mat_horn=SILVER, open_jaw=True
        )
        # Blazing cyan dragon breath core inside each fortress dragon's roaring jaws!
        orb(drg, LAMP, (s * 2.26, .00, 3.94), .14, 8, level=0)
        waves(drg, 'idle_loop', 'rz', s * 3.0)
        drg.motion('fire_guan_yu', 'rz', [(0.00, 0.0), (.18, -s * 14.0), (.82, -s * 14.0), (1.00, 0.0)])
        drg.motion('fire_guan_yu', 'x', [(0.00, 0.0), (.18, s * .18), (.82, s * .20), (1.00, 0.0)])
        for c in ('deploy', 'deploy_guan_yu'):
            drg.motion(c, 'z', [(0.00, -.32), (.22, -.28), (.78, .04), (1.00, 0.0)])
        for c in ('fold', 'fold_guan_yu'):
            drg.motion(c, 'z', [(0.00, 0.0), (.20, -.04), (.78, -.32), (1.00, -.32)])

    for c in ('deploy', 'deploy_guan_yu'):
        mid.motion(c, 'z', [(0.00, -.44), (.16, -.40), (.74, .04), (1.00, 0.0)])
    for c in ('fold', 'fold_guan_yu'):
        mid.motion(c, 'z', [(0.00, 0.0), (.24, -.04), (.82, -.44), (1.00, -.44)])

    # 3. Telescoping Panoramic War Saint Command Bridge ('CommandBridge')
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

    # Twin Spinning Parabolic Tactical Radar Dishes at front bridge corners
    for s, label, spin_dir in ((-1, 'L', 1), (1, 'R', -1)):
        rx, ry, rz = s * .84, -.26, 5.12
        bridge.rod(DARK, (rx, ry, rz - .02), (rx, ry, rz + .14), .11, 10, .09)
        dish = m.part('RadarDish' + label, bridge, (rx, ry, rz + .12))
        dish.rod(STEEL, (rx, ry, rz + .10), (rx, ry, rz + .30), .040, 8, .032)
        dish.rod(DARK, (rx, ry + .05, rz + .35), (rx, ry - .02, rz + .42), .065, 12, .25)
        dish.rod(BONE, (rx, ry - .02, rz + .42), (rx, ry - .13, rz + .50), .27, 12, .24)
        orb(dish, LAMP, (rx, ry - .23, rz + .58), .032, 8, level=0)
        for clip, turns in (('idle_loop', 1), ('fire_ground', 1), ('fire_air', 2),
                            ('fire_guan_yu', 3), ('deploy', 1), ('deploy_guan_yu', 1),
                            ('fold', 1), ('fold_guan_yu', 1)):
            dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    for c in ('deploy', 'deploy_guan_yu'):
        bridge.motion(c, 'z', [(0.00, -.46), (.22, -.44), (.78, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_guan_yu'):
        bridge.motion(c, 'z', [(0.00, 0.0), (.18, -.03), (.76, -.46), (1.00, -.46)])

    # 4. PURE WAR SAINT GUANDAO EMBLEM MONUMENT ('WarSaintGlaiveCrown' — ZERO literal face!)
    # Gilded octagonal shrine + Golden Dragon-Crest Arches + 2 Flowing Blue Ribbons + Giant Guandao!
    cy_c = .22
    crown = m.part('WarSaintGlaiveCrown', bridge, (0.0, cy_c, 5.14))

    crown.rod(DARK, (0.0, cy_c, 5.12), (0.0, cy_c, 5.52), .56, 8, .48)
    crown.rod(SILVER, (0.0, cy_c, 5.34), (0.0, cy_c, 5.52), .50, 8, .44, level=1)
    crown.rod(LAMP, (0.0, cy_c, 5.50), (0.0, cy_c, 5.60), .36, 12, .32)

    # Golden Dragon-Wing Crest Arch & Front Golden Dragon Medallion Emblem!
    for s in (-1, 1):
        slab(crown, SILVER, (s * .46, cy_c, 5.84), (.14, .22, .72),
             rot=(0, -s * 26, 0), chamfer=.04, taper=(.50, .74))
        slab(crown, BONE, (s * .58, cy_c, 6.28), (.12, .18, .54),
             rot=(0, s * 12, 0), chamfer=.04, taper=(.34, .64))
        slab(crown, TEAM, (s * .38, cy_c - .18, 5.66), (.16, .20, .28),
             rot=(0, -s * 20, 0), chamfer=.03, level=1)
    build_dragon_head(crown, (0.0, cy_c - .44, 5.56), forward_dir=(0.0, -1.0, .06),
                      up_dir=(0.0, 0.0, 1.0), sc=.68, mat_main=SILVER, mat_horn=SILVER, open_jaw=True)

    # 2 Long Continuously Fluttering Royal-Blue War Saint Ribbons streaming off the Shrine!
    e_z = Vector((0.0, 0.0, 1.0))
    hq_rib_clips = [
        ('idle_loop', 1, 8.0, 14.0, 20.0), ('fire_ground', 1, 11.0, 18.0, 25.0),
        ('fire_air', 1, 11.0, 18.0, 25.0), ('fire_guan_yu', 3, 18.0, 28.0, 38.0),
        ('deploy', 1, 10.0, 16.0, 22.0), ('deploy_guan_yu', 1, 10.0, 16.0, 22.0),
        ('fold', 1, 7.0, 11.0, 16.0), ('fold_guan_yu', 1, 7.0, 11.0, 16.0),
    ]
    for idx_r, (r_tag, ox, oz, dz1, dz2, lat) in enumerate((
        ('A', -.18, 6.12, .22, .34, -.16),
        ('B',  .18, 6.06, -.04, .12,  .16),
    )):
        r0 = Vector((ox, cy_c + .26, oz))
        r1 = r0 + Vector((lat, .54, dz1 * .5))
        r2 = r0 + Vector((-lat * .5, 1.12, dz2 * .7))
        r3 = r0 + Vector((lat, 1.72, dz2 - .14))
        s1 = m.part(f'HQRibbon{r_tag}1', crown, tuple(r0))
        _ribbon_strip(s1, TEAM, r0, r1, .16, .14, e_z, sc=1.0)
        s2 = m.part(f'HQRibbon{r_tag}2', s1, tuple(r1))
        _ribbon_strip(s2, TEAM, r1, r2, .14, .12, e_z, sc=1.0)
        s3 = m.part(f'HQRibbon{r_tag}3', s2, tuple(r2))
        _ribbon_strip(s3, TEAM, r2, r3, .12, .02, e_z, sc=1.0, ov=.012)
        ph = idx_r * 65.0
        for clip, cyc, a1, a2, a3 in hq_rib_clips:
            ribbon_wave(s1, clip, a1,    0.0 + ph, cycles=cyc, axis='rz')
            ribbon_wave(s2, clip, a2,  -85.0 + ph, cycles=cyc, axis='rz')
            ribbon_wave(s3, clip, a3, -170.0 + ph, cycles=cyc, axis='rz')

    # COLOSSAL SKYWARD GREEN DRAGON CRESCENT BLADE SPIRE ('GuandaoSpire' -> 'WarSaintDropOrigin')!
    spire = m.part('GuandaoSpire', crown, (0.0, cy_c, 5.56))
    p_sp_tip, _ = build_guandao_glaive(
        spire, Vector((0.0, cy_c, 5.64)), Vector((0.0, 0.0, 1.0)),
        edge_hint=(1.0, 0.0, 0.0), l_below=.32, l_above=2.48, sc=.94
    )
    waves(spire, 'idle_loop', 'z', .034)
    spire.motion('fire_guan_yu', 'z', [(0.00, 0.0), (.18, .56), (.82, .60), (1.00, 0.0)])
    spire.motion('fire_guan_yu', 'rz', [(k / 16, 360.0 * k / 16) for k in range(17)])

    build_antenna(m, bridge, (-.64, .76, 5.14), height=1.54, label='0', beacon=True, sway_deg=2.8)
    build_antenna(m, bridge, ( .64, .76, 5.14), height=1.04, label='1', beacon=False, sway_deg=2.4)

    for c in ('deploy', 'deploy_guan_yu'):
        crown.motion(c, 'z', [(0.00, -.52), (.26, -.48), (.82, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_guan_yu'):
        crown.motion(c, 'z', [(0.00, 0.0), (.16, -.03), (.74, -.52), (1.00, -.52)])

    # Exact Godot Commander Skill Origin at the Green Dragon Crescent Spire Apex!
    m.part('WarSaintDropOrigin', spire, tuple(p_sp_tip + Vector((0.0, 0.0, .06))))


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
        for c in ('deploy', 'deploy_guan_yu'):
            tur.motion(c, 'rz', [(0.00, -s * 24.0), (.75, 0.0), (1.00, 0.0)])
        for c in ('fold', 'fold_guan_yu'):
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
        for c in ('deploy', 'deploy_guan_yu'):
            tur.motion(c, 'z', [(0.00, -.24), (.20, -.22), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_guan_yu'):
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
# Main Guan Yu Command HQ Assembly
# ---------------------------------------------------------------------------

def build_hq_guan_yu(lod):
    m = Model('GuanYuCommandHQ', 89, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_hq_base_and_walls(m, base, lod)
    build_hq_citadel_and_guan_crown(m, base)
    build_hq_defense_turrets(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='hq_guan_yu',
        build_fn=build_hq_guan_yu,
        theme=GUAN_THEME,
        accent_cfg=GUAN_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.8,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )