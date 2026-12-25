"""Standalone Titan Thor script (heavy juggernaut build matching Thor_3d.png).
Uses shared heroic chassis & exporter from titan_core.py.
"""
from pathlib import Path
import argparse
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from titan_core import *

THEME = {
    'bone': (.80, .85, .90),
    'team': (.02, .20, .84),
    'lamp': (.06, .92, 1.0),
}
ACCENT_CFG = {
    'name': 'BS_Crimson',
    'color': (.92, .16, .14),
    'metal': .28,
    'rough': .28,
    'alpha': 1.0,
    'emission': 1.6,
}
REF_IMAGE = 'Thor_3d.png'


def oriented_prism(part, m, center, e1, e2, e3, sections, chamfer_ratio=.18, level=2):
    """Sweep convex chamfered cross-sections along right-handed basis (e1, e2, e3).
    sections: list of (pos_along_e3, size_e1, size_e2) in strictly increasing pos order.
    """
    if part.lod > level:
        return
    if part.lod == 2 and len(sections) > 2:
        sections = [sections[0], sections[-1]]
    rings = []
    for k, s1, s2 in sections:
        c = chamfer_ratio * min(s1, s2) if part.lod < 2 else 0.0
        ring = []
        for a, b in corners(s1, s2, c):
            p = center + e1 * a + e2 * b + e3 * k
            ring.append((p.x, p.y, p.z))
        rings.append(ring)
    part.solid(rings, m)


def build_mjolnir(m, arm_r):
    """Build precision-aligned Mjolnir war hammer in Thor's right hand (-X)."""
    p_grip = Vector((-1.05, -.50, 2.14))
    # Shaft angles upward, outward (-X), and forward (-Y) completely clear of pauldron
    u_shaft = Vector((-0.44, -0.40, 0.80)).normalized()
    # Striking axis perpendicular to shaft, aimed cleanly forward-down for overhead smash
    strike_hint = Vector((-0.18, -0.96, -0.10))
    v_strike = (strike_hint - u_shaft * strike_hint.dot(u_shaft)).normalized()
    w_depth = u_shaft.cross(v_strike).normalized()  # (w_depth, u_shaft, v_strike) is right-handed

    p_butt = p_grip - u_shaft * .54
    p_collar = p_grip + u_shaft * .70
    p_head = p_grip + u_shaft * 1.06

    hammer = m.part('Mjolnir', arm_r, tuple(p_grip))

    # 1. Ribbed Handle, Pommel & Reinforced Neck Collar
    hammer.rod(DARK, tuple(p_butt), tuple(p_grip + u_shaft * .18), .062, 8, .058)
    hammer.rod(STEEL, tuple(p_grip + u_shaft * .16), tuple(p_head - u_shaft * .24), .054, 8, .054)
    hammer.rod(TEAM, tuple(p_butt - u_shaft * .06), tuple(p_butt + u_shaft * .05), .088, 8, .076)
    hammer.rod(LAMP, tuple(p_butt - u_shaft * .10), tuple(p_butt - u_shaft * .05), .066, 8, .052, level=1)
    # Grip wrapping rings (LOD 0-1)
    for k in range(4):
        q = p_butt + u_shaft * (.12 + k * .11)
        hammer.rod(STEEL, tuple(q), tuple(q + u_shaft * .035), .068, 8, .068, level=1)
    # Neck collar & heavy mounting flange under hammer head
    hammer.rod(TEAM, tuple(p_collar), tuple(p_head - u_shaft * .22), .105, 8, .125)
    hammer.rod(LAMP, tuple(p_collar + u_shaft * .06), tuple(p_collar + u_shaft * .11), .114, 8, .114, level=0)

    # 2. Central Recessed Dark Mechanical Core & Glowing Side Energy Vents
    oriented_prism(hammer, DARK, p_head, w_depth, u_shaft, v_strike,
                   [(-.20, .44, .46), (.20, .44, .46)], chamfer_ratio=.16)
    for s in (-1, 1):
        # Royal blue structural clamp frames flanking the central core
        oriented_prism(hammer, TEAM, p_head, w_depth, u_shaft, v_strike,
                       [(s * .16, .48, .50), (s * .23, .48, .50)] if s > 0
                       else [(-.23, .48, .50), (-.16, .48, .50)],
                       chamfer_ratio=.16, level=1)
        # 4 glowing horizontal cyan energy vents on front (+w) & back (-w) faces of core
        for j in range(4):
            off_u = -.11 + j * .073
            c_vent = p_head + w_depth * (s * .225) + u_shaft * off_u
            oriented_prism(hammer, LAMP, c_vent, w_depth, u_shaft, v_strike,
                           [(-.12, .035, .038), (.12, .035, .038)], chamfer_ratio=0.0, level=0)

    # 3. Twin Massive Chamfered Striking Blocks (iconic Mjolnir silhouette)
    # Front-ward striking block (+v_strike)
    oriented_prism(hammer, BONE, p_head, w_depth, u_shaft, v_strike,
                   [(.19, .46, .48), (.24, .56, .58), (.50, .56, .58), (.58, .40, .42)],
                   chamfer_ratio=.22)
    # Rear-ward striking block (-v_strike)
    oriented_prism(hammer, BONE, p_head, w_depth, u_shaft, v_strike,
                   [(-.58, .40, .42), (-.50, .56, .58), (-.24, .56, .58), (-.19, .46, .48)],
                   chamfer_ratio=.22)

    # Recessed glowing cyan impact plates on both outer striking faces
    for s in (-1, 1):
        p_face = p_head + v_strike * (s * .575)
        oriented_prism(hammer, DARK, p_face, w_depth, u_shaft, v_strike,
                       [(-.02, .30, .32), (.02, .30, .32)], chamfer_ratio=.20, level=1)
        oriented_prism(hammer, LAMP, p_head + v_strike * (s * .595), w_depth, u_shaft, v_strike,
                       [(-.015, .21, .23), (.015, .21, .23)], chamfer_ratio=.18, level=0)
        # Side armor trim stripes along striking blocks
        for sw in (-1, 1):
            p_side = p_head + v_strike * (s * .37) + w_depth * (sw * .282)
            oriented_prism(hammer, TEAM, p_side, w_depth, u_shaft, v_strike,
                           [(-.10, .03, .22), (.10, .03, .22)], chamfer_ratio=0.0, level=1)

    # 4. Top Hammer Crown Cap & Glowing Arc Node (+u_shaft face)
    p_top = p_head + u_shaft * .23
    hammer.rod(TEAM, tuple(p_top), tuple(p_top + u_shaft * .06), .16, 10, .14, level=1)
    hammer.rod(LAMP, tuple(p_top + u_shaft * .05), tuple(p_top + u_shaft * .09), .10, 10, .09, level=0)

    # 5. Crackling Cyan Lightning Arcs Tightly Wrapping the Hammer Head (LOD 0)
    arc_chains = [
        [p_head + v_strike * .56 + u_shaft * .18 + w_depth * .16,
         p_head + v_strike * .32 + u_shaft * .35 + w_depth * .24,
         p_head + v_strike * .02 + u_shaft * .34 + w_depth * .12,
         p_head - v_strike * .34 + u_shaft * .35 - w_depth * .18,
         p_head - v_strike * .56 + u_shaft * .14 - w_depth * .16],
        [p_head + v_strike * .54 - u_shaft * .18 - w_depth * .18,
         p_head + v_strike * .22 - u_shaft * .34 - w_depth * .26,
         p_head - v_strike * .24 - u_shaft * .32 + w_depth * .22,
         p_head - v_strike * .54 - u_shaft * .14 + w_depth * .18],
    ]
    for chain in arc_chains:
        for a, b in zip(chain, chain[1:]):
            hammer.rod(LAMP, tuple(a), tuple(b), .017, 4, .012, level=0)

    m.part('GroundMuzzle', hammer, tuple(p_head + v_strike * .66))
    return hammer


def build_thor(lod):
    m = Model('Thor', 25, lod)
    rig = build_heroic_chassis(m)
    yaw, head, arm_r, arm_l = rig['yaw'], rig['head'], rig['arm_r'], rig['arm_l']

    # 1. Heavy Juggernaut Chest Armor & 5 Glowing Circular Arc Reactors
    slab(yaw, TEAM, (0, -.36, 3.30), (.68, .22, .22), rot=(18, 0, 0), chamfer=.04)
    for s in (-1, 1):
        # Broad heavy pectoral overlay plates
        slab(yaw, BONE, (s * .44, -.32, 3.12), (.56, .34, .46), rot=(10, s * 10, -s * 14),
             chamfer=.07, taper=(.88, .92))
        # Forward circular shoulder-chest mechanical joints
        yaw.rod(DARK, (s * .74, -.26, 3.14), (s * .78, -.40, 3.14), .16, 10, .14, level=1)
        yaw.rod(TEAM, (s * .76, -.36, 3.14), (s * .78, -.43, 3.14), .12, 10, .11, level=1)
        yaw.rod(LAMP, (s * .77, -.41, 3.14), (s * .78, -.45, 3.14), .065, 8, .06, level=0)

    # Central large Arc Reactor + 4 surrounding nodes connected by glowing energy conduits
    yaw.rod(DARK, (0, -.38, 2.98), (0, -.52, 2.98), .24, 12, .21)
    yaw.rod(TEAM, (0, -.47, 2.98), (0, -.54, 2.98), .19, 12, .18, level=1)
    yaw.rod(LAMP, (0, -.52, 2.98), (0, -.57, 2.98), .14, 10, .13)
    for dx, dz in ((-.34, .18), (.34, .18), (-.28, -.20), (.28, -.20)):
        yaw.rod(DARK, (dx, -.38, 2.98 + dz), (dx * 1.05, -.50, 2.98 + dz), .145, 10, .13, level=1)
        yaw.rod(LAMP, (dx * 1.04, -.48, 2.98 + dz), (dx * 1.06, -.54, 2.98 + dz), .092, 8, .085, level=0)
        yaw.rod(LAMP, (0, -.51, 2.98), (dx * 1.02, -.50, 2.98 + dz), .024, 4, .024, level=0)

    # 2. Bulky Layered Thor Pauldrons (mounted on ArmR/ArmL so they animate cleanly!)
    for arm, s in ((arm_r, -1), (arm_l, 1)):
        # Massive royal-blue outer collar + domed white pauldron cap
        slab(arm, TEAM, (s * 1.04, 0.0, 3.24), (.74, .82, .38), rot=(0, -s * 20, 0),
             chamfer=.10, taper=(.88, .92))
        slab(arm, BONE, (s * 1.08, 0.0, 3.34), (.68, .74, .26), rot=(0, -s * 22, 0),
             chamfer=.10, taper=(.80, .86))
        # Recessed circular cyan power dome built directly into the outer pauldron armor
        arm.rod(DARK, (s * 1.24, 0.0, 3.22), (s * 1.38, 0.0, 3.24), .22, 12, .19)
        arm.rod(TEAM, (s * 1.34, 0.0, 3.23), (s * 1.40, 0.0, 3.24), .18, 12, .16, level=1)
        arm.rod(LAMP, (s * 1.38, 0.0, 3.24), (s * 1.43, 0.0, 3.25), .12, 10, .10, level=0)
        #Glowing shoulder trim stripe
        slab(arm, LAMP, (s * 1.06, -.36, 3.26), (.34, .05, .045), rot=(0, -s * 20, 0), level=0)

    # 3. Heavy Gauntlets & Aligned Forearm 3-Missile Pods (both arms, zero hand clipping)
    # Right forearm micro-missile pod (aligned to -48 deg forearm slope)
    slab(arm_r, DARK, (-1.14, -.20, 2.40), (.15, .40, .24), rot=(-48, 6, 0), chamfer=.03, level=1)
    slab(arm_r, TEAM, (-1.12, -.22, 2.38), (.12, .44, .14), rot=(-48, 6, 0), chamfer=.02, level=1)
    for k in range(3):
        t = (k - 1) * .11
        py, pz = -.20 + t * .67, 2.40 - t * .74
        arm_r.rod(ACCENT, (-1.18, py, pz), (-1.24, py - .02, pz), .034, 6, .022, level=0)

    # Left forearm heavy gauntlet + micro-missile pod + twin wrist nozzles (aligned to -18 deg)
    slab(arm_l, BONE, (1.02, -.12, 2.24), (.36, .38, .48), rot=(-18, -5, 0), chamfer=.06)
    slab(arm_l, TEAM, (1.03, -.16, 2.10), (.38, .40, .18), rot=(-18, -5, 0), chamfer=.04)
    slab(arm_l, DARK, (1.17, -.10, 2.26), (.16, .26, .42), rot=(-18, -5, 0), chamfer=.03, level=1)
    for k in range(3):
        t = (k - 1) * .11
        py, pz = -.10 + t * .31, 2.26 + t * .95
        arm_l.rod(ACCENT, (1.22, py, pz), (1.28, py, pz), .034, 6, .022, level=0)
    for dy in (-.055, .055):
        arm_l.rod(STEEL, (1.16, -.12 + dy, 2.04), (1.16, -.16 + dy, 1.92), .042, 6, .036, level=1)

    # 4. Bulky Juggernaut Leg Overlays (Thighs & Knees)
    for s, label in ((-1, 'R'), (1, 'L')):
        thigh = m.parts['Thigh' + label]
        shin = m.parts['Shin' + label]
        slab(thigh, BONE, (s * .54, -.04, 1.72), (.22, .42, .68), rot=(-8, -s * 8, 0),
             chamfer=.05, level=1)
        slab(shin, TEAM, (s * .49, -.36, 1.30), (.32, .16, .38), rot=(14, 0, 0),
             chamfer=.05, taper=(.82, .88))

    # 5. Sleek Meaner Winged Norse Helmet (matches Thor_3d.png Detail Breakdown)
    # Royal blue central mohawk ridge + cyan forehead diamond + sleek rear antenna
    slab(head, TEAM, (0, -.02, 3.92), (.14, .48, .12), rot=(-8, 0, 0), chamfer=.03)
    slab(head, LAMP, (0, -.29, 3.80), (.09, .06, .13), rot=(16, 0, 0), chamfer=.02)
    head.rod(STEEL, (0, .10, 3.92), (0, .14, 4.22), .028, 6, .012, level=1)
    # Swept multi-layered winged ear fins (angled sharply back, no upright fork spikes)
    for s in (-1, 1):
        head.hub(s * .26, -.02, 3.66, .11, s, 1)
        head.rod(LAMP, (s * .29, -.02, 3.66), (s * .33, -.02, 3.66), .06, 8, .05, level=0)
        # Upper silver wing blade
        poly_slab(head, BONE, [(0, -.06), (s * .44, .16), (s * .54, .48), (s * .14, .28)], .055,
                  (s * .25, .06, 3.82), rot=(14, -s * 18, s * 22))
        # Lower royal-blue wing feather
        poly_slab(head, TEAM, [(0, -.05), (s * .36, .08), (s * .44, .32), (s * .10, .18)], .050,
                  (s * .26, .08, 3.74), rot=(14, -s * 12, s * 24), level=1)

    # 6. Heavy Twin-Coil Storm Backpack & Boosters
    yaw.box(TEAM, (0, .64, 3.24), (.74, .36, .34), .06, level=1)
    for s in (-1, 1):
        build_tesla_coil(
            yaw, (s * .44, .56, 3.38), (s * .74, .66, 4.34), scale=.96,
            arc_targets=[((s * .96, .62, 4.18), (s * 1.14, .54, 3.94))])
        yaw.rod(LAMP, (s * .34, .72, 2.52), (s * .42, .86, 2.34), .13, 8, .05, level=0)

    # 7. Precision Mjolnir War Hammer
    hammer = build_mjolnir(m, arm_r)

    # 8. Heavy Overhead Thunder Slam Animations
    arm_r.motion('fire_ground', 'rx', [(0, 0), (.20, 48), (.44, -86), (.78, -20), (1, 0)])
    hammer.motion('fire_ground', 'rx', [(0, 0), (.20, 18), (.44, -34), (.78, -8), (1, 0)])
    arm_l.motion('fire_ground', 'rx', [(0, 0), (.22, -30), (.66, -18), (1, 0)])
    yaw.motion('fire_ground', 'rz', [(0, 0), (.20, 18), (.44, -22), (1, 0)])

    return m


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument('--no-render', action='store_true')
    args = parser.parse_args(argv)

    end_frame = reset_clips()
    run_build(
        slug='thor',
        blend_name='BattleSpace_Thor.blend',
        build_fn=build_thor,
        theme=THEME,
        accent_cfg=ACCENT_CFG,
        frame_end=end_frame,
        light_scale=2.2,
        ref_image=REF_IMAGE,
        do_render=not args.no_render,
    )