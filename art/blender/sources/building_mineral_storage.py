"""Standalone Economy Building: Mineral Storage (Trạm Chứa Khoáng Sản).
Strictly aligned to 'Trạm chứa khoáng sản (Mineral Storage).jpg' & '3d.png'.
Proportional Live-Stockpile & Overflow Visual System (0% Empty -> 100% Full / Overflow):
  - 6 discrete stacked level-gauge bar tiers ('LevelBar1' .. 'LevelBar6') synchronized
    across all 3 cylindrical mineral silos (SiloFL, SiloRL, SiloR) + vault bunker lights:
      * 0% minerals: hide LevelBar1..6 -> recessed dark gauge slots look completely empty.
      * 1%..99%    : light up LevelBar1..6 proportionally (~16.6% per bar) in bright cyan.
      * 100% FULL  : all 6 bars active + switch to pulsing amber/orange overflow warning!
  - 4 progressive physical ore-crate tiers ('CrateTier1' .. 'CrateTier4') populating the
    front-right yard & rear loading bay every 25% of capacity.
  - Dedicated 'OverflowAlert' beacons (4th material BS_OverflowAlert, amber-orange glow)
    concealed inside silo/cupola crowns at rest and popping out to flash in 'overflow_loop'.
  - Animation clips:
      * 'idle_loop'     : calm standby (passive radar scan only; zero crane/belt/overflow).
      * 'fill_loop'     : active ore intake (hoist crane + conveyor ore block moving).
      * 'overflow_loop' : 100% full/overflowing alert (amber beacons pop & flash, bars pulse).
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

# Heavy Industrial Mineral Depot palette: ceramic white, cobalt blue, gunmetal & cyan LEDs
MINERAL_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .56, .66),
    'bone': (.86, .90, .94),
    'team': (.05, .30, .86),
    'lamp': (.08, .95, 1.0),
}
# 4th material slot: vivid amber-orange emissive for hazard rails, warning decals & 100% overflow beacons
OVERFLOW_ALERT = {
    'name': 'BS_OverflowAlert',
    'color': (1.0, .62, .08),
    'metal': .10,
    'rough': .22,
    'alpha': 1.0,
    'emission': 3.4,
}
REF_IMAGE = 'Trạm chứa khoáng sản (Mineral Storage) 3d.png'

# Dedicated state-driven loops for active filling vs 100% overflow alert
EXTRA_CLIPS = {
    'fill_loop': (236, 48),
    'overflow_loop': (292, 36),
}


# ---------------------------------------------------------------------------
# Reusable Industrial Mineral Cargo Container (Detail Breakdown bottom right!)
# ---------------------------------------------------------------------------

def build_mineral_crate(part, cx, cy, z0, length=.92, width=.52, height=.46, yaw_deg=0.0):
    """Build a ribbed steel-and-blue mineral shipping container resting at z = z0."""
    zm = z0 + height * .5
    slab(part, STEEL, (cx, cy, zm), (width, length, height), rot=(0, 0, yaw_deg), chamfer=.035)
    # 2 bold cobalt-blue structural reinforcement bands wrapping the container
    for dy_b in (-length * .26, length * .26):
        rad = yaw_deg * pi / 180.0
        bx = cx - dy_b * sin(rad)
        by = cy + dy_b * cos(rad)
        slab(part, TEAM, (bx, by, zm), (width + .035, .11, height + .03),
             rot=(0, 0, yaw_deg), chamfer=.02, level=1)
    # Corner protective armor bumpers & glowing cyan front charge indicator LEDs
    for dy_e in (-length * .46, length * .46):
        rad = yaw_deg * pi / 180.0
        ex = cx - dy_e * sin(rad)
        ey = cy + dy_e * cos(rad)
        slab(part, DARK, (ex, ey, zm), (width + .02, .08, height + .02),
             rot=(0, 0, yaw_deg), chamfer=.02, level=1)
    # Cyan status indicator pair on front (-Y) endcap
    rad = yaw_deg * pi / 180.0
    fx = cx + (length * .505) * sin(rad)
    fy = cy - (length * .505) * cos(rad)
    slab(part, LAMP, (fx, fy, zm), (width * .32, .025, height * .26),
         rot=(0, 0, yaw_deg), level=0)


# ---------------------------------------------------------------------------
# 1. Foundation Slab, Rear Main Processing Hall, Cupola, Radar & Hoist Crane
# ---------------------------------------------------------------------------

def build_foundation_and_rear_hall(m, base, ovf):
    """Build beveled depot foundation, rear hall with open bay, cupola, radar & hoist."""
    # 1. Beveled Dark-Steel & Armored Concrete Foundation Slab (5.8m x 5.8m, z=0.0..0.28)
    slab(base, DARK, (0.0, 0.0, .12), (5.84, 5.76, .24), chamfer=.34)
    slab(base, STEEL, (0.0, 0.0, .25), (5.52, 5.44, .06), chamfer=.28)

    # 2. Rear Main Processing Hall with Open Right-Side Loading Bay (y = +0.88..+2.64)
    # Left-Center Solid Hall Block (x = -1.62..+0.56, z = 0.28..2.46)
    base.box(BONE, (-.53, 1.76, 1.37), (2.18, 1.76, 2.18), .14)
    base.box(TEAM, (-.53, .92, 1.38), (2.24, .18, 2.12), .06, level=1)
    base.box(TEAM, (-.53, 2.58, 1.38), (2.24, .18, 2.12), .06, level=1)
    base.box(DARK, (-.53, 1.76, 2.48), (1.96, 1.54, .08), .04, level=1)

    # Rear-Right Back Wall & Upper Bridge Roof enclosing the Open Loading Bay (x = +0.56..+1.84)
    base.box(BONE, (1.20, 2.38, 1.37), (1.28, .52, 2.18), .10)
    base.box(BONE, (1.20, 1.76, 2.10), (1.28, 1.76, .72), .10)
    base.box(TEAM, (1.82, 1.76, 1.38), (.16, 1.76, 2.10), .05)  # Outer right arch frame
    base.box(TEAM, (1.20, .92, 2.10), (1.32, .16, .68), .04, level=1)
    # Dark interior walls of the open loading bay (x = 0.58..1.72, y = 0.90..2.12, z = 0.28..1.72)
    base.box(INK, (1.16, 2.10, 1.00), (1.12, .08, 1.42), .02)
    base.box(LAMP, (1.16, 1.48, 1.72), (.88, 1.02, .04), level=0)  # Overhead bay light!

    # Diagonal External Maintenance Ladder climbing Front-Right Face of Rear Hall (Hero View!)
    for dx_l in (-.14, .14):
        base.rod(STEEL, (.48 + dx_l, .72, .30), (.48 + dx_l, .88, 2.46), .028, 6, .028, level=1)
    for k in range(9):
        lz = .48 + k * .23
        ly = .73 + k * .017
        base.box(DARK, (.48, ly, lz), (.28, .04, .032), level=0)
    # Compact white rooftop electrical junction unit on right roof corner (Hero & Back Views!)
    base.box(BONE, (1.18, 1.36, 2.66), (.44, .44, .34), .05, level=1)
    base.box(DARK, (1.18, 1.14, 2.66), (.28, .06, .20), .02, level=0)

    # 3. Octagonal Control Cupola atop Rear Hall (x = -0.15, y = +1.76, z = 2.48..3.94)
    cx, cy = -.15, 1.76
    base.rod(DARK, (cx, cy, 2.46), (cx, cy, 2.82), .92, 8, .86)
    # Front & Back twin vertical glowing cyan cupola collar slits (Hero & 3-Views!)
    for sy_c in (cy - .86, cy + .86):
        for dx_s in (-.08, .08):
            base.box(LAMP, (cx + dx_s, sy_c, 2.65), (.045, .04, .22), level=1)

    # Faceted Ceramic-White Octagonal Dome + Cobalt Wrap Band + Roof Radiator Grille
    base.rod(BONE, (cx, cy, 2.80), (cx, cy, 3.62), .90, 8, .86)
    base.rod(TEAM, (cx, cy, 2.94), (cx, cy, 3.12), .93, 8, .92)
    base.rod(BONE, (cx, cy, 3.58), (cx, cy, 3.92), .86, 8, .66)
    base.box(DARK, (cx, cy, 3.93), (.66, .66, .06), .03, level=1)
    for k in range(5):
        base.box(STEEL, (cx, cy - .22 + k * .11, 3.97), (.50, .045, .02), level=0)

    # Front & Side armored cupola intake vents (Front & Side Views!)
    for sx_v, sy_v, rz_v in ((0.0, -.86, 0.0), (-.86, 0.0, 90.0), (.86, 0.0, 90.0)):
        slab(base, TEAM, (cx + sx_v, cy + sy_v, 3.38), (.46, .16, .48), rot=(0, 0, rz_v), chamfer=.03, level=1)
        slab(base, DARK, (cx + sx_v * 1.06, cy + sy_v * 1.06, 3.38), (.34, .08, .36),
             rot=(0, 0, rz_v), chamfer=.02, level=1)
        for k in range(4):
            slab(base, STEEL, (cx + sx_v * 1.11, cy + sy_v * 1.11, 3.26 + k * .072),
                 (.24, .03, .028), rot=(0, 0, rz_v), level=0)

    # Twin Heavy Curved Industrial Pressure Pipes flanking Cupola down into Hall Roof!
    for s in (-1, 1):
        p_pipe = [
            (cx + s * .84, cy, 3.28),
            (cx + s * 1.24, cy, 3.24),
            (cx + s * 1.28, cy, 2.48),
        ]
        for p0, p1 in zip(p_pipe, p_pipe[1:]):
            base.rod(STEEL, p0, p1, .115, 10, .115)
        base.rod(DARK, (cx + s * 1.28, cy, 2.44), (cx + s * 1.28, cy, 2.60), .15, 10, .15, level=1)
    # Front twin parallel pipes descending onto right hall roof (Hero View!)
    for dx_p in (.32, .54):
        base.rod(STEEL, (cx + dx_p, cy - .78, 3.16), (cx + dx_p, cy - .96, 3.04), .09, 8, .09, level=1)
        base.rod(STEEL, (cx + dx_p, cy - .96, 3.04), (cx + dx_p, cy - .96, 2.48), .09, 8, .09, level=1)

    # 4. Rotating Parabolic Radar Dish & Twin Comms Antennas atop Cupola!
    rx, ry, rz = cx - .44, cy - .16, 3.92
    base.rod(DARK, (rx, ry, rz - .04), (rx, ry, rz + .10), .14, 10, .12)
    dish = m.part('RadarDish', base, (rx, ry, rz + .08))
    dish.rod(STEEL, (rx, ry, rz + .06), (rx, ry, rz + .28), .048, 8, .040)
    dish.rod(DARK, (rx, ry + .06, rz + .34), (rx, ry - .02, rz + .42), .07, 12, .28)
    dish.rod(BONE, (rx, ry - .02, rz + .42), (rx, ry - .14, rz + .52), .30, 12, .26)
    dish.rod(SILVER, (rx, ry - .02, rz + .42), (rx, ry - .08, rz + .47), .23, 12, .21, level=1)
    dish.rod(LAMP, (rx, ry - .26, rz + .62), (rx, ry - .29, rz + .65), .030, 6, .018, level=0)

    for clip, turns in (('idle_loop', 1), ('fill_loop', 2), ('overflow_loop', 2)):
        dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * k / 24) for k in range(25)])

    # Twin upright comms antennas on cupola top-right
    build_antenna(m, base, (cx + .26, cy - .08, 3.92), height=.88, label='0', beacon=True, sway_deg=3.0)
    build_antenna(m, base, (cx + .42, cy + .08, 3.92), height=.52, label='1', beacon=False, sway_deg=2.5)

    # Cupola Overflow Alert Beacon Ring (tucked inside cupola roof at z=3.74 -> pops up +0.24m!)
    ovf.rod(ACCENT, (cx, cy, 3.74), (cx, cy, 3.88), .44, 12, .40)
    orb(ovf, ACCENT, (cx, cy, 3.90), .14, 10)

    # 5. Projecting Overhead Hoist Crane over Right Loading Bay ('HoistTrolley' -> 'HoistHook')!
    # Projects from Rear Hall right edge (x = +1.35 -> +2.48, y = +1.28, z = 2.26; Front/Side/Hero!)
    base.box(DARK, (1.88, 1.28, 2.26), (1.28, .18, .18), .025)
    base.box(STEEL, (1.88, 1.28, 2.34), (1.26, .22, .05), .01, level=1)
    # Diagonal under-brace strut supporting the cantilevered I-beam
    base.rod(STEEL, (1.82, 1.28, 1.84), (2.28, 1.28, 2.22), .045, 6, .042, level=1)

    trolley = m.part('HoistTrolley', base, (2.34, 1.28, 2.16))
    trolley.box(DARK, (2.34, 1.28, 2.14), (.22, .24, .14), .02)
    trolley.box(TEAM, (2.34, 1.28, 2.14), (.14, .26, .08), .01, level=1)

    hook = m.part('HoistHook', trolley, (2.34, 1.28, 2.08))
    hook.rod(SILVER, (2.34, 1.28, 2.08), (2.34, 1.28, 1.54), .022, 6, .022)
    hook.box(DARK, (2.34, 1.28, 1.50), (.12, .12, .14), .02, level=1)
    hook.rod(STEEL, (2.34, 1.28, 1.44), (2.34, 1.28, 1.32), .036, 6, .016, level=1)

    # Active hoist handling ONLY in 'fill_loop' (completely still in idle_loop & overflow_loop!)
    trolley.motion('fill_loop', 'x', [
        (0.00, 0.0), (.20, -.68), (.45, -.68), (.72, 0.0), (1.00, 0.0),
    ])
    hook.motion('fill_loop', 'z', [
        (0.00, 0.0), (.12, .22), (.32, -.28), (.52, .18), (.76, -.16), (1.00, 0.0),
    ])
    m.part('OverflowBeaconOrigin', base, (cx, cy, 4.10))


# ---------------------------------------------------------------------------
# 2. The Ribbed Vault Bunker (Front-Center-Left; Detail Breakdown top right!)
# ---------------------------------------------------------------------------

def build_ribbed_vault_bunker(m, base, level_bars, ovf):
    """Build heavy ribbed mineral vault bunker with armored blast door & curved side pipes."""
    vx, vy = -.55, -.74  # Spans y = -2.26 .. +0.78 (joins seamlessly into Rear Hall!)

    # 1. Core Vault Body with Beveled Roof Shoulders (z = 0.28..2.12)
    base.box(DARK, (vx, vy, .50), (1.84, 3.04, .44), .06)
    base.box(BONE, (vx, vy, 1.16), (1.76, 2.96, 1.22), .10)
    slab(base, BONE, (vx, vy, 1.88), (1.74, 2.94, .46), chamfer=.26, taper=(.72, .96))
    # Rear heavy vertical reinforcement pipes on back face (+Y) matching BACK VIEW
    for sx in (-.40, .40):
        base.rod(STEEL, (vx + sx, 2.66, .30), (vx + sx, 2.66, 1.44), .11, 8, .11, level=1)

    # 2. Three Bold Cobalt-Blue & Dark-Steel Vault Arch Ribs wrapping over the Bunker!
    for ry_a in (-1.42, -.42, .42):
        base.box(TEAM, (vx, ry_a, 1.20), (1.88, .32, 1.36), .06)
        slab(base, TEAM, (vx, ry_a, 1.92), (1.86, .34, .48), chamfer=.28, taper=(.72, .92))
        base.box(DARK, (vx, ry_a, .48), (1.96, .38, .40), .05, level=1)

    # Diagonal Glowing Cyan Shoulder Status Strips linked to LevelBar2 / LevelBar4 / LevelBar6!
    for idx_b, ry_s in ((1, -1.86), (3, -.92), (5, .02)):
        for s in (-1, 1):
            slab(level_bars[idx_b], LAMP, (vx + s * .76, ry_s, 1.88), (.07, .42, .08),
                 rot=(0, s * 36, 0), level=1)

    # 3. Heavy Octagonal Armored Front Vault Portal & Blast Door (y = -2.26; Front & Hero!)
    fy = -2.22
    # Thick ceramic-white portal frame bevel
    base.box(BONE, (vx, fy, 1.18), (1.82, .34, 1.44), .10)
    slab(base, BONE, (vx, fy, 1.92), (1.78, .34, .46), chamfer=.28, taper=(.72, .94))
    # Recessed Heavy Armored Blast Door Slab with Cross-Braces & Glowing Cyan Hex Lock!
    base.box(DARK, (vx, fy - .14, 1.12), (1.32, .16, 1.34), .08)
    base.box(STEEL, (vx, fy - .20, 1.12), (1.14, .10, 1.18), .06)
    base.box(DARK, (vx, fy - .24, 1.12), (1.06, .06, .16), .02, level=1)
    base.box(DARK, (vx, fy - .24, 1.12), (.16, .06, 1.10), .02, level=1)
    # Central glowing cyan vault lock core (Front & Hero Views!)
    base.box(DARK, (vx, fy - .26, 1.12), (.34, .08, .34), .06, level=1)
    base.box(LAMP, (vx, fy - .30, 1.12), (.18, .04, .18), .04)
    # Vault door hydraulic locking mechanism pipes on left side of door (Detail top right!)
    base.rod(SILVER, (vx - .48, fy - .24, 1.06), (vx - .48, fy - .24, 1.54), .036, 6, .036, level=1)
    base.rod(SILVER, (vx - .48, fy - .24, 1.54), (vx - .14, fy - .24, 1.66), .036, 6, .036, level=1)

    # Sloped Entry Ramp in front of Vault Door with Amber-Orange Hazard Edge Stripes!
    slab(base, STEEL, (vx, fy - .34, .34), (1.16, .48, .16), rot=(18, 0, 0), chamfer=.02)
    for s in (-1, 1):
        for k in range(3):
            slab(base, ACCENT, (vx + s * .54, fy - .22 - k * .11, .41 - k * .035),
                 (.09, .055, .04), rot=(18, 0, 0), level=1)

    # Curved Glowing Cyan-Lit Feeder Conduits connecting Vault Right Flank -> Crate Pad!
    for dy_c in (-1.62, -1.24):
        base.rod(STEEL, (vx + .92, dy_c, .48), (vx + 1.24, dy_c, .48), .065, 8, .065, level=1)
        base.rod(LAMP, (vx + 1.02, dy_c, .53), (vx + 1.18, dy_c, .53), .025, 6, .025, level=0)

    # Vault Bunker Overflow Warning Bar (tucked inside roof arch at z=1.96 -> pops up +0.24m!)
    ovf.box(ACCENT, (vx, -1.96, 1.96), (.84, .16, .12), .03)


# ---------------------------------------------------------------------------
# 3. Three Cylindrical Mineral Silos & 6-Tier Proportional Level Bars!
# ---------------------------------------------------------------------------

def build_mineral_silos_and_level_bars(base, level_bars, ovf):
    """Build 3 cylindrical mineral silos (SiloFL, SiloRL, SiloR) with 6 stacked level bars!"""
    # (cx, cy, radius, height, chute_dir, gauge_angle_deg)
    # gauge_angle_deg = 0 -> faces -Y (Front); -90 -> faces -X; +90 -> faces +X
    silo_specs = [
        (-2.14, -1.58, .66, 2.54, 'front', 0.0),    # Front-Left Silo (Hero & Front!)
        (-2.14,   .26, .68, 2.74, 'none',  -25.0),  # Rear-Left Silo (Hero & Side!)
        ( 2.22,   .28, .58, 1.88, 'right', 0.0),    # Right-Flank Compact Silo (Hero & Back!)
    ]

    for sx, sy, rad, h_silo, chute_dir, g_deg in silo_specs:
        z0 = .28
        z_top = z0 + h_silo

        # 1. Stepped Dark Base Plinth & Octagonal Ceramic-White Silo Drum
        base.rod(DARK, (sx, sy, z0), (sx, sy, z0 + .28), rad + .06, 8, rad + .02)
        base.rod(BONE, (sx, sy, z0 + .24), (sx, sy, z_top - .18), rad, 8, rad)
        # Bold Cobalt-Blue Lower & Upper Horizontal Collar Bands (Detail middle right!)
        base.rod(TEAM, (sx, sy, z0 + .44), (sx, sy, z0 + .64), rad + .035, 8, rad + .035)
        base.rod(TEAM, (sx, sy, z_top - .52), (sx, sy, z_top - .34), rad + .035, 8, rad + .035)
        # Beveled Ceramic-White Top Cap & Recessed Dark Vent Hat
        base.rod(BONE, (sx, sy, z_top - .20), (sx, sy, z_top), rad, 8, rad * .82)
        base.rod(DARK, (sx, sy, z_top - .02), (sx, sy, z_top + .06), rad * .48, 8, rad * .44, level=1)

        # 4 Cobalt-Blue Vertical Structural Corner Buttresses around Silo Perimeter!
        for k in range(4):
            ang = (k + .5) * (pi / 2)
            px = sx + (rad - .02) * cos(ang)
            py = sy + (rad - .02) * sin(ang)
            slab(base, TEAM, (px, py, z_top - .26), (.16, .16, .44),
                 rot=(0, 0, ang * 180 / pi + 45.0), chamfer=.02, level=1)

        # Vertical Steel Maintenance Ladder on Outer Silo Side (Detail Breakdown!)
        lad_x = sx + (rad + .04 if sx < 0 else -(rad + .04))
        for dy_l in (-.09, .09):
            base.rod(DARK, (lad_x, sy + dy_l, z0 + .30), (lad_x, sy + dy_l, z_top - .22),
                     .020, 6, .020, level=1)
        n_rungs = max(5, int(h_silo * 3.5))
        for r_i in range(n_rungs):
            base.box(STEEL, (lad_x, sy, z0 + .42 + r_i * ((h_silo - .72) / n_rungs)),
                     (.03, .18, .022), level=0)

        # Bottom Access / Ore Discharge Chute Ramp (Front-Left faces -Y; Right faces +X!)
        if chute_dir == 'front':
            base.box(DARK, (sx, sy - rad - .04, z0 + .28), (.48, .28, .46), .03)
            slab(base, STEEL, (sx, sy - rad - .26, z0 + .12), (.38, .44, .12), rot=(24, 0, 0), level=1)
        elif chute_dir == 'right':
            base.box(DARK, (sx + rad + .04, sy, z0 + .26), (.28, .44, .42), .03)
            slab(base, STEEL, (sx + rad + .24, sy, z0 + .11), (.40, .36, .12), rot=(0, -24, 0), level=1)
            # Small amber industrial warning triangle on front-right face of SiloR (Hero View!)
            base.box(ACCENT, (sx + .22, sy - rad - .01, z0 + .48), (.12, .03, .12), .01, level=0)

        # 2. RECESSED VERTICAL 6-BAR LEVEL GAUGE SLOT (matches all 3 silos in Hero & 3-Views!)
        # Slot sits cleanly empty dark ('INK') at 0% minerals; LevelBar1..6 light up tier by tier!
        g_rad = g_deg * pi / 180.0
        gnx, gny = sin(g_rad), -cos(g_rad)
        z_g0 = z0 + .72
        z_g1 = z_top - .64
        g_h = z_g1 - z_g0
        zm_g = (z_g0 + z_g1) * .5

        # Dark recessed gauge housing frame on silo wall
        px_f = sx + gnx * (rad - .02)
        py_f = sy + gny * (rad - .02)
        slab(base, DARK, (px_f, py_f, zm_g), (.36, .14, g_h + .14), rot=(0, 0, g_deg), chamfer=.02)
        slab(base, INK, (sx + gnx * (rad + .025), sy + gny * (rad + .025), zm_g),
             (.26, .06, g_h + .04), rot=(0, 0, g_deg))

        # 6 DISCRETE HORIZONTAL GLOWING CYAN LEVEL BARS (LevelBar1 = bottom .. LevelBar6 = top!)
        step_z = g_h / 6.0
        bar_h = step_z * .66
        for b_idx in range(6):
            bz = z_g0 + (b_idx + .5) * step_z
            bx_bar = sx + gnx * (rad + .048)
            by_bar = sy + gny * (rad + .048)
            slab(level_bars[b_idx], LAMP, (bx_bar, by_bar, bz), (.23, .042, bar_h),
                 rot=(0, 0, g_deg), chamfer=.008)

        # Top small glowing cyan indicator chevron above the gauge (linked to LevelBar6!)
        slab(level_bars[5], LAMP, (sx + gnx * (rad + .045), sy + gny * (rad + .045), z_top - .43),
             (.14, .04, .09), rot=(0, 0, g_deg), level=1)

        # 3. Silo Overflow Alert Beacon Ring (tucked hidden inside solid cap -> pops up +0.24m!)
        ovf.rod(ACCENT, (sx, sy, z_top - .18), (sx, sy, z_top - .04), rad * .56, 8, rad * .50)


# ---------------------------------------------------------------------------
# 4. Compact Intake Conveyor Gatehouse & 4 Progressive Crate Tiers (25..100%)
# ---------------------------------------------------------------------------

def build_intake_gatehouse_and_crates(m, base):
    """Build right-side intake conveyor bay + 4 progressive ore-container stockpile tiers."""
    # --- A. Compact Arched Intake Conveyor Gatehouse (x = +1.34, y = -0.82; Hero & Back!) ---
    gx, gy = 1.34, -.82
    base.box(BONE, (gx, gy, .68), (.92, .88, .80), .08)
    base.box(TEAM, (gx, gy, .70), (.96, .24, .82), .05, level=1)
    # Recessed dark intake tunnel facing right (+X) & glowing cyan lintel bar above entrance
    base.box(INK, (gx + .32, gy, .56), (.34, .60, .54), .03)
    base.box(LAMP, (gx + .48, gy, .92), (.05, .50, .07), level=1)
    # Compact armored sensor module perched on gatehouse roof (Hero & Side Views!)
    base.box(BONE, (gx - .10, gy, 1.24), (.46, .46, .34), .06)
    base.box(TEAM, (gx - .10, gy, 1.24), (.48, .18, .36), .03, level=1)
    base.box(DARK, (gx + .13, gy, 1.24), (.06, .28, .22), .02, level=0)

    # Extended Steel Conveyor Apron with Amber-Yellow Safety Guardrails (Hero & Back Views!)
    base.box(STEEL, (gx + .74, gy, .32), (.64, .62, .08), .02)
    for dy_r in (-.32, .32):
        base.rod(ACCENT, (gx + .48, gy + dy_r, .44), (gx + 1.02, gy + dy_r, .44), .028, 6, .028, level=1)
        for dx_p in (.52, .98):
            base.rod(ACCENT, (gx + dx_p, gy + dy_r, .34), (gx + dx_p, gy + dy_r, .46),
                     .024, 6, .024, level=1)

    # Animated Raw Mineral Ore Block gliding along intake conveyor ONLY during 'fill_loop'!
    ore = m.part('IntakeOreBlock', base, (gx + .86, gy, .48))
    ore.box(DARK, (gx + .86, gy, .48), (.30, .34, .24), .03)
    ore.box(TEAM, (gx + .86, gy, .48), (.12, .36, .26), .02, level=1)
    ore.box(LAMP, (gx + .86, gy, .61), (.18, .20, .03), level=0)
    ore.motion('fill_loop', 'x', [(0.00, 0.0), (.18, -.08), (.68, -.58), (.88, -.58), (1.00, 0.0)])

    # --- B. Four Progressive Physical Ore Crate Tiers ('CrateTier1' .. 'CrateTier4') ---
    # Godot 4 reveals each tier progressively as mineral storage fills (1%, 25%, 50%, 75%)!
    # Front-Right Yard: 2x2 stacked ribbed shipping containers (x = +0.96 & +1.62, y = -2.06)
    # Rear Open Loading Bay: 2 large shipping containers tucked under Overhead Hoist!
    c1 = m.part('CrateTier1', base, (.96, -2.06, .51))
    build_mineral_crate(c1, .96, -2.06, .28, length=.94, width=.52, height=.46, yaw_deg=0.0)

    c2 = m.part('CrateTier2', base, (1.62, -2.06, .51))
    build_mineral_crate(c2, 1.62, -2.06, .28, length=.94, width=.52, height=.46, yaw_deg=0.0)

    c3 = m.part('CrateTier3', base, (.96, -2.06, .98))
    build_mineral_crate(c3, .96, -2.06, .75, length=.94, width=.52, height=.46, yaw_deg=0.0)
    # Rear loading bay crate 1
    build_mineral_crate(c3, 1.18, 1.18, .28, length=.86, width=.50, height=.48, yaw_deg=90.0)

    c4 = m.part('CrateTier4', base, (1.62, -2.06, .98))
    build_mineral_crate(c4, 1.62, -2.06, .75, length=.94, width=.52, height=.46, yaw_deg=0.0)
    # Rear loading bay crate 2 + small vertical ore drum beside it (Hero View!)
    build_mineral_crate(c4, 1.18, 1.74, .28, length=.86, width=.50, height=.48, yaw_deg=90.0)
    c4.box(STEEL, (1.62, 1.46, .50), (.30, .30, .42), .03, level=1)


# ---------------------------------------------------------------------------
# Main Mineral Storage Building Assembly
# ---------------------------------------------------------------------------

def build_mineral_storage(lod):
    m = Model('MineralStorage', 48, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    # 6 Discrete Controllable Proportional Level Bar Nodes (LevelBar1 = bottom .. LevelBar6 = top)
    level_bars = [m.part(f'LevelBar{i}', base, (0.0, 0.0, .60 + i * .30)) for i in range(1, 7)]

    # Unified Amber-Orange Overflow Warning Beacon Group (hidden inside solid caps at rest!)
    ovf = m.part('OverflowAlert', base, (0.0, 0.0, 2.50))

    build_foundation_and_rear_hall(m, base, ovf)
    build_ribbed_vault_bunker(m, base, level_bars, ovf)
    build_mineral_silos_and_level_bars(base, level_bars, ovf)
    build_intake_gatehouse_and_crates(m, base)

    # Overflow Alert Choreography (ONLY active in 'overflow_loop' at 100% Full / Overflow!):
    # Pops amber warning rings +0.24m out of all 3 silo caps, vault roof & cupola and pulses!
    ovf.motion('overflow_loop', 'z', [
        (0.00, .20), (.16, .28), (.33, .18), (.50, .28),
        (.66, .18), (.83, .28), (1.00, .20),
    ])
    # Subtle rhythmic outward bar throb on all 6 LevelBars during 100% overflow!
    for idx, bar in enumerate(level_bars):
        ph = .04 + idx * .02
        bar.motion('overflow_loop', 'y', [
            (0.00, 0.0), (ph, 0.0), (ph + .14, -.018), (ph + .32, 0.0),
            (ph + .50, -.018), (ph + .68, 0.0), (1.00, 0.0),
        ])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='mineral_storage',
        build_fn=build_mineral_storage,
        theme=MINERAL_THEME,
        accent_cfg=OVERFLOW_ALERT,
        ref_image=REF_IMAGE,
        light_scale=3.0,
        cam_views=[('hero', (.64, -1, .52)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )