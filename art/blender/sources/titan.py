"""Eight mythological Titans built on the Battle Space forge/studio pipeline.
Local -Y is forward, +Z is up. Blender 5, metres.
"""
from pathlib import Path
from math import cos, sin, pi
import sys
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, r"E:\Battle_Space_Titans\art\blender\sources")
from studio import *
from forge import *
from export import attach_clips

# Add metallic gold as the 4th material (fits export.attach_clips material_limit=4).
GOLD = 7
if len(PALETTE) == 7:
    PALETTE.append((.96, .44, .06))

CLIPS['deploy'] = (145, 36)
CLIPS['fold'] = (190, 36)

NAMES = ['Achilles', 'Anubis', 'Hades', 'Poseidon',
         'Vigilante', 'Thor', 'Wukong', 'Zeus']


def titan_materials():
    return create_materials() + [material('BS_Gold', PALETTE[GOLD], .74, .25)]


def shield(part, x, y, z, gold_rim=False):
    """Layered circular hoplite / Aegis energy shield facing -Y."""
    ring_mat = GOLD if gold_rim else TEAM
    part.rod(ring_mat, (x, y, z), (x, y - .09, z), .72, 16, .68)
    part.rod(BONE, (x, y - .09, z), (x, y - .15, z), .59, 16, .53)
    part.rod(LAMP, (x, y - .15, z), (x, y - .19, z), .38, 14, .34, level=1)
    part.rod(DARK, (x, y - .19, z), (x, y - .25, z), .24, 12, .16)
    part.rod(GOLD if gold_rim else LAMP, (x, y - .25, z), (x, y - .28, z), .09, 10, level=0)


def arm_blaster(m, parent, side, label, x, y, z):
    """Forearm-mounted dual-barrel plasma cannon for Vigilante."""
    parent.box(DARK, (x, y - .38, z - .16), (.34, .88, .28), .06)
    parent.box(TEAM, (x, y - .34, z - .02), (.28, .62, .09), .03, level=1)
    for dx in (-.08, .08):
        parent.rod(INK, (x + dx, y - .76, z - .16), (x + dx, y - 1.32, z - .16), .065, 8, cap=LAMP)
        parent.rod(STEEL, (x + dx, y - .88, z - .16), (x + dx, y - 1.06, z - .16), .082, 8, level=1)
    m.part('BlasterMuzzle' + label, parent, (x, y - 1.36, z - .16))


def wings(yaw, side):
    """Three-blade angular mechanical wing array (Vigilante & Zeus)."""
    for j in range(3):
        base_x = side * (.52 + .14 * j)
        tip_x = side * (1.72 + .26 * j)
        base_z = 2.66 - .16 * j
        tip_z = 3.52 - .44 * j
        mat = TEAM if j == 1 else BONE
        yaw.rod(DARK, (side * .34, .44, base_z), (base_x, .58, base_z), .085, 6, level=1)
        yaw.rod(mat, (base_x, .58, base_z), (tip_x, .78 + .06 * j, tip_z), .15, 6, .04)
        yaw.rod(LAMP, (base_x + side * .12, .56, base_z + .05),
                (tip_x - side * .12, .74 + .06 * j, tip_z - .04), .045, 6, .02, level=0)


def titan(m, kind):
    """Build one articulated mythological Titan."""
    # --- Pelvis & articulated IK legs ---
    hips = m.part('Pelvis', m.root, (0, 0, 1.48))
    hips.box(DARK, (0, 0, 1.48), (1.16, .66, .42), .14)
    hips.box(TEAM, (0, -.34, 1.42), (.48, .18, .44), .06, tilt=-12)
    hips.box(GOLD if kind in ('achilles', 'anubis', 'wukong', 'zeus') else BONE,
             (0, -.40, 1.46), (.26, .09, .24), .03, level=1, tilt=-12)
    hips.rod(INK, (0, 0, 1.66), (0, 0, 2.02), .44, 12)

    for s, label in [(-1, 'L'), (1, 'R')]:
        hip = (s * .56, 0, 1.48)
        knee = (s * .62, .28, .85)
        foot = (s * .68, 0, .22)
        leg(m, hips, s, hip, knee, foot, label, 0 if s == 1 else .5, .28)
        # Heavy Titan shin armor & sabaton overlay
        shin = m.parts['Shin' + label]
        shin.box(BONE, (s * .66, -.02, .58), (.52, .38, .66), .08, tilt=-18, bevel=.03)
        shin.box(TEAM, (s * .66, -.21, .76), (.34, .18, .24), .04, level=1)
        foot_p = m.parts['Foot' + label]
        foot_p.box(TEAM, (s * .68, -.10, .12), (.64, 1.08, .20), .09)

    # --- Upper Torso (GroundYaw) ---
    yaw, pitch = m.gun(hips, 'Ground', (0, 0, 2.28))
    yaw.shell(DARK, [(-.52, 0, 2.24, .76, .62), (-.16, 0, 2.34, 1.24, .92),
                     (.44, 0, 2.34, 1.16, .90), (.68, 0, 2.32, .84, .68)])
    yaw.shell(BONE, [(-.60, 0, 2.40, .86, .50), (-.20, 0, 2.46, 1.38, .64),
                     (.36, 0, 2.44, 1.28, .62)], .20)
    # Chest breastplate & arc reactor core
    yaw.box(TEAM, (0, -.58, 2.44), (.62, .22, .48), .08, tilt=10, bevel=.03)
    yaw.rod(INK, (0, -.64, 2.45), (0, -.72, 2.45), .19, 10)
    yaw.rod(LAMP, (0, -.70, 2.45), (0, -.75, 2.45), .13, 10)
    yaw.mark(0, -.32, 2.79, .54, GOLD if kind in ('anubis', 'wukong', 'zeus') else BONE)

    # Twin back thruster pods + layered pauldrons
    for s in [-1, 1]:
        yaw.rod(DARK, (s * .36, .48, 2.02), (s * .36, .48, 2.86), .22, 10, .18)
        yaw.rod(TEAM, (s * .36, .48, 2.78), (s * .36, .48, 2.94), .20, 10, .15, level=1)
        yaw.rod(LAMP, (s * .36, .48, 2.94), (s * .36, .48, 3.00), .13, 8, level=0)
        # Pauldrons
        px = s * .98
        yaw.box(DARK, (px, 0, 2.66), (.64, .82, .52), .12, tilt=0, yaw=0)
        yaw.box(BONE, (px + s * .06, 0, 2.74), (.74, .90, .38), .14, bevel=.04)
        yaw.box(GOLD if kind in ('anubis', 'wukong', 'zeus') else TEAM,
                (px + s * .08, 0, 2.92), (.56, .72, .12), .08, level=1)
        yaw.slits(px + s * .06, -.02, 2.99, .34, 3, .11)
        yaw.hub(px + s * .36, 0, 2.54, .22, s, 1)

    # Torso / back silhouette specials
    if kind == 'anubis':
        # Gold Pharaoh nemes collar ribs
        for s in [-1, 1]:
            for j in range(3):
                yaw.box(GOLD, (s * (.34 + .14 * j), -.46, 2.68 - .11 * j),
                        (.16, .26, .13), .02, level=1)
    elif kind == 'hades':
        # Swept dark obsidian shoulder spikes
        for s in [-1, 1]:
            yaw.rod(DARK, (s * .62, .08, 2.78), (s * 1.12, .26, 3.68), .22, 6, .03)
            yaw.rod(INK, (s * .96, .02, 2.84), (s * 1.48, .14, 3.42), .15, 6, .02, level=1)
    elif kind in ('vigilante', 'zeus'):
        for s in [-1, 1]:
            wings(yaw, s)
    if kind == 'zeus':
        # Segmented glowing cyan halo ring behind helmet
        for j in range(9):
            a = j * pi / 4
            cx, cz = .64 * cos(a), 3.16 + .64 * sin(a)
            yaw.rod(LAMP, (cx, .36, cz),
                    (.64 * cos(a + .36), .36, 3.16 + .64 * sin(a + .36)), .055, 6)

    # --- Head & Mythological Crown ---
    head = m.part('Head', yaw, (0, -.06, 2.88))
    head.box(BONE, (0, -.06, 3.10), (.56, .60, .54), .13, bevel=.03)
    head.box(INK, (0, -.34, 3.08), (.46, .12, .22), .03)
    head.box(LAMP, (0, -.40, 3.10), (.36, .05, .07), level=1)
    waves(head, 'idle_loop', 'rz', 11)
    waves(head, 'move_loop', 'z', .022, 0, 2)

    if kind == 'achilles':
        # Greek hoplite helmet crest
        head.box(TEAM, (0, .04, 3.52), (.12, .74, .34), .04, tilt=-8)
        head.box(GOLD, (0, -.06, 3.38), (.16, .58, .08), .02, level=1)
    elif kind == 'anubis':
        # Jackal snout & tall pointed ears
        head.box(DARK, (0, -.46, 3.00), (.24, .36, .20), .05, tilt=12)
        for s in [-1, 1]:
            head.rod(TEAM, (s * .20, -.04, 3.34), (s * .30, .04, 3.96), .12, 6, .02)
            head.rod(GOLD, (s * .20, -.08, 3.36), (s * .28, -.02, 3.84), .06, 6, .015, level=1)
    elif kind == 'hades':
        # Twin demon horns
        for s in [-1, 1]:
            head.rod(DARK, (s * .24, -.04, 3.30), (s * .48, -.06, 3.82), .11, 6, .025)
    elif kind == 'poseidon':
        # Coral / sea-king crown fins
        for s in [-1, 1]:
            for j in range(3):
                head.rod(LAMP, (s * (.16 + .09 * j), -.06, 3.32 - .04 * j),
                         (s * (.28 + .16 * j), .08, 3.74 - .06 * j), .065, 6, .015)
    elif kind == 'vigilante':
        for s in [-1, 1]:
            head.rod(TEAM, (s * .24, 0, 3.24), (s * .44, .22, 3.62), .06, 6, .015)
    elif kind == 'thor':
        # Winged Norse helm
        for s in [-1, 1]:
            head.rod(TEAM, (s * .28, .02, 3.22), (s * .68, .18, 3.68), .14, 6, .03)
            head.rod(BONE, (s * .28, .06, 3.16), (s * .60, .20, 3.50), .09, 6, .02, level=1)
    elif kind == 'wukong':
        # Golden headband + dual sweeping phoenix plumes
        head.box(GOLD, (0, -.12, 3.34), (.60, .62, .09), .10)
        for s in [-1, 1]:
            pts = [(s * (.16 + .16 * j), .12 + .36 * j, 3.44 + .26 * j - .07 * j * j)
                   for j in range(5)]
            for a, b in zip(pts, pts[1:]):
                head.rod(GOLD, a, b, .065, 6, .045)
    elif kind == 'zeus':
        # Royal crown spikes
        for j in (-1, 0, 1):
            head.rod(GOLD, (j * .18, -.22, 3.34), (j * .28, -.24, 3.68 - abs(j) * .08), .07, 6, .015)

    # --- Arms & Signature Weapons ---
    arm_l = m.part('ArmL', pitch, (-.98, 0, 2.52))
    arm_r = m.part('ArmR', pitch, (.98, 0, 2.52))

    for arm, s, label in [(arm_l, -1, 'L'), (arm_r, 1, 'R')]:
        ax = s * 1.04
        arm.rod(DARK, (ax, 0, 2.48), (ax, -.14, 1.98), .21, 8, .18)
        arm.box(BONE, (ax, -.34, 1.76), (.40, .62, .44), .09, bevel=.03)
        arm.box(TEAM, (ax + s * .14, -.36, 1.78), (.16, .48, .32), .04, level=1)
        arm.box(DARK, (ax, -.68, 1.72), (.28, .22, .26), .05)
        if kind == 'thor':
            arm.box(LAMP, (ax, -.48, 1.76), (.44, .34, .34), .06, level=1)

    # Primary weapon on Left Arm (ArmL)
    wx, wy, wz = -1.04, -.76, 1.72
    if kind == 'wukong':
        # Long diagonal Ruyi Jingu Bang staff with dual cyan tips
        p0, p1 = (wx - 1.55, wy - .12, wz - 1.05), (wx + 1.55, wy - .12, wz + 1.05)
        arm_l.rod(GOLD, p0, p1, .075, 10)
        arm_l.rod(LAMP, p0, (p0[0] - .36, p0[1], p0[2] - .24), .115, 10, .09)
        arm_l.rod(LAMP, p1, (p1[0] + .36, p1[1], p1[2] + .24), .115, 10, .09)
    else:
        # Vertical polearm / hammer shaft
        arm_l.rod(GOLD, (wx, wy, wz - 1.45), (wx, wy, wz + 1.55), .07, 10)
        arm_l.rod(LAMP, (wx, wy, wz - 1.45), (wx, wy, wz - 1.65), .08, 8, .02, level=1)

        if kind in ('achilles', 'vigilante', 'zeus'):
            # Energy spear / thunderbolt lance head
            arm_l.rod(GOLD, (wx, wy, wz + 1.48), (wx, wy, wz + 1.72), .16, 8, .09)
            arm_l.rod(LAMP, (wx, wy, wz + 1.68), (wx, wy, wz + 2.62), .18, 6, .015)
            if kind == 'zeus':
                for sx in (-1, 1):
                    arm_l.rod(LAMP, (wx, wy, wz + 1.82), (wx + sx * .26, wy, wz + 2.18), .07, 6, .015)
        elif kind == 'anubis':
            # Curved energy scythe / khopesh blade
            pts = [(wx + .22 * j, wy, wz + 1.58 + .12 * j - .04 * j * j) for j in range(6)]
            for idx, (a, b) in enumerate(zip(pts, pts[1:])):
                arm_l.rod(LAMP, a, b, .15 - .02 * idx, 6, .12 - .02 * idx)
        elif kind == 'hades':
            # Wide splayed underworld trident
            arm_l.box(GOLD, (wx, wy, wz + 1.56), (.72, .16, .18), .04)
            for j in (-1, 0, 1):
                arm_l.rod(LAMP, (wx + j * .28, wy, wz + 1.62),
                          (wx + j * .56, wy, wz + 2.48 - abs(j) * .16), .13, 6, .015)
        elif kind == 'poseidon':
            # Parallel sea-king trident
            arm_l.box(GOLD, (wx, wy, wz + 1.56), (.64, .14, .16), .04)
            for j in (-1, 0, 1):
                arm_l.rod(LAMP, (wx + j * .24, wy, wz + 1.62),
                          (wx + j * .28, wy, wz + 2.52 - abs(j) * .18), .12, 6, .015)
        elif kind == 'thor':
            # Massive Mjolnir war hammer
            arm_l.box(DARK, (wx, wy, wz + 1.58), (1.16, .62, .66), .10, bevel=.04)
            arm_l.box(STEEL, (wx, wy, wz + 1.58), (.76, .66, .70), .08, level=1)
            for sx in (-1, 1):
                arm_l.box(LAMP, (wx + sx * .59, wy, wz + 1.58), (.10, .50, .54), .04)

    # Secondary equipment on Right Arm (ArmR)
    if kind in ('achilles', 'zeus'):
        shield(arm_r, 1.08, -.78, 1.72, gold_rim=(kind == 'zeus'))
    elif kind == 'vigilante':
        arm_blaster(m, arm_l, -1, 'L', -1.04, -.28, 1.72)
        arm_blaster(m, arm_r, 1, 'R', 1.04, -.28, 1.72)

    m.part('GroundMuzzle', arm_l, (wx, wy - .85, wz + .45))

    # --- Motion Clips (idle_loop, move_loop, fire_ground, deploy, fold) ---
    waves(hips, 'idle_loop', 'z', .018)
    hips.motion('move_loop', 'z', [(k / 8, .055 * abs(sin(k * pi / 4))) for k in range(9)])
    waves(arm_l, 'move_loop', 'rx', 14)
    waves(arm_r, 'move_loop', 'rx', -14)

    swing = {'achilles': -52, 'anubis': -64, 'hades': -70, 'poseidon': -60,
             'vigilante': -42, 'thor': -82, 'wukong': -68, 'zeus': -58}[kind]
    arm_l.motion('fire_ground', 'rx', [(0, 0), (.18, 28), (.42, swing), (.78, swing * .25), (1, 0)])
    arm_r.motion('fire_ground', 'rx', [(0, 0), (.20, -24), (.65, -18), (1, 0)])
    yaw.motion('fire_ground', 'rz', [(0, 0), (.18, -14), (.42, 16), (.80, 4), (1, 0)])

    # Compact crouch deploy / fold
    def fold_anim(part, axis, val):
        keys = [(0, val), (.16, val * .92), (.74, -val * .05), (1, 0)]
        part.motion('deploy', axis, keys)
        part.motion('fold', axis, [(1 - t, v) for t, v in reversed(keys)])

    fold_anim(hips, 'z', -.52)
    fold_anim(arm_l, 'ry', 42)
    fold_anim(arm_r, 'ry', -42)
    for label in ('L', 'R'):
        fold_anim(m.parts['Thigh' + label], 'rx', 40)
        fold_anim(m.parts['Shin' + label], 'rx', -80)
        fold_anim(m.parts['Foot' + label], 'rx', 40)

    return m


def model(index, lod):
    name = NAMES[index]
    return titan(Model(name, 20 + index, lod), name.lower())


def export_titans():
    for index in range(len(NAMES)):
        counts = []
        for lod in range(3):
            init_scene()
            m = model(index, lod)
            coll = collection('Export')
            assemble(m, titan_materials(), coll)
            folder = ROOT / 'game' / 'assets' / 'robots' / m.name.lower()
            folder.mkdir(exist_ok=True, parents=True)
            path = folder / f'{m.name.lower()}_lod{lod}.glb'
            bpy.context.view_layer.update()
            res = bpy.ops.export_scene.gltf(
                filepath=str(path), check_existing=False, export_format='GLB',
                export_animations=False, export_yup=True, export_vertex_color='MATERIAL',
                export_cameras=False, export_lights=False, export_materials='EXPORT',
                export_apply=False)
            assert 'FINISHED' in res
            attach_clips(path, m, material_limit=4)
            counts.append(m.tri())
        assert counts[0] > counts[1] > counts[2] > 0, (NAMES[index], counts)


if __name__ == '__main__':
    export_titans()
    sc = init_scene()
    sc.frame_end = 227
    rig = collection('Lighting')
    cam = camera(sc, rig)
    lights(rig, 2.2)
    mats = titan_materials()
    all_units = []

    for i, name in enumerate(NAMES):
        m = model(i, 0)
        coll = collection(name)
        objs = assemble(m, mats, coll, name + '_')
        fit(cam, objs.values(), (.65, -1, .56), 1.14)
        render(sc, ROOT / 'game' / 'assets' / 'portraits' / (name.lower() + '.png'), 256, 256, 5)
        animate(m, objs)
        objs[name].location = ((i % 4 - 1.5) * 4.8, (i // 4 - .5) * 5.2, 0)
        all_units.extend(objs.values())
        coll.hide_render = True

    for name in NAMES:
        bpy.data.collections[name].hide_render = False
    sc.frame_set(1)
    fit(cam, all_units, (.30, -1, .64), 1.05)
    bpy.context.preferences.filepaths.save_version = 0
    blend_out = ART / 'blender' / 'BattleSpace_Titans.blend'
    blend_out.parent.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_out), compress=True)
    render(sc, OUT / 'titans_lineup.png', 1920, 1080, 8)