"""Standalone factory unit: Subterranean Drill Burrower (UNIT_BURROWER_01).
Strictly aligned to 'Subterranean Drill Burrower (Drill Burrower) Robot Đào Bới Khoan Ngầm.png'.
Close-range heavy melee shredder & autonomous mobile mineral harvester (no Extractor required).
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

# Heavy Industrial Burrower palette: ceramic white, slate-blue armor, dark steel & cyan plasma
BURROWER_THEME = {
    'ink': (.012, .018, .028),
    'dark': (.046, .068, .105),
    'steel': (.19, .24, .31),
    'silver': (.48, .55, .63),
    'bone': (.84, .88, .92),
    'team': (.06, .28, .78),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: translucent radiant cyan plasma for spiral drill rings & coolant glow
DRILL_PLASMA = {
    'name': 'BS_DrillPlasma',
    'color': (.16, .96, 1.0),
    'metal': .08,
    'rough': .10,
    'alpha': .62,
    'emission': 3.3,
}
REF_IMAGE = 'Subterranean Drill Burrower (Drill Burrower) Robot Đào Bới  Khoan Ngầm.png'

# Dedicated looping clip for autonomous mineral harvesting on ore veins
EXTRA_CLIPS = {
    'mine_loop': (236, 36),
}


# ---------------------------------------------------------------------------
# Segmented Armored Track Assembly (Side & Front Views)
# ---------------------------------------------------------------------------

def build_burrower_track(m, chassis, side, slabel):
    """Build heavy segmented tracks with polygonal outer armor shield & 6 spinning wheels."""
    s = side
    cx = s * .72
    tw = .34  # Outer track edge stays at |x| = 0.89m -> clears ClawArms at |x| >= 1.02m!

    # 1. Lower flat ground run & upper return run (bottom flush at z = 0.000)
    chassis.box(DARK, (cx, .04, .028), (tw, 1.46, .056), .012)
    chassis.box(DARK, (cx, .04, .650), (tw, 1.72, .058), .012)
    chassis.box(STEEL, (cx - s * .13, .04, .34), (.09, 1.76, .36), .04, level=1)

    # Sloped front & rear tread ramps
    e_x = Vector((1.0, 0.0, 0.0))
    for y_bot, y_end, y_top, dir_y in ((-.68, -1.04, -.82, -1), (.76, 1.12, .90, 1)):
        p_bot = Vector((cx, y_bot, .035))
        p_end = Vector((cx, y_end, .330))
        p_top = Vector((cx, y_top, .650))
        for a, b, thick in ((p_bot, p_end, .056), (p_end, p_top, .058)):
            seg = b - a
            seg_len = seg.length
            e3 = seg.normalized()
            e2 = e3.cross(e_x).normalized()
            oriented_prism(chassis, DARK, (a + b) * .5, e_x, e2, e3,
                           [(-seg_len * .52, tw, thick), (seg_len * .52, tw, thick)],
                           chamfer_ratio=.08)
        if chassis.lod == 0:
            for k in range(3):
                q = p_bot.lerp(p_end, (k + .5) / 3)
                chassis.box(INK, (cx, q.y + dir_y * .020, q.z - .020), (tw + .012, .052, .024), level=0)

    if chassis.lod == 0:
        for k in range(9):
            chassis.box(INK, (cx, -.76 + k * .20, .684), (tw + .010, .058, .020), level=0)

    # Iconic Polygonal White-and-Steel Outer Track Suspension Shield Plate (Side & Iso Views!)
    chassis.box(BONE, (cx + s * .145, .04, .48), (.10, .86, .34), .06, level=1)
    chassis.box(SILVER, (cx + s * .165, .04, .34), (.09, .54, .24), .05, level=1)
    chassis.box(DARK, (cx + s * .185, .04, .50), (.04, .22, .16), .02, level=0)

    # 4 Lower Road Wheels + Front Idler + Rear Drive Sprocket (all roll +360 deg in move_loop)
    for idx in range(4):
        yw = -.56 + idx * .40
        build_wheel(m, chassis, (cx, yw, .22), s, slabel + str(idx),
                    radius=.185, width=.30, tracked=True)
    build_wheel(m, chassis, (cx, -.84, .42), s, slabel + '4',
                radius=.175, width=.30, tracked=True)
    build_wheel(m, chassis, (cx, .92, .42), s, slabel + '5',
                radius=.175, width=.30, tracked=True)


# ---------------------------------------------------------------------------
# Rotating Conical Plasma Drill Head (DrillSlide [y] -> DrillHead [ry])
# ---------------------------------------------------------------------------

def build_plasma_drill(m, chassis):
    """Giant spinning conical plasma auger drill with 3D helical blades & luminous cyan rings."""
    base_y = -1.04
    cz = .68

    # Stationary heavy circular armored drill collar housing mounted on front hull
    chassis.rod(DARK, (0.0, -.78, cz), (0.0, -1.10, cz), .48, 16, .46)
    chassis.rod(TEAM, (0.0, -.92, cz), (0.0, -1.12, cz), .49, 16, .45, level=1)
    chassis.rod(STEEL, (0.0, -1.06, cz), (0.0, -1.16, cz), .43, 16, .41)

    # 1. DrillSlide: handles forward thrust/jackhammer motion along local Y (1 axis!)
    slide = m.part('DrillSlide', chassis, (0.0, base_y, cz))
    slide.rod(DARK, (0.0, -1.02, cz), (0.0, -1.24, cz), .38, 14, .36)

    # 2. DrillHead: handles continuous high-speed rotation around local Y (1 axis!)
    drill = m.part('DrillHead', slide, (0.0, -1.18, cz))

    # Main heavy conical metallic drill auger body (y = -1.18 to -2.14, r = 0.39 -> 0.035)
    drill.rod(STEEL, (0.0, -1.18, cz), (0.0, -1.46, cz), .39, 16, .31)
    drill.rod(DARK, (0.0, -1.46, cz), (0.0, -1.78, cz), .30, 16, .20)
    drill.rod(STEEL, (0.0, -1.78, cz), (0.0, -2.04, cz), .195, 14, .095)
    # Razor-sharp hardened plasma boring tip cone
    drill.rod(SILVER, (0.0, -2.02, cz), (0.0, -2.20, cz), .102, 12, .022)
    drill.rod(LAMP, (0.0, -2.06, cz), (0.0, -2.12, cz), .092, 10, .072, level=0)

    # 4 Prominent Luminous Cyan Plasma Cutting Flanges wrapping the cone (Front & Iso Views!)
    ring_specs = [
        (-1.24, .425, .415),
        (-1.46, .345, .332),
        (-1.68, .265, .252),
        (-1.90, .185, .172),
    ]
    for ry, r_out, r_in in ring_specs:
        drill.rod(ACCENT, (0.0, ry + .035, cz), (0.0, ry - .035, cz), r_out, 16, r_in)
        drill.rod(LAMP, (0.0, ry + .018, cz), (0.0, ry - .018, cz), r_out + .012, 14, r_in + .010, level=1)

    # 3 True 3D Helical Spiral Auger Blades twisting along the cone so spinning reads vividly!
    if drill.lod <= 1:
        steps = 8 if drill.lod == 0 else 5
        for strand in range(3):
            a_start = strand * (2 * pi / 3)
            pts = []
            for k in range(steps + 1):
                f = k / steps
                y_p = -1.20 - f * .86
                r_p = .415 * (1.0 - .78 * f) + .02
                ang = a_start + f * 3.2
                pts.append((r_p * cos(ang), y_p, cz + r_p * sin(ang)))
            for k in range(steps):
                a, b = pts[k], pts[k + 1]
                rad = .034 * (1.0 - .55 * (k / steps))
                drill.rod(LAMP if k % 2 == 0 else ACCENT, a, b, rad, 5, rad * .88, level=1)
                drill.rod(DARK, (a[0] * .90, a[1] + .02, cz + (a[2] - cz) * .90),
                          (b[0] * .90, b[1] + .02, cz + (b[2] - cz) * .90),
                          rad * .85, 5, rad * .75, level=0)

    # Impact & Ore Harvesting reference markers at the drill tip
    m.part('MeleeTip', slide, (0.0, -2.26, cz))
    m.part('GroundMuzzle', slide, (0.0, -2.26, cz))
    m.part('OreIntake', slide, (0.0, -1.90, .42))

    # --- DrillSlide Animations (translation Y only) ---
    # Melee grind lunge in fire_ground
    slide.motion('fire_ground', 'y', [(0, 0), (.14, .05), (.38, -.22), (.74, -.16), (1, 0)])
    # Extend into ore vein on deploy, retract on fold, jackhammer-bore during mine_loop!
    slide.motion('deploy', 'y', [(0, 0), (.24, -.04), (.62, -.16), (1, -.16)])
    slide.motion('fold', 'y', [(0, -.16), (.38, -.16), (.78, -.02), (1, 0)])
    slide.motion('mine_loop', 'y', [(0, -.16), (.25, -.22), (.50, -.16), (.75, -.21), (1, -.16)])

    # --- DrillHead Animations (rotation Y only: continuous spinning!) ---
    for clip, turns, n_steps in (
        ('idle_loop', 1, 24),
        ('move_loop', 2, 24),
        ('fire_ground', 3, 24),
        ('deploy', 2, 24),
        ('fold', 1, 16),
        ('mine_loop', 4, 24),
    ):
        drill.motion(clip, 'ry', [(k / n_steps, 360.0 * turns * k / n_steps) for k in range(n_steps + 1)])

    return slide, drill


# ---------------------------------------------------------------------------
# Twin Hydraulic Excavating Claw Arms (Left & Right Front)
# ---------------------------------------------------------------------------

def build_excavating_claw(m, chassis, side, slabel, phase):
    """Articulated heavy hydraulic excavator arm with opposing curved digging pincers."""
    s = side  # -1 = Left (-X), +1 = Right (+X)
    pivot = (s * .98, -.24, .88)

    # Heavy circular shoulder turret drum mounting arm cleanly above track top (z_track <= 0.70)
    chassis.rod(DARK, (s * .58, -.24, .88), (s * .94, -.24, .88), .19, 12, .17)
    chassis.rod(TEAM, (s * .76, -.24, .88), (s * .96, -.24, .88), .175, 12, .16, level=1)
    chassis.rod(STEEL, (s * .94, -.24, .88), (s * 1.02, -.24, .88), .12, 10, .11, level=1)

    arm = m.part('ClawArm' + slabel, chassis, pivot)

    # 1. Upper Hydraulic Boom extending outward-forward from shoulder drum to elbow
    p_sh = Vector(pivot)
    p_el = Vector((s * 1.08, -.82, .78))
    p_wr = Vector((s * 1.04, -1.44, .56))

    # Shoulder clevis yoke
    arm.box(BONE, (s * 1.03, -.26, .88), (.18, .26, .24), .04)
    # Upper armored white-and-blue boom + top hydraulic cylinder
    e1, e2, e3 = ortho_basis(p_el - p_sh, Vector((0, 0, 1)))
    u_len = (p_el - p_sh).length
    u_mid = (p_sh + p_el) * .5
    oriented_prism(arm, DARK, u_mid, e1, e2, e3,
                   [(-u_len * .50, .17, .19), (u_len * .50, .16, .18)], chamfer_ratio=.18)
    oriented_prism(arm, BONE, u_mid + e2 * .05, e1, e2, e3,
                   [(-u_len * .42, .20, .13), (u_len * .42, .18, .12)], chamfer_ratio=.16)
    arm.rod(SILVER, (s * 1.04, -.28, 1.02), (s * 1.09, -.74, .92), .036, 8, .034, level=1)

    # Circular heavy elbow joint drum
    arm.rod(DARK, (p_el.x - .11, p_el.y, p_el.z), (p_el.x + .11, p_el.y, p_el.z), .13, 10, .13)
    arm.rod(STEEL, (p_el.x - .125, p_el.y, p_el.z), (p_el.x + .125, p_el.y, p_el.z), .085, 8, .085, level=1)

    # 2. Forearm Excavator Boom (blue inner core + ceramic-white side armor plates)
    fe1, fe2, fe3 = ortho_basis(p_wr - p_el, Vector((0, 0, 1)))
    f_len = (p_wr - p_el).length
    f_mid = (p_el + p_wr) * .5
    oriented_prism(arm, TEAM, f_mid, fe1, fe2, fe3,
                   [(-f_len * .48, .19, .21), (f_len * .48, .17, .18)], chamfer_ratio=.18)
    oriented_prism(arm, BONE, f_mid + fe1 * (s * .045), fe1, fe2, fe3,
                   [(-f_len * .42, .13, .19), (f_len * .42, .11, .16)], chamfer_ratio=.16, level=1)
    # Glowing cyan energy pressure line on forearm (Iso View detail)
    oriented_prism(arm, LAMP, f_mid + fe2 * .10, fe1, fe2, fe3,
                   [(-f_len * .30, .042, .024), (f_len * .30, .036, .022)], chamfer_ratio=0.0, level=0)

    # Wrist gimbal block
    arm.rod(DARK, (p_wr.x - .10, p_wr.y, p_wr.z), (p_wr.x + .10, p_wr.y, p_wr.z), .11, 10, .11)
    arm.box(STEEL, (p_wr.x, p_wr.y - .06, p_wr.z), (.22, .18, .18), .03)

    # 3. Heavy Twin-Jaw Curved Hydraulic Excavating Claws (Iso, Front & Side Views!)
    # Upper wide bifurcated digging scoop (2 parallel curved prongs)
    for dx in (-.068, .068):
        p_u1 = Vector((p_wr.x + dx, p_wr.y - .12, p_wr.z + .09))
        p_u2 = Vector((p_wr.x + dx, p_wr.y - .32, p_wr.z + .06))
        p_u3 = Vector((p_wr.x + dx, p_wr.y - .44, p_wr.z - .11))
        arm.rod(BONE, tuple(p_u1), tuple(p_u2), .048, 6, .042)
        arm.rod(SILVER, tuple(p_u2), tuple(p_u3), .044, 6, .018)

    # Lower heavy curved opposing scoop jaw (forms open mechanical crab-excavator pincer!)
    p_l1 = Vector((p_wr.x, p_wr.y - .10, p_wr.z - .09))
    p_l2 = Vector((p_wr.x, p_wr.y - .28, p_wr.z - .22))
    p_l3 = Vector((p_wr.x, p_wr.y - .42, p_wr.z - .16))
    arm.rod(DARK, tuple(p_l1), tuple(p_l2), .062, 6, .052)
    arm.rod(SILVER, tuple(p_l2), tuple(p_l3), .054, 6, .024)

    # --- ClawArm Animations (rotation X only: -rx lifts UP, +rx digs DOWN!) ---
    waves(arm, 'idle_loop', 'rx', 2.4, phase=phase)
    # Tucked upward-clear during travel
    arm.motion('move_loop', 'rx', [(0, -10), (.5, -13), (1, -10)])
    # Aggressive alternating close-range melee slash/crush during fire_ground!
    if phase == 0.0:
        arm.motion('fire_ground', 'rx', [(0, 0), (.18, -26), (.42, 8), (.74, -4), (1, 0)])
    else:
        arm.motion('fire_ground', 'rx', [(0, 0), (.24, -10), (.46, -26), (.72, 8), (1, 0)])
    # Lower into ore vein on deploy, raise on fold, rhythmic alternating ore-scooping in mine_loop!
    arm.motion('deploy', 'rx', [(0, 0), (.28, 3), (.66, 9), (1, 9)])
    arm.motion('fold', 'rx', [(0, 9), (.34, 9), (.74, 1), (1, 0)])
    if phase == 0.0:
        arm.motion('mine_loop', 'rx', [(0, 9), (.25, -5), (.50, 10), (.75, 2), (1, 9)])
    else:
        arm.motion('mine_loop', 'rx', [(0, 2), (.25, 10), (.50, -5), (.75, 9), (1, 2)])
    return arm


# ---------------------------------------------------------------------------
# Rear Mechanical Anchor Claws (Iso, Side & Top Views)
# ---------------------------------------------------------------------------

def build_rear_anchor(m, chassis, side, slabel):
    """Heavy articulated rear digging stabilizer claw that drives into earth while mining."""
    s = side
    pivot = (s * .62, 1.06, .70)
    anc = m.part('Anchor' + slabel, chassis, pivot)

    # Pivot shoulder hub
    anc.rod(DARK, (s * .54, 1.06, .70), (s * .70, 1.06, .70), .11, 10, .10)
    # Upper angled mechanical leg strut
    p0 = Vector(pivot)
    p1 = Vector((s * .74, 1.44, .64))
    p2 = Vector((s * .76, 1.62, .22))
    anc.rod(STEEL, tuple(p0), tuple(p1), .078, 8, .068)
    anc.rod(BONE, (s * .69, 1.18, .70), (s * .74, 1.38, .66), .062, 6, .054, level=1)
    # Knee joint & curved sharp rear anchor spade tooth
    anc.rod(DARK, (p1.x - .08, p1.y, p1.z), (p1.x + .08, p1.y, p1.z), .088, 8, .088, level=1)
    anc.rod(DARK, tuple(p1), tuple(p2), .074, 6, .026)
    anc.rod(SILVER, (p1.x, p1.y + .06, p1.z - .08), (p2.x, p2.y + .02, p2.z), .046, 6, .016, level=1)

    # Right-hand rule around +X for rear points (+Y): +rx lifts UP, -rx digs DOWN into ground!
    anc.motion('move_loop', 'rx', [(0, 18), (.5, 20), (1, 18)])
    anc.motion('deploy', 'rx', [(0, 0), (.24, -6), (.56, -22), (1, -22)])
    anc.motion('fold', 'rx', [(0, -22), (.40, -22), (.78, -2), (1, 0)])
    anc.motion('mine_loop', 'rx', [(0, -22), (1, -22)])
    return anc


# ---------------------------------------------------------------------------
# Main Subterranean Drill Burrower Assembly
# ---------------------------------------------------------------------------

def build_drill_burrower(lod):
    m = Model('DrillBurrower', 1, lod)

    # 1. Suspended Heavy Armored Hull Chassis
    chassis = m.part('Chassis', m.root, (0.0, 0.0, .64))

    # Lower armored underbelly & forward sloped chin skid plate (Front & Side Views)
    chassis.box(DARK, (0.0, .06, .52), (1.06, 2.02, .38), .08)
    chassis.box(TEAM, (0.0, -.68, .38), (1.02, .64, .22), .06)

    # Front Sculpted Hexagonal Armored Dorsal Hood over Drill Motor (Iso, Front & Top Views)
    slab(chassis, BONE, (0.0, -.42, 1.06), (1.16, 1.08, .44), rot=(12, 0, 0),
         chamfer=.18, taper=(.78, .88))
    slab(chassis, BONE, (0.0, -.44, 1.32), (.78, .88, .14), rot=(8, 0, 0),
         chamfer=.12, level=1)
    chassis.box(TEAM, (0.0, -.42, 1.38), (.46, .54, .06), .04, level=1)

    # Twin Forward Glowing Cyan Sensor / Worklight Pods atop Front Hood Bevels (Front & Iso Views!)
    for s in (-1, 1):
        chassis.box(DARK, (s * .38, -.76, 1.24), (.18, .26, .16), .035, level=1)
        chassis.box(TEAM, (s * .38, -.78, 1.26), (.16, .20, .12), .03, level=1)
        chassis.box(LAMP, (s * .38, -.895, 1.24), (.105, .035, .085), level=0)

    # Mid-Hull Dark Reactor Recess & Twin Curved Glowing Cyan Plasma Coolant Pipes (Iso & Side Views!)
    chassis.box(DARK, (0.0, .26, .96), (1.04, .44, .54), .06)
    chassis.box(TEAM, (0.0, .26, 1.22), (.92, .38, .16), .04, level=1)
    for s in (-1, 1):
        # Twin glowing cyan energy conduits arching along each flank between drill & rear power pack!
        for dz_p in (0.0, .10):
            ctrl = [
                Vector((s * .56, -.02, .80 + dz_p)),
                Vector((s * .68, .12, .76 + dz_p)),
                Vector((s * .68, .28, .92 + dz_p)),
                Vector((s * .56, .44, .98 + dz_p)),
            ]
            steps = 5 if m.lod == 0 else 3
            pts = [catmull_point(ctrl, k / steps) for k in range(steps + 1)]
            for a, b in zip(pts, pts[1:]):
                chassis.rod(LAMP if dz_p == 0.0 else ACCENT, tuple(a), tuple(b),
                            .032, 6, .032, level=1 if dz_p == 0.0 else 0)

    # Rear Armored Power Pack & Ore Hopper Module (Iso, Side & Top Views)
    chassis.box(BONE, (0.0, .74, .98), (1.16, .74, .58), .10, bevel=.03)
    chassis.box(TEAM, (0.0, 1.12, .92), (.98, .28, .54), .08)
    chassis.box(DARK, (0.0, 1.24, .88), (.68, .10, .38), .04, level=1)
    for k in range(3):
        chassis.box(STEEL, (0.0, 1.295, .78 + k * .085), (.54, .03, .038), level=0)
    # Top rear hatch detail
    chassis.box(TEAM, (0.0, .72, 1.29), (.64, .50, .06), .04, level=1)
    chassis.box(LAMP, (0.0, .96, 1.26), (.22, .06, .04), level=0)

    # Twin Angled Soil Exhaust Scoops rising atop Rear Hull (Iso, Side & Top Views!)
    for s in (-1, 1):
        sx = s * .42
        # Main upward-rearward angled white-and-steel soil ejection chute
        slab(chassis, BONE, (sx, .68, 1.44), (.26, .42, .42), rot=(-28, 0, 0), chamfer=.04)
        slab(chassis, DARK, (sx, .66, 1.48), (.19, .32, .36), rot=(-28, 0, 0), chamfer=.02, level=1)
        # Internal metallic scoop ribs
        for k in range(3):
            slab(chassis, STEEL, (sx, .58 + k * .08, 1.42 + k * .05), (.16, .032, .22),
                 rot=(-28, 0, 0), level=0)
        # Outer blue accent collar on rear module wall
        chassis.box(TEAM, (s * .59, .74, .96), (.08, .52, .28), .02, level=1)

    # 2. Segmented Tracks & 12 Rolling Wheels (Left & Right)
    build_burrower_track(m, chassis, -1, 'L')
    build_burrower_track(m, chassis, 1, 'R')

    # 3. Rotating Conical Plasma Drill Head (DrillSlide -> DrillHead)
    build_plasma_drill(m, chassis)

    # 4. Twin Hydraulic Excavating Claw Arms (Front Left & Right)
    build_excavating_claw(m, chassis, -1, 'L', phase=0.0)
    build_excavating_claw(m, chassis, 1, 'R', phase=.5)

    # 5. Twin Rear Mechanical Anchor Claws (Rear Left & Right)
    build_rear_anchor(m, chassis, -1, 'L')
    build_rear_anchor(m, chassis, 1, 'R')

    # 6. Chassis Motion (Engine hum, track bounce, melee lunge, mining anchor & vibration!)
    waves(chassis, 'idle_loop', 'z', .010)
    waves(chassis, 'move_loop', 'z', .022, cycles=2)
    chassis.motion('fire_ground', 'y', [(0, 0), (.16, .06), (.40, -.16), (.78, -.04), (1, 0)])
    chassis.motion('fire_ground', 'rx', [(0, 0), (.18, -2.5), (.42, 3.0), (.80, 0), (1, 0)])
    chassis.motion('deploy', 'z', [(0, 0), (.24, -.04), (.54, -.06), (1, -.06)])
    chassis.motion('fold', 'z', [(0, -.06), (.44, -.06), (.80, -.01), (1, 0)])
    # Subtle continuous heavy drilling rumble while anchored in mine_loop
    chassis.motion('mine_loop', 'z', [(k / 12, -.06 + .012 * sin(k * 2 * pi / 3)) for k in range(13)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='burrower',
        build_fn=build_drill_burrower,
        theme=BURROWER_THEME,
        accent_cfg=DRILL_PLASMA,
        ref_image=REF_IMAGE,
        cam_views=[('hero', (.64, -1, .48)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )