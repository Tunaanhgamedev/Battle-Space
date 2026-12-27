"""Standalone Production Building: Mecha Infantry Factory (FACILITY_MECHA_03).
Strictly aligned to 'Nhà máy sản xuất robot dạng lính 3d.png' (Front/Side/Top/Iso).
Produces all 8 Robot & Walker units (Scout, Assault, Vanguard, Gunner, Tactical,
Recon Walker, Siege Walker, Hexapod).
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward (Deployment Ramp exit), +Z is up. Blender 5, metres.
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

# Clean Industrial Mecha-Factory palette: ceramic white, cobalt-slate trim & cyan plasma
FACTORY_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .31),
    'silver': (.48, .55, .64),
    'bone': (.84, .88, .92),
    'team': (.05, .27, .78),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: translucent glowing cyan containment glass for Silos, coils & laser welds
SILO_GLASS = {
    'name': 'BS_SiloGlass',
    'color': (.14, .94, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .42,
    'emission': 2.2,
}
REF_IMAGE = 'Nhà máy sản xuất robot dạng lính 3d.png'

# Dedicated continuous manufacturing animation clip
EXTRA_CLIPS = {
    'produce_loop': (236, 48),
}


# ---------------------------------------------------------------------------
# Compact Standing Exo-Frame Silhouette (for Silos & Central Assembly Pad)
# ---------------------------------------------------------------------------

def build_exo_frame(part, pos, scale=1.0, glowing_core=True):
    """Lightweight armored mecha silhouette standing inside fabrication silos & assembly bay."""
    x0, y0, z0 = pos
    s = scale

    # Legs & boots
    for side in (-1, 1):
        lx = x0 + side * .20 * s
        part.box(TEAM, (lx, y0 - .03 * s, z0 + .06 * s), (.18 * s, .28 * s, .12 * s), .03 * s)
        part.box(BONE, (lx, y0, z0 + .28 * s), (.16 * s, .18 * s, .34 * s), .03 * s)
        part.box(TEAM, (lx, y0 - .09 * s, z0 + .46 * s), (.12 * s, .06 * s, .12 * s), .02 * s, level=1)
        part.box(BONE, (lx, y0, z0 + .66 * s), (.16 * s, .18 * s, .32 * s), .03 * s)
        # Shoulders & arms
        ax = x0 + side * .40 * s
        part.box(BONE, (ax, y0, z0 + 1.18 * s), (.22 * s, .24 * s, .20 * s), .04 * s)
        part.box(TEAM, (ax + side * .06 * s, y0, z0 + 1.24 * s), (.14 * s, .22 * s, .08 * s), .02 * s, level=1)
        part.box(DARK, (ax, y0, z0 + .96 * s), (.13 * s, .14 * s, .24 * s), .025 * s, level=1)
        part.box(BONE, (ax, y0 - .04 * s, z0 + .76 * s), (.15 * s, .18 * s, .22 * s), .03 * s)
        part.box(DARK, (ax, y0 - .06 * s, z0 + .60 * s), (.10 * s, .10 * s, .10 * s), .02 * s, level=1)

    # Pelvis, Torso & Helmet
    part.box(DARK, (x0, y0, z0 + .84 * s), (.38 * s, .24 * s, .16 * s), .04 * s)
    part.box(BONE, (x0, y0, z0 + 1.10 * s), (.52 * s, .36 * s, .38 * s), .07 * s)
    part.box(TEAM, (x0, y0 - .16 * s, z0 + 1.16 * s), (.32 * s, .08 * s, .20 * s), .03 * s, level=1)
    if glowing_core:
        part.box(LAMP, (x0, y0 - .205 * s, z0 + 1.14 * s), (.13 * s, .04 * s, .09 * s), level=1)

    part.box(BONE, (x0, y0, z0 + 1.44 * s), (.30 * s, .30 * s, .24 * s), .06 * s)
    part.box(TEAM, (x0, y0 + .02 * s, z0 + 1.56 * s), (.18 * s, .26 * s, .08 * s), .02 * s, level=1)
    part.box(INK, (x0, y0 - .145 * s, z0 + 1.44 * s), (.22 * s, .05 * s, .09 * s), .015 * s)
    part.box(LAMP, (x0, y0 - .168 * s, z0 + 1.44 * s), (.16 * s, .03 * s, .05 * s), level=0)


# ---------------------------------------------------------------------------
# 1. Hollow Open-Top Octagonal Fortress Hull & Armored Deployment Ramp
# ---------------------------------------------------------------------------

def build_octagonal_hull_and_ramp(m, base):
    """Build hollow octagonal armored bunker around open assembly pit + front ramp & blast doors."""
    # Ground stepped dark foundation slab under entire central octagonal footprint
    slab(base, DARK, (0.0, 0.0, .14), (5.50, 5.50, .28), chamfer=1.35)
    # Recessed assembly pit floor (z = 0.0 to 0.50) so central bay is solid at the bottom
    base.rod(DARK, (0.0, 0.0, .10), (0.0, 0.0, .50), 2.15, 16, 2.15)
    base.rod(STEEL, (0.0, 0.0, .48), (0.0, 0.0, .52), 1.82, 16, 1.82, level=1)
    # Glowing cyan recessed floor ring inside the circular assembly bay
    base.rod(LAMP, (0.0, 0.0, .51), (0.0, 0.0, .54), 1.24, 16, 1.24)
    base.rod(DARK, (0.0, 0.0, .53), (0.0, 0.0, .55), 1.06, 16, 1.06)

    # --- 8 Perimeter Sloped Armored Wall Segments Surrounding the Open Pit ---
    # 1) Back (+Y), Left (-X), Right (+X) Solid Bunker Walls
    for cx, cy, w, d, rot_z in (
        (0.0, 2.26, 2.48, .86, 0),    # Back wall (+Y)
        (-2.26, 0.0, 2.48, .86, 90),  # Left wall (-X)
        (2.26, 0.0, 2.48, .86, -90),  # Right wall (+X)
    ):
        slab(base, STEEL, (cx, cy, .74), (w, d, 1.04), rot=(0, 0, rot_z), chamfer=.10)
        slab(base, BONE, (cx, cy, 1.66), (w * .94, d * .92, .94), rot=(0, 0, rot_z),
             chamfer=.14, taper=(.88, .76))
        slab(base, TEAM, (cx, cy, .44), (w * .84, d * 1.06, .34), rot=(0, 0, rot_z),
             chamfer=.05, level=1)

    # 2) Four 45-Degree Sloped Octagonal Corner Buttress Walls (sealing the octagon!)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ang = 45 if (sx * sy < 0) else -45
            cx, cy = sx * 1.66, sy * 1.66
            slab(base, STEEL, (cx, cy, .74), (1.82, .86, 1.04), rot=(0, 0, ang), chamfer=.10)
            slab(base, BONE, (cx, cy, 1.66), (1.76, .84, .94), rot=(0, 0, ang),
                 chamfer=.14, taper=(.86, .76))
            # Iconic Royal-Blue Diagonal Armored Buttress Rib on each corner face!
            slab(base, TEAM, (sx * 1.88, sy * 1.88, 1.24), (.46, .52, 1.78),
                 rot=(0, 0, ang), chamfer=.06, taper=(.90, .72))
            # Subtle glowing cyan corner slit accent (LOD 0)
            slab(base, LAMP, (sx * 1.98, sy * 1.98, 1.86), (.34, .08, .08),
                 rot=(0, 0, ang), level=0)

    # 3) Front (-Y) Hangar Gate Wall Piers & Heavy Armored Portal Header (Opening: x in [-1.22, +1.22])
    for s in (-1, 1):
        # Thick flanking armored gate piers (wide enough to conceal retracted blast doors!)
        base.box(STEEL, (s * 1.86, -2.26, 1.06), (1.28, .88, 1.64), .10)
        slab(base, BONE, (s * 1.86, -2.30, 1.72), (1.24, .82, .82), chamfer=.12, taper=(.90, .80))
        base.box(TEAM, (s * 1.86, -2.72, .72), (.54, .18, .92), .05, level=1)
        # Beveled dark gate jamb pillars flanking the hangar doorway
        base.box(DARK, (s * 1.28, -2.56, 1.08), (.22, .56, 1.84), .04)
        # Industrial hazard-pattern accent bars along outer door jambs (LOD 0)
        for k in range(5):
            base.box(TEAM if k % 2 == 0 else LAMP,
                     (s * 1.24, -2.845, .36 + k * .32), (.11, .03, .14), level=0)

    # Heavy Armored Gate Lintel Beam spanning above the 2.44m wide Hangar Opening
    base.box(DARK, (0.0, -2.52, 2.08), (2.82, .74, .34), .06)
    slab(base, BONE, (0.0, -2.42, 2.26), (2.74, .68, .26), chamfer=.08, taper=(.92, .82))
    base.box(TEAM, (0.0, -2.84, 2.18), (1.96, .16, .16), .04)
    # Bright glowing cyan overhead hangar doorway light strip (Front & Iso Views!)
    base.box(LAMP, (0.0, -2.86, 1.98), (1.76, .08, .11))

    # 4) Hollow 16-Segment Circular Upper Rim Framing the Open Central Assembly Bay (z = 2.04 to 2.34)
    n_rim = 16
    r_rim = 1.92
    seg_w = 2.0 * r_rim * sin(pi / n_rim) * 1.06
    for k in range(n_rim):
        ang = k * (2 * pi / n_rim)
        rx = r_rim * cos(ang)
        ry = r_rim * sin(ang)
        rot_z = ang * 180 / pi + 90.0
        slab(base, STEEL, (rx, ry, 2.16), (seg_w, .38, .28), rot=(0, 0, rot_z), chamfer=.04)
        slab(base, BONE, (rx, ry, 2.31), (seg_w * .94, .30, .10), rot=(0, 0, rot_z),
             chamfer=.02, level=1)
        if k % 2 == 0:
            slab(base, TEAM, (rx * 1.04, ry * 1.04, 2.26), (seg_w * .45, .36, .14),
                 rot=(0, 0, rot_z), chamfer=.02, level=1)

    # 5) Bi-Parting Armored Hangar Blast Doors (Slide cleanly ±1.16m into flanking piers on deploy!)
    for s, label in ((-1, 'L'), (1, 'R')):
        door = m.part('HangarDoor' + label, base, (s * .61, -2.42, 1.06))
        door.box(DARK, (s * .61, -2.42, 1.06), (1.20, .18, 1.78), .03)
        door.box(STEEL, (s * .61, -2.49, 1.06), (1.04, .09, 1.56), .03, level=1)
        door.box(TEAM, (s * .61, -2.53, 1.06), (.94, .05, .34), .02, level=1)
        door.box(LAMP, (s * .61, -2.55, 1.06), (.72, .03, .08), level=0)
        # Diagonal door lock brace bars
        for dz in (-.52, .52):
            door.box(BONE, (s * .61, -2.53, 1.06 + dz), (.86, .06, .14), .02, level=1)

        # Slide outward on deploy (opening full 2.32m wide hangar gate!) & slam shut on fold
        door.motion('deploy', 'x', [(0, 0), (.14, s * .14), (.56, s * 1.14), (.70, s * 1.16), (1, s * 1.16)])
        door.motion('fold', 'x', [(0, s * 1.16), (.28, s * 1.16), (.76, s * .08), (1, 0)])

    # 6) Wide Sloped Armored Deployment Ramp (-Y Front: y = -2.56 to -4.32)
    base.box(DARK, (0.0, -2.68, .12), (2.68, .44, .24), .04)
    # Main sloped steel walk/drive ramp deck reaching flush down to ground z = 0.00!
    slab(base, STEEL, (0.0, -3.50, .11), (2.48, 1.66, .14), rot=(-6, 0, 0), chamfer=.04)
    # Anti-slip ribbed traction plates across the ramp surface (LOD 0-1)
    for k in range(6):
        ry = -2.84 - k * .26
        rz = .18 - k * .026
        base.box(DARK, (0.0, ry, rz), (1.96, .11, .04), .01, level=1)
        base.box(SILVER, (0.0, ry, rz + .018), (.86, .06, .02), level=0)
    # Armored ceramic-white side curbs & glowing cyan runway guide rails along both ramp edges!
    for s in (-1, 1):
        slab(base, BONE, (s * 1.32, -3.48, .18), (.22, 1.72, .22), rot=(-6, 0, 0), chamfer=.04)
        slab(base, TEAM, (s * 1.32, -3.48, .28), (.16, 1.32, .06), rot=(-6, 0, 0), level=1)
        slab(base, LAMP, (s * 1.14, -3.50, .18), (.07, 1.48, .04), rot=(-6, 0, 0), level=1)

    # Godot Gameplay Unit Spawn & Exit Rally Reference Markers
    m.part('SpawnPoint', m.root, (0.0, -2.05, .18))
    m.part('DeployExit', m.root, (0.0, -4.45, .05))


# ---------------------------------------------------------------------------
# 2. Central Robotic Assembly Bay (Rotating Stage + 4 Articulated Welding Arms)
# ---------------------------------------------------------------------------

def build_central_assembly_bay(m, base):
    """Rotating holographic assembly turntable + 4 articulated robotic welding arms."""
    # 1. Central Rotating Assembly Stage carrying a standing Mecha frame being built
    stage = m.part('AssemblyStage', base, (0.0, 0.0, .54))
    stage.rod(DARK, (0.0, 0.0, .48), (0.0, 0.0, .62), .94, 16, .88)
    stage.rod(STEEL, (0.0, 0.0, .60), (0.0, 0.0, .66), .82, 16, .78, level=1)
    stage.rod(LAMP, (0.0, 0.0, .64), (0.0, 0.0, .69), .72, 16, .68)
    stage.rod(ACCENT, (0.0, 0.0, .68), (0.0, 0.0, .82), .68, 16, .58, level=0)  # holo projection aura

    # Standing Mecha Infantry Frame being fabricated in the center of the assembly bay!
    build_exo_frame(stage, (0.0, 0.0, .68), scale=1.08, glowing_core=True)

    # Stage animations: slow display rotation in idle, faster production spin, lower on deploy!
    stage.motion('idle_loop', 'rz', [(k / 24, 360.0 * k / 24) for k in range(25)])
    stage.motion('produce_loop', 'rz', [(k / 24, 360.0 * k / 24) for k in range(25)])
    stage.motion('deploy', 'z', [(0, 0), (.24, -.08), (.68, -.58), (1, -.58)])
    stage.motion('fold', 'z', [(0, -.58), (.32, -.58), (.82, -.04), (1, 0)])

    # 2. Four Articulated Industrial Robotic Welding Arms mounted around the circular pit rim
    # Mounted at (s * 1.62, sy * 0.66, 2.06) so pure local 'ry' pitches each arm straight IN/OUT!
    arm_specs = [
        (-1, -1, 'FL', 0.0),
        (1,  -1, 'FR', .25),
        (-1,  1, 'RL', .50),
        (1,   1, 'RR', .75),
    ]
    for s, sy, tag, phase in arm_specs:
        px, py, pz = s * 1.62, sy * .66, 2.06
        # Heavy armored pedestal bolted to the inner circular assembly bay rim
        base.rod(DARK, (px, py, 1.84), (px, py, 2.12), .22, 10, .18)
        base.rod(TEAM, (px, py, 2.04), (px, py, 2.14), .19, 10, .16, level=1)

        arm = m.part('WeldArm' + tag, base, (px, py, pz))
        p0 = Vector((px, py, pz))
        p1 = Vector((s * 1.24, sy * .42, 2.52))
        p2 = Vector((s * .68, sy * .18, 2.06))
        p_tip = Vector((s * .44, sy * .10, 1.86))

        # Lower shoulder yoke & rising robotic boom
        arm.rod(STEEL, tuple(p0), tuple(p1), .11, 8, .095)
        arm.rod(BONE, tuple(p0 + (p1 - p0) * .18), tuple(p1 - (p1 - p0) * .16), .125, 8, .11, level=1)
        arm.rod(DARK, (p1.x, p1.y - .12, p1.z), (p1.x, p1.y + .12, p1.z), .125, 10, .125)
        # Upper forearm reaching cleanly down toward the central mecha torso
        arm.rod(DARK, tuple(p1), tuple(p2), .088, 8, .072)
        arm.rod(BONE, tuple(p1 + (p2 - p1) * .16), tuple(p2 - (p2 - p1) * .18), .098, 8, .084, level=1)
        # Welding wrist emitter & glowing cyan laser weld beam converging on the mecha!
        arm.rod(TEAM, tuple(p2), tuple(p_tip), .055, 8, .032)
        arm.rod(LAMP, tuple(p_tip), tuple(p_tip + (Vector((0, 0, 1.66)) - p_tip) * .45),
                .022, 6, .012, level=0)
        arm.rod(ACCENT, tuple(p_tip), tuple(Vector((s * .20, sy * .04, 1.72))),
                .036, 6, .014, level=0)

        # Pure single-axis 'ry' animations:
        # s=-1 (Left arm): +ry pitches IN/DOWN, -ry retracts OUT/UP.
        # s=+1 (Right arm): -ry pitches IN/DOWN, +ry retracts OUT/UP.
        waves(arm, 'idle_loop', 'ry', -s * 2.5, phase=phase)
        waves(arm, 'produce_loop', 'ry', -s * 14.0, phase=phase, cycles=2)
        arm.motion('fire_ground', 'ry', [(0, 0), (.25, -s * 12), (.70, -s * 8), (1, 0)])
        # Retract arms cleanly upward-outward during deploy while finished robot drops down!
        arm.motion('deploy', 'ry', [(0, 0), (.24, s * 22), (.64, s * 26), (1, s * 26)])
        arm.motion('fold', 'ry', [(0, s * 26), (.34, s * 26), (.78, s * 2), (1, 0)])


# ---------------------------------------------------------------------------
# 3. Twin Cylindrical Exo-Fabrication Silos (Left Flank, -X)
# ---------------------------------------------------------------------------

def build_exo_silos(m, base):
    """Twin tall glowing translucent cyan fabrication silos with suspended mecha frames inside."""
    sx = -3.30
    silo_ys = (-.78, .82)

    # Structural armored base deck & walkway bridging both silos solidly to main hull
    base.box(DARK, (-2.88, .02, .22), (1.92, 2.86, .44), .10)
    base.box(STEEL, (-2.62, .02, .48), (1.06, 2.26, .18), .06, level=1)
    # Elevated armored twin girder bridge linking the two tall silo tops together!
    for z_br in (2.55, 3.24):
        base.box(DARK, (sx, .02, z_br), (.34, 1.54, .22), .04, level=1)
        base.box(STEEL, (sx, .02, z_br + .08), (.22, 1.48, .08), .02, level=1)
    # Structural bridge tying silos directly into left fortress wall
    base.box(DARK, (-2.58, .02, 2.04), (.96, .84, .34), .05, level=1)

    for idx, (sy, label, phase) in enumerate(((silo_ys[0], 'F', 0.0), (silo_ys[1], 'R', .5))):
        # Heavy stepped circular silo pedestal base (z = 0.0 to 0.88)
        base.rod(DARK, (sx, sy, .02), (sx, sy, .66), .76, 14, .72)
        base.rod(STEEL, (sx, sy, .62), (sx, sy, .84), .70, 14, .66)
        base.rod(BONE, (sx, sy, .78), (sx, sy, .92), .68, 14, .64, level=1)
        # Glowing cyan luminous cryo-suspension floor pad inside silo
        base.rod(LAMP, (sx, sy, .88), (sx, sy, .96), .54, 14, .50)

        # 4 Dark External Vertical Structural Cage Columns framing the glass tube
        for k in range(4):
            ang = radians(45 + k * 90)
            px = sx + .64 * cos(ang)
            py = sy + .64 * sin(ang)
            base.rod(DARK, (px, py, .84), (px, py, 3.16), .068, 8, .068)
            base.rod(STEEL, (px, py, 1.15), (px, py, 2.85), .078, 8, .078, level=1)

        # Glowing Cyan Curved Plasma Feed Pipes arcing along outer silo wall (Iso Render!)
        for p_ang in (radians(180), radians(235 if idx == 0 else 125)):
            dx, dy = cos(p_ang), sin(p_ang)
            ctrl = [
                Vector((sx + dx * .64, sy + dy * .64, 1.05)),
                Vector((sx + dx * .80, sy + dy * .80, 1.60)),
                Vector((sx + dx * .80, sy + dy * .80, 2.38)),
                Vector((sx + dx * .64, sy + dy * .64, 2.94)),
            ]
            pts = [catmull_point(ctrl, k / 5) for k in range(6)]
            for a, b in zip(pts, pts[1:]):
                base.rod(LAMP, tuple(a), tuple(b), .030, 6, .030, level=0)

        # Tall Translucent Glowing Cyan Glass Containment Cylinder (BS_SiloGlass, z = 0.90 to 3.12!)
        base.rod(ACCENT, (sx, sy, .90), (sx, sy, 3.12), .58, 16, .58)

        # Domed Ceramic-White & Royal-Blue Armored Silo Cap + Glowing Skylight Ring (Top View!)
        base.rod(DARK, (sx, sy, 3.08), (sx, sy, 3.24), .70, 16, .68)
        base.rod(BONE, (sx, sy, 3.22), (sx, sy, 3.48), .68, 16, .58)
        base.rod(TEAM, (sx, sy, 3.44), (sx, sy, 3.58), .54, 16, .46)
        base.rod(LAMP, (sx, sy, 3.54), (sx, sy, 3.61), .38, 14, .34)
        base.rod(DARK, (sx, sy, 3.58), (sx, sy, 3.63), .26, 12, .22, level=1)

        # Suspended Standing Mecha Exo-Frame floating cleanly INSIDE the glass silo!
        mech = m.part('SiloMech' + label, base, (sx, sy, 1.12))
        build_exo_frame(mech, (sx, sy, 1.12), scale=.96, glowing_core=True)
        waves(mech, 'idle_loop', 'z', .045, phase=phase)
        waves(mech, 'produce_loop', 'z', .085, phase=phase, cycles=2)


# ---------------------------------------------------------------------------
# 4. Command & Radar Tower (Back-Right Corner, +X, +Y)
# ---------------------------------------------------------------------------

def build_command_tower(m, base):
    """Elevated armored command bridge, spinning radar dish, solar panels & comms masts."""
    tx, ty = 1.56, 1.58

    # Tower Armored Pedestal & Tapered Neck rising cleanly out of back-right bunker corner
    base.box(STEEL, (tx, ty, 2.38), (1.24, 1.24, .68), .14)
    base.box(DARK, (tx, ty, 2.86), (.98, .98, .44), .12)

    # Flared Royal-Blue & Ceramic-White Command Observation Bridge Deck (z = 3.04 to 3.80)
    slab(base, TEAM, (tx, ty, 3.24), (1.36, 1.36, .34), chamfer=.22, taper=(1.12, 1.12))
    # Dark wrap-around panoramic armored control windows + glowing cyan interior console line
    slab(base, INK, (tx, ty, 3.52), (1.32, 1.32, .26), chamfer=.22)
    slab(base, LAMP, (tx, ty, 3.50), (1.35, 1.35, .055), chamfer=.22, level=0)
    # Overhanging white beveled tower roof cap
    slab(base, BONE, (tx, ty, 3.74), (1.50, 1.50, .20), chamfer=.26, taper=(.90, .90))
    slab(base, TEAM, (tx, ty, 3.85), (1.18, 1.18, .08), chamfer=.18, level=1)

    # 1. Continuously Spinning Parabolic Radar Dish on Front-Left Tower Roof!
    rx, ry, rz = tx - .30, ty - .16, 3.92
    base.rod(DARK, (rx, ry, 3.84), (rx, ry, 3.96), .16, 10, .14)
    radar = m.part('RadarDish', base, (rx, ry, rz))
    radar.rod(STEEL, (rx, ry, 3.94), (rx, ry, 4.18), .068, 8, .056)
    p_back = (rx, ry + .08, 4.24)
    p_mid = (rx, ry - .02, 4.32)
    p_rim = (rx, ry - .16, 4.44)
    p_tip = (rx, ry - .32, 4.58)
    radar.rod(DARK, p_back, p_mid, .085, 14, .34)
    radar.rod(BONE, p_mid, p_rim, .36, 14, .32)
    radar.rod(SILVER, p_mid, (rx, ry - .09, 4.38), .29, 14, .26, level=1)
    radar.rod(STEEL, p_mid, p_tip, .026, 6, .014, level=1)
    radar.rod(LAMP, p_tip, (rx, ry - .36, 4.61), .036, 6, .022, level=0)

    for clip, turns in (('idle_loop', 1), ('produce_loop', 2), ('deploy', 1), ('fold', 1)):
        radar.motion(clip, 'rz', [(k / 24, 360.0 * turns * k / 24) for k in range(25)])

    # 2. Twin Angled Royal-Blue Solar Panels on Tower Roof (Design Sheet Iso View!)
    for sx_p, sy_p in ((tx + .34, ty - .22), (tx + .24, ty + .34)):
        base.rod(STEEL, (sx_p, sy_p, 3.84), (sx_p, sy_p, 4.02), .038, 6, .032, level=1)
        slab(base, DARK, (sx_p, sy_p, 4.06), (.42, .34, .04), rot=(28, 0, -18), chamfer=.02, level=1)
        slab(base, TEAM, (sx_p, sy_p, 4.08), (.36, .28, .025), rot=(28, 0, -18), level=1)

    # 3. Tall Comms Spire & Secondary Antennae rising to z = 5.32m!
    build_antenna(m, base, (tx + .08, ty + .22, 3.86), height=1.46, label='Tower0', beacon=False, sway_deg=2.0)
    build_antenna(m, base, (tx - .12, ty + .36, 3.86), height=.96, label='Tower1', beacon=False, sway_deg=1.5)
    # Secondary rear comms mast on back-left roof parapet (Front & Side Views!)
    base.box(STEEL, (-.68, 2.06, 2.34), (.92, .56, .26), .06, level=1)
    build_antenna(m, base, (-.92, 2.06, 2.46), height=1.18, label='Roof0', beacon=False, sway_deg=1.5)
    build_antenna(m, base, (-.76, 2.06, 2.46), height=.76, label='Roof1', beacon=False, sway_deg=1.2)


# ---------------------------------------------------------------------------
# 5. Weapons Calibration Deck (Right Flank, +X): Coils, Cranes & Supply Crates
# ---------------------------------------------------------------------------

def build_calibration_deck(m, base):
    """Lower right-flank technical calibration terrace with glowing coils, cranes & crates."""
    # Main Armored Concrete & Steel Platform Terrace (x = 2.20 to 4.18, y = -1.42 to 1.42)
    base.box(DARK, (3.18, 0.0, .28), (2.06, 2.94, .56), .12)
    base.box(STEEL, (3.18, 0.0, .59), (1.96, 2.82, .08), .08)
    base.box(TEAM, (4.16, 0.0, .26), (.14, 2.24, .34), .04, level=1)
    # Perimeter Industrial Safety Railings around deck edge (LOD 1)
    for rx, ry, w_r, d_r in (
        (4.12, 0.0, .05, 2.66),
        (3.26, -1.36, 1.72, .05),
        (3.26, 1.36, 1.72, .05),
    ):
        base.box(STEEL, (rx, ry, .88), (w_r, d_r, .04), level=1)
    for px, py in ((4.12, -1.34), (4.12, -.46), (4.12, .46), (4.12, 1.34),
                   (3.30, -1.34), (2.56, -1.34), (3.30, 1.34)):
        base.rod(DARK, (px, py, .62), (px, py, .90), .030, 6, .028, level=1)

    # 1. Twin Glowing Cyan Cylindrical Plasma Calibration Coils (Design Sheet & Iso Render!)
    for cx, cy, h_coil in ((2.94, .96, .84), (3.54, -.04, .68)):
        base.rod(DARK, (cx, cy, .62), (cx, cy, .78), .40, 12, .36)
        base.rod(DARK, (cx, cy, .76), (cx, cy, .78 + h_coil), .22, 10, .22)
        # Stacked glowing cyan capacitor coil rings + translucent plasma aura!
        n_rings = 5 if h_coil > .75 else 4
        for k in range(n_rings):
            rz = .84 + k * (h_coil - .16) / max(1, n_rings - 1)
            base.rod(LAMP, (cx, cy, rz - .032), (cx, cy, rz + .032), .30, 12, .30)
            base.rod(ACCENT, (cx, cy, rz - .044), (cx, cy, rz + .044), .34, 12, .34, level=0)
        # Armored top coil cap
        base.rod(STEEL, (cx, cy, .76 + h_coil), (cx, cy, .90 + h_coil), .34, 12, .26)
        base.rod(TEAM, (cx, cy, .88 + h_coil), (cx, cy, .95 + h_coil), .22, 10, .18, level=1)

    # 2. Primary Articulated Jib Calibration Crane (sweeps actively in produce_loop!)
    kx, ky = 3.86, .76
    base.box(DARK, (kx, ky, .76), (.34, .34, .28), .04)
    crane = m.part('DeckCrane', base, (kx, ky, .86))
    # Tall vertical steel crane mast & counterweight boom
    crane.box(STEEL, (kx, ky, 1.48), (.18, .18, 1.24), .03)
    crane.box(DARK, (kx, ky, 2.08), (.28, .28, .24), .04)
    crane.box(TEAM, (kx + .16, ky, 2.10), (.24, .24, .18), .03, level=1)
    # Horizontal jib boom extending inward over the calibration coils & crates
    crane.box(STEEL, (kx - .46, ky, 2.12), (1.06, .14, .14), .025)
    crane.rod(DARK, (kx, ky, 2.26), (kx - .86, ky, 2.16), .024, 6, .020, level=1)
    # Hanging cable hoist & metallic calibration claw hook
    crane.rod(SILVER, (kx - .86, ky, 2.08), (kx - .86, ky, 1.62), .016, 6, .016, level=1)
    crane.box(DARK, (kx - .86, ky, 1.56), (.11, .11, .12), .02, level=1)

    waves(crane, 'idle_loop', 'rz', 6.0)
    waves(crane, 'produce_loop', 'rz', 32.0)

    # 3. Secondary Compact Front Deck Jib Hoist & Armored Supply Crates
    base.box(STEEL, (2.68, -1.04, 1.06), (.16, .16, .88), .025, level=1)
    base.box(DARK, (2.98, -1.04, 1.44), (.68, .12, .12), .02, level=1)
    base.rod(SILVER, (3.26, -1.04, 1.40), (3.26, -1.04, 1.12), .014, 6, .014, level=0)

    # Armored supply crates & calibration console neatly placed on front calibration deck
    for cx, cy, sz, mat in (
        (3.26, -.94, (.34, .34, .32), STEEL),
        (3.68, -.86, (.36, .32, .38), BONE),
        (3.52, -1.12, (.28, .24, .22), DARK),
    ):
        base.box(mat, (cx, cy, .63 + sz[2] * .5), sz, .03, level=1)
        base.box(TEAM, (cx, cy, .63 + sz[2] + .015), (sz[0] * .75, sz[1] * .75, .03), level=0)


# ---------------------------------------------------------------------------
# Main Mecha Infantry Factory Assembly
# ---------------------------------------------------------------------------

def build_robot_factory(lod):
    m = Model('RobotFactory', 30, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_octagonal_hull_and_ramp(m, base)
    build_central_assembly_bay(m, base)
    build_exo_silos(m, base)
    build_command_tower(m, base)
    build_calibration_deck(m, base)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='robot_factory',
        build_fn=build_robot_factory,
        theme=FACTORY_THEME,
        accent_cfg=SILO_GLASS,
        ref_image=REF_IMAGE,
        light_scale=2.8,
        cam_views=[('hero', (.66, -1, .56)), ('front', (0, -1, .10)),
                   ('side', (-1, 0, .10)), ('back', (0, 1, .10))],
        extra_clips=EXTRA_CLIPS,
    )