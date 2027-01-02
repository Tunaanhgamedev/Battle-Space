"""Standalone Command Headquarters: Tổng Hành Dinh Miyamoto Musashi — Five Rings Tenshukaku HQ.
Bespoke Japanese Samurai Castle & Musashi Budokan Silhouette (ZERO generic box / NO head!):
  - Instantly recognizable from RTS top-down view as Miyamoto Musashi's Dojo Fortress:
      * Circular illuminated plinth etched with the 5 Interlocking Glowing Cyan Zen Rings
        (Gorin no Sho / Five Rings Floor Seal)!
      * Stepped sloping Ishigaki Japanese castle stone-armor walls anchored by 4 Traditional
        Upturned-Eave Samurai Pagoda Watchtowers (sweeping curved cobalt roofs & gold finials!)
        and a Grand Sweeping-Eave Samurai Torii Castle Gatehouse (-Y)!
  - Central Telescoping Octagonal Tenshukaku Castle Keep ('MidCitadel' -> 'CommandBridge' ->
    'FiveRingsCrown'):
      * Mid-tier flanks carry Twin Oversized Curved Blue-and-Gold Samurai O-Sode Shield Walls
        plus Twin Pivoting Swept Plasma Katana Wing-Blades ('HQKatanaWingL/R', exact homage
        to the Musashi HQ concept art!).
      * Sweeping Pagoda-Roofed Circular Observatory Bridge ('CommandBridge') crowned by a Pure
        Five Rings & Niten Ichi-ryū Monument: 5 Continuously Orbiting Glowing Cyan Zen Rings
        ('FiveRingsOrbiter') encircling Twin Giant Crossed Katana & Wakizashi Plasma Blades
        ('NitenCrownSpire' -> 'FiveRingsOrigin')!
  - Exact Commander Skill Clip: 'fire_miyamoto_musashi' (matches JSON "hq_anim_clip":
    "fire_miyamoto_musashi") — elevates & spins the crossed Niten blades, accelerates the
    Five Rings Orbiter to 1080° & sweeps both flank Katana Wings to unleash Five Rings Cut!
  - Full Telescoping Transform Clips: 'deploy' / 'deploy_miyamoto_musashi' & 'fold' / 'fold_miyamoto_musashi'.
Uses shared modules from unit_core.py + Katana builder from titan_miyamoto_musashi.py.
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
from titan_miyamoto_musashi import (
    MUSASHI_THEME, MUSASHI_PLASMA,
    build_katana_blade,
)

REF_IMAGE = 'Gemini_Generated_Image_f5c1d7550d43a22d (2).png'

# Exact clip name matching JSON commander_skill.hq_anim_clip = "fire_miyamoto_musashi"
EXTRA_CLIPS = {
    'fire_miyamoto_musashi':   (236, 48),
    'deploy_miyamoto_musashi': (292, 36),
    'fold_miyamoto_musashi':   (336, 36),
}


# ---------------------------------------------------------------------------
# Helper: Traditional Upturned-Eave Japanese Pagoda Roof Cap
# ---------------------------------------------------------------------------

def build_pagoda_roof(part, cx, cy, z0, w_base=.88, h_roof=.42, sc=1.0):
    """Build a crisp upturned Japanese samurai castle pagoda roof with brass ridge & finial."""
    w = w_base * sc
    h = h_roof * sc
    # Flared sweeping lower eaves -> steep upper pyramid -> golden ridge & finial spire
    slab(part, TEAM,   (cx, cy, z0 + h * .18), (w * 1.18, w * 1.18, h * .28),
         chamfer=.05 * sc, taper=(.72, .72))
    slab(part, TEAM,   (cx, cy, z0 + h * .58), (w * .84,  w * .84,  h * .52),
         chamfer=.04 * sc, taper=(.22, .22))
    slab(part, SILVER, (cx, cy, z0 + h * .10), (w * 1.22, w * 1.22, .04 * sc),
         chamfer=.02 * sc, level=1)
    # 4 upturned samurai roof corner eaves pointing outward-up!
    for sx in (-1, 1):
        for sy in (-1, 1):
            p0 = (cx + sx * w * .44, cy + sy * w * .44, z0 + h * .16)
            p1 = (cx + sx * w * .68, cy + sy * w * .68, z0 + h * .34)
            part.rod(SILVER, p0, p1, .036 * sc, 5, .012 * sc, level=1)
    part.rod(SILVER, (cx, cy, z0 + h * .80), (cx, cy, z0 + h * 1.38), .036 * sc, 6, .010 * sc, level=1)


# ---------------------------------------------------------------------------
# 1. Five-Rings Zen Floor Plinth, Ishigaki Walls, 4 Pagoda Towers & Torii Gate
# ---------------------------------------------------------------------------

def build_budokan_castle_perimeter(m, base, lod):
    """Build Five-Rings etched plinth, sloping Ishigaki castle walls, 4 Pagodas & Torii Gate."""
    # 1. Illuminated Circular Plinth (r = 3.46m standard footprint)
    base.rod(DARK,  (0.0, 0.0, .00), (0.0, 0.0, .34), 3.46, 32, 3.40)
    base.rod(LAMP,  (0.0, 0.0, .14), (0.0, 0.0, .24), 3.47, 32, 3.45)
    base.rod(STEEL, (0.0, 0.0, .32), (0.0, 0.0, .42), 3.22, 32, 3.20)

    # Signature 5 INTERLOCKING GLOWING CYAN ZEN RINGS (NGŨ LUÂN — FIVE RINGS!) on courtyard floor!
    base.rod(DARK, (0.0, 0.0, .40), (0.0, 0.0, .45), 2.82, 24, 2.82)
    ring_centers = [
        (0.0, 0.0, 1.56),   # Void (Center Ring)
        (-1.42, -1.42, .92), ( 1.42, -1.42, .92),   # Earth & Water
        (-1.42,  1.42, .92), ( 1.42,  1.42, .92),   # Fire & Wind
    ]
    for rcx, rcy, rr in ring_centers:
        for k in range(18):
            a0, a1 = k * (2.0 * pi / 18.0), (k + 1) * (2.0 * pi / 18.0)
            base.rod(LAMP, (rcx + rr * cos(a0), rcy + rr * sin(a0), .455),
                     (rcx + rr * cos(a1), rcy + rr * sin(a1), .455), .024, 5, .024, level=1)

    # Front Spawn Runway Exit (-Y)
    base.box(DARK, (0.0, -2.62, .42), (1.38, 1.48, .04), .01)
    for sx in (-.52, .52):
        base.box(LAMP, (sx, -2.68, .445), (.06, 1.24, .015), level=1)

    # 2. SLOPING ISHIGAKI JAPANESE CASTLE PERIMETER + 4 UPTURNED-EAVE PAGODA WATCHTOWERS!
    R_pg = 2.46
    for sx in (-1, 1):
        for sy in (-1, 1):
            wx, wy = sx * 2.02, sy * 1.88
            # Tapered Japanese stone-armor Ishigaki tower base + white timber upper gallery
            slab(base, DARK, (wx, wy, .74),  (.86, .86, .66), chamfer=.06, taper=(.84, .84))
            slab(base, BONE, (wx, wy, 1.48), (.72, .72, .88), chamfer=.06, taper=(.90, .90))
            slab(base, LAMP, (wx, wy, 1.98), (.66, .66, .14), chamfer=.03)
            # Sweeping Upturned-Eave Japanese Pagoda Roof (instantly distinctive Samurai silhouette!)
            build_pagoda_roof(base, wx, wy, 2.06, w_base=.84, h_roof=.52, sc=1.0)

    # Sloped Ishigaki Curtain Walls connecting the 4 Pagoda Towers (East, West & North)
    for wx, wy, ww, wyaw in ((-2.06, .00, 3.04, 90.0), (2.06, .00, 3.04, -90.0), (0.0, 1.92, 3.36, 180.0)):
        slab(base, DARK,   (wx, wy, .68),  (ww, .68, .54), rot=(0, 0, wyaw), chamfer=.05, taper=(.94, .84))
        slab(base, BONE,   (wx, wy, 1.26), (ww, .52, .68), rot=(0, 0, wyaw), chamfer=.05)
        slab(base, TEAM,   (wx, wy, 1.66), (ww * .98, .66, .18), rot=(0, 0, wyaw), chamfer=.04, taper=(.96, .82))
        slab(base, SILVER, (wx, wy, 1.56), (ww * 1.00, .58, .045), rot=(0, 0, wyaw), level=1)

    # 3. GRAND SWEPT-EAVE SAMURAI TORII GATEHOUSE (-Y)!
    slab(base, BONE,   (0.0, -1.96, 1.22), (2.56, .64, 1.56), chamfer=.08)
    # Iconic Sweeping Curved Torii Kasagi Beam + Blue Samurai Gate Roof Eaves!
    slab(base, TEAM,   (0.0, -1.96, 2.06), (3.12, .86, .24), chamfer=.06, taper=(.88, .80))
    slab(base, SILVER, (0.0, -1.96, 2.24), (2.84, .68, .10), chamfer=.04, level=1)
    for s in (-1, 1):
        base.rod(SILVER, (s * 1.24, -1.96, 2.08), (s * 1.66, -1.96, 2.28), .075, 6, .035)
    base.box(DARK, (0.0, -2.06, 1.02), (1.36, .52, 1.20), .04)
    base.box(LAMP, (0.0, -2.22, .98),  (1.06, .16, 1.02), .02)

    m.part('SpawnPoint', base, (0.0, -2.30, .44))
    m.part('DeployExit', base, (0.0, -3.75, .05))


# ---------------------------------------------------------------------------
# 2. Octagonal Tenshukaku Keep, O-Sode Shield Walls, Katana Wings & Five Rings
# ---------------------------------------------------------------------------

def build_tenshukaku_keep_and_five_rings(m, base):
    """Build Samurai Tenshukaku Keep with O-Sode Flanks, Katana Wings & Orbiting Five Rings."""
    # 1. Stationary Lower Sloped Ishigaki Octagonal Castle Pedestal (z = 0.45..2.54m)
    base.rod(DARK,   (0.0, .06, .45),  (0.0, .06, 1.48), 1.72, 8, 1.54)
    base.rod(BONE,   (0.0, .06, 1.38), (0.0, .06, 2.34), 1.56, 8, 1.42)
    base.rod(TEAM,   (0.0, .06, 2.24), (0.0, .06, 2.52), 1.66, 8, 1.36)  # Flared castle tier eaves!
    base.rod(SILVER, (0.0, .06, 2.48), (0.0, .06, 2.58), 1.46, 8, 1.42, level=1)

    # 2. Telescoping Mid Tenshukaku Tier ('MidCitadel') + O-SODE SHIELD WALLS + KATANA WINGS!
    mid = m.part('MidCitadel', base, (0.0, .06, 2.54))
    mid.rod(DARK,   (0.0, .06, 2.52), (0.0, .06, 2.94), 1.24, 8, 1.22)
    mid.rod(BONE,   (0.0, .06, 2.88), (0.0, .06, 3.86), 1.40, 8, 1.30)
    mid.rod(TEAM,   (0.0, .06, 3.70), (0.0, .06, 3.96), 1.56, 8, 1.28)  # Sweeping pagoda tier eaves!
    mid.rod(SILVER, (0.0, .06, 3.92), (0.0, .06, 4.02), 1.36, 8, 1.32, level=1)
    mid.rod(DARK,   (0.0, -1.24, 3.40), (0.0, -1.42, 3.40), .34, 16, .30)
    mid.rod(SILVER, (0.0, -1.30, 3.40), (0.0, -1.45, 3.40), .28, 16, .25, level=1)
    orb(mid, LAMP,  (0.0, -1.44, 3.40), .21, 12)

    # Flanking Samurai Bastions + GIANT O-SODE SHIELD WALLS + PIVOTING PLASMA KATANA WINGS (HQ Art!)
    for s, tag in ((-1, 'L'), (1, 'R')):
        mid.box(BONE, (s * 1.44, .06, 3.54), (.56, .94, .76), .08)
        mid.rod(DARK, (s * 1.44, -.40, 3.54), (s * 1.44, -.50, 3.54), .22, 12, .20, level=1)
        orb(mid, LAMP, (s * 1.44, -.50, 3.54), .12, 10)

        # Oversized 4-Tier Curved Royal-Blue & Brass O-Sode Samurai Shield Plate on outer flank!
        for idx_s, z_s in enumerate((3.82, 3.60, 3.38, 3.16)):
            slab(mid, TEAM,   (s * (1.80 + idx_s * .03), .06, z_s), (.14, .88, .20),
                 rot=(0, -s * (14 + idx_s * 5), 0), chamfer=.035)
            slab(mid, SILVER, (s * (1.84 + idx_s * .03), .06, z_s - .07), (.10, .90, .04),
                 rot=(0, -s * (14 + idx_s * 5), 0), level=1)

        # Swept Skyward Plasma Katana Wing-Blade mounted on each Tenshukaku shoulder (HQ Art!)
        kx, ky, kz = s * 1.38, .06, 4.02
        mid.rod(DARK, (kx, ky, 3.88), (kx, ky, kz + .06), .20, 10, .18)
        kw = m.part('HQKatanaWing' + tag, mid, (kx, ky, kz))
        e_kw = Vector((s * .76, 0.0, .65)).normalized()
        build_katana_blade(kw, Vector((kx, ky, kz)), e_kw, edge_hint=(s * .65, 0.0, -.76),
                           blade_len=1.68, hilt_len=.26, sc=.96, include_hilt=True)
        waves(kw, 'idle_loop', 'ry', s * 2.5)
        kw.motion('fire_miyamoto_musashi', 'ry', [
            (0.00, 0.0), (.16, -s * 28.0), (.34, s * 24.0), (.52, -s * 28.0),
            (.70, s * 24.0), (.86, -s * 14.0), (1.00, 0.0),
        ])
        for c in ('deploy', 'deploy_miyamoto_musashi'):
            kw.motion(c, 'z', [(0.00, -.30), (.22, -.26), (.78, .03), (1.00, 0.0)])
        for c in ('fold', 'fold_miyamoto_musashi'):
            kw.motion(c, 'z', [(0.00, 0.0), (.20, -.03), (.78, -.30), (1.00, -.30)])

    for c in ('deploy', 'deploy_miyamoto_musashi'):
        mid.motion(c, 'z', [(0.00, -.44), (.16, -.40), (.74, .04), (1.00, 0.0)])
    for c in ('fold', 'fold_miyamoto_musashi'):
        mid.motion(c, 'z', [(0.00, 0.0), (.24, -.04), (.82, -.44), (1.00, -.44)])

    # 3. 360° PAGODA-ROOFED TENSHUKAKU OBSERVATORY COMMAND BRIDGE ('CommandBridge')!
    bridge = m.part('CommandBridge', mid, (0.0, .06, 3.98))
    bridge.rod(DARK,   (0.0, .06, 3.96), (0.0, .06, 4.24), 1.06, 16, 1.04)
    bridge.rod(BONE,   (0.0, .06, 4.20), (0.0, .06, 4.44), 1.26, 16, 1.30)
    bridge.rod(INK,    (0.0, .06, 4.42), (0.0, .06, 4.84), 1.18, 16, 1.18)
    bridge.rod(LAMP,   (0.0, .06, 4.48), (0.0, .06, 4.78), 1.21, 16, 1.21)
    for k in range(8):
        ang = k * (2.0 * pi / 8.0)
        px, py = 1.22 * sin(ang), .06 - 1.22 * cos(ang)
        bridge.rod(BONE, (px, py, 4.40), (px, py, 4.90), .072, 6, .068)

    # Flared Japanese Castle Swept Pagoda Eave Roof atop Command Bridge!
    bridge.rod(TEAM,   (0.0, .06, 4.86), (0.0, .06, 5.10), 1.54, 8, 1.16)
    bridge.rod(SILVER, (0.0, .06, 4.84), (0.0, .06, 4.90), 1.58, 8, 1.54, level=1)
    bridge.rod(BONE,   (0.0, .06, 5.06), (0.0, .06, 5.20), 1.14, 8, 1.02)

    for s, label, spin_dir in ((-1, 'L', 1), (1, 'R', -1)):
        rx, ry, rz = s * .84, -.34, 5.18
        bridge.rod(DARK, (rx, ry, rz - .02), (rx, ry, rz + .14), .11, 10, .09)
        dish = m.part('RadarDish' + label, bridge, (rx, ry, rz + .12))
        dish.rod(STEEL, (rx, ry, rz + .10), (rx, ry, rz + .30), .040, 8, .032)
        dish.rod(DARK,  (rx, ry + .05, rz + .35), (rx, ry - .02, rz + .42), .065, 12, .25)
        dish.rod(BONE,  (rx, ry - .02, rz + .42), (rx, ry - .13, rz + .50), .27, 12, .24)
        orb(dish, LAMP, (rx, ry - .23, rz + .58), .032, 8, level=0)
        for clip, turns in (('idle_loop', 1), ('fire_ground', 1), ('fire_air', 2),
                            ('fire_miyamoto_musashi', 3), ('deploy', 1), ('deploy_miyamoto_musashi', 1),
                            ('fold', 1), ('fold_miyamoto_musashi', 1)):
            dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    for c in ('deploy', 'deploy_miyamoto_musashi'):
        bridge.motion(c, 'z', [(0.00, -.46), (.22, -.44), (.78, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_miyamoto_musashi'):
        bridge.motion(c, 'z', [(0.00, 0.0), (.18, -.03), (.76, -.46), (1.00, -.46)])

    # 4. PURE FIVE RINGS & NITEN CROSSED DAISHO MONUMENT CROWN ('FiveRingsCrown' — ZERO head!)
    cy_c = .06
    crown = m.part('FiveRingsCrown', bridge, (0.0, cy_c, 5.20))

    crown.rod(DARK,   (0.0, cy_c, 5.18), (0.0, cy_c, 5.60), .60, 8, .50)
    crown.rod(SILVER, (0.0, cy_c, 5.40), (0.0, cy_c, 5.60), .54, 8, .48, level=1)
    crown.rod(LAMP,   (0.0, cy_c, 5.56), (0.0, cy_c, 5.66), .38, 12, .34)

    # TWIN GIANT CROSSED KATANA & WAKIZASHI PLASMA BLADES ('NitenCrownSpire' -> 'FiveRingsOrigin')!
    spire = m.part('NitenCrownSpire', crown, (0.0, cy_c, 5.62))
    p_cr = Vector((0.0, cy_c, 6.08))
    ang_x = radians(32.0)
    # Right-leaning giant Katana + Left-leaning Wakizashi forming the Niten Ichi-ryū X-emblem!
    e_k = Vector(( sin(ang_x), 0.0, cos(ang_x))).normalized()
    e_w = Vector((-sin(ang_x), 0.0, cos(ang_x))).normalized()
    build_katana_blade(spire, p_cr - e_k * .52, e_k, edge_hint=( cos(ang_x), 0.0, -sin(ang_x)),
                       blade_len=2.12, hilt_len=.46, sc=1.0, include_hilt=True)
    build_katana_blade(spire, p_cr - e_w * .40, e_w, edge_hint=(-cos(ang_x), 0.0, -sin(ang_x)),
                       blade_len=1.68, hilt_len=.38, sc=1.0, include_hilt=True)
    waves(spire, 'idle_loop', 'z', .034)
    spire.motion('fire_miyamoto_musashi', 'z',  [(0.00, 0.0), (.18, .58), (.82, .62), (1.00, 0.0)])
    spire.motion('fire_miyamoto_musashi', 'rz', [(k / 16, 360.0 * k / 16) for k in range(17)])

    # 5 CONTINUOUSLY ORBITING GLOWING CYAN ZEN RINGS (NGŨ LUÂN — 'FiveRingsOrbiter')!
    c_fr = Vector((0.0, cy_c, 6.52))
    fr_orb = m.part('FiveRingsOrbiter', crown, tuple(c_fr))
    for k in range(5):
        ang = k * (2.0 * pi / 5.0)
        rc = c_fr + Vector((.96 * cos(ang), .96 * sin(ang), .12 * sin(ang * 2.0)))
        r_ring = .30
        n_s = 14
        # Each Zen ring tilted tangentially around the crossed Niten blades!
        e_t = Vector((-sin(ang), cos(ang), 0.0))
        e_u = Vector((0.0, 0.0, 1.0))
        for j in range(n_s):
            b0, b1 = j * (2.0 * pi / n_s), (j + 1) * (2.0 * pi / n_s)
            q0 = rc + (e_t * cos(b0) + e_u * sin(b0)) * r_ring
            q1 = rc + (e_t * cos(b1) + e_u * sin(b1)) * r_ring
            fr_orb.rod(LAMP,   tuple(q0), tuple(q1), .018, 5, .018, level=2)
            fr_orb.rod(ACCENT, tuple(q0), tuple(q1), .034, 5, .034, level=0)

    for clip, turns in (('idle_loop', 1), ('fire_ground', 1), ('fire_air', 2),
                        ('fire_miyamoto_musashi', 3), ('deploy', 1), ('deploy_miyamoto_musashi', 1),
                        ('fold', 1), ('fold_miyamoto_musashi', 1)):
        fr_orb.motion(clip, 'rz', [(i / 16, 360.0 * turns * i / 16) for i in range(17)])

    build_antenna(m, bridge, (-.66, .74, 5.20), height=1.56, label='0', beacon=True, sway_deg=2.8)
    build_antenna(m, bridge, ( .66, .74, 5.20), height=1.06, label='1', beacon=False, sway_deg=2.4)

    for c in ('deploy', 'deploy_miyamoto_musashi'):
        crown.motion(c, 'z', [(0.00, -.52), (.26, -.48), (.82, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_miyamoto_musashi'):
        crown.motion(c, 'z', [(0.00, 0.0), (.16, -.03), (.74, -.52), (1.00, -.52)])

    # Exact Godot Commander Skill Origin at the Five Rings Niten Apex!
    m.part('FiveRingsOrigin', spire, (0.0, cy_c, 7.82))


# ---------------------------------------------------------------------------
# 3. Samurai Castle Defense Batteries (Gatehouse Duals + Courtyard Quad AAs)
# ---------------------------------------------------------------------------

def build_budokan_defense_turrets(m, base):
    """Build 2 front Samurai Gate dual cannons & 2 elevated Ishigaki-Terrace Quad AAs."""
    burst_a = [(0, 0), (.10, .14), (.28, .02), (.55, 0), (.65, .14), (.82, .02), (1, 0)]
    burst_b = [(0, 0), (.26, 0), (.36, .14), (.52, .02), (.74, 0), (.84, .14), (.96, .02), (1, 0)]

    for s, label, keys in ((-1, 'L', burst_a), (1, 'R', burst_b)):
        tx, ty, tz = s * 1.18, -1.96, 2.24
        base.rod(DARK, (tx, ty, tz - .06), (tx, ty, tz + .10), .34, 8, .30)
        tur = m.part('TurretF' + label, base, (tx, ty, tz + .08))
        slab(tur, BONE, (tx, ty + .04, tz + .26), (.54, .60, .34), chamfer=.10, taper=(.84, .88))
        tur.box(TEAM, (tx, ty + .08, tz + .44), (.36, .34, .07), .02, level=1)
        waves(tur, 'idle_loop', 'rz', s * 20.0)
        for c in ('deploy', 'deploy_miyamoto_musashi'):
            tur.motion(c, 'rz', [(0.00, -s * 24.0), (.75, 0.0), (1.00, 0.0)])
        for c in ('fold', 'fold_miyamoto_musashi'):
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
        tx, ty, tz = s * 2.04, -.26, 1.84
        base.rod(DARK,   (tx, ty, .44), (tx, ty, tz + .08), .62, 8, .54)
        base.rod(SILVER, (tx, ty, tz),  (tx, ty, tz + .12), .58, 8, .54, level=1)
        base.rod(DARK,   (tx, ty, tz + .08), (tx, ty, tz + .24), .44, 12, .40)

        tur = m.part('MidTurret' + label, base, (tx, ty, tz + .22))
        slab(tur, BONE, (tx, ty + .08, tz + .48), (.82, .86, .52), chamfer=.12, taper=(.88, .88))
        tur.box(TEAM, (tx, ty + .12, tz + .74), (.58, .52, .10), .03, level=1)
        waves(tur, 'idle_loop', 'rz', -s * 16.0)
        for c in ('deploy', 'deploy_miyamoto_musashi'):
            tur.motion(c, 'z', [(0.00, -.24), (.20, -.22), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_miyamoto_musashi'):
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

    m.part('GroundMuzzle', base, (0.0, -2.84, 2.52))
    m.part('AirMuzzle', base, (0.0, -1.40, 2.34))


# ---------------------------------------------------------------------------
# Main Miyamoto Musashi Command HQ Assembly
# ---------------------------------------------------------------------------

def build_hq_miyamoto_musashi(lod):
    m = Model('MiyamotoMusashiCommandHQ', 109, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_budokan_castle_perimeter(m, base, lod)
    build_tenshukaku_keep_and_five_rings(m, base)
    build_budokan_defense_turrets(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='hq_miyamoto_musashi',
        build_fn=build_hq_miyamoto_musashi,
        theme=MUSASHI_THEME,
        accent_cfg=MUSASHI_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.8,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )