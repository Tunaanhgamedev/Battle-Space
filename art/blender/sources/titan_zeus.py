"""Standalone Titan Zeus script (uses shared chassis & exporter from titan_core.py)."""
from pathlib import Path
import argparse
import sys

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from titan_core import *

THEME = {
    'bone': (.79, .845, .89),
    'team': (.014, .165, .85),
    'lamp': (.025, .92, .86),
}
ACCENT_CFG = {
    'name': 'BS_Shield',
    'color': (.16, .90, 1.0),
    'metal': .05,
    'rough': .12,
    'alpha': .38,
    'emission': 2.6,
}
REF_IMAGE = 'Zues_3d_3.png'


def build_zeus(lod):
    m = Model('Zeus', 27, lod)
    rig = build_heroic_chassis(m)
    yaw, head, arm_r, arm_l = rig['yaw'], rig['head'], rig['arm_r'], rig['arm_l']

    # 1. Crown (3 spikes + diamond crest + glowing ear fins)
    slab(head, LAMP, (0, -.27, 3.82), (.08, .06, .12), rot=(18, 0, 0), chamfer=.02)
    poly_slab(head, BONE, [(0, -.06), (.16, .08), (.06, .48), (-.05, .14)], .06,
              (0, -.10, 3.84), rot=(0, 90, 0))
    for s in (-1, 1):
        head.rod(BONE, (s * .14, -.20, 3.82), (s * .32, -.14, 4.30), .068, 6, .012)
        head.hub(s * .26, -.02, 3.66, .10, s, 1)
        head.rod(TEAM, (s * .24, -.02, 3.70), (s * .46, .22, 4.18), .058, 6, .012)
        head.rod(LAMP, (s * .26, -.04, 3.72), (s * .42, .16, 4.08), .028, 6, .008, level=0)

    # 2. Back: Twin Tesla Coils + Multi-layered Lightning Wings
    wings = []
    for s, label in ((-1, 'R'), (1, 'L')):
        build_tesla_coil(
            yaw, (s * .40, .54, 3.44), (s * .72, .64, 4.42), scale=1.0,
            arc_targets=[((s * .96, .62, 4.24), (s * 1.18, .58, 3.96))])
        wings.append((build_lightning_wing(m, yaw, s, label, (s * .46, .42, 3.24), scale=1.0), s))

    # 3. Right Arm: Split-Prong Electric Railgun
    grip = (-1.02, -.42, 2.16)
    gx, gy, gz = grip
    gun = m.part('RailGun', arm_r, grip)
    gun.rest_angle = 28
    gun.box(DARK, (gx, gy - .02, gz + .06), (.22, .56, .28), .04)
    gun.box(STEEL, (gx, gy + .18, gz + .09), (.18, .30, .24), .03, level=1)
    gun.box(DARK, (gx, gy - .04, gz + .26), (.14, .48, .08), .02, level=1)
    gun.box(TEAM, (gx, gy - .10, gz + .19), (.24, .34, .10), .02, level=1)
    gun.box(LAMP, (gx - .115, gy - .12, gz + .06), (.025, .28, .055), level=0)
    for a, b in [((gx, gy + .14, gz - .08), (gx, gy - .04, gz - .20)),
                 ((gx, gy - .04, gz - .20), (gx, gy - .28, gz - .12))]:
        gun.rod(INK, a, b, .036, 6, level=1)

    slide = m.part('RailSlide', gun, grip)
    slide.rod(DARK, (gx, gy - .26, gz + .06), (gx, gy - .92, gz + .06), .085, 8, .07)
    slide.rod(LAMP, (gx, gy - .36, gz + .06), (gx, gy - 1.48, gz + .06), .048, 8, .032)
    for sz in (1, -1):
        z_rail = gz + .06 + sz * .155
        slide.box(DARK, (gx, gy - .88, z_rail - sz * .03), (.11, 1.24, .06), .015)
        slab(slide, BONE, (gx, gy - .94, z_rail + sz * .02), (.17, 1.38, .10),
             chamfer=.025, taper=(.88, .94))
        slide.box(LAMP, (gx, gy - 1.62, z_rail), (.10, .14, .045), level=1)
        slide.box(TEAM, (gx, gy - .46, z_rail + sz * .04), (.19, .26, .06), .015, level=1)
    for k in range(3):
        y0 = gy - .66 - k * .30
        slide.rod(LAMP, (gx, y0, gz + .17), (gx, y0 - .14, gz - .05), .018, 4, level=0)
        slide.rod(LAMP, (gx, y0 - .14, gz - .05), (gx, y0 - .26, gz + .16), .016, 4, level=0)
    m.part('GroundMuzzle', slide, (gx, gy - 1.72, gz + .06))
    recoil(slide, .24)

    # 4. Left Arm: Dual Forearm Blaster + Translucent Polygonal Energy Shield
    bx, by, bz = 1.15, -.14, 2.22
    slab(arm_l, DARK, (bx, by, bz), (.20, .34, .66), rot=(18, 0, 0), chamfer=.04)
    slab(arm_l, TEAM, (bx + .06, by - .02, bz + .04), (.12, .26, .42), rot=(18, 0, 0),
         chamfer=.02, level=1)
    for dy in (-.075, .075):
        arm_l.rod(STEEL, (bx + .02, by + dy - .06, bz - .26), (bx + .02, by + dy - .18, bz - .56), .052, 8, .048)
        arm_l.rod(LAMP, (bx + .02, by + dy - .18, bz - .56), (bx + .02, by + dy - .22, bz - .66), .044, 8, .038)
    m.part('BlasterMuzzle', arm_l, (bx + .02, by - .24, bz - .70))

    sx, sy, sz = 1.29, -.15, 2.24
    arm_l.rod(DARK, (bx + .04, by, bz), (sx, sy, sz), .13, 8, .10)
    orb(arm_l, LAMP, (sx + .04, sy, sz), .11, 8)
    rot_sh = (14, 84, -14)
    poly_slab(arm_l, ACCENT, [(-.42, 0.0), (-.26, .28), (.26, .28), (.42, 0.0), (.26, -.28), (-.26, -.28)],
              .042, (sx + .05, sy, sz), rot=rot_sh)
    for sy_s in (-1, 1):
        poly_slab(arm_l, ACCENT, [(.18, sy_s * .08), (.64, sy_s * .16), (.52, sy_s * .42),
                                  (-.46, sy_s * .38), (-.62, sy_s * .14), (-.22, sy_s * .08)],
                  .036, (sx + .05, sy, sz), rot=rot_sh)
        arm_l.rod(LAMP, (sx + .07, sy + sy_s * .14, sz + .34), (sx + .07, sy + sy_s * .32, sz), .016, 4, level=1)
        arm_l.rod(LAMP, (sx + .07, sy + sy_s * .32, sz), (sx + .07, sy + sy_s * .14, sz - .34), .016, 4, level=1)

    # 5. Zeus-Specific Firing & Wing Animations
    arm_r.motion('fire_ground', 'rx', [(0, 0), (.16, -28), (.46, -28), (.78, -8), (1, 0)])
    arm_l.motion('fire_ground', 'rx', [(0, 0), (.18, -32), (.54, -28), (1, 0)])
    yaw.motion('fire_ground', 'rz', [(0, 0), (.16, -12), (.48, -10), (1, 0)])
    for w, s in wings:
        waves(w, 'idle_loop', 'rz', -s * 3.5)
        w.motion('fire_ground', 'rz', [(0, 0), (.18, s * 12), (.60, s * 8), (1, 0)])
        fold_anim(w, 'rz', -s * 34)

    return m


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument('--no-render', action='store_true')
    args = parser.parse_args(argv)

    end_frame = reset_clips()
    run_build(
        slug='zeus',
        blend_name='BattleSpace_Zeus.blend',
        build_fn=build_zeus,
        theme=THEME,
        accent_cfg=ACCENT_CFG,
        frame_end=end_frame,
        light_scale=2.2,
        ref_image=REF_IMAGE,
        do_render=not args.no_render,
    )