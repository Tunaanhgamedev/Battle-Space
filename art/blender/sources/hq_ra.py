"""Standalone Command Headquarters: Tổng Hành Dinh Ra (Solar Shrine Bridge Crown).
Architectural Ra identity on the Command Bridge (NO literal robot head, NO generic antenna):
  - Pharaoh temple-fortress bridge with slanted Gold/Cobalt Nemes-inspired side buttresses.
  - Crowned by a sculpted 'SunDiskCrown': a radiant 8-ray cyan Sun Disk cradled between twin
    sweeping golden falcon-horn pylons & swept side crest fins — unmistakably Ra!
  - Twin spinning radar dishes ('RadarDishL/R') mounted cleanly on the MidCitadel shoulders,
    framed behind by Ra's giant 'HQCoronaHalo' and 4-Feather Falcon Wings ('HQWingL/R').
  - Full Transform & Skill Clips:
      * 'deploy' / 'deploy_ra' : Telescopes MidCitadel, CommandBridge, SunDiskCrown, Halo &
        quad AA turrets upward and flares wings open.
      * 'fold'   / 'fold_ra'   : Retracts all tiers & folds wings tightly (±58°).
      * 'fire_ra'              : Commander Skill 'ra_sun_disk_orbital' — elevates SunDiskCrown
        & CoronaHalo, flares wings wide, and fires the orbital pillar from 'OrbitalBeamOrigin'.
Uses shared modules & Blender 5 exporter from unit_core.py + shared Halo/Wings from titan_ra.py.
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
from titan_ra import RA_THEME, RA_GOLD, build_solar_halo_and_wings

REF_IMAGE = 'Gemini_Generated_Image_f5c1d7550d43a22d (8).png'

# Exact Commander clips: fire_ra (Sun Disk Orbital) + Ra-specific deploy_ra / fold_ra aliases
EXTRA_CLIPS = {
    'fire_ra': (236, 48),
    'deploy_ra': (292, 36),
    'fold_ra': (336, 36),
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
# 2. Telescoping Citadel, Solar Shrine Bridge Crown, Halo & Falcon Wings
# ---------------------------------------------------------------------------

def build_hq_citadel_and_ra_crown(m, base):
    """Build telescoping HQ citadel with Ra Solar Shrine Bridge Crown (no head, no generic mast)."""
    # 1. Stationary Lower Citadel Pedestal (z = 1.62..2.84)
    slab(base, BONE, (0.0, .18, 2.22), (2.76, 2.44, 1.24), chamfer=.24, taper=(.92, .92))
    slab(base, TEAM, (0.0, .18, 2.78), (2.56, 2.26, .20), chamfer=.20, level=1)
    base.box(DARK, (0.0, -.98, 2.08), (.76, .20, .86), .04, level=1)
    base.box(ACCENT, (0.0, -1.07, 2.08), (.16, .05, .74), level=0)

    # 2. Telescoping Mid Armored Citadel Chest Tier ('MidCitadel', drops -0.44m in fold)
    mid = m.part('MidCitadel', base, (0.0, .20, 2.84))
    slab(mid, DARK, (0.0, .20, 3.04), (2.26, 2.02, .42), chamfer=.20)
    slab(mid, BONE, (0.0, .20, 3.58), (2.68, 2.24, .88), chamfer=.24, taper=(.92, .92))
    mid.box(LAMP, (0.0, -.90, 3.74), (1.36, .08, .12), level=1)
    mid.rod(DARK, (0.0, -.84, 3.44), (0.0, -.98, 3.44), .32, 14, .28)
    mid.rod(ACCENT, (0.0, -.90, 3.44), (0.0, -1.01, 3.44), .27, 14, .25, level=1)
    orb(mid, LAMP, (0.0, -1.00, 3.44), .20, 12)
    for s in (-1, 1):
        mid.box(BONE, (s * 1.48, .22, 3.62), (.56, .96, .74), .08)
        mid.rod(DARK, (s * 1.72, .22, 3.62), (s * 1.82, .22, 3.62), .22, 12, .20, level=1)
        orb(mid, LAMP, (s * 1.80, .22, 3.62), .14, 10, level=1)

    for c in ('deploy', 'deploy_ra'):
        mid.motion(c, 'z', [(0.00, -.44), (.16, -.40), (.74, .04), (1.00, 0.0)])
    for c in ('fold', 'fold_ra'):
        mid.motion(c, 'z', [(0.00, 0.0), (.24, -.04), (.82, -.44), (1.00, -.44)])

    # Twin Spinning Parabolic Radar Dishes perched cleanly on MidCitadel shoulders!
    for s, label, spin_dir in ((-1, 'L', 1), (1, 'R', -1)):
        rx, ry, rz = s * 1.46, .16, 4.00
        mid.rod(DARK, (rx, ry, rz - .04), (rx, ry, rz + .16), .15, 10, .12)
        dish = m.part('RadarDish' + label, mid, (rx, ry, rz + .14))
        dish.rod(STEEL, (rx, ry, rz + .12), (rx, ry, rz + .36), .046, 8, .038)
        dish.rod(DARK, (rx, ry + .05, rz + .42), (rx, ry - .03, rz + .50), .072, 12, .28)
        dish.rod(BONE, (rx, ry - .03, rz + .50), (rx, ry - .15, rz + .60), .30, 12, .26)
        dish.rod(LAMP, (rx, ry - .25, rz + .68), (rx, ry - .28, rz + .71), .028, 6, .018, level=0)
        for clip, turns in (('idle_loop', 1), ('fire_ground', 1), ('fire_air', 2),
                            ('fire_ra', 2), ('deploy', 1), ('deploy_ra', 1),
                            ('fold', 1), ('fold_ra', 1)):
            dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    # 3. Telescoping Pharaoh-Style Panoramic Command Bridge ('CommandBridge', drops extra -0.46m)
    bridge = m.part('CommandBridge', mid, (0.0, .22, 4.00))
    slab(bridge, DARK, (0.0, .22, 4.18), (1.78, 1.56, .34), chamfer=.20)
    slab(bridge, BONE, (0.0, .22, 4.42), (1.98, 1.72, .22), chamfer=.26, taper=(1.06, 1.06))
    # Panoramic glowing cyan command visor framed by angular armored mullions & gold brow V-crest!
    slab(bridge, INK, (0.0, .22, 4.66), (1.94, 1.68, .28), chamfer=.26)
    slab(bridge, LAMP, (0.0, .22, 4.66), (1.98, 1.72, .21), chamfer=.26)
    # Central falcon-beak armored bridge prow (abstract architectural nose, NOT a face!)
    slab(bridge, BONE, (0.0, -.68, 4.66), (.28, .20, .34), rot=(14, 0, 0), chamfer=.04)
    slab(bridge, ACCENT, (0.0, -.70, 4.84), (.46, .24, .12), rot=(-12, 0, 0), chamfer=.03)
    for sx_m in (-.54, .54):
        bridge.box(DARK, (sx_m, -.64, 4.66), (.09, .08, .30), level=1)
        bridge.box(DARK, (sx_m, 1.08, 4.66), (.09, .08, .30), level=1)

    # Architectural Nemes-Inspired Slanted Gold & Cobalt Side Buttresses flanking Bridge!
    for s in (-1, 1):
        for k in range(3):
            zk = 4.78 - k * .18
            xk = s * (1.04 + k * .06)
            mat = ACCENT if k % 2 == 0 else TEAM
            slab(bridge, mat, (xk, .20, zk), (.16, 1.24 - k * .08, .13),
                 rot=(0, -s * 18, 0), chamfer=.03, level=1)

    # Stepped Egyptian Pylon Bridge Roof Cap (z = 4.84..5.14)
    slab(bridge, TEAM, (0.0, .22, 4.86), (2.10, 1.82, .18), chamfer=.28, taper=(.94, .94))
    slab(bridge, BONE, (0.0, .22, 5.00), (1.84, 1.56, .16), chamfer=.24, taper=(.88, .88))
    slab(bridge, ACCENT, (0.0, .22, 5.10), (1.46, 1.20, .08), chamfer=.16, level=1)

    for c in ('deploy', 'deploy_ra'):
        bridge.motion(c, 'z', [(0.00, -.46), (.22, -.44), (.78, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_ra'):
        bridge.motion(c, 'z', [(0.00, 0.0), (.18, -.03), (.76, -.46), (1.00, -.46)])

    # 4. RA SOLAR SHRINE CROWN ('SunDiskCrown'): Radiant 8-Ray Sun Disk + Twin Golden Falcon Horns!
    # Iconic Ra Sun God architectural crest — zero face/head, zero generic radio antenna!
    crown = m.part('SunDiskCrown', bridge, (0.0, .18, 5.14))
    cy_c = .16

    # Stepped octagonal dark & gold shrine pedestal on bridge roof
    crown.rod(DARK, (0.0, cy_c, 5.12), (0.0, cy_c, 5.34), .54, 8, .44)
    crown.rod(ACCENT, (0.0, cy_c, 5.26), (0.0, cy_c, 5.38), .46, 8, .40, level=1)

    # Sweeping Twin Golden Crescent Horn Pylons cradling the floating Sun Disk!
    for s in (-1, 1):
        # Lower inward base horn -> mid curved golden arc -> tall tapered skyward horn tip
        slab(crown, ACCENT, (s * .34, cy_c, 5.44), (.18, .20, .34),
             rot=(0, -s * 42, 0), chamfer=.04)
        slab(crown, ACCENT, (s * .52, cy_c, 5.76), (.16, .20, .46),
             rot=(0, -s * 14, 0), chamfer=.04)
        slab(crown, ACCENT, (s * .48, cy_c, 6.14), (.13, .16, .42),
             rot=(0, s * 18, 0), chamfer=.03, taper=(.45, .65))
        # Swept-back Ceramic-White & Cobalt Falcon Crest Fins flanking the Golden Horns!
        slab(crown, BONE, (s * .68, cy_c + .16, 5.56), (.11, .68, .24),
             rot=(-28, s * 12, -s * 24), chamfer=.03, taper=(.50, .70))
        slab(crown, TEAM, (s * .66, cy_c + .18, 5.46), (.08, .54, .12),
             rot=(-28, s * 12, -s * 24), level=1)
        # Inner glowing cyan energy conduit accent on horn cradles
        slab(crown, LAMP, (s * .44, cy_c - .07, 5.74), (.04, .05, .36),
             rot=(0, -s * 14, 0), level=0)

    # Central Radiant Cyan Sun Disk Orb & 8 Crisp Solar Rays suspended between the Golden Horns!
    sz_d = 5.84
    crown.rod(ACCENT, (0.0, cy_c - .07, sz_d), (0.0, cy_c + .07, sz_d), .36, 18, .36)
    crown.rod(DARK, (0.0, cy_c - .085, sz_d), (0.0, cy_c + .085, sz_d), .30, 18, .30, level=1)
    crown.rod(LAMP, (0.0, cy_c - .10, sz_d), (0.0, cy_c + .10, sz_d), .26, 18, .26)
    orb(crown, LAMP, (0.0, cy_c, sz_d), .24, 14)
    for k in range(8):
        ang = k * (2 * pi / 8)
        r_out = .56 if k % 2 == 0 else .44
        p0 = (.32 * cos(ang), cy_c, sz_d + .32 * sin(ang))
        p1 = (r_out * cos(ang), cy_c, sz_d + r_out * sin(ang))
        crown.rod(LAMP, p0, p1, .034, 6, .007, level=0)

    waves(crown, 'idle_loop', 'z', .028)
    crown.motion('fire_ra', 'z', [(0.00, 0.0), (.16, .34), (.78, .38), (1.00, 0.0)])
    for c in ('deploy', 'deploy_ra'):
        crown.motion(c, 'z', [(0.00, -.42), (.26, -.38), (.82, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_ra'):
        crown.motion(c, 'z', [(0.00, 0.0), (.16, -.03), (.74, -.42), (1.00, -.42)])

    # 5. Back GIANT SOLAR CORONA HALO + TWIN 4-FEATHER FALCON WINGS (Ra Signature Identity!)
    halo, wings = build_solar_halo_and_wings(m, bridge, 0.0, 1.04, 5.34, sc=1.28, prefix='HQ')

    waves(halo, 'idle_loop', 'z', .035)
    halo.motion('fire_ra', 'z', [(0.00, 0.0), (.16, .34), (.78, .38), (1.00, 0.0)])
    for c in ('deploy', 'deploy_ra'):
        halo.motion(c, 'z', [(0.00, -.62), (.26, -.58), (.84, .06), (1.00, 0.0)])
    for c in ('fold', 'fold_ra'):
        halo.motion(c, 'z', [(0.00, 0.0), (.18, -.04), (.76, -.62), (1.00, -.62)])

    for wing, s in wings:
        waves(wing, 'idle_loop', 'rz', s * 3.5)
        wing.motion('fire_ra', 'rz', [(0.00, 0.0), (.18, -s * 28.0), (.82, -s * 26.0), (1.00, 0.0)])
        for c in ('deploy', 'deploy_ra'):
            wing.motion(c, 'rz', [(0.00, s * 58.0), (.24, s * 54.0), (.82, -s * 6.0), (1.00, 0.0)])
        for c in ('fold', 'fold_ra'):
            wing.motion(c, 'rz', [(0.00, 0.0), (.18, s * 10.0), (.78, s * 58.0), (1.00, s * 58.0)])

    # Exact Godot Commander Skill Orbital Beam Origin directly atop the Radiant Sun Disk!
    m.part('OrbitalBeamOrigin', crown, (0.0, cy_c, 6.46))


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
        for c in ('deploy', 'deploy_ra'):
            tur.motion(c, 'rz', [(0.00, -s * 24.0), (.75, 0.0), (1.00, 0.0)])
        for c in ('fold', 'fold_ra'):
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
        for c in ('deploy', 'deploy_ra'):
            tur.motion(c, 'z', [(0.00, -.24), (.20, -.22), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_ra'):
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
# Main Ra Command HQ Assembly
# ---------------------------------------------------------------------------

def build_hq_ra(lod):
    m = Model('RaCommandHQ', 62, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_hq_base_and_walls(m, base, lod)
    build_hq_citadel_and_ra_crown(m, base)
    build_hq_defense_turrets(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='hq_ra',
        build_fn=build_hq_ra,
        theme=RA_THEME,
        accent_cfg=RA_GOLD,
        ref_image=REF_IMAGE,
        light_scale=3.8,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )