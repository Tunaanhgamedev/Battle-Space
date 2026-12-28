"""Standalone Support Structure: Repair & Assist Station (4-Arm Edition).
Strictly aligned to 'Trạm sửa chữa & hỗ trợ xây dựng (Repair & Assist Station) 3d.png' & '.jpg',
upgraded with 4 evenly-spaced articulated robotic repair/welding arms around the upper hub!
Core Mechanics & Controllable Rigging:
  - Steerable Large Main Nanolathe Radar ('MainRadarYaw' -> 'MainRadarPitch'):
      * Mounted centrally on roof (360-deg unobstructed clearance from AuxRadarDish & antennas).
      * ZERO rz/rx keyframes on MainRadarYaw & MainRadarPitch so Godot 4 freely rotates the
        large radar dish straight toward any allied unit/building being repaired, built, or upgraded!
      * Includes 2 translucent cyan pulse rings ('RadarWave1Y/Z', 'RadarWave2Y/Z') hidden inside
        the dish hub at rest and pulsing outward along the emitter rod during 'assist_loop'.
      * Exact beam marker 'AssistBeamOrigin' at emitter tip for Godot 4 nanolathe assist beam.
  - Four Articulated 3-Segment Robotic Assist Arms ('RepairArmL', 'RepairArmR', 'RepairArmF',
    'RepairArmB') mounted evenly every 90 deg with curved cyan conduits, twin claws, and built-in
    plasma torch beams ('ArmBeamH/Z{L,R,F,B}') hidden at rest and igniting in 'deploy'/'assist_loop'.
  - Passive Small Auxiliary Radar ('AuxRadarDish') & twin comms antennas on rear-right roof.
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

# Clean Engineering Support Tower palette: ceramic white, cobalt blue, gunmetal & cyan nano-beam
REPAIR_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .56, .66),
    'bone': (.86, .90, .94),
    'team': (.05, .30, .86),
    'lamp': (.10, .96, 1.0),
}
# 4th material slot: radiant translucent cyan energy for radar pulse rings & 4 welding torch beams
NANO_BEAM = {
    'name': 'BS_NanoBeam',
    'color': (.18, .95, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .50,
    'emission': 3.6,
}
REF_IMAGE = 'Trạm sửa chữa & hỗ trợ xây dựng (Repair & Assist Station) 3d.png'

# Dedicated continuous loop when actively repairing, assisting construction, or upgrading
EXTRA_CLIPS = {
    'assist_loop': (236, 48),
}


# ---------------------------------------------------------------------------
# 1. Octagonal Fortified Bunker Base, Doors, Ladders & Hydraulic Anchor Legs
# ---------------------------------------------------------------------------

def build_repair_base(base):
    """Build sloped octagonal base matching Detail Breakdown bottom right & 3-Views."""
    base.rod(DARK, (0.0, 0.0, .00), (0.0, 0.0, .20), 2.12, 8, 2.08)
    base.rod(BONE, (0.0, 0.0, .18), (0.0, 0.0, 1.16), 1.98, 8, 1.48)
    base.rod(DARK, (0.0, 0.0, 1.12), (0.0, 0.0, 1.24), 1.54, 16, 1.48)

    # 8 Sloped Ceramic-White Armor Panels with Lower Recessed Industrial Stripes
    for k in range(8):
        ang = k * (pi / 4)
        nx, ny = sin(ang), -cos(ang)
        e_right = Vector((cos(ang), sin(ang), 0.0))
        e_up = Vector((-nx * sin(.38), -ny * sin(.38), cos(.38))).normalized()
        e_out = e_right.cross(e_up).normalized()
        center = Vector((nx * 1.72, ny * 1.72, .68))
        oriented_prism(base, BONE, center, e_right, e_out, e_up,
                       [(-.46, 1.28, .18), (.46, .92, .16)], chamfer_ratio=.12)
        oriented_prism(base, DARK, center - e_up * .30 + e_out * .08, e_right, e_out, e_up,
                       [(-.06, .88, .04), (.06, .84, .04)], chamfer_ratio=.04, level=0)

    # 8 Radial Cobalt-Blue Corner Ribs & Stabilizer Anchor Legs (0°, 45°, ..., 315°)
    for k in range(8):
        ang = k * (pi / 4)
        nx, ny = sin(ang), -cos(ang)
        rad = Vector((nx, ny, 0.0))
        e_right = Vector((cos(ang), sin(ang), 0.0))
        e_up = Vector((-nx * sin(.40), -ny * sin(.40), cos(.40))).normalized()
        e_out = e_right.cross(e_up).normalized()
        rot_z = ang * 180 / pi

        p_rib = Vector((nx * 1.74, ny * 1.74, .70))
        oriented_prism(base, TEAM, p_rib, e_right, e_out, e_up,
                       [(-.50, .42, .22), (.50, .36, .20)], chamfer_ratio=.10)

        if k % 2 == 0:
            if k == 0:
                p_d = rad * 1.82 + Vector((0, 0, .44))
                slab(base, DARK, (p_d.x, p_d.y, .44), (.54, .24, .70), rot=(0, 0, rot_z), chamfer=.03)
                slab(base, STEEL, (rad.x * 1.92, rad.y * 1.92, .42), (.36, .06, .54),
                     rot=(0, 0, rot_z), chamfer=.015, level=1)
                slab(base, LAMP, (rad.x * 1.94, rad.y * 1.94, .72), (.26, .03, .06),
                     rot=(0, 0, rot_z), level=0)
            elif k == 2:
                p_l = rad * 1.84 + Vector((0, 0, .48))
                slab(base, DARK, (p_l.x, p_l.y, .48), (.42, .22, .80), rot=(0, 0, rot_z), chamfer=.02, level=1)
                for s_r in (-.13, .13):
                    pr = rad * 1.94 + e_right * s_r
                    base.rod(STEEL, (pr.x, pr.y, .08), (pr.x, pr.y, .88), .024, 6, .024, level=1)
                for r_i in range(6):
                    slab(base, SILVER, (rad.x * 1.95, rad.y * 1.95, .18 + r_i * .125),
                         (.26, .03, .026), rot=(0, 0, rot_z), level=0)
            elif k == 4:
                p_v = rad * 1.82 + Vector((0, 0, .52))
                slab(base, DARK, (p_v.x, p_v.y, .52), (.56, .24, .56), rot=(0, 0, rot_z), chamfer=.03, level=1)
                for r_i in range(4):
                    slab(base, STEEL, (rad.x * 1.94, rad.y * 1.94, .36 + r_i * .10),
                         (.40, .04, .038), rot=(0, 0, rot_z), level=0)
            else:
                p_top = rad * 1.78 + Vector((0.0, 0.0, .94))
                p_bot = rad * 2.12 + Vector((0.0, 0.0, .16))
                base.rod(DARK, tuple(p_top), tuple((p_top + p_bot) * .5), .105, 8, .098)
                base.rod(SILVER, tuple((p_top + p_bot) * .5), tuple(p_bot), .076, 8, .070)
                fp = rad * 2.16
                slab(base, DARK, (fp.x, fp.y, .08), (.46, .48, .16), rot=(0, 0, rot_z), chamfer=.04)
                slab(base, BONE, (fp.x, fp.y, .16), (.34, .36, .06), rot=(0, 0, rot_z), chamfer=.02, level=1)
        else:
            p_top = rad * 1.76 + Vector((0.0, 0.0, .92))
            p_bot = rad * 2.16 + Vector((0.0, 0.0, .16))
            base.rod(DARK, tuple(p_top), tuple((p_top + p_bot) * .5), .102, 8, .094)
            base.rod(SILVER, tuple((p_top + p_bot) * .5), tuple(p_bot), .074, 8, .068)
            fp = rad * 2.22
            slab(base, DARK, (fp.x, fp.y, .08), (.48, .50, .16), rot=(0, 0, rot_z), chamfer=.04)
            slab(base, BONE, (fp.x, fp.y, .16), (.34, .36, .06), rot=(0, 0, rot_z), chamfer=.02, level=1)

    # Stepped Upper Base Collar Platform with 4 Glowing Cyan Vents (z = 1.18..1.52m)
    base.rod(DARK, (0.0, 0.0, 1.18), (0.0, 0.0, 1.44), 1.38, 12, 1.18)
    base.rod(STEEL, (0.0, 0.0, 1.40), (0.0, 0.0, 1.52), 1.14, 12, 1.06, level=1)
    for k in range(4):
        ang = k * (pi / 2)
        rot_z = ang * 180 / pi
        nx, ny = sin(ang), -cos(ang)
        slab(base, DARK, (nx * 1.18, ny * 1.18, 1.34), (.54, .22, .22), rot=(0, 0, rot_z), chamfer=.03)
        slab(base, LAMP, (nx * 1.24, ny * 1.24, 1.38), (.36, .08, .08), rot=(0, 0, rot_z), level=1)


# ---------------------------------------------------------------------------
# 2. Central Support Column, Mid Stabilizer Ring & 4-Way Octagonal Shoulder Hub
# ---------------------------------------------------------------------------

def build_tower_column_and_hub(base):
    """Build central tower column, cyan conduit pipes, mid ring & 4-way octagonal shoulder hub."""
    # 1. Lower Column Core (z = 1.50..2.52m) + Service Boxes + Curved Cyan Conduits
    base.rod(DARK, (0.0, 0.0, 1.50), (0.0, 0.0, 2.54), .68, 8, .66)
    for k in range(4):
        ang = k * (pi / 2)
        rot_z = ang * 180 / pi
        nx, ny = sin(ang), -cos(ang)
        rad = Vector((nx, ny, 0.0))
        tan = Vector((cos(ang), sin(ang), 0.0))
        p_c = (rad + tan).normalized() * .66
        slab(base, BONE, (p_c.x, p_c.y, 2.02), (.24, .22, .98),
             rot=(0, 0, rot_z + 45.0), chamfer=.03)
        p_bx = rad * .68 + tan * .20
        slab(base, STEEL, (p_bx.x, p_bx.y, 2.04), (.26, .14, .40),
             rot=(0, 0, rot_z), chamfer=.02, level=1)
        for s_p in (-.22, .22):
            p_hi = rad * .68 + tan * s_p + Vector((0.0, 0.0, 1.84))
            p_md = rad * .86 + tan * s_p + Vector((0.0, 0.0, 1.78))
            p_lo = rad * .88 + tan * s_p + Vector((0.0, 0.0, 1.48))
            base.rod(LAMP, tuple(p_hi), tuple(p_md), .036, 6, .036, level=1)
            base.rod(LAMP, tuple(p_md), tuple(p_lo), .036, 6, .036, level=1)

    # 2. Prominent Mid-Tower Ceramic-White Collar Ring with 4 Cyan Light Bars (z = 2.50..2.78m)
    base.rod(DARK, (0.0, 0.0, 2.48), (0.0, 0.0, 2.80), .86, 16, .86)
    base.rod(BONE, (0.0, 0.0, 2.52), (0.0, 0.0, 2.76), .88, 16, .88)
    for k in range(4):
        ang = k * (pi / 2)
        rot_z = ang * 180 / pi
        nx, ny = sin(ang), -cos(ang)
        slab(base, LAMP, (nx * .885, ny * .885, 2.64), (.46, .04, .11), rot=(0, 0, rot_z), level=1)
        ang_d = (k + .5) * (pi / 2)
        slab(base, DARK, (.88 * cos(ang_d), .88 * sin(ang_d), 2.64), (.16, .14, .30),
             rot=(0, 0, ang_d * 180 / pi + 45.0), chamfer=.02, level=1)

    # 3. Upper Column Neck (z = 2.78..3.48m) with Vertical Glowing Cyan Conduits & Vents
    base.rod(DARK, (0.0, 0.0, 2.78), (0.0, 0.0, 3.50), .64, 8, .68)
    for k in range(4):
        ang = k * (pi / 2)
        nx, ny = sin(ang), -cos(ang)
        rad = Vector((nx, ny, 0.0))
        tan = Vector((cos(ang), sin(ang), 0.0))
        base.rod(LAMP, tuple(rad * .66 + Vector((0, 0, 2.80))),
                 tuple(rad * .66 + Vector((0, 0, 3.46))), .042, 8, .042, level=1)
        for s_l in (-1, 1):
            p_v = rad * .60 + tan * (s_l * .24)
            base.rod(STEEL, (p_v.x, p_v.y, 2.82), (p_v.x, p_v.y, 3.44), .036, 6, .036, level=0)

    # 4. Wide Flared Octagonal Upper Shoulder Hub (z = 3.44..4.48m)
    base.rod(DARK, (0.0, 0.0, 3.44), (0.0, 0.0, 3.74), .80, 8, 1.06)
    base.rod(BONE, (0.0, 0.0, 3.70), (0.0, 0.0, 4.30), 1.12, 8, 1.04)
    base.rod(BONE, (0.0, 0.0, 4.26), (0.0, 0.0, 4.46), 1.04, 8, .92)
    base.rod(DARK, (0.0, 0.0, 4.42), (0.0, 0.0, 4.50), .88, 16, .84)

    # 4 Diagonal Ceramic-White Visor Faces with Cyan Status Bars cleanly visible between the 4 Arms!
    for k in range(4):
        ang_d = (k + .5) * (pi / 2)  # 45°, 135°, 225°, 315°
        rad = Vector((cos(ang_d), sin(ang_d), 0.0))
        tan = Vector((-sin(ang_d), cos(ang_d), 0.0))
        rot_z = ang_d * 180.0 / pi + 90.0

        slab(base, BONE, (rad.x * 1.02, rad.y * 1.02, 4.02), (.76, .20, .60),
             rot=(0, 0, rot_z), chamfer=.06)
        slab(base, LAMP, (rad.x * 1.13, rad.y * 1.13, 4.12), (.42, .035, .090),
             rot=(0, 0, rot_z), level=1)
        slab(base, LAMP, (rad.x * 1.04, rad.y * 1.04, 3.66), (.28, .06, .065),
             rot=(0, 0, rot_z), level=1)
        # Compact top roof vent louver on each diagonal shoulder
        slab(base, DARK, (rad.x * .86, rad.y * .86, 4.42), (.26, .20, .08),
             rot=(0, 0, rot_z), chamfer=.02, level=1)
        for j in range(3):
            pv = rad * 1.125 + tan * (.16 + j * .065)
            slab(base, DARK, (pv.x, pv.y, 3.94), (.030, .025, .080),
                 rot=(0, 0, rot_z), level=0)

    # 4 Cardinal Cobalt-Blue Shoulder Armor Collars framing the 4 Robotic Arm Sockets (0/90/180/270°)
    for k in range(4):
        ang = k * (pi / 2)
        rad = Vector((cos(ang), sin(ang), 0.0))
        rot_z = ang * 180.0 / pi + 90.0
        slab(base, TEAM, (rad.x * .98, rad.y * .98, 4.02), (.66, .24, .74),
             rot=(0, 0, rot_z), chamfer=.05)
        slab(base, TEAM, (rad.x * .90, rad.y * .90, 4.38), (.42, .26, .12),
             rot=(0, 0, rot_z), chamfer=.03, level=1)

    # Glowing Cyan Circular Pedestal Halo Ring on Roof surrounding Main Radar Mount
    base.rod(DARK, (0.0, 0.0, 4.46), (0.0, 0.0, 4.56), .58, 18, .54)
    base.rod(LAMP, (0.0, 0.0, 4.52), (0.0, 0.0, 4.57), .52, 18, .52)
    base.rod(DARK, (0.0, 0.0, 4.55), (0.0, 0.0, 4.60), .44, 18, .42)


# ---------------------------------------------------------------------------
# 3. Large Steerable Main Nanolathe Radar Dish (MainRadarYaw -> MainRadarPitch)
# ---------------------------------------------------------------------------

def build_steerable_main_radar_and_aux(m, base):
    """Build 360° steerable Large Main Radar (ZERO yaw/pitch keys!) + Aux Dish + 2 Antennas."""
    r_yaw = m.part('MainRadarYaw', base, (0.0, 0.0, 4.58))

    r_yaw.rod(DARK, (0.0, 0.0, 4.58), (0.0, 0.0, 4.68), .36, 12, .32)
    r_yaw.box(BONE, (0.0, .06, 4.82), (.32, .38, .30), .05)
    r_yaw.box(DARK, (0.0, .06, 4.80), (.38, .28, .22), .04, level=1)
    r_yaw.rod(STEEL, (-.22, .06, 4.92), (.22, .06, 4.92), .085, 10, .085)

    r_pitch = m.part('MainRadarPitch', r_yaw, (0.0, .06, 4.92))

    el_rad = 34.0 * pi / 180.0
    ce = cos(el_rad)
    se = sin(el_rad)
    c_bowl = Vector((0.0, -.04, 5.18))
    d_fwd = Vector((0.0, -ce, se)).normalized()
    d_x = Vector((1.0, 0.0, 0.0))
    d_up = d_fwd.cross(d_x).normalized()

    r_pitch.rod(DARK, (0.0, .06, 4.92), tuple(c_bowl - d_fwd * .06), .11, 10, .14)
    r_pitch.rod(DARK, tuple(c_bowl - d_fwd * .12), tuple(c_bowl + d_fwd * .02), .255, 12, .255)
    r_pitch.rod(STEEL, tuple(c_bowl - d_fwd * .02), tuple(c_bowl + d_fwd * .06), .20, 12, .18, level=1)

    # Concave 12-Petal Faceted Ceramic-White Parabolic Main Dish Bowl (radius 0.50m)
    for k in range(12):
        ang = k * (2 * pi / 12)
        rad_d = d_x * cos(ang) + d_up * sin(ang)
        tan_d = -d_x * sin(ang) + d_up * cos(ang)
        p_in = c_bowl + rad_d * .16
        p_out = c_bowl + rad_d * .50 + d_fwd * .20
        v_p = p_out - p_in
        l_p = v_p.length
        e_len = v_p.normalized()
        e_norm = tan_d.cross(e_len).normalized()
        oriented_prism(r_pitch, BONE, (p_in + p_out) * .5, tan_d, e_norm, e_len,
                       [(-l_p * .50, .105, .036), (l_p * .50, .285, .030)], chamfer_ratio=.06)
        oriented_prism(r_pitch, STEEL, (p_in + p_out) * .5 - e_norm * .022, tan_d, e_norm, e_len,
                       [(-l_p * .46, .088, .018), (l_p * .46, .258, .016)], chamfer_ratio=.04, level=1)

    # Glowing Cyan Concentric Emitter Core inside Main Dish
    r_pitch.rod(LAMP, tuple(c_bowl + d_fwd * .03), tuple(c_bowl + d_fwd * .075), .19, 14, .185)
    r_pitch.rod(DARK, tuple(c_bowl + d_fwd * .04), tuple(c_bowl + d_fwd * .085), .14, 14, .135)
    r_pitch.rod(LAMP, tuple(c_bowl + d_fwd * .06), tuple(c_bowl + d_fwd * .11), .095, 12, .085)

    p_tip = c_bowl + d_fwd * .82
    r_pitch.rod(DARK, tuple(c_bowl + d_fwd * .08), tuple(c_bowl + d_fwd * .22), .055, 8, .042)
    r_pitch.rod(STEEL, tuple(c_bowl + d_fwd * .20), tuple(p_tip), .026, 8, .018)
    for k in range(3):
        ang = k * (2 * pi / 3) + .52
        rad_t = d_x * cos(ang) + d_up * sin(ang)
        r_pitch.rod(DARK, tuple(c_bowl + rad_t * .34 + d_fwd * .12),
                    tuple(c_bowl + d_fwd * .38), .018, 6, .015, level=1)
    orb(r_pitch, LAMP, tuple(p_tip + d_fwd * .02), .058, 10)
    orb(r_pitch, ACCENT, tuple(p_tip + d_fwd * .02), .082, 10, level=0)

    m.part('MainRadarCenter', r_pitch, tuple(c_bowl))
    m.part('AssistBeamOrigin', r_pitch, tuple(p_tip + d_fwd * .08))

    # Built-In Concentric Translucent Cyan Pulse Wave Rings ('RadarWave1/2')
    wave_piv = tuple(c_bowl - d_fwd * .04)
    for idx, r_ring, d_min, d_max, is_lead in (
        ('1', .21, .28, .60, True),
        ('2', .15, .44, .78, False),
    ):
        wy = m.part(f'RadarWave{idx}Y', r_pitch, wave_piv)
        wz = m.part(f'RadarWave{idx}Z', wy, wave_piv)
        n_w = 12
        sw = 2.0 * r_ring * sin(pi / n_w) * 1.10
        for k in range(n_w):
            ang = k * (2 * pi / n_w)
            rad_w = d_x * cos(ang) + d_up * sin(ang)
            tan_w = -d_x * sin(ang) + d_up * cos(ang)
            oriented_prism(wz, ACCENT, c_bowl - d_fwd * .04 + rad_w * r_ring,
                           tan_w, rad_w, d_fwd, [(-.016, sw, .026), (.016, sw, .026)],
                           chamfer_ratio=.08, level=1 if idx == '2' else 2)

        wy.motion('deploy', 'y', [(0.00, 0.0), (.25, 0.0), (.80, -d_min * ce), (1.00, -d_min * ce)])
        wz.motion('deploy', 'z', [(0.00, 0.0), (.25, 0.0), (.80,  d_min * se), (1.00,  d_min * se)])
        wy.motion('fold', 'y', [(0.00, -d_min * ce), (.32, 0.0), (1.00, 0.0)])
        wz.motion('fold', 'z', [(0.00,  d_min * se), (.32, 0.0), (1.00, 0.0)])
        if is_lead:
            wy.motion('assist_loop', 'y', [
                (0.00, -d_min * ce), (.44, -d_max * ce), (.50, -d_min * ce),
                (.94, -d_max * ce), (1.00, -d_min * ce),
            ])
            wz.motion('assist_loop', 'z', [
                (0.00,  d_min * se), (.44,  d_max * se), (.50,  d_min * se),
                (.94,  d_max * se), (1.00,  d_min * se),
            ])
        else:
            d_mid = (d_min + d_max) * .5
            wy.motion('assist_loop', 'y', [
                (0.00, -d_mid * ce), (.22, -d_max * ce), (.28, -d_min * ce),
                (.72, -d_max * ce), (.78, -d_min * ce), (1.00, -d_mid * ce),
            ])
            wz.motion('assist_loop', 'z', [
                (0.00,  d_mid * se), (.22,  d_max * se), (.28,  d_min * se),
                (.72,  d_max * se), (.78,  d_min * se), (1.00,  d_mid * se),
            ])

    # Small Secondary Telemetry Dish ('AuxRadarDish') & 2 Tall Antennas on Diagonal Rear-Right Roof
    ax, ay, az = .62, .56, 4.44
    base.rod(DARK, (ax, ay, az - .04), (ax, ay, az + .14), .15, 10, .12)
    aux = m.part('AuxRadarDish', base, (ax, ay, az + .12))
    aux.rod(STEEL, (ax, ay, az + .10), (ax, ay, az + .32), .045, 8, .038)
    aux.rod(DARK, (ax, ay + .05, az + .36), (ax, ay - .02, az + .44), .06, 10, .22)
    aux.rod(BONE, (ax, ay - .02, az + .44), (ax, ay - .12, az + .52), .23, 10, .20)
    aux.rod(SILVER, (ax, ay - .02, az + .44), (ax, ay - .07, az + .48), .17, 10, .16, level=1)
    aux.rod(LAMP, (ax, ay - .22, az + .60), (ax, ay - .25, az + .63), .024, 6, .016, level=0)

    for clip, turns in (('idle_loop', 1), ('deploy', 1), ('assist_loop', 2), ('fold', 1)):
        aux.motion(clip, 'rz', [(k / 24, -360.0 * turns * k / 24) for k in range(25)])

    base.box(BONE, (.34, .66, 4.58), (.30, .24, .28), .04, level=1)
    base.box(DARK, (.34, .66, 4.74), (.20, .16, .08), .02, level=1)
    build_antenna(m, base, (.28, .68, 4.76), height=1.08, label='0', beacon=True, sway_deg=3.0)
    build_antenna(m, base, (.42, .64, 4.76), height=.66, label='1', beacon=False, sway_deg=2.5)


# ---------------------------------------------------------------------------
# 4. Four Articulated Robotic Repair & Welding Arms (Evenly Spaced at 90°!)
# ---------------------------------------------------------------------------

def build_four_repair_arms(m, base):
    """Build 4 articulated 3-segment repair/welding arms evenly spaced every 90 deg:
      - RepairArmL (-X) & RepairArmR (+X): pitch cleanly via 'ry', beam translates 'x' + 'z'
      - RepairArmF (-Y) & RepairArmB (+Y): pitch cleanly via 'rx', beam translates 'y' + 'z'
    """
    # (label, dx, dy, rot_axis, lift_sign, beam_h_axis, phase_group)
    arm_specs = [
        ('L', -1.0,  0.0, 'ry',  1.0, 'x', 0),  # Left  (-X)
        ('R',  1.0,  0.0, 'ry', -1.0, 'x', 0),  # Right (+X)
        ('F',  0.0, -1.0, 'rx', -1.0, 'y', 1),  # Front (-Y)
        ('B',  0.0,  1.0, 'rx',  1.0, 'y', 1),  # Back  (+Y)
    ]

    for label, dx, dy, rot_axis, lift_sign, bh_axis, grp in arm_specs:
        rad = Vector((dx, dy, 0.0))
        side_tan = Vector((-dy, dx, 0.0))
        rot_z = atan2(dy, dx) * 180.0 / pi

        # Stationary Armored Shoulder Socket bolted onto Cardinal Shoulder Collar (r = 0.98, z = 4.00)
        p_sh = rad * .98 + Vector((0.0, 0.0, 4.00))
        slab(base, DARK, tuple(p_sh), (.24, .44, .44), rot=(0, 0, rot_z), chamfer=.05)
        slab(base, TEAM, tuple(p_sh + rad * .08), (.12, .34, .34), rot=(0, 0, rot_z), chamfer=.03, level=1)

        arm = m.part('RepairArm' + label, base, tuple(p_sh))

        v_p1 = rad * 1.38 + Vector((0.0, 0.0, 4.24))   # Upper outer shoulder drum
        v_elb = rad * 1.88 + Vector((0.0, 0.0, 3.34))  # Outer elbow drum
        v_wrs = rad * 1.38 + Vector((0.0, 0.0, 2.58))  # Forearm wrist / torch barrel
        v_tip = rad * 1.18 + Vector((0.0, 0.0, 2.30))  # Welding plasma nozzle exit

        # 1. Shoulder Link (p_sh -> v_p1) + Shoulder Drum Joint
        e1, e2, e3 = ortho_basis(v_p1 - p_sh, side_tan)
        l0 = (v_p1 - p_sh).length
        oriented_prism(arm, BONE, (p_sh + v_p1) * .5, e1, e2, e3,
                       [(-l0 * .50, .24, .24), (l0 * .50, .22, .22)], chamfer_ratio=.16)
        arm.rod(DARK, tuple(v_p1 - side_tan * .18), tuple(v_p1 + side_tan * .18), .18, 12, .18)
        arm.rod(BONE, tuple(v_p1 - side_tan * .20), tuple(v_p1 + side_tan * .20), .12, 10, .12, level=1)

        # 2. Long Upper Arm Boom (v_p1 -> v_elb) + Hydraulic Strut + Outer Elbow Drum
        e1, e2, e3 = ortho_basis(v_elb - v_p1, side_tan)
        l1 = (v_elb - v_p1).length
        oriented_prism(arm, BONE, (v_p1 + v_elb) * .5, e1, e2, e3,
                       [(-l1 * .50, .24, .22), (l1 * .50, .20, .20)], chamfer_ratio=.18)
        arm.rod(DARK, tuple(v_p1 - rad * .10 + Vector((0, 0, -.14))),
                tuple(v_elb - rad * .10 + Vector((0, 0, -.08))), .055, 8, .050, level=1)
        arm.rod(DARK, tuple(v_elb - side_tan * .16), tuple(v_elb + side_tan * .16), .16, 12, .16)
        arm.rod(BONE, tuple(v_elb - side_tan * .18), tuple(v_elb + side_tan * .18), .10, 10, .10, level=1)

        # 3. Forearm Link (v_elb -> v_wrs) + Curved Cyan Power Hose around Elbow
        e1, e2, e3 = ortho_basis(v_wrs - v_elb, side_tan)
        l2 = (v_wrs - v_elb).length
        oriented_prism(arm, BONE, (v_elb + v_wrs) * .5, e1, e2, e3,
                       [(-l2 * .50, .20, .19), (l2 * .50, .16, .16)], chamfer_ratio=.16)
        arm.rod(STEEL, tuple(v_elb + rad * .04 + Vector((0, 0, -.04))),
                tuple(v_wrs + rad * .04 + Vector((0, 0, -.04))), .042, 6, .040, level=1)

        h_pts = [
            v_p1 + rad * .28 + Vector((0.0, 0.0, -.42)),
            v_elb + rad * .24 + Vector((0.0, 0.0, .06)),
            v_elb + rad * .22 + Vector((0.0, 0.0, -.20)),
            v_wrs + rad * .14 + Vector((0.0, 0.0, .16)),
        ]
        for h0, h1 in zip(h_pts, h_pts[1:]):
            arm.rod(LAMP, tuple(h0), tuple(h1), .030, 6, .030, level=1)

        # 4. Welding Torch Nozzle & Twin Mechanical Pincer Claws (v_wrs -> v_tip)
        e_tip = (v_tip - v_wrs).normalized()
        e_perp = side_tan.cross(e_tip).normalized()
        arm.rod(DARK, tuple(v_wrs - e_tip * .08), tuple(v_wrs + e_tip * .22), .092, 10, .072)
        arm.rod(STEEL, tuple(v_wrs + e_tip * .20), tuple(v_tip), .054, 8, .034)
        arm.rod(LAMP, tuple(v_tip - e_tip * .03), tuple(v_tip + e_tip * .02), .028, 6, .022, level=0)

        for sg in (-1, 1):
            p_g0 = v_wrs + e_tip * .12 + e_perp * (sg * .07)
            p_g1 = v_wrs + e_tip * .28 + e_perp * (sg * .14)
            p_g2 = v_tip + e_tip * .12 + e_perp * (sg * .08)
            arm.rod(DARK, tuple(p_g0), tuple(p_g1), .028, 6, .024, level=1)
            arm.rod(STEEL, tuple(p_g1), tuple(p_g2), .024, 6, .014, level=1)

        m.part('TorchTip' + label, arm, tuple(v_tip + e_tip * .04))

        # Built-In Plasma Welding Beam (tucked INSIDE forearm at rest -> shoots out in assist_loop!)
        b_piv = tuple(v_wrs - e_tip * .16)
        bh_n = m.part('ArmBeamH' + label, arm, b_piv)
        bz_n = m.part('ArmBeamZ' + label, bh_n, b_piv)
        bz_n.rod(LAMP, tuple(v_wrs - e_tip * .26), tuple(v_wrs + e_tip * .08), .024, 8, .008)
        bz_n.rod(ACCENT, tuple(v_wrs - e_tip * .28), tuple(v_wrs + e_tip * .16), .046, 8, .012)

        b_d = .56
        b_dh = (e_tip.x if bh_axis == 'x' else e_tip.y) * b_d
        b_dz = e_tip.z * b_d

        # Strictly event/state-driven arm & torch motion (ZERO motion in idle_loop!)
        arm.motion('deploy', rot_axis, [
            (0.00, 0.0), (.24, lift_sign * 4.0), (.78, lift_sign * 12.0), (1.00, lift_sign * 12.0),
        ])
        arm.motion('fold', rot_axis, [
            (0.00, lift_sign * 12.0), (.26, lift_sign * 10.0), (.82, lift_sign * 1.0), (1.00, 0.0),
        ])

        if grp == 0:
            arm.motion('assist_loop', rot_axis, [
                (0.00, lift_sign * 12.0), (.25, lift_sign * 18.0), (.50, lift_sign * 9.0),
                (.75, lift_sign * 16.0), (1.00, lift_sign * 12.0),
            ])
        else:
            arm.motion('assist_loop', rot_axis, [
                (0.00, lift_sign * 12.0), (.25, lift_sign * 8.0), (.50, lift_sign * 18.0),
                (.75, lift_sign * 10.0), (1.00, lift_sign * 12.0),
            ])

        bh_n.motion('deploy', bh_axis, [(0.00, 0.0), (.35, 0.0), (.78, b_dh), (1.00, b_dh)])
        bz_n.motion('deploy', 'z', [(0.00, 0.0), (.35, 0.0), (.78, b_dz), (1.00, b_dz)])
        bh_n.motion('fold', bh_axis, [(0.00, b_dh), (.28, 0.0), (1.00, 0.0)])
        bz_n.motion('fold', 'z', [(0.00, b_dz), (.28, 0.0), (1.00, 0.0)])
        bh_n.motion('assist_loop', bh_axis, [
            (0.00, b_dh), (.25, b_dh * 1.15), (.50, b_dh * .88),
            (.75, b_dh * 1.15), (1.00, b_dh),
        ])
        bz_n.motion('assist_loop', 'z', [
            (0.00, b_dz), (.25, b_dz * 1.15), (.50, b_dz * .88),
            (.75, b_dz * 1.15), (1.00, b_dz),
        ])


# ---------------------------------------------------------------------------
# Main 4-Arm Repair & Assist Station Assembly
# ---------------------------------------------------------------------------

def build_repair_station(lod):
    m = Model('RepairStation', 50, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_repair_base(base)
    build_tower_column_and_hub(base)
    build_steerable_main_radar_and_aux(m, base)
    build_four_repair_arms(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='repair_station',
        build_fn=build_repair_station,
        theme=REPAIR_THEME,
        accent_cfg=NANO_BEAM,
        ref_image=REF_IMAGE,
        light_scale=3.0,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )