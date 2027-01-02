"""Standalone Command Headquarters: Tổng Hành Dinh Spartacus — Roman Colosseum Arena HQ.
Bespoke Circular Amphitheater Silhouette (ZERO generic square fortress / corner watchtowers!):
  - Instantly recognizable from RTS top-down view as a Roman Colosseum Arena:
      * Sweeping 10-bay curved Colosseum colonnade arcade (R = 2.66m) with fluted white-bronze
        columns, recessed viewing arches, royal-blue parapet band & golden arena banners!
      * Grand Front Roman Triumphal Arch Hangar Gate (-Y) with keystone & glowing spawn bay.
      * Asymmetric Gladiator Grandstand Batteries: 2 front arch-pier dual cannons ('TurretFL/R')
        and 2 elevated curved-grandstand Quad AA batteries ('MidTurretL/R') shielded by curved
        layered Roman Manica armor plates!
  - Central Telescoping Circular Arena Core ('MidCitadel' -> 'CommandBridge' -> 'GladiatorArenaCrown'):
      * 16-sided stepped circular fighting pit podium (NOT a square tower!) ringed by 4 Iron
        Shackle Anchor Pylons trailing 4 giant dangling broken 3D iron chains crackling with
        cyan sparks ('HQBrokenChain0..3')!
      * Cylindrical 8-pillar panoramic Roman Emperor's Box ('CommandBridge') crowned by Twin
        Crossed Curved Gladiator Blades (±38°), a Giant Shattered Iron Shackle Ring, and the
        skyward Arena War-Spear Spire ('ArenaSpearSpire' -> 'GladiatorWrathOrigin')!
  - Preserves ALL exact Godot markers & clips ('fire_spartacus', 'deploy', 'fold',
    'deploy_spartacus', 'fold_spartacus', 'SpawnPoint', 'DeployExit', 'GroundMuzzleL/R', 'AirMuzzleL/R').
Uses shared modules from unit_core.py + Blade & Broken Chain builders from titan_spartacus.py.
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
from titan_spartacus import (
    SPARTACUS_THEME, SPARTACUS_PLASMA,
    build_gladiator_blade, build_broken_iron_chain,
)

REF_IMAGE = 'Gemini_Generated_Image_a259b3e36acd0b7c.png'

EXTRA_CLIPS = {
    'fire_spartacus': (236, 48),
    'deploy_spartacus': (292, 36),
    'fold_spartacus': (336, 36),
}


# ---------------------------------------------------------------------------
# 1. Circular Plinth, 10-Bay Curved Colosseum Arcade & Roman Triumphal Gate
# ---------------------------------------------------------------------------

def build_colosseum_ring_and_gate(m, base, lod):
    """Build circular illuminated plinth, curved Roman Colosseum amphitheater wall & Triumphal Gate."""
    # 1. Illuminated Circular Plinth (standard r = 3.46m footprint for Godot grid alignment)
    base.rod(DARK,   (0.0, 0.0, .00), (0.0, 0.0, .34), 3.46, 32, 3.40)
    base.rod(LAMP,   (0.0, 0.0, .14), (0.0, 0.0, .24), 3.47, 32, 3.45)
    base.rod(STEEL,  (0.0, 0.0, .32), (0.0, 0.0, .42), 3.22, 32, 3.20)
    # Recessed dark-stone Colosseum arena floor circle ringed with a glowing cyan combat line!
    base.rod(DARK,   (0.0, 0.0, .40), (0.0, 0.0, .46), 2.52, 24, 2.52)
    base.rod(LAMP,   (0.0, 0.0, .43), (0.0, 0.0, .465), 2.16, 24, 2.16, level=1)
    base.rod(STEEL,  (0.0, 0.0, .44), (0.0, 0.0, .47), 2.08, 24, 2.08, level=1)

    # Front Spawn Runway Exit (-Y)
    base.box(DARK, (0.0, -2.62, .42), (1.38, 1.48, .04), .01)
    for sx in (-.52, .52):
        base.box(LAMP, (sx, -2.68, .445), (.06, 1.24, .015), level=1)

    # 2. CURVED 10-BAY ROMAN COLOSSEUM COLONNADE RING (spans +30° .. +330° around center!)
    # Completely replaces the generic square fortress wall + 4 corner towers!
    R_wall = 2.62
    n_bays = 10
    ang_start = 34.0
    ang_end   = 326.0
    step_deg = (ang_end - ang_start) / n_bays

    # Build 11 heavy Roman amphitheater piers + 10 curved arched gallery bays between them!
    for k in range(n_bays + 1):
        a_deg = ang_start + k * step_deg
        ar = radians(a_deg)
        # Convention: 0° = front (-Y), 90° = right (+X), 180° = back (+Y), 270° = left (-X)
        px = R_wall * sin(ar)
        py = -R_wall * cos(ar)

        # Tall Fluted White & Bronze Roman Colosseum Pier Column (z = 0.40..2.18m!)
        base.rod(DARK,   (px, py, .40), (px, py, .64), .26, 8, .24)
        base.rod(BONE,   (px, py, .60), (px, py, 2.02), .22, 8, .20)
        base.rod(SILVER, (px, py, 1.94), (px, py, 2.14), .25, 8, .27, level=1)
        # Roman bronze torch finial / battle standard pole crowning alternating outer piers!
        if k % 2 == 0:
            base.rod(TEAM,   (px, py, 2.12), (px, py, 2.38), .14, 8, .12, level=1)
            base.rod(SILVER, (px, py, 2.36), (px, py, 2.68), .035, 6, .012, level=1)
            orb(base, LAMP,  (px, py, 2.40), .085, 8, level=0)

        # Curved Arcade Wall Bay connecting pier k -> pier k+1
        if k < n_bays:
            a_mid = radians(a_deg + step_deg * .5)
            mx = R_wall * sin(a_mid)
            my = -R_wall * cos(a_mid)
            # Tangent orientation along circle
            yaw_bay = a_deg + step_deg * .5
            bay_w = 2.0 * R_wall * sin(radians(step_deg * .5)) + .08
            # Lower curved podium wall + recessed dark Colosseum arch gallery + upper parapet!
            slab(base, BONE,   (mx, my, .82),  (bay_w, .48, .82), rot=(0, 0, yaw_bay), chamfer=.05)
            slab(base, DARK,   (mx, my, 1.44), (bay_w * .88, .36, .52), rot=(0, 0, yaw_bay), chamfer=.03)
            # Glowing cyan inner arena window slit visible through each Colosseum arch!
            slab(base, LAMP,   (mx, my, 1.44), (bay_w * .44, .39, .18), rot=(0, 0, yaw_bay), chamfer=.02, level=1)
            # Upper Royal-Blue & Bronze Roman Entablature Lintel crowning the arcade!
            slab(base, BONE,   (mx, my, 1.84), (bay_w, .52, .32), rot=(0, 0, yaw_bay), chamfer=.05)
            slab(base, TEAM,   (mx, my, 2.06), (bay_w * 1.02, .56, .16), rot=(0, 0, yaw_bay), chamfer=.03)
            slab(base, SILVER, (mx, my, 1.98), (bay_w * 1.03, .57, .045), rot=(0, 0, yaw_bay), level=1)

            # Stepped inner arena seating benches sloping down toward the center pit!
            if lod <= 1:
                ix = (R_wall - .44) * sin(a_mid)
                iy = -(R_wall - .44) * cos(a_mid)
                slab(base, STEEL, (ix, iy, .74), (bay_w * .84, .42, .44),
                     rot=(0, 0, yaw_bay), chamfer=.04, level=1)

    # 3. GRAND FRONT ROMAN TRIUMPHAL ARCH HANGAR GATE (-Y, y = -2.42m)!
    # Replaces flat square garage with a monumental arched Roman Triumphal Gateway!
    for s in (-1, 1):
        slab(base, BONE,   (s * 1.08, -2.38, 1.24), (.74, .68, 1.66), chamfer=.08)
        slab(base, TEAM,   (s * 1.08, -2.68, 1.24), (.28, .18, 1.56), chamfer=.03, level=1)
        slab(base, SILVER, (s * 1.08, -2.38, 2.08), (.82, .76, .16), chamfer=.04)
    # Triumphal Arch Attic Crown & Bronze Keystone over glowing cyan spawn portal
    slab(base, BONE,   (0.0, -2.38, 2.16), (2.78, .66, .46), chamfer=.08)
    slab(base, TEAM,   (0.0, -2.42, 2.42), (2.46, .62, .20), chamfer=.05)
    slab(base, SILVER, (0.0, -2.72, 2.16), (.42, .16, .52), chamfer=.04, level=1)
    # Recessed Glowing Cyan Arena Hangar Tunnel
    base.box(DARK, (0.0, -2.42, 1.06), (1.36, .56, 1.24), .04)
    base.box(LAMP, (0.0, -2.56, 1.02), (1.06, .18, 1.06), .02)
    base.box(LAMP, (0.0, -2.72, 1.78), (1.10, .06, .08), level=1)

    m.part('SpawnPoint', base, (0.0, -2.48, .44))
    m.part('DeployExit', base, (0.0, -3.75, .05))


# ---------------------------------------------------------------------------
# 2. Central Circular Fighting Podium, 4 Broken Chains & Pure Gladiator Crown
# ---------------------------------------------------------------------------

def build_colosseum_core_and_crown(m, base):
    """Build circular stepped arena citadel, 4 perimeter broken iron chains & pure Arena Crown."""
    # 1. Stationary Lower 16-Sided Circular Arena Pedestal (z = 0.46..2.46m!)
    base.rod(DARK,   (0.0, .06, .46),  (0.0, .06, 1.56), 1.62, 16, 1.52)
    base.rod(BONE,   (0.0, .06, .60),  (0.0, .06, 2.28), 1.54, 16, 1.38)
    base.rod(TEAM,   (0.0, .06, 2.22), (0.0, .06, 2.46), 1.44, 16, 1.40)
    base.rod(SILVER, (0.0, .06, 2.44), (0.0, .06, 2.54), 1.46, 16, 1.42, level=1)
    # 6 Vertical Bronze Rib Buttresses hugging the circular arena drum
    for k in range(6):
        ang = radians(k * 60.0 + 30.0)
        bx, by = 1.44 * sin(ang), .06 - 1.44 * cos(ang)
        slab(base, TEAM, (bx, by, 1.44), (.26, .28, 1.64), rot=(0, 0, k * 60.0 + 30.0), chamfer=.04, level=1)

    # 2. Telescoping Circular Gladiator Core ('MidCitadel') + 4 BROKEN IRON SHACKLE CHAINS!
    mid = m.part('MidCitadel', base, (0.0, .06, 2.50))
    mid.rod(DARK,   (0.0, .06, 2.48), (0.0, .06, 2.94), 1.24, 16, 1.22)
    mid.rod(BONE,   (0.0, .06, 2.86), (0.0, .06, 3.84), 1.38, 16, 1.30)
    mid.rod(TEAM,   (0.0, .06, 3.68), (0.0, .06, 3.92), 1.36, 16, 1.32)
    mid.rod(SILVER, (0.0, .06, 3.88), (0.0, .06, 3.98), 1.38, 16, 1.34, level=1)

    # Diagonal Royal-Blue & Bronze Baldric Armor Band + Glowing Cyan Arena Core on front (-Y)!
    p_b0, p_b1 = Vector((.82, -1.28, 3.74)), Vector((-.82, -1.28, 2.98))
    vb = p_b1 - p_b0
    eb3 = vb.normalized()
    eb1 = Vector((0.0, -1.0, 0.0))
    eb2 = eb3.cross(eb1).normalized()
    oriented_prism(mid, TEAM, (p_b0 + p_b1) * .5, eb1, eb2, eb3,
                   [(-vb.length * .50, .12, .24), (vb.length * .50, .12, .24)],
                   chamfer_ratio=.14, level=1)
    mid.rod(DARK,   (0.0, -1.24, 3.36), (0.0, -1.42, 3.36), .34, 16, .30)
    mid.rod(SILVER, (0.0, -1.30, 3.36), (0.0, -1.45, 3.36), .28, 16, .25, level=1)
    orb(mid, LAMP,  (0.0, -1.44, 3.36), .21, 12)

    # 4 HEAVY IRON SHACKLE ANCHOR PYLONS AT ±45° & ±135° TRAILING 4 GIANT BROKEN 3D CHAINS!
    for k, a_deg in enumerate((48.0, 132.0, -132.0, -48.0)):
        ar = radians(a_deg)
        ux, uy = sin(ar), -cos(ar)
        p_hub = Vector((ux * 1.48, .06 + uy * 1.48, 3.44))
        mid.rod(DARK,  (ux * 1.24, .06 + uy * 1.24, 3.44), tuple(p_hub), .26, 12, .24)
        mid.rod(STEEL, tuple(p_hub - Vector((ux * .08, uy * .08, 0))),
                tuple(p_hub + Vector((ux * .10, uy * .10, 0))), .22, 12, .20, level=1)
        p_ring = p_hub + Vector((ux * .16, uy * .16, 0.0))

        ch = m.part(f'HQBrokenChain{k}', mid, tuple(p_ring))
        pts_c = [
            p_ring,
            p_ring + Vector((ux * .22, uy * .22, -.16)),
            p_ring + Vector((ux * .38, uy * .38, -.46)),
            p_ring + Vector((ux * .46, uy * .46, -.80)),
            p_ring + Vector((ux * .40, uy * .40, -1.12)),
        ]
        build_broken_iron_chain(ch, pts_c, link_len=.175, link_w=.095, rod_r=.022,
                                sc=1.0, with_sparks=True)
        side_s = 1 if ux >= 0 else -1
        waves(ch, 'idle_loop', 'ry', side_s * 4.5)
        ch.motion('fire_spartacus', 'ry', [
            (0.00, 0.0), (.18, side_s * 38.0), (.50, side_s * 24.0),
            (.82, side_s * 42.0), (1.00, 0.0),
        ])

    for c in ('deploy', 'deploy_spartacus'):
        mid.motion(c, 'z', [(0.00, -.44), (.16, -.40), (.74, .04), (1.00, 0.0)])
    for c in ('fold', 'fold_spartacus'):
        mid.motion(c, 'z', [(0.00, 0.0), (.24, -.04), (.82, -.44), (1.00, -.44)])

    # 3. CYLINDRICAL 8-PILLAR ROMAN EMPEROR'S BOX COMMAND BRIDGE ('CommandBridge')!
    bridge = m.part('CommandBridge', mid, (0.0, .06, 3.96))
    bridge.rod(DARK,   (0.0, .06, 3.94), (0.0, .06, 4.24), 1.06, 16, 1.04)
    bridge.rod(BONE,   (0.0, .06, 4.18), (0.0, .06, 4.42), 1.24, 16, 1.28)
    # 360° Cylindrical Panoramic Glowing Cyan Arena Command Visor framed by 8 Roman Pillars!
    bridge.rod(INK,    (0.0, .06, 4.40), (0.0, .06, 4.82), 1.16, 16, 1.16)
    bridge.rod(LAMP,   (0.0, .06, 4.46), (0.0, .06, 4.76), 1.19, 16, 1.19)
    for k in range(8):
        ang = k * (2.0 * pi / 8.0)
        px, py = 1.20 * sin(ang), .06 - 1.20 * cos(ang)
        bridge.rod(BONE,   (px, py, 4.38), (px, py, 4.88), .085, 8, .080)
        bridge.rod(SILVER, (px, py, 4.82), (px, py, 4.92), .105, 8, .105, level=1)

    # Stepped Circular Colosseum Roof Cornice
    bridge.rod(TEAM,   (0.0, .06, 4.84), (0.0, .06, 5.04), 1.34, 16, 1.24)
    bridge.rod(BONE,   (0.0, .06, 5.00), (0.0, .06, 5.16), 1.16, 16, 1.04)
    bridge.rod(SILVER, (0.0, .06, 5.14), (0.0, .06, 5.22), .92,  16, .88, level=1)

    # Twin Spinning Parabolic Fire-Control Radar Dishes on circular roof terrace
    for s, label, spin_dir in ((-1, 'L', 1), (1, 'R', -1)):
        rx, ry, rz = s * .86, -.36, 5.16
        bridge.rod(DARK, (rx, ry, rz - .02), (rx, ry, rz + .14), .11, 10, .09)
        dish = m.part('RadarDish' + label, bridge, (rx, ry, rz + .12))
        dish.rod(STEEL, (rx, ry, rz + .10), (rx, ry, rz + .30), .040, 8, .032)
        dish.rod(DARK,  (rx, ry + .05, rz + .35), (rx, ry - .02, rz + .42), .065, 12, .25)
        dish.rod(BONE,  (rx, ry - .02, rz + .42), (rx, ry - .13, rz + .50), .27, 12, .24)
        orb(dish, LAMP, (rx, ry - .23, rz + .58), .032, 8, level=0)
        for clip, turns in (('idle_loop', 1), ('fire_ground', 1), ('fire_air', 2),
                            ('fire_spartacus', 3), ('deploy', 1), ('deploy_spartacus', 1),
                            ('fold', 1), ('fold_spartacus', 1)):
            dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    for c in ('deploy', 'deploy_spartacus'):
        bridge.motion(c, 'z', [(0.00, -.46), (.22, -.44), (.78, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_spartacus'):
        bridge.motion(c, 'z', [(0.00, 0.0), (.18, -.03), (.76, -.46), (1.00, -.46)])

    # 4. PURE UNCHAINED GLADIATOR ARENA CROWN ('GladiatorArenaCrown' — ZERO literal face!)
    cy_c = .06
    crown = m.part('GladiatorArenaCrown', bridge, (0.0, cy_c, 5.20))

    crown.rod(DARK,   (0.0, cy_c, 5.18), (0.0, cy_c, 5.60), .62, 12, .52)
    crown.rod(SILVER, (0.0, cy_c, 5.40), (0.0, cy_c, 5.60), .56, 12, .50, level=1)
    crown.rod(LAMP,   (0.0, cy_c, 5.56), (0.0, cy_c, 5.66), .40, 12, .36)

    # TWIN CROSSED CURVED GLADIATOR PLASMA BLADES (±38°) framing the Arena Monument!
    p_cross = Vector((0.0, cy_c + .06, 5.96))
    ang_x = radians(38.0)
    for s_b in (-1, 1):
        e_b = Vector((s_b * sin(ang_x), 0.0, cos(ang_x))).normalized()
        build_gladiator_blade(
            crown, p_cross - e_b * .34, e_b,
            edge_hint=(s_b * cos(ang_x), 0.0, -sin(ang_x)), sc=1.02, with_hand=False
        )

    # GIANT SHATTERED IRON SHACKLE RING snapping open with crackling cyan arcs!
    sh_c = Vector((0.0, cy_c - .20, 6.16))
    r_sh = .52
    for s_h in (-1, 1):
        for k in range(8):
            a0 = radians(s_h * (18.0 + k * 18.0))
            a1 = radians(s_h * (18.0 + (k + 1) * 18.0))
            q0 = sh_c + Vector((r_sh * sin(a0), 0.0, r_sh * cos(a0)))
            q1 = sh_c + Vector((r_sh * sin(a1), 0.0, r_sh * cos(a1)))
            crown.rod(STEEL, tuple(q0), tuple(q1), .064, 8, .064)
        crown.rod(LAMP, tuple(sh_c + Vector((-.16, 0, r_sh))),
                  tuple(sh_c + Vector((.16, 0, r_sh + .05))), .018, 5, .015, level=0)
        crown.rod(LAMP, tuple(sh_c + Vector((-.16, 0, -r_sh))),
                  tuple(sh_c + Vector((.16, 0, -r_sh - .05))), .018, 5, .015, level=0)

    # TOWERING SKYWARD ARENA WAR-SPEAR BEACON ('ArenaSpearSpire' -> 'GladiatorWrathOrigin')!
    spire = m.part('ArenaSpearSpire', crown, (0.0, cy_c, 5.62))
    spire.rod(DARK,   (0.0, cy_c, 5.64), (0.0, cy_c, 6.76), .062, 10, .068)
    spire.rod(SILVER, (0.0, cy_c, 6.62), (0.0, cy_c, 6.84), .118, 10, .098)
    # Strictly right-handed (e1=+X, e2=+Y, e3=+Z -> e1 × e2 == +e3!)
    oriented_prism(spire, ACCENT, Vector((0.0, cy_c, 7.34)),
                   Vector((1.0, 0.0, 0.0)), Vector((0.0, 1.0, 0.0)), Vector((0.0, 0.0, 1.0)),
                   [(-.50, .18, .054), (-.18, .34, .050), (.56, .012, .008)], chamfer_ratio=.14)
    spire.rod(LAMP, (0.0, cy_c, 6.82), (0.0, cy_c, 7.90), .024, 6, .006, level=0)
    waves(spire, 'idle_loop', 'z', .034)
    spire.motion('fire_spartacus', 'z', [(0.00, 0.0), (.18, .60), (.82, .64), (1.00, 0.0)])
    spire.motion('fire_spartacus', 'rz', [(k / 16, 360.0 * k / 16) for k in range(17)])

    build_antenna(m, bridge, (-.66, .74, 5.20), height=1.56, label='0', beacon=True, sway_deg=2.8)
    build_antenna(m, bridge, ( .66, .74, 5.20), height=1.06, label='1', beacon=False, sway_deg=2.4)

    for c in ('deploy', 'deploy_spartacus'):
        crown.motion(c, 'z', [(0.00, -.52), (.26, -.48), (.82, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_spartacus'):
        crown.motion(c, 'z', [(0.00, 0.0), (.16, -.03), (.74, -.52), (1.00, -.52)])

    m.part('GladiatorWrathOrigin', spire, (0.0, cy_c, 7.96))


# ---------------------------------------------------------------------------
# 3. Colosseum Grandstand Defense Batteries (Curved Manica-Shielded Turrets!)
# ---------------------------------------------------------------------------

def build_colosseum_defense_turrets(m, base):
    """Build 2 front Triumphal-Arch dual cannons & 2 elevated Manica-shielded Grandstand Quad AAs."""
    burst_a = [(0, 0), (.10, .14), (.28, .02), (.55, 0), (.65, .14), (.82, .02), (1, 0)]
    burst_b = [(0, 0), (.26, 0), (.36, .14), (.52, .02), (.74, 0), (.84, .14), (.96, .02), (1, 0)]

    # 1. Front Dual-Barrel Ground Turrets perched on the Roman Triumphal Gate Piers!
    for s, label, keys in ((-1, 'L', burst_a), (1, 'R', burst_b)):
        tx, ty, tz = s * 1.24, -2.26, 2.22
        base.rod(DARK, (tx, ty, tz - .06), (tx, ty, tz + .10), .34, 12, .30)
        tur = m.part('TurretF' + label, base, (tx, ty, tz + .08))
        slab(tur, BONE, (tx, ty + .04, tz + .26), (.54, .60, .34), chamfer=.10, taper=(.84, .88))
        tur.box(TEAM, (tx, ty + .08, tz + .44), (.36, .34, .07), .02, level=1)
        waves(tur, 'idle_loop', 'rz', s * 20.0)
        for c in ('deploy', 'deploy_spartacus'):
            tur.motion(c, 'rz', [(0.00, -s * 24.0), (.75, 0.0), (1.00, 0.0)])
        for c in ('fold', 'fold_spartacus'):
            tur.motion(c, 'rz', [(0.00, 0.0), (.75, -s * 24.0), (1.00, -s * 24.0)])

        slide = m.part('GroundSlide' + label, tur, (tx, ty - .24, tz + .28))
        for dx_b in (-.10, .10):
            slide.rod(DARK, (tx + dx_b, ty - .20, tz + .28),
                      (tx + dx_b, ty - .82, tz + .28), .048, 8, .042)
            slide.rod(LAMP, (tx + dx_b, ty - .80, tz + .28),
                      (tx + dx_b, ty - .84, tz + .28), .026, 6, .020, level=0)
        slide.motion('fire_ground', 'y', keys)
        m.part('GroundMuzzle' + label, slide, (tx, ty - .88, tz + .28))

    # 2. Elevated Colosseum Grandstand Quad AA Batteries shielded by Curved Roman Manica Armor!
    for s, label, keys in ((-1, 'L', burst_b), (1, 'R', burst_a)):
        tx, ty, tz = s * 2.26, .08, 2.22
        # Curved layered Roman Manica armor bastion wrapping the outer grandstand turret base!
        base.rod(DARK, (tx, ty, tz - .22), (tx, ty, tz + .14), .54, 12, .48)
        for idx_m, (dz_m, r_m, mat_m) in enumerate(((-.14, .66, TEAM), (.02, .62, BONE), (.16, .56, TEAM))):
            slab(base, mat_m,  (tx + s * .22, ty, tz + dz_m), (.42, .92, .16),
                 rot=(0, -s * (24 + idx_m * 6), 0), chamfer=.05)
            slab(base, SILVER, (tx + s * .26, ty, tz + dz_m - .05), (.44, .94, .04),
                 rot=(0, -s * (24 + idx_m * 6), 0), chamfer=.012, level=1)

        tur = m.part('MidTurret' + label, base, (tx, ty, tz + .14))
        slab(tur, BONE, (tx, ty + .08, tz + .42), (.82, .86, .52), chamfer=.12, taper=(.88, .88))
        tur.box(TEAM, (tx, ty + .12, tz + .68), (.58, .52, .10), .03, level=1)
        waves(tur, 'idle_loop', 'rz', -s * 16.0)
        for c in ('deploy', 'deploy_spartacus'):
            tur.motion(c, 'z', [(0.00, -.24), (.20, -.22), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_spartacus'):
            tur.motion(c, 'z', [(0.00, 0.0), (.20, -.02), (.78, -.24), (1.00, -.24)])

        pitch = m.part('MidPitch' + label, tur, (tx, ty - .22, tz + .44))
        pitch.motion('fire_air', 'rx', [(0, 0), (.14, -38), (.82, -38), (1, 0)])

        slide = m.part('MidSlide' + label, pitch, (tx, ty - .28, tz + .44))
        for dx_b in (-.16, .16):
            for dz_b in (-.11, .11):
                slide.rod(DARK, (tx + dx_b, ty - .22, tz + .44 + dz_b),
                          (tx + dx_b, ty - 1.04, tz + .44 + dz_b), .058, 8, .052)
                slide.rod(STEEL, (tx + dx_b, ty - .88, tz + .44 + dz_b),
                          (tx + dx_b, ty - 1.08, tz + .44 + dz_b), .068, 8, .062, level=1)
                slide.rod(LAMP, (tx + dx_b, ty - 1.06, tz + .44 + dz_b),
                          (tx + dx_b, ty - 1.10, tz + .44 + dz_b), .030, 6, .024, level=0)
        slide.motion('fire_air', 'y', keys)
        slide.motion('fire_ground', 'y', keys)
        m.part('AirMuzzle' + label, slide, (tx, ty - 1.14, tz + .44))

    m.part('GroundMuzzle', base, (0.0, -3.10, 2.50))
    m.part('AirMuzzle', base, (0.0, -1.06, 2.66))


# ---------------------------------------------------------------------------
# Main Spartacus Colosseum Command HQ Assembly
# ---------------------------------------------------------------------------

def build_hq_spartacus(lod):
    m = Model('SpartacusCommandHQ', 100, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_colosseum_ring_and_gate(m, base, lod)
    build_colosseum_core_and_crown(m, base)
    build_colosseum_defense_turrets(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='hq_spartacus',
        build_fn=build_hq_spartacus,
        theme=SPARTACUS_THEME,
        accent_cfg=SPARTACUS_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.8,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )