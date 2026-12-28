"""Standalone Economy Building: Energy Storage (Trạm Chứa Điện).
Strictly aligned to 'Trạm chứa điện (Energy Storage) 3d.png' & '.jpg'.
Proportional Live-Charge Architecture (0% Empty -> 100% Intense Crackling Arcs):
  - Outer containment vessels ('MainTankGlass', 'AuxGlassF/L/R') use subtle clear
    translucent glass (BS_EnergyGlass) so the tanks look genuinely EMPTY at 0% power.
  - Separate controllable charge nodes allow Godot 4 to drive 0%..100% energy smoothly:
      * 'MainFillCore', 'AuxFillF/L/R': bottom-pivoted energy columns (scale.y = ratio).
      * 'MainArc1..4', 'AuxArcF/L/R': jagged 3D lightning arcs crackling inside the tanks.
      * 'RearChargeBar1..5': 5 stacked rear battery gauge bars (light up per 20% charge).
      * Electrode markers ('MainArcBottom', 'MainArcTop', 'MainArcCenter', 'AuxArcOriginF/L/R',
        'OverchargeCorona') for Godot 4 procedural crackling lightning & spark shaders.
  - Animation clips:
      * 'idle_loop'        : calm standby (0% or static; zero arc motion).
      * 'charge_loop'      : moderate crackling electricity for partial charge (1%..89%).
      * 'full_charge_loop' : rapid, high-energy crackling arcs snapping back & forth (90%..100%).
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

# Clean High-Tech Power Facility palette: ceramic white, cobalt blue, gunmetal & vivid cyan
STORAGE_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .56, .66),
    'bone': (.86, .90, .94),
    'team': (.05, .30, .86),
    'lamp': (.14, .96, 1.0),
}
# 4th material slot: clean low-opacity containment glass (looks empty when inner arcs are hidden!)
ENERGY_GLASS = {
    'name': 'BS_EnergyGlass',
    'color': (.35, .86, .98),
    'metal': .05,
    'rough': .06,
    'alpha': .26,
    'emission': .45,
}
REF_IMAGE = 'Trạm chứa điện (Energy Storage) 3d.png'

# Dedicated state-driven charge clips (calm idle at 0%, moderate arcs, 100% rapid crackling arcs)
EXTRA_CLIPS = {
    'charge_loop': (236, 24),
    'full_charge_loop': (268, 24),
}


# ---------------------------------------------------------------------------
# Reusable Jagged 3D Lightning Bolt & Hollow Glass Cylinder Helpers
# ---------------------------------------------------------------------------

def build_jagged_bolt(part, pts, r_core=.026, level=2):
    """Connect a sequence of 3D points into a crisp multi-segment jagged electric bolt."""
    for p0, p1 in zip(pts, pts[1:]):
        part.rod(LAMP, p0, p1, r_core, 6, r_core * .88, level=level)


def build_hollow_glass_tube(part, cx, cy, z0, z1, radius, segs=12, wall_t=.026, level=2):
    """Build a true hollow cylindrical translucent glass containment wall."""
    h = z1 - z0
    zm = (z0 + z1) * .5
    seg_w = 2.0 * radius * sin(pi / segs) * 1.06
    for k in range(segs):
        ang = k * (2 * pi / segs)
        px = cx + radius * cos(ang)
        py = cy + radius * sin(ang)
        slab(part, ACCENT, (px, py, zm), (seg_w, wall_t, h),
             rot=(0, 0, ang * 180 / pi + 90.0), level=level)


# ---------------------------------------------------------------------------
# 1. Octagonal Foundation Base, Perimeter Buildings & Floor Power Conduits
# ---------------------------------------------------------------------------

def build_storage_base(m, base):
    """Build octagonal foundation platform, perimeter curbs, front entrance & side bays."""
    # 1. Octagonal Foundation Slab & Armored Curb Walls (radius ~2.92m, z = 0.00..0.44m)
    base.rod(DARK, (0.0, 0.0, .00), (0.0, 0.0, .20), 2.94, 8, 2.90)
    base.rod(BONE, (0.0, 0.0, .18), (0.0, 0.0, .42), 2.86, 8, 2.78)
    base.rod(STEEL, (0.0, 0.0, .38), (0.0, 0.0, .45), 2.52, 8, 2.50)

    # Low beveled white-and-blue perimeter wall segments & glowing base edge strips (Hero View!)
    for k in range(8):
        ang = (k + .5) * (pi / 4)
        nx, ny = sin(ang), -cos(ang)
        rot_z = ang * 180 / pi
        px, py = nx * 2.54, ny * 2.54
        slab(base, BONE, (px, py, .56), (1.76, .28, .32), rot=(0, 0, rot_z), chamfer=.05)
        slab(base, TEAM, (px, py, .28), (1.64, .32, .12), rot=(0, 0, rot_z), chamfer=.02, level=1)
        if k in (0, 3, 4, 7):
            slab(base, LAMP, (nx * 2.70, ny * 2.70, .28), (.76, .04, .05),
                 rot=(0, 0, rot_z), level=0)

    # 2. Front Armored Entrance Module (-Y, supporting Front Aux Capacitor Spire!)
    base.box(BONE, (0.0, -2.06, .76), (1.42, 1.18, .72), .10)
    for s in (-1, 1):
        base.box(TEAM, (s * .58, -2.06, .80), (.24, 1.22, .74), .05)
    # Recessed dark front entrance doorway + 3 metal entry steps (Front & Hero Views!)
    base.box(DARK, (0.0, -2.62, .56), (.76, .18, .66), .03)
    base.box(STEEL, (0.0, -2.69, .54), (.54, .06, .52), .02, level=1)
    base.box(LAMP, (0.0, -2.72, .80), (.34, .03, .05), level=0)
    for k in range(3):
        base.box(STEEL, (0.0, -2.86 + k * .09, .06 + k * .09), (.64, .18, .08), .01, level=1)

    # 3. Left & Right Elevated Side Capacitor Platforms (x = ±2.02, y = +0.20; Hero & 3-Views!)
    for s in (-1, 1):
        px, py = s * 2.02, .20
        base.box(BONE, (px, py, .78), (1.18, 1.26, .76), .10)
        base.box(TEAM, (px, py + .54, .82), (1.20, .22, .76), .05, level=1)
        base.box(DARK, (px + s * .56, py, .62), (.14, .74, .46), .03, level=1)
        # Safety handrail posts around outer platform deck edge (Front/Back/Hero Views!)
        for k in range(4):
            ry_p = py - .44 + k * .29
            base.rod(DARK, (px + s * .52, ry_p, 1.16), (px + s * .52, ry_p, 1.46),
                     .024, 6, .022, level=1)
        base.rod(STEEL, (px + s * .52, py - .46, 1.46), (px + s * .52, py + .46, 1.46),
                 .024, 6, .024, level=1)
        base.rod(STEEL, (px + s * .52, py - .46, 1.32), (px + s * .52, py + .46, 1.32),
                 .018, 6, .018, level=0)

    # 4. Front-Left Comms Control Shed (-1.58, -1.26) & Front-Right Transformer Shed (+1.58, -1.26)
    # Left comms shed with twin angled comms antennas (Front & Hero Views!)
    base.box(BONE, (-1.58, -1.26, .68), (.92, .86, .58), .08)
    base.box(DARK, (-1.58, -1.26, .98), (.68, .62, .12), .03, level=1)
    base.box(TEAM, (-1.94, -1.26, .70), (.24, .56, .48), .04, level=1)
    build_antenna(m, base, (-1.72, -1.36, 1.02), height=.82, label='0', beacon=False, sway_deg=4.0)
    build_antenna(m, base, (-1.46, -1.18, 1.02), height=.50, label='1', beacon=False, sway_deg=3.0)

    # Right transformer block with roof radiator louver & side service door (Front & Hero Views!)
    base.box(BONE, (1.58, -1.26, .74), (1.06, 1.02, .70), .09)
    base.box(TEAM, (1.58, -1.26, .78), (.26, 1.06, .72), .04, level=1)
    base.box(DARK, (1.58, -1.26, 1.10), (.68, .54, .10), .02, level=1)
    for k in range(5):
        base.box(STEEL, (1.36 + k * .11, -1.26, 1.155), (.045, .42, .02), level=0)
    base.box(DARK, (2.10, -1.26, .58), (.10, .48, .56), .02, level=1)

    # 5. Heavy Metallic Power Conduits connecting Peripheral Bays into Central Tank Base!
    pipe_paths = [
        # Front entrance to main tank
        ((0.0, -1.52, .62), (0.0, -1.02, .62)),
        # Left & Right aux capacitor platforms to main tank
        ((-1.48, .20, .68), (-.82, -.12, .68)),
        (( 1.48, .20, .68), ( .82, -.12, .68)),
        # Front-Left & Front-Right transformer sheds curving around deck to front & tank
        ((-1.16, -1.56, .60), (-.64, -1.78, .60)),
        (( 1.16, -1.56, .60), ( .64, -1.78, .60)),
        ((-1.26, -.94, .62),  (-.74, -.58, .62)),
        (( 1.26, -.94, .62),  ( .74, -.58, .62)),
        # Rear pylon lower feeder conduits into central tank base
        ((-.66, 1.12, .66), (-.54, .56, .66)),
        (( .66, 1.12, .66), ( .54, .56, .66)),
    ]
    for p0, p1 in pipe_paths:
        base.rod(STEEL, p0, p1, .115, 10, .115)
        pm = ((p0[0] + p1[0]) * .5, (p0[1] + p1[1]) * .5, (p0[2] + p1[2]) * .5)
        base.rod(DARK, p0, pm, .132, 10, .132, level=1)


# ---------------------------------------------------------------------------
# 2. Central Main Containment Tank (X-Brace Cage, Glass, Fill & 4 Lightning Arcs)
# ---------------------------------------------------------------------------

def build_main_energy_tank(m, base):
    """Build central hollow glass tank, X-brace armor cage, proportional fill & 4 arcs."""
    cx, cy = 0.0, -.22
    z_bot, z_top = .86, 3.06  # exact inner glass chamber span (height = 2.20m)

    # 1. Heavy Octagonal Armored Tank Base Pedestal & Bottom Electrode (z = 0.42..0.90)
    base.rod(DARK, (cx, cy, .42), (cx, cy, .62), 1.18, 8, 1.12)
    base.rod(BONE, (cx, cy, .58), (cx, cy, .86), 1.08, 8, 1.02)
    base.rod(TEAM, (cx, cy, .78), (cx, cy, .94), 1.04, 8, .98)
    # Dark interior bottom electrode dish
    base.rod(DARK, (cx, cy, .82), (cx, cy, .90), .74, 12, .68)
    base.rod(STEEL, (cx, cy, .88), (cx, cy, .94), .48, 12, .42, level=1)

    # 2. Upper Armored Containment Cap & Top Electrode (z = 3.02..3.64)
    base.rod(DARK, (cx, cy, 3.02), (cx, cy, 3.12), .74, 12, .70)
    base.rod(STEEL, (cx, cy, 2.98), (cx, cy, 3.05), .48, 12, .44, level=1)
    base.rod(TEAM, (cx, cy, 3.06), (cx, cy, 3.24), 1.02, 8, 1.04)
    base.rod(BONE, (cx, cy, 3.20), (cx, cy, 3.48), 1.06, 8, .96)
    base.rod(DARK, (cx, cy, 3.44), (cx, cy, 3.56), .84, 8, .76)
    base.rod(TEAM, (cx, cy, 3.52), (cx, cy, 3.64), .70, 12, .62)
    # Top central conduit collar boss
    base.rod(DARK, (cx, cy, 3.60), (cx, cy, 3.74), .24, 12, .20)

    # 3. Iconic Outer Ceramic-White & Steel Octagonal X-Brace Armor Cage!
    # Matches Detail Breakdown top right & Isometric Hero View 1:1!
    for k in range(4):
        ang = (k + .5) * (pi / 2)  # 45°, 135°, 225°, 315° main vertical corner columns
        px = cx + .92 * cos(ang)
        py = cy + .92 * sin(ang)
        slab(base, BONE, (px, py, 1.96), (.26, .22, 2.28),
             rot=(0, 0, ang * 180 / pi + 45.0), chamfer=.04)
        slab(base, DARK, (cx + .85 * cos(ang), cy + .85 * sin(ang), 1.96),
             (.18, .14, 2.18), rot=(0, 0, ang * 180 / pi + 45.0), level=1)

    # Diagonal X-Brace Cage Struts framing central open viewport on Front, Back, Left & Right!
    zm = (z_bot + z_top) * .5
    for k in range(4):
        ang = k * (pi / 2)  # 0°, 90°, 180°, 270° cardinal faces
        rad = Vector((cos(ang), sin(ang), 0.0))
        tan = Vector((-sin(ang), cos(ang), 0.0))
        rot_z = ang * 180 / pi
        # Central small armored hollow window frame ring on each face (Detail Breakdown top right!)
        for s_h in (-1, 1):
            p_bar = Vector((cx, cy, zm + s_h * .20)) + rad * .88
            slab(base, BONE, (p_bar.x, p_bar.y, p_bar.z), (.10, .42, .085),
                 rot=(0, 0, rot_z), chamfer=.015)
            p_side = Vector((cx, cy, zm)) + rad * .88 + tan * (s_h * .19)
            slab(base, BONE, (p_side.x, p_side.y, p_side.z), (.10, .09, .44),
                 rot=(0, 0, rot_z), chamfer=.015)
        # 4 Diagonal struts connecting central window corners out to top & bottom corner columns!
        for s_x in (-1, 1):
            for s_z in (-1, 1):
                p_in = Vector((cx, cy, zm + s_z * .18)) + rad * .86 + tan * (s_x * .18)
                p_out = Vector((cx, cy, zm + s_z * .98)) + rad * .66 + tan * (s_x * .66)
                base.rod(BONE, tuple(p_in), tuple(p_out), .068, 8, .064)
                base.rod(DARK, tuple(p_in + rad * .02), tuple(p_out + rad * .02),
                         .042, 6, .040, level=1)

    # 4. Outer Hollow Clear Translucent Glass Containment Cylinder ('MainTankGlass')
    # Stays always visible; looks cleanly empty when Fill & Arcs are hidden at 0% energy!
    glass = m.part('MainTankGlass', base, (cx, cy, zm))
    build_hollow_glass_tube(glass, cx, cy, z_bot, z_top, radius=.78, segs=12, wall_t=.026)

    # 5. PROPORTIONAL ENERGY FILL COLUMN ('MainFillCore' — bottom-pivoted at z = 0.88m!)
    # In Godot 4: visible = (ratio > 0.01); scale.y = ratio -> grows smoothly 0%..100%!
    fill = m.part('MainFillCore', base, (cx, cy, .88))
    fill.rod(ACCENT, (cx, cy, .88), (cx, cy, 3.04), .52, 12, .52)
    fill.rod(LAMP, (cx, cy, .90), (cx, cy, 3.02), .22, 10, .22)

    # 6. FOUR INDEPENDENT JAGGED 3D ELECTRIC LIGHTNING ARCS ('MainArc1..4')!
    # Godot 4 activates progressively by % charge & drives full crackling at 100%!
    arc_paths = [
        # MainArc1: Primary vertical bolt zigzagging up center-front
        [(cx, cy, .92), (cx - .16, cy - .18, 1.32), (cx + .20, cy - .24, 1.78),
         (cx - .22, cy - .14, 2.24), (cx + .14, cy - .20, 2.68), (cx, cy, 3.00)],
        # MainArc2: Opposing vertical bolt zigzagging center-back/right
        [(cx, cy, .92), (cx + .22, cy + .14, 1.38), (cx - .18, cy + .24, 1.84),
         (cx + .26, cy + .10, 2.30), (cx - .14, cy + .18, 2.72), (cx, cy, 3.00)],
        # MainArc3: Diagonal high-voltage wall-jumping arc (Left <-> Right)
        [(cx - .46, cy - .12, 1.12), (cx - .12, cy - .36, 1.54), (cx + .32, cy - .16, 1.98),
         (cx + .08, cy + .34, 2.42), (cx + .44, cy + .10, 2.84)],
        # MainArc4: Diagonal cross-branching high-voltage overcharge arc
        [(cx + .46, cy - .16, 1.16), (cx + .14, cy + .32, 1.62), (cx - .34, cy + .12, 2.04),
         (cx - .10, cy - .34, 2.48), (cx - .44, cy - .08, 2.86)],
    ]
    for idx, pts in enumerate(arc_paths, start=1):
        arc = m.part(f'MainArc{idx}', base, (cx, cy, zm))
        build_jagged_bolt(arc, pts, r_core=.030 if idx <= 2 else .024, level=1 if idx >= 3 else 2)
        # Branch fork tendrils on primary arcs for realistic plasma discharge silhouette
        if idx <= 2:
            mid_p = pts[2]
            fork_tip = (mid_p[0] + (.34 if idx == 1 else -.34), mid_p[1] - .18, mid_p[2] + .28)
            build_jagged_bolt(arc, [mid_p, ((mid_p[0] + fork_tip[0]) * .5, mid_p[1] + .08, mid_p[2] + .14),
                                    fork_tip], r_core=.018, level=0)

        # 'charge_loop': steady crackling rotation + subtle vertical arc flutter
        s_dir = 1 if idx % 2 == 1 else -1
        arc.motion('charge_loop', 'rz', [(k / 12, 360.0 * s_dir * k / 12) for k in range(13)])
        arc.motion('charge_loop', 'z', [
            (0.00, 0.0), (.25, .04 * s_dir), (.50, -.03 * s_dir), (.75, .03 * s_dir), (1.00, 0.0),
        ])
        # 'full_charge_loop': chaotic rapid snapping back-and-forth electricity at 100%!
        arc.motion('full_charge_loop', 'rz', [
            (0.00, 0.0), (.12, 68.0 * s_dir), (.24, -45.0 * s_dir), (.38, 142.0 * s_dir),
            (.52, 210.0 * s_dir), (.66, 118.0 * s_dir), (.80, 295.0 * s_dir),
            (.92, 330.0 * s_dir), (1.00, 360.0 * s_dir),
        ])
        arc.motion('full_charge_loop', 'z', [
            (0.00, 0.0), (.15, .07 * s_dir), (.30, -.06 * s_dir), (.48, .08 * s_dir),
            (.64, -.07 * s_dir), (.82, .06 * s_dir), (1.00, 0.0),
        ])

    # Godot 4 Electrode & Procedural Lightning Anchor Markers inside Main Tank!
    m.part('MainArcBottom', base, (cx, cy, .94))
    m.part('MainArcCenter', base, (cx, cy, zm))
    m.part('MainArcTop', base, (cx, cy, 2.98))
    m.part('OverchargeCorona', base, (cx, cy, 3.74))


# ---------------------------------------------------------------------------
# 3. Three Peripheral Auxiliary Glass Capacitor Spires (AuxF, AuxL, AuxR)
# ---------------------------------------------------------------------------

def build_auxiliary_capacitors(m, base):
    """Build 3 small cylindrical glass capacitor spires matching Detail Breakdown bottom right!"""
    aux_specs = [
        ('F', 0.0,   -1.96, 1.12, 1),
        ('L', -2.02,   .20, 1.16, -1),
        ('R',  2.02,   .20, 1.16, 1),
    ]
    for tag, ax, ay, az, s_dir in aux_specs:
        z_bot = az + .20
        z_top = az + 1.12
        zm = (z_bot + z_top) * .5

        # Lower armored circular collar + 3 radial curved power feet (Detail Breakdown bottom right!)
        base.rod(DARK, (ax, ay, az), (ax, ay, az + .18), .34, 12, .30)
        base.rod(TEAM, (ax, ay, az + .14), (ax, ay, z_bot + .04), .32, 12, .29, level=1)
        for k in range(3):
            ang = k * (2 * pi / 3) + (pi / 6)
            base.rod(STEEL, (ax + .24 * cos(ang), ay + .24 * sin(ang), az + .12),
                     (ax + .44 * cos(ang), ay + .44 * sin(ang), az + .04), .055, 6, .048, level=1)

        # Upper armored cobalt/white cap + vertical lightning-rod spire on top!
        base.rod(TEAM, (ax, ay, z_top - .04), (ax, ay, z_top + .14), .30, 12, .32)
        base.rod(DARK, (ax, ay, z_top + .12), (ax, ay, z_top + .22), .26, 12, .20)
        base.rod(STEEL, (ax, ay, z_top + .20), (ax, ay, z_top + .74), .042, 8, .016)
        orb(base, SILVER, (ax, ay, z_top + .76), .036, 8, level=0)

        # Hollow clear translucent glass wall ('AuxGlassF/L/R')
        ag = m.part('AuxGlass' + tag, base, (ax, ay, zm))
        build_hollow_glass_tube(ag, ax, ay, z_bot, z_top, radius=.24, segs=10, wall_t=.020, level=1)

        # Bottom-pivoted proportional energy fill core ('AuxFillF/L/R')
        af = m.part('AuxFill' + tag, base, (ax, ay, z_bot))
        af.rod(ACCENT, (ax, ay, z_bot), (ax, ay, z_top), .15, 8, .15, level=1)
        af.rod(LAMP, (ax, ay, z_bot + .02), (ax, ay, z_top - .02), .065, 8, .065, level=1)

        # Jagged internal crackling lightning bolt ('AuxArcF/L/R')
        aa = m.part('AuxArc' + tag, base, (ax, ay, zm))
        build_jagged_bolt(aa, [
            (ax, ay, z_bot + .04),
            (ax + .08 * s_dir, ay - .06, z_bot + .26),
            (ax - .09 * s_dir, ay + .07, zm + .04),
            (ax + .07 * s_dir, ay + .05, z_top - .24),
            (ax, ay, z_top - .04),
        ], r_core=.022, level=1)

        aa.motion('charge_loop', 'rz', [(k / 12, 360.0 * s_dir * k / 12) for k in range(13)])
        aa.motion('full_charge_loop', 'rz', [
            (0.00, 0.0), (.16, -95.0 * s_dir), (.34, 140.0 * s_dir),
            (.54, 245.0 * s_dir), (.76, 165.0 * s_dir), (1.00, 360.0 * s_dir),
        ])
        aa.motion('full_charge_loop', 'z', [
            (0.00, 0.0), (.20, .05), (.42, -.04), (.68, .05), (.86, -.03), (1.00, 0.0),
        ])

        m.part('AuxArcOrigin' + tag, base, (ax, ay, zm))


# ---------------------------------------------------------------------------
# 4. Rear Tall Arched Capacitor Pylon, 5-Bar Battery Meter & Top Feed Pipe
# ---------------------------------------------------------------------------

def build_rear_capacitor_pylon(m, base):
    """Build tall rear arched battery pylon, 5 controllable charge bars & curved top conduit."""
    py = 1.62

    # 1. Flanking Heavy Arched Ceramic-White & Cobalt-Blue Structural Pylon Legs (Hero & 3-View!)
    base.box(DARK, (0.0, py, .60), (2.28, 1.32, .42), .08)
    for s in (-1, 1):
        # Tall vertical armored ceramic-white side pillar (z = 0.72..4.42)
        slab(base, BONE, (s * .92, py, 2.52), (.54, 1.24, 3.64), chamfer=.10, taper=(.90, .92))
        slab(base, TEAM, (s * .96, py - .52, 2.48), (.36, .26, 3.10), chamfer=.06, level=1)
        # Prominent Dark Vertical Slatted Heatsink Cooling Strip along outer flanks (Side & Hero!)
        base.box(DARK, (s * 1.20, py + .06, 2.46), (.16, .54, 3.12), .03)
        for k in range(14):
            base.box(STEEL, (s * 1.28, py + .06, 1.06 + k * .21), (.04, .38, .075), level=0)

    # 2. Upper Beveled Pylon Crown & Louvered Cooling Housing (z = 4.18..5.52; Detail middle right!)
    slab(base, BONE, (0.0, py + .04, 4.68), (2.10, 1.28, .92), chamfer=.18, taper=(.86, .88))
    slab(base, TEAM, (0.0, py + .04, 5.18), (1.68, 1.04, .44), chamfer=.14, taper=(.78, .82))
    # Front & Back dark slatted radiator louver vents on upper crown (Front & Back Views!)
    for sy_l in (py - .62, py + .68):
        base.box(DARK, (0.0, sy_l, 4.72), (.82, .12, .62), .03, level=1)
        for k in range(6):
            base.box(STEEL, (0.0, sy_l + (.065 if sy_l > py else -.065), 4.48 + k * .095),
                     (.64, .03, .038), level=0)
    # Top roof ventilation grille (Hero View!)
    base.box(DARK, (0.0, py + .04, 5.42), (.92, .56, .08), .02, level=1)
    for k in range(5):
        base.box(STEEL, (-.30 + k * .15, py + .04, 5.465), (.055, .42, .02), level=0)

    # Rear maintenance ladder & twin vertical pressure pipes on +Y back face (Back View!)
    for sx_p in (-.18, .18):
        base.rod(STEEL, (sx_p, py + .70, 3.30), (sx_p, py + .70, 4.22), .055, 8, .055, level=1)
    for sx_l in (.44, .64):
        base.rod(DARK, (sx_l, py + .68, 1.20), (sx_l, py + .68, 3.64), .028, 6, .028, level=1)
    for k in range(10):
        base.box(STEEL, (.54, py + .69, 1.38 + k * .23), (.20, .03, .028), level=0)

    # 3. Recessed Rear Cylindrical Battery Core with 5 DISCRETE HORIZONTAL CHARGE BARS!
    # Matches the stacked horizontal cyan glow bars in 'Trạm chứa điện (Energy Storage).jpg'!
    # Godot 4 toggles RearChargeBar1..5 (20%, 40%, 60%, 80%, 100%) -> all OFF at 0% energy!
    by_core = py - .28
    base.rod(DARK, (0.0, by_core, .76), (0.0, by_core, 4.02), .64, 14, .64)
    base.rod(INK, (0.0, by_core - .06, .96), (0.0, by_core - .06, 3.74), .58, 14, .58)
    for idx in range(1, 6):
        bz_bar = 1.24 + (idx - 1) * .48
        bar = m.part(f'RearChargeBar{idx}', base, (0.0, by_core, bz_bar))
        bar.rod(LAMP, (0.0, by_core - .08, bz_bar), (0.0, by_core - .08, bz_bar + .22),
                .605, 14, .605)
        bar.rod(ACCENT, (0.0, by_core - .08, bz_bar - .02), (0.0, by_core - .08, bz_bar + .24),
                .635, 14, .635, level=0)

    # 4. Thick Overhead Curved Power Feed Conduit linking Rear Pylon -> Main Tank Top Cap!
    # Matches Side View, Front View & Isometric Hero View!
    c_pts = [
        (0.0, py - .56, 4.04),
        (0.0, .42,      4.04),
        (0.0, .04,      4.00),
        (0.0, -.22,     3.84),
        (0.0, -.22,     3.64),
    ]
    for p0, p1 in zip(c_pts, c_pts[1:]):
        base.rod(STEEL, p0, p1, .145, 12, .145)
    # Pipe flange reinforcement rings along the overhead conduit
    for fx, fy, fz in ((0.0, .92, 4.04), (0.0, .38, 4.04), (0.0, -.22, 3.76)):
        base.rod(DARK, (fx, fy - .06, fz), (fx, fy + .06, fz), .175, 12, .175, level=1)


# ---------------------------------------------------------------------------
# Main Energy Storage Building Assembly
# ---------------------------------------------------------------------------

def build_energy_storage(lod):
    m = Model('EnergyStorage', 47, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_storage_base(m, base)
    build_main_energy_tank(m, base)
    build_auxiliary_capacitors(m, base)
    build_rear_capacitor_pylon(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='energy_storage',
        build_fn=build_energy_storage,
        theme=STORAGE_THEME,
        accent_cfg=ENERGY_GLASS,
        ref_image=REF_IMAGE,
        light_scale=3.0,
        cam_views=[('hero', (.64, -1, .54)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )