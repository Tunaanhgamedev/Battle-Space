"""Standalone factory unit: Hexapod Walking Tank (Unit 07 - Heavy Robot Combat Vehicle).
Strictly aligned to 'Hexapod Walking Tank ... 3d.png'.
Features 6 articulated mechanical spider legs with authentic alternating tripod gait,
360-degree independent turret, heavy plasma cannon, twin 4-tube missile pods,
roof autocannon, and continuously rotating radar dish.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres.
"""
from pathlib import Path
from math import cos, sin, pi
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *

# Heavy Combat Walker palette: ceramic white, royal blue leg armor, dark joints & cyan plasma
HEXAPOD_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .070, .112),
    'steel': (.17, .23, .31),
    'silver': (.44, .52, .62),
    'bone': (.83, .88, .92),
    'team': (.03, .25, .86),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: amber-orange hazard stripes on turret flanks & rear taillights
HEXAPOD_ACCENT = {
    'name': 'BS_Signal',
    'color': (.96, .42, .08),
    'metal': .20,
    'rough': .25,
    'alpha': 1.0,
    'emission': 1.6,
}
REF_IMAGE = 'Hexapod Walking Tank Xe Tăng Nhện 6 Chân Heavy Robot Combat Vehicle pháo plasma + tên lửa + chảo radar 3d.png'


# ---------------------------------------------------------------------------
# Articulated Mechanical Spider Leg (3-Joint Hierarchy: Hip -> Femur -> Shin)
# ---------------------------------------------------------------------------

def build_hexapod_leg(m, chassis, side, slot, tag, phase):
    """Build one heavy spider-mech leg with alternating tripod gait & level siege crouch.
    side: -1 (-X side) or +1 (+X side)
    slot: -1 (Front), 0 (Mid), +1 (Rear)
    """
    s = side
    is_mid = (slot == 0)

    hip = Vector((s * .66, slot * .70, .68))
    knee = Vector((s * (1.20 if is_mid else 1.08), slot * 1.12, .82))
    ankle = Vector((s * (1.28 if is_mid else 1.22), slot * 1.24, .17))

    # 1. Hip Yaw Gimbal (rotates around Z for forward/backward stride swing)
    hip_p = m.part('Hip' + tag, chassis, tuple(hip))
    hip_p.rod(DARK, (hip.x - s * .10, hip.y, hip.z), (hip.x + s * .06, hip.y, hip.z), .14, 10, .13)
    hip_p.rod(STEEL, (hip.x + s * .03, hip.y, hip.z), (hip.x + s * .09, hip.y, hip.z), .11, 10, .10, level=1)

    # 2. Upper Femur Hydraulic Arm (rotates around Y to lift leg cleanly & squat on deploy)
    femur = m.part('Femur' + tag, hip_p, tuple(hip))
    e1, e2, e3 = ortho_basis(knee - hip, Vector((0, 0, 1)))
    f_len = (knee - hip).length
    f_mid = (hip + knee) * .5

    # Twin heavy dark mechanical femur struts + armored white upper piston guard (Detail Breakdown!)
    femur.rod(DARK, tuple(hip), tuple(knee), .095, 10, .095)
    oriented_prism(femur, STEEL, f_mid + e2 * .05, e1, e2, e3,
                   [(-f_len * .40, .18, .12), (f_len * .40, .17, .12)], chamfer_ratio=.18, level=1)
    oriented_prism(femur, BONE, f_mid + e2 * .09, e1, e2, e3,
                   [(-f_len * .28, .20, .07), (f_len * .30, .18, .06)], chamfer_ratio=.16, level=1)
    # Lower hydraulic damper cylinder beneath femur
    femur.rod(SILVER, tuple(hip - Vector((0, 0, .09))), tuple(knee - Vector((0, 0, .11))),
              .042, 8, .038, level=0)

    # Prominent Circular Armored Knee Drum Joint
    k_axis = (knee - hip)
    k_horiz = Vector((k_axis.x, k_axis.y, 0.0)).normalized()
    k_perp = Vector((-k_horiz.y, k_horiz.x, 0.0))  # Tangent perpendicular to leg plane
    femur.rod(DARK, tuple(knee - k_perp * .14), tuple(knee + k_perp * .14), .145, 12, .145)
    femur.rod(STEEL, tuple(knee - k_perp * .155), tuple(knee + k_perp * .155), .105, 10, .105, level=1)
    femur.rod(INK, tuple(knee - k_perp * .165), tuple(knee + k_perp * .165), .058, 8, .058, level=0)

    # 3. Armored Royal-Blue Shin & 3-Pad Mechanical Foot (counter-rotates on Y to stay upright!)
    shin = m.part('Shin' + tag, femur, tuple(knee))
    se1, se2, se3 = ortho_basis(ankle - knee, k_horiz)
    s_len = (ankle - knee).length
    s_mid = (knee + ankle) * .5

    # Dark inner shin hydraulic column
    shin.rod(DARK, tuple(knee), tuple(ankle), .082, 8, .068)
    # Iconic Heavy Royal-Blue Armored Shin Greave (Detail Breakdown middle right!)
    oriented_prism(
        shin, TEAM, s_mid + k_horiz * .035, k_perp, k_horiz, se3,
        [(-s_len * .46, .24, .21), (-s_len * .08, .25, .22), (s_len * .38, .21, .19)],
        chamfer_ratio=.20)
    # Recessed ceramic-white armor insert block on upper-mid outer shin face!
    oriented_prism(
        shin, BONE, s_mid + k_horiz * .115 - se3 * .08, k_perp, k_horiz, se3,
        [(-.12, .14, .06), (.12, .13, .055)], chamfer_ratio=.14, level=1)
    # Blue knee-top cap guard
    shin.box(TEAM, (knee.x + k_horiz.x * .08, knee.y + k_horiz.y * .08, knee.z + .08),
             (.20, .20, .12), .04, level=1)

    # Ankle Mechanical Ball-Joint Collar
    shin.rod(DARK, (ankle.x, ankle.y, .19), (ankle.x, ankle.y, .09), .105, 10, .115)
    shin.rod(STEEL, tuple(ankle - k_perp * .11), tuple(ankle + k_perp * .11), .068, 8, .068, level=1)

    # Heavy Broad 3-Claw Armored Foot Pad resting flush at z = 0.000!
    ax, ay = ankle.x, ankle.y
    shin.box(DARK, (ax, ay, .036), (.34, .34, .072), .07)
    shin.box(BONE, (ax, ay, .084), (.28, .28, .076), .06)
    # 3 splayed heavy mechanical stabilizer claws gripping the terrain
    for c_dir in (k_horiz, (k_horiz * .5 + k_perp * .86).normalized(),
                  (k_horiz * .5 - k_perp * .86).normalized()):
        c_pos = Vector((ax, ay, .042)) + c_dir * .16
        shin.box(STEEL, (c_pos.x, c_pos.y, .032), (.13, .13, .064), .025, level=1)
        shin.box(BONE, (c_pos.x, c_pos.y, .072), (.10, .10, .042), .02, level=0)

    # --- 4. Alternating Tripod Gait (move_loop) & Flat-Foot Siege Crouch (deploy/fold) ---
    stride_deg = 12.5
    lift_deg = 16.0 if is_mid else 20.5
    crouch_deg = 21.0 if is_mid else 28.0

    hip_keys, fem_keys, shin_keys = [], [], []
    steps = 24
    for n in range(steps + 1):
        t = n / steps
        u = (t + phase) % 1.0
        if u < .5:
            # Stance phase: foot planted flat on ground, sweeping backward (+Y)
            rz = -s * stride_deg * (1.0 - 4.0 * u)
            lift = 0.0
        else:
            # Swing phase: foot lifts smoothly off ground & steps forward (-Y)
            w = (u - .5) * 2.0  # 0..1
            rz = s * stride_deg * cos(w * pi)
            lift = lift_deg * sin(w * pi)
        hip_keys.append((t, rz))
        fem_keys.append((t, -s * lift))
        shin_keys.append((t, s * lift))

    hip_p.motion('move_loop', 'rz', hip_keys)
    femur.motion('move_loop', 'ry', fem_keys)
    shin.motion('move_loop', 'ry', shin_keys)

    # Siege crouch: chassis drops -0.18m while femurs angle up & shins stay vertical -> feet stay at z=0!
    fold_anim(femur, 'ry', -s * crouch_deg)
    fold_anim(shin, 'ry', s * crouch_deg)
    return hip_p, femur, shin


# ---------------------------------------------------------------------------
# Heavy Armored Hexapod Hull (matching Front / Side / Back & Hero Views)
# ---------------------------------------------------------------------------

def build_hexapod_hull(m):
    """Build suspended armored walker chassis, ribbed front bumper, rear grilles & 6 legs."""
    chassis = m.part('Chassis', m.root, (0.0, 0.0, .78))

    # 1. Central Heavy Armored Lower Tub & Upper Deck
    chassis.box(DARK, (0.0, .02, .68), (1.28, 2.06, .34), .09)
    chassis.box(BONE, (0.0, .02, .96), (1.36, 2.04, .32), .10, bevel=.03)
    chassis.box(TEAM, (0.0, .02, 1.13), (1.26, 1.84, .10), .08)

    # Sloped Front Glacis, Royal-Blue Nose Cap & Vertical Ribbed Lower Bumper (Front View)
    slab(chassis, BONE, (0.0, -.92, .94), (1.26, .66, .28), rot=(18, 0, 0),
         chamfer=.07, taper=(.90, .94))
    slab(chassis, TEAM, (0.0, -1.12, .78), (.66, .28, .18), rot=(26, 0, 0), chamfer=.04)
    chassis.box(DARK, (0.0, -1.16, .60), (.78, .22, .24), .04)
    for k in range(6):
        rx = -.30 + k * .12
        chassis.box(STEEL, (rx, -1.27, .60), (.052, .06, .19), .012, level=1)

    # Front Glacis Central Cyan Optic Viewport (Front & Hero Views)
    chassis.box(DARK, (0.0, -.94, 1.07), (.36, .24, .11), .03, level=1)
    chassis.box(LAMP, (0.0, -1.065, 1.07), (.24, .04, .055), level=0)

    # Front Twin Corner Light Pods & Recessed Cyan Headlights (Front & Hero Views)
    for s in (-1, 1):
        chassis.box(BONE, (s * .52, -1.04, .82), (.36, .42, .34), .06)
        chassis.box(TEAM, (s * .52, -1.12, .96), (.30, .24, .07), .02, level=1)
        # Upper & lower cyan front headlight bars + outer glowing corner chevron
        chassis.box(LAMP, (s * .52, -1.255, .90), (.18, .035, .065), level=1)
        chassis.box(LAMP, (s * .52, -1.255, .69), (.18, .035, .055), level=0)
        slab(chassis, LAMP, (s * .705, -1.08, .76), (.03, .18, .048), rot=(36, 0, 0), level=0)

    # Side Upper Armored Belt & Long Glowing Cyan Energy Strips (Side & Hero Views)
    for s in (-1, 1):
        chassis.box(BONE, (s * .70, .02, .98), (.18, 1.72, .24), .05)
        chassis.box(TEAM, (s * .72, .02, 1.04), (.16, .84, .18), .04, level=1)
        chassis.box(LAMP, (s * .805, .02, 1.04), (.030, .54, .055), level=1)

    # Rear Armored Bulkhead, Twin Radiator Vents & Glowing Amber-Red Taillights (Back View)
    chassis.box(DARK, (0.0, 1.08, .78), (1.22, .22, .50), .06)
    chassis.box(BONE, (0.0, 1.06, .98), (1.32, .24, .22), .05, level=1)
    chassis.box(DARK, (0.0, .92, 1.15), (.94, .34, .08), .03, level=1)
    for s in (-1, 1):
        chassis.box(INK, (s * .30, 1.195, .80), (.38, .05, .30), .02, level=1)
        for j in range(4):
            chassis.box(STEEL, (s * .30, 1.222, .70 + j * .065), (.30, .025, .030), level=0)
        # Outer rear circular signal lights (ACCENT = amber-red)
        chassis.box(DARK, (s * .60, 1.15, .94), (.16, .08, .16), .02, level=1)
        chassis.box(ACCENT, (s * .60, 1.195, .94), (.09, .03, .09), level=0)

    # 2. Six Articulated Mechanical Spider Legs (Alternating Tripod Gait!)
    # Group A (phase 0.0): FL (-1, -1), MR (+1, 0), RL (-1, +1)
    # Group B (phase 0.5): FR (+1, -1), ML (-1, 0), RR (+1, +1)
    leg_specs = [
        (-1, -1, 'FL', 0.0), (1, -1, 'FR', 0.5),
        (-1,  0, 'ML', 0.5), (1,  0, 'MR', 0.0),
        (-1,  1, 'RL', 0.0), (1,  1, 'RR', 0.5),
    ]
    for s, slot, tag, phase in leg_specs:
        build_hexapod_leg(m, chassis, s, slot, tag, phase)

    # 3. Heavy Walker Chassis Motion (engine hum, smooth hexapod stride bob, recoil & siege crouch)
    waves(chassis, 'idle_loop', 'z', .012)
    waves(chassis, 'move_loop', 'z', .022, cycles=2)
    chassis.motion('fire_ground', 'rx', [(0, 0), (.12, -2.5), (.38, -1.0), (.78, .3), (1, 0)])
    fold_anim(chassis, 'z', -.18)
    return chassis


# ---------------------------------------------------------------------------
# Independent 360-Degree Turret (Plasma Cannon + Dual 4-Tube Pods + Roof Gun + Radar)
# ---------------------------------------------------------------------------

def build_hexapod_turret(m, chassis):
    """Build 360-degree rotating heavy turret with zero conflicting yaw/pitch keyframes."""
    turret_pivot = (0.0, .04, 1.54)
    yaw, pitch = m.gun(chassis, 'Ground', turret_pivot)

    # 1. Heavy Turret Bearing Ring & Faceted Polygonal Armor Shell (on GroundYaw)
    yaw.rod(DARK, (0.0, .04, 1.16), (0.0, .04, 1.32), .62, 16, .58)
    yaw.rod(STEEL, (0.0, .04, 1.24), (0.0, .04, 1.32), .56, 16, .56, level=1)

    slab(yaw, DARK, (0.0, .08, 1.44), (1.18, 1.50, .24), chamfer=.26)
    slab(yaw, BONE, (0.0, .08, 1.58), (1.26, 1.54, .40), chamfer=.30, taper=(.80, .86))
    # Royal-blue lower front cheek collar & top horseshoe brow framing gun mantlet
    slab(yaw, TEAM, (0.0, -.42, 1.44), (1.14, .52, .18), chamfer=.18)
    slab(yaw, TEAM, (0.0, -.26, 1.79), (.74, .70, .10), chamfer=.16)
    slab(yaw, BONE, (0.0, .22, 1.82), (.90, .94, .12), chamfer=.18, level=1)
    # Glowing cyan status bar on front turret brow
    yaw.box(LAMP, (0.0, -.46, 1.845), (.28, .07, .026), level=0)

    # Signature Amber-Orange Tactical Caution Stripes on Both Side Turret Cheeks (Side & Hero Views)
    for s in (-1, 1):
        for k in range(4):
            slab(yaw, ACCENT, (s * .56, -.12 + k * .075, 1.56), (.035, .035, .105),
                 rot=(22, 0, 0), level=0)
        # Rear turret bustle vertical exhaust/storage racks (Back View)
        yaw.box(DARK, (s * .28, .86, 1.56), (.22, .14, .28), .03, level=1)
        for dx in (-.05, .05):
            yaw.rod(STEEL, (s * .28 + dx, .94, 1.46), (s * .28 + dx, .94, 1.66), .028, 6, .024, level=0)

    # 2. Commander's Circular Cupola Hatch on Front-Left Roof (+X side, Hero View)
    yaw.rod(TEAM, (.28, .16, 1.86), (.28, .16, 1.94), .24, 12, .21)
    yaw.rod(LAMP, (.28, .16, 1.92), (.28, .16, 1.97), .19, 12, .18, level=1)
    yaw.rod(BONE, (.28, .16, 1.96), (.28, .16, 2.02), .18, 12, .14)
    yaw.box(DARK, (.28, -.03, 1.94), (.13, .12, .10), .02, level=1)
    yaw.box(LAMP, (.28, -.095, 1.94), (.075, .025, .055), level=0)

    # 3. Roof-Mounted Coaxial Autocannon on Front-Right Roof (-X side, Side & Hero Views)
    rg_pos = (-.34, -.06, 1.88)
    rx, ry, rz = rg_pos
    roof_gun = m.part('RoofGun', yaw, rg_pos)
    roof_gun.rod(DARK, (rx, ry, 1.82), (rx, ry, 1.91), .12, 10, .10)
    roof_gun.box(BONE, (rx, ry + .02, 1.97), (.24, .28, .18), .04)
    roof_gun.box(TEAM, (rx, ry - .08, 1.97), (.20, .10, .14), .02, level=1)

    roof_slide = m.part('RoofSlide', roof_gun, rg_pos)
    roof_slide.rod(INK, (rx, ry - .12, 1.97), (rx, ry - .64, 1.97), .036, 8, .028)
    roof_slide.rod(STEEL, (rx, ry - .18, 1.97), (rx, ry - .40, 1.97), .050, 8, .044, level=1)
    roof_slide.rod(LAMP, (rx, ry - .63, 1.97), (rx, ry - .66, 1.97), .022, 6, level=0)
    m.part('CoaxMuzzle', roof_slide, (rx, ry - .70, 1.97))

    waves(roof_gun, 'idle_loop', 'rz', -18)
    roof_slide.motion('fire_ground', 'y', [(0, 0), (.18, 0), (.28, .10), (.44, .03), (.58, .10), (.80, 0), (1, 0)])

    # 4. Continuously Rotating Parabolic Radar Dish on Rear-Right Roof (-X, +Y; Side/Back/Hero Views!)
    rd_pos = (-.28, .48, 1.90)
    dx, dy, dz = rd_pos
    yaw.rod(DARK, (dx, dy, 1.82), (dx, dy, 1.93), .14, 10, .12)

    radar = m.part('RadarDish', yaw, rd_pos)
    radar.rod(STEEL, (dx, dy, 1.91), (dx, dy, 2.08), .055, 8, .046)
    p_back = (dx, dy + .06, 2.13)
    p_mid = (dx, dy - .02, 2.20)
    p_rim = (dx, dy - .12, 2.28)
    p_tip = (dx, dy - .24, 2.38)
    radar.rod(DARK, p_back, p_mid, .065, 14, .26)
    radar.rod(BONE, p_mid, p_rim, .27, 14, .24)
    radar.rod(SILVER, p_mid, (dx, dy - .07, 2.24), .22, 14, .20, level=1)
    radar.rod(STEEL, p_mid, p_tip, .022, 6, .012, level=1)
    radar.rod(LAMP, p_tip, (dx, dy - .27, 2.40), .030, 6, .018, level=0)

    # Full 360-deg active radar sweep + mast elevation in siege deploy mode
    for clip, turns in (('idle_loop', 1), ('move_loop', 2), ('fire_ground', 1), ('fire_air', 2)):
        radar.motion(clip, 'rz', [(k / 24, 360.0 * turns * k / 24) for k in range(25)])
    fold_anim(radar, 'z', .09)

    # 5. Twin Comms Whip Antennas on Rear-Left Roof (+X, +Y; Front/Back/Hero Views)
    for idx, (ax, ay, h_a) in enumerate(((.36, .62, .72), (.46, .54, .46))):
        ant = build_antenna(m, yaw, (ax, ay, 1.86), height=h_a, label=str(idx),
                            beacon=False, sway_deg=8.0 if idx == 0 else 5.5)
        ant.motion('fire_ground', 'rx', [(0, 0), (.16, -11), (.52, 5), (1, 0)])

    # 6. Twin Flank 4-Tube (2x2) Missile Launcher Pods (Mounted on BOTH sides of turret!)
    for s, label, delay in ((-1, 'R', 0.0), (1, 'L', .26)):
        px, py, pz = s * .82, .12, 1.62
        yaw.rod(DARK, (s * .56, py, pz), (px - s * .10, py, pz), .12, 8, .11, level=1)
        pod = m.part('MissilePod' + label, yaw, (px, py, pz))
        pod.box(BONE, (px, py + .06, pz), (.34, .54, .34), .055)
        pod.box(TEAM, (px, py - .18, pz), (.37, .14, .37), .045)
        pod.box(INK, (px, py - .255, pz), (.30, .06, .30), .02)
        pod.box(DARK, (px, py + .32, pz), (.28, .08, .28), .03, level=1)
        # 3 angled blue vent slashes on outer pod wall (Hero View!)
        for k in range(3):
            slab(pod, TEAM, (px + s * .175, py + .02 + k * .085, pz), (.02, .035, .14),
                 rot=(22, 0, 0), level=0)
        # 2x2 = 4 recessed metallic missile warheads
        for cx_m in (-.072, .072):
            for cz_m in (-.072, .072):
                pod.rod(STEEL, (px + cx_m, py - .24, pz + cz_m), (px + cx_m, py - .29, pz + cz_m),
                        .044, 8, .042, level=1)
                pod.rod(SILVER, (px + cx_m, py - .28, pz + cz_m), (px + cx_m, py - .34, pz + cz_m),
                        .034, 6, .016)
        m.part('AirMuzzle' + label, pod, (px, py - .38, pz))
        if delay > 0:
            keys = [(0, 0), (delay, 0), (delay + .10, .16), (delay + .28, .09), (1, 0)]
        else:
            keys = [(0, 0), (.10, .16), (.28, .09), (.64, .01), (1, 0)]
        pod.motion('fire_air', 'y', keys)

    # 7. Main Heavy Plasma Rail-Cannon (on GroundPitch -> CannonSlide; Detail Breakdown bottom right)
    pitch.box(DARK, (0.0, -.58, 1.54), (.44, .36, .34), .07)
    pitch.box(TEAM, (0.0, -.64, 1.54), (.48, .22, .38), .06)

    slide = m.part('CannonSlide', pitch, (0.0, -.64, 1.54))
    slide.rod(DARK, (0.0, -.64, 1.54), (0.0, -2.42, 1.54), .155, 8, .140)
    # Breech white shroud with 4 cyan dorsal cooling slits
    slide.box(BONE, (0.0, -.92, 1.56), (.34, .56, .34), .07)
    slide.box(TEAM, (0.0, -.92, 1.70), (.24, .44, .07), .03, level=1)
    for k in range(4):
        slide.box(LAMP, (0.0, -.76 - k * .09, 1.74), (.14, .042, .022), level=0)

    # Mid-barrel reinforced rail clamps & glowing cyan plasma accelerator strips
    slide.box(STEEL, (0.0, -1.56, 1.54), (.31, .78, .28), .06, level=1)
    slide.box(TEAM, (0.0, -1.56, 1.67), (.20, .76, .06), .02, level=1)
    slide.box(TEAM, (0.0, -1.56, 1.41), (.20, .76, .06), .02, level=1)
    for s in (-1, 1):
        slide.box(DARK, (s * .148, -1.56, 1.54), (.05, .76, .13), .015, level=1)
        slide.box(LAMP, (s * .168, -1.56, 1.54), (.035, .68, .082), level=1)

    # Heavy Chamfered Octagonal Muzzle Brake with 4 Vertical Cyan Cooling Vents per Side
    slide.box(BONE, (0.0, -2.22, 1.54), (.36, .48, .34), .08)
    slide.box(DARK, (0.0, -2.40, 1.54), (.28, .16, .26), .06)
    slide.rod(INK, (0.0, -2.42, 1.54), (0.0, -2.49, 1.54), .115, 8, .105)
    slide.rod(LAMP, (0.0, -2.45, 1.54), (0.0, -2.48, 1.54), .078, 8, .068, level=0)
    for s in (-1, 1):
        for k in range(4):
            slide.box(LAMP, (s * .184, -2.08 - k * .078, 1.54), (.025, .036, .125), level=0)

    m.part('GroundMuzzle', slide, (0.0, -2.54, 1.54))
    slide.motion('fire_ground', 'y', [(0, 0), (.09, .25), (.22, .21), (.56, .05), (1, 0)])

    return yaw, pitch


def build_hexapod_tank(lod):
    m = Model('HexapodTank', 7, lod)
    chassis = build_hexapod_hull(m)
    build_hexapod_turret(m, chassis)
    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='hexapod',
        build_fn=build_hexapod_tank,
        theme=HEXAPOD_THEME,
        accent_cfg=HEXAPOD_ACCENT,
        ref_image=REF_IMAGE,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
    )