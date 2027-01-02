"""Standalone Command Headquarters: Tổng Hành Dinh Quetzalcoatl — Aztec Stepped Pyramid HQ.
Bespoke Mesoamerican El Castillo Pyramid & Colossal Winged Temple Silhouette (ZERO square box!):
  - Instantly recognizable from RTS top-down view as Quetzalcoatl's Aztec Sun-Pyramid:
      * Circular illuminated plinth etched with a Glowing Cyan 12-Ray Aztec Sun-Stone Calendar!
      * True 4-Tier Stepped Aztec Pyramid Fortress rising concentrically toward the center with
        4 Grand Monumental Stepped Staircases (North, South, East, West) — the front (-Y)
        staircase frames the Glowing Serpent Hangar Portal flanked by Twin Golden Serpent
        Balustrade Heads!
      * 4 Corner Brazier Torches instead of generic square corner watchtowers!
  - Winged Temple Sanctum & Pure Aztec Tempest Monument ('MidCitadel' -> 'CommandBridge' ->
    'QuetzalTempestCrown'):
      * Mid-tier features the iconic glowing cyan Aztec Sun-Gear Core + TWIN COLOSSAL FLAPPING
        FEATHERED PLASMA WINGS ('HQWingL/R', spanning ~7.2m wide — exact match to the HQ art!).
      * Stepped Temple Observatory Deck ('CommandBridge') crowned by a Pure Feathered Serpent
        Emblem (NO literal box!): 13-Feather Radial Aztec Plumed Halo framing Twin Crossed
        Serrated Plasma Macuahuitl Blades (±34°) and a Spinning Cyan Wind-Tempest Vortex Spire
        ('TempestSpire' -> 'AztecTempestOrigin')!
  - Exact Commander Skill Clip: 'fire_quetzalcoatl' (matches JSON "hq_anim_clip":
    "fire_quetzalcoatl") — beats both colossal HQ feathered wings violently (3 hurricane flaps!)
    while elevating & spinning TempestSpire to unleash Aztec Tempest!
  - Full Telescoping Transform Clips: 'deploy' / 'deploy_quetzalcoatl' & 'fold' / 'fold_quetzalcoatl'.
Uses shared modules from unit_core.py + Quetzalcoatl builders from titan_quetzalcoatl.py.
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
from titan_quetzalcoatl import (
    QUETZAL_THEME, QUETZAL_PLASMA,
    wave_motion,
    build_macuahuitl_sword, build_colossal_feathered_wing,
)

REF_IMAGE = 'Gemini_Generated_Image_f5c1d7550d43a22d (7).png'

# Exact clip name matching JSON commander_skill.hq_anim_clip = "fire_quetzalcoatl"
EXTRA_CLIPS = {
    'fire_quetzalcoatl':   (236, 48),
    'deploy_quetzalcoatl': (292, 36),
    'fold_quetzalcoatl':   (336, 36),
}


# ---------------------------------------------------------------------------
# 1. Aztec Sun-Stone Floor Plinth, 4-Tier Stepped Pyramid & 4 Staircases
# ---------------------------------------------------------------------------

def build_aztec_pyramid_base(m, base, lod):
    """Build Sun-Stone Calendar plinth, stepped Mesoamerican pyramid base & 4 grand staircases."""
    # 1. Illuminated Circular Plinth (r = 3.46m standard footprint)
    base.rod(DARK,  (0.0, 0.0, .00), (0.0, 0.0, .34), 3.46, 32, 3.40)
    base.rod(LAMP,  (0.0, 0.0, .14), (0.0, 0.0, .24), 3.47, 32, 3.45)
    base.rod(STEEL, (0.0, 0.0, .32), (0.0, 0.0, .42), 3.22, 32, 3.20)

    # Signature Glowing Cyan 12-Ray Aztec Sun-Stone Calendar Seal etched on the base deck!
    base.rod(DARK, (0.0, 0.0, .40), (0.0, 0.0, .45), 2.86, 24, 2.86)
    for r_c in (2.42, 2.80):
        for k in range(24):
            a0, a1 = k * (2.0 * pi / 24.0), (k + 1) * (2.0 * pi / 24.0)
            base.rod(LAMP if r_c > 2.6 else SILVER,
                     (r_c * cos(a0), r_c * sin(a0), .455),
                     (r_c * cos(a1), r_c * sin(a1), .455), .026, 5, .026, level=1)
    for k in range(12):
        ang = k * (2.0 * pi / 12.0)
        base.rod(LAMP, (2.42 * cos(ang), 2.42 * sin(ang), .456),
                 (2.84 * cos(ang), 2.84 * sin(ang), .456), .028, 5, .016, level=1)

    # Front Spawn Runway Exit (-Y)
    base.box(DARK, (0.0, -2.62, .42), (1.38, 1.48, .04), .01)
    for sx in (-.52, .52):
        base.box(LAMP, (sx, -2.68, .445), (.06, 1.24, .015), level=1)

    # 2. TRUE 3-TIER STEPPED AZTEC PYRAMID FORTRESS BASE (El Castillo Silhouette!)
    # Concentric sloping pyramid terraces stepping cleanly inward from z = 0.44 -> 2.38m!
    pyr_tiers = [
        # (z_center, width_x, depth_y, height_z)
        ( .74, 4.42, 4.18, .62),   # Tier 1: Wide outer Mesoamerican pyramid step
        (1.36, 3.68, 3.46, .62),   # Tier 2: Mid pyramid step
        (1.98, 2.94, 2.74, .62),   # Tier 3: Upper temple podium step
    ]
    for idx_t, (zt, wt, dt, ht) in enumerate(pyr_tiers):
        slab(base, BONE,   (0.0, .06, zt),            (wt, dt, ht), chamfer=.16, taper=(.90, .90))
        slab(base, TEAM,   (0.0, .06, zt + ht * .40), (wt * .94, dt * .94, .12), chamfer=.12, level=1)
        slab(base, SILVER, (0.0, .06, zt + ht * .48), (wt * .95, dt * .95, .045), chamfer=.10, level=1)
        # Glowing cyan stepped-fret Aztec accent lights embedded on each pyramid tier!
        if idx_t < 2:
            for s in (-1, 1):
                slab(base, LAMP, (s * wt * .46, .06, zt), (.06, dt * .48, .08), level=1)
                slab(base, LAMP, (0.0, .06 + s * dt * .46, zt), (wt * .42, .06, .08), level=1)

    # 3. GRAND STEPPED AZTEC STAIRCASES ON EAST, WEST & REAR FACES + 4 CORNER SUN BRAZIERS!
    # Rear (+Y), Left (-X) & Right (+X) monumental pyramid staircases with golden balustrades!
    for scx, scy, yaw_s in ((0.0, 1.98, 180.0), (-2.04, .06, 90.0), (2.04, .06, -90.0)):
        for st_i in range(4):
            z_s = .58 + st_i * .42
            off = .44 - st_i * .24
            rad = radians(yaw_s)
            sx = scx + off * sin(rad)
            sy = scy - off * cos(rad)
            slab(base, STEEL,  (sx, sy, z_s), (1.16, .34, .38), rot=(0, 0, yaw_s), chamfer=.03, level=1)
        # Twin sloping golden Aztec staircase balustrade walls (alfardas)
        for sb in (-1, 1):
            rad = radians(yaw_s)
            bx = scx + sb * .64 * cos(rad)
            by = scy + sb * .64 * sin(rad)
            slab(base, SILVER, (bx, by, 1.18), (.16, 1.32, .30), rot=(36, 0, yaw_s), chamfer=.03, level=1)

    # 4 Aztec Stepped Corner Flame Braziers (instead of square corner watchtowers!)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx, by = sx * 2.18, .06 + sy * 2.02
            base.rod(DARK,   (bx, by, .40), (bx, by, 1.18), .38, 8, .28)
            base.rod(SILVER, (bx, by, 1.12), (bx, by, 1.34), .36, 8, .44)
            base.rod(ACCENT, (bx, by, 1.32), (bx, by, 1.78), .22, 6, .018)
            orb(base, LAMP,  (bx, by, 1.44), .13, 8, level=0)

    # 4. GRAND FRONT AZTEC SERPENT-TEMPLE HANGAR GATE (-Y) WITH TWIN BALUSTRADE PIERS!
    slab(base, BONE,   (0.0, -2.06, 1.18), (2.56, .66, 1.48), chamfer=.10)
    slab(base, SILVER, (0.0, -2.08, 1.94), (2.66, .70, .14), chamfer=.05)
    slab(base, TEAM,   (0.0, -2.08, 2.08), (2.28, .62, .18), chamfer=.05)
    for s in (-1, 1):
        # Twin golden feathered-serpent balustrade heads guarding the front spawn portal!
        slab(base, SILVER, (s * 1.18, -2.42, .88), (.34, .42, .44), chamfer=.06)
        orb(base, LAMP,    (s * 1.18, -2.62, .94), .085, 8, level=0)
    base.box(DARK, (0.0, -2.14, 1.00), (1.36, .52, 1.16), .04)
    base.box(LAMP, (0.0, -2.32, .96),  (1.06, .16, 1.00), .02)

    m.part('SpawnPoint', base, (0.0, -2.36, .44))
    m.part('DeployExit', base, (0.0, -3.75, .05))


# ---------------------------------------------------------------------------
# 2. Winged Aztec Temple Sanctum, Colossal HQ Wings & Pure Tempest Crown
# ---------------------------------------------------------------------------

def build_aztec_winged_sanctum(m, base):
    """Build telescoping Aztec Sun-Gear Citadel, Colossal Flapping HQ Wings & Tempest Crown."""
    # 1. Telescoping Mid Aztec Temple Sanctum ('MidCitadel') + COLOSSAL FLAPPING HQ WINGS!
    mid = m.part('MidCitadel', base, (0.0, .06, 2.34))
    slab(mid, DARK,   (0.0, .06, 2.66), (2.34, 2.08, .62), chamfer=.16)
    slab(mid, BONE,   (0.0, .06, 3.36), (2.64, 2.22, .96), chamfer=.20, taper=(.92, .92))
    slab(mid, SILVER, (0.0, .06, 3.84), (2.48, 2.10, .14), chamfer=.14)
    slab(mid, TEAM,   (0.0, .06, 3.96), (2.34, 1.98, .14), chamfer=.12, level=1)

    # Iconic Front Glowing Cyan Aztec Sun-Stone Gear Core (Exact HQ Concept Art!)
    mid.rod(DARK,   (0.0, -1.04, 3.38), (0.0, -1.20, 3.38), .38, 16, .34)
    mid.rod(SILVER, (0.0, -1.08, 3.38), (0.0, -1.23, 3.38), .33, 16, .30)
    orb(mid, LAMP,  (0.0, -1.22, 3.38), .24, 14)
    for k in range(8):
        ang = k * (2.0 * pi / 8.0)
        mid.rod(ACCENT, (.28 * cos(ang), -1.16, 3.38 + .28 * sin(ang)),
                (.46 * cos(ang), -1.16, 3.38 + .46 * sin(ang)), .046, 6, .036, level=1)

    # TWIN COLOSSAL FLAPPING FEATHERED PLASMA WINGS ON BOTH CITADEL FLANKS (~7.2m wingspan!)
    for s, wtag in ((-1, 'L'), (1, 'R')):
        mid.box(BONE, (s * 1.44, .10, 3.48), (.56, .92, .76), .08)
        mid.rod(DARK, (s * 1.44, -.36, 3.48), (s * 1.44, -.46, 3.48), .22, 12, .20, level=1)
        orb(mid, LAMP, (s * 1.44, -.46, 3.48), .12, 10)

        hq_wg = build_colossal_feathered_wing(
            m, mid, 'HQWing' + wtag, (s * 1.66, .28, 3.68), side_s=s, sc=1.22
        )
        wave_motion(hq_wg, 'idle_loop',   amp_deg=-s * 8.0,  cycles=1, axis='rz')
        wave_motion(hq_wg, 'fire_ground', amp_deg=-s * 12.0, cycles=1, axis='rz')
        wave_motion(hq_wg, 'fire_air',    amp_deg=-s * 16.0, cycles=2, axis='rz')
        # Exact Commander Skill ('fire_quetzalcoatl'): 3 HURRICANE WINGBEATS spawning Aztec Tempest!
        wave_motion(hq_wg, 'fire_quetzalcoatl', amp_deg=-s * 38.0, cycles=3, axis='rz', bias=-s * 6.0)
        for c in ('deploy', 'deploy_quetzalcoatl'):
            hq_wg.motion(c, 'rz', [(0.00, s * 46.0), (.78, -s * 4.0), (1.00, 0.0)])
        for c in ('fold', 'fold_quetzalcoatl'):
            hq_wg.motion(c, 'rz', [(0.00, 0.0), (.78, s * 46.0), (1.00, s * 46.0)])

    for c in ('deploy', 'deploy_quetzalcoatl'):
        mid.motion(c, 'z', [(0.00, -.44), (.16, -.40), (.74, .04), (1.00, 0.0)])
    for c in ('fold', 'fold_quetzalcoatl'):
        mid.motion(c, 'z', [(0.00, 0.0), (.24, -.04), (.82, -.44), (1.00, -.44)])

    # 2. Stepped Mesoamerican Temple Observatory Command Bridge ('CommandBridge')
    bridge = m.part('CommandBridge', mid, (0.0, .06, 4.02))
    slab(bridge, DARK,   (0.0, .06, 4.18), (1.84, 1.56, .34), chamfer=.16)
    slab(bridge, BONE,   (0.0, .06, 4.44), (2.06, 1.74, .22), chamfer=.18, taper=(1.04, 1.04))
    slab(bridge, INK,    (0.0, .06, 4.68), (1.98, 1.66, .28), chamfer=.18)
    slab(bridge, LAMP,   (0.0, .06, 4.68), (2.02, 1.70, .21), chamfer=.18)
    slab(bridge, TEAM,   (0.0, .06, 4.90), (2.16, 1.84, .18), chamfer=.18, taper=(.92, .92))
    slab(bridge, SILVER, (0.0, .06, 5.04), (1.84, 1.54, .12), chamfer=.14, taper=(.88, .88))

    for s, label, spin_dir in ((-1, 'L', 1), (1, 'R', -1)):
        rx, ry, rz = s * .88, -.32, 5.12
        bridge.rod(DARK, (rx, ry, rz - .02), (rx, ry, rz + .14), .11, 10, .09)
        dish = m.part('RadarDish' + label, bridge, (rx, ry, rz + .12))
        dish.rod(STEEL, (rx, ry, rz + .10), (rx, ry, rz + .30), .040, 8, .032)
        dish.rod(DARK,  (rx, ry + .05, rz + .35), (rx, ry - .02, rz + .42), .065, 12, .25)
        dish.rod(BONE,  (rx, ry - .02, rz + .42), (rx, ry - .13, rz + .50), .27, 12, .24)
        orb(dish, LAMP, (rx, ry - .23, rz + .58), .032, 8, level=0)
        for clip, turns in (('idle_loop', 1), ('fire_ground', 1), ('fire_air', 2),
                            ('fire_quetzalcoatl', 3), ('deploy', 1), ('deploy_quetzalcoatl', 1),
                            ('fold', 1), ('fold_quetzalcoatl', 1)):
            dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    for c in ('deploy', 'deploy_quetzalcoatl'):
        bridge.motion(c, 'z', [(0.00, -.46), (.22, -.44), (.78, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_quetzalcoatl'):
        bridge.motion(c, 'z', [(0.00, 0.0), (.18, -.03), (.76, -.46), (1.00, -.46)])

    # 3. PURE AZTEC PLUMED SUN-ALTAR & CROSSED MACUAHUITL CROWN ('QuetzalTempestCrown' — NO head!)
    cy_c = .06
    crown = m.part('QuetzalTempestCrown', bridge, (0.0, cy_c, 5.12))

    # Stepped Golden Aztec Sun Altar + 13-Feather Radial Plumed Halo Arch!
    slab(crown, BONE,   (0.0, cy_c, 5.28), (1.18, .96, .30), chamfer=.10, taper=(.88, .88))
    slab(crown, SILVER, (0.0, cy_c, 5.50), (.92,  .76, .18), chamfer=.08, taper=(.86, .86))
    crown.rod(LAMP, (0.0, cy_c, 5.56), (0.0, cy_c, 5.68), .40, 14, .36)

    # Majestic 13-Feather Radial Aztec Plume Fan arching behind the altar!
    c_fan = Vector((0.0, cy_c + .26, 5.66))
    for k in range(13):
        frac = (k - 6) / 6.0
        ang = radians(frac * 86.0)
        lf = 1.46 - .24 * abs(frac)
        u_f = Vector((sin(ang), .14, cos(ang))).normalized()
        p0 = c_fan + u_f * .34
        pm = p0 + u_f * (lf * .58)
        pt = p0 + u_f * lf
        en = (Vector((0, 1, 0)) - Vector((0, 1, 0)).dot(u_f) * u_f).normalized()
        ew = u_f.cross(en).normalized()
        l1, l2 = (pm - p0).length, (pt - pm).length
        oriented_prism(crown, BONE if k % 2 == 0 else TEAM, (p0 + pm) * .5, en, ew, u_f,
                       [(-l1 * .50, .065, .20), (l1 * .50, .052, .16)],
                       chamfer_ratio=.16, level=2 if k % 2 == 0 else 1)
        oriented_prism(crown, ACCENT, (pm + pt) * .5, en, ew, u_f,
                       [(-l2 * .50, .048, .16), (l2 * .50, .010, .016)], chamfer_ratio=.14)
        crown.rod(LAMP, tuple(pm), tuple(pt), .014, 4, .005, level=0)

    # TWIN CROSSED SERRATED PLASMA MACUAHUITL BLADES (±34°) + SPINNING AZTEC WIND VORTEX SPIRE!
    spire = m.part('TempestSpire', crown, (0.0, cy_c, 5.60))
    p_cr = Vector((0.0, cy_c - .04, 6.04))
    ang_x = radians(34.0)
    for s_b in (-1, 1):
        e_b = Vector((s_b * sin(ang_x), 0.0, cos(ang_x))).normalized()
        build_macuahuitl_sword(
            spire, p_cr - e_b * .38, e_b,
            edge_hint=(s_b * cos(ang_x), 0.0, -sin(ang_x)), blade_len=1.68, sc=.96, with_hand=False
        )
    # Central Glowing Cyan Tempest Tornado Vortex Core Rising Through the Crossed Blades!
    for j in range(3):
        zr = 6.02 + j * .44
        rr = .38 + j * .14
        for k in range(14):
            a0, a1 = k * (2.0 * pi / 14.0), (k + 1) * (2.0 * pi / 14.0)
            spire.rod(LAMP if j == 1 else ACCENT,
                      (rr * cos(a0), cy_c + rr * sin(a0), zr),
                      (rr * cos(a1), cy_c + rr * sin(a1), zr + .06), .024, 5, .024, level=1)
    orb(spire, LAMP, (0.0, cy_c, 6.46), .22, 12)

    waves(spire, 'idle_loop', 'z', .036)
    spire.motion('idle_loop',         'rz', [(k / 16, 360.0 * k / 16) for k in range(17)])
    spire.motion('fire_quetzalcoatl', 'z',  [(0.00, 0.0), (.18, .62), (.82, .66), (1.00, 0.0)])
    spire.motion('fire_quetzalcoatl', 'rz', [(k / 16, 720.0 * k / 16) for k in range(17)])

    build_antenna(m, bridge, (-.70, .74, 5.14), height=1.56, label='0', beacon=True, sway_deg=2.8)
    build_antenna(m, bridge, ( .70, .74, 5.14), height=1.06, label='1', beacon=False, sway_deg=2.4)

    for c in ('deploy', 'deploy_quetzalcoatl'):
        crown.motion(c, 'z', [(0.00, -.52), (.26, -.48), (.82, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_quetzalcoatl'):
        crown.motion(c, 'z', [(0.00, 0.0), (.16, -.03), (.74, -.52), (1.00, -.52)])

    # Exact Godot Commander Skill Origin at the Aztec Tempest Vortex Spire Apex!
    m.part('AztecTempestOrigin', spire, (0.0, cy_c, 7.64))


# ---------------------------------------------------------------------------
# 3. Pyramid-Terrace Defense Batteries (Front Portal Duals + Flank Quad AAs)
# ---------------------------------------------------------------------------

def build_pyramid_defense_turrets(m, base):
    """Build 2 front pyramid-portal dual turrets & 2 mid-terrace Quad AA batteries."""
    burst_a = [(0, 0), (.10, .14), (.28, .02), (.55, 0), (.65, .14), (.82, .02), (1, 0)]
    burst_b = [(0, 0), (.26, 0), (.36, .14), (.52, .02), (.74, 0), (.84, .14), (.96, .02), (1, 0)]

    for s, label, keys in ((-1, 'L', burst_a), (1, 'R', burst_b)):
        tx, ty, tz = s * 1.18, -1.86, 1.98
        base.rod(DARK, (tx, ty, tz - .06), (tx, ty, tz + .10), .34, 8, .30)
        tur = m.part('TurretF' + label, base, (tx, ty, tz + .08))
        slab(tur, BONE, (tx, ty + .04, tz + .26), (.54, .60, .34), chamfer=.10, taper=(.84, .88))
        tur.box(TEAM, (tx, ty + .08, tz + .44), (.36, .34, .07), .02, level=1)
        waves(tur, 'idle_loop', 'rz', s * 20.0)
        for c in ('deploy', 'deploy_quetzalcoatl'):
            tur.motion(c, 'rz', [(0.00, -s * 24.0), (.75, 0.0), (1.00, 0.0)])
        for c in ('fold', 'fold_quetzalcoatl'):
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
        tx, ty, tz = s * 1.98, -.78, 1.66
        base.rod(BONE,   (tx, ty, .44), (tx, ty, tz + .08), .60, 8, .54)
        base.rod(SILVER, (tx, ty, tz),  (tx, ty, tz + .12), .58, 8, .54, level=1)
        base.rod(DARK,   (tx, ty, tz + .08), (tx, ty, tz + .24), .44, 12, .40)

        tur = m.part('MidTurret' + label, base, (tx, ty, tz + .22))
        slab(tur, BONE, (tx, ty + .08, tz + .48), (.82, .86, .52), chamfer=.12, taper=(.88, .88))
        tur.box(TEAM, (tx, ty + .12, tz + .74), (.58, .52, .10), .03, level=1)
        waves(tur, 'idle_loop', 'rz', -s * 16.0)
        for c in ('deploy', 'deploy_quetzalcoatl'):
            tur.motion(c, 'z', [(0.00, -.24), (.20, -.22), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_quetzalcoatl'):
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

    m.part('GroundMuzzle', base, (0.0, -2.74, 2.26))
    m.part('AirMuzzle', base, (0.0, -1.92, 2.16))


# ---------------------------------------------------------------------------
# Main Quetzalcoatl Aztec Pyramid Command HQ Assembly
# ---------------------------------------------------------------------------

def build_hq_quetzalcoatl(lod):
    m = Model('QuetzalcoatlCommandHQ', 112, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_aztec_pyramid_base(m, base, lod)
    build_aztec_winged_sanctum(m, base)
    build_pyramid_defense_turrets(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='hq_quetzalcoatl',
        build_fn=build_hq_quetzalcoatl,
        theme=QUETZAL_THEME,
        accent_cfg=QUETZAL_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.8,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )