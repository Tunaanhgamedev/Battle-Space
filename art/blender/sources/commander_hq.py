"""Shared Command Headquarters (Commander form for ALL Titans).
One shared 3D mesh (commander_lod0..2.glb), with per-Titan animation clips
embedded cleanly inside the same GLB via TITAN_ANIMS.
"""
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
    'name': 'BS_Alert',
    'color': (.94, .16, .12),
    'metal': .28,
    'rough': .28,
    'emission': 1.8,
}
REF_IMAGE = 'Zuesform_and_commander.png'

# ===========================================================================
# PER-TITAN COMMANDER ANIMATION PROFILES
# Every Titan shares this exact HQ mesh; each entry adds 3 dedicated clips:
#   deploy_<id>, fold_<id>, fire_<id>
# ===========================================================================
TITAN_ANIMS = {
    'zeus': {
        # Rapid electric surge: crisp wing spread, tall Tesla coil rise, lightning flare on fire
        'deploy_frames': 30,
        'fire_frames': 16,
        'core_drop': -.36,
        'bridge_drop': -.40,
        'coil_drop': -.58,
        'wing_fold_deg': 48,
        'wing_fire_deg': 14,
        'missile_drop': -.22,
        'turret_sweep_deg': 18,
        'pause': .14,
        'overshoot': -.07,
    },
    # --- Add future Titans here (no extra Commander mesh files needed!) ---
    # },
    # 'anubis': {
    #     # Smooth ceremonial rise: poised, minimal overshoot, sharp turret lock-on
    #     'deploy_frames': 38, 'fire_frames': 14,
    #     'core_drop': -.32, 'bridge_drop': -.50, 'coil_drop': -.50,
    #     'wing_fold_deg': 38, 'wing_fire_deg': 18, 'missile_drop': -.18,
    #     'turret_sweep_deg': 26, 'pause': .20, 'overshoot': -.02,
    # },
}


def register_commander_clips():
    """Schedule shared clips + per-Titan Commander clips on the timeline."""
    extra = {}
    cursor = 236
    for tid, p in TITAN_ANIMS.items():
        d_len = p['deploy_frames']
        f_len = p['fire_frames']
        extra[f'deploy_{tid}'] = (cursor, d_len)
        cursor += d_len + 8
        extra[f'fold_{tid}'] = (cursor, d_len)
        cursor += d_len + 8
        extra[f'fire_{tid}'] = (cursor, f_len)
        cursor += f_len + 8
    return reset_clips(extra)


def _corner_tower(base, x, y):
    base.box(DARK, (x, y, .96), (.58, .58, 1.12), .07)
    base.box(BONE, (x, y, 1.02), (.64, .64, .96), .09)
    for sx in (-1, 1):
        for sy in (-1, 1):
            base.box(TEAM, (x + sx * .26, y + sy * .26, 1.00), (.16, .16, 1.02), .02, level=1)
    base.box(DARK, (x, y, 1.66), (.50, .50, .30), .05)
    base.box(LAMP, (x, y, 1.67), (.53, .53, .11), .05)
    base.box(BONE, (x, y, 1.88), (.62, .62, .16), .07)
    base.box(TEAM, (x, y, 1.99), (.40, .40, .09), .04, level=1)
    base.rod(STEEL, (x, y, 2.02), (x, y, 2.26), .024, 6, .014, level=0)


def _turret(m, parent, side, label):
    pos = (side * 1.16, -1.32, 1.54)
    x, y, z = pos
    tur = m.part('Turret' + label, parent, pos)
    tur.rod(DARK, (x, y, z - .12), (x, y, z + .06), .36, 12, .32)
    tur.box(TEAM, (x, y + .04, z + .16), (.56, .62, .26), .08)
    tur.box(BONE, (x, y + .06, z + .30), (.60, .54, .12), .06)
    tur.box(LAMP, (x, y - .26, z + .20), (.24, .05, .06), level=1)
    slide = m.part('CannonSlide' + label, tur, pos)
    for dx in (-.11, .11):
        slide.rod(INK, (x + dx, y - .12, z + .18), (x + dx, y - .94, z + .18), .058, 8, .048)
        slide.rod(STEEL, (x + dx, y - .24, z + .18), (x + dx, y - .56, z + .18), .076, 8, .072, level=1)
        slide.rod(BONE, (x + dx, y - .80, z + .18), (x + dx, y - .96, z + .18), .068, 8, .062, level=1)
        slide.rod(LAMP, (x + dx, y - .95, z + .18), (x + dx, y - .99, z + .18), .044, 6, level=0)
    m.part('GroundMuzzle' + label, slide, (x, y - 1.02, z + .18))
    waves(tur, 'idle_loop', 'rz', side * 14)
    recoil(slide, .18, kind='ground')
    return tur, slide


def _missiles(m, parent, side, label):
    pos = (side * 1.66, -.16, 2.26)
    x, y, z = pos
    mount = m.part('MissileMount' + label, parent, pos)
    mount.rest_angle = -18
    mount.rod(DARK, (x - side * .28, y, z - .14), (x, y, z - .14), .22, 10, .20)
    mount.hub(x + side * .50, y + .06, z, .16, side, 1)
    pod = m.part('MissilePod' + label, mount, pos)
    pod.box(TEAM, (x, y, z), (.94, .98, .60), .09, bevel=.03)
    pod.box(BONE, (x, y + .16, z + .04), (.98, .64, .64), .08, level=1)
    pod.box(INK, (x, y - .47, z), (.84, .12, .50), .04)
    pod.box(DARK, (x, y + .49, z), (.78, .12, .48), .05, level=1)
    pod.slits(x, y + .14, z + .37, .54, 3, .11)
    for col in range(4):
        mx = x + (col - 1.5) * .185
        for row in (-1, 1):
            mz = z + row * .12
            pod.rod(STEEL, (mx, y - .48, mz), (mx, y - .56, mz), .068, 8, level=1)
            pod.rod(ACCENT, (mx, y - .54, mz), (mx, y - .63, mz), .054, 6, .018)
    m.part('AirMuzzle' + label, pod, (x, y - .66, z))
    delay = .36 if side == 1 else 0.0
    pod.motion('fire_air', 'y', [(0, 0)] + ([(delay, 0)] if delay else []) +
               [(delay + .09, .18), (delay + .20, .14), (delay + .42, .03), (1, 0)])
    return mount, pod


def _radar(m, parent, side, label):
    pos = (side * .56, .24, 3.84)
    x, y, z = pos
    dish = m.part('Radar' + label, parent, pos)
    dish.rod(DARK, (x, y, z - .08), (x, y, z + .14), .075, 8, .065)
    p_back = (x, y + .04, z + .18)
    p_rim = (x + side * .12, y - .12, z + .28)
    p_tip = (x + side * .22, y - .26, z + .36)
    dish.rod(DARK, p_back, (x + side * .06, y - .04, z + .23), .08, 10, .27)
    dish.rod(BONE, (x + side * .06, y - .04, z + .23), p_rim, .28, 10, .24)
    dish.rod(STEEL, (x + side * .06, y - .04, z + .23), p_tip, .026, 6, .016, level=1)
    dish.rod(LAMP, p_tip, (x + side * .24, y - .29, z + .38), .036, 6, .02, level=0)
    waves(dish, 'idle_loop', 'rz', side * 28)
    waves(dish, 'move_loop', 'rz', side * 18)
    return dish


def build_commander_hq(lod):
    m = Model('Commander', 10, lod)

    # 1. Circular Armored Base Deck & Lower Fortress
    base = m.part('Base', m.root, (0, 0, 0))
    base.rod(INK, (0, 0, .0), (0, 0, .19), 3.22, 24, 3.16)
    base.rod(LAMP, (0, 0, .19), (0, 0, .27), 3.18, 24, 3.15)
    base.rod(DARK, (0, 0, .27), (0, 0, .40), 3.08, 24, 3.00)
    base.rod(STEEL, (0, 0, .39), (0, 0, .41), 2.86, 24, 2.84, level=1)

    base.box(DARK, (0, .04, .92), (3.92, 3.14, 1.04), .24)
    base.box(BONE, (0, .04, .96), (4.02, 3.04, .92), .26, bevel=.04)
    base.box(TEAM, (0, .04, 1.44), (3.88, 2.94, .12), .22)
    for s in (-1, 1):
        base.box(INK, (s * 1.18, -1.52, .80), (.74, .10, .64), .03, level=1)
        for j in range(4):
            base.box(STEEL, (s * 1.18, -1.56, .58 + j * .14), (.64, .04, .06), level=0)
        for y_rib in (-.82, .04, .90):
            base.box(TEAM, (s * 2.04, y_rib, .94), (.16, .24, .94), .03, level=1)
        base.box(LAMP, (s * 2.03, .04, 1.24), (.06, 1.24, .08), level=0)
        base.box(DARK, (s * 1.02, 1.56, .92), (.92, .16, .76), .04, level=1)
        base.slits(s * 1.02, 1.65, .92, .64, 3, .16, INK, level=0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            _corner_tower(base, sx * 1.94, sy * 1.44)

    # Central Hangar Gate & Apron Props
    base.box(BONE, (0, -1.62, 1.04), (1.36, .48, 1.26), .12, bevel=.04)
    for s in (-1, 1):
        base.box(TEAM, (s * .58, -1.78, 1.02), (.26, .28, 1.22), .04)
        base.box(LAMP, (s * .58, -1.92, 1.12), (.08, .04, .42), level=0)
        base.box(LAMP, (s * .48, -2.36, .412), (.045, 1.06, .015), level=1)
    base.box(TEAM, (0, -1.76, 1.56), (1.42, .32, .22), .06)
    base.box(INK, (0, -1.74, .88), (.86, .22, .94), .04)
    base.box(LAMP, (0, -1.70, .86), (.74, .18, .84), .04)
    base.box(LAMP, (0, -2.02, .416), (.80, .54, .016), .04, level=1)
    for j in range(3):
        base.box(SILVER, (0, -2.02 - j * .34, .410), (.05, .18, .012), level=0)
    base.box(DARK, (-1.62, -2.22, .49), (.34, .50, .14), .04, level=0)
    base.box(BONE, (-1.62, -2.20, .58), (.30, .38, .12), .04, level=0)
    base.box(TEAM, (-1.62, -2.32, .59), (.26, .12, .08), .02, level=0)
    base.box(BONE, (1.66, -2.14, .50), (.20, .52, .11), .04, level=0)
    base.box(TEAM, (1.66, -2.10, .50), (.62, .22, .04), .03, level=0)
    base.box(LAMP, (1.66, -2.24, .56), (.09, .14, .05), .02, level=0)

    tur_r, slide_r = _turret(m, base, -1, 'R')
    tur_l, slide_l = _turret(m, base, 1, 'L')

    # 2. Mid-Tier Command Citadel
    core = m.part('CoreTier', base, (0, .14, 1.48))
    core.box(DARK, (0, .14, 2.08), (2.74, 2.26, 1.20), .24)
    core.box(BONE, (0, .14, 2.12), (2.86, 2.16, 1.06), .26, bevel=.05)
    core.box(TEAM, (0, .14, 2.68), (2.68, 2.04, .16), .22)
    slab(core, BONE, (0, -.98, 2.16), (2.16, .34, .86), rot=(8, 0, 0), chamfer=.08, taper=(.92, .94))
    core.rod(DARK, (0, -1.04, 2.18), (0, -1.24, 2.18), .28, 6, .24)
    core.rod(LAMP, (0, -1.20, 2.18), (0, -1.29, 2.18), .19, 6, .16)
    for s in (-1, 1):
        core.box(LAMP, (s * .72, -1.14, 2.26), (.48, .08, .12), .02)
        core.box(TEAM, (s * .72, -1.12, 1.94), (.54, .16, .22), .03, level=1)
        core.box(TEAM, (s * 1.42, .14, 2.12), (.18, 1.28, .84), .05, level=1)
        core.box(DARK, (s * .68, 1.24, 2.10), (.68, .22, .76), .06, level=1)
        core.box(LAMP, (s * .68, 1.35, 2.10), (.42, .05, .14), level=0)

    m_r, pod_r = _missiles(m, core, -1, 'R')
    m_l, pod_l = _missiles(m, core, 1, 'L')

    # Twin Power Coils & Layered Energy Wings
    coils, wings = [], []
    for s, label in ((-1, 'R'), (1, 'L')):
        coil = m.part('Coil' + label, core, (s * 1.24, .34, 3.04))
        coil.box(DARK, (s * 1.12, .34, 2.94), (.44, .44, .48), .08)
        coil.box(BONE, (s * 1.18, .34, 3.06), (.38, .48, .28), .06, level=1)
        build_tesla_coil(
            coil, (s * 1.24, .34, 3.04), (s * 1.54, .40, 4.38), scale=1.24,
            arc_targets=[((s * .84, .34, 4.52), (s * .20, .30, 4.36)),
                         ((s * 1.98, .48, 4.24), (s * 2.42, .56, 3.92))])
        coils.append((coil, s))

        w = build_lightning_wing(m, core, s, label, (s * 1.32, .52, 3.06), scale=1.22)
        wings.append((w, s))

    # 3. Upper Command Bridge, Twin Radars & Central Comms Spire
    bridge = m.part('Bridge', core, (0, .18, 2.74))
    bridge.box(DARK, (0, .18, 2.94), (1.84, 1.62, .42), .22)
    bridge.box(BONE, (0, .18, 2.98), (1.96, 1.72, .30), .24, bevel=.04)
    bridge.box(INK, (0, .18, 3.30), (1.76, 1.54, .34), .22)
    bridge.box(LAMP, (0, .14, 3.31), (1.82, 1.58, .18), .22)
    for s in (-1, 1):
        bridge.box(DARK, (s * .42, -.64, 3.31), (.08, .08, .24), level=0)
    bridge.box(TEAM, (0, .18, 3.54), (2.06, 1.80, .18), .26, bevel=.04)
    bridge.box(BONE, (0, .18, 3.69), (1.74, 1.52, .16), .22, bevel=.03)
    bridge.box(DARK, (0, .18, 3.80), (1.16, 1.04, .10), .14, level=1)
    bridge.slits(0, .52, 3.86, .68, 3, .11, INK, level=0)
    _radar(m, bridge, -1, 'R')
    _radar(m, bridge, 1, 'L')

    bridge.rod(DARK, (0, .28, 3.82), (0, .28, 4.18), .14, 10, .09)
    bridge.rod(STEEL, (0, .28, 4.16), (0, .28, 4.86), .045, 8, .022)
    for z_bar, w_bar in [(4.32, .52), (4.54, .34)]:
        bridge.box(STEEL, (0, .28, z_bar), (w_bar, .04, .035), level=1)
        bridge.box(STEEL, (0, .28, z_bar), (.04, w_bar, .035), level=0)
    orb(bridge, ACCENT, (0, .28, 4.92), .068, 8)

    # 4. Base Shared Animations (default fallback clips)
    fold_anim(core, 'z', -.34)
    fold_anim(bridge, 'z', -.38)
    fold_anim(m_r, 'z', -.22)
    fold_anim(m_l, 'z', -.22)
    for coil, _ in coils:
        fold_anim(coil, 'z', -.52)
    for w, s in wings:
        waves(w, 'idle_loop', 'rz', -s * 2.8)
        for clip in ('fire_ground', 'fire_air'):
            w.motion(clip, 'rz', [(0, 0), (.20, s * 9), (.62, s * 6), (1, 0)])
        fold_anim(w, 'rz', -s * 44)

    # 5. Per-Titan Custom Commander Clips (embedded in the SAME shared GLB)
    for tid, p in TITAN_ANIMS.items():
        dep, fld, fir = f'deploy_{tid}', f'fold_{tid}', f'fire_{tid}'
        pause, over = p['pause'], p['overshoot']

        fold_anim(core, 'z', p['core_drop'], dep, fld, pause, over)
        fold_anim(bridge, 'z', p['bridge_drop'], dep, fld, pause, over)
        fold_anim(m_r, 'z', p['missile_drop'], dep, fld, pause, over)
        fold_anim(m_l, 'z', p['missile_drop'], dep, fld, pause, over)
        for coil, _ in coils:
            fold_anim(coil, 'z', p['coil_drop'], dep, fld, pause, over)
            # Surge coils upward briefly when firing this Titan's signature barrage
            coil.motion(fir, 'z', [(0, 0), (.18, .16), (.56, .12), (1, 0)])
        for w, s in wings:
            fold_anim(w, 'rz', -s * p['wing_fold_deg'], dep, fld, pause, over)
            w.motion(fir, 'rz', [(0, 0), (.18, s * p['wing_fire_deg']), (.60, s * p['wing_fire_deg'] * .6), (1, 0)])
        for tur, slide, s in ((tur_r, slide_r, -1), (tur_l, slide_l, 1)):
            tur.motion(dep, 'rz', [(0, s * p['turret_sweep_deg']), (.25, s * p['turret_sweep_deg']), (1, 0)])
            tur.motion(fld, 'rz', [(0, 0), (.75, s * p['turret_sweep_deg']), (1, s * p['turret_sweep_deg'])])
            slide.motion(fir, 'y', [(0, 0), (.12, .20), (.35, .14), (1, 0)])
        pod_r.motion(fir, 'y', [(0, 0), (.14, .18), (.45, .08), (1, 0)])
        pod_l.motion(fir, 'y', [(0, 0), (.28, 0), (.42, .18), (.72, .08), (1, 0)])

    return m


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument('--no-render', action='store_true')
    args = parser.parse_args(argv)

    end_frame = register_commander_clips()
    run_build(
        slug='commander',
        blend_name='BattleSpace_CommandHQ.blend',
        build_fn=build_commander_hq,
        theme=THEME,
        accent_cfg=ACCENT_CFG,
        frame_end=end_frame,
        light_scale=2.8,
        cam_views=[('hero', (.62, -1, .52)), ('front', (0, -1, .16)),
                   ('side', (-1, 0, .16)), ('back', (0, 1, .16))],
        ref_image=REF_IMAGE,
        do_render=not args.no_render,
    )