"""Standalone Defensive Turret: Ground Artillery Turret (Twin Simultaneous Plasma Cannon).
Strictly aligned to 'Súng bắn dưới mặt đất (Ground Artillery Turret).png' & '3d.png'.
Core Mechanics & Rigging:
  - Ground & Surface-Sea Plasma Artillery ONLY (cannot target air units).
  - 360-degree unobstructed base yaw ('GroundYaw') & smooth elevation ('GroundPitch'):
    ZERO rz/rx keyframes on GroundYaw & GroundPitch so Godot 4 aims freely without conflict.
  - SIMULTANEOUS Twin-Barrel Plasma Firing ('fire_ground'):
      * Both 'CannonSlideL' and 'CannonSlideR' recoil together in exact sync (+0.26m)
        with a weighty turret housing kick ('TurretKick', +0.07m).
      * Twin cyan plasma muzzle flashes ('PlasmaFlashL', 'PlasmaFlashR') burst out
        simultaneously from 'GroundMuzzleL' & 'GroundMuzzleR'.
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

# Heavy Ground Plasma Artillery palette: ceramic white, cobalt blue, gunmetal & vivid cyan
ARTY_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .55, .64),
    'bone': (.86, .90, .94),
    'team': (.05, .30, .86),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for open rail cores & dual muzzle bursts
PLASMA_GLOW = {
    'name': 'BS_PlasmaGlow',
    'color': (.16, .95, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .54,
    'emission': 3.8,
}
REF_IMAGE = 'Súng bắn dưới mặt đất (Ground Artillery Turret) 3d.png'


# ---------------------------------------------------------------------------
# 1. Octagonal Fortified Bunker Base with 8 Radial Cobalt-Blue Ground Clamps
# ---------------------------------------------------------------------------

def build_octagonal_clamp_base(base):
    """Build sloped octagonal base with 8 heavy radial anchor clamps & toothed turret ring."""
    # Lower dark octagonal foundation skirt & inner armored core (z = 0.00 to 1.24m)
    base.rod(DARK, (0.0, 0.0, .00), (0.0, 0.0, .24), 1.98, 8, 1.94)
    base.rod(BONE, (0.0, 0.0, .22), (0.0, 0.0, 1.22), 1.84, 8, 1.28)
    base.rod(DARK, (0.0, 0.0, 1.18), (0.0, 0.0, 1.28), 1.32, 16, 1.28)

    # 8 Sloped Ceramic-White Trapezoidal Armor Plates between the 8 radial anchor clamps
    for k in range(8):
        ang = (k + .5) * (pi / 4)  # midpoints between the 8 clamps (22.5°, 67.5°, ...)
        nx, ny = sin(ang), -cos(ang)
        e_right = Vector((cos(ang), sin(ang), 0.0))
        e_up = Vector((-nx * sin(.44), -ny * sin(.44), cos(.44))).normalized()
        e_out = e_right.cross(e_up).normalized()
        center = Vector((nx * 1.56, ny * 1.56, .72))
        oriented_prism(base, BONE, center, e_right, e_out, e_up,
                       [(-.48, 1.04, .18), (.48, .72, .16)], chamfer_ratio=.12)
        # Subtle recessed metallic armor inspection seam on each white panel
        oriented_prism(base, STEEL, center + e_out * .085, e_right, e_out, e_up,
                       [(-.26, .58, .03), (.26, .42, .03)], chamfer_ratio=.08, level=0)

    # 8 Heavy Radial Cobalt-Blue Clamping Ribs & Ground Anchor Feet (0°, 45°, ..., 315°!)
    # Matches Detail Breakdown bottom right, Front/Side/Back & Hero Isometric Views!
    for k in range(8):
        ang = k * (pi / 4)
        nx, ny = sin(ang), -cos(ang)
        rad = Vector((nx, ny, 0.0))
        e_right = Vector((cos(ang), sin(ang), 0.0))
        e_up = Vector((-nx * sin(.46), -ny * sin(.46), cos(.46))).normalized()
        e_out = e_right.cross(e_up).normalized()

        # Sloped cobalt-blue radial buttress rib running down bunker slope
        p_rib = Vector((nx * 1.60, ny * 1.60, .74))
        oriented_prism(base, TEAM, p_rib, e_right, e_out, e_up,
                       [(-.56, .48, .26), (.56, .40, .24)], chamfer_ratio=.12)

        # Cardinal clamps (0°, 90°, 180°, 270°) carry glowing cyan status bars;
        # Diagonal clamps (45°, 135°, 225°, 315°) carry dark 4-bar cooling vents (Iso & Side Views!)
        if k % 2 == 0:
            p_led = p_rib + e_up * .06 + e_out * .135
            oriented_prism(base, DARK, p_led, e_right, e_out, e_up,
                           [(-.07, .32, .04), (.07, .32, .04)], chamfer_ratio=.08, level=1)
            oriented_prism(base, LAMP, p_led + e_out * .02, e_right, e_out, e_up,
                           [(-.035, .24, .02), (.035, .24, .02)], chamfer_ratio=0.0, level=0)
        else:
            for j in range(4):
                p_v = p_rib + e_up * (-.10 + j * .09) + e_out * .135
                oriented_prism(base, DARK, p_v, e_right, e_out, e_up,
                               [(-.022, .26, .03), (.022, .26, .03)], chamfer_ratio=0.0, level=0)

        # Heavy Articulated Steel Anchor Clamp Bracket & Ground Footpad planted flush at z = 0.00!
        p_foot = rad * 1.98
        rot_z = ang * 180 / pi
        # Ground clamp base pad (z = 0.00 to 0.16)
        slab(base, DARK, (p_foot.x, p_foot.y, .08), (.46, .52, .16), rot=(0, 0, rot_z), chamfer=.04)
        # Twin side clamp cheeks + central sloped steel lock strap (Detail Breakdown bottom right!)
        for s_c in (-1, 1):
            pc = rad * 1.88 + e_right * (s_c * .16)
            slab(base, STEEL, (pc.x, pc.y, .28), (.10, .42, .32), rot=(0, 0, rot_z),
                 chamfer=.02, level=1)
        p_strap = rad * 1.84 + Vector((0.0, 0.0, .36))
        oriented_prism(base, STEEL, p_strap, e_right, e_out, e_up,
                       [(-.26, .22, .12), (.26, .22, .12)], chamfer_ratio=.10, level=1)
        # Horizontal steel pivot pin locking clamp strap to footpad
        p_pin = rad * 1.98 + Vector((0.0, 0.0, .18))
        base.rod(DARK, tuple(p_pin - e_right * .24), tuple(p_pin + e_right * .24),
                 .052, 8, .052, level=1)

    # Heavy Circular Turret Bearing Gear Ring on top of Base (z = 1.24 to 1.54m)
    base.rod(DARK, (0.0, 0.0, 1.24), (0.0, 0.0, 1.48), 1.24, 20, 1.20)
    base.rod(STEEL, (0.0, 0.0, 1.30), (0.0, 0.0, 1.44), 1.26, 20, 1.24, level=1)
    # 12 armored ring lugs around the bearing collar (Front & Hero Views!)
    for k in range(12):
        ang = k * (2 * pi / 12)
        slab(base, DARK, (1.25 * cos(ang), 1.25 * sin(ang), 1.38), (.14, .12, .16),
             rot=(0, 0, ang * 180 / pi + 90.0), chamfer=.02, level=1)
    base.rod(BONE, (0.0, 0.0, 1.46), (0.0, 0.0, 1.56), 1.12, 18, 1.06)


# ---------------------------------------------------------------------------
# 2. 360-Degree Rotating Pedestal Yoke (GroundYaw — Zero Keyframes!)
# ---------------------------------------------------------------------------

def build_pedestal_yaw(m, base):
    """Build 360° rotating neck pedestal & twin rear power conduits on GroundYaw."""
    yaw = m.part('GroundYaw', base, (0.0, 0.0, 1.54))

    # Octagonal rotating base deck sitting flush on top of bearing ring (z = 1.54..1.76)
    slab(yaw, DARK, (0.0, .02, 1.64), (1.68, 1.66, .20), chamfer=.34)
    # Front sloped dark armored glacis plate + twin glowing cyan trim accents (-Y face)
    slab(yaw, STEEL, (0.0, -.64, 1.78), (.92, .48, .28), rot=(32, 0, 0), chamfer=.05, level=1)
    yaw.box(DARK, (0.0, -.78, 1.66), (.72, .16, .18), .03, level=1)

    # Twin Faceted White Armored Side Pedestal Cheeks flanking Central Hydraulic Spine (Front/Side!)
    for s in (-1, 1):
        slab(yaw, BONE, (s * .58, .08, 1.88), (.34, 1.12, .52), chamfer=.08, taper=(.86, .84))
        slab(yaw, TEAM, (s * .68, .16, 1.84), (.16, .66, .28), chamfer=.04, level=1)
        # Sloped front cheek armor wedges framing neck joint
        slab(yaw, BONE, (s * .56, -.34, 1.94), (.26, .54, .44), rot=(26, 0, 0), chamfer=.05, level=1)

    # Heavy Central Dark-Steel Elevation Spine Column rising cleanly to Pitch Trunnion (z=2.46)
    yaw.box(DARK, (0.0, .04, 2.08), (.68, .82, .76), .08)
    yaw.box(STEEL, (0.0, -.34, 2.06), (.48, .18, .58), .04, level=1)
    # Circular horizontal elevation trunnion hub at z = 2.46m
    yaw.rod(DARK, (-.56, .04, 2.46), (.56, .04, 2.46), .26, 14, .26)
    yaw.rod(STEEL, (-.60, .04, 2.46), (.60, .04, 2.46), .16, 12, .16, level=1)

    # Twin Curved Rear Power Conduits connecting upper neck down into rotating deck (Side & Iso!)
    for s in (-1, 1):
        yaw.rod(DARK, (s * .28, .44, 2.26), (s * .30, .64, 2.04), .068, 8, .062, level=1)
        yaw.rod(STEEL, (s * .30, .64, 2.04), (s * .28, .54, 1.72), .062, 8, .062, level=1)

    return yaw


# ---------------------------------------------------------------------------
# 3. Pitching Armored Turret Head & Twin Simultaneous Plasma Rail-Cannons
# ---------------------------------------------------------------------------

def build_twin_plasma_turret(m, yaw):
    """Build GroundPitch -> TurretKick -> Armored Head + 2 Simultaneous Dual-Rail Plasma Cannons."""
    trunnion = (0.0, .04, 2.46)

    # GroundPitch carries ZERO animation keyframes -> Godot 4 pitches elevation smoothly!
    pitch = m.part('GroundPitch', yaw, trunnion)

    # Dedicated TurretKick node handles subtle weighty whole-head recoil (+0.07m) on fire_ground!
    head = m.part('TurretKick', pitch, trunnion)
    head.motion('fire_ground', 'y', [(0.00, 0.0), (.10, .07), (.24, .055), (.68, .01), (1.00, 0.0)])

    # --- A. Central Armored Turret Head Block (Front / Side / Back / Iso Views!) ---
    slab(head, DARK, (0.0, .14, 2.48), (.76, 1.24, .78), chamfer=.12)
    slab(head, BONE, (0.0, .12, 2.52), (.70, 1.28, .82), chamfer=.14, taper=(.88, .92))
    # Front forehead royal-blue crest & dark 4-slit cooling louver (Hero & Front Views!)
    slab(head, TEAM, (0.0, -.36, 2.86), (.52, .38, .12), rot=(22, 0, 0), chamfer=.03, level=1)
    head.box(DARK, (0.0, -.38, 2.74), (.38, .14, .22), .025, level=1)
    for k in range(4):
        head.box(STEEL, (0.0, -.455, 2.66 + k * .048), (.26, .025, .020), level=0)
    # Front vertical armor seam & lower chin armor shield
    head.box(BONE, (0.0, -.48, 2.42), (.54, .18, .44), .05)
    head.box(DARK, (0.0, -.57, 2.26), (.40, .08, .16), .02, level=1)

    # Top Rear Raised Comms Block & Twin Vertical Whip Antennas (Side & Hero Views!)
    head.box(BONE, (0.0, .54, 2.94), (.46, .54, .18), .05, level=1)
    head.box(DARK, (0.0, .56, 3.04), (.32, .34, .08), .02, level=1)
    build_antenna(m, head, (-.07, .60, 3.06), height=.58, label='0', beacon=False, sway_deg=4.5)
    build_antenna(m, head, (.08, .50, 3.06), height=.32, label='1', beacon=False, sway_deg=3.0)

    # Rear Central Hexagonal Glowing Cyan Reactor Core Vent (Back View & Detail Breakdown!)
    head.box(TEAM, (0.0, .74, 2.76), (.50, .18, .24), .04, level=1)
    slab(head, DARK, (0.0, .78, 2.46), (.46, .18, .46), chamfer=.12)
    slab(head, INK, (0.0, .86, 2.46), (.34, .06, .34), chamfer=.09)
    for k in range(4):
        head.box(LAMP, (0.0, .885, 2.36 + k * .065), (.22, .03, .032), level=0)

    # --- B. Twin Flanking Optical Sensor Pods, Side Cheek Armor & Rear Cooling Thrusters ---
    for s, label in ((-1, 'L'), (1, 'R')):
        # 1. Upper Shoulder Optical Targeting Sensor Pod (x = ±0.52, y = +0.06, z = 2.94; Hero & Front!)
        ox, oy, oz = s * .52, .06, 2.94
        head.box(BONE, (ox, oy + .04, oz), (.34, .82, .28), .06)
        head.box(TEAM, (ox, oy - .08, oz + .02), (.36, .46, .26), .05, level=1)
        head.box(DARK, (ox, oy + .42, oz), (.30, .24, .24), .03, level=1)
        for k in range(3):
            head.box(STEEL, (ox, oy + .34 + k * .065, oz + .125), (.22, .03, .02), level=0)
        # Front Circular Glowing Cyan Targeting Optic Lens facing -Y!
        head.rod(DARK, (ox, oy - .34, oz), (ox, oy - .42, oz), .115, 12, .105)
        head.rod(LAMP, (ox, oy - .39, oz), (ox, oy - .435, oz), .076, 10, .068)
        head.rod(ACCENT, (ox, oy - .41, oz), (ox, oy - .445, oz), .088, 10, .060, level=0)

        # 2. Heavy Faceted Outer Side Cheek Armor Pods (x = ±1.02, y = +0.20, z = 2.46; Side & Hero!)
        cx, cy, cz = s * 1.02, .20, 2.46
        slab(head, BONE, (cx, cy, cz), (.44, 1.38, .88), chamfer=.16, taper=(.88, .88))
        # Iconic Royal-Blue Beveled Outer Shield & Recessed White Side Plate (Hero & Side Views!)
        slab(head, TEAM, (cx + s * .14, cy + .04, cz), (.24, 1.04, .66), chamfer=.12)
        slab(head, BONE, (cx + s * .23, cy + .04, cz + .02), (.10, .68, .44), chamfer=.06, level=1)
        # Lower dark rear side vent block with 3 vertical intake slits (Side & Hero Views!)
        head.box(DARK, (cx + s * .04, cy + .42, cz - .28), (.36, .52, .32), .05, level=1)
        for k in range(3):
            head.box(INK, (cx + s * .22, cy + .28 + k * .11, cz - .28), (.03, .045, .16), level=0)
        # Upper-rear cobalt collar & back-facing vertical radiator grille (Back View!)
        head.box(TEAM, (cx - s * .08, cy + .56, cz + .36), (.34, .34, .22), .04, level=1)
        head.box(DARK, (s * .54, .76, 2.66), (.32, .16, .42), .03, level=1)
        for k in range(5):
            head.box(STEEL, (s * .54, .845, 2.52 + k * .068), (.20, .025, .028), level=0)

        # 3. Rear Angled Circular Thermal Exhaust Vents with Glowing Cyan Cores (Back & Detail Views!)
        ex, ey, ez = s * .54, .86, 2.16
        head.rod(DARK, (ex, ey - .20, ez + .10), (ex, ey + .14, ez - .08), .19, 12, .16)
        head.rod(STEEL, (ex, ey - .04, ez + .02), (ex, ey + .12, ez - .07), .18, 12, .16, level=1)
        head.rod(INK, (ex, ey + .08, ez - .05), (ex, ey + .16, ez - .09), .13, 10, .12)
        head.rod(LAMP, (ex, ey + .10, ez - .06), (ex, ey + .17, ez - .095), .10, 10, .09)

    # --- C. Twin Simultaneous Dual-Rail Heavy Plasma Cannons (CannonSlideL & CannonSlideR!) ---
    # Exact identical recoil curve for BOTH barrels -> fires BOTH plasma barrels simultaneously!
    dual_recoil = [(0.00, 0.0), (.09, .26), (.22, .22), (.66, .03), (1.00, 0.0)]
    dual_flash = [(0.00, 0.0), (.04, -1.36), (.22, -1.48), (.42, -1.32), (.56, 0.0), (1.00, 0.0)]

    for s, label in ((-1, 'L'), (1, 'R')):
        bx, by, bz = s * .54, -.46, 2.46

        # Stationary Armored Dark Breech Shroud Sleeve connecting Turret Head to Sliding Cannon
        head.box(DARK, (bx, by - .12, bz), (.42, .68, .50), .06)
        head.box(STEEL, (bx, by - .14, bz + .22), (.30, .54, .10), .02, level=1)

        # Recoiling Twin-Rail Plasma Cannon Assembly (moves back +0.26m along +Y on fire_ground!)
        slide = m.part('CannonSlide' + label, head, (bx, by, bz))

        # 1. Rear Dark Recoil Block + Ribbed Royal-Blue Electromagnetic Coil Collar (y = -0.78..-1.48)
        slide.box(DARK, (bx, by - .38, bz), (.34, .42, .42), .05)
        # Inner glowing cyan plasma accelerator core pulsing through the 4 blue coil ribs!
        slide.rod(LAMP, (bx, by - .52, bz), (bx, by - 1.04, bz), .155, 12, .155)
        slide.rod(ACCENT, (bx, by - .50, bz), (bx, by - 1.06, bz), .172, 12, .172, level=0)
        # 4 Ribbed Cobalt-Blue Coil Rings wrapping the glowing plasma core (Hero & Side Views!)
        for k in range(4):
            ry_c = by - .60 - k * .115
            slide.box(TEAM, (bx, ry_c, bz), (.39, .062, .45), .035)
        slide.box(TEAM, (bx, by - 1.04, bz), (.37, .14, .42), .04)

        # 2. Stacked Upper & Lower Octagonal Ceramic-White Plasma Rail Barrels (y = -1.04..-2.50!)
        for su in (-1, 1):
            rz = bz + su * .142
            # Thick beveled ceramic-white upper/lower rail shroud (Hero & Front Views!)
            slide.rod(BONE, (bx, by - 1.02, rz), (bx, by - 2.46, rz), .118, 6, .112)
            # 3 dark horizontal cooling slots etched near the front barrel tip (Hero & Side Views!)
            for k in range(3):
                slide.box(DARK, (bx, by - 2.12 - k * .09, rz), (.225, .036, .065), level=0)
            # Recessed dark muzzle bore inside each rail tip (Front & Hero Views!)
            slide.rod(DARK, (bx, by - 2.40, rz), (bx, by - 2.52, rz), .098, 6, .092, level=1)
            slide.rod(INK, (bx, by - 2.48, rz), (bx, by - 2.54, rz), .062, 6, .058)
            slide.rod(LAMP, (bx, by - 2.47, rz), (bx, by - 2.51, rz), .038, 6, .034, level=0)

        # 3. Exposed Blazing Cyan Segmented Plasma Accelerator Core sandwiched between Rails!
        slide.box(DARK, (bx, by - 1.72, bz), (.12, 1.32, .12), .02, level=1)
        slide.box(LAMP, (bx, by - 1.74, bz), (.145, 1.24, .062))
        slide.box(ACCENT, (bx, by - 1.74, bz), (.175, 1.28, .105), level=0)
        # 6 glowing transverse plasma energy coils pulsing along the open rail gap (Hero & Side!)
        for k in range(6):
            slide.box(LAMP, (bx, by - 1.22 - k * .19, bz), (.195, .055, .095), level=1)
        # Rear & mid steel spacer bridges locking upper and lower rails together
        slide.box(DARK, (bx, by - 2.42, bz), (.14, .12, .16), .015, level=1)

        # Exact Simultaneous Muzzle & VFX Nodes right at each barrel exit (y = -3.04m)!
        m.part('GroundMuzzle' + label, slide, (bx, by - 2.58, bz))
        m.part('PlasmaFlashPoint' + label, slide, (bx, by - 2.60, bz))

        # Hidden-at-rest Translucent Cyan Plasma Muzzle Blast Burst (tucked inside barrel core at y=-1.70)
        fl = m.part('PlasmaFlash' + label, slide, (bx, by - 1.24, bz))
        fl.rod(LAMP, (bx, by - 1.18, bz), (bx, by - 1.56, bz), .095, 10, .022)
        fl.rod(ACCENT, (bx, by - 1.14, bz), (bx, by - 1.78, bz), .128, 12, .016)
        orb(fl, ACCENT, (bx, by - 1.24, bz), .115, 10, level=1)

        # Simultaneous Dual-Barrel Recoil & Simultaneous Dual-Muzzle Flash on 'fire_ground'!
        slide.motion('fire_ground', 'y', dual_recoil)
        fl.motion('fire_ground', 'y', dual_flash)

    # Center fallback muzzle between the two plasma cannons
    m.part('GroundMuzzle', head, (0.0, -3.04, 2.46))


# ---------------------------------------------------------------------------
# Main Ground Artillery Turret Assembly
# ---------------------------------------------------------------------------

def build_ground_artillery(lod):
    m = Model('GroundArtillery', 45, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_octagonal_clamp_base(base)
    yaw = build_pedestal_yaw(m, base)
    build_twin_plasma_turret(m, yaw)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='ground_artillery',
        build_fn=build_ground_artillery,
        theme=ARTY_THEME,
        accent_cfg=PLASMA_GLOW,
        ref_image=REF_IMAGE,
        light_scale=2.5,
        cam_views=[('hero', (.64, -1, .48)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
    )