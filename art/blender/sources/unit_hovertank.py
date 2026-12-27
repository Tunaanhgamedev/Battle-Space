"""Standalone factory unit: Hover Plasma Railgun Tank (Unit 05 - Anti-Gravity Combat Vehicle).
Built by the Ground Factory, capable of gliding smoothly over both land and ocean water.
Strictly aligned to the split-nose anti-gravity hull + 360-deg twin plasma railgun turret.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres.
"""
from pathlib import Path
from math import cos, sin, pi
import sys

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *

# Clean anti-gravity ceramic white, cobalt blue, dark chassis & cyan plasma
HOVER_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.044, .068, .110),
    'steel': (.17, .23, .31),
    'silver': (.46, .54, .63),
    'bone': (.84, .88, .92),
    'team': (.03, .26, .86),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: translucent glowing cyan anti-gravity thrust & railgun plasma field
HOVER_GLOW = {
    'name': 'BS_HoverGlow',
    'color': (.14, .95, 1.0),
    'metal': .05,
    'rough': .10,
    'alpha': .52,
    'emission': 3.2,
}
REF_IMAGE = 'Hover Plasma Railgun Tank Xe Tăng Đệm Khí Railgun AntiGravity Combat Vehicle tăng lơ lửng pháo Railgun đôi 3d.png'


# ---------------------------------------------------------------------------
# Circular Anti-Gravity Hover Thruster Pod (Detail Breakdown middle right)
# ---------------------------------------------------------------------------

def build_hover_pod(m, chassis, pos, side, label):
    """Articulated circular anti-gravity emitter disc + translucent cyan plasma cushion."""
    cx, cy, cz = pos
    pod = m.part('HoverPad' + label, chassis, pos)

    # 1. Armored circular hover thruster housing (white segmented rim + blue trim + dark core)
    pod.rod(DARK, (cx, cy, cz + .08), (cx, cy, cz - .05), .35, 16, .37)
    pod.rod(BONE, (cx, cy, cz + .05), (cx, cy, cz - .02), .385, 16, .375)
    pod.rod(TEAM, (cx, cy, cz - .02), (cx, cy, cz - .07), .365, 16, .325)
    # Recessed glowing cyan emitter ring underneath the pad
    pod.rod(INK, (cx, cy, cz - .06), (cx, cy, cz - .095), .275, 14, .255, level=1)
    pod.rod(LAMP, (cx, cy, cz - .075), (cx, cy, cz - .115), .245, 14, .215)

    # Outer royal-blue bumper guard wrapping the exposed outer flank of the hover pad
    slab(pod, TEAM, (cx + side * .18, cy, cz + .06), (.22, .44, .11),
         rot=(0, side * 14, 0), chamfer=.04, level=1)

    # Translucent downward anti-gravity plasma thrust halo (stays cleanly above z >= 0.04 in all clips!)
    pod.rod(ACCENT, (cx, cy, cz - .105), (cx, cy, cz - .205), .275, 14, .210)
    pod.rod(ACCENT, (cx, cy, cz - .115), (cx, cy, cz - .185), .175, 12, .115, level=0)

    # Subtle aerodynamic thrust tilt in move_loop & outward stabilization flare on deploy
    pod.motion('move_loop', 'rx', [(0, 8), (.5, 11), (1, 8)])
    fold_anim(pod, 'ry', side * 14)
    return pod


# ---------------------------------------------------------------------------
# Split-Nose Anti-Gravity Hover Hull (Catamaran Armored Body)
# ---------------------------------------------------------------------------

def build_hover_hull(m):
    """Build sleek floating split-nose hover tank chassis with 4 anti-gravity thrusters."""
    # Elevated hover pivot at z = 0.72m so vehicle floats convincingly over land & ocean waves!
    chassis = m.part('Chassis', m.root, (0.0, 0.0, .72))

    # 1. Central Armored Core Deck & Recessed Front Sensor Glacis (between twin front prongs)
    chassis.box(DARK, (0.0, .06, .58), (1.32, 2.38, .32), .09)
    chassis.box(BONE, (0.0, .14, .82), (1.38, 2.26, .26), .10, bevel=.03)
    chassis.box(TEAM, (0.0, .08, .94), (1.26, 1.98, .08), .08)

    # Sloped royal-blue central front bow plate between the two forward pontoons (Hero Art!)
    slab(chassis, TEAM, (0.0, -.92, .74), (.82, .68, .22), rot=(16, 0, 0),
         chamfer=.05, taper=(.94, .96))
    # Recessed dark front intake chin + wide glowing cyan optical sensor bar!
    chassis.box(DARK, (0.0, -1.24, .56), (.78, .22, .22), .04)
    chassis.box(LAMP, (0.0, -1.355, .57), (.46, .04, .065), level=1)
    for s in (-1, 1):
        chassis.box(LAMP, (s * .30, -1.355, .57), (.075, .04, .055), level=0)

    # Rear Armored Engine Bulkhead & Twin Slatted Radiator Grilles (Back View)
    chassis.box(DARK, (0.0, 1.32, .68), (1.24, .24, .46), .06)
    chassis.box(BONE, (0.0, 1.28, .88), (1.34, .26, .22), .05, level=1)
    for s in (-1, 1):
        chassis.box(INK, (s * .32, 1.445, .70), (.40, .05, .28), .02, level=1)
        for j in range(4):
            chassis.box(STEEL, (s * .32, 1.472, .61 + j * .060), (.32, .025, .028), level=0)
        # Rear propulsion thruster vents glowing cyan
        chassis.rod(DARK, (s * .32, 1.34, .48), (s * .32, 1.46, .46), .11, 8, .09, level=1)
        chassis.rod(LAMP, (s * .32, 1.44, .46), (s * .32, 1.49, .45), .07, 8, .055, level=0)

    # 2. Twin Forward Split-Nose Pontoons, Mid Side Intakes & Flared Rear Hover Fenders
    for s, slabel in ((-1, 'L'), (1, 'R')):
        px = s * .76

        # Forward protruding aerodynamic pontoon prong (y = -1.58 to -0.32, Hero Art!)
        chassis.box(DARK, (px, -.90, .54), (.58, 1.18, .24), .07)
        slab(chassis, BONE, (px, -.92, .74), (.62, 1.28, .26), rot=(12, 0, 0),
             chamfer=.08, taper=(.88, .92))
        # Tapered sloped nose tip capping front of pontoon
        slab(chassis, DARK, (px, -1.52, .56), (.50, .24, .18), rot=(24, 0, 0), chamfer=.04)
        for dx in (-.11, .11):
            chassis.box(LAMP, (px + dx, -1.62, .54), (.12, .035, .055), level=0)
        # Royal-blue tactical armor patch inlaid atop each front pontoon
        slab(chassis, TEAM, (px, -1.04, .89), (.28, .44, .065), rot=(12, 0, 0),
             chamfer=.04, level=1)

        # Mid-flank recessed dark vertical cooling louvers topped with royal-blue shoulder rail
        chassis.box(DARK, (px + s * .02, .02, .62), (.54, .68, .34), .05)
        for k in range(5):
            chassis.box(STEEL, (px + s * .295, -.20 + k * .11, .60), (.035, .055, .24), level=0)
        chassis.box(TEAM, (px + s * .02, .02, .83), (.58, .70, .12), .04)

        # Flared rear hover fender housing with dark roof exhaust grille & glowing side strip
        chassis.box(DARK, (s * .84, .92, .58), (.66, 1.04, .28), .07)
        slab(chassis, BONE, (s * .84, .92, .82), (.70, 1.08, .28), rot=(-6, 0, 0),
             chamfer=.08, taper=(.92, .94))
        # Dark recessed rear engine grille on top of rear fender (Hero Art!)
        chassis.box(DARK, (s * .84, .90, .97), (.44, .52, .07), .03, level=1)
        for k in range(4):
            chassis.box(STEEL, (s * .84, .71 + k * .125, 1.008), (.36, .042, .020), level=0)
        # Glowing cyan horizontal side nav-strip on outer rear flank
        chassis.box(LAMP, (s * 1.195, .94, .82), (.030, .34, .058), level=0)

        # 3. Four Circular Anti-Gravity Hover Thruster Pods (Front & Rear Corners)
        build_hover_pod(m, chassis, (s * .76, -1.04, .34), s, 'F' + slabel)
        build_hover_pod(m, chassis, (s * .84, .96, .34), s, 'R' + slabel)

    # Smooth anti-gravity hover motion (strictly 1 translation + 1 rotation axis per clip!)
    waves(chassis, 'idle_loop', 'z', .052)
    waves(chassis, 'idle_loop', 'ry', 1.8)
    waves(chassis, 'move_loop', 'z', .042, cycles=2)
    chassis.motion('move_loop', 'rx', [(0, 4.2), (.5, 5.4), (1, 4.2)])
    chassis.motion('fire_ground', 'rx', [(0, 0), (.12, -2.6), (.38, -1.1), (.76, .3), (1, 0)])
    # Hover stabilization drop for deploy / fold (keeps plasma cushions safely above ground/water)
    fold_anim(chassis, 'z', -.11)

    return chassis


# ---------------------------------------------------------------------------
# Independent 360-Degree Sleek Turret & Twin Parallel Plasma Railgun Barrels
# ---------------------------------------------------------------------------

def build_hover_turret(m, chassis):
    """Build 360-degree rotating low-profile turret with twin parallel Plasma Railguns.
    GroundYaw & GroundPitch carry NO conflicting move/fire keyframes so Godot 4 aims freely 360 deg.
    """
    # Mounted cleanly at z = 1.24m so full 360-deg turret rotation clears hull deck & rear grilles!
    turret_pivot = (0.0, .16, 1.24)
    yaw, pitch = m.gun(chassis, 'Ground', turret_pivot)

    # 1. Turret Bearing Ring & Sleek Low-Profile Sloped Polygonal Turret Hull (Hero Art!)
    yaw.rod(DARK, (0.0, .16, .95), (0.0, .16, 1.09), .56, 16, .53)
    yaw.rod(TEAM, (0.0, .16, 1.03), (0.0, .16, 1.10), .52, 16, .52, level=1)

    # Faceted low-profile beveled turret armor body
    slab(yaw, DARK, (0.0, .18, 1.18), (1.28, 1.44, .22), chamfer=.26)
    slab(yaw, BONE, (0.0, .18, 1.32), (1.36, 1.48, .36), chamfer=.30, taper=(.80, .86))
    # Rear sloped turret bustle extension
    slab(yaw, BONE, (0.0, .74, 1.30), (1.02, .46, .30), rot=(-10, 0, 0), chamfer=.14)
    yaw.box(SILVER, (0.0, .72, 1.46), (.42, .30, .06), .04, level=1)

    # Iconic Segmented Royal-Blue Side Cheek Armor Blocks (2 blocks per side, Hero Art!)
    for s in (-1, 1):
        for dy_b, d_len in ((.22, .26), (.50, .24)):
            slab(yaw, TEAM, (s * .59, dy_b, 1.30), (.24, d_len, .28),
                 rot=(0, -s * 16, 0), chamfer=.04)
        # Forward sloping blue eyebrow trim strips flanking the gun mantlet
        slab(yaw, TEAM, (s * .44, -.26, 1.46), (.22, .38, .08),
             rot=(12, -s * 14, -s * 12), chamfer=.03, level=1)
        # Rear bustle exhaust/sensor vents (LOD 0)
        yaw.box(DARK, (s * .28, .98, 1.28), (.22, .08, .18), .02, level=1)
        yaw.box(LAMP, (s * .28, 1.022, 1.28), (.14, .02, .05), level=0)

    # Top Circular Commander Hatch Cupola with C-Shaped Royal-Blue Accent Ring (Hero Art!)
    yaw.rod(SILVER, (0.0, .24, 1.49), (0.0, .24, 1.54), .36, 16, .33, level=1)
    yaw.rod(BONE, (0.0, .24, 1.53), (0.0, .24, 1.58), .30, 16, .27)
    yaw.rod(TEAM, (0.0, .24, 1.57), (0.0, .24, 1.62), .21, 14, .18)
    yaw.rod(BONE, (0.0, .20, 1.60), (0.0, .20, 1.64), .13, 12, .11, level=1)
    yaw.rod(LAMP, (0.0, .24, 1.56), (0.0, .24, 1.585), .23, 14, .22, level=0)

    # Twin Swept Rear Radio Comms Antennas (Hero Art & Detail Breakdown top right!)
    for s, idx in ((-1, '0'), (1, '1')):
        ant = build_antenna(m, yaw, (s * .40, .78, 1.46), height=.58, label=idx,
                            beacon=False, sway_deg=8.0)
        ant.motion('fire_ground', 'rx', [(0, 0), (.14, -10), (.50, 4), (1, 0)])

    # 2. Twin Parallel Plasma Railgun Barrels (on GroundPitch -> RailSlideL & RailSlideR)
    # Recessed dark dual gun mantlet bay carved cleanly into turret front
    pitch.box(DARK, (0.0, -.42, 1.24), (.74, .46, .30), .06)
    pitch.box(TEAM, (0.0, -.40, 1.38), (.68, .32, .07), .03, level=1)

    # Twin staggered-salvo Railgun recoil curves (tight 0.08s double-tap futuristic punch!)
    recoil_l = [(0, 0), (.08, .24), (.24, .18), (.60, .04), (1, 0)]
    recoil_r = [(0, 0), (.08, 0), (.16, .24), (.34, .18), (.68, .04), (1, 0)]

    for s, label, keys in ((-1, 'L', recoil_l), (1, 'R', recoil_r)):
        bx = s * .185
        by = -.46
        bz = 1.24

        # Heavy dark stationary breech housing supporting each railgun barrel
        pitch.box(DARK, (bx, by - .08, bz), (.23, .48, .25), .045)
        pitch.box(STEEL, (bx, by - .10, bz + .11), (.18, .38, .05), .015, level=1)

        # Recoiling Plasma Railgun Barrel Assembly (Hero Art & Detail Breakdown bottom right!)
        slide = m.part('RailSlide' + label, pitch, (bx, by, bz))

        # Inner dark magnetic rail accelerator core
        slide.box(DARK, (bx, by - .96, bz), (.15, 1.44, .17), .03)
        # Upper & lower ceramic-white armored electromagnetic rail shrouds
        slab(slide, BONE, (bx, by - .98, bz + .092), (.205, 1.46, .072),
             chamfer=.022, taper=(.88, .96))
        slab(slide, BONE, (bx, by - .98, bz - .092), (.205, 1.46, .072),
             chamfer=.022, taper=(.88, .96))
        # Outer white structural clamp collar near breech & mid-barrel
        slide.box(BONE, (bx, by - .48, bz), (.225, .28, .235), .04, level=1)
        slide.box(STEEL, (bx, by - 1.18, bz), (.215, .14, .215), .03, level=1)

        # Glowing Cyan Plasma Accelerator Slits & Translucent Plasma Core running down each barrel!
        slide.box(LAMP, (bx, by - .98, bz), (.172, 1.28, .062), level=1)
        slide.box(ACCENT, (bx, by - .98, bz), (.195, 1.24, .085), level=0)
        # Segmented glowing cyan dorsal rail capacitor coils along top slot (Hero Art detail!)
        for k in range(6):
            slide.box(LAMP, (bx, by - .64 - k * .145, bz + .130), (.072, .078, .022), level=0)

        # Faceted Dark Octagonal Railgun Muzzle Cap & Glowing Plasma Bore
        slide.box(DARK, (bx, by - 1.66, bz), (.21, .22, .21), .055)
        slide.rod(INK, (bx, by - 1.74, bz), (bx, by - 1.79, bz), .068, 8, .062)
        slide.rod(LAMP, (bx, by - 1.76, bz), (bx, by - 1.785, bz), .044, 8, .038, level=0)

        m.part('GroundMuzzle' + label, slide, (bx, by - 1.86, bz))
        slide.motion('fire_ground', 'y', keys)
        slide.motion('fire_air', 'y', keys)

    # Center fallback muzzle marker between the twin barrels
    m.part('GroundMuzzle', pitch, (0.0, -2.32, 1.24))
    return yaw, pitch


def build_hover_tank(lod):
    m = Model('HoverTank', 5, lod)
    chassis = build_hover_hull(m)
    build_hover_turret(m, chassis)
    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='hovertank',
        build_fn=build_hover_tank,
        theme=HOVER_THEME,
        accent_cfg=HOVER_GLOW,
        ref_image=REF_IMAGE,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
    )