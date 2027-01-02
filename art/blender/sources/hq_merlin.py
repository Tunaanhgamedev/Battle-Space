"""Standalone Command Headquarters: Tổng Hành Dinh Merlin — Hexagonal Astral Observatory HQ.
Bespoke Hexagonal Stonehenge-Rune Sanctum Silhouette (ZERO generic square fortress / NO head!):
  - Instantly recognizable from RTS top-down view as Merlin's Arcane Sanctum:
      * Circular illuminated plinth etched with a Giant Glowing Cyan 6-Point Hexagram Floor Seal!
      * Hexagonal perimeter formed by 6 tall tapered Stonehenge Runic Obelisk Pylons (floating
        cyan crystal capstones!) connected by faceted arcane bastion walls & a grand front
        Hex-Arch Portal Gate (-Y)!
      * Elevated Hex-Terrace Defense Batteries: 2 front Gate-Obelisk dual cannons ('TurretFL/R')
        and 2 mid Hex-Bastion Quad AA batteries ('MidTurretL/R').
  - Central Telescoping Octagonal Arcane Observatory Spire ('MidCitadel' -> 'CommandBridge' ->
    'AstralSanctumCrown'):
      * Mid-tier features Twin Spinning Translucent Cyan Flank Rune Rings ('HQFlankRuneL/R')
        and Twin Shoulder Arcane Pulse Cannons ('ArcanePodL/R').
      * 360° Glass Astral Observatory Deck ('CommandBridge') framed by 8 golden astrolabe ribs.
      * Crowned by a Colossal Golden Crescent-Star Cradle enclosing a Levitating 3-Ring Spinning
        Astral Atomic Orrery ('AstralOrrerySpire' -> 'AstralCataclysmOrigin') backed by a Giant
        Counter-Rotating Double Rune Halo ('HQOuterRuneHalo' + 'HQInnerRuneHalo')!
  - Exact Commander Skill Clip: 'fire_merlin' (matches JSON "hq_anim_clip": "fire_merlin")
    — elevates & surges the Astral Orrery, counter-spins the giant double rune halo at high
    speed & tilts ArcanePodL/R skyward to unleash Astral Cataclysm!
  - Full Telescoping Transform Clips: 'deploy' / 'deploy_merlin' & 'fold' / 'fold_merlin'.
Uses shared modules from unit_core.py + Arcane builders from titan_merlin.py.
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
from titan_merlin import (
    MERLIN_THEME, MERLIN_PLASMA,
    build_arcane_atom_orb, build_arcane_staff_cradle,
    build_rune_ring_geometry,
)

REF_IMAGE = 'Gemini_Generated_Image_f5c1d7550d43a22d (1).png'

# Exact clip name matching JSON commander_skill.hq_anim_clip = "fire_merlin"
EXTRA_CLIPS = {
    'fire_merlin': (236, 48),
    'deploy_merlin': (292, 36),
    'fold_merlin': (336, 36),
}


# ---------------------------------------------------------------------------
# 1. Hexagram Floor Plinth, 6 Stonehenge Runic Obelisks & Hex-Arch Portal Gate
# ---------------------------------------------------------------------------

def build_astral_sanctum_perimeter(m, base, lod):
    """Build circular illuminated plinth with glowing Hexagram floor & 6 Runic Obelisk Pylons."""
    # 1. Illuminated Circular Plinth (r = 3.46m standard footprint)
    base.rod(DARK,  (0.0, 0.0, .00), (0.0, 0.0, .34), 3.46, 32, 3.40)
    base.rod(LAMP,  (0.0, 0.0, .14), (0.0, 0.0, .24), 3.47, 32, 3.45)
    base.rod(STEEL, (0.0, 0.0, .32), (0.0, 0.0, .42), 3.22, 32, 3.20)

    # Signature Giant Glowing Cyan 6-Point Hexagram Rune Circle etched directly onto the HQ deck!
    # Instantly distinguishes Merlin's HQ from EVERY other Commander from RTS top-down view!
    base.rod(DARK, (0.0, 0.0, .40), (0.0, 0.0, .45), 2.74, 24, 2.74)
    for k in range(24):
        a0, a1 = k * (2.0 * pi / 24.0), (k + 1) * (2.0 * pi / 24.0)
        base.rod(LAMP, (2.68 * cos(a0), 2.68 * sin(a0), .455),
                 (2.68 * cos(a1), 2.68 * sin(a1), .455), .028, 5, .028, level=1)
    for off_a in (0.0, pi / 3.0):
        tri = [(2.62 * sin(off_a + j * 2.0 * pi / 3.0),
                -2.62 * cos(off_a + j * 2.0 * pi / 3.0), .458) for j in range(3)]
        for ta, tb in zip(tri, tri[1:] + tri[:1]):
            base.rod(LAMP, ta, tb, .026, 5, .026, level=1)

    # Front Glowing Arcane Spawn Runway (-Y)
    base.box(DARK, (0.0, -2.62, .42), (1.38, 1.48, .04), .01)
    for sx in (-.52, .52):
        base.box(LAMP, (sx, -2.68, .445), (.06, 1.24, .015), level=1)

    # 2. HEXAGONAL STONEHENGE RUNIC OBELISK RING (5 Rear/Side Obelisks + 2 Gate Obelisks!)
    # Angles from -Y (0° = front): Gate Obelisks at ±32°; Hex Vertex Obelisks at ±88°, ±142°, 180°!
    R_hex = 2.64
    ob_angles = [-32.0, -88.0, -142.0, 180.0, 142.0, 88.0, 32.0]
    ob_pts = [(R_hex * sin(radians(a)), -R_hex * cos(radians(a)), a) for a in ob_angles]

    for idx_o, (ox, oy, a_deg) in enumerate(ob_pts):
        is_gate = abs(a_deg) < 40.0
        h_ob = 2.38 if is_gate else 2.52
        # Tapered Hexagonal White-and-Gold Runic Obelisk Pylon!
        base.rod(DARK,   (ox, oy, .40), (ox, oy, .70), .42, 6, .38)
        base.rod(BONE,   (ox, oy, .64), (ox, oy, h_ob - .26), .36, 6, .24)
        base.rod(SILVER, (ox, oy, h_ob - .34), (ox, oy, h_ob - .18), .30, 6, .26, level=1)
        # Glowing cyan vertical rune slit running up the outer face of each obelisk!
        nx, ny = sin(radians(a_deg)), -cos(radians(a_deg))
        base.rod(LAMP, (ox + nx * .28, oy + ny * .28, .82),
                 (ox + nx * .21, oy + ny * .21, h_ob - .42), .036, 5, .028, level=1)
        # Levitating Cyan Crystal Capstone hovering above every Stonehenge Obelisk!
        base.rod(ACCENT, (ox, oy, h_ob - .08), (ox, oy, h_ob + .36), .16, 6, .016)
        orb(base, LAMP,  (ox, oy, h_ob + .06), .085, 8, level=0)

        # Faceted Arcane Curtain Wall connecting consecutive obelisks (leaving front gate open!)
        if idx_o < len(ob_pts) - 1:
            nx2, ny2, a2 = ob_pts[idx_o + 1]
            mx, my = (ox + nx2) * .5, (oy + ny2) * .5
            w_seg = (Vector((nx2, ny2, 0)) - Vector((ox, oy, 0))).length
            yaw_seg = (a_deg + a2) * .5
            if abs(a_deg - a2) > 180.0:
                yaw_seg += 180.0
            slab(base, BONE,   (mx, my, .96),  (w_seg, .50, 1.06), rot=(0, 0, yaw_seg), chamfer=.06)
            slab(base, TEAM,   (mx, my, 1.56), (w_seg * .98, .54, .18), rot=(0, 0, yaw_seg), chamfer=.04)
            slab(base, SILVER, (mx, my, 1.46), (w_seg * 1.00, .55, .048), rot=(0, 0, yaw_seg), level=1)
            slab(base, LAMP,   (mx, my, 1.12), (w_seg * .62, .53, .085), rot=(0, 0, yaw_seg), level=1)

    # 3. GRAND HEXAGONAL ARCANE PORTAL HANGAR GATE (-Y between ±32° Gate Obelisks)!
    slab(base, BONE,   (0.0, -2.26, 1.98), (2.56, .58, .44), chamfer=.08)
    slab(base, TEAM,   (0.0, -2.28, 2.24), (2.22, .54, .18), chamfer=.05)
    slab(base, SILVER, (0.0, -2.56, 1.98), (.44, .14, .44), rot=(0, 45, 0), chamfer=.04, level=1)
    orb(base, LAMP,    (0.0, -2.62, 1.98), .10, 8)
    base.box(DARK, (0.0, -2.28, 1.06), (1.36, .48, 1.24), .04)
    base.box(LAMP, (0.0, -2.42, 1.02), (1.06, .16, 1.06), .02)

    m.part('SpawnPoint', base, (0.0, -2.44, .44))
    m.part('DeployExit', base, (0.0, -3.75, .05))


# ---------------------------------------------------------------------------
# 2. Octagonal Astral Observatory Tower, Flank Rune Discs & Atomic Orrery Crown
# ---------------------------------------------------------------------------

def build_astral_observatory_spire(m, base):
    """Build stepped octagonal Observatory Tower, spinning Rune Halos & Atomic Orrery Crown."""
    # 1. Stationary Lower Octagonal Arcane Sanctum Pedestal (z = 0.45..2.52m)
    base.rod(DARK,   (0.0, .06, .45),  (0.0, .06, 1.56), 1.66, 8, 1.54)
    base.rod(BONE,   (0.0, .06, .58),  (0.0, .06, 2.34), 1.58, 8, 1.40)
    base.rod(TEAM,   (0.0, .06, 2.28), (0.0, .06, 2.50), 1.46, 8, 1.42)
    base.rod(SILVER, (0.0, .06, 2.48), (0.0, .06, 2.58), 1.48, 8, 1.44, level=1)
    # 8 Gold Corner Rib Pilasters ascending the octagonal wizard tower
    for k in range(8):
        ang = radians(k * 45.0 + 22.5)
        rx, ry = 1.48 * sin(ang), .06 - 1.48 * cos(ang)
        base.rod(SILVER, (rx, ry, .54), (rx * .90, .06 + (ry - .06) * .90, 2.48), .065, 6, .052, level=1)

    # 2. Telescoping Mid Octagonal Observatory Tier ('MidCitadel') + Flank Rune Rings + Arcane Pods!
    mid = m.part('MidCitadel', base, (0.0, .06, 2.54))
    mid.rod(DARK,   (0.0, .06, 2.52), (0.0, .06, 2.96), 1.26, 8, 1.24)
    mid.rod(BONE,   (0.0, .06, 2.90), (0.0, .06, 3.88), 1.42, 8, 1.32)
    mid.rod(TEAM,   (0.0, .06, 3.72), (0.0, .06, 3.96), 1.38, 8, 1.34)
    mid.rod(SILVER, (0.0, .06, 3.92), (0.0, .06, 4.02), 1.40, 8, 1.36, level=1)
    mid.rod(DARK,   (0.0, -1.24, 3.40), (0.0, -1.42, 3.40), .34, 16, .30)
    mid.rod(SILVER, (0.0, -1.30, 3.40), (0.0, -1.45, 3.40), .28, 16, .25, level=1)
    orb(mid, LAMP,  (0.0, -1.44, 3.40), .21, 12)

    # Flanking Arcane Emitter Bastions + SPINNING VERTICAL CYAN RUNE CIRCLES + ARCANE PULSE PODS!
    for s, tag, is_first in ((-1, 'L', True), (1, 'R', False)):
        mid.box(BONE, (s * 1.44, .06, 3.54), (.56, .92, .76), .08)
        mid.rod(DARK,   (s * 1.44, -.40, 3.54), (s * 1.44, -.50, 3.54), .22, 12, .20, level=1)
        orb(mid, LAMP,  (s * 1.44, -.50, 3.54), .12, 10)

        # Spinning Translucent Cyan Flank Rune Circle hovering off each citadel wing (HQ Art!)
        fr = m.part('HQFlankRune' + tag, mid, (s * 1.88, .06, 3.54))
        build_rune_ring_geometry(fr, (s * 1.88, .06, 3.54), normal_dir=(s, 0.0, 0.0),
                                 r_outer=.84, r_inner=.68, mode='inner', sc=1.0)
        fr.motion('idle_loop',   'rx', [(k / 16, s * 360.0 * k / 16) for k in range(17)])
        fr.motion('fire_merlin', 'rx', [(k / 16, s * 1080.0 * k / 16) for k in range(17)])

        # Twin Shoulder Dual-Barrel Arcane Pulse Cannons atop each flank bastion (HQ Art!)
        px_p, py_p, pz_p = s * 1.42, .06, 4.08
        mid.rod(DARK, (px_p, py_p, 3.90), (px_p, py_p, pz_p), .20, 10, .18)
        pod = m.part('ArcanePod' + tag, mid, (px_p, py_p, pz_p))
        slab(pod, BONE, (px_p, py_p + .04, pz_p + .16), (.48, .58, .36), chamfer=.08)
        for dx_b in (-.11, .11):
            pod.rod(DARK, (px_p + dx_b, py_p - .18, pz_p + .18),
                    (px_p + dx_b, py_p - .76, pz_p + .18), .052, 8, .044)
            pod.rod(LAMP, (px_p + dx_b, py_p - .72, pz_p + .18),
                    (px_p + dx_b, py_p - .78, pz_p + .18), .030, 6, .022, level=0)
        m.part('ArcanePodMuzzle' + tag, pod, (px_p, py_p - .82, pz_p + .18))

        pod.motion('fire_merlin', 'rx', [(0.00, 0.0), (.16, -42.0), (.84, -42.0), (1.00, 0.0)])
        pod.motion('fire_air',    'rx', [(0.00, 0.0), (.16, -34.0), (.78, -34.0), (1.00, 0.0)])
        for c in ('deploy', 'deploy_merlin'):
            pod.motion(c, 'z', [(0.00, -.26), (.22, -.24), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_merlin'):
            pod.motion(c, 'z', [(0.00, 0.0), (.20, -.02), (.78, -.26), (1.00, -.26)])

    for c in ('deploy', 'deploy_merlin'):
        mid.motion(c, 'z', [(0.00, -.44), (.16, -.40), (.74, .04), (1.00, 0.0)])
    for c in ('fold', 'fold_merlin'):
        mid.motion(c, 'z', [(0.00, 0.0), (.24, -.04), (.82, -.44), (1.00, -.44)])

    # 3. 360° OCTAGONAL GLASS ASTRAL OBSERVATORY COMMAND DECK ('CommandBridge')!
    bridge = m.part('CommandBridge', mid, (0.0, .06, 3.98))
    bridge.rod(DARK,   (0.0, .06, 3.96), (0.0, .06, 4.24), 1.08, 8, 1.06)
    bridge.rod(BONE,   (0.0, .06, 4.20), (0.0, .06, 4.44), 1.28, 8, 1.32)
    bridge.rod(INK,    (0.0, .06, 4.42), (0.0, .06, 4.84), 1.20, 8, 1.20)
    bridge.rod(LAMP,   (0.0, .06, 4.48), (0.0, .06, 4.78), 1.23, 8, 1.23)
    for k in range(8):
        ang = k * (2.0 * pi / 8.0) + pi / 8.0
        px, py = 1.24 * sin(ang), .06 - 1.24 * cos(ang)
        bridge.rod(SILVER, (px, py, 4.40), (px, py, 4.90), .075, 6, .070)

    bridge.rod(TEAM,   (0.0, .06, 4.86), (0.0, .06, 5.06), 1.36, 8, 1.26)
    bridge.rod(BONE,   (0.0, .06, 5.02), (0.0, .06, 5.18), 1.18, 8, 1.06)
    bridge.rod(SILVER, (0.0, .06, 5.16), (0.0, .06, 5.24), .94,  8, .90, level=1)

    # Twin Spinning Astrolabe Radar Dishes at front bridge corners
    for s, label, spin_dir in ((-1, 'L', 1), (1, 'R', -1)):
        rx, ry, rz = s * .84, -.36, 5.18
        bridge.rod(DARK, (rx, ry, rz - .02), (rx, ry, rz + .14), .11, 10, .09)
        dish = m.part('RadarDish' + label, bridge, (rx, ry, rz + .12))
        dish.rod(STEEL, (rx, ry, rz + .10), (rx, ry, rz + .30), .040, 8, .032)
        dish.rod(DARK,  (rx, ry + .05, rz + .35), (rx, ry - .02, rz + .42), .065, 12, .25)
        dish.rod(BONE,  (rx, ry - .02, rz + .42), (rx, ry - .13, rz + .50), .27, 12, .24)
        orb(dish, LAMP, (rx, ry - .23, rz + .58), .032, 8, level=0)
        for clip, turns in (('idle_loop', 1), ('fire_ground', 1), ('fire_air', 2),
                            ('fire_merlin', 3), ('deploy', 1), ('deploy_merlin', 1),
                            ('fold', 1), ('fold_merlin', 1)):
            dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * spin_dir * k / 24) for k in range(25)])

    for c in ('deploy', 'deploy_merlin'):
        bridge.motion(c, 'z', [(0.00, -.46), (.22, -.44), (.78, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_merlin'):
        bridge.motion(c, 'z', [(0.00, 0.0), (.18, -.03), (.76, -.46), (1.00, -.46)])

    # 4. PURE ASTRAL ORRERY & COUNTER-ROTATING DOUBLE RUNE HALO CROWN ('AstralSanctumCrown' — ZERO head!)
    cy_c = .06
    crown = m.part('AstralSanctumCrown', bridge, (0.0, cy_c, 5.22))

    # Gilded Octagonal Astrolabe Shrine Pedestal
    crown.rod(DARK,   (0.0, cy_c, 5.20), (0.0, cy_c, 5.62), .62, 8, .52)
    crown.rod(SILVER, (0.0, cy_c, 5.42), (0.0, cy_c, 5.62), .56, 8, .50, level=1)
    crown.rod(LAMP,   (0.0, cy_c, 5.58), (0.0, cy_c, 5.68), .40, 12, .36)

    # COLOSSAL GOLDEN CRESCENT-STAR CRADLE + SPINNING 3-RING ATOMIC ASTRAL ORRERY!
    orrery = m.part('AstralOrrerySpire', crown, (0.0, cy_c, 5.64))
    p_orb_c = build_arcane_staff_cradle(
        orrery, (0.0, cy_c, 5.88), e_up=(0.0, 0.0, 1.0), face_dir=(0.0, -1.0, 0.0), sc=1.52
    )
    atom_hq = m.part('HQAstralAtomCore', orrery, tuple(p_orb_c))
    build_arcane_atom_orb(atom_hq, p_orb_c, radius=.44, sc=1.0)
    for clip, turns in (('idle_loop', 1), ('fire_ground', 2), ('fire_air', 2),
                        ('fire_merlin', 4), ('deploy', 1), ('deploy_merlin', 1),
                        ('fold', 1), ('fold_merlin', 1)):
        atom_hq.motion(clip, 'rz', [(k / 16, 360.0 * turns * k / 16) for k in range(17)])
        atom_hq.motion(clip, 'rx', [(k / 16, 180.0 * turns * k / 16) for k in range(17)])

    waves(orrery, 'idle_loop', 'z', .036)
    orrery.motion('fire_merlin', 'z', [(0.00, 0.0), (.18, .62), (.82, .66), (1.00, 0.0)])

    # GIANT COUNTER-ROTATING DOUBLE ARCANE RUNE HALO FRAMING THE ASTRAL ORRERY!
    c_hq_h = Vector((0.0, cy_c + .64, 6.46))
    hq_out = m.part('HQOuterRuneHalo', crown, tuple(c_hq_h))
    build_rune_ring_geometry(hq_out, c_hq_h, normal_dir=(0.0, -1.0, 0.0),
                             r_outer=1.78, r_inner=1.24, mode='outer', sc=1.0)
    hq_in = m.part('HQInnerRuneHalo', crown, tuple(c_hq_h))
    build_rune_ring_geometry(hq_in, c_hq_h, normal_dir=(0.0, -1.0, 0.0),
                             r_outer=1.78, r_inner=1.24, mode='inner', sc=1.0)

    for clip, t_o, t_i in (('idle_loop', 1, -1), ('fire_ground', 1, -2), ('fire_air', 2, -2),
                           ('fire_merlin', 3, -4), ('deploy', 1, -1), ('deploy_merlin', 1, -1),
                           ('fold', 1, -1), ('fold_merlin', 1, -1)):
        hq_out.motion(clip, 'ry', [(i / 16, 360.0 * t_o * i / 16) for i in range(17)])
        hq_in.motion(clip,  'ry', [(i / 16, 360.0 * t_i * i / 16) for i in range(17)])

    build_antenna(m, bridge, (-.66, .74, 5.20), height=1.56, label='0', beacon=True, sway_deg=2.8)
    build_antenna(m, bridge, ( .66, .74, 5.20), height=1.06, label='1', beacon=False, sway_deg=2.4)

    for c in ('deploy', 'deploy_merlin'):
        crown.motion(c, 'z', [(0.00, -.52), (.26, -.48), (.82, .05), (1.00, 0.0)])
    for c in ('fold', 'fold_merlin'):
        crown.motion(c, 'z', [(0.00, 0.0), (.16, -.03), (.74, -.52), (1.00, -.52)])

    # Exact Godot Commander Skill Origin at the Astral Orrery Apex!
    m.part('AstralCataclysmOrigin', orrery, tuple(p_orb_c + Vector((0.0, 0.0, .62))))


# ---------------------------------------------------------------------------
# 3. Hex-Sanctum Defense Batteries (Gate Obelisk Duals + Hex-Terrace Quad AAs)
# ---------------------------------------------------------------------------

def build_sanctum_defense_turrets(m, base):
    """Build 2 front Gate-Pier dual cannons & 2 elevated Hex-Terrace Quad AA batteries."""
    burst_a = [(0, 0), (.10, .14), (.28, .02), (.55, 0), (.65, .14), (.82, .02), (1, 0)]
    burst_b = [(0, 0), (.26, 0), (.36, .14), (.52, .02), (.74, 0), (.84, .14), (.96, .02), (1, 0)]

    for s, label, keys in ((-1, 'L', burst_a), (1, 'R', burst_b)):
        tx, ty, tz = s * 1.18, -2.06, 2.04
        base.rod(DARK, (tx, ty, tz - .06), (tx, ty, tz + .10), .34, 6, .30)
        tur = m.part('TurretF' + label, base, (tx, ty, tz + .08))
        slab(tur, BONE, (tx, ty + .04, tz + .26), (.54, .60, .34), chamfer=.10, taper=(.84, .88))
        tur.box(TEAM, (tx, ty + .08, tz + .44), (.36, .34, .07), .02, level=1)
        waves(tur, 'idle_loop', 'rz', s * 20.0)
        for c in ('deploy', 'deploy_merlin'):
            tur.motion(c, 'rz', [(0.00, -s * 24.0), (.75, 0.0), (1.00, 0.0)])
        for c in ('fold', 'fold_merlin'):
            tur.motion(c, 'rz', [(0.00, 0.0), (.75, -s * 24.0), (1.00, -s * 24.0)])

        slide = m.part('GroundSlide' + label, tur, (tx, ty - .24, tz + .28))
        for dx_b in (-.10, .10):
            slide.rod(DARK, (tx + dx_b, ty - .20, tz + .28),
                      (tx + dx_b, ty - .82, tz + .28), .048, 8, .042)
            slide.rod(LAMP, (tx + dx_b, ty - .80, tz + .28),
                      (tx + dx_b, ty - .84, tz + .28), .026, 6, .020, level=0)
        slide.motion('fire_ground', 'y', keys)
        m.part('GroundMuzzle' + label, slide, (tx, ty - .88, tz + .28))

    # Elevated Hexagonal Arcane Terrace Quad AA Batteries flanking the center spire!
    for s, label, keys in ((-1, 'L', burst_b), (1, 'R', burst_a)):
        tx, ty, tz = s * 2.04, -.32, 1.88
        base.rod(BONE,   (tx, ty, .44), (tx, ty, tz + .08), .62, 6, .56)
        base.rod(SILVER, (tx, ty, tz),  (tx, ty, tz + .12), .60, 6, .56, level=1)
        base.rod(DARK,   (tx, ty, tz + .08), (tx, ty, tz + .24), .44, 12, .40)

        tur = m.part('MidTurret' + label, base, (tx, ty, tz + .22))
        slab(tur, BONE, (tx, ty + .08, tz + .48), (.82, .86, .52), chamfer=.12, taper=(.88, .88))
        tur.box(TEAM, (tx, ty + .12, tz + .74), (.58, .52, .10), .03, level=1)
        waves(tur, 'idle_loop', 'rz', -s * 16.0)
        for c in ('deploy', 'deploy_merlin'):
            tur.motion(c, 'z', [(0.00, -.24), (.20, -.22), (.78, .02), (1.00, 0.0)])
        for c in ('fold', 'fold_merlin'):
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

    m.part('GroundMuzzle', base, (0.0, -2.94, 2.32))
    m.part('AirMuzzle', base, (0.0, -1.46, 2.38))


# ---------------------------------------------------------------------------
# Main Merlin Astral Observatory Command HQ Assembly
# ---------------------------------------------------------------------------

def build_hq_merlin(lod):
    m = Model('MerlinCommandHQ', 102, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_astral_sanctum_perimeter(m, base, lod)
    build_astral_observatory_spire(m, base)
    build_sanctum_defense_turrets(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='hq_merlin',
        build_fn=build_hq_merlin,
        theme=MERLIN_THEME,
        accent_cfg=MERLIN_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.8,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )