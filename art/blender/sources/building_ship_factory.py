"""Standalone Naval Production Structure: Mega Naval Shipyard (Xưởng Chế Tạo Tàu Chiến).
Strictly aligned to 'xưởng chế tạo tàu chiến.png' & 'xưởng chế tạo tàu chiến 3d.png'.
Super-Capital Scale (SCALE = 6.0 -> 62.4m L x 46.8m W x 41.5m H):
  - Clear interior water slipway: 49.8m long x 29.4m wide x 22.2m overhead gantry clearance
    above WaterlineMark (z = 2.10m) — comfortably accommodates the upscaled 45.6m x 23.1m x 21.0m
    'aircraft_carrier' and 32.8m x 21.3m 'naval_transport' with generous water & bridge clearance!
  - ZERO hardcoded dummy patrol boat inside the slipway! Godot 4 dynamically instantiates
    whichever vessel is being built at 'BuildAnchor' (aligned to 'WaterlineMark'), materializes
    it from 0% -> 100% while 2 giant welding arms, 2 overhead gantry hoists & the jib crane work,
    and sails it cleanly out along 'BuildAnchor' -> 'SpawnPoint' -> 'DeployExit'.
  - Animation clips (Strictly State-Driven):
      * 'idle_loop'    : arms & crane parked, hoists up, weld arcs hidden, passive radar scan.
      * 'produce_loop' : 2 giant welding arms weld with flashing plasma arcs, 2 overhead hoists
                         slide & lower over the hull, dock jib crane swings, radar spins 720 deg.
      * 'deploy'       : welding arms swing wide outward (±38 deg), hoists retract high to gantry
                         ceiling, dock crane swings clear so the finished ship sails straight out!
      * 'fold'         : arms, hoists & crane return cleanly to standby after launch completes.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward (open sea launch mouth), +Z is up. Blender 5, metres.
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

# Super-Capital Shipyard Scale (fits 45.6m x 23.1m x 21.0m Aircraft Carrier cleanly!)
S = 6.0

# Heavy Naval Drydock palette: ceramic white, cobalt blue, gunmetal & cyan dock lighting
SHIPYARD_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .56, .66),
    'bone': (.86, .90, .94),
    'team': (.05, .30, .86),
    'lamp': (.10, .96, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for weld arcs, control tower glass & water glow
DOCK_PLASMA = {
    'name': 'BS_DockPlasma',
    'color': (.18, .95, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .46,
    'emission': 3.5,
}
REF_IMAGE = 'xưởng chế tạo tàu chiến 3d.png'

# Dedicated continuous shipbuilding loop when actively constructing a vessel
EXTRA_CLIPS = {
    'produce_loop': (236, 48),
}


def sc(x, y, z):
    """Scale local shipyard coordinates by S = 6.0."""
    return (x * S, y * S, z * S)


def ssz(w, d, h):
    """Scale box dimensions by S = 6.0."""
    return (w * S, d * S, h * S)


# ---------------------------------------------------------------------------
# 1. Twin Parallel Armored Drydock Piers, Rear Hall & Waterline Markers
# ---------------------------------------------------------------------------

def build_drydock_piers_and_hall(m, base):
    """Build U-shaped mega-drydock framing a 29.4m wide x 49.8m long open water slipway."""
    # Inner slipway clear walls: x = ±2.45*S (±14.70m -> 29.40m clear width!)
    # Slipway length: y = -4.20*S (-25.20m) to +4.10*S (+24.60m -> 49.80m clear length!)
    # WaterlineMark: z = 0.35*S (2.10m), Pier deck top: z = 0.86*S (5.16m)

    # 1. Left (-X) & Right (+X) Massive Parallel Armored Drydock Piers
    for s in (-1, 1):
        px = s * 3.12  # Inner face at ±2.45, outer face at ±3.79 (pier width = 1.34*S = 8.04m)
        # Submerged dark concrete/steel caisson foundation skirt (z = 0.00..0.46)
        base.box(DARK, sc(px, .40, .23), ssz(1.44, 9.20, .46), .12 * S)
        # Main ceramic-white upper pier deck wall (y = -3.85..+4.90, z = 0.42..0.86)
        base.box(BONE, sc(px, .52, .64), ssz(1.32, 8.75, .44), .10 * S)
        # Flat dark-steel working pier deck top surface
        base.box(STEEL, sc(px - s * .08, .50, .86), ssz(1.06, 8.30, .06), .04 * S)

        # Chamfered Bow Pier Nose extending forward to y = -4.25*S (Hero & Front Views!)
        slab(base, DARK, sc(px - s * .04, -4.05, .24), ssz(1.36, .76, .48),
             chamfer=.22 * S, taper=(.88, .88))
        slab(base, BONE, sc(px - s * .04, -4.02, .66), ssz(1.24, .70, .44),
             chamfer=.20 * S, taper=(.86, .86))
        # Outer protective white-and-blue gunwale parapet running along outer edge of each pier
        base.box(BONE, sc(px + s * .56, .20, 1.00), ssz(.22, 8.10, .26), .04 * S)
        base.box(TEAM, sc(px + s * .64, -3.55, .92), ssz(.14, .82, .34), .03 * S, level=1)

        # Glowing Cyan Waterline Alignment Lights along the inner quay walls facing the water!
        ix = s * 2.45
        for ry_l in (-3.20, -1.60, 0.00, 1.60, 3.10):
            base.box(DARK, sc(ix - s * .02, ry_l, .44), ssz(.08, .72, .16), .02 * S, level=1)
            base.box(LAMP, sc(ix - s * .05, ry_l, .44), ssz(.03, .56, .08), level=0)
        # Inner quay edge deck rail & glowing guide strips
        base.box(DARK, sc(ix + s * .08, .10, .90), ssz(.16, 8.10, .06), .015 * S, level=1)
        for ry_g in (-2.60, -.60, 1.40, 3.20):
            base.box(LAMP, sc(ix + s * .08, ry_g, .935), ssz(.06, .42, .02), level=0)

        # Outer Flank Cobalt Buttresses, Maintenance Steps & Glowing Side Beacons (Side & Hero!)
        ox = s * 3.80
        for ry_b in (-2.75, -.85, 1.15, 2.95):
            base.box(TEAM, sc(ox, ry_b, .58), ssz(.26, .52, .88), .05 * S, level=1)
            base.box(DARK, sc(ox + s * .06, ry_b, .22), ssz(.32, .58, .36), .04 * S, level=1)
        base.box(LAMP, sc(ox + s * .02, .15, .86), ssz(.04, .68, .10), level=1)

    # 2. Rear Engineering Workshop Hall spanning across the stern of the drydock (y = +4.10..+6.10)
    # Full width across both piers: x = -3.85..+3.85 (46.2m wide x 12.0m deep x 15.6m tall!)
    base.box(DARK, sc(0.0, 5.10, .24), ssz(7.80, 2.10, .48), .14 * S)
    base.box(BONE, sc(0.0, 5.10, 1.42), ssz(7.60, 2.00, 1.96), .16 * S)
    base.box(TEAM, sc(0.0, 4.18, 2.46), ssz(7.50, .44, .26), .06 * S)
    base.box(BONE, sc(0.0, 5.30, 2.46), ssz(7.10, 1.56, .22), .06 * S, level=1)

    # Massive Recessed Stern Drydock Supply Portal facing -Y into the water slipway (Front & Hero!)
    base.box(DARK, sc(0.0, 4.12, 1.30), ssz(3.60, .26, 1.92), .06 * S)
    base.box(INK, sc(0.0, 4.24, 1.24), ssz(3.04, .34, 1.72), .04 * S)
    base.box(LAMP, sc(0.0, 4.08, 2.22), ssz(2.40, .06, .10), level=1)
    for sx in (-1.42, 1.42):
        base.box(LAMP, sc(sx, 4.18, 1.22), ssz(.05, .20, 1.48), level=0)

    # Rear Hall Rooftop Vents, Side Panoramic Workshop Windows & Back Exterior Pipes (BACK VIEW!)
    base.box(DARK, sc(-1.20, 5.30, 2.66), ssz(1.40, .96, .24), .04 * S, level=1)
    for j in range(5):
        base.box(STEEL, sc(-1.20, 4.98 + j * .16, 2.79), ssz(1.12, .06, .03), level=0)
    # Cyan illuminated workshop windows on rear-right flank & back wall (Hero & Back Views!)
    base.box(DARK, sc(3.82, 4.90, 1.88), ssz(.10, 1.12, .38), .02 * S, level=1)
    base.box(LAMP, sc(3.87, 4.90, 1.88), ssz(.03, .92, .22), level=0)
    base.box(DARK, sc(-1.75, 6.12, 1.72), ssz(1.80, .10, .38), .02 * S, level=1)
    base.box(LAMP, sc(-1.75, 6.17, 1.72), ssz(1.56, .03, .22), level=0)
    # Rear exterior industrial exhaust manifold, coolant tank & ladder (BACK VIEW!)
    base.box(BONE, sc(1.65, 6.18, .92), ssz(1.60, .56, 1.12), .06 * S, level=1)
    base.rod(STEEL, sc(-2.85, 6.24, .36), sc(-2.85, 6.24, 1.22), .28 * S, 10, .26 * S, level=1)
    base.rod(STEEL, sc(-.35, 6.22, .68), sc(1.10, 6.22, .68), .09 * S, 8, .09 * S, level=1)
    for sx_l in (2.52, 2.74):
        base.rod(STEEL, sc(sx_l, 6.16, .24), sc(sx_l, 6.16, 2.46), .030 * S, 6, .030 * S, level=1)

    # 3. Left-Flank (-X) Twin Cylindrical Fuel/Coolant Silos (Detail Breakdown bottom right!)
    base.box(DARK, sc(-4.42, -.90, .28), ssz(1.12, 2.38, .56), .08 * S)
    base.box(STEEL, sc(-4.42, -.90, .58), ssz(.98, 2.20, .08), .04 * S, level=1)
    for sy_s in (-1.48, -.32):
        sx_s = -4.42
        base.rod(DARK, sc(sx_s, sy_s, .60), sc(sx_s, sy_s, .76), .46 * S, 12, .44 * S)
        base.rod(BONE, sc(sx_s, sy_s, .74), sc(sx_s, sy_s, 1.98), .44 * S, 14, .44 * S)
        base.rod(TEAM, sc(sx_s, sy_s, 1.62), sc(sx_s, sy_s, 1.78), .465 * S, 14, .465 * S)
        base.rod(BONE, sc(sx_s, sy_s, 1.96), sc(sx_s, sy_s, 2.14), .44 * S, 14, .35 * S)
        base.rod(LAMP, sc(sx_s, sy_s, 2.12), sc(sx_s, sy_s, 2.18), .28 * S, 12, .26 * S)
        # Vertical glowing cyan fluid gauge strip facing -Y / -X
        base.box(DARK, sc(sx_s - .42, sy_s, 1.32), ssz(.08, .20, .68), .02 * S, level=1)
        base.box(LAMP, sc(sx_s - .46, sy_s, 1.32), ssz(.03, .11, .56), level=0)
        # Connecting pipe into left pier wall
        base.rod(STEEL, sc(sx_s + .40, sy_s, 1.24), sc(-3.72, sy_s, 1.24), .085 * S, 8, .085 * S, level=1)

    # Exact Godot 4 Naval Waterline & Dynamic Ship Assembly / Launch Markers!
    m.part('WaterlineMark', base, sc(0.0, 0.0, .35))     # z = 2.10m (aligns sea level!)
    m.part('BuildAnchor', base, sc(0.0, -.05, .35))      # Exact center of 49.8m x 29.4m slipway!
    m.part('SpawnPoint', base, sc(0.0, -4.30, .35))      # Front slipway exit mouth (-25.8m)
    m.part('DeployExit', base, sc(0.0, -8.00, .35))      # Clear open sea ahead of shipyard (-48.0m)


# ---------------------------------------------------------------------------
# 2. Two Massive Overhead Arched Gantry Bridges & Sliding Dual Hoists
# ---------------------------------------------------------------------------

def build_overhead_gantries_and_hoists(m, base):
    """Build 2 towering arched gantry bridges (clearance 22.2m above water!) + 2 sliding hoists."""
    # Gantry beam centerline at z = 4.28*S (25.68m); bottom at 24.48m -> 22.38m above WaterlineMark!
    z_beam = 4.28
    gantry_ys = (-1.15, 1.85)  # Front & Rear spanning arches

    for gy in gantry_ys:
        # Left (-X) & Right (+X) Heavy Armored Gantry Leg Piers + 45° Inward Knees
        for s in (-1, 1):
            p_base = Vector(sc(s * 3.16, gy, .86))
            p_mid  = Vector(sc(s * 3.16, gy, 3.68))
            p_top  = Vector(sc(s * 2.52, gy, z_beam))

            # Vertical armored leg column with bold cobalt outer spine
            base.box(BONE, sc(s * 3.16, gy, 2.28), ssz(.56, .62, 2.84), .08 * S)
            base.box(TEAM, sc(s * 3.42, gy, 2.28), ssz(.18, .48, 2.66), .04 * S, level=1)
            base.box(DARK, sc(s * 3.16, gy, .96), ssz(.70, .78, .28), .05 * S, level=1)

            # 45-degree chamfered upper gantry shoulder arch linking leg to overhead lattice truss!
            e1, e2, e3 = ortho_basis(p_top - p_mid, Vector((0, 1, 0)))
            l_sh = (p_top - p_mid).length
            oriented_prism(base, BONE, (p_mid + p_top) * .5, e1, e2, e3,
                           [(-l_sh * .52, .52 * S, .58 * S), (l_sh * .52, .46 * S, .54 * S)],
                           chamfer_ratio=.14)
            oriented_prism(base, TEAM, (p_mid + p_top) * .5 + Vector((s * .08 * S, 0, .08 * S)),
                           e1, e2, e3,
                           [(-l_sh * .46, .22 * S, .42 * S), (l_sh * .46, .20 * S, .40 * S)],
                           chamfer_ratio=.10, level=1)

        # Open Steel X-Braced Lattice Cross-Truss spanning across the 29.4m wide slipway!
        for sz_c in (z_beam - .16, z_beam + .16):
            base.box(STEEL, sc(0.0, gy - .16, sz_c), ssz(5.12, .12, .12), .02 * S)
            base.box(STEEL, sc(0.0, gy + .16, sz_c), ssz(5.12, .12, .12), .02 * S)
        # Diagonal steel truss web struts across front & back faces of the crossbeam
        for k in range(8):
            x0 = -2.40 + k * .60
            x1 = x0 + .60
            base.rod(SILVER, sc(x0, gy - .16, z_beam - .14), sc(x1, gy - .16, z_beam + .14),
                     .036 * S, 6, .036 * S, level=1)
            base.rod(SILVER, sc(x0, gy + .16, z_beam + .14), sc(x1, gy + .16, z_beam - .14),
                     .036 * S, 6, .036 * S, level=0)

    # Central Longitudinal Gantry Rail Spine connecting Front Arch (-1.15) to Rear Arch (+1.85)!
    base.box(DARK, sc(0.0, .35, z_beam - .12), ssz(.46, 3.24, .22), .03 * S)
    base.box(STEEL, sc(0.0, .35, z_beam + .02), ssz(.54, 3.20, .08), .02 * S, level=1)

    # TWO SLIDING OVERHEAD HOIST TROLLEYS & RETRACTABLE HOOKS ('HoistTrolleyF/R' -> 'HoistHookF/R')
    # Parked UP at z = z_beam - 0.30 in idle_loop & deploy so Aircraft Carrier clears cleanly!
    # Lowers down into slipway ONLY during 'produce_loop'!
    for tag, hy, dir_s in (('F', -.85, 1), ('R', 1.45, -1)):
        trolley = m.part('HoistTrolley' + tag, base, sc(0.0, hy, z_beam - .24))
        trolley.box(DARK, sc(0.0, hy, z_beam - .26), ssz(.56, .62, .26), .04 * S)
        trolley.box(TEAM, sc(0.0, hy, z_beam - .26), ssz(.60, .34, .18), .02 * S, level=1)

        hook = m.part('HoistHook' + tag, trolley, sc(0.0, hy, z_beam - .40))
        hook.rod(SILVER, sc(0.0, hy, z_beam - .40), sc(0.0, hy, z_beam - .92), .035 * S, 6, .035 * S)
        hook.box(DARK, sc(0.0, hy, z_beam - .96), ssz(.22, .22, .22), .03 * S, level=1)
        hook.rod(STEEL, sc(0.0, hy, z_beam - 1.06), sc(0.0, hy, z_beam - 1.24),
                 .055 * S, 6, .024 * S, level=1)

        # Slide & lower ONLY during 'produce_loop' (stowed high in idle_loop, deploy & fold!)
        trolley.motion('produce_loop', 'y', [
            (0.00, 0.0), (.25, dir_s * .65 * S), (.55, -dir_s * .35 * S),
            (.82, dir_s * .45 * S), (1.00, 0.0),
        ])
        hook.motion('produce_loop', 'z', [
            (0.00, 0.0), (.18, -.78 * S), (.48, -.42 * S),
            (.74, -.86 * S), (1.00, 0.0),
        ])


# ---------------------------------------------------------------------------
# 3. Rear-Right Tall Panoramic Control Tower, Radar Dish & Twin Antennas
# ---------------------------------------------------------------------------

def build_shipyard_control_tower(m, base):
    """Build tall Rear-Right Naval Control Tower matching Detail middle right & Hero View!"""
    tx, ty, tz = 2.52, 4.98, 2.52

    # 1. Tall Armored Vertical Shaft + Exterior Zig-Zag Staircase (z = 2.52..4.42 -> 15.1m..26.5m)
    base.box(BONE, sc(tx, ty, tz + .94), ssz(1.36, 1.32, 1.88), .12 * S)
    base.box(TEAM, sc(tx, ty - .64, tz + .94), ssz(.46, .16, 1.72), .04 * S, level=1)
    base.box(DARK, sc(tx, ty + .64, tz + .94), ssz(.56, .14, 1.56), .03 * S, level=1)
    for k in range(6):
        base.box(STEEL, sc(tx, ty + .72, tz + .36 + k * .22), ssz(.42, .04, .06), level=0)

    # Exterior zig-zag maintenance staircase & safety railing wrapping front/left side of shaft
    slab(base, STEEL, sc(tx - .76, ty - .10, tz + .88), ssz(.24, 1.24, .12),
         rot=(34, 0, 0), level=1)
    base.box(DARK, sc(tx, ty, tz + 1.88), ssz(1.84, 1.76, .16), .08 * S, level=1)

    # 2. Flared Panoramic Cyan-Glass Harbor Control Bridge (z = 4.42..5.52 -> 26.5m..33.1m)
    slab(base, BONE, sc(tx, ty, tz + 2.12), ssz(1.94, 1.84, .30), chamfer=.28 * S, taper=(1.08, 1.08))
    slab(base, INK, sc(tx, ty, tz + 2.46), ssz(2.10, 1.98, .42), chamfer=.30 * S, taper=(1.04, 1.04))
    slab(base, ACCENT, sc(tx, ty, tz + 2.46), ssz(2.14, 2.02, .32), chamfer=.30 * S, taper=(1.04, 1.04))
    slab(base, LAMP, sc(tx, ty, tz + 2.46), ssz(2.11, 1.99, .12), chamfer=.30 * S, level=1)
    for sx_m in (-.68, 0.0, .68):
        base.box(DARK, sc(tx + sx_m, ty - 1.01, tz + 2.46), ssz(.09, .09, .44), level=1)
        base.box(DARK, sc(tx + sx_m, ty + 1.01, tz + 2.46), ssz(.09, .09, .44), level=1)

    # Overhanging Ceramic-White Armored Bridge Roof Cap + Cobalt Rim
    slab(base, BONE, sc(tx, ty, tz + 2.84), ssz(2.26, 2.14, .28), chamfer=.32 * S, taper=(.88, .88))
    slab(base, TEAM, sc(tx, ty, tz + 2.98), ssz(1.78, 1.68, .09), chamfer=.22 * S, level=1)
    base.rod(DARK, sc(tx + .10, ty - .32, tz + 3.00), sc(tx + .10, ty - .32, tz + 3.16),
             .20 * S, 10, .18 * S, level=1)
    base.rod(LAMP, sc(tx + .10, ty - .32, tz + 3.14), sc(tx + .10, ty - .32, tz + 3.20),
             .14 * S, 10, .12 * S, level=0)

    # 3. Spinning Parabolic Naval Radar Dish & Twin Tall Comms Antennas atop Bridge!
    rx, ry, rz = tx - .46, ty - .16, tz + 3.02
    base.rod(DARK, sc(rx, ry, rz - .04), sc(rx, ry, rz + .14), .18 * S, 10, .14 * S)
    dish = m.part('RadarDish', base, sc(rx, ry, rz + .12))
    dish.rod(STEEL, sc(rx, ry, rz + .10), sc(rx, ry, rz + .38), .055 * S, 8, .045 * S)
    dish.rod(DARK, sc(rx, ry + .07, rz + .45), sc(rx, ry - .03, rz + .54), .085 * S, 12, .36 * S)
    dish.rod(BONE, sc(rx, ry - .03, rz + .54), sc(rx, ry - .18, rz + .66), .38 * S, 12, .34 * S)
    dish.rod(SILVER, sc(rx, ry - .03, rz + .54), sc(rx, ry - .09, rz + .60), .29 * S, 12, .27 * S, level=1)
    dish.rod(LAMP, sc(rx, ry - .32, rz + .78), sc(rx, ry - .36, rz + .81), .036 * S, 6, .022 * S, level=0)

    for clip, turns in (('idle_loop', 1), ('deploy', 1), ('fold', 1), ('produce_loop', 2)):
        dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * k / 24) for k in range(25)])

    build_antenna(m, base, sc(tx + .52, ty + .12, tz + 3.02),
                  height=1.35 * S, label='0', beacon=True, sway_deg=3.0)
    build_antenna(m, base, sc(tx + .30, ty + .42, tz + 3.02),
                  height=.82 * S, label='1', beacon=False, sway_deg=2.5)


# ---------------------------------------------------------------------------
# 4. Twin Pier Robotic Welding Arms ('WeldArmL/R') & Rotating Lattice Jib Crane
# ---------------------------------------------------------------------------

def build_pier_arms_and_jib_crane(m, base):
    """Build 2 massive pier welding arms (swing wide in deploy!) & left-pier lattice jib crane."""
    # --- A. Twin Heavy Pier Robotic Welding Arms (Left mid-rear & Right mid-front; Hero View!) ---
    arm_specs = [
        ('L', -1,  .65, 0, '1'),
        ('R',  1, -.35, 1, '2'),
    ]
    for tag, s, ay, grp, sp_idx in arm_specs:
        p_mnt = Vector(sc(s * 2.92, ay, .92))
        base.rod(DARK, sc(s * 2.92, ay, .84), sc(s * 2.92, ay, 1.06), .32 * S, 10, .27 * S)
        base.rod(TEAM, sc(s * 2.92, ay, 1.00), sc(s * 2.92, ay, 1.12), .24 * S, 10, .22 * S, level=1)

        arm = m.part('WeldArm' + tag, base, tuple(p_mnt))

        v_sh  = Vector(sc(s * 2.92, ay, 1.16))
        v_elb = Vector(sc(s * 2.74, ay, 2.38))
        v_wrs = Vector(sc(s * 2.18, ay, 2.26))
        v_tip = Vector(sc(s * 1.92, ay, 1.84))

        # Lower boom + elbow drum + upper reach boom + curved cyan hose
        e1, e2, e3 = ortho_basis(v_elb - v_sh, Vector((0, 1, 0)))
        l1 = (v_elb - v_sh).length
        oriented_prism(arm, BONE, (v_sh + v_elb) * .5, e1, e2, e3,
                       [(-l1 * .50, .26 * S, .24 * S), (l1 * .50, .22 * S, .22 * S)], chamfer_ratio=.16)
        arm.rod(DARK, (v_elb.x, v_elb.y - .18 * S, v_elb.z),
                (v_elb.x, v_elb.y + .18 * S, v_elb.z), .18 * S, 10, .18 * S)
        arm.rod(BONE, (v_elb.x, v_elb.y - .20 * S, v_elb.z),
                (v_elb.x, v_elb.y + .20 * S, v_elb.z), .11 * S, 10, .11 * S, level=1)

        e1, e2, e3 = ortho_basis(v_wrs - v_elb, Vector((0, 1, 0)))
        l2 = (v_wrs - v_elb).length
        oriented_prism(arm, BONE, (v_elb + v_wrs) * .5, e1, e2, e3,
                       [(-l2 * .50, .22 * S, .20 * S), (l2 * .50, .18 * S, .18 * S)], chamfer_ratio=.16)
        arm.rod(DARK, (v_wrs.x, v_wrs.y - .14 * S, v_wrs.z),
                (v_wrs.x, v_wrs.y + .14 * S, v_wrs.z), .13 * S, 10, .13 * S, level=1)

        # Curved glowing cyan hose
        h_pts = [
            v_sh + Vector((s * .08 * S, 0.0, .74 * S)),
            v_elb + Vector((s * .16 * S, 0.0, .18 * S)),
            v_wrs + Vector((s * .05 * S, 0.0, .18 * S)),
        ]
        for h0, h1 in zip(h_pts, h_pts[1:]):
            arm.rod(LAMP, tuple(h0), tuple(h1), .030 * S, 6, .030 * S, level=1)

        # Torch barrel & nozzle
        e_tip = (v_tip - v_wrs).normalized()
        arm.rod(DARK, tuple(v_wrs - e_tip * (.07 * S)), tuple(v_wrs + e_tip * (.24 * S)),
                .10 * S, 10, .078 * S)
        arm.rod(STEEL, tuple(v_wrs + e_tip * (.22 * S)), tuple(v_tip), .058 * S, 8, .036 * S)
        arm.rod(LAMP, tuple(v_tip - e_tip * (.03 * S)), tuple(v_tip + e_tip * (.02 * S)),
                .030 * S, 6, .022 * S, level=0)

        m.part(f'WeldSparkPoint{sp_idx}', arm, tuple(v_tip + e_tip * (.08 * S)))

        # Hidden-at-rest Plasma Welding Arc ('WeldArcX/Z{tag}') active ONLY in 'produce_loop'!
        a_piv = tuple(v_wrs - e_tip * (.16 * S))
        ax_n = m.part('WeldArcX' + tag, arm, a_piv)
        az_n = m.part('WeldArcZ' + tag, ax_n, a_piv)
        az_n.rod(LAMP, tuple(v_wrs - e_tip * (.24 * S)), tuple(v_wrs + e_tip * (.12 * S)),
                 .030 * S, 8, .010 * S)
        az_n.rod(ACCENT, tuple(v_wrs - e_tip * (.26 * S)), tuple(v_wrs + e_tip * (.20 * S)),
                 .060 * S, 8, .016 * S)
        orb(az_n, ACCENT, tuple(v_wrs + e_tip * (.18 * S)), .080 * S, 8, level=1)

        a_d = .54 * S
        a_dx = e_tip.x * a_d
        a_dz = e_tip.z * a_d

        # Swing wide OUTWARD (+s * 38 deg) during 'deploy' so 23.1m-wide Carrier clears cleanly!
        arm.motion('deploy', 'ry', [(0.00, 0.0), (.18, s * 16.0), (.55, s * 38.0), (1.00, s * 38.0)])
        arm.motion('fold', 'ry', [(0.00, s * 38.0), (.24, s * 34.0), (.82, s * 2.0), (1.00, 0.0)])

        if grp == 0:
            arm.motion('produce_loop', 'ry', [
                (0.00, -s * 8.0), (.24, -s * 16.0), (.50, -s * 5.0),
                (.76, -s * 15.0), (1.00, -s * 8.0),
            ])
            ax_n.motion('produce_loop', 'x', [
                (0.00, a_dx), (.16, a_dx * 1.15), (.28, 0.0), (.50, 0.0),
                (.60, a_dx), (.78, a_dx * 1.18), (.90, 0.0), (1.00, a_dx),
            ])
            az_n.motion('produce_loop', 'z', [
                (0.00, a_dz), (.16, a_dz * 1.15), (.28, 0.0), (.50, 0.0),
                (.60, a_dz), (.78, a_dz * 1.18), (.90, 0.0), (1.00, a_dz),
            ])
        else:
            arm.motion('produce_loop', 'ry', [
                (0.00, -s * 6.0), (.26, -s * 4.0), (.52, -s * 16.0),
                (.78, -s * 7.0), (1.00, -s * 6.0),
            ])
            ax_n.motion('produce_loop', 'x', [
                (0.00, 0.0), (.24, 0.0), (.34, a_dx), (.54, a_dx * 1.16),
                (.66, 0.0), (.82, a_dx), (.94, a_dx * 1.10), (1.00, 0.0),
            ])
            az_n.motion('produce_loop', 'z', [
                (0.00, 0.0), (.24, 0.0), (.34, a_dz), (.54, a_dz * 1.16),
                (.66, 0.0), (.82, a_dz), (.94, a_dz * 1.10), (1.00, 0.0),
            ])

    # --- B. Forward-Left Rotating Steel Lattice Jib Crane ('DockCrane'; Detail bottom right!) ---
    cx_c, cy_c, cz_c = -3.14, -2.55, .90
    base.rod(DARK, sc(cx_c, cy_c, .84), sc(cx_c, cy_c, 1.06), .38 * S, 8, .32 * S)
    base.rod(STEEL, sc(cx_c, cy_c, 1.02), sc(cx_c, cy_c, 1.12), .28 * S, 10, .26 * S, level=1)

    crane = m.part('DockCrane', base, sc(cx_c, cy_c, 1.10))
    # Rotating crane cab house facing inward-forward (+X, -Y)
    crane.box(BONE, sc(cx_c, cy_c, 1.34), ssz(.48, .54, .44), .06 * S)
    crane.box(DARK, sc(cx_c, cy_c + .18, 1.32), ssz(.42, .22, .34), .04 * S, level=1)
    # Angled Steel Lattice Jib Boom reaching upward-inward over slipway edge
    p_c0 = Vector(sc(cx_c + .10, cy_c - .08, 1.44))
    p_c1 = Vector(sc(cx_c + .82, cy_c - .64, 2.54))
    crane.rod(STEEL, tuple(p_c0), tuple(p_c1), .065 * S, 6, .048 * S)
    crane.rod(DARK, tuple(p_c0 + Vector((0, 0, .14 * S))),
              tuple(p_c1 + Vector((0, 0, .10 * S))), .042 * S, 6, .036 * S, level=1)
    # Hanging cable & hook block at jib tip
    crane.rod(SILVER, tuple(p_c1), tuple(p_c1 - Vector((0, 0, .82 * S))), .024 * S, 6, .024 * S)
    crane.box(DARK, tuple(p_c1 - Vector((0, 0, .86 * S))), ssz(.16, .16, .18), .02 * S, level=1)
    crane.rod(STEEL, tuple(p_c1 - Vector((0, 0, .94 * S))),
              tuple(p_c1 - Vector((0, 0, 1.08 * S))), .040 * S, 6, .018 * S, level=1)

    # Swings smoothly over slipway in 'produce_loop'; parks outward clear of slipway in 'deploy'!
    crane.motion('produce_loop', 'rz', [(0.00, 0.0), (.30, 32.0), (.65, -24.0), (1.00, 0.0)])
    crane.motion('deploy', 'rz', [(0.00, 0.0), (.35, -52.0), (1.00, -52.0)])
    crane.motion('fold', 'rz', [(0.00, -52.0), (.65, -5.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Mega Naval Shipyard Assembly
# ---------------------------------------------------------------------------

def build_ship_factory(lod):
    m = Model('ShipFactory', 55, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_drydock_piers_and_hall(m, base)
    build_overhead_gantries_and_hoists(m, base)
    build_shipyard_control_tower(m, base)
    build_pier_arms_and_jib_crane(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='ship_factory',
        build_fn=build_ship_factory,
        theme=SHIPYARD_THEME,
        accent_cfg=DOCK_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=16.0,
        cam_views=[('hero', (.66, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )