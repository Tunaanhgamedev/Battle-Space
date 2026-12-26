"""Standalone factory unit: Wheeled Tactical Recon Bot (6x6 Twin-Rifle Autocannon).
Strictly aligned to 'Wheeled Tactical Recon Bot ... 3d.png'.
360-degree independent turret + rapid alternating twin rifle-style autocannons
+ active scanning optical sensor pod.
Uses shared vehicle modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres.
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

REF_IMAGE = 'Wheeled Tactical Recon Bot Xe Trinh Sát Chiến Thuật 6 Bánh Reconnaissance Vehicle — xe 6 bánh pháo đôi + cảm biến 3d.png'


# ---------------------------------------------------------------------------
# 6x6 Agile Armored Recon Hull & Suspension
# ---------------------------------------------------------------------------

def build_recon_hull(m):
    """Build sleek 6-wheeled armored scout chassis with suspension struts & lighting."""
    chassis = m.part('Chassis', m.root, (0.0, 0.0, .54))

    # 1. Lower Armored Underbody Tub & Front/Rear Bumpers
    chassis.box(DARK, (0.0, -.02, .54), (1.06, 2.54, .34), .08)
    chassis.box(STEEL, (0.0, -.02, .38), (.86, 2.24, .14), .05, level=1)

    # Front recessed dark bumper grille + twin vertical glowing cyan marker lights (Front View)
    chassis.box(DARK, (0.0, -1.30, .48), (1.16, .24, .26), .06)
    chassis.box(STEEL, (0.0, -1.40, .48), (.52, .08, .16), .02, level=1)
    for k in range(3):
        chassis.box(INK, (0.0, -1.445, .43 + k * .05), (.44, .025, .022), level=0)
    for s in (-1, 1):
        chassis.box(DARK, (s * .38, -1.40, .52), (.12, .09, .18), .02, level=1)
        chassis.box(LAMP, (s * .38, -1.45, .52), (.068, .035, .135), level=0)

    # Rear bumper & twin heavy radiator grilles + tow hooks (Back View)
    chassis.box(DARK, (0.0, 1.28, .66), (1.10, .20, .54), .05)
    chassis.box(BONE, (0.0, 1.26, .88), (1.18, .22, .22), .05, level=1)
    for s in (-1, 1):
        chassis.box(INK, (s * .30, 1.385, .70), (.36, .05, .30), .02, level=1)
        for j in range(4):
            chassis.box(STEEL, (s * .30, 1.412, .60 + j * .065), (.28, .025, .030), level=0)
        chassis.box(STEEL, (s * .30, 1.36, .43), (.11, .12, .12), .02, level=1)

    # 2. Sloped Ceramic-White Upper Armored Body & Royal-Blue Hood Panel (Front & Hero Views)
    chassis.box(BONE, (0.0, .06, .86), (1.16, 2.38, .36), .09, bevel=.03)
    slab(chassis, BONE, (0.0, -1.04, .78), (1.14, .72, .28), rot=(20, 0, 0),
         chamfer=.07, taper=(.90, .94))
    # Prominent royal-blue hood armor plate + twin dark hood intake vents
    slab(chassis, TEAM, (0.0, -.98, .92), (.68, .50, .08), rot=(20, 0, 0), chamfer=.05)
    for s in (-1, 1):
        chassis.box(DARK, (s * .40, -.58, 1.03), (.22, .24, .09), .03, level=1)
        for j in range(3):
            chassis.box(STEEL, (s * .40, -.64 + j * .06, 1.078), (.15, .025, .018), level=0)

    # 3. Sculpted Wheel Arches, Side Armor Pods, Rear Louvers & 6 Rolling Wheels
    for s, slabel in ((-1, 'L'), (1, 'R')):
        fx = s * .76

        # Front sloped fender with royal-blue top trim + twin white vents + cyan headlight
        slab(chassis, BONE, (fx, -.96, .80), (.42, .68, .22), rot=(16, 0, 0),
             chamfer=.06, taper=(.88, .94))
        slab(chassis, TEAM, (fx, -.98, .90), (.34, .46, .065), rot=(16, 0, 0), chamfer=.03, level=1)
        for dy in (-.88, -.97):
            slab(chassis, BONE, (fx, dy, .94), (.20, .032, .022), rot=(16, 0, 0), level=0)
        slab(chassis, LAMP, (fx, -1.27, .74), (.24, .06, .075), rot=(14, 0, 0), level=0)

        # Mid wheel arch hood & royal-blue reactive side armor block (Side & Hero Views)
        chassis.box(BONE, (fx, -.02, .86), (.38, 1.06, .20), .05)
        chassis.box(TEAM, (fx - s * .02, -.24, .70), (.30, .42, .20), .04, level=1)
        chassis.box(DARK, (fx - s * .06, -.24, .60), (.24, .34, .08), .02, level=1)

        # Rear fender hood with 5 royal-blue ribbed deck louvers + dual amber-red taillights
        chassis.box(BONE, (fx, .94, .86), (.42, .76, .24), .06)
        for k in range(5):
            chassis.box(TEAM, (fx, .66 + k * .115, 1.00), (.30, .078, .055), .015, level=1)
        chassis.box(DARK, (fx, 1.32, .80), (.32, .08, .14), .02, level=1)
        for dx in (-.07, .07):
            chassis.box(ACCENT, (fx + dx, 1.365, .80), (.095, .030, .065), level=0)

        # Visible heavy swing-arm suspension struts & axles (Detail Breakdown middle right)
        for idx, yw in enumerate((-.90, 0.0, .90)):
            chassis.rod(DARK, (s * .44, yw, .46), (s * .68, yw, .35), .068, 8, .058, level=1)
            chassis.rod(STEEL, (s * .46, yw, .58), (s * .62, yw, .40), .036, 6, .032, level=0)
            build_wheel(m, chassis, (s * .76, yw, .35), s, slabel + str(idx),
                        radius=.35, width=.28, tracked=False)

    # Agile recon vehicle suspension hum, road bounce & subtle mast-deploy settle
    add_ground_motion(chassis, idle_amp=.009, move_amp=.024, deploy_drop=-.04)
    return chassis


# ---------------------------------------------------------------------------
# Independent 360-Degree Turret, Twin Rapid-Fire Rifle Cannons & Sensor Pod
# ---------------------------------------------------------------------------

def build_recon_turret(m, chassis):
    """Build 360-degree rotating recon turret with alternating twin rifle-style autocannons.
    GroundYaw & GroundPitch carry NO conflicting move/fire keyframes so Godot 4 aims freely 360 deg.
    """
    turret_pivot = (0.0, .12, 1.32)
    yaw, pitch = m.gun(chassis, 'Ground', turret_pivot)

    # 1. Turret Bearing Ring & Sleek Low-Profile Faceted Turret Hull (on GroundYaw)
    yaw.rod(DARK, (0.0, .12, 1.01), (0.0, .12, 1.13), .50, 14, .47)
    yaw.rod(TEAM, (0.0, .12, 1.09), (0.0, .12, 1.15), .46, 14, .46, level=1)

    slab(yaw, DARK, (0.0, .16, 1.24), (.98, 1.06, .20), chamfer=.20)
    slab(yaw, BONE, (0.0, .16, 1.36), (1.04, 1.10, .34), chamfer=.22, taper=(.82, .88))

    # Top deck details matching Front / Side / Hero Views:
    # - Front-right (-X) royal-blue sloped optic/access hatch
    slab(yaw, TEAM, (-.24, -.06, 1.54), (.26, .28, .075), rot=(12, 0, 0), chamfer=.03, level=1)
    # - Mid-left (+X) raised circular royal-blue hatch cupola
    yaw.rod(BONE, (.20, .12, 1.52), (.20, .12, 1.57), .17, 12, .16, level=1)
    yaw.rod(TEAM, (.20, .12, 1.56), (.20, .12, 1.61), .14, 12, .12)
    # - Rear top intake vent & twin rear bustle rack brackets (Back View)
    yaw.box(DARK, (.06, .52, 1.54), (.34, .16, .04), .015, level=1)
    for s in (-1, 1):
        # Iconic 3 vertical royal-blue armor vent ribs on both turret side cheeks!
        for k in range(3):
            yaw.box(TEAM, (s * .515, .14 + (k - 1) * .11, 1.35), (.065, .075, .19), .015, level=1)
        # Rear turret bustle vertical storage racks (Back View detail)
        yaw.box(DARK, (s * .22, .72, 1.36), (.20, .11, .24), .025, level=1)
        for dx in (-.045, .045):
            yaw.rod(STEEL, (s * .22 + dx, .78, 1.28), (s * .22 + dx, .78, 1.44), .026, 6, .022, level=0)

    # 2. Active Scanning Optical Recon Sensor Pod (on GroundYaw, right-rear -X side)
    # Matches Detail Breakdown bottom right & Front View (viewer's left)
    sp_pos = (-.28, .26, 1.56)
    sx, sy, sz = sp_pos
    yaw.rod(DARK, (sx, sy, 1.51), (sx, sy, 1.58), .14, 10, .12)

    sensor = m.part('SensorPod', yaw, sp_pos)
    sensor.rod(STEEL, (sx, sy, 1.56), (sx, sy, 1.68), .072, 8, .065)
    # Hexagonal beveled white camera housing facing -Y
    slab(sensor, BONE, (sx, sy - .02, 1.77), (.24, .26, .24), chamfer=.065)
    slab(sensor, DARK, (sx, sy - .13, 1.77), (.17, .07, .17), chamfer=.045)
    # Recessed glowing cyan telephoto recon lens
    sensor.rod(TEAM, (sx, sy - .14, 1.77), (sx, sy - .175, 1.77), .078, 10, .070)
    sensor.rod(LAMP, (sx, sy - .165, 1.77), (sx, sy - .190, 1.77), .054, 10, .048)

    # Sensor pod actively scans surroundings & raises higher when deployed in recon mode
    waves(sensor, 'idle_loop', 'rz', 36)
    waves(sensor, 'move_loop', 'rz', 22)
    sensor.motion('deploy', 'z', [(0, 0), (.20, .03), (.55, .14), (1, .14)])
    sensor.motion('fold', 'z', [(0, .14), (.45, .14), (.82, .01), (1, 0)])

    # 3. Twin Comms Antennas (on GroundYaw, rear-left +X side; Detail Breakdown bottom right)
    yaw.box(DARK, (.36, .54, 1.54), (.22, .18, .06), .02, level=1)
    build_antenna(m, yaw, (.32, .54, 1.56), height=.76, label='0', beacon=False, sway_deg=8.5)
    build_antenna(m, yaw, (.42, .58, 1.56), height=.36, label='1', beacon=False, sway_deg=5.0)

    # 4. Twin Rapid-Fire Rifle-Style Autocannons (on GroundPitch -> alternating CannonSlideL/R)
    for s, label, keys in (
        (-1, 'L', [(0, 0), (.08, .09), (.22, .01), (.50, 0), (.58, .09), (.74, .01), (1, 0)]),
        (1, 'R', [(0, 0), (.25, 0), (.33, .09), (.48, .01), (.75, 0), (.83, .09), (.96, .01), (1, 0)]),
    ):
        bx = s * .25
        by = -.34
        bz = 1.32

        # Armored recessed gun mantlet & twin front turret weapon pods (Front & Detail Views)
        pitch.box(DARK, (bx, by, bz), (.26, .30, .24), .05)
        pitch.box(TEAM, (bx, by - .09, bz + .09), (.24, .18, .07), .02, level=1)
        pitch.rod(STEEL, (bx, by - .10, bz), (bx, by - .20, bz), .092, 10, .082, level=1)

        # Crisp recoiling rifle-style autocannon barrel (slim, fast alternating recoil!)
        slide = m.part('CannonSlide' + label, pitch, (bx, by, bz))
        # Outer perforated cooling jacket near breech
        slide.rod(DARK, (bx, by - .16, bz), (bx, by - .56, bz), .068, 10, .062)
        for k in range(3):
            slide.rod(STEEL, (bx, by - .24 - k * .10, bz), (bx, by - .29 - k * .10, bz),
                      .074, 10, .074, level=0)
        # Slimmer rifle-caliber precision barrel tube extending forward
        slide.rod(STEEL, (bx, by - .54, bz), (bx, by - 1.06, bz), .046, 10, .042)
        # Heavy slotted flash-hider / muzzle brake at barrel tip
        slide.rod(DARK, (bx, by - 1.02, bz), (bx, by - 1.26, bz), .062, 10, .056)
        slide.rod(INK, (bx, by - 1.24, bz), (bx, by - 1.29, bz), .036, 8, .032)
        slide.rod(LAMP, (bx, by - 1.25, bz), (bx, by - 1.28, bz), .024, 6, .020, level=0)
        # Side muzzle-brake cooling slots (LOD 0)
        for sx_m in (-1, 1):
            slide.box(STEEL, (bx + sx_m * .060, by - 1.14, bz), (.014, .12, .022), level=0)

        m.part('GroundMuzzle' + label, slide, (bx, by - 1.34, bz))

        # Fast 4-round alternating burst recoil (feels like rapid-fire heavy rifle, NOT tank shell!)
        slide.motion('fire_ground', 'y', keys)
        slide.motion('fire_air', 'y', keys)

    return yaw, pitch


def build_recon_vehicle(lod):
    m = Model('ReconBot', 8, lod)
    chassis = build_recon_hull(m)
    build_recon_turret(m, chassis)
    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='recon',
        build_fn=build_recon_vehicle,
        theme=VEHICLE_THEME,
        accent_cfg=SIGNAL_ACCENT,
        ref_image=REF_IMAGE,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
    )