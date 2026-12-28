"""Standalone Defensive Turret: Heavy Mortar Turret (Pháo Cối Hạng Nặng).
Strictly aligned to 'Pháo cối (Heavy Mortar Turret) 3d.png' & '.png'.
Core Mechanics & Rigging:
  - 360-degree unobstructed base yaw ('GroundYaw'): ZERO rz keyframes so Godot 4
    freely rotates 360 deg toward any detected target.
  - 180-degree high-clearance barrel elevation ('GroundPitch'): ZERO rx keyframes so
    Godot 4 freely pitches the mortar barrel across 180 deg for any ballistic arc.
  - True axial barrel recoil ('MortarRecoilY' -> 'MortarSlide'): kicks back -0.24m
    strictly along the mortar bore axis in 'fire_ground' regardless of pitch/yaw!
  - Muzzle blast smoke ('SmokeY' -> 'SmokeZ') hidden inside hollow octagonal bore at
    rest and bursting out of the muzzle on 'fire_ground', plus 'MuzzleSmokePoint'
    and 'GroundMuzzle' markers for Godot 4 shell spawn & GPUParticles3D smoke.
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

# Heavy Fortified Mortar Turret palette: ceramic white, cobalt blue, gunmetal & cyan LEDs
MORTAR_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .55, .64),
    'bone': (.86, .90, .94),
    'team': (.05, .30, .86),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: soft translucent blast smoke cloud bursting from muzzle on fire_ground
MORTAR_SMOKE = {
    'name': 'BS_MortarSmoke',
    'color': (.74, .88, .96),
    'metal': .0,
    'rough': .72,
    'alpha': .46,
    'emission': 1.1,
}
REF_IMAGE = 'Pháo cối (Heavy Mortar Turret) 3d.png'


# ---------------------------------------------------------------------------
# 1. Octagonal Fortified Base, 4 Diagonal Hydraulic Outriggers & Ammo Feeder
# ---------------------------------------------------------------------------

def build_octagonal_base(m, base):
    """Build sloped octagonal bunker base, 4 hydraulic legs, stairs, ammo bay & ring."""
    # 1. Lower Dark Octagonal Foundation Plinth & Sloped Ceramic-White Bunker Body (z=0.0..1.42)
    # Build with 8 oriented beveled panels so Front/Back/Left/Right faces are cleanly flat!
    base.rod(DARK, (0.0, 0.0, .00), (0.0, 0.0, .24), 2.16, 8, 2.12)
    base.rod(BONE, (0.0, 0.0, .22), (0.0, 0.0, 1.42), 1.98, 8, 1.56)
    base.rod(DARK, (0.0, 0.0, 1.38), (0.0, 0.0, 1.48), 1.62, 16, 1.58)

    # 8 Flat Sloped Ceramic Armor Wall Faces aligned to cardinal (-Y, +Y, -X, +X) & diagonals
    for k in range(8):
        ang = k * (pi / 4)
        nx, ny = sin(ang), -cos(ang)
        rot_z = ang * 180 / pi
        # Sloped white armored wall plate (inward tilt = 16 deg)
        px, py = nx * 1.76, ny * 1.76
        e_right = Vector((cos(ang), sin(ang), 0.0))
        e_up = Vector((-nx * sin(.27), -ny * sin(.27), cos(.27))).normalized()
        e_out = e_right.cross(e_up).normalized()
        oriented_prism(base, BONE, Vector((px, py, .82)), e_right, e_out, e_up,
                       [(-.56, 1.48, .22), (.56, 1.18, .18)], chamfer_ratio=.12)
        # Cobalt-blue vertical structural seam ribs on cardinal & diagonal edges
        if k % 2 == 0:
            for s_rib in (-1, 1):
                rp = Vector((px, py, .82)) + e_right * (s_rib * .52) + e_out * .10
                oriented_prism(base, TEAM, rp, e_right, e_out, e_up,
                               [(-.54, .18, .09), (.54, .16, .08)], chamfer_ratio=.10, level=1)

    # 2. Front Armored Maintenance Stairs & Intake Vent (-Y face; Front & Hero Views!)
    base.box(DARK, (0.0, -1.82, 1.00), (.68, .18, .36), .03, level=1)
    for k in range(4):
        base.box(STEEL, (0.0, -1.91, .89 + k * .072), (.54, .04, .032), level=0)
    # Recessed 4-step maintenance staircase descending to ground at front (-Y)
    base.box(DARK, (0.0, -2.06, .34), (.78, .54, .68), .04)
    for k in range(4):
        base.box(STEEL, (0.0, -2.26 + k * .11, .08 + k * .13), (.56, .16, .08), .01, level=1)

    # 3. Rear Twin Radiator Grilles & Curved Hydraulic Hoses (+Y face; Back View!)
    for sx in (-.34, .34):
        base.box(DARK, (sx, 1.80, .94), (.46, .16, .48), .03, level=1)
        for k in range(5):
            base.box(STEEL, (sx, 1.88, .78 + k * .08), (.34, .035, .035), level=0)
        # Twin hydraulic hoses curving from lower rear wall into foundation plinth
        for dx_h in (-.10, .10):
            base.rod(DARK, (sx + dx_h, 1.88, .56), (sx + dx_h, 2.04, .36), .040, 6, .038, level=1)
            base.rod(STEEL, (sx + dx_h, 2.04, .36), (sx + dx_h, 1.98, .16), .038, 6, .038, level=0)

    # 4. Left Flank Auxiliary Generator Box & Diagonal Cooling Vent (-X face; Front/Iso Views!)
    base.box(BONE, (-1.96, .16, .58), (.52, .88, .76), .06, level=1)
    base.box(DARK, (-2.20, .16, .62), (.12, .62, .48), .03, level=1)
    base.box(DARK, (-1.82, -.64, .92), (.16, .44, .42), .03, level=1)

    # 5. Four Heavy Diagonal Hydraulic Outrigger Anchor Legs (Detail Breakdown bottom right!)
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        ang = ang_deg * pi / 180.0
        rad = Vector((cos(ang), sin(ang), 0.0))
        tan = Vector((-sin(ang), cos(ang), 0.0))
        p_top = rad * 1.66 + Vector((0.0, 0.0, 1.14))
        p_mid = rad * 2.12 + Vector((0.0, 0.0, .66))
        p_foot = rad * 2.46 + Vector((0.0, 0.0, .20))

        # Heavy cobalt & white armored top hip bracket on bunker corner
        e1, e2, e3 = ortho_basis(rad, Vector((0, 0, 1)))
        oriented_prism(base, TEAM, p_top - rad * .12, e1, e2, e3,
                       [(-.26, .58, .52), (.20, .48, .44)], chamfer_ratio=.12)
        oriented_prism(base, DARK, p_top + rad * .06, e1, e2, e3,
                       [(-.14, .36, .34), (.14, .32, .30)], chamfer_ratio=.10, level=1)

        # Heavy telescoping main hydraulic leg strut + twin side stabilizer rods!
        base.rod(BONE, tuple(p_top), tuple(p_mid), .145, 10, .132)
        base.rod(TEAM, tuple(p_top + (p_mid - p_top) * .55), tuple(p_mid), .158, 10, .150, level=1)
        base.rod(SILVER, tuple(p_mid), tuple(p_foot), .102, 10, .094)
        for s_p in (-1, 1):
            base.rod(DARK, tuple(p_top + tan * (s_p * .21)),
                     tuple(p_foot + tan * (s_p * .18)), .042, 6, .036, level=1)

        # Wide Armored Octagonal Footpad planted flush at z = 0.00m!
        fp = rad * 2.52
        base.box(DARK, (fp.x, fp.y, .08), (.68, .68, .16), .08)
        base.box(BONE, (fp.x, fp.y, .16), (.52, .52, .08), .05, level=1)
        base.rod(STEEL, (fp.x, fp.y, .18), (fp.x, fp.y, .28), .14, 8, .11, level=1)

    # 6. Right-Flank (+X) Ammunition Conveyor, 4 Upright Mortar Shells & Loader Arm!
    # Matches Detail Breakdown middle right, Side View & Hero Isometric View!
    ax, ay = 2.04, -.04
    # Steel conveyor trough & roller bed holding 4 heavy mortar shells
    base.box(DARK, (ax, ay - .12, .26), (.58, 1.18, .22), .03)
    base.box(STEEL, (ax, ay - .12, .40), (.48, 1.08, .08), .02, level=1)
    for dy_p in (-.64, .38):
        base.box(TEAM, (ax + .22, ay + dy_p, .22), (.14, .14, .44), .02, level=1)
    for k in range(5):
        base.rod(SILVER, (ax - .20, ay - .56 + k * .22, .42),
                 (ax + .20, ay - .56 + k * .22, .42), .034, 6, .034, level=0)

    # 4 Heavy Upright Mortar Shells lined up cleanly on conveyor rollers!
    for k in range(4):
        sy_m = ay - .46 + k * .23
        base.rod(DARK, (ax, sy_m, .45), (ax, sy_m, .64), .078, 8, .078)
        base.rod(TEAM, (ax, sy_m, .62), (ax, sy_m, .68), .082, 8, .082, level=1)
        base.rod(SILVER, (ax, sy_m, .68), (ax, sy_m, .86), .076, 8, .018)

    # Armored Blue-Slatted Ammo Power Cabinet with Cyan Bars & Curved Conduit (Side & Iso Views!)
    base.box(DARK, (ax + .04, ay + .78, .50), (.66, .62, 1.00), .05)
    base.box(TEAM, (ax + .06, ay + .78, .66), (.68, .56, .58), .04, level=1)
    for k in range(3):
        base.box(LAMP, (ax + .40, ay + .78, .58 + k * .13), (.04, .34, .055), level=1)
    # Curved glowing cyan energy conduit pipe arching from top of cabinet into bunker wall!
    base.rod(LAMP, (ax + .04, ay + .78, 1.00), (ax + .04, ay + .78, 1.24), .044, 8, .044, level=1)
    base.rod(LAMP, (ax + .04, ay + .78, 1.24), (1.68, ay + .78, 1.24), .044, 8, .044, level=1)

    # Articulated Robotic Ammo-Feeder Arm mounted above conveyor (cycles on fire_ground!)
    arm_piv = (1.66, ay - .04, 1.38)
    base.rod(DARK, (1.58, ay - .04, 1.32), (1.72, ay - .04, 1.38), .14, 8, .12, level=1)
    loader = m.part('AmmoLoaderArm', base, arm_piv)
    loader.rod(BONE, (1.66, ay - .04, 1.38), (2.10, ay - .04, 1.50), .072, 8, .062)
    loader.rod(DARK, (2.10, ay - .12, 1.50), (2.10, ay + .04, 1.50), .088, 8, .088)
    loader.rod(BONE, (2.10, ay - .04, 1.50), (2.06, ay - .04, 1.04), .062, 8, .050)
    for dy_g in (-.07, .07):
        loader.rod(STEEL, (2.06, ay - .04 + dy_g * .5, 1.04),
                   (2.06, ay - .04 + dy_g, .88), .024, 6, .016, level=1)
    # Single-axis 'ry' dips down to grab & load the next shell right after firing!
    loader.motion('fire_ground', 'ry', [(0, 0), (.18, 0), (.45, 22), (.74, -10), (1, 0)])

    # 7. Illuminated 360-Deg Circular Turret Bearing Ring (z = 1.44 to 1.92m)
    base.rod(DARK, (0.0, 0.0, 1.44), (0.0, 0.0, 1.76), 1.58, 20, 1.54)
    base.rod(LAMP, (0.0, 0.0, 1.56), (0.0, 0.0, 1.66), 1.57, 20, 1.57)
    # 12 dark armored dividers segmenting the cyan turret ring light band (Front/Iso Views!)
    for k in range(12):
        ang = k * (2 * pi / 12)
        slab(base, DARK, (1.57 * cos(ang), 1.57 * sin(ang), 1.61), (.12, .08, .15),
             rot=(0, 0, ang * 180 / pi + 90.0), level=1)
    base.rod(BONE, (0.0, 0.0, 1.74), (0.0, 0.0, 1.92), 1.54, 18, 1.48)
    base.rod(STEEL, (0.0, 0.0, 1.88), (0.0, 0.0, 1.95), 1.42, 18, 1.40, level=1)


# ---------------------------------------------------------------------------
# 2. 360-Deg Rotating Cradle (GroundYaw) & 180-Deg Pitching Mortar (GroundPitch)
# ---------------------------------------------------------------------------

def build_mortar_turret_head(m, base):
    """Build 360° GroundYaw cradle + 180° GroundPitch mortar barrel + axial recoil & smoke!"""
    # GroundYaw at z = 1.92 (rotates 360° freely), GroundPitch at z = 3.22 (pitches 180° freely)!
    # ZERO keyframes on GroundYaw & GroundPitch -> Godot 4 controls aiming 100% directly!
    yaw = m.part('GroundYaw', base, (0.0, 0.0, 1.92))

    # --- A. Rotating Turret Cradle Deck, Twin High Trunnion Pillars & Rear Radar ---
    # Armored rotating octagonal cradle floor platter (z = 1.92 to 2.12m)
    slab(yaw, BONE, (0.0, .06, 2.02), (2.18, 2.26, .20), chamfer=.34)
    yaw.box(DARK, (0.0, -.04, 2.09), (1.12, 1.38, .10), .03)
    for k in range(5):
        yaw.box(STEEL, (0.0, -.54 + k * .26, 2.15), (.92, .09, .03), level=0)
    # Front central glowing cyan power core block on cradle deck (Front & Iso Views!)
    yaw.box(TEAM, (0.0, -.92, 2.20), (.68, .40, .24), .04)
    yaw.box(LAMP, (0.0, -.92, 2.33), (.44, .22, .05), level=1)

    # Twin Tall Heavy Armored Trunnion Side Cheek Pillars (x = ±0.88m, z = 2.08 to 3.48m)
    for s in (-1, 1):
        px = s * .88
        # Main vertical-tapered armored side pillar (wide clear space between x = -0.68..+0.68!)
        slab(yaw, BONE, (px, .02, 2.74), (.36, 1.24, 1.32), chamfer=.10, taper=(.86, .72))
        slab(yaw, DARK, (px, .02, 2.22), (.42, 1.32, .22), chamfer=.06, level=1)
        # Circular heavy trunnion axle bearing hub & cobalt octagonal outer cap at z = 3.22!
        yaw.rod(DARK, (px - s * .22, 0.0, 3.22), (px + s * .24, 0.0, 3.22), .34, 12, .34)
        yaw.rod(BONE, (px + s * .14, 0.0, 3.22), (px + s * .28, 0.0, 3.22), .29, 10, .27)
        yaw.rod(TEAM, (px + s * .24, 0.0, 3.22), (px + s * .32, 0.0, 3.22), .19, 8, .17)

        # Signature 3 Glowing Vertical Cyan Capacitor Coils + Control Box on Outer Pillar Flanks!
        yaw.box(DARK, (px + s * .22, .22, 2.42), (.16, .66, .42), .03, level=1)
        for k in range(3):
            yaw.rod(LAMP, (px + s * .28, .02 + k * .19, 2.26),
                    (px + s * .28, .02 + k * .19, 2.58), .055, 8, .055)
        yaw.box(DARK, (px + s * .21, -.34, 2.56), (.14, .28, .22), .02, level=1)
        yaw.rod(LAMP, (px + s * .26, -.34, 2.45), (px + s * .26, -.02, 2.34), .024, 6, .024, level=0)

        # Twin Front Angled Hydraulic Recoil/Elevation Support Struts (outboard at x = ±0.74m!)
        yaw.box(DARK, (s * .74, -.94, 2.18), (.26, .34, .22), .03, level=1)
        yaw.rod(BONE, (s * .74, -.90, 2.22), (s * .74, -.52, 2.66), .095, 8, .088)
        yaw.rod(SILVER, (s * .74, -.52, 2.66), (s * .74, -.16, 3.08), .068, 8, .064)

    # Rear Curved Cantilever Radar Arm & Rotating Parabolic Targeting Dish (+Y rear!)
    # Positioned at y = +1.70, z = 2.84 so the mortar breech clears cleanly across full elevation!
    slab(yaw, BONE, (0.0, 1.34, 2.48), (.32, .86, .30), rot=(-28, 0, 0), chamfer=.06)
    yaw.box(BONE, (0.0, 1.72, 2.86), (.32, .32, .56), .05)
    for s in (-1, 1):
        slab(yaw, LAMP, (s * .165, 1.38, 2.52), (.03, .64, .06), rot=(-28, 0, 0), level=1)

    rx, ry, rz = 0.0, 1.72, 3.12
    yaw.rod(DARK, (rx, ry, rz - .04), (rx, ry, rz + .10), .16, 10, .13)
    dish = m.part('RadarDish', yaw, (rx, ry, rz))
    dish.rod(STEEL, (rx, ry, rz + .08), (rx, ry, rz + .28), .055, 8, .045)
    dish.rod(DARK, (rx, ry + .06, rz + .34), (rx, ry - .03, rz + .42), .08, 12, .30)
    dish.rod(BONE, (rx, ry - .03, rz + .42), (rx, ry - .16, rz + .52), .32, 12, .28)
    dish.rod(SILVER, (rx, ry - .03, rz + .42), (rx, ry - .09, rz + .47), .25, 12, .23, level=1)
    dish.rod(STEEL, (rx, ry - .03, rz + .42), (rx, ry - .30, rz + .62), .022, 6, .012, level=1)
    dish.rod(LAMP, (rx, ry - .30, rz + .62), (rx, ry - .34, rz + .65), .034, 6, .022, level=0)
    # Passive targeting radar scan in idle/fire/deploy/fold
    for clip, turns in (('idle_loop', 1), ('fire_ground', 1), ('deploy', 1), ('fold', 1)):
        dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * k / 24) for k in range(25)])
    m.part('RadarOrigin', yaw, (rx, ry, rz + .44))

    # --- B. 180-Degree Pitching Heavy Mortar Barrel Assembly (GroundPitch -> Recoil -> Slide) ---
    trunnion = (0.0, 0.0, 3.22)
    pitch = m.part('GroundPitch', yaw, trunnion)

    # Inner trunnion axle bar spanning the mortar breech between the twin cheek pillars
    pitch.rod(DARK, (-.74, 0.0, 3.22), (.74, 0.0, 3.22), .22, 12, .22)

    # Two-node axial recoil rig (1 axis per node -> exact 45° bore recoil at ANY GroundPitch angle!):
    # Barrel forward vector e_fwd = (0, -0.7071, +0.7071) -> Recoil = (+0.170m Y, -0.170m Z) = 0.24m!
    rec_y = m.part('MortarRecoilY', pitch, trunnion)
    slide = m.part('MortarSlide', rec_y, trunnion)

    c45 = cos(pi / 4)
    s45 = sin(pi / 4)
    P0 = Vector(trunnion)
    e_x = Vector((1.0, 0.0, 0.0))
    e_fwd = Vector((0.0, -c45, s45))     # Along barrel axis (-Y forward, +Z up at 45 deg)
    e_up = Vector((0.0, s45, c45))       # Perpendicular top-normal of barrel

    def pt(s_len, ox=0.0, ou=0.0):
        return tuple(P0 + e_fwd * s_len + e_x * ox + e_up * ou)

    # 1. Stubby Armored Ceramic-White Breech Block (s = -0.84 to +0.26 -> clears deck by 0.22m!)
    oriented_prism(slide, BONE, P0 + e_fwd * -.28, e_x, e_up, e_fwd,
                   [(-.56, .84, .82), (.42, .92, .90), (.56, .84, .82)], chamfer_ratio=.18)
    # Rear cobalt breech endcap + dark armor backing plate (Back & Side Views!)
    oriented_prism(slide, TEAM, P0 + e_fwd * -.84, e_x, e_up, e_fwd,
                   [(-.08, .72, .70), (.08, .80, .78)], chamfer_ratio=.16)
    oriented_prism(slide, DARK, P0 + e_fwd * -.92, e_x, e_up, e_fwd,
                   [(-.05, .52, .52), (.05, .58, .58)], chamfer_ratio=.14, level=1)
    # Breech side cooling louvers (4 dark slits per side) & cobalt upper/lower trim stripes
    for sx in (-1, 1):
        for k in range(4):
            oriented_prism(slide, DARK, P0 + e_fwd * (-.66 + k * .11) + e_x * (sx * .46),
                           e_x, e_up, e_fwd, [(-.025, .04, .18), (.025, .04, .18)],
                           chamfer_ratio=0.0, level=0)
    # Signature Chunky Armored Carry/Stabilizer Handle arching over top of breech (Side/Back/Detail!)
    slide.rod(BONE, pt(-.68, 0.0, .44), pt(-.62, 0.0, .62), .068, 8, .062, level=1)
    slide.rod(BONE, pt(.06, 0.0, .44), pt(.00, 0.0, .62), .068, 8, .062, level=1)
    slide.rod(BONE, pt(-.64, 0.0, .62), pt(.02, 0.0, .62), .065, 8, .065, level=1)
    slide.rod(DARK, pt(-.50, 0.0, .62), pt(-.12, 0.0, .62), .074, 8, .074, level=0)

    # 2. Heavy Cobalt & Dark-Steel Mid-Barrel Recoil Sleeve / Clamp Collar (s = +0.26 to +0.84)
    slide.rod(DARK, pt(.22), pt(.84), .52, 8, .50)
    slide.rod(TEAM, pt(.32), pt(.56), .55, 8, .55)
    slide.rod(TEAM, pt(.64), pt(.82), .53, 8, .51, level=1)
    # Protruding armored locking lugs around the recoil collar (Front & Detail Views!)
    for k in range(4):
        ang = k * (pi / 2)
        radial = e_x * cos(ang) + e_up * sin(ang)
        tang = -e_x * sin(ang) + e_up * cos(ang)
        oriented_prism(slide, DARK, P0 + e_fwd * .54 + radial * .50,
                       tang, radial, e_fwd, [(-.24, .22, .14), (.24, .20, .12)],
                       chamfer_ratio=.12, level=1)
    # Upper & lower glowing cyan square barrel status indicators right in front of collar (Front View!)
    for su in (-1, 1):
        oriented_prism(slide, DARK, P0 + e_fwd * .90 + e_up * (su * .44),
                       e_x, e_up, e_fwd, [(-.10, .18, .08), (.10, .18, .08)],
                       chamfer_ratio=.10, level=1)
        oriented_prism(slide, LAMP, P0 + e_fwd * .90 + e_up * (su * .48),
                       e_x, e_up, e_fwd, [(-.06, .11, .03), (.06, .11, .03)],
                       chamfer_ratio=0.0, level=0)

    # 3. Thick Octagonal Ceramic-White Mortar Barrel Tube (s = +0.80 to +1.44)
    slide.rod(BONE, pt(.78), pt(1.44), .45, 8, .44)
    # Recessed dark bore floor inside the barrel at s = 1.38
    slide.rod(INK, pt(1.24), pt(1.38), .32, 8, .32)

    # 4. Signature Heavy Octagonal HOLLOW Muzzle Crown with Glowing Cyan Band (s = +1.36 to +1.76!)
    # True hollow 8-wall octagonal muzzle mouth so you see right inside the mortar bore!
    n_m = 8
    r_wall = .385
    seg_w = 2.0 * r_wall * sin(pi / n_m) * 1.18
    for k in range(n_m):
        ang = (k + .5) * (2 * pi / n_m)  # flat top/bottom/left/right octagon faces!
        rad = e_x * cos(ang) + e_up * sin(ang)
        tan = -e_x * sin(ang) + e_up * cos(ang)
        # Cobalt outer collar band (s = 1.36..1.58)
        oriented_prism(slide, TEAM, P0 + e_fwd * 1.47 + rad * (r_wall + .03),
                       tan, rad, e_fwd, [(-.11, seg_w * 1.08, .12), (.11, seg_w * 1.08, .12)],
                       chamfer_ratio=.08)
        # Vivid glowing cyan ring right behind beveled white muzzle lip (s = 1.56..1.63)
        oriented_prism(slide, LAMP, P0 + e_fwd * 1.595 + rad * (r_wall + .045),
                       tan, rad, e_fwd, [(-.032, seg_w * 1.10, .09), (.032, seg_w * 1.10, .09)],
                       chamfer_ratio=.04, level=1)
        # Thick beveled ceramic-white octagonal muzzle lip framing hollow dark bore (s = 1.62..1.76)
        oriented_prism(slide, BONE, P0 + e_fwd * 1.69 + rad * r_wall,
                       tan, rad, e_fwd, [(-.075, seg_w * 1.06, .15), (.075, seg_w * .98, .11)],
                       chamfer_ratio=.12)
        # Dark interior bore liner walls inside hollow mouth (s = 1.36..1.74)
        oriented_prism(slide, INK, P0 + e_fwd * 1.55 + rad * .31,
                       tan, rad, e_fwd, [(-.19, seg_w * .84, .04), (.19, seg_w * .84, .04)],
                       chamfer_ratio=0.0, level=1)

    # Exact Godot Muzzle & Smoke Emitter Markers right at barrel exit (s = 1.82m)!
    m.part('GroundMuzzle', slide, pt(1.82))
    m.part('MortarMuzzle', slide, pt(1.82))
    m.part('MuzzleSmokePoint', slide, pt(1.84))

    # --- C. Heavy Axial Recoil Animation on 'fire_ground' (0.24m crisp kickback along bore!) ---
    # Recoil = +0.170m along local Y & -0.170m along local Z -> exact -0.24m along 45° bore!
    d_y = .24 * c45
    d_z = -.24 * s45
    rec_y.motion('fire_ground', 'y', [(0, 0), (.10, d_y), (.24, d_y * .88), (.66, d_y * .14), (1, 0)])
    slide.motion('fire_ground', 'z', [(0, 0), (.10, d_z), (.24, d_z * .88), (.66, d_z * .14), (1, 0)])

    # --- D. Built-in Muzzle Smoke Blast Burst ('SmokeY' -> 'SmokeZ', hidden inside bore at rest!) ---
    # Built at s = 0.86 (max radius 0.23m < 0.45m solid barrel -> 100% hidden in idle/deploy/fold!)
    # On fire_ground: bursts +1.52m along e_fwd (dy = -1.075m, dz = +1.075m) straight out of muzzle!
    smoke_origin = pt(.86)
    sm_y = m.part('SmokeY', slide, smoke_origin)
    sm_z = m.part('SmokeZ', sm_y, smoke_origin)

    # Multi-puff volumetric smoke ring & central blast plume (using 4th slot BS_MortarSmoke!)
    orb(sm_z, ACCENT, pt(.86), .20, 10)
    orb(sm_z, ACCENT, pt(1.02), .16, 8)
    for k in range(6):
        ang = k * (2 * pi / 6)
        radial = e_x * cos(ang) + e_up * sin(ang)
        orb(sm_z, ACCENT, tuple(P0 + e_fwd * .82 + radial * .15), .12, 8, level=1)
    orb(sm_z, LAMP, pt(.78), .12, 8, level=0)  # brief core muzzle flash inside smoke cloud!

    s_out = 1.075  # 1.075 * sqrt(2) = 1.52m -> bursts cleanly out to s = 2.38m outside muzzle!
    sm_y.motion('fire_ground', 'y', [
        (0.00, 0.0), (.05, -s_out * .78), (.22, -s_out), (.54, -s_out * 1.12),
        (.78, -s_out * .95), (.90, 0.0), (1.00, 0.0),
    ])
    sm_z.motion('fire_ground', 'z', [
        (0.00, 0.0), (.05, s_out * .78), (.22, s_out), (.54, s_out * 1.12),
        (.78, s_out * .95), (.90, 0.0), (1.00, 0.0),
    ])
    sm_z.motion('fire_ground', 'rz', [(0, 0), (.50, 95), (1, 180)])

    return yaw, pitch


# ---------------------------------------------------------------------------
# Main Heavy Mortar Turret Assembly
# ---------------------------------------------------------------------------

def build_heavy_mortar(lod):
    m = Model('HeavyMortar', 44, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_octagonal_base(m, base)
    build_mortar_turret_head(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='heavy_mortar',
        build_fn=build_heavy_mortar,
        theme=MORTAR_THEME,
        accent_cfg=MORTAR_SMOKE,
        ref_image=REF_IMAGE,
        light_scale=2.6,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (1, 0, .08)), ('back', (0, 1, .08))],
    )