"""Standalone Command Headquarters: Tổng Hành Dinh Cleopatra (Pure Nile Uraeus & Scarab HQ).
100% Pure Egyptian Royal Emblem Monument atop the Command Bridge (ZERO literal human face!):
  - Crowned by 'NileEmpressCrown': striped lapis-and-gold Egyptian temple altar framing a
    Blazing Cyan Solar Disc guarded by Twin Colossal Raised Royal Uraeus Cobra Heads
    ('NileStrikeOrigin')!
  - 3 Continuously Orbiting & Wing-Flapping HQ Royal Scarab Drones ('HQScarabOrbit' ->
    'HQScarab0/1/2') patrolling above the Command Bridge, diving & surging rapidly during
    'fire_cleopatra' to summon the 15-drone Nile Drone Strike!
  - Mid-Citadel flanks carry Twin Rotating Solar Beacon Discs ('HQSolarDiscL/R') and Twin
    Elevated Parabolic Radar Dishes matching the Cleopatra HQ showcase art!
  - Perimeter fortified with 2 Front Dual-Barrel Ground Turrets ('TurretFL/R') and 2 Mid-Tier
    Quad-Barrel (2x2) Heavy Defense Batteries ('MidTurretL/R').
  - Exact Commander Skill Clip: 'fire_cleopatra' (matches JSON "hq_anim_clip": "fire_cleopatra").
  - Full Telescoping Transform Clips: 'deploy' / 'deploy_cleopatra' & 'fold' / 'fold_cleopatra'.
Uses shared modules from unit_core.py + Scarab & Cobra builders from titan_cleopatra.py.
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
from titan_cleopatra import (
    CLEO_THEME, CLEO_PLASMA,
    build_scarab_drone, build_cobra_scepter_head,
)

REF_IMAGE = 'Gemini_Generated_Image_f7a4d00f49359ec4 (8).png'

# Exact clip name matching JSON commander_skill.hq_anim_clip = "fire_cleopatra"
EXTRA_CLIPS = {
    'fire_cleopatra': (236, 48),
    'deploy_cleopatra': (292, 36),
    'fold_cleopatra': (336, 36),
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
            base.rod(SILVER, (wx, wy, 2.34), (wx, wy, 2.74), .026, 6, .012, level=1)

    m.part('SpawnPoint', base, (0.0, -2.36, .44))
    m.part('DeployExit', base, (0.0, -3.75, .05))


# ---------------------------------------------------------------------------
# 2. Nile Citadel, Solar Flanks, Twin Uraeus Crown & 3 Orbiting HQ Scarabs
# ---------------------------------------------------------------------------

def build_hq_citadel_and_cleo_crown(m, base):
    """Build Nile HQ citadel with Solar Beacons, Pure Uraeus Solar Crown & 3 Orbiting Scarabs."""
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

    # Flanking Drone-Control Bastions + Spinning Solar Beacon Discs + Shoulder Radar Dishes!
    for s, tag, spin_dir in ((-1, 'L', 1), (1, 'R', -1)):
        mid.box(BONE, (s * 1.48, .22, 3.62), (.64, 1.04, .80), .08)
        mid.rod(DARK,   (s * 1.48, -.28, 3.62), (s * 1.48, -.38, 3.62), .22, 12, .20, level=1)
        orb(mid, LAMP,  (s * 1.48, -.38, 3.62), .12, 10)
        mid.rod(DARK,   (s * 1.78, .22, 3.62), (s * 1.90, .22, 3.62), .24, 12, .22, level=1)

        # Spinning Golden & Cyan Egyptian Solar Telemetry Disc on outer flank (HQ Art!)
        disc = m.part('HQSolarDisc' + tag, mid, (s * 1.94, .22, 3.62))
        disc.rod(BONE,   (s * 1.90, .22, 3.62), (s * 1.98, .22, 3.62), .58, 16, .56)
        disc.rod(SILVER, (s * 1.94, .22, 3.62), (s * 2.02, .22, 3.62), .48, 16, .46)
        disc.rod(ACCENT, (s * 1.98, .22, 3.62), (s * 2.05, .22, 3.62), .36, 14, .36)
        disc.rod(LAMP,   (s * 2.02, .22, 3.62), (s * 2.48, .22, 3.62), .045, 8, .012)
        disc.motion('idle_loop', 'rx', [(k / 16, s * 180.0 * k / 16) for k in range(17)])
        disc.motion('fire_cleopatra', 'rx', [(k / 16, s * 720.0 * k / 16) for k in range(17)])

        # Shoulder Swarm-Control Parabolic Radar Dish atop each mid flank bastion!
        rx, ry, rz = s * 1.48, .22, 4.02
        mid.rod(DARK, (rx, ry, rz), (rx, ry, rz + .18), .14, 10, .12)
        sdish = m.part('SwarmDish' + tag, mid, (rx, ry, rz + .16))
        sdish.rod(STEEL, (rx, ry, rz + .14), (rx, ry, rz + .36), .048, 8, .038)
        sdish.rod(DARK,  (rx, ry + .06, rz + .42), (rx, ry - .02, rz + .50), .075, 12, .32)
        sdish.rod(BONE,  (rx, ry - .02, rz + .50), (rx, ry - .16, rz + .60), .34, 12, .30)
        orb(sdish, LAMP, (rx, ry - .28, rz + .68), .042, 8, level=0)
        for clip, turns in (('idle_loop', 1), ('fire_ground', 1), ('fire_air', 2),
                            ('fire_cleopatra', 3), ('deploy', 1), ('deploy_cleopatra', 1),
                            ('fold', 1), ('fold_cleopatra', 1)):
            sdish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    for c in ('deploy', 'deploy_cleopatra'):
        mid.motion(c, 'z', [(0.00, -.44), (.16, -.40), (.74, .04), (1.00, 0.0)])
    for c in ('fold', 'fold_cleopatra'):
        mid.motion(c, 'z', [(0.00, 0.0), (.24, -.04), (.82, -.44), (1.00, -.44)])

    # 3. Telescoping Panoramic Nile Empress Command Bridge ('CommandBridge')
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

    # Twin Upper Roof Radar Dishes flanking the Pure Egyptian Uraeus Monument
    for s, label, spin_dir in ((-1, 'L', 1), (1, 'R', -1)):
        rx, ry, rz = s * .84, -.26, 5.12
        bridge.rod(DARK, (rx, ry, rz - .02), (rx, ry, rz + .14), .11, 10, .09)
        dish = m.part('RadarDish' + label, bridge, (rx, ry, rz + .12))
        dish.rod(STEEL, (rx, ry, rz + .10), (rx, ry, rz + .30), .040, 8, .032)
        dish.rod(DARK,  (rx, ry + .05, rz + .35), (rx, ry - .02, rz + .42), .065, 12, .25)
        dish.rod(BONE,  (rx, ry - .02, rz + .42), (rx, ry - .13, rz + .50), .27, 12, .24)
        orb(dish, LAMP, (rx, ry - .23, rz + .58), .032, 8, level=0)
        for clip, turns in (('idle_loop', 1), ('fire_ground', 1), ('fire_air', 2),
                            ('fire_cleopatra', 3), ('deploy', 1), ('deploy_cleopatra', 1),
                            ('fold', 1), ('fold_cleopatra', 1)):
            dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    for c in ('deploy', 'deploy_cleopatra'):
        bridge.motion(c, 'z', [(0.00, -.46), (.22, -.44), (.78, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_cleopatra'):
        bridge.motion(c, 'z', [(0.00, 0.0), (.18, -.03), (.76, -.46), (1.00, -.46)])

    # 4. PURE EGYPTIAN NILE URAEUS & SOLAR DISC MONUMENT ('NileEmpressCrown' — ZERO head/face!)
    cy_c = .22
    crown = m.part('NileEmpressCrown', bridge, (0.0, cy_c, 5.14))

    # Striped Lapis-and-Gold Egyptian Temple Shrine Pedestal
    slab(crown, BONE,   (0.0, cy_c, 5.34), (1.16, 1.02, .38), chamfer=.14, taper=(.88, .90))
    slab(crown, TEAM,   (0.0, cy_c, 5.34), (1.20, .94, .12), chamfer=.06, level=1)
    slab(crown, SILVER, (0.0, cy_c, 5.56), (.98, .86, .12), chamfer=.08)
    # Flared Striped Temple Pylon Wings echoing the royal Nemes silhouette architecturally!
    for s in (-1, 1):
        slab(crown, BONE,   (s * .68, cy_c + .06, 5.66), (.24, .56, .68),
             rot=(0, -s * 22, 0), chamfer=.06, taper=(.82, .88))
        slab(crown, TEAM,   (s * .70, cy_c + .06, 5.76), (.26, .52, .12),
             rot=(0, -s * 22, 0), chamfer=.02, level=1)
        slab(crown, SILVER, (s * .66, cy_c + .06, 5.50), (.26, .54, .07),
             rot=(0, -s * 22, 0), chamfer=.02, level=1)

    # Central Rising Solar-Disc Altar & Twin Guarding Royal Uraeus Cobras!
    spire = m.part('NileSolarBeacon', crown, (0.0, cy_c, 5.60))
    # Colossal Glowing Cyan Solar Disc encircled by a Pharaoh-Gold Ring
    spire.rod(SILVER, (0.0, cy_c - .05, 6.24), (0.0, cy_c + .05, 6.24), .48, 20, .48)
    spire.rod(ACCENT, (0.0, cy_c - .08, 6.24), (0.0, cy_c + .08, 6.24), .40, 20, .40)
    orb(spire, LAMP,  (0.0, cy_c, 6.24), .24, 14)
    # Twin Sculpted Raised Royal Uraeus Cobras flanking & guarding the Solar Disc!
    for s in (-1, 1):
        build_cobra_scepter_head(
            spire, (s * .48, cy_c - .06, 5.64), e_up=(0.0, 0.0, 1.0),
            face_dir=(s * .55, -.84, 0.0), sc=1.08
        )
    waves(spire, 'idle_loop', 'z', .032)
    spire.motion('fire_cleopatra', 'z', [(0.00, 0.0), (.18, .54), (.82, .58), (1.00, 0.0)])

    # 5. THREE CONTINUOUSLY ORBITING HQ ROYAL SCARAB GUARD DRONES ('HQScarabOrbit')!
    c_hq_sc = Vector((0.0, cy_c, 6.18))
    hq_orb = m.part('HQScarabOrbit', crown, tuple(c_hq_sc))
    R_hq = 2.42
    hq_flap_extras = [
        ('fire_cleopatra', 7, 34.0),
        ('deploy_cleopatra', 3, 22.0),
        ('fold_cleopatra', 2, 12.0),
    ]
    for k, (adeg, z_o) in enumerate(((25.0, .30), (145.0, .10), (265.0, .25))):
        ar = radians(adeg)
        sd = build_scarab_drone(
            m, hq_orb, f'HQScarab{k}',
            (R_hq * cos(ar), c_hq_sc.y + R_hq * sin(ar), c_hq_sc.z + z_o),
            yaw_deg=-adeg * .15, sc=1.22, flap_clips=hq_flap_extras, with_muzzle=True
        )
        waves(sd, 'idle_loop', 'z', .10 * (1 if k % 2 == 0 else -1))
        sd.motion('fire_cleopatra', 'z', [(0.00, 0.0), (.18, .55), (.82, .60), (1.00, 0.0)])

    for clip, turns in (('idle_loop', 1), ('fire_ground', 1), ('fire_air', 2),
                        ('fire_cleopatra', 3), ('deploy', 1), ('deploy_cleopatra', 1),
                        ('fold', 1), ('fold_cleopatra', 1)):
        hq_orb.motion(clip, 'rz', [(i / 16, 360.0 * turns * i / 16) for i in range(17)])

    build_antenna(m, bridge, (-.64, .76, 5.14), height=1.54, label='0', beacon=True, sway_deg=2.8)
    build_antenna(m, bridge, ( .64, .76, 5.14), height=1.04, label='1', beacon=False, sway_deg=2.4)

    for c in ('deploy', 'deploy_cleopatra'):
        crown.motion(c, 'z', [(0.00, -.52), (.26, -.48), (.82, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_cleopatra'):
        crown.motion(c, 'z', [(0.00, 0.0), (.16, -.03), (.74, -.52), (1.00, -.52)])

    # Exact Godot Commander Skill Origin at the Solar Disc Beacon!
    m.part('NileStrikeOrigin', spire, (0.0, cy_c, 6.90))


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
        for c in ('deploy', 'deploy_cleopatra'):
            tur.motion(c, 'rz', [(0.00, -s * 24.0), (.75, 0.0), (1.00, 0.0)])
        for c in ('fold', 'fold_cleopatra'):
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
        for c in ('deploy', 'deploy_cleopatra'):
            tur.motion(c, 'z', [(0.00, -.24), (.20, -.22), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_cleopatra'):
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
# Main Cleopatra Command HQ Assembly
# ---------------------------------------------------------------------------

def build_hq_cleopatra(lod):
    m = Model('CleopatraCommandHQ', 97, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_hq_base_and_walls(m, base, lod)
    build_hq_citadel_and_cleo_crown(m, base)
    build_hq_defense_turrets(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='hq_cleopatra',
        build_fn=build_hq_cleopatra,
        theme=CLEO_THEME,
        accent_cfg=CLEO_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.8,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )