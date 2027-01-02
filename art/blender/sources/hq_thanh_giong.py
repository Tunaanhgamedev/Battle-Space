"""Standalone Command Headquarters: Tổng Hành Dinh Thánh Gióng — Phù Đổng Bamboo Jet-Citadel HQ.
Bespoke Đông Sơn Star-Bastion & Iron-Bamboo Shrine Silhouette (ZERO generic square box / NO head!):
  - Instantly recognizable from RTS top-down view as Thánh Gióng's Phù Đổng Fortress:
      * Circular illuminated plinth etched with a Glowing 8-Ray Đông Sơn Sunburst Floor Seal!
      * Octagonal Star-Bastion wall anchored by 4 Diagonal Iron-Bamboo Plasma Cluster Pylons
        (each a triple bundle of segmented iron-bamboo stalks crowned with glowing cyan
        bamboo-leaf plasma blades!) and a Grand Golden Lạc-Bird Archway Hangar Gate (-Y)!
  - Central Telescoping Octagonal Jet-Citadel ('MidCitadel' -> 'CommandBridge' -> 'PhuDongSpireCrown'):
      * Mid-tier flanks carry Twin Colossal Sloped Armored Jet-Booster Pods ('HQJetBoosterL/R')
        with glowing cyan air-intakes & blazing rear plasma exhaust plumes (exact match to the
        Thánh Gióng HQ concept art!).
      * Circular panoramic Command Bridge crowned by a Pure Phù Đổng Emblem Monument:
        gilded Đông Sơn bronze-drum altar, Twin Swept Golden Lạc-Bird Wing Arches, and a
        Colossal Skyward Iron-Bamboo Plasma Spear Spire ('IronBambooSpire' -> 'PhuDongFireOrigin')!
  - Exact Commander Skill Clip: 'fire_thanh_giong' (matches JSON "hq_anim_clip":
    "fire_thanh_giong") — elevates & spins IronBambooSpire skyward while flaring both giant
    shoulder Jet-Booster Pods to sweep Phù Đổng Thiên Hỏa across the battlefield!
  - Full Telescoping Transform Clips: 'deploy' / 'deploy_thanh_giong' & 'fold' / 'fold_thanh_giong'.
Uses shared modules from unit_core.py + Iron Bamboo & Jet Pod builders from titan_thanh_giong.py.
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
from titan_thanh_giong import (
    GIONG_THEME, GIONG_PLASMA,
    build_iron_bamboo_spear, build_jet_booster_pod,
)

REF_IMAGE = 'Gemini_Generated_Image_a259b3e36acd0b7c (3).png'

# Exact clip name matching JSON commander_skill.hq_anim_clip = "fire_thanh_giong"
EXTRA_CLIPS = {
    'fire_thanh_giong': (236, 48),
    'deploy_thanh_giong': (292, 36),
    'fold_thanh_giong': (336, 36),
}


# ---------------------------------------------------------------------------
# Helper: Triple Iron-Bamboo Plasma Cluster Pylon (Cụm Tre Sắt Phù Đổng!)
# ---------------------------------------------------------------------------

def build_bamboo_cluster_pylon(part, cx, cy, z0, dir_out, sc=1.0):
    """Build a distinctive Phù Đổng 3-stalk Iron-Bamboo Cluster Pylon at the 4 diagonal corners."""
    dx, dy = Vector(dir_out).normalized().x, Vector(dir_out).normalized().y
    # Armored hexagonal bronze-and-white planter bastion base
    part.rod(DARK,   (cx, cy, z0),      (cx, cy, z0 + .34), .52 * sc, 8, .46 * sc)
    part.rod(BONE,   (cx, cy, z0 + .28),(cx, cy, z0 + 1.56),.46 * sc, 8, .40 * sc)
    part.rod(TEAM,   (cx, cy, z0 + 1.44),(cx, cy, z0 + 1.66),.44 * sc, 8, .42 * sc)
    part.rod(SILVER, (cx, cy, z0 + 1.62),(cx, cy, z0 + 1.72),.46 * sc, 8, .44 * sc, level=1)

    # 3 Clustered Tall Segmented Iron-Bamboo Stalks rising above the corner bastion!
    stalks = [
        (0.0,   0.0,  1.28, .085),          # Tall central iron-bamboo stalk
        ( .16, -.12,   .94, .068),          # Side stalk 1
        (-.14,  .14,   .82, .064),          # Side stalk 2
    ]
    for ox, oy, h_s, r_s in stalks:
        px, py = cx + ox * sc, cy + oy * sc
        zs = z0 + 1.66
        zt = zs + h_s * sc
        part.rod(STEEL, (px, py, zs), (px, py, zt), r_s * sc, 8, r_s * .85 * sc)
        for frac in (.28, .58, .86):
            zn = zs + (zt - zs) * frac
            part.rod(SILVER if frac < .7 else LAMP,
                     (px, py, zn - .025 * sc), (px, py, zn + .025 * sc),
                     r_s * 1.24 * sc, 8, r_s * 1.24 * sc, level=1)
        # Razor glowing cyan plasma bamboo-shoot tip & angled bamboo leaf!
        part.rod(ACCENT, (px, py, zt), (px, py, zt + .44 * sc), r_s * .95 * sc, 6, .012 * sc)
        part.rod(LAMP,   (px, py, zt + .04 * sc), (px, py, zt + .44 * sc), .018 * sc, 5, .005 * sc, level=0)
        part.rod(ACCENT, (px, py, zt - .12 * sc),
                 (px + dx * .36 * sc, py + dy * .36 * sc, zt + .18 * sc),
                 .042 * sc, 5, .008 * sc, level=1)


# ---------------------------------------------------------------------------
# 1. Đông Sơn Sunburst Floor Plinth, 4 Bamboo Clusters & Lạc-Bird Arch Gate
# ---------------------------------------------------------------------------

def build_phudong_star_perimeter(m, base, lod):
    """Build Đông Sơn Sunburst plinth, octagonal star walls, 4 Iron-Bamboo Pylons & Lạc Gate."""
    # 1. Illuminated Circular Plinth (r = 3.46m standard footprint)
    base.rod(DARK,  (0.0, 0.0, .00), (0.0, 0.0, .34), 3.46, 32, 3.40)
    base.rod(LAMP,  (0.0, 0.0, .14), (0.0, 0.0, .24), 3.47, 32, 3.45)
    base.rod(STEEL, (0.0, 0.0, .32), (0.0, 0.0, .42), 3.22, 32, 3.20)

    # Signature Glowing 8-Ray Đông Sơn Bronze-Drum Sunburst Etched on the Fortress Floor!
    base.rod(DARK, (0.0, 0.0, .40), (0.0, 0.0, .45), 2.78, 24, 2.78)
    for k in range(8):
        ang = k * (2.0 * pi / 8.0) + pi / 8.0
        base.rod(LAMP, (1.42 * cos(ang), 1.42 * sin(ang), .455),
                 (2.74 * cos(ang), 2.74 * sin(ang), .455), .030, 5, .016, level=1)
    for k in range(24):
        a0, a1 = k * (2.0 * pi / 24.0), (k + 1) * (2.0 * pi / 24.0)
        base.rod(SILVER, (2.72 * cos(a0), 2.72 * sin(a0), .452),
                 (2.72 * cos(a1), 2.72 * sin(a1), .452), .024, 5, .024, level=1)

    # Front Spawn Runway Exit (-Y)
    base.box(DARK, (0.0, -2.62, .42), (1.38, 1.48, .04), .01)
    for sx in (-.52, .52):
        base.box(LAMP, (sx, -2.68, .445), (.06, 1.24, .015), level=1)

    # 2. OCTAGONAL STAR-BASTION WALLS + 4 DIAGONAL IRON-BAMBOO PLASMA CLUSTER PYLONS!
    R_oct = 2.52
    # 4 Diagonal Iron-Bamboo Clusters at ±48° & ±132° (instantly unique RTS silhouette!)
    for a_deg in (-48.0, 48.0, -132.0, 132.0):
        ar = radians(a_deg)
        ox, oy = R_oct * sin(ar), -R_oct * cos(ar)
        build_bamboo_cluster_pylon(base, ox, oy, .40, (sin(ar), -cos(ar)), sc=1.0)

    # Sweeping Octagonal Curtain Walls (Side East/West, Rear North & Front Diagonal Approaches)
    wall_segs = [
        # (cx, cy, width, yaw_deg)
        (-2.36,  .00, 2.94,  90.0),   # West flank wall
        ( 2.36,  .00, 2.94, -90.0),   # East flank wall
        ( 0.00, 2.18, 3.12, 180.0),   # North rear wall
    ]
    for wx, wy, ww, wyaw in wall_segs:
        slab(base, BONE,   (wx, wy, .98),  (ww, .52, 1.12), rot=(0, 0, wyaw), chamfer=.06)
        slab(base, TEAM,   (wx, wy, 1.60), (ww * .98, .56, .18), rot=(0, 0, wyaw), chamfer=.04)
        slab(base, SILVER, (wx, wy, 1.50), (ww * 1.00, .57, .05), rot=(0, 0, wyaw), level=1)
        slab(base, LAMP,   (wx, wy, 1.16), (ww * .58, .55, .085), rot=(0, 0, wyaw), level=1)

    # 3. GRAND GOLDEN LẠC-BIRD WINGED ARCHWAY HANGAR GATE (-Y)!
    slab(base, BONE,   (0.0, -2.18, 1.24), (2.48, .58, 1.62), chamfer=.10)
    slab(base, TEAM,   (0.0, -2.22, 2.02), (2.34, .60, .24), chamfer=.06)
    # Sweeping Golden Lạc-Bird Wing Arch crowning the Hangar Portal!
    for s in (-1, 1):
        slab(base, SILVER, (s * .76, -2.52, 1.98), (.88, .16, .18),
             rot=(0, -s * 16, 0), chamfer=.03, taper=(.64, .82))
    orb(base, LAMP, (0.0, -2.56, 1.94), .12, 10)
    base.box(DARK, (0.0, -2.26, 1.02), (1.36, .48, 1.20), .04)
    base.box(LAMP, (0.0, -2.42, .98),  (1.06, .16, 1.02), .02)

    m.part('SpawnPoint', base, (0.0, -2.44, .44))
    m.part('DeployExit', base, (0.0, -3.75, .05))


# ---------------------------------------------------------------------------
# 2. Octagonal Jet-Citadel, Twin Giant Sloped Jet Pods & Phù Đổng Bamboo Spire
# ---------------------------------------------------------------------------

def build_phudong_jet_citadel(m, base):
    """Build octagonal Phù Đổng Jet-Citadel with Twin Giant Jet Pods & Iron-Bamboo Crown."""
    # 1. Stationary Lower Octagonal Bronze-Drum Citadel Pedestal (z = 0.45..2.54m)
    base.rod(DARK,   (0.0, .08, .45),  (0.0, .08, 1.56), 1.68, 8, 1.56)
    base.rod(BONE,   (0.0, .08, .58),  (0.0, .08, 2.34), 1.60, 8, 1.42)
    base.rod(TEAM,   (0.0, .08, 2.28), (0.0, .08, 2.52), 1.48, 8, 1.44)
    base.rod(SILVER, (0.0, .08, 2.48), (0.0, .08, 2.58), 1.50, 8, 1.46, level=1)
    base.box(DARK,   (0.0, -1.30, 1.90), (.74, .22, .88), .04, level=1)
    base.box(SILVER, (0.0, -1.40, 1.90), (.16, .05, .74), level=0)

    # 2. Telescoping Mid Jet-Citadel Tier ('MidCitadel') + TWIN GIANT SLOPED JET BOOSTERS!
    mid = m.part('MidCitadel', base, (0.0, .08, 2.54))
    mid.rod(DARK,   (0.0, .08, 2.52), (0.0, .08, 2.96), 1.28, 8, 1.26)
    mid.rod(BONE,   (0.0, .08, 2.90), (0.0, .08, 3.88), 1.44, 8, 1.34)
    mid.rod(TEAM,   (0.0, .08, 3.72), (0.0, .08, 3.96), 1.40, 8, 1.36)
    mid.rod(SILVER, (0.0, .08, 3.92), (0.0, .08, 4.02), 1.42, 8, 1.38, level=1)

    # Front Glowing Cyan Core flanked by Golden Đông Sơn Wing Trim (HQ Art!)
    mid.rod(DARK,   (0.0, -1.26, 3.40), (0.0, -1.44, 3.40), .35, 16, .31)
    mid.rod(SILVER, (0.0, -1.32, 3.40), (0.0, -1.47, 3.40), .29, 16, .26)
    orb(mid, LAMP,  (0.0, -1.46, 3.40), .22, 12)
    for s in (-1, 1):
        slab(mid, SILVER, (s * .64, -1.36, 3.46), (.56, .08, .12),
             rot=(0, -s * 14, -s * 16), chamfer=.02, level=1)

    # Flanking Shoulder Housings + TWIN COLOSSAL SLOPED ARMORED JET-BOOSTER PODS (HQ Art!)
    hq_jet_flares = [
        ('fire_thanh_giong', 'rx', [(0.00, 0.0), (.16, -24.0), (.84, -24.0), (1.00, 0.0)]),
    ]
    for s, tag in ((-1, 'L'), (1, 'R')):
        mid.box(BONE, (s * 1.46, .10, 3.56), (.62, 1.00, .80), .08)
        mid.rod(DARK,   (s * 1.46, -.38, 3.56), (s * 1.46, -.48, 3.56), .22, 12, .20, level=1)
        orb(mid, LAMP,  (s * 1.46, -.48, 3.56), .12, 10)
        mid.rod(DARK,   (s * 1.72, .24, 3.74), (s * 2.02, .52, 4.02), .20, 10, .18)

        jp = build_jet_booster_pod(
            m, mid, 'HQJetBooster' + tag,
            p_mount=(s * 2.06, .56, 4.08),
            dir_exhaust=(s * .38, .66, -.65),
            sc=1.42,
            flare_clips=hq_jet_flares,
        )
        for c in ('deploy', 'deploy_thanh_giong'):
            jp.motion(c, 'z', [(0.00, -.32), (.22, -.28), (.78, .03), (1.00, 0.0)])
        for c in ('fold', 'fold_thanh_giong'):
            jp.motion(c, 'z', [(0.00, 0.0), (.20, -.03), (.78, -.32), (1.00, -.32)])

    for c in ('deploy', 'deploy_thanh_giong'):
        mid.motion(c, 'z', [(0.00, -.44), (.16, -.40), (.74, .04), (1.00, 0.0)])
    for c in ('fold', 'fold_thanh_giong'):
        mid.motion(c, 'z', [(0.00, 0.0), (.24, -.04), (.82, -.44), (1.00, -.44)])

    # 3. Circular Panoramic Phù Đổng Command Bridge ('CommandBridge')
    bridge = m.part('CommandBridge', mid, (0.0, .08, 3.98))
    bridge.rod(DARK,   (0.0, .08, 3.96), (0.0, .08, 4.24), 1.08, 16, 1.06)
    bridge.rod(BONE,   (0.0, .08, 4.20), (0.0, .08, 4.44), 1.28, 16, 1.32)
    bridge.rod(INK,    (0.0, .08, 4.42), (0.0, .08, 4.84), 1.20, 16, 1.20)
    bridge.rod(LAMP,   (0.0, .08, 4.48), (0.0, .08, 4.78), 1.23, 16, 1.23)
    for k in range(8):
        ang = k * (2.0 * pi / 8.0)
        px, py = 1.24 * sin(ang), .08 - 1.24 * cos(ang)
        bridge.rod(BONE, (px, py, 4.40), (px, py, 4.90), .075, 6, .070)

    bridge.rod(TEAM,   (0.0, .08, 4.86), (0.0, .08, 5.06), 1.36, 16, 1.26)
    bridge.rod(BONE,   (0.0, .08, 5.02), (0.0, .08, 5.18), 1.18, 16, 1.06)
    bridge.rod(SILVER, (0.0, .08, 5.16), (0.0, .08, 5.24), .94,  16, .90, level=1)

    for s, label, spin_dir in ((-1, 'L', 1), (1, 'R', -1)):
        rx, ry, rz = s * .84, -.34, 5.18
        bridge.rod(DARK, (rx, ry, rz - .02), (rx, ry, rz + .14), .11, 10, .09)
        dish = m.part('RadarDish' + label, bridge, (rx, ry, rz + .12))
        dish.rod(STEEL, (rx, ry, rz + .10), (rx, ry, rz + .30), .040, 8, .032)
        dish.rod(DARK,  (rx, ry + .05, rz + .35), (rx, ry - .02, rz + .42), .065, 12, .25)
        dish.rod(BONE,  (rx, ry - .02, rz + .42), (rx, ry - .13, rz + .50), .27, 12, .24)
        orb(dish, LAMP, (rx, ry - .23, rz + .58), .032, 8, level=0)
        for clip, turns in (('idle_loop', 1), ('fire_ground', 1), ('fire_air', 2),
                            ('fire_thanh_giong', 3), ('deploy', 1), ('deploy_thanh_giong', 1),
                            ('fold', 1), ('fold_thanh_giong', 1)):
            dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    for c in ('deploy', 'deploy_thanh_giong'):
        bridge.motion(c, 'z', [(0.00, -.46), (.22, -.44), (.78, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_thanh_giong'):
        bridge.motion(c, 'z', [(0.00, 0.0), (.18, -.03), (.76, -.46), (1.00, -.46)])

    # 4. PURE PHÙ ĐỔNG LẠC-BIRD & IRON-BAMBOO SPIRE CROWN ('PhuDongSpireCrown' — ZERO head!)
    cy_c = .08
    crown = m.part('PhuDongSpireCrown', bridge, (0.0, cy_c, 5.22))

    # Gilded Đông Sơn Bronze-Drum Pedestal + Swept Twin Golden Lạc-Bird Wing Arches!
    crown.rod(DARK,   (0.0, cy_c, 5.20), (0.0, cy_c, 5.62), .62, 12, .52)
    crown.rod(SILVER, (0.0, cy_c, 5.42), (0.0, cy_c, 5.62), .56, 12, .50, level=1)
    crown.rod(LAMP,   (0.0, cy_c, 5.58), (0.0, cy_c, 5.68), .40, 12, .36)

    for s in (-1, 1):
        # Sweeping Twin Golden Lạc-Bird Wing Crest Arches framing the Bamboo Spire!
        w0 = Vector((s * .38, cy_c, 5.56))
        w1 = Vector((s * .76, cy_c, 5.96))
        w2 = Vector((s * .94, cy_c, 6.56))
        crown.rod(SILVER, tuple(w0), tuple(w1), .088, 8, .072)
        crown.rod(BONE,   tuple(w1), tuple(w2), .074, 8, .016)
        crown.rod(SILVER, tuple(w1), tuple(w1 + Vector((s * .24, 0, .18))), .052, 6, .010, level=1)
        # Forward Lạc-Bird golden chest medallion
        slab(crown, TEAM, (s * .34, cy_c - .24, 5.66), (.16, .18, .28),
             rot=(0, -s * 18, 0), chamfer=.03, level=1)

    # COLOSSAL SKYWARD IRON-BAMBOO PLASMA SPEAR SPIRE ('IronBambooSpire' -> 'PhuDongFireOrigin')!
    spire = m.part('IronBambooSpire', crown, (0.0, cy_c, 5.60))
    p_sp_tip, _ = build_iron_bamboo_spear(
        spire, Vector((0.0, cy_c, 5.72)), Vector((0.0, 0.0, 1.0)),
        edge_hint=(1.0, 0.0, 0.0), l_below=.28, l_above=2.48, sc=.96, with_arcs=True
    )
    waves(spire, 'idle_loop', 'z', .034)
    spire.motion('fire_thanh_giong', 'z', [(0.00, 0.0), (.18, .58), (.82, .62), (1.00, 0.0)])
    spire.motion('fire_thanh_giong', 'rz', [(k / 16, 360.0 * k / 16) for k in range(17)])

    build_antenna(m, bridge, (-.66, .74, 5.20), height=1.56, label='0', beacon=True, sway_deg=2.8)
    build_antenna(m, bridge, ( .66, .74, 5.20), height=1.06, label='1', beacon=False, sway_deg=2.4)

    for c in ('deploy', 'deploy_thanh_giong'):
        crown.motion(c, 'z', [(0.00, -.52), (.26, -.48), (.82, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_thanh_giong'):
        crown.motion(c, 'z', [(0.00, 0.0), (.16, -.03), (.74, -.52), (1.00, -.52)])

    # Exact Godot Commander Skill Origin at the Iron-Bamboo Spire Apex!
    m.part('PhuDongFireOrigin', spire, tuple(p_sp_tip + Vector((0.0, 0.0, .08))))


# ---------------------------------------------------------------------------
# 3. Phù Đổng Defense Batteries (Gate-Flank Duals + East/West Bastion Quad AAs)
# ---------------------------------------------------------------------------

def build_phudong_defense_turrets(m, base):
    """Build 2 front dual-barrel ground turrets & 2 flank bastion quad-barrel AA batteries."""
    burst_a = [(0, 0), (.10, .14), (.28, .02), (.55, 0), (.65, .14), (.82, .02), (1, 0)]
    burst_b = [(0, 0), (.26, 0), (.36, .14), (.52, .02), (.74, 0), (.84, .14), (.96, .02), (1, 0)]

    for s, label, keys in ((-1, 'L', burst_a), (1, 'R', burst_b)):
        tx, ty, tz = s * 1.18, -1.96, 1.98
        base.rod(DARK, (tx, ty, tz - .06), (tx, ty, tz + .10), .34, 8, .30)
        tur = m.part('TurretF' + label, base, (tx, ty, tz + .08))
        slab(tur, BONE, (tx, ty + .04, tz + .26), (.54, .60, .34), chamfer=.10, taper=(.84, .88))
        tur.box(TEAM, (tx, ty + .08, tz + .44), (.36, .34, .07), .02, level=1)
        waves(tur, 'idle_loop', 'rz', s * 20.0)
        for c in ('deploy', 'deploy_thanh_giong'):
            tur.motion(c, 'rz', [(0.00, -s * 24.0), (.75, 0.0), (1.00, 0.0)])
        for c in ('fold', 'fold_thanh_giong'):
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
        tx, ty, tz = s * 2.18, -.16, 1.84
        base.rod(BONE,   (tx, ty, .44), (tx, ty, tz + .08), .62, 8, .56)
        base.rod(SILVER, (tx, ty, tz),  (tx, ty, tz + .12), .60, 8, .56, level=1)
        base.rod(DARK,   (tx, ty, tz + .08), (tx, ty, tz + .24), .44, 12, .40)

        tur = m.part('MidTurret' + label, base, (tx, ty, tz + .22))
        slab(tur, BONE, (tx, ty + .08, tz + .48), (.82, .86, .52), chamfer=.12, taper=(.88, .88))
        tur.box(TEAM, (tx, ty + .12, tz + .74), (.58, .52, .10), .03, level=1)
        waves(tur, 'idle_loop', 'rz', -s * 16.0)
        for c in ('deploy', 'deploy_thanh_giong'):
            tur.motion(c, 'z', [(0.00, -.24), (.20, -.22), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_thanh_giong'):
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

    m.part('GroundMuzzle', base, (0.0, -2.84, 2.26))
    m.part('AirMuzzle', base, (0.0, -1.30, 2.34))


# ---------------------------------------------------------------------------
# Main Thánh Gióng Phù Đổng Command HQ Assembly
# ---------------------------------------------------------------------------

def build_hq_thanh_giong(lod):
    m = Model('ThanhGiongCommandHQ', 105, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_phudong_star_perimeter(m, base, lod)
    build_phudong_jet_citadel(m, base)
    build_phudong_defense_turrets(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='hq_thanh_giong',
        build_fn=build_hq_thanh_giong,
        theme=GIONG_THEME,
        accent_cfg=GIONG_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.8,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )