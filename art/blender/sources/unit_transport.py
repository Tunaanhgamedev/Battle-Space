"""Standalone factory unit: Robot Transport Carrier (Half-Track APC).
Uses shared vehicle modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up.
"""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *

REF_IMAGE = 'Xe chuyên chở robot (Robot Transport Carrier) 3d.png'


def build_transport(lod):
    m = Model('Transport', 10, lod)

    # 1. Suspended Main Chassis, Bumpers, Grille & Taillights
    chassis = m.part('Chassis', m.root, (0.0, 0.0, .56))
    chassis.box(DARK, (0.0, -.04, .56), (1.22, 3.44, .34), .10)
    chassis.box(STEEL, (0.0, -.04, .39), (1.02, 3.16, .16), .06, level=1)

    # Front bumper, radiator grille & quad cyan headlights
    chassis.box(DARK, (0.0, -1.84, .46), (1.82, .26, .26), .06)
    chassis.box(STEEL, (0.0, -1.94, .46), (.84, .10, .18), .03, level=1)
    chassis.box(DARK, (0.0, -1.80, .77), (.76, .12, .32), .05)
    for k in range(3):
        chassis.box(STEEL, (0.0, -1.87, .69 + k * .08), (.62, .035, .035), level=0)
    for s in (-1, 1):
        chassis.box(LAMP, (s * .58, -1.97, .46), (.22, .04, .08), level=0)
        chassis.box(DARK, (s * .64, -1.78, .77), (.24, .10, .12), .02, level=1)
        chassis.box(LAMP, (s * .64, -1.83, .77), (.16, .04, .065), level=0)

    # Rear bumper & glowing amber-red taillights
    chassis.box(DARK, (0.0, 1.74, .48), (1.76, .26, .26), .06)
    chassis.box(STEEL, (0.0, 1.84, .48), (.76, .10, .18), .03, level=1)
    for s in (-1, 1):
        chassis.box(ACCENT, (s * .64, 1.87, .50), (.24, .05, .10), level=1)

    # 2. Front Armored Cab (y = -1.78 to -0.32)
    chassis.shell(BONE, [
        (-1.78, 0.0, .86, 1.56, .42),
        (-1.60, 0.0, 1.06, 1.62, .68),
        (-.36, 0.0, 1.16, 1.62, .84),
    ], cut=.16)
    slab(chassis, TEAM, (0.0, -1.74, 1.04), (.82, .22, .16), rot=(18, 0, 0), chamfer=.04)
    slab(chassis, INK, (0.0, -1.54, 1.42), (1.36, .18, .36), rot=(22, 0, 0), chamfer=.04)
    slab(chassis, DARK, (0.0, -1.56, 1.42), (.08, .20, .34), rot=(22, 0, 0), level=1)
    chassis.box(BONE, (0.0, -.92, 1.52), (1.58, 1.14, .46), .12, bevel=.03)
    chassis.box(TEAM, (0.0, -1.04, 1.75), (1.66, 1.24, .16), .12, bevel=.03)
    chassis.box(BONE, (0.0, -.96, 1.84), (1.36, 1.02, .10), .10, level=1)
    chassis.box(LAMP, (0.0, -1.62, 1.72), (.42, .08, .055), level=1)
    chassis.box(LAMP, (0.0, -1.16, 1.89), (.36, .18, .04), level=0)

    for s in (-1, 1):
        chassis.box(LAMP, (s * .48, -1.64, 1.69), (.24, .06, .045), level=0)
        chassis.box(INK, (s * .80, -1.16, 1.38), (.06, .46, .28), .02, level=1)
        chassis.box(DARK, (s * .90, -1.38, 1.34), (.06, .09, .24), .02, level=0)
        chassis.rod(STEEL, (s * .80, -1.36, 1.42), (s * .90, -1.38, 1.42), .02, 5, level=0)
        for dy in (-.64, -.50):
            chassis.rod(SILVER, (s * .82, dy, .90), (s * .82, dy, 1.18), .055, 8, .055, level=1)
            chassis.rod(DARK, (s * .82, dy, 1.18), (s * .82, dy, 1.22), .045, 6, .035, level=0)
        chassis.box(BONE, (s * .82, -.75, .82), (.36, 1.34, .12), .04)
        chassis.box(TEAM, (s * .82, -.75, .88), (.34, 1.18, .06), .03, level=1)
        chassis.box(DARK, (s * .80, .14, .46), (.32, .48, .32), .06, level=1)
        chassis.box(TEAM, (s * .83, .14, .46), (.30, .28, .34), .04, level=1)
        chassis.box(LAMP, (s * .96, .14, .52), (.04, .18, .05), level=0)

    # Rear cab bulkhead collar
    chassis.box(TEAM, (0.0, -.36, 1.36), (1.66, .24, .92), .08)
    chassis.box(BONE, (0.0, -.38, 1.46), (1.56, .28, .74), .06, level=1)
    for s in (-1, 1):
        chassis.box(DARK, (s * .78, -.38, 1.42), (.08, .20, .38), .02, level=0)

    # 3. Open-Top Armored Cargo Bay (y = -0.24 to +1.68, deck z = 0.88)
    chassis.box(DARK, (0.0, .72, .81), (1.56, 1.92, .14), .04)
    chassis.box(STEEL, (0.0, .72, .87), (1.42, 1.84, .03), .02, level=1)
    for s in (-1, 1):
        chassis.box(TEAM, (s * .80, .72, .96), (.16, 1.92, .20), .03)
        chassis.box(LAMP, (s * .885, .36, .97), (.035, .52, .055), level=1)
        chassis.box(LAMP, (s * .885, 1.18, .97), (.035, .52, .055), level=1)
        chassis.box(BONE, (s * .78, .72, 1.28), (.16, 1.92, .44), .04)
        chassis.box(TEAM, (s * .78, .72, 1.50), (.18, 1.94, .07), .03, level=1)
        chassis.box(DARK, (s * .80, 1.02, .77), (.36, 1.56, .10), .04, level=1)

    # 4. Reusable Modules from unit_core.py (Tracks, 8 Wheels, Turrets, Clamps, Troopers, Ramp)
    for s, slabel in ((-1, 'L'), (1, 'R')):
        build_track_unit(chassis, x=s * .80, y_front=-1.16, y_rear=-.34, z=.36, radius=.355, width=.30, side=s)
        for idx, (y_w, is_tr) in enumerate(((-1.16, True), (-.34, True), (.62, False), (1.42, False))):
            build_wheel(m, chassis, (s * .80, y_w, .36), s, slabel + str(idx), radius=.355, width=.30, tracked=is_tr)

    build_antenna(m, chassis, (-.54, -.54, 1.86), height=.66, label='0', beacon=True, sway_deg=7.5)
    build_antenna(m, chassis, (-.42, -.54, 1.86), height=.46, label='1', beacon=False, sway_deg=5.0)

    build_turret(m, chassis, (-.44, -1.06, 1.84), label='L', barrels=1, barrel_len=.56,
                 barrel_r=.036, body_size=(.22, .28, .13), recoil_dist=.11, delay=0.0, idle_sweep=-16)
    build_turret(m, chassis, (.44, -1.06, 1.84), label='R', barrels=1, barrel_len=.56,
                 barrel_r=.036, body_size=(.22, .28, .13), recoil_dist=.11, delay=.28, idle_sweep=16)

    for y_arm, pair in ((.16, 'F'), (1.00, 'R')):
        build_gantry_arm(m, chassis, -1, pair + 'L', y_arm)
        build_gantry_arm(m, chassis, 1, pair + 'R', y_arm)

    build_mini_trooper(m, chassis, 'F', (0.0, .16, .88), deploy_shift=.52, delay_frac=.54)
    build_mini_trooper(m, chassis, 'R', (0.0, 1.00, .88), deploy_shift=.58, delay_frac=.46)

    build_ramp(m, chassis, (0.0, 1.68, .86), length=1.12, width=1.48, rest_deg=48, drop_deg=-89)
    m.part('DeployExit', m.root, (0.0, 2.55, .05))
    add_ground_motion(chassis, idle_amp=.012, move_amp=.028, deploy_drop=-.09)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='transport',
        build_fn=build_transport,
        theme=VEHICLE_THEME,
        accent_cfg=SIGNAL_ACCENT,
        ref_image=REF_IMAGE,
    )