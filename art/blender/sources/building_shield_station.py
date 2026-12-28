"""Standalone Defensive Structure: Anti-Air Shield Station (Trạm Phòng Không Lá Chắn Năng Lượng).
Strictly aligned to 'Trạm phòng không lá chắn năng lượng (Anti-Air Shield Station) 3d.png' & '.png',
with all 4 hexagonal emitter arms mounted evenly at 90-deg intervals (0/90/180/270 deg)
around the same lower circular deck track ('EmitterRing', r=1.56m, z=1.40m).
Core Mechanics & Controllable Rigging:
  - 4 Evenly-Spaced Lower 6-Petal Hexagonal Emitter Arms ('EmitterArm1..4') on 'EmitterRing'
    with glowing tips ('EmitterTipOrigin1..4') and built-in flashing halos ('EmitterFlashH/Z1..4'):
      * 'warn_blink' (12 frames = exact 0.5s at 24fps): rapid 3-pulse blink on all 4 tips
        upon detecting incoming non-stealth airborne projectiles before the dome appears!
      * 'shield_active_loop': high-energy emitter projection & crackling core for 20s dome.
      * 'fold': clean shutdown back to standby after 20s duration ends.
      * 'recharge_loop': 15s electrical capacitor recharge phase after shield deactivation.
  - Live Capacitor Charge Visuals (0% Empty -> 100% Charged):
      * 'CoreGlass' (hollow translucent containment chamber, 4th material BS_ShieldPlasma).
      * 'CoreFill' (bottom-pivoted energy column at z=1.96m; scale.y = charge_ratio in Godot).
      * 'CoreArc1..2' (jagged 3D crackling lightning arcs inside the reactor core).
      * 'ChargeBar1..6' (6 stacked LED gauge bars around all 4 central tower pillars).
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres.
"""
from pathlib import Path
from math import cos, sin, pi, atan2
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *

# Clean Sci-Fi Shield Fortress palette: ceramic white, cobalt blue, gunmetal & vivid cyan
SHIELD_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .56, .66),
    'bone': (.86, .90, .94),
    'team': (.05, .30, .86),
    'lamp': (.12, .96, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for containment glass, fill & 4 emitter blinks
SHIELD_PLASMA = {
    'name': 'BS_ShieldPlasma',
    'color': (.20, .94, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .38,
    'emission': 2.6,
}
REF_IMAGE = 'Trạm phòng không lá chắn năng lượng (Anti-Air Shield Station) 3d.png'

# Dedicated state-driven clips: exact 0.5s warning blink (12 frames @ 24fps), 20s active, 15s recharge
EXTRA_CLIPS = {
    'warn_blink': (236, 12),
    'shield_active_loop': (256, 36),
    'recharge_loop': (300, 36),
}


# ---------------------------------------------------------------------------
# Reusable Jagged Lightning Bolt & Hollow Glass Chamber Helpers
# ---------------------------------------------------------------------------

def build_jagged_bolt(part, pts, r_core=.026, level=2):
    """Connect 3D points into a jagged high-voltage plasma lightning bolt."""
    for p0, p1 in zip(pts, pts[1:]):
        part.rod(LAMP, p0, p1, r_core, 6, r_core * .88, level=level)


def build_hollow_glass_tube(part, cx, cy, z0, z1, radius, segs=12, wall_t=.024, level=2):
    """Build a true hollow cylindrical translucent glass wall."""
    h = z1 - z0
    zm = (z0 + z1) * .5
    seg_w = 2.0 * radius * sin(pi / segs) * 1.06
    for k in range(segs):
        ang = k * (2 * pi / segs)
        px = cx + radius * cos(ang)
        py = cy + radius * sin(ang)
        slab(part, ACCENT, (px, py, zm), (seg_w, wall_t, h),
             rot=(0, 0, ang * 180 / pi + 90.0), level=level)


# ---------------------------------------------------------------------------
# 1. Octagonal Fortified Base, Circular Emitter Track & Ground Anchors
# ---------------------------------------------------------------------------

def build_shield_base(base):
    """Build sloped octagonal shield bunker base, 8 radial ribs & wide circular deck track."""
    # 1. Lower Dark Octagonal Foundation & Sloped Ceramic-White Bunker Body (z = 0.00..1.38m)
    base.rod(DARK, (0.0, 0.0, .00), (0.0, 0.0, .24), 2.56, 8, 2.52)
    base.rod(BONE, (0.0, 0.0, .22), (0.0, 0.0, 1.30), 2.42, 8, 1.94)
    base.rod(DARK, (0.0, 0.0, 1.26), (0.0, 0.0, 1.38), 1.98, 24, 1.92)
    base.rod(STEEL, (0.0, 0.0, 1.34), (0.0, 0.0, 1.40), 1.86, 24, 1.84, level=1)

    # Recessed Circular Emitter Track Groove & Glowing Outer Cyan Perimeter Ring (r = 1.78m)
    base.rod(LAMP, (0.0, 0.0, 1.38), (0.0, 0.0, 1.415), 1.78, 24, 1.78)
    base.rod(DARK, (0.0, 0.0, 1.385), (0.0, 0.0, 1.422), 1.71, 24, 1.70)
    base.rod(STEEL, (0.0, 0.0, 1.385), (0.0, 0.0, 1.425), 1.42, 24, 1.40, level=1)

    # 8 Sloped Ceramic-White Armor Wall Panels between the 8 radial cobalt ribs
    for k in range(8):
        ang = (k + .5) * (pi / 4)
        nx, ny = sin(ang), -cos(ang)
        e_right = Vector((cos(ang), sin(ang), 0.0))
        e_up = Vector((-nx * sin(.36), -ny * sin(.36), cos(.36))).normalized()
        e_out = e_right.cross(e_up).normalized()
        center = Vector((nx * 2.14, ny * 2.14, .76))
        oriented_prism(base, BONE, center, e_right, e_out, e_up,
                       [(-.52, 1.34, .20), (.52, .98, .18)], chamfer_ratio=.12)
        p_v = Vector((nx * 2.34, ny * 2.34, .26))
        rot_z = ang * 180 / pi
        slab(base, DARK, (p_v.x, p_v.y, .26), (.42, .16, .34), rot=(0, 0, rot_z), chamfer=.02, level=1)
        slab(base, STEEL, (nx * 2.42, ny * 2.42, .26), (.28, .04, .22),
             rot=(0, 0, rot_z), level=0)

    # 8 Radial Cobalt-Blue Buttresses + 4 Cardinal Hydraulic Clamps + 4 Diagonal Stabilizers
    for k in range(8):
        ang = k * (pi / 4)
        nx, ny = sin(ang), -cos(ang)
        rad = Vector((nx, ny, 0.0))
        e_right = Vector((cos(ang), sin(ang), 0.0))
        e_up = Vector((-nx * sin(.38), -ny * sin(.38), cos(.38))).normalized()
        e_out = e_right.cross(e_up).normalized()
        rot_z = ang * 180 / pi

        p_rib = Vector((nx * 2.14, ny * 2.14, .78))
        oriented_prism(base, TEAM, p_rib, e_right, e_out, e_up,
                       [(-.56, .48, .26), (.56, .40, .24)], chamfer_ratio=.12)

        if k % 2 == 0:
            p_top = rad * 2.20 + Vector((0.0, 0.0, 1.06))
            p_bot = rad * 2.52 + Vector((0.0, 0.0, .18))
            slab(base, DARK, (p_top.x, p_top.y, 1.12), (.44, .34, .28), rot=(0, 0, rot_z), chamfer=.03)
            base.rod(DARK, tuple(p_top), tuple((p_top + p_bot) * .5), .125, 10, .115)
            base.rod(SILVER, tuple((p_top + p_bot) * .5), tuple(p_bot), .088, 10, .082)
            fp = rad * 2.58
            slab(base, DARK, (fp.x, fp.y, .08), (.54, .56, .16), rot=(0, 0, rot_z), chamfer=.04)
            slab(base, BONE, (fp.x, fp.y, .16), (.40, .42, .06), rot=(0, 0, rot_z), chamfer=.02, level=1)
        else:
            p_top = rad * 2.20 + Vector((0.0, 0.0, .86))
            p_bot = rad * 2.56 + Vector((0.0, 0.0, .16))
            base.rod(DARK, tuple(p_top), tuple(p_bot), .092, 8, .080, level=1)
            fp = rad * 2.60
            slab(base, DARK, (fp.x, fp.y, .08), (.44, .44, .16), rot=(0, 0, rot_z), chamfer=.04, level=1)
            slab(base, STEEL, (fp.x, fp.y, .16), (.30, .30, .06), rot=(0, 0, rot_z), chamfer=.02, level=0)


# ---------------------------------------------------------------------------
# 2. Central Energy Reactor Core Tower, 6 Charge Bars & Crackling Arcs
# ---------------------------------------------------------------------------

def build_central_reactor_tower(m, base):
    """Build central arched reactor core (tucked inside r <= 1.32m to keep ring 360° clear!)."""
    z_bot, z_top = 1.94, 3.52
    zm = (z_bot + z_top) * .5

    # 1. Lower Armored Pedestal Base & Bottom Electrode (z = 1.38..1.98)
    base.rod(DARK, (0.0, 0.0, 1.38), (0.0, 0.0, 1.66), 1.14, 8, 1.04)
    base.rod(BONE, (0.0, 0.0, 1.62), (0.0, 0.0, 1.88), 1.02, 8, .92)
    base.rod(DARK, (0.0, 0.0, 1.84), (0.0, 0.0, 1.98), .86, 12, .76)
    base.rod(STEEL, (0.0, 0.0, 1.92), (0.0, 0.0, 2.00), .46, 12, .42, level=1)
    base.rod(LAMP, (0.0, 0.0, 1.76), (0.0, 0.0, 1.82), .95, 16, .95, level=1)

    # 4 Compact Diagonal Maintenance Stairways + 8 Curved Power Pipes (outer r <= 1.31m!)
    for k in range(4):
        ang = (k + .5) * (pi / 2)  # 45°, 135°, 225°, 315°
        rad = Vector((cos(ang), sin(ang), 0.0))
        tan = Vector((-sin(ang), cos(ang), 0.0))
        rot_z = ang * 180 / pi + 90.0

        p_st = rad * 1.04 + Vector((0.0, 0.0, 1.68))
        slab(base, BONE, (p_st.x, p_st.y, 1.68), (.46, .50, .66), rot=(0, 0, rot_z), chamfer=.05)
        for s_i in range(4):
            ps = rad * (1.24 - s_i * .09) + Vector((0.0, 0.0, 1.46 + s_i * .12))
            slab(base, STEEL, (ps.x, ps.y, ps.z), (.28, .10, .06), rot=(0, 0, rot_z), level=0)

        for s_p in (-1, 1):
            p_hi = rad * .90 + tan * (s_p * .30) + Vector((0.0, 0.0, 2.02))
            p_md = rad * 1.20 + tan * (s_p * .36) + Vector((0.0, 0.0, 1.82))
            p_lo = rad * 1.24 + tan * (s_p * .38) + Vector((0.0, 0.0, 1.40))
            base.rod(DARK, tuple(p_hi), tuple(p_md), .052, 6, .048, level=1)
            base.rod(STEEL, tuple(p_md), tuple(p_lo), .048, 6, .048, level=1)

    # 2. Upper Armored Reactor Cap, Top Electrode, Glowing Crown Ring & 3 Antennas
    base.rod(DARK, (0.0, 0.0, 3.48), (0.0, 0.0, 3.62), .84, 12, .78)
    base.rod(STEEL, (0.0, 0.0, 3.44), (0.0, 0.0, 3.52), .46, 12, .42, level=1)
    base.rod(DARK, (0.0, 0.0, 3.60), (0.0, 0.0, 3.92), .88, 8, .86)
    base.rod(BONE, (0.0, 0.0, 3.88), (0.0, 0.0, 4.24), .96, 8, .80)
    base.rod(DARK, (0.0, 0.0, 4.20), (0.0, 0.0, 4.32), .68, 12, .62)
    base.rod(LAMP, (0.0, 0.0, 4.28), (0.0, 0.0, 4.34), .54, 16, .54)
    base.rod(DARK, (0.0, 0.0, 4.31), (0.0, 0.0, 4.37), .44, 16, .40)
    orb(base, ACCENT, (0.0, 0.0, 4.38), .22, 10, level=1)

    build_antenna(m, base, (-.16, -.10, 4.34), height=.78, label='0', beacon=False, sway_deg=3.0)
    build_antenna(m, base, ( .16, -.08, 4.34), height=.88, label='1', beacon=False, sway_deg=3.5)
    build_antenna(m, base, ( .02,  .18, 4.34), height=.58, label='2', beacon=False, sway_deg=2.5)

    # 3. Four Diagonal Ceramic-White & Cobalt-Blue Vertical Pillars + 6 Charge Bars
    charge_bars = [m.part(f'ChargeBar{i}', base, (0.0, 0.0, 2.08 + (i - 1) * .22)) for i in range(1, 7)]

    for k in range(4):
        ang = (k + .5) * (pi / 2)
        rad = Vector((cos(ang), sin(ang), 0.0))
        rot_z = ang * 180 / pi + 90.0

        p_pil = rad * .76 + Vector((0.0, 0.0, 2.86))
        slab(base, BONE, (p_pil.x, p_pil.y, 2.86), (.46, .34, 2.12), rot=(0, 0, rot_z), chamfer=.06)
        p_arch = rad * .68 + Vector((0.0, 0.0, 3.96))
        slab(base, BONE, (p_arch.x, p_arch.y, 3.96), (.42, .48, .36), rot=(0, 0, rot_z), chamfer=.06)
        p_cap = rad * .74 + Vector((0.0, 0.0, 4.02))
        slab(base, TEAM, (p_cap.x, p_cap.y, 4.02), (.26, .42, .22), rot=(0, 0, rot_z), chamfer=.03, level=1)

        p_sl = rad * .92 + Vector((0.0, 0.0, 2.74))
        slab(base, DARK, (p_sl.x, p_sl.y, 2.74), (.26, .08, 1.44), rot=(0, 0, rot_z), chamfer=.015)
        slab(base, INK, (rad.x * .95, rad.y * .95, 2.74), (.18, .04, 1.34), rot=(0, 0, rot_z))

        for b_idx in range(6):
            bz = 2.18 + b_idx * .22
            pb = rad * .97 + Vector((0.0, 0.0, bz))
            slab(charge_bars[b_idx], LAMP, (pb.x, pb.y, bz), (.16, .035, .14),
                 rot=(0, 0, rot_z), chamfer=.006)

    # 4. Hollow Clear Translucent Glass Chamber ('CoreGlass')
    glass = m.part('CoreGlass', base, (0.0, 0.0, zm))
    build_hollow_glass_tube(glass, 0.0, 0.0, z_bot, z_top, radius=.56, segs=12, wall_t=.024)

    # 5. Bottom-Pivoted Proportional Energy Fill Column ('CoreFill', pivot at z = 1.96m)
    fill = m.part('CoreFill', base, (0.0, 0.0, 1.96))
    fill.rod(ACCENT, (0.0, 0.0, 1.96), (0.0, 0.0, 3.50), .42, 12, .42)
    fill.rod(LAMP, (0.0, 0.0, 1.98), (0.0, 0.0, 3.48), .18, 10, .18)

    # 6. Two Independent Jagged 3D Electric Lightning Arcs ('CoreArc1', 'CoreArc2')
    arc_paths = [
        [(0.0, 0.0, 2.00), (-.14, -.16, 2.34), (.18, -.18, 2.72), (-.16, -.10, 3.12), (0.0, 0.0, 3.46)],
        [(0.0, 0.0, 2.00), (.18, .12, 2.38), (-.16, .20, 2.78), (.20, .10, 3.16), (0.0, 0.0, 3.46)],
    ]
    for idx, pts in enumerate(arc_paths, start=1):
        s_dir = 1 if idx == 1 else -1
        arc = m.part(f'CoreArc{idx}', base, (0.0, 0.0, zm))
        build_jagged_bolt(arc, pts, r_core=.026, level=2 if idx == 1 else 1)

        arc.motion('recharge_loop', 'rz', [(k / 12, 360.0 * s_dir * k / 12) for k in range(13)])
        arc.motion('recharge_loop', 'z', [
            (0.00, 0.0), (.25, .04 * s_dir), (.50, -.03 * s_dir), (.75, .03 * s_dir), (1.00, 0.0),
        ])
        arc.motion('warn_blink', 'rz', [
            (0.00, 0.0), (.25, 110.0 * s_dir), (.50, -60.0 * s_dir),
            (.75, 220.0 * s_dir), (1.00, 360.0 * s_dir),
        ])
        arc.motion('shield_active_loop', 'rz', [
            (0.00, 0.0), (.12, 75.0 * s_dir), (.25, -40.0 * s_dir), (.38, 150.0 * s_dir),
            (.52, 225.0 * s_dir), (.66, 125.0 * s_dir), (.80, 290.0 * s_dir),
            (.92, 335.0 * s_dir), (1.00, 360.0 * s_dir),
        ])
        arc.motion('shield_active_loop', 'z', [
            (0.00, 0.0), (.16, .06 * s_dir), (.32, -.05 * s_dir), (.48, .07 * s_dir),
            (.64, -.06 * s_dir), (.82, .05 * s_dir), (1.00, 0.0),
        ])

    m.part('CoreArcBottom', base, (0.0, 0.0, 1.98))
    m.part('CoreArcTop', base, (0.0, 0.0, 3.48))
    m.part('DomeCenter', base, (0.0, 0.0, 1.38))
    m.part('DomeApex', base, (0.0, 0.0, 5.20))


# ---------------------------------------------------------------------------
# 3. Four Evenly-Spaced Lower Emitter Arms on Circular Ring (0°, 90°, 180°, 270°)
# ---------------------------------------------------------------------------

def build_four_lower_ring_emitters(m, base):
    """Mount ALL 4 hexagonal shield emitter arms evenly every 90 deg on the lower circular deck ring.
    Parented to 'EmitterRing' (r = 1.56m, z = 1.40m, 100% clear 360 deg around the core tower):
      - EmitterArm1: Left  (-X, 180°) -> pitches via 'ry', flash translates 'x' + 'z'
      - EmitterArm2: Right (+X,   0°) -> pitches via 'ry', flash translates 'x' + 'z'
      - EmitterArm3: Front (-Y, 270°) -> pitches via 'rx', flash translates 'y' + 'z'
      - EmitterArm4: Back  (+Y,  90°) -> pitches via 'rx', flash translates 'y' + 'z'
    """
    ring = m.part('EmitterRing', base, (0.0, 0.0, 1.40))

    # Visible Armored Circular Track Ring connecting all 4 lower emitter pedestals (r = 1.56m)
    n_seg = 16
    r_trk = 1.56
    seg_w = 2.0 * r_trk * sin(pi / n_seg) * 1.06
    for k in range(n_seg):
        ang = k * (2 * pi / n_seg)
        slab(ring, DARK, (r_trk * cos(ang), r_trk * sin(ang), 1.425), (seg_w, .20, .065),
             rot=(0, 0, ang * 180 / pi + 90.0), level=1)
        slab(ring, STEEL, (r_trk * cos(ang), r_trk * sin(ang), 1.455), (seg_w * .92, .11, .025),
             rot=(0, 0, ang * 180 / pi + 90.0), level=0)

    el_deg = 42.0
    el_rad = el_deg * pi / 180.0
    ce = cos(el_rad)
    se = sin(el_rad)

    # (idx, dx, dy, rot_axis, lift_sign, flash_h_axis, flash_h_sign)
    arm_specs = [
        ('1', -1.0,  0.0, 'ry',  1.0, 'x', -1.0),  # Left  (-X)
        ('2',  1.0,  0.0, 'ry', -1.0, 'x',  1.0),  # Right (+X)
        ('3',  0.0, -1.0, 'rx', -1.0, 'y', -1.0),  # Front (-Y)
        ('4',  0.0,  1.0, 'rx',  1.0, 'y',  1.0),  # Back  (+Y)
    ]

    for idx, dx, dy, rot_axis, lift_sign, fl_h_axis, fl_h_sign in arm_specs:
        rad = Vector((dx, dy, 0.0))
        side_tan = Vector((-dy, dx, 0.0))  # rad x side_tan = +Z
        rot_z = atan2(dy, dx) * 180.0 / pi

        v_m = rad * 1.56 + Vector((0.0, 0.0, 1.44))
        v_e = rad * 1.98 + Vector((0.0, 0.0, 2.18))
        v_h = rad * 2.40 + Vector((0.0, 0.0, 2.52))

        # Armored Mounting Carriage clamped squarely onto the circular EmitterRing track
        slab(ring, DARK, (v_m.x, v_m.y, 1.46), (.38, .34, .16), rot=(0, 0, rot_z), chamfer=.04)
        slab(ring, TEAM, (v_m.x, v_m.y, 1.53), (.26, .28, .10), rot=(0, 0, rot_z), chamfer=.02, level=1)

        # Articulated Lower Shield Emitter Arm (pure single-axis 'rx' or 'ry'!)
        arm = m.part(f'EmitterArm{idx}', ring, tuple(v_m))

        # Lower dark hydraulic strut + clean tucked cyan power conduit along inner strut face
        arm.rod(DARK, tuple(v_m), tuple(v_e), .112, 8, .102)
        arm.rod(STEEL, tuple(v_m + (v_e - v_m) * .16), tuple(v_m + (v_e - v_m) * .84),
                .128, 8, .120, level=1)
        # Elbow pivot drum spanning side_tan
        arm.rod(DARK, tuple(v_e - side_tan * .15), tuple(v_e + side_tan * .15), .15, 10, .15)
        arm.rod(BONE, tuple(v_e - side_tan * .17), tuple(v_e + side_tan * .17), .10, 10, .10, level=1)
        # Neat tucked cyan power conduit running cleanly along the underside of the strut
        p_c0 = v_m + rad * .08 + Vector((0.0, 0.0, .06))
        p_c1 = (v_m + v_e) * .5 + rad * .14 + Vector((0.0, 0.0, -.04))
        p_c2 = v_e + rad * .06 + Vector((0.0, 0.0, -.10))
        arm.rod(LAMP, tuple(p_c0), tuple(p_c1), .024, 6, .024, level=1)
        arm.rod(LAMP, tuple(p_c1), tuple(p_c2), .024, 6, .024, level=1)

        # Heavy Ceramic-White Upper Forearm Link connecting Elbow -> 6-Petal Hex Dish Hub
        e1, e2, e3 = ortho_basis(v_h - v_e, side_tan)
        fl = (v_h - v_e).length
        oriented_prism(arm, BONE, (v_e + v_h) * .5, e1, e2, e3,
                       [(-fl * .50, .24, .22), (fl * .50, .20, .20)], chamfer_ratio=.18)
        arm.rod(DARK, tuple(v_h - side_tan * .14), tuple(v_h + side_tan * .14), .13, 10, .13, level=1)

        # Local orthonormal basis of the 6-Petal Hexagonal Emitter Dish (pointing outward-skyward!)
        e_fwd = (rad * ce + Vector((0.0, 0.0, se))).normalized()
        e_inplane = side_tan.cross(e_fwd).normalized()

        # Central dark dish mounting hub & cobalt collar ring
        arm.rod(DARK, tuple(v_h - e_fwd * .06), tuple(v_h + e_fwd * .12), .22, 8, .18)
        arm.rod(TEAM, tuple(v_h + e_fwd * .04), tuple(v_h + e_fwd * .14), .24, 6, .20, level=1)

        # 6-PETAL HEXAGONAL FLOWER EMITTER DISH (Detail Breakdown top right!)
        for k in range(6):
            ang = k * (2 * pi / 6)
            rad_p = e_inplane * cos(ang) + side_tan * sin(ang)
            p_cell = v_h + e_fwd * .08 + rad_p * .285
            arm.rod(BONE, tuple(p_cell - e_fwd * .055), tuple(p_cell + e_fwd * .045), .142, 6, .135)
            arm.rod(DARK, tuple(p_cell + e_fwd * .025), tuple(p_cell + e_fwd * .065), .112, 6, .102, level=1)
            arm.rod(LAMP, tuple(p_cell + e_fwd * .055), tuple(p_cell + e_fwd * .080), .070, 6, .062)

        # Central Glowing Cyan Shield-Projector Tip Spike ('EmitterTip1..4')
        tip = m.part(f'EmitterTip{idx}', arm, tuple(v_h + e_fwd * .12))
        tip.rod(DARK, tuple(v_h + e_fwd * .08), tuple(v_h + e_fwd * .22), .082, 8, .062)
        tip.rod(LAMP, tuple(v_h + e_fwd * .20), tuple(v_h + e_fwd * .62), .046, 8, .028)
        orb(tip, LAMP, tuple(v_h + e_fwd * .63), .036, 8, level=0)

        m.part(f'EmitterTipOrigin{idx}', tip, tuple(v_h + e_fwd * .65))

        # --- Built-In 0.5s Blinking & Active Projection Flash Halo ('EmitterFlashH/Z{idx}') ---
        # Hidden INSIDE solid central dish hub at rest; surges +0.62m along e_fwd on blink/active!
        f_piv = tuple(v_h - e_fwd * .04)
        fl_h = m.part(f'EmitterFlashH{idx}', tip, f_piv)
        fl_z = m.part(f'EmitterFlashZ{idx}', fl_h, f_piv)
        fl_z.rod(ACCENT, tuple(v_h - e_fwd * .12), tuple(v_h + e_fwd * .08), .145, 10, .065)
        orb(fl_z, ACCENT, tuple(v_h - e_fwd * .02), .155, 10)
        orb(fl_z, LAMP, tuple(v_h - e_fwd * .02), .095, 8, level=0)

        f_d = .62
        f_dh = fl_h_sign * f_d * ce
        f_dz = f_d * se

        # 1. 'warn_blink' (12 frames = EXACT 0.5s): 3 crisp rapid blinks on ALL 4 emitter tips!
        fl_h.motion('warn_blink', fl_h_axis, [
            (0.00, 0.0), (.08, f_dh), (.22, 0.0), (.40, f_dh),
            (.56, 0.0), (.74, f_dh), (.88, 0.0), (1.00, f_dh),
        ])
        fl_z.motion('warn_blink', 'z', [
            (0.00, 0.0), (.08, f_dz), (.22, 0.0), (.40, f_dz),
            (.56, 0.0), (.74, f_dz), (.88, 0.0), (1.00, f_dz),
        ])
        arm.motion('warn_blink', rot_axis, [
            (0.00, 0.0), (.25, lift_sign * 6.0), (.65, lift_sign * 11.0), (1.00, lift_sign * 12.0),
        ])

        # 2. 'deploy': raises all 4 arms + blinks tips into active dome state
        fl_h.motion('deploy', fl_h_axis, [
            (0.00, 0.0), (.12, f_dh), (.26, 0.0), (.42, f_dh),
            (.58, 0.0), (.76, f_dh), (1.00, f_dh),
        ])
        fl_z.motion('deploy', 'z', [
            (0.00, 0.0), (.12, f_dz), (.26, 0.0), (.42, f_dz),
            (.58, 0.0), (.76, f_dz), (1.00, f_dz),
        ])
        arm.motion('deploy', rot_axis, [
            (0.00, 0.0), (.20, lift_sign * 6.0), (.75, lift_sign * 12.0), (1.00, lift_sign * 12.0),
        ])

        # 3. 'shield_active_loop' (20s active shield): pulsing projection halos at all 4 tips!
        fl_h.motion('shield_active_loop', fl_h_axis, [
            (0.00, f_dh), (.25, f_dh * 1.12), (.50, f_dh * .94),
            (.75, f_dh * 1.12), (1.00, f_dh),
        ])
        fl_z.motion('shield_active_loop', 'z', [
            (0.00, f_dz), (.25, f_dz * 1.12), (.50, f_dz * .94),
            (.75, f_dz * 1.12), (1.00, f_dz),
        ])
        arm.motion('shield_active_loop', rot_axis, [
            (0.00, lift_sign * 12.0), (.50, lift_sign * 13.5), (1.00, lift_sign * 12.0),
        ])

        # 4. 'fold' (shield shutdown after 20s): arms relax & flash halos retract cleanly!
        fl_h.motion('fold', fl_h_axis, [(0.00, f_dh), (.20, f_dh * .4), (.36, 0.0), (1.00, 0.0)])
        fl_z.motion('fold', 'z', [(0.00, f_dz), (.20, f_dz * .4), (.36, 0.0), (1.00, 0.0)])
        arm.motion('fold', rot_axis, [
            (0.00, lift_sign * 12.0), (.25, lift_sign * 11.0), (.82, lift_sign * 1.0), (1.00, 0.0),
        ])


# ---------------------------------------------------------------------------
# Main Anti-Air Shield Station Assembly
# ---------------------------------------------------------------------------

def build_shield_station(lod):
    m = Model('ShieldStation', 49, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_shield_base(base)
    build_central_reactor_tower(m, base)
    build_four_lower_ring_emitters(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='shield_station',
        build_fn=build_shield_station,
        theme=SHIELD_THEME,
        accent_cfg=SHIELD_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.0,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )