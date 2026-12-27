"""Standalone Strategic Building: Missile Launcher Pad (ICBM Silo & Production Pad).
Strictly aligned to 'Bệ phóng tên lửa (Missile Launcher Pad).jpg' & '3d.png'.
Features clear multi-stage launch choreography (retractable umbilical bridges, hydraulic
gantry arm, 4 hinged blast deflectors, hidden-to-roaring exhaust plume, vertical liftoff)
and dedicated missile fabrication animation ('produce_loop').
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres.
"""
from pathlib import Path
from math import cos, sin, pi, radians
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *

# Clean Strategic Silo palette: ceramic white, cobalt blue, dark gunmetal & cyan lights
PAD_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .31),
    'silver': (.48, .55, .64),
    'bone': (.84, .88, .92),
    'team': (.04, .26, .82),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: blazing translucent orange-gold rocket exhaust flame & tower hazard trim
LAUNCH_FLAME = {
    'name': 'BS_LaunchFlame',
    'color': (1.0, .44, .06),
    'metal': .05,
    'rough': .14,
    'alpha': .74,
    'emission': 4.4,
}
REF_IMAGE = 'Bệ phóng tên lửa (Missile Launcher Pad) 3d.png'

# Dedicated clips: 2.0s fabrication/loading loop + 3.0s full cinematic launch sequence
EXTRA_CLIPS = {
    'produce_loop': (236, 48),
    'launch_seq': (296, 72),
}


# ---------------------------------------------------------------------------
# Shared Strategic ICBM Mesh Builder (Reused 1:1 by projectile_icbm.py!)
# ---------------------------------------------------------------------------

def build_icbm_geometry(part, base_pt, u_fwd, u_right, u_up):
    """Build the multi-stage strategic ballistic missile along arbitrary orthonormal basis.
    - On the launch pad: u_fwd=(0,0,1), u_right=(1,0,0), u_up=(0,1,0) (standing vertical).
    - On the flying projectile: u_fwd=(0,-1,0), u_right=(1,0,0), u_up=(0,0,1) (-Y forward).
    Total length from nozzle exit to warhead apex = 5.38m.
    """
    p0 = Vector(base_pt)
    ef = Vector(u_fwd).normalized()
    er = Vector(u_right).normalized()
    eu = Vector(u_up).normalized()

    def pt(s):
        return tuple(p0 + ef * s)

    # 1. Heavy Rocket Engine Bell Nozzle (s = 0.00 to 0.42)
    part.rod(DARK, pt(0.00), pt(.30), .33, 14, .21)
    part.rod(STEEL, pt(.06), pt(.26), .31, 14, .24, level=1)
    part.rod(INK, pt(-.02), pt(.08), .25, 12, .19)
    part.rod(LAMP, pt(.03), pt(.10), .17, 10, .14, level=0)
    # Engine mounting ring & lower thrust bulkhead
    part.rod(DARK, pt(.28), pt(.44), .42, 14, .46)

    # 2. First-Stage Main Ceramic-White Booster Fuselage (s = 0.42 to 2.95)
    part.rod(BONE, pt(.42), pt(1.26), .48, 16, .48)
    part.rod(TEAM, pt(1.26), pt(1.44), .495, 16, .495)  # Lower royal-blue band
    part.rod(BONE, pt(1.44), pt(2.94), .48, 16, .48)

    # Recessed Dark Upper-Mid Interstage Sensor Ring & Glowing Cyan Status Vents (s = 2.94 to 3.82)
    part.rod(DARK, pt(2.94), pt(3.26), .465, 16, .465)
    part.rod(BONE, pt(3.26), pt(3.84), .48, 16, .48)
    # 4 vertical armored dark-steel strake pods & glowing cyan telemetry strips around interstage!
    for k in range(4):
        ang = k * pi / 2
        rad_d = er * cos(ang) + eu * sin(ang)
        tan_d = -er * sin(ang) + eu * cos(ang)
        # Side dark vertical sensor fairing on mid-upper body (Front/Side/Back Views!)
        c_pod = p0 + ef * 3.16 + rad_d * .465
        oriented_prism(part, DARK, c_pod, tan_d, rad_d, ef,
                       [(-.56, .16, .08), (-.36, .20, .11), (.38, .20, .11), (.56, .14, .06)],
                       chamfer_ratio=.16, level=1)
        # Glowing cyan twin telemetry vents on interstage armor
        c_glow = p0 + ef * 3.22 + rad_d * .52
        oriented_prism(part, LAMP, c_glow, tan_d, rad_d, ef,
                       [(-.07, .10, .026), (.07, .10, .026)], chamfer_ratio=0.0, level=0)
        # Glowing cyan status bars on white booster hull
        c_mid = p0 + ef * 2.52 + rad_d * .485
        oriented_prism(part, LAMP, c_mid, tan_d, rad_d, ef,
                       [(-.10, .12, .024), (.10, .12, .024)], chamfer_ratio=0.0, level=0)

    # 3. Tapered White Warhead Nosecone & Pointed Royal-Blue Apex Tip (s = 3.84 to 5.38)
    part.rod(BONE, pt(3.84), pt(4.62), .48, 16, .35)
    part.rod(LAMP, pt(4.60), pt(4.70), .355, 14, .335)  # Glowing cyan warhead collar ring
    part.rod(TEAM, pt(4.68), pt(5.16), .34, 14, .16)
    part.rod(TEAM, pt(5.14), pt(5.38), .165, 12, .025)
    # Lower glowing cyan nosecone accent notch
    part.rod(LAMP, pt(3.83), pt(3.88), .488, 14, .488, level=1)

    # 4. Four Large Swept-Back Stabilizer Tail Fins (Detail Breakdown top right!)
    for k in range(4):
        ang = k * pi / 2
        rad_d = er * cos(ang) + eu * sin(ang)
        tan_d = -er * sin(ang) + eu * cos(ang)

        # Swept trapezoidal fin rising from s = 0.24..1.48 and flaring outward r = 0.44..0.98
        f_root = p0 + ef * .86 + rad_d * .45
        f_tip = p0 + ef * .52 + rad_d * .98
        span_v = f_tip - f_root
        span_l = span_v.length
        e_span = span_v.normalized()
        e_chord = tan_d.cross(e_span).normalized()
        if e_chord.dot(ef) < 0:
            e_chord = -e_chord
        f_mid = (f_root + f_tip) * .5

        # Main dark armored fin core
        oriented_prism(part, DARK, f_mid, e_chord, tan_d, e_span,
                       [(-span_l * .50, 1.12, .095), (span_l * .10, .82, .078), (span_l * .50, .44, .048)],
                       chamfer_ratio=.16)
        # Royal-blue leading edge & outer fin bevel armor
        oriented_prism(part, TEAM, f_mid + e_chord * .22, e_chord, tan_d, e_span,
                       [(-span_l * .46, .34, .112), (span_l * .46, .20, .062)],
                       chamfer_ratio=.14, level=1)
        # Ceramic-white mid fin rib
        oriented_prism(part, BONE, f_mid - e_chord * .10, e_chord, tan_d, e_span,
                       [(-span_l * .38, .30, .106), (span_l * .36, .16, .058)],
                       chamfer_ratio=.12, level=1)
        # Glowing cyan fin root vent
        oriented_prism(part, LAMP, p0 + ef * .52 + rad_d * .52, ef, tan_d, rad_d,
                       [(-.04, .18, .12), (.04, .16, .12)], chamfer_ratio=0.0, level=0)


def build_exhaust_plume_geometry(part, nozzle_pt, u_trail):
    """Build multi-layered blazing orange-gold + white-cyan plasma exhaust plume trailing along u_trail."""
    p0 = Vector(nozzle_pt)
    ut = Vector(u_trail).normalized()

    def pt(s):
        return tuple(p0 + ut * s)

    # Inner superheated bright plasma core
    part.rod(LAMP, pt(.02), pt(.56), .16, 10, .04)
    # Main blazing translucent orange-gold rocket exhaust cone (BS_LaunchFlame)
    part.rod(ACCENT, pt(0.00), pt(.44), .24, 12, .33)
    part.rod(ACCENT, pt(.42), pt(1.26), .32, 12, .05)
    # Outer Mach shock-diamond flare rings (LOD 0)
    part.rod(ACCENT, pt(.26), pt(.42), .36, 10, .28, level=0)
    part.rod(ACCENT, pt(.66), pt(.84), .27, 10, .18, level=0)


# ---------------------------------------------------------------------------
# 1. Octagonal Armored Launch Pad Base, Pit & 4 Hinged Blast Deflectors
# ---------------------------------------------------------------------------

def build_octagonal_pad_base(m, base):
    """Build octagonal launch bunker, recessed blast pit, 8 buttresses & 4 hinged deflectors."""
    # 1. Ground Foundation & Recessed Circular-Octagonal Launch Flame Pit (z = 0.0 to 1.06)
    slab(base, DARK, (0.0, 0.0, .14), (6.30, 6.30, .28), chamfer=1.65)
    # Deep recessed blast pit floor (z = 0.10) & central launch ring pedestal (z = 0.72)
    base.rod(DARK, (0.0, 0.0, .06), (0.0, 0.0, .20), 2.10, 16, 2.10)
    base.rod(INK, (0.0, 0.0, .18), (0.0, 0.0, .24), 1.55, 16, 1.55)
    # Central steel flame-trench launch pedestal ring supporting the missile nozzle
    base.rod(STEEL, (0.0, 0.0, .20), (0.0, 0.0, .68), .74, 14, .66)
    base.rod(DARK, (0.0, 0.0, .58), (0.0, 0.0, .74), .68, 14, .62)
    base.rod(LAMP, (0.0, 0.0, .62), (0.0, 0.0, .67), .71, 14, .70, level=1)

    # 8 Perimeter Armored Octagon Deck Wall Segments surrounding open central pit (r_in ~ 1.85m)
    n_seg = 8
    r_wall = 2.42
    for k in range(n_seg):
        ang = radians(k * 45.0)  # 0=East, 45=NE, 90=North, ... 270=South(-Y)
        cx, cy = r_wall * cos(ang), r_wall * sin(ang)
        rot_z = k * 45.0 + 90.0
        # Heavy dark steel lower bunker wall & crisp ceramic-white upper octagonal rim deck
        slab(base, STEEL, (cx, cy, .48), (2.06, .92, .72), rot=(0, 0, rot_z), chamfer=.08)
        slab(base, BONE, (cx, cy, .94), (2.02, .86, .24), rot=(0, 0, rot_z), chamfer=.06)
        # Inner launch pit glowing cyan safety trim light facing inward toward missile!
        ix, iy = (r_wall - .48) * cos(ang), (r_wall - .48) * sin(ang)
        slab(base, LAMP, (ix, iy, .74), (.92, .05, .07), rot=(0, 0, rot_z), level=1)
        # Outer royal-blue fascia band on perimeter faces
        ox, oy = (r_wall + .46) * cos(ang), (r_wall + .46) * sin(ang)
        slab(base, TEAM, (ox, oy, .82), (1.42, .08, .18), rot=(0, 0, rot_z), chamfer=.02, level=1)

    # 2. Eight Sloped White-and-Blue Armored Corner Buttresses with Cyan Base Lights (Hero View!)
    for k in range(8):
        ang = radians(22.5 + k * 45.0)
        bx, by = 2.94 * cos(ang), 2.94 * sin(ang)
        rot_z = 22.5 + k * 45.0 + 90.0
        slab(base, BONE, (bx, by, .54), (.54, .78, .88), rot=(0, 0, rot_z),
             chamfer=.08, taper=(.84, .68))
        slab(base, TEAM, (bx * 1.03, by * 1.03, .56), (.34, .66, .76), rot=(0, 0, rot_z),
             chamfer=.05, taper=(.86, .72), level=1)
        # Slanted cooling vents & glowing cyan ground foot light on each buttress
        slab(base, DARK, (bx * 1.09, by * 1.09, .58), (.22, .12, .38), rot=(0, 0, rot_z), level=0)
        slab(base, LAMP, (bx * 1.12, by * 1.12, .14), (.34, .18, .06), rot=(0, 0, rot_z), level=1)

    # 3. Front Recessed Exhaust Chutes, Ribbed Blast Shutters & Front Manifold Bumper (-Y Front!)
    # Front-center dark ribbed blast gate (Front View!) + twin diagonal exhaust ramps (Iso View!)
    for ang_deg in (-90.0, -135.0, -45.0):
        ang = radians(ang_deg)
        rot_z = ang_deg + 90.0
        gx, gy = 2.86 * cos(ang), 2.86 * sin(ang)
        base.box(DARK, (gx, gy, .44), (1.10, .28, .66), .04) if ang_deg == -90 else None
        slab(base, INK, (gx, gy, .42), (1.02, .22, .58), rot=(0, 0, rot_z), chamfer=.03, level=1)
        for j in range(4):
            slab(base, STEEL, (gx * 1.02, gy * 1.02, .24 + j * .12),
                 (.88, .10, .055), rot=(0, 0, rot_z), level=0)
        # Angled exhaust runway deck extending outward with glowing cyan centerline!
        rx, ry = 3.42 * cos(ang), 3.42 * sin(ang)
        slab(base, DARK, (rx, ry, .07), (1.14, .96, .14), rot=(0, 0, rot_z), chamfer=.03, level=1)
        slab(base, LAMP, (rx, ry, .145), (.10, .72, .02), rot=(0, 0, rot_z), level=0)

    # Front Center Armored Fuel Manifold Bumper (Iso View bottom foreground!)
    base.box(DARK, (0.0, -3.55, .24), (1.36, .34, .30), .05, level=1)
    base.rod(STEEL, (-.46, -3.55, .28), (.46, -3.55, .28), .14, 10, .14, level=1)
    for s in (-1, 1):
        base.box(BONE, (s * .68, -3.55, .30), (.42, .42, .38), .06, level=1)
        base.box(TEAM, (s * .68, -3.55, .34), (.44, .44, .12), .03, level=1)
        base.box(LAMP, (s * .68, -3.76, .16), (.22, .05, .05), level=0)

    # 4. Four Articulated Armored Blast Deflector Shields around Launch Pit (Detail Breakdown!)
    # Front pair (sy = -1) & Rear pair (sy = +1) hinged along X so pure single-axis 'rx' opens them!
    for sx, sy, tag in ((-1, -1, 'FL'), (1, -1, 'FR'), (-1, 1, 'BL'), (1, 1, 'BR')):
        hx, hy, hz = sx * 1.12, sy * 1.54, 1.06
        # Heavy base hinge brackets bolted onto the octagonal rim deck
        for dx in (-.36, .36):
            base.box(DARK, (hx + dx, hy, hz), (.16, .28, .22), .03, level=1)
            base.rod(STEEL, (hx + dx - .09, hy, hz + .04), (hx + dx + .09, hy, hz + .04),
                     .055, 8, .055, level=1)

        # Articulated Blast Deflector Panel (beveled white wings + dark center + 3 cyan chevrons!)
        # Rest angle leans slightly outward (sy * -16 deg) protecting pad; swings WIDE (+24 deg more) on launch!
        defl = m.part('Deflector' + tag, base, (hx, hy, hz + .04))
        e_wide = Vector((1.0, 0.0, 0.0))
        tilt = radians(-sy * 18.0)
        e_up = Vector((0.0, -sin(tilt), cos(tilt))).normalized()
        e_face = e_wide.cross(e_up).normalized()
        c_panel = Vector((hx, hy, hz + .04)) + e_up * .56

        # Main beveled ceramic-white outer deflector shield wings
        oriented_prism(defl, BONE, c_panel, e_wide, e_face, e_up,
                       [(-.52, 1.06, .12), (-.32, 1.24, .14), (.34, 1.24, .14), (.52, 1.02, .11)],
                       chamfer_ratio=.18)
        # Central recessed dark blast-absorption plate
        oriented_prism(defl, DARK, c_panel + e_face * (sy * -.02), e_wide, e_face, e_up,
                       [(-.48, .44, .15), (.48, .42, .15)], chamfer_ratio=.12, level=1)
        # 3 Iconic Glowing Cyan Chevron Arrows on deflector face (Detail Breakdown bottom right!)
        for k in range(3):
            p_ch = c_panel + e_up * (.22 - k * .22) + e_face * (sy * -.085)
            oriented_prism(defl, LAMP, p_ch, e_wide, e_face, e_up,
                           [(-.032, .22, .025), (.032, .14, .025)], chamfer_ratio=0.0, level=0)

        # Pure 1-axis 'rx' animations:
        # sy = -1 (Front): +rx tilts top OUTWARD toward -Y (blast deflection angle!)
        # sy = +1 (Rear):  -rx tilts top OUTWARD toward +Y!
        out_deg = -sy * 28.0
        defl.motion('deploy', 'rx', [(0, 0), (.18, out_deg * .15), (.56, out_deg), (1, out_deg)])
        defl.motion('fold', 'rx', [(0, out_deg), (.36, out_deg), (.82, out_deg * .06), (1, 0)])
        defl.motion('launch_seq', 'rx', [(0, 0), (.14, out_deg), (.86, out_deg), (1, out_deg * .4)])
        defl.motion('fire_ground', 'rx', [(0, 0), (.16, out_deg), (.84, out_deg), (1, 0)])


# ---------------------------------------------------------------------------
# 2. Tall Umbilical Service Tower & 2 Retractable Bridges (Right Side, +X)
# ---------------------------------------------------------------------------

def build_service_tower(m, base):
    """Tall armored launch umbilical tower (+X) with ladder & 2 swinging fuel/clamp bridges."""
    tx, ty = 1.66, .28

    # Heavy Tower Foundation Pedestal & Tall Ceramic-White + Royal-Blue Pylon (z = 1.02 to 4.92)
    base.box(DARK, (tx, ty, 1.38), (.92, .96, .76), .08)
    base.box(BONE, (tx, ty, 3.06), (.68, .76, 3.36), .09, bevel=.025)
    # Royal-blue vertical armored spine & angled side window trims (Front/Side/Back Views!)
    base.box(TEAM, (tx + .26, ty, 3.04), (.22, .56, 3.10), .05)
    base.box(BONE, (tx + .30, ty, 4.18), (.20, .62, .72), .04, level=1)
    for k in range(3):
        base.box(LAMP, (tx + .40, ty, 4.02 + k * .14), (.02, .22, .04), level=0)
    # Glowing cyan tower control slits & industrial amber hazard stripe near upper bridge!
    base.box(LAMP, (tx, ty - .39, 4.38), (.22, .03, .06), level=0)
    base.box(ACCENT, (tx - .35, ty, 3.44), (.04, .28, .22), level=1)
    # Recessed internal vertical access ladder running up the missile-facing (-X) tower side!
    base.box(DARK, (tx - .34, ty, 2.94), (.08, .36, 3.42), .02, level=1)
    for r_idx in range(11):
        base.box(SILVER, (tx - .38, ty, 1.38 + r_idx * .30), (.03, .28, .032), level=0)

    # Tower Roof Cap & Twin Cyan-Tipped Comms Spires (reaching z = 5.76m!)
    base.box(TEAM, (tx, ty, 4.78), (.72, .80, .16), .05)
    base.box(BONE, (tx, ty, 4.92), (.56, .62, .12), .04, level=1)
    for ax, ay, h_s in ((tx + .08, ty + .10, .86), (tx - .12, ty - .10, .54)):
        base.rod(DARK, (ax, ay, 4.96), (ax, ay, 4.96 + h_s), .026, 6, .012, level=1)
        orb(base, LAMP, (ax, ay, 4.98 + h_s), .036, 6, level=0)

    # --- 2 Retractable Umbilical Clamp Bridges (Upper z=3.74, Lower z=2.50) ---
    # Hinged at (x = 1.34, y = 0.28): rotating rz = -76 deg swings them cleanly BACK (+Y) away from missile!
    for bz, label, delay in ((3.74, 'Top', 0.0), (2.50, 'Bot', .05)):
        hinge = (1.34, ty, bz)
        br = m.part('UmbilicalBridge' + label, base, hinge)

        # Heavy hinge barrel on tower side
        br.rod(DARK, (1.34, ty, bz - .18), (1.34, ty, bz + .18), .085, 8, .085, level=1)
        # Slatted steel walkway & fuel conduit reaching from x=1.34 to x=0.52 (gripping missile!)
        br.box(STEEL, (.94, ty, bz - .06), (.84, .28, .09), .02)
        br.box(DARK, (.94, ty, bz + .12), (.82, .26, .04), .01, level=1)  # handrail top bar
        for k in range(3):
            br.box(DARK, (.66 + k * .26, ty - .12, bz + .04), (.035, .035, .20), level=0)
            br.box(DARK, (.66 + k * .26, ty + .12, bz + .04), (.035, .035, .20), level=0)
        # Missile umbilical connector head + glowing cyan fuel lock light!
        br.box(TEAM, (.53, ty, bz), (.14, .34, .22), .03)
        br.box(LAMP, (.47, ty, bz), (.04, .18, .09), level=0)

        # Animations (strictly 1 axis 'rz'):
        # - produce_loop: rhythmic test-clamping & fueling pulses
        # - deploy / fold: swing wide -76 deg clear of missile & swing back to lock
        # - launch_seq: snap clear BEFORE ignition (0.04..0.22), stay clear during roaring liftoff!
        br.motion('produce_loop', 'rz', [(0, -44), (.24, -44), (.54, 0), (.84, 0), (1, -44)])
        br.motion('deploy', 'rz', [(0, 0), (.16, -12), (.54, -76), (1, -76)])
        br.motion('fold', 'rz', [(0, -76), (.34, -76), (.80, -4), (1, 0)])
        br.motion('launch_seq', 'rz', [(0, 0), (delay + .03, -6), (delay + .19, -76), (.88, -76), (1, -76)])
        br.motion('fire_ground', 'rz', [(0, 0), (.16, -76), (.88, -76), (1, 0)])


# ---------------------------------------------------------------------------
# 3. Articulated Hydraulic Gantry Loader Arm (Left Side, -X)
# ---------------------------------------------------------------------------

def build_gantry_loader_arm(m, base):
    """Massive arched white-and-blue hydraulic gantry clamp arm (-X) that retracts before launch."""
    pivot = (-1.86, .16, 1.06)

    # Heavy circular base turret housing bolted to left octagonal deck
    base.box(DARK, (-1.86, .16, 1.12), (.72, .76, .34), .06)
    base.rod(STEEL, (-1.86, -.20, 1.16), (-1.86, .52, 1.16), .20, 12, .20)

    arm = m.part('GantryArm', base, pivot)
    p0 = Vector(pivot)
    p1 = Vector((-2.02, .12, 2.74))   # Mid heavy hydraulic elbow joint
    p2 = Vector((-1.54, .06, 3.84))   # Upper shoulder arch joint
    p3 = Vector((-.60,  .00, 3.58))   # Twin-jaw missile clamp claw

    # Segment 1: Lower Heavy Boom rising from base to elbow
    e1, e2, e3 = ortho_basis(p1 - p0, Vector((0, 1, 0)))
    l1 = (p1 - p0).length
    oriented_prism(arm, DARK, (p0 + p1) * .5, e1, e2, e3,
                   [(-l1 * .50, .34, .28), (l1 * .50, .30, .26)], chamfer_ratio=.18)
    oriented_prism(arm, BONE, (p0 + p1) * .5 - Vector((.06, 0, 0)), e1, e2, e3,
                   [(-l1 * .42, .38, .22), (l1 * .42, .34, .20)], chamfer_ratio=.16)
    oriented_prism(arm, TEAM, (p0 + p1) * .5 + Vector((.10, 0, 0)), e1, e2, e3,
                   [(-l1 * .36, .14, .24), (l1 * .36, .12, .22)], chamfer_ratio=.12, level=1)
    # Visible silver hydraulic actuator piston flanking lower boom
    arm.rod(SILVER, (-1.62, .14, 1.24), (-1.78, .10, 2.52), .055, 8, .050, level=1)

    # Heavy Circular Elbow Drum
    arm.rod(DARK, (p1.x, p1.y - .20, p1.z), (p1.x, p1.y + .20, p1.z), .22, 12, .22)
    arm.rod(STEEL, (p1.x, p1.y - .22, p1.z), (p1.x, p1.y + .22, p1.z), .14, 10, .14, level=1)

    # Segment 2: Upper Rising Boom arching inward from elbow to upper knuckle
    u1, u2, u3 = ortho_basis(p2 - p1, Vector((0, 1, 0)))
    l2 = (p2 - p1).length
    oriented_prism(arm, BONE, (p1 + p2) * .5, u1, u2, u3,
                   [(-l2 * .48, .30, .24), (l2 * .48, .26, .22)], chamfer_ratio=.18)
    oriented_prism(arm, TEAM, (p1 + p2) * .5 + Vector((.06, 0, -.04)), u1, u2, u3,
                   [(-l2 * .38, .14, .20), (l2 * .38, .12, .18)], chamfer_ratio=.12, level=1)
    arm.rod(DARK, (p2.x, p2.y - .18, p2.z), (p2.x, p2.y + .18, p2.z), .19, 10, .19)

    # Segment 3: Horizontal Reach Forearm & Twin-Prong Missile Clamp Claw (Detail Breakdown!)
    w1, w2, w3 = ortho_basis(p3 - p2, Vector((0, 0, 1)))
    l3 = (p3 - p2).length
    oriented_prism(arm, BONE, (p2 + p3) * .5, w1, w2, w3,
                   [(-l3 * .48, .24, .24), (l3 * .48, .20, .20)], chamfer_ratio=.18)
    oriented_prism(arm, TEAM, (p2 + p3) * .5, w1, w2, w3,
                   [(-l3 * .32, .26, .10), (l3 * .32, .22, .09)], chamfer_ratio=.12, level=1)

    # Twin Mechanical Pincer Jaws & Glowing Cyan Lock Sensor gripping missile upper-left side!
    arm.box(DARK, (p3.x - .04, p3.y, p3.z), (.22, .32, .24), .04)
    arm.box(LAMP, (p3.x + .06, p3.y, p3.z), (.06, .18, .10), level=0)
    for dy in (-.18, .18):
        arm.rod(STEEL, (p3.x, p3.y + dy * .75, p3.z), (p3.x + .24, p3.y + dy * 1.15, p3.z),
                .052, 6, .036, level=1)

    # --- Pure 1-Axis 'ry' Animations (-ry swings arm smoothly OUTWARD to -X, zero clipping!) ---
    waves(arm, 'idle_loop', 'ry', -1.2)
    # Fabrication/Loading: swings open -26 deg -> locks onto rising missile -> checks clamp!
    arm.motion('produce_loop', 'ry', [(0, -26), (.22, -28), (.56, 0), (.84, 0), (1, -26)])
    arm.motion('deploy', 'ry', [(0, 0), (.16, -8), (.54, -44), (1, -44)])
    arm.motion('fold', 'ry', [(0, -44), (.34, -44), (.82, -2), (1, 0)])
    # Launch sequence: retracts wide (-44 deg) cleanly BEFORE engine ignition!
    arm.motion('launch_seq', 'ry', [(0, 0), (.04, -5), (.22, -44), (.88, -44), (1, -44)])
    arm.motion('fire_ground', 'ry', [(0, 0), (.18, -44), (.88, -44), (1, 0)])
    return arm


# ---------------------------------------------------------------------------
# 4. Perimeter Auxiliary Modules (Radar, Solar Array, Tanks, Cooling Stack, Crane)
# ---------------------------------------------------------------------------

def build_auxiliary_modules(m, base):
    """Build detailed perimeter support structures matching both Isometric & 3d.png views."""
    # --- A. RIGHT PERIMETER (+X): Radar Control Pod, Cooling Stack, Pipes & Cryo Tank ---
    rx_b, ry_b = 3.22, .48
    base.box(DARK, (rx_b, ry_b, .24), (1.16, 1.16, .48), .10)
    base.box(BONE, (rx_b, ry_b, .74), (1.02, 1.02, .56), .10, bevel=.025)
    base.box(TEAM, (rx_b, ry_b, .96), (1.06, 1.06, .14), .06, level=1)
    base.box(LAMP, (rx_b, ry_b - .52, .80), (.46, .03, .06), level=0)

    # Continuously Rotating Parabolic Radar Dish atop Right Control Pod!
    rd_pos = (rx_b, ry_b, 1.08)
    base.rod(DARK, (rx_b, ry_b, 1.02), (rx_b, ry_b, 1.14), .20, 10, .16)
    radar = m.part('RadarDish', base, rd_pos)
    radar.rod(STEEL, (rx_b, ry_b, 1.12), (rx_b, ry_b, 1.38), .068, 8, .056)
    p_back = (rx_b, ry_b + .08, 1.46)
    p_mid = (rx_b, ry_b - .02, 1.54)
    p_rim = (rx_b, ry_b - .16, 1.64)
    p_tip = (rx_b, ry_b - .32, 1.76)
    radar.rod(DARK, p_back, p_mid, .085, 14, .34)
    radar.rod(BONE, p_mid, p_rim, .36, 14, .32)
    radar.rod(SILVER, p_mid, (rx_b, ry_b - .09, 1.59), .29, 14, .26, level=1)
    radar.rod(STEEL, p_mid, p_tip, .026, 6, .014, level=1)
    radar.rod(LAMP, p_tip, (rx_b, ry_b - .35, 1.78), .034, 6, .020, level=0)
    for clip, turns in (('idle_loop', 1), ('produce_loop', 2), ('deploy', 1),
                        ('fold', 1), ('launch_seq', 2), ('fire_ground', 1)):
        radar.motion(clip, 'rz', [(k / 24, 360.0 * turns * k / 24) for k in range(25)])

    # Twin Heavy Dark Fuel Conduits piping out of Right Radar Pod (Iso & Side Views!)
    for dy_p in (-.18, .18):
        base.rod(DARK, (rx_b + .48, ry_b + dy_p, .68), (rx_b + .84, ry_b + dy_p, .68), .085, 8, .085, level=1)
        base.rod(DARK, (rx_b + .84, ry_b + dy_p, .68), (rx_b + .84, ry_b + dy_p, .06), .085, 8, .085, level=1)

    # Tapered Industrial Cooling Exhaust Stack (Back-Right, Iso View!)
    cx_s, cy_s = 2.48, 1.62
    base.rod(DARK, (cx_s, cy_s, .04), (cx_s, cy_s, .32), .48, 12, .44, level=1)
    base.rod(BONE, (cx_s, cy_s, .30), (cx_s, cy_s, 1.48), .44, 12, .28)
    base.rod(TEAM, (cx_s, cy_s, .62), (cx_s, cy_s, .76), .40, 12, .38, level=1)
    base.rod(DARK, (cx_s, cy_s, 1.44), (cx_s, cy_s, 1.56), .30, 12, .26, level=1)
    base.rod(INK, (cx_s, cy_s, 1.52), (cx_s, cy_s, 1.58), .21, 10, .20, level=0)

    # Vertical White-and-Blue Cryo-Fuel Storage Tank (Front-Right, Side & Iso Views!)
    tx_c, ty_c = 3.36, -1.06
    base.rod(DARK, (tx_c, ty_c, .02), (tx_c, ty_c, .22), .44, 12, .42, level=1)
    base.rod(BONE, (tx_c, ty_c, .20), (tx_c, ty_c, .96), .40, 12, .40)
    base.rod(TEAM, (tx_c, ty_c, .54), (tx_c, ty_c, .68), .42, 12, .42, level=1)
    base.rod(BONE, (tx_c, ty_c, .94), (tx_c, ty_c, 1.12), .39, 12, .26)
    base.rod(DARK, (tx_c - .36, ty_c + .12, .36), (2.78, -.82, .36), .075, 8, .075, level=1)

    # --- B. LEFT PERIMETER (-X): Solar Sensor Block, Horizontal Tank & Maintenance Robot Arm ---
    lx_b, ly_b = -3.22, .42
    base.box(DARK, (lx_b, ly_b, .24), (1.16, 1.16, .48), .10)
    base.box(BONE, (lx_b, ly_b, .74), (1.02, 1.02, .56), .10, bevel=.025)
    base.box(TEAM, (lx_b, ly_b, .96), (1.06, 1.06, .14), .06, level=1)
    base.box(LAMP, (lx_b, ly_b - .52, .80), (.46, .03, .06), level=0)

    # Elevated Dual-Wing Royal-Blue Solar Sensor Array atop Left Block (Front & Iso Views!)
    base.rod(DARK, (lx_b, ly_b, 1.02), (lx_b, ly_b, 1.48), .10, 8, .08, level=1)
    base.box(BONE, (lx_b, ly_b, 1.54), (.24, .26, .24), .04, level=1)
    for sw in (-1, 1):
        slab(base, DARK, (lx_b + sw * .44, ly_b, 1.62), (.56, .34, .04),
             rot=(26, 0, sw * 10), chamfer=.02, level=1)
        slab(base, TEAM, (lx_b + sw * .44, ly_b, 1.64), (.48, .28, .025),
             rot=(26, 0, sw * 10), level=1)

    # Horizontal Pressurized White-and-Blue Fuel Tank (Mid-Left, Iso View!)
    base.rod(BONE, (-3.44, -.64, .38), (-3.44, -1.42, .38), .34, 12, .34)
    for dy_r in (-.82, -1.24):
        base.rod(TEAM, (-3.44, dy_r - .06, .38), (-3.44, dy_r + .06, .38), .36, 12, .36, level=1)
    base.rod(DARK, (-3.12, -1.04, .34), (-2.68, -.92, .34), .075, 8, .075, level=1)

    # Compact Articulated Maintenance Robot Arm on Front-Left Perimeter (Front & Iso Views!)
    cx_a, cy_a = -3.14, -2.02
    base.rod(DARK, (cx_a, cy_a, .02), (cx_a, cy_a, .42), .28, 10, .24)
    aux = m.part('AuxCrane', base, (cx_a, cy_a, .44))
    aux.rod(BONE, (cx_a, cy_a, .42), (cx_a - .14, cy_a - .06, 1.02), .085, 8, .075)
    aux.rod(DARK, (cx_a - .14, cy_a - .06, 1.02), (cx_a + .22, cy_a - .28, 1.08), .068, 8, .056)
    aux.rod(STEEL, (cx_a + .22, cy_a - .28, 1.08), (cx_a + .30, cy_a - .36, .92), .040, 6, .026, level=1)

    waves(aux, 'idle_loop', 'rz', 14.0)
    waves(aux, 'produce_loop', 'rz', 42.0)


# ---------------------------------------------------------------------------
# 5. Center Strategic Ballistic Missile + Roaring Exhaust Plume Choreography
# ---------------------------------------------------------------------------

def build_pad_missile_assembly(m, base):
    """Build the vertical ICBM on the central launch pedestal with full liftoff & flame clips."""
    base_z = .72
    missile = m.part('MissileRoot', base, (0.0, 0.0, base_z))
    build_icbm_geometry(missile, (0.0, 0.0, base_z), (0, 0, 1), (1, 0, 0), (0, 1, 0))

    # ExhaustPlume: built tucked INSIDE opaque missile core (z = 1.25..2.51, r <= 0.36 < 0.48)
    # so it is 100% invisible at rest, then shoots DOWNWARD (-z) out of the nozzle on ignition!
    plume = m.part('ExhaustPlume', missile, (0.0, 0.0, 2.48))
    build_exhaust_plume_geometry(plume, (0.0, 0.0, 2.48), (0, 0, -1))

    # Godot Reference Markers: exact launch origin & airborne handoff altitude!
    m.part('LaunchOrigin', m.root, (0.0, 0.0, base_z))
    m.part('LaunchClearance', m.root, (0.0, 0.0, 9.50))

    # --- 1. Fabrication / Loading Animation ('produce_loop') ---
    # Missile slowly elevates out of the deep silo collar (z = -0.52 -> 0.0, nozzle stays above z=0.20!)
    # while the gantry arm & umbilical bridges swing in to assemble and clamp it!
    missile.motion('produce_loop', 'z', [
        (0.00, -.52), (.18, -.48), (.52, -.04), (.64, 0.0), (.90, 0.0), (1.00, -.52),
    ])

    # --- 2. Full 3-Phase Cinematic Missile Launch ('launch_seq': 72 frames = 3.0s) ---
    # Phase 1 (0.00..0.24): Gantry arm & bridges unlock and clear -> missile stands poised
    # Phase 2 (0.24..0.44): Rocket engine ignites, flame bursts into blast pit, heavy lift tremble
    # Phase 3 (0.44..1.00): Accelerating vertical liftoff straight into the sky (+16.5m)!
    missile.motion('launch_seq', 'z', [
        (0.00, 0.0), (.24, 0.0), (.30, .06), (.35, .04), (.40, .14),
        (.48, .55), (.58, 1.85), (.70, 4.60), (.84, 9.60), (1.00, 16.50),
    ])
    plume.motion('launch_seq', 'z', [
        (0.00, 0.0), (.23, 0.0),
        (.28, -1.16), (.34, -1.08), (.40, -1.22),
        (.50, -1.68), (.64, -1.84), (.78, -1.72), (.92, -1.86), (1.00, -1.78),
    ])

    # --- 3. Rapid Fallback Launch Clip ('fire_ground') ---
    missile.motion('fire_ground', 'z', [
        (0.00, 0.0), (.20, 0.0), (.34, .22), (.56, 1.40), (.78, 3.80), (1.00, 6.80),
    ])
    plume.motion('fire_ground', 'z', [
        (0.00, 0.0), (.18, 0.0), (.28, -1.18), (.52, -1.68), (.80, -1.82), (1.00, -1.74),
    ])

    return missile, plume


# ---------------------------------------------------------------------------
# Main Missile Launcher Pad Assembly
# ---------------------------------------------------------------------------

def build_missile_pad(lod):
    m = Model('MissilePad', 31, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_octagonal_pad_base(m, base)
    build_service_tower(m, base)
    build_gantry_loader_arm(m, base)
    build_auxiliary_modules(m, base)
    build_pad_missile_assembly(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='missile_pad',
        build_fn=build_missile_pad,
        theme=PAD_THEME,
        accent_cfg=LAUNCH_FLAME,
        ref_image=REF_IMAGE,
        light_scale=2.8,
        cam_views=[('hero', (.66, -1, .58)), ('front', (0, -1, .12)),
                   ('side', (-1, 0, .12)), ('back', (0, 1, .12))],
        extra_clips=EXTRA_CLIPS,
    )