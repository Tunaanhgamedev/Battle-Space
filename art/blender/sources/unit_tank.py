"""Standalone factory unit: Heavy Battle Tank (360-degree independent turret).
Strictly aligned to 'Xe tăng hạng nặng (Heavy Battle Tank) 3d.png'.
Uses shared vehicle modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres.
"""
from pathlib import Path
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *

REF_IMAGE = 'Xe tăng hạng nặng (Heavy Battle Tank) 3d.png'


# ---------------------------------------------------------------------------
# Heavy Trapezoidal Tank Tracks (Sloped Front Idler & Rear Drive Sprocket)
# ---------------------------------------------------------------------------

def build_heavy_tread(chassis, side):
    """Build sloped trapezoidal heavy tank track assembly on left (-1) or right (+1)."""
    s = side
    cx = s * .92
    tw = .44  # Wide heavy battle tank track belt

    # 1. Lower flat ground run & upper return run
    chassis.box(DARK, (cx, 0.0, .028), (tw, 1.84, .056), .012)
    chassis.box(DARK, (cx, 0.0, .680), (tw, 2.66, .060), .012)

    # Inner armored suspension frame behind road wheels
    chassis.box(STEEL, (cx - s * .17, 0.0, .38), (.10, 2.52, .38), .04, level=1)

    # 2. Front (-Y) & Rear (+Y) angled lower ramps + curved idler/sprocket wraps
    e_x = Vector((1.0, 0.0, 0.0))
    for dir_y in (-1, 1):
        p_bot = Vector((cx, dir_y * .90, .035))
        p_end = Vector((cx, dir_y * 1.48, .380))
        p_top = Vector((cx, dir_y * 1.32, .680))

        for a, b, thick in ((p_bot, p_end, .058), (p_end, p_top, .060)):
            seg = b - a
            seg_len = seg.length
            e3 = seg.normalized()
            e2 = e3.cross(e_x).normalized()
            oriented_prism(chassis, DARK, (a + b) * .5, e_x, e2, e3,
                           [(-seg_len * .52, tw, thick), (seg_len * .52, tw, thick)],
                           chamfer_ratio=.08)

        # Exposed tactical tread cleats along the front/rear climbs (LOD 0)
        if chassis.lod == 0:
            for k in range(5):
                f = (k + .5) / 5
                q = p_bot.lerp(p_end, f)
                chassis.box(INK, (cx, q.y + dir_y * .022, q.z - .022), (tw + .012, .055, .026), level=0)
            for k in range(3):
                f = (k + .5) / 3
                q = p_end.lerp(p_top, f)
                chassis.box(INK, (cx, q.y + dir_y * .026, q.z + .010), (tw + .012, .055, .026), level=0)

    # Cleat ribs along top belt (LOD 0)
    if chassis.lod == 0:
        for k in range(12):
            chassis.box(INK, (cx, -1.24 + k * .225, .714), (tw + .010, .062, .020), level=0)


# ---------------------------------------------------------------------------
# Heavy Armored Hull, Skirts, Glacis & Rear Stabilizers
# ---------------------------------------------------------------------------

def build_tank_hull(m):
    """Build low-slung heavy battle tank chassis, sloped fenders, tracks & 14 wheels."""
    chassis = m.part('Chassis', m.root, (0.0, 0.0, .56))

    # 1. Central Armored Hull Tub (between the two heavy tracks)
    chassis.box(DARK, (0.0, .02, .56), (1.34, 2.74, .44), .08)
    chassis.box(BONE, (0.0, .04, .92), (1.38, 2.66, .34), .10, bevel=.03)
    chassis.box(TEAM, (0.0, .04, 1.07), (1.28, 2.38, .08), .08, level=1)

    # Sloped Front Glacis Armor & Vertical Ribbed Lower Bumper (Front View)
    slab(chassis, BONE, (0.0, -1.10, .92), (1.28, .78, .26), rot=(20, 0, 0),
         chamfer=.07, taper=(.92, .96))
    slab(chassis, TEAM, (0.0, -1.36, .74), (1.32, .34, .18), rot=(32, 0, 0), chamfer=.04)
    chassis.box(DARK, (0.0, -1.44, .52), (1.24, .22, .32), .05)
    # 6 heavy vertical ribbed bumper teeth on lower front glacis (Front View detail)
    for k in range(6):
        rx = -.45 + k * .18
        chassis.box(STEEL, (rx, -1.55, .52), (.075, .08, .24), .015, level=1)
    # Front tow hooks
    for s in (-1, 1):
        chassis.box(DARK, (s * .54, -1.52, .64), (.11, .16, .16), .02, level=1)

    # Front Glacis Driver Cyan Optic Viewport (+X) & Intake Vent Louver (-X)
    chassis.box(DARK, (.34, -1.14, 1.04), (.36, .26, .12), .03, level=1)
    chassis.box(LAMP, (.34, -1.27, 1.04), (.26, .04, .06), level=0)
    chassis.box(DARK, (-.34, -1.12, 1.01), (.38, .32, .06), .02, level=1)
    for k in range(4):
        chassis.box(STEEL, (-.34, -1.22 + k * .068, 1.045), (.30, .032, .022), level=0)

    # Rear Engine Deck Louvers & Back Radiator Grilles (Back View)
    chassis.box(DARK, (0.0, 1.38, .72), (1.24, .22, .62), .06)
    chassis.box(BONE, (0.0, 1.36, .94), (1.34, .24, .24), .05, level=1)
    for s in (-1, 1):
        # Rear face twin engine radiator vents
        chassis.box(INK, (s * .34, 1.49, .78), (.42, .06, .34), .02, level=1)
        for j in range(4):
            chassis.box(STEEL, (s * .34, 1.52, .67 + j * .072), (.34, .03, .035), level=0)
        # Upper rear engine deck twin raised dark intake grilles (Hero View)
        chassis.box(DARK, (s * .44, 1.04, 1.11), (.44, .56, .10), .03, level=1)
        for j in range(4):
            chassis.box(STEEL, (s * .44, .84 + j * .13, 1.165), (.34, .045, .022), level=0)

    # 2. Bulky Armored Track Fenders & Reactive Side Skirts (Detail Breakdown & Side View)
    for s, slabel in ((-1, 'L'), (1, 'R')):
        fx = s * .96
        # Front sloped fender hood with glowing cyan headlight bar
        slab(chassis, BONE, (fx, -1.14, .88), (.54, .84, .30), rot=(16, 0, 0),
             chamfer=.07, taper=(.90, .94))
        slab(chassis, TEAM, (fx, -1.32, .94), (.50, .42, .09), rot=(18, 0, 0), chamfer=.03, level=1)
        slab(chassis, LAMP, (fx, -1.46, .84), (.26, .08, .06), rot=(18, 0, 0), level=0)

        # Front & Rear armored ceramic side skirt panels with angled cyan chevron accents
        for y_sk, dir_y in ((-.72, -1), (.72, 1)):
            chassis.box(BONE, (fx + s * .03, y_sk, .72), (.48, .72, .42), .06)
            chassis.box(TEAM, (fx + s * .10, y_sk + dir_y * .16, .62), (.38, .44, .26), .04, level=1)
            # Glowing cyan angled energy chevron on outer skirt (Side & Hero Views)
            slab(chassis, LAMP, (fx + s * .275, y_sk + dir_y * .14, .64),
                 (.035, .24, .055), rot=(dir_y * 38, 0, 0), level=0)
            for k in range(3):
                chassis.box(DARK, (fx + s * .272, y_sk - dir_y * (.10 + k * .075), .68),
                            (.025, .028, .16), level=0)

        # Central Heavy Royal-Blue Reactive Side Armor Block + Glowing Cyan Bar
        chassis.box(TEAM, (fx + s * .04, 0.0, .82), (.54, .78, .50), .07, bevel=.03)
        chassis.box(DARK, (fx + s * .04, 0.0, .54), (.50, .74, .12), .04, level=1)
        chassis.box(LAMP, (fx + s * .315, 0.0, .92), (.035, .42, .072), level=0)

        # Rear fender hood & dual glowing amber-red taillights (Back View)
        slab(chassis, BONE, (fx, 1.18, .92), (.54, .74, .32), rot=(-12, 0, 0), chamfer=.07)
        chassis.box(TEAM, (fx, 1.24, 1.04), (.50, .48, .08), .03, level=1)
        chassis.box(DARK, (fx, 1.52, .86), (.42, .10, .18), .03, level=1)
        for dx in (-.09, .09):
            chassis.box(ACCENT, (fx + dx, 1.575, .86), (.12, .035, .085), level=0)

        # Heavy Trapezoidal Track & 7 Spinning Wheels per Side (5 road + front idler + rear sprocket)
        build_heavy_tread(chassis, s)
        for idx in range(5):
            yw = -.88 + idx * .44
            build_wheel(m, chassis, (s * .92, yw, .26), s, slabel + str(idx),
                        radius=.215, width=.38, tracked=True)
        build_wheel(m, chassis, (s * .92, -1.30, .46), s, slabel + '5',
                    radius=.195, width=.38, tracked=True)
        build_wheel(m, chassis, (s * .92, 1.30, .46), s, slabel + '6',
                    radius=.195, width=.38, tracked=True)

        # Rear Recoil-Brace Stabilizer Spade (deploys downward in siege/deploy clip)
        spade_pos = (s * .42, 1.46, .46)
        spade = m.part('Spade' + slabel, chassis, spade_pos)
        spade.box(DARK, (s * .42, 1.50, .42), (.20, .14, .22), .03, level=1)
        spade.box(STEEL, (s * .42, 1.52, .32), (.24, .10, .12), .02, level=1)
        spade.motion('deploy', 'rx', [(0, 0), (.25, -40), (.45, -46), (1, -46)])
        spade.motion('fold', 'rx', [(0, -46), (.40, -46), (.78, -4), (1, 0)])

    # Heavy tank suspension hum, tread bounce, hull-down deploy & firing recoil kick
    add_ground_motion(chassis, idle_amp=.008, move_amp=.020, deploy_drop=-.06)
    chassis.motion('fire_ground', 'rx', [(0, 0), (.12, -2.4), (.36, -1.0), (.75, .3), (1, 0)])
    return chassis


# ---------------------------------------------------------------------------
# Independent 360-Degree Turret (GroundYaw -> GroundPitch -> Main + Side Guns)
# ---------------------------------------------------------------------------

def build_tank_turret(m, chassis):
    """Build 360-degree rotating heavy turret with rail-cannon, coaxial twin gun & 4-tube pod.
    NOTE: GroundYaw & GroundPitch have ZERO conflicting rotation keyframes in move/fire clips
    so Godot 4 can aim the turret smoothly across a full 360 degrees at any target!
    """
    # Center turret ring well clear of hull deck & rear louvers (z >= 1.18) for clean 360-deg rotation
    turret_pivot = (0.0, .06, 1.40)
    yaw, pitch = m.gun(chassis, 'Ground', turret_pivot)

    # 1. Turret Bearing Ring & Faceted Polygonal Heavy Armor Shell (on GroundYaw)
    yaw.rod(DARK, (0.0, .06, 1.08), (0.0, .06, 1.20), .64, 16, .60)
    yaw.rod(STEEL, (0.0, .06, 1.15), (0.0, .06, 1.21), .58, 16, .58, level=1)

    # Main armored sloped turret hull (octagonal chamfered silhouette matching Front/Side/Back)
    slab(yaw, DARK, (0.0, .08, 1.32), (1.20, 1.54, .26), chamfer=.26)
    slab(yaw, BONE, (0.0, .08, 1.46), (1.28, 1.58, .42), chamfer=.30, taper=(.80, .86))
    # Royal-blue lower cheek trim plates & top horseshoe brow armor framing gun mantlet
    slab(yaw, TEAM, (0.0, -.44, 1.32), (1.16, .54, .18), chamfer=.18)
    slab(yaw, TEAM, (0.0, -.26, 1.67), (.76, .74, .10), chamfer=.16)
    slab(yaw, BONE, (0.0, .20, 1.70), (.92, .96, .12), chamfer=.18, level=1)
    # Glowing cyan top status bar behind gun mantlet (Hero View)
    yaw.box(LAMP, (0.0, -.48, 1.725), (.28, .07, .026), level=0)

    # Commander's Raised Circular Cupola Hatch with Glowing Cyan Periscope Ring
    yaw.rod(TEAM, (0.0, .20, 1.74), (0.0, .20, 1.82), .26, 12, .23)
    yaw.rod(LAMP, (0.0, .20, 1.80), (0.0, .20, 1.85), .21, 12, .20, level=1)
    yaw.rod(BONE, (0.0, .20, 1.84), (0.0, .20, 1.90), .20, 12, .15)
    # Side recessed armor cheek vents & rear bustle tactical racks (Back View)
    for s in (-1, 1):
        # Twin forward-facing roof targeting optic sensors (Front & Hero Views)
        yaw.box(DARK, (s * .35, -.34, 1.78), (.16, .22, .14), .03, level=1)
        yaw.box(BONE, (s * .35, -.32, 1.80), (.18, .18, .11), .03, level=1)
        yaw.box(LAMP, (s * .35, -.455, 1.78), (.095, .03, .085), level=0)
        # Rear turret bustle vertical storage/exhaust racks (Back View detail)
        yaw.box(DARK, (s * .28, .88, 1.44), (.24, .14, .30), .03, level=1)
        for dx in (-.055, .055):
            yaw.rod(STEEL, (s * .28 + dx, .96, 1.34), (s * .28 + dx, .96, 1.54), .030, 6, .026, level=0)

    # Whipping Radio Antenna on Rear-Left of Turret Roof (spins 360 deg with turret!)
    ant = build_antenna(m, yaw, (.42, .56, 1.74), height=.66, label='0', beacon=False, sway_deg=7.5)
    ant.motion('fire_ground', 'rx', [(0, 0), (.16, -11), (.50, 5), (1, 0)])

    # 2. Right-Flank 4-Tube (2x2) Micro-Missile Pod (-X side of turret, Detail Breakdown)
    pod_pos = (-.78, -.02, 1.48)
    px, py, pz = pod_pos
    yaw.rod(DARK, (-.56, py, pz), (px + .10, py, pz), .11, 8, .10, level=1)
    pod = m.part('SideMissilePod', yaw, pod_pos)
    pod.box(BONE, (px, py + .04, pz), (.28, .44, .28), .05)
    pod.box(TEAM, (px, py - .16, pz), (.30, .12, .30), .04)
    pod.box(INK, (px, py - .22, pz), (.24, .05, .24), .02)
    for cx_m in (-.06, .06):
        for cz_m in (-.06, .06):
            pod.rod(STEEL, (px + cx_m, py - .21, pz + cz_m), (px + cx_m, py - .25, pz + cz_m),
                    .036, 6, .034, level=1)
            pod.rod(SILVER, (px + cx_m, py - .24, pz + cz_m), (px + cx_m, py - .28, pz + cz_m),
                    .028, 6, .016)
    m.part('AirMuzzle', pod, (px, py - .32, pz))
    pod.motion('fire_air', 'y', [(0, 0), (.10, .14), (.28, .08), (.65, .01), (1, 0)])

    # 3. Left-Flank Twin-Barrel Coaxial Autocannon (+X side of turret, Detail Breakdown)
    coax_pos = (.78, -.02, 1.44)
    cx, cy, cz = coax_pos
    pitch.rod(DARK, (.56, cy, cz), (cx - .10, cy, cz), .11, 8, .10, level=1)
    pitch.box(BONE, (cx, cy + .04, cz), (.24, .42, .24), .05)
    pitch.box(TEAM, (cx, cy - .15, cz), (.26, .12, .26), .04)

    coax = m.part('CoaxSlide', pitch, coax_pos)
    for dz_c in (-.052, .052):
        coax.rod(INK, (cx, cy - .18, cz + dz_c), (cx, cy - .82, cz + dz_c), .036, 8, .028)
        coax.rod(STEEL, (cx, cy - .26, cz + dz_c), (cx, cy - .52, cz + dz_c), .048, 8, .044, level=1)
        coax.rod(LAMP, (cx, cy - .81, cz + dz_c), (cx, cy - .84, cz + dz_c), .022, 6, level=0)
    m.part('CoaxMuzzle', coax, (cx, cy - .88, cz))
    coax.motion('fire_ground', 'y', [(0, 0), (.18, 0), (.28, .10), (.42, .03), (.54, .10), (.78, 0), (1, 0)])

    # 4. Main Heavy Plasma Rail-Cannon (on GroundPitch -> CannonSlide)
    # Armored gun mantlet nested cleanly into front turret notch
    pitch.box(DARK, (0.0, -.58, 1.40), (.44, .36, .34), .07)
    pitch.box(TEAM, (0.0, -.64, 1.40), (.48, .22, .38), .06)

    slide = m.part('CannonSlide', pitch, (0.0, -.64, 1.40))
    # Heavy octagonal main barrel spine extending to y = -2.42
    slide.rod(DARK, (0.0, -.64, 1.40), (0.0, -2.38, 1.40), .155, 8, .140)
    # Upper & lower ceramic-white armored breech housing with 4 cyan dorsal vents
    slide.box(BONE, (0.0, -.92, 1.42), (.34, .56, .34), .07)
    slide.box(TEAM, (0.0, -.92, 1.56), (.24, .44, .07), .03, level=1)
    for k in range(4):
        slide.box(LAMP, (0.0, -.76 - k * .09, 1.60), (.14, .042, .022), level=0)

    # Mid-barrel reinforced rail clamps & signature long glowing cyan plasma accelerator strips!
    slide.box(STEEL, (0.0, -1.54, 1.40), (.31, .76, .28), .06, level=1)
    slide.box(TEAM, (0.0, -1.54, 1.53), (.20, .74, .06), .02, level=1)
    slide.box(TEAM, (0.0, -1.54, 1.27), (.20, .74, .06), .02, level=1)
    for s in (-1, 1):
        slide.box(DARK, (s * .148, -1.54, 1.40), (.05, .74, .13), .015, level=1)
        slide.box(LAMP, (s * .168, -1.54, 1.40), (.035, .66, .082), level=1)

    # Massive Chamfered Octagonal Muzzle Brake with 4 Vertical Cyan Cooling Vents per Side
    slide.box(BONE, (0.0, -2.18, 1.40), (.36, .48, .34), .08)
    slide.box(DARK, (0.0, -2.36, 1.40), (.28, .16, .26), .06)
    slide.rod(INK, (0.0, -2.38, 1.40), (0.0, -2.45, 1.40), .115, 8, .105)
    slide.rod(LAMP, (0.0, -2.41, 1.40), (0.0, -2.44, 1.40), .078, 8, .068, level=0)
    for s in (-1, 1):
        for k in range(4):
            slide.box(LAMP, (s * .184, -2.04 - k * .078, 1.40), (.025, .036, .125), level=0)

    m.part('GroundMuzzle', slide, (0.0, -2.50, 1.40))
    # Heavy crisp tank cannon recoil (+0.26m backward along +Y)
    slide.motion('fire_ground', 'y', [(0, 0), (.09, .26), (.22, .22), (.56, .06), (1, 0)])

    return yaw, pitch


def build_heavy_tank(lod):
    m = Model('HeavyTank', 11, lod)
    chassis = build_tank_hull(m)
    build_tank_turret(m, chassis)
    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='tank',
        build_fn=build_heavy_tank,
        theme=VEHICLE_THEME,
        accent_cfg=SIGNAL_ACCENT,
        ref_image=REF_IMAGE,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
    )