"""Standalone Economy Building: Power Plant (Nhà Máy Chế Tạo Điện / Fusion Generator).
Strictly aligned to 'nhà máy chế tạo điện 3d.png' & 'nhà máy chế tạo điện.png'.
Active Power-Generation Rig & VFX Architecture:
  - Hollow Cylindrical Translucent Glass Reactor Chamber ('ReactorGlass', BS_PowerPlasma)
    enclosing a bright pulsing 'CorePlasma' column & 4 jagged 3D electric arcs ('CoreArc1..4')
    that crackle rapidly during 'power_loop'.
  - 2 Massive Angled Ceramic-White & Cobalt-Blue Structural Buttress Legs cradling the domed
    reactor crown with twin upright antennas.
  - Right-Flank (+X) Twin 6-Ring Glowing Tesla Induction Coils ('CoilPulse1', 'CoilPulse2')
    with top arc markers ('TeslaCoil1Top', 'TeslaCoil2Top') & floor power conduits.
  - Left-Flank (-X) Twin Cylindrical Cooling Turbines with spinning recessed top exhaust fans
    ('CoolingFan1', 'CoolingFan2') & thermal vent markers ('ExhaustVent1', 'ExhaustVent2').
  - Animation clips (Strictly State-Driven):
      * 'idle_loop'  : offline/standby (fans stopped, zero arc snap, gentle antenna sway).
      * 'deploy'     : reactor startup spin-up.
      * 'power_loop' : active power generation (high-speed fans + rapid crackling arcs + coil pulse).
      * 'fold'       : reactor shutdown spin-down.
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

# Clean High-Tech Fusion Generator palette: ceramic white, cobalt blue, gunmetal & vivid cyan
POWER_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .56, .66),
    'bone': (.86, .90, .94),
    'team': (.05, .30, .86),
    'lamp': (.12, .96, 1.0),
}
# 4th material slot: radiant translucent cyan plasma glass for reactor cylinder & energy corona
POWER_PLASMA = {
    'name': 'BS_PowerPlasma',
    'color': (.20, .94, 1.0),
    'metal': .05,
    'rough': .06,
    'alpha': .30,
    'emission': 1.8,
}
REF_IMAGE = 'nhà máy chế tạo điện 3d.png'

# Dedicated continuous active power-generation loop
EXTRA_CLIPS = {
    'power_loop': (236, 48),
}


# ---------------------------------------------------------------------------
# Reusable Jagged Lightning Bolt & Hollow Glass Cylinder Helpers
# ---------------------------------------------------------------------------

def build_jagged_bolt(part, pts, r_core=.026, level=2):
    """Connect 3D points into a jagged high-voltage electric arc."""
    for p0, p1 in zip(pts, pts[1:]):
        part.rod(LAMP, p0, p1, r_core, 6, r_core * .88, level=level)


def build_hollow_glass_tube(part, cx, cy, z0, z1, radius, segs=14, wall_t=.026, level=2):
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
# 1. Octagonal Foundation Platform, Access Doors, Ladders & Deck Grilles
# ---------------------------------------------------------------------------

def build_power_base(base):
    """Build beveled octagonal generator platform, perimeter curbs, door, ladders & grilles."""
    # 1. Octagonal Foundation Plinth & Recessed Dark-Steel Deck Floor (radius ~2.84m, z=0..0.44)
    base.rod(DARK, (0.0, 0.0, .00), (0.0, 0.0, .20), 2.86, 8, 2.82)
    base.rod(BONE, (0.0, 0.0, .18), (0.0, 0.0, .42), 2.78, 8, 2.70)
    base.rod(STEEL, (0.0, 0.0, .38), (0.0, 0.0, .44), 2.46, 8, 2.44)

    # Low beveled white-and-blue perimeter curb walls + corner bumper blocks (Hero & 3-Views!)
    for k in range(8):
        ang = (k + .5) * (pi / 4)
        nx, ny = sin(ang), -cos(ang)
        rot_z = ang * 180.0 / pi
        px, py = nx * 2.48, ny * 2.48
        slab(base, BONE, (px, py, .52), (1.72, .26, .24), rot=(0, 0, rot_z), chamfer=.05)
        slab(base, TEAM, (px, py, .24), (1.64, .30, .12), rot=(0, 0, rot_z), chamfer=.02, level=1)
        if k in (1, 2, 5, 6):
            slab(base, LAMP, (nx * 2.63, ny * 2.63, .30), (.56, .04, .06),
                 rot=(0, 0, rot_z), level=0)

    # 2. Front (-Y) Armored Roll-Up Maintenance Shutter Door & Flanking Twin Ladders (Front View!)
    base.box(BONE, (0.0, -2.52, .42), (1.28, .44, .64), .06)
    base.box(TEAM, (0.0, -2.54, .44), (1.32, .20, .62), .04, level=1)
    base.box(DARK, (0.0, -2.72, .36), (.74, .14, .56), .02)
    for j in range(5):
        base.box(STEEL, (0.0, -2.79, .16 + j * .085), (.60, .04, .045), level=0)
    base.box(LAMP, (0.0, -2.76, .66), (.34, .03, .05), level=1)

    # Twin Front & Side Compact Maintenance Ladders climbing perimeter curb (Front & Hero Views!)
    for lx, ly, lrot in ((-1.02, -2.58, 0.0), (1.02, -2.58, 0.0),
                         (2.54, -1.04, 90.0), (2.54, 1.04, 90.0)):
        rad_l = lrot * pi / 180.0
        for s_r in (-.12, .12):
            rx = lx + s_r * cos(rad_l)
            ry = ly + s_r * sin(rad_l)
            base.rod(DARK, (rx, ry, .04), (rx, ry, .66), .024, 6, .024, level=1)
        for r_i in range(4):
            slab(base, STEEL, (lx, ly, .14 + r_i * .14), (.24, .04, .026),
                 rot=(0, 0, lrot), level=0)

    # Rear (+Y) Armored Auxiliary Hatch & Flanking Radiator Vents (Back View!)
    base.box(DARK, (0.0, 2.62, .34), (.82, .32, .52), .04)
    base.box(STEEL, (0.0, 2.76, .34), (.64, .08, .40), .02, level=1)
    for s in (-1, 1):
        base.box(DARK, (s * 1.48, 2.48, .38), (.52, .26, .36), .03, level=1)
        for j in range(4):
            base.box(STEEL, (s * 1.48, 2.61, .28 + j * .065), (.38, .03, .028), level=0)

    # Flush Metal Floor Grating Vents on Deck Floor (Hero View!)
    for gx, gy in ((0.0, -1.68), (0.0, 1.68), (-1.45, -1.35), (1.45, 1.35)):
        base.box(DARK, (gx, gy, .45), (.68, .44, .04), .015, level=1)
        for j in range(5):
            base.box(STEEL, (gx, gy - .14 + j * .07, .475), (.56, .03, .012), level=0)


# ---------------------------------------------------------------------------
# 2. Central Tall Plasma Reactor Core, Arched Buttresses & Domed Crown
# ---------------------------------------------------------------------------

def build_central_reactor(m, base):
    """Build central hollow glass reactor core, 4 crackling arcs, domed crown & 2 huge arched legs."""
    z_bot, z_top = 1.32, 3.68   # Inner hollow glass containment chamber span (height = 2.36m)
    zm = (z_bot + z_top) * .5

    # 1. Stepped Armored Lower Reactor Pedestal & Illuminated Cobalt Collar (z = 0.42..1.38)
    base.rod(DARK, (0.0, 0.0, .42), (0.0, 0.0, .72), 1.38, 16, 1.24)
    base.rod(TEAM, (0.0, 0.0, .68), (0.0, 0.0, .94), 1.22, 16, 1.12)
    base.rod(LAMP, (0.0, 0.0, .76), (0.0, 0.0, .86), 1.23, 16, 1.21)
    # 8 Dark Radial Dividers segmenting the glowing cyan lower ring (Hero & Front Views!)
    for k in range(8):
        ang = k * (pi / 4)
        slab(base, DARK, (1.22 * cos(ang), 1.22 * sin(ang), .81), (.18, .12, .22),
             rot=(0, 0, ang * 180 / pi + 90.0), chamfer=.02, level=1)
    base.rod(DARK, (0.0, 0.0, .92), (0.0, 0.0, 1.36), 1.06, 12, .94)
    base.rod(STEEL, (0.0, 0.0, 1.26), (0.0, 0.0, 1.38), .62, 12, .56, level=1)

    # 4 Heavy Diagonal Lower Reactor Clamp Brackets (Detail Breakdown top right!)
    for k in range(4):
        ang = (k + .5) * (pi / 2)
        rad = Vector((cos(ang), sin(ang), 0.0))
        rot_z = ang * 180.0 / pi + 90.0
        slab(base, STEEL, (rad.x * 1.04, rad.y * 1.04, 1.08), (.34, .46, .58),
             rot=(0, 0, rot_z), chamfer=.05)
        slab(base, DARK, (rad.x * 1.18, rad.y * 1.18, .76), (.38, .34, .42),
             rot=(0, 0, rot_z), chamfer=.04, level=1)

    # 2. Upper Heavy Clamping Ring & Domed Ceramic-White/Cobalt Reactor Crown (z = 3.64..5.45)
    base.rod(DARK, (0.0, 0.0, 3.64), (0.0, 0.0, 4.18), .96, 12, .94)
    base.rod(STEEL, (0.0, 0.0, 3.60), (0.0, 0.0, 3.70), .62, 12, .58, level=1)
    # 4 Armored clamp blocks around the upper dark containment ring
    for k in range(4):
        ang = (k + .5) * (pi / 2)
        rad = Vector((cos(ang), sin(ang), 0.0))
        rot_z = ang * 180.0 / pi + 90.0
        slab(base, STEEL, (rad.x * .96, rad.y * .96, 3.92), (.36, .22, .48),
             rot=(0, 0, rot_z), chamfer=.04, level=1)

    # Glowing Cyan Perimeter Band right beneath the Domed Crown (Front/Side/Back/Hero!)
    base.rod(DARK, (0.0, 0.0, 4.16), (0.0, 0.0, 4.38), 1.04, 16, 1.06)
    base.rod(LAMP, (0.0, 0.0, 4.24), (0.0, 0.0, 4.34), 1.07, 16, 1.07)
    for k in range(8):
        ang = k * (pi / 4)
        slab(base, DARK, (1.07 * cos(ang), 1.07 * sin(ang), 4.29), (.14, .09, .16),
             rot=(0, 0, ang * 180 / pi + 90.0), level=1)

    # Domed Ceramic-White Crown Cap with 4 Cobalt Slatted Ribs & 4 Glowing Square Windows!
    base.rod(BONE, (0.0, 0.0, 4.36), (0.0, 0.0, 4.88), 1.04, 12, .74)
    base.rod(DARK, (0.0, 0.0, 4.86), (0.0, 0.0, 5.02), .72, 12, .62)
    base.rod(LAMP, (0.0, 0.0, 4.94), (0.0, 0.0, 5.00), .66, 16, .66, level=1)
    base.rod(BONE, (0.0, 0.0, 4.98), (0.0, 0.0, 5.14), .58, 12, .46)
    base.rod(STEEL, (0.0, 0.0, 5.12), (0.0, 0.0, 5.22), .40, 12, .32, level=1)

    for k in range(4):
        # 4 Cardinal Cobalt-Blue Slatted Radiator Ribs (0°, 90°, 180°, 270°)
        ang = k * (pi / 2)
        rad = Vector((cos(ang), sin(ang), 0.0))
        rot_z = ang * 180.0 / pi + 90.0
        slab(base, TEAM, (rad.x * .90, rad.y * .90, 4.62), (.38, .26, .58),
             rot=(0, 0, rot_z), chamfer=.06)
        for j in range(4):
            slab(base, DARK, (rad.x * 1.02, rad.y * 1.02, 4.46 + j * .095),
                 (.24, .05, .04), rot=(0, 0, rot_z), level=0)
        # 4 Diagonal Glowing Cyan Square Roof Indicator Windows (45°, 135°, 225°, 315°)
        ang_d = (k + .5) * (pi / 2)
        rd = Vector((cos(ang_d), sin(ang_d), 0.0))
        rz_d = ang_d * 180.0 / pi + 90.0
        slab(base, DARK, (rd.x * .86, rd.y * .86, 4.64), (.28, .10, .24),
             rot=(0, 0, rz_d), chamfer=.02, level=1)
        slab(base, LAMP, (rd.x * .91, rd.y * .91, 4.64), (.18, .04, .15),
             rot=(0, 0, rz_d), level=0)

    # Twin Upright Comms/Lightning Antennas atop Crown (Front/Side/Back/Hero Views!)
    build_antenna(m, base, ( .24, .18, 5.12), height=1.18, label='0', beacon=True, sway_deg=3.0)
    build_antenna(m, base, ( .08, .28, 5.12), height=.66, label='1', beacon=False, sway_deg=2.5)

    # 3. TWO MASSIVE ANGLED CERAMIC-WHITE & COBALT ARCHED BUTTRESS LEGS (Left -X & Right +X!)
    # Matches Front View, Back View & Hero Isometric silhouette!
    for s in (-1, 1):
        p_foot = Vector((s * 1.98, 0.0, .44))
        p_low  = Vector((s * 2.02, 0.0, 1.38))
        p_knee = Vector((s * 1.48, 0.0, 3.68))
        p_top  = Vector((s * .96,  0.0, 4.02))

        # Heavy ground anchor shoe bolted onto deck perimeter
        base.box(BONE, (s * 1.98, 0.0, .62), (.64, .76, .42), .08)
        base.box(TEAM, (s * 1.98, 0.0, .86), (.48, .54, .34), .05)
        base.box(DARK, (s * 1.98, 0.0, .46), (.72, .84, .16), .04, level=1)

        # Lower vertical-angled leg segment (p_foot -> p_low -> p_knee)
        e1, e2, e3 = ortho_basis(p_knee - p_low, Vector((0, 1, 0)))
        l_mid = (p_knee - p_low).length
        oriented_prism(base, BONE, (p_low + p_knee) * .5, e1, e2, e3,
                       [(-l_mid * .50, .46, .42), (l_mid * .50, .42, .38)], chamfer_ratio=.14)
        # Cobalt-blue recessed inner armor stripe running along the leg boom
        oriented_prism(base, TEAM, (p_low + p_knee) * .5 + Vector((s * .06, 0.0, 0.0)), e1, e2, e3,
                       [(-l_mid * .46, .34, .46), (l_mid * .46, .30, .42)], chamfer_ratio=.10, level=1)
        # Vertical lower shin pillar (p_foot -> p_low)
        base.box(BONE, (s * 2.00, 0.0, .98), (.46, .44, .92), .06)
        base.box(TEAM, (s * 2.04, 0.0, 1.02), (.36, .48, .72), .04, level=1)

        # Upper shoulder knee joint drum & inward bridge linking directly into upper reactor ring!
        base.rod(DARK, (p_knee.x, -.26, p_knee.z), (p_knee.x, .26, p_knee.z), .24, 12, .24)
        base.rod(STEEL, (p_knee.x, -.29, p_knee.z), (p_knee.x, .29, p_knee.z), .14, 10, .14, level=1)
        e1, e2, e3 = ortho_basis(p_top - p_knee, Vector((0, 1, 0)))
        l_top = (p_top - p_knee).length
        oriented_prism(base, BONE, (p_knee + p_top) * .5, e1, e2, e3,
                       [(-l_top * .50, .38, .38), (l_top * .50, .36, .44)], chamfer_ratio=.14)
        # Inner dark diagonal reinforcement strut under the shoulder arch
        base.rod(DARK, tuple(p_knee - Vector((s * .06, 0, .28))),
                 tuple(Vector((s * .96, 0.0, 3.72))), .11, 8, .10, level=1)

    # 4. Compact Front (-Y) & Back (+Y) Slim Vertical Tension Rails (leaves glass 90% unobstructed!)
    for sy in (-1, 1):
        base.box(BONE, (0.0, sy * .84, 1.38), (.34, .22, .62), .04, level=1)
        base.box(BONE, (0.0, sy * .84, 3.68), (.34, .22, .62), .04, level=1)
        base.box(DARK, (0.0, sy * .82, zm), (.20, .14, 2.02), .03, level=1)
        base.box(STEEL, (0.0, sy * .86, zm), (.10, .06, 1.94), .01, level=0)

    # 5. HOLLOW CYLINDRICAL TRANSLUCENT GLASS REACTOR CHAMBER ('ReactorGlass')
    glass = m.part('ReactorGlass', base, (0.0, 0.0, zm))
    build_hollow_glass_tube(glass, 0.0, 0.0, z_bot, z_top, radius=.74, segs=14, wall_t=.026)

    # 6. CENTRAL PULSING PLASMA CORE ('CorePlasma') & 4 JAGGED LIGHTNING ARCS ('CoreArc1..4')!
    core = m.part('CorePlasma', base, (0.0, 0.0, zm))
    core.rod(ACCENT, (0.0, 0.0, z_bot + .04), (0.0, 0.0, z_top - .04), .40, 12, .40)
    core.rod(LAMP, (0.0, 0.0, z_bot + .08), (0.0, 0.0, z_top - .08), .16, 10, .16)
    orb(core, LAMP, (0.0, 0.0, z_bot + .16), .28, 10)
    orb(core, LAMP, (0.0, 0.0, z_top - .16), .24, 10, level=1)

    core.motion('deploy', 'z', [(0.00, -.12), (.75, 0.0), (1.00, 0.0)])
    core.motion('fold', 'z', [(0.00, 0.0), (.75, -.12), (1.00, -.12)])
    core.motion('power_loop', 'z', [
        (0.00, 0.0), (.25, .05), (.50, -.04), (.75, .05), (1.00, 0.0),
    ])

    arc_paths = [
        [(0.0, 0.0, 1.38), (-.18, -.20, 1.84), (.22, -.24, 2.34),
         (-.24, -.14, 2.86), (.16, -.20, 3.28), (0.0, 0.0, 3.62)],
        [(0.0, 0.0, 1.38), (.22, .16, 1.88), (-.20, .24, 2.38),
         (.24, .12, 2.90), (-.16, .20, 3.32), (0.0, 0.0, 3.62)],
        [(-.44, -.12, 1.56), (-.10, -.36, 2.04), (.32, -.14, 2.52),
         (.10, .34, 3.00), (.42, .10, 3.46)],
        [( .44, -.14, 1.60), ( .12, .34, 2.08), (-.34, .14, 2.56),
         (-.10, -.34, 3.04), (-.42, -.08, 3.48)],
    ]
    for idx, pts in enumerate(arc_paths, start=1):
        s_dir = 1 if idx % 2 == 1 else -1
        arc = m.part(f'CoreArc{idx}', base, (0.0, 0.0, zm))
        build_jagged_bolt(arc, pts, r_core=.028 if idx <= 2 else .022, level=2 if idx <= 2 else 1)

        arc.motion('deploy', 'rz', [(k / 12, 360.0 * s_dir * k / 12) for k in range(13)])
        arc.motion('fold', 'rz', [(0.00, 0.0), (.60, 180.0 * s_dir), (1.00, 220.0 * s_dir)])
        # Rapid high-voltage snapping electricity in 'power_loop'!
        arc.motion('power_loop', 'rz', [
            (0.00, 0.0), (.12, 72.0 * s_dir), (.24, -42.0 * s_dir), (.38, 148.0 * s_dir),
            (.52, 218.0 * s_dir), (.66, 122.0 * s_dir), (.80, 296.0 * s_dir),
            (.92, 334.0 * s_dir), (1.00, 360.0 * s_dir),
        ])
        arc.motion('power_loop', 'z', [
            (0.00, 0.0), (.16, .06 * s_dir), (.32, -.05 * s_dir), (.48, .07 * s_dir),
            (.64, -.06 * s_dir), (.82, .05 * s_dir), (1.00, 0.0),
        ])

    # Godot Reference Markers for Procedural Reactor Lightning!
    m.part('CoreArcBottom', base, (0.0, 0.0, 1.40))
    m.part('CoreArcCenter', base, (0.0, 0.0, zm))
    m.part('CoreArcTop', base, (0.0, 0.0, 3.60))


# ---------------------------------------------------------------------------
# 3. Right-Flank Twin 6-Ring Tesla Induction Coils (Detail middle right!)
# ---------------------------------------------------------------------------

def build_twin_tesla_coils(m, base):
    """Build 2 side-by-side 6-ring glowing cyan Tesla coils on Right Flank (+X, y = ±0.56)."""
    for idx, sy_c in (('1', -.56), ('2', .56)):
        cx = 2.18
        # Stepped dark-steel & cobalt armored pedestal block (Detail middle right!)
        base.box(DARK, (cx, sy_c, .56), (.72, .74, .34), .05)
        base.box(TEAM, (cx, sy_c, .68), (.66, .68, .22), .04, level=1)
        base.box(STEEL, (cx, sy_c, .80), (.50, .52, .10), .03, level=1)
        # Central dark induction core spindle
        base.rod(DARK, (cx, sy_c, .84), (cx, sy_c, 1.88), .14, 10, .14)

        # Pulsing 6-Ring Glowing Cyan Tesla Coil Stack ('CoilPulse1/2')!
        coil = m.part(f'CoilPulse{idx}', base, (cx, sy_c, 1.38))
        for k in range(6):
            cz = .94 + k * .145
            coil.rod(LAMP, (cx, sy_c, cz), (cx, sy_c, cz + .085), .27, 14, .27)
            coil.rod(ACCENT, (cx, sy_c, cz - .01), (cx, sy_c, cz + .095), .30, 14, .30, level=0)
        # Top insulated cap with glowing cyan dome apex
        coil.rod(DARK, (cx, sy_c, 1.84), (cx, sy_c, 1.94), .24, 12, .22)
        coil.rod(LAMP, (cx, sy_c, 1.92), (cx, sy_c, 1.98), .17, 12, .15)

        ph = .06 if idx == '1' else .32
        coil.motion('power_loop', 'z', [
            (0.00, 0.0), (ph, 0.0), (ph + .18, .035), (ph + .38, -.02),
            (ph + .56, .035), (1.00, 0.0),
        ])

        # Curved floor power conduit linking each Tesla coil pedestal into central reactor base!
        base.rod(STEEL, (cx - .32, sy_c, .60), (1.28, sy_c * .78, .60), .075, 8, .075)
        base.rod(DARK, (1.28, sy_c * .78, .60), (1.16, sy_c * .62, .74), .082, 8, .082, level=1)

        m.part(f'TeslaCoil{idx}Top', base, (cx, sy_c, 2.02))


# ---------------------------------------------------------------------------
# 4. Left-Flank Twin Cylindrical Cooling Turbines (Detail bottom right!)
# ---------------------------------------------------------------------------

def build_twin_cooling_turbines(m, base):
    """Build 2 side-by-side cooling silos on Left Flank (-X, y = ±0.56) with spinning fans!"""
    for idx, sy_t, spin_dir in (('1', -.56, 1), ('2', .56, -1)):
        tx = -2.18
        # Foundation pad + cylindrical ceramic-white tank body + cobalt collar band
        base.box(DARK, (tx, sy_t, .46), (.84, .84, .18), .06)
        base.rod(BONE, (tx, sy_t, .52), (tx, sy_t, 1.56), .42, 14, .42)
        base.rod(TEAM, (tx, sy_t, 1.24), (tx, sy_t, 1.38), .44, 14, .44)
        base.rod(BONE, (tx, sy_t, 1.54), (tx, sy_t, 1.72), .42, 14, .34)
        # Hollow recessed top exhaust cowling rim (8 segments framing the spinning cyan fan!)
        n_c = 8
        r_c = .30
        sw = 2.0 * r_c * sin(pi / n_c) * 1.12
        for k in range(n_c):
            ang = k * (2 * pi / n_c)
            slab(base, DARK, (tx + r_c * cos(ang), sy_t + r_c * sin(ang), 1.74),
                 (sw, .08, .12), rot=(0, 0, ang * 180 / pi + 90.0))
        # Glowing cyan thermal exhaust well floor beneath the spinning fan blades!
        base.rod(LAMP, (tx, sy_t, 1.60), (tx, sy_t, 1.66), .26, 12, .26)

        # Spinning 6-Blade Cooling Exhaust Fan ('CoolingFan1/2') inside open top vent!
        fan = m.part(f'CoolingFan{idx}', base, (tx, sy_t, 1.70))
        fan.rod(DARK, (tx, sy_t, 1.66), (tx, sy_t, 1.75), .075, 8, .060)
        for k in range(6):
            ang = k * (2 * pi / 6)
            slab(fan, STEEL, (tx + .15 * cos(ang), sy_t + .15 * sin(ang), 1.71),
                 (.18, .055, .022), rot=(18, 0, ang * 180 / pi))

        # Startup spin-up ('deploy'), high-speed continuous ('power_loop') & spin-down ('fold')!
        fan.motion('deploy', 'rz', [
            (0.00, 0.0), (.30, 120.0 * spin_dir), (.65, 420.0 * spin_dir), (1.00, 720.0 * spin_dir),
        ])
        fan.motion('power_loop', 'rz', [(k / 24, 1080.0 * spin_dir * k / 24) for k in range(25)])
        fan.motion('fold', 'rz', [
            (0.00, 0.0), (.40, 320.0 * spin_dir), (.78, 500.0 * spin_dir), (1.00, 540.0 * spin_dir),
        ])

        # Curved intake/return coolant pipes connecting turbine silo to central reactor & deck!
        base.rod(STEEL, (tx + .38, sy_t, 1.04), (-1.22, sy_t * .78, 1.04), .082, 8, .082)
        base.rod(DARK, (-1.22, sy_t * .78, 1.04), (-1.12, sy_t * .62, .74), .088, 8, .088, level=1)
        base.rod(STEEL, (tx - .38, sy_t, .94), (tx - .52, sy_t, .94), .052, 6, .052, level=1)
        base.rod(STEEL, (tx - .52, sy_t, .94), (tx - .52, sy_t, .46), .052, 6, .052, level=1)

        m.part(f'ExhaustVent{idx}', base, (tx, sy_t, 1.82))


# ---------------------------------------------------------------------------
# Main Power Plant Assembly
# ---------------------------------------------------------------------------

def build_power_plant(lod):
    m = Model('PowerPlant', 52, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_power_base(base)
    build_central_reactor(m, base)
    build_twin_tesla_coils(m, base)
    build_twin_cooling_turbines(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='power_plant',
        build_fn=build_power_plant,
        theme=POWER_THEME,
        accent_cfg=POWER_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.2,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )