"""Standalone factory unit: Light Supersonic Fighter (Elongated Slim Canard Interceptor).
Strictly aligned to 'Chiến cơ siêu thanh hạng nhẹ 3d.png' & 'Chiến cơ siêu thanh hạng nhẹ.png',
refined with a longer (~4.86m), slimmer needle-nose supersonic fuselage.
Produced exclusively by the Air Factory ('air_factory').
Armament (6 hardpoints):
  - 2x Wingtip Long Plasma Rail-Cannons (TipLaserMuzzleR/L): rapid air & ground fire
  - 2x Inner Underwing Multi-Role Missiles (InnerMissileMuzzleR/L): air & ground strike
  - 2x Outer Underwing Fast Interceptor Missiles (OuterMissileMuzzleR/L): air-to-air & ground ripple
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

# Sleek Supersonic Interceptor palette: bright ceramic white, cobalt blue, gunmetal & cyan
SUPERSONIC_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .55, .64),
    'bone': (.87, .91, .95),
    'team': (.05, .30, .86),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: luminous translucent cyan glass, plasma rail glow & Mach afterburners
SUPERSONIC_PLASMA = {
    'name': 'BS_SupersonicPlasma',
    'color': (.16, .95, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .52,
    'emission': 3.6,
}
REF_IMAGE = 'Chiến cơ siêu thanh hạng nhẹ 3d.png'

# Extra clips for independent wingtip-cannon strafing & 4-missile high-speed ripple
EXTRA_CLIPS = {
    'fire_lasers': (236, 16),
    'fire_missiles': (260, 22),
}


# ---------------------------------------------------------------------------
# 1. Articulated Forward Canards (Seated forward on the elongated slim nose)
# ---------------------------------------------------------------------------

def build_forward_canards(m, airframe):
    """Build sleek swept-back forward canards flanking the slim supersonic nose."""
    for s, label in ((-1, 'R'), (1, 'L')):
        pivot = (s * .22, -1.42, .96)
        can = m.part('Canard' + label, airframe, pivot)

        # Razor-thin swept canard winglet (root x=±0.21 -> tip x=±0.66)
        airfoil_wing(
            can, (s * .21, -1.44, .96), (s * .66, -1.16, .95),
            root_chord=.36, tip_chord=.11, thickness=.030,
            side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)
        slab(can, TEAM, (s * .43, -1.35, .96), (.45, .048, .022),
             rot=(0, 0, s * 30), chamfer=.007, level=1)

        # Pure single-axis 'rx' pitch trim in flight & airbrake flare on deploy
        waves(can, 'idle_loop', 'rx', 2.5)
        can.motion('move_loop', 'rx', [(0, 4), (.5, 6), (1, 4)])
        can.motion('fire_ground', 'rx', [(0, 0), (.15, 10), (.82, 8), (1, 0)])
        can.motion('fire_air', 'rx', [(0, 0), (.15, -10), (.82, -8), (1, 0)])
        fold_anim(can, 'rx', -22)


# ---------------------------------------------------------------------------
# 2. Swept Delta Wings, 2 Wingtip Rail-Cannons & 4 Underwing Missiles
# ---------------------------------------------------------------------------

def build_wings_and_weapons(m, airframe):
    """Build sleeker swept delta wings, 2 slim WINGTIP rail-cannons & 4 underwing missiles."""
    # Alternating 4-round rapid pulse recoil for the 2 WINGTIP Plasma Rail-Cannons
    gun_r = [(0, 0), (.07, .12), (.20, .01), (.50, 0), (.57, .12), (.72, .01), (1, 0)]
    gun_l = [(0, 0), (.25, 0), (.32, .12), (.46, .01), (.75, 0), (.82, .12), (.96, .01), (1, 0)]

    # Fast 4-missile sequential ripple launch: InnerR -> InnerL -> OuterR -> OuterL
    in_r = [(0, 0), (.04, 0), (.18, -.54), (.32, -.54), (.82, -.04), (1, 0)]
    in_l = [(0, 0), (.18, 0), (.32, -.54), (.46, -.54), (.88, -.04), (1, 0)]
    out_r = [(0, 0), (.32, 0), (.46, -.54), (.60, -.54), (.92, -.04), (1, 0)]
    out_l = [(0, 0), (.46, 0), (.60, -.54), (.74, -.54), (.96, -.04), (1, 0)]

    for s, label, g_keys, m_in_keys, m_out_keys in (
        (-1, 'R', gun_r, in_r, out_r),
        (1,  'L', gun_l, in_l, out_l),
    ):
        # 1. Elongated Leading-Edge Root Extension (LEX) strake with glowing cyan edge
        airfoil_wing(
            airframe, (s * .23, -.98, .98), (s * .42, -.08, .98),
            root_chord=1.02, tip_chord=1.22, thickness=.068,
            side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)
        slab(airframe, LAMP, (s * .34, -.56, 1.00), (.030, .78, .028),
             rot=(0, 0, s * 14), level=0)

        # 2. Sleek Swept Supersonic Delta Main Wing (x = ±0.38 to ±1.72, thinner airfoil!)
        airfoil_wing(
            airframe, (s * .38, -.02, .98), (s * 1.72, .56, .95),
            root_chord=1.26, tip_chord=.38, thickness=.062,
            side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)
        # Royal-blue swept leading edge stripe & dark trailing edge elevon
        slab(airframe, TEAM, (s * 1.06, -.12, .97), (1.42, .11, .046),
             rot=(0, s * 1.5, s * 23), chamfer=.016, level=1)
        slab(airframe, DARK, (s * 1.04, .66, .96), (1.20, .085, .036),
             rot=(0, s * 1.5, s * 6), chamfer=.010, level=1)

        # 3. WINGTIP MOUNTED SLIM PLASMA RAIL-CANNON (longer sleeker reach!)
        wx, wy, wz = s * 1.77, .46, .96
        airframe.box(BONE, (wx, wy + .08, wz), (.14, .66, .12), .028)
        airframe.box(TEAM, (wx, wy + .02, wz + .055), (.11, .38, .030), .01, level=1)
        airframe.box(LAMP, (wx + s * .072, wy - .06, wz), (.020, .13, .046), level=0)
        # Small vertical wingtip stabilizer fin on rear of pod
        v_r = Vector((wx, wy + .20, wz + .05))
        v_t = Vector((wx + s * .03, wy + .38, wz + .26))
        e1, e2, e3 = ortho_basis(v_t - v_r, Vector((0, -1, 0)))
        v_l = (v_t - v_r).length
        oriented_prism(airframe, BONE, (v_r + v_t) * .5, e1, e2, e3,
                       [(-v_l * .50, .032, .22), (v_l * .50, .020, .10)], chamfer_ratio=.12, level=1)
        airframe.rod(DARK, (wx, wy + .40, wz), (wx, wy + .50, wz), .050, 8, .044, level=1)

        # Long Protruding Recoiling Wingtip Plasma Rail-Cannon Barrel
        slide = m.part('TipCannonSlide' + label, airframe, (wx, wy - .24, wz))
        slide.rod(DARK, (wx, wy - .20, wz), (wx, wy - 1.06, wz), .050, 10, .044)
        slide.rod(STEEL, (wx, wy - .26, wz), (wx, wy - .58, wz), .058, 10, .054, level=1)
        slide.box(LAMP, (wx, wy - .64, wz), (.108, .62, .030), level=1)
        slide.box(ACCENT, (wx, wy - .64, wz), (.118, .64, .044), level=0)
        slide.rod(DARK, (wx, wy - .96, wz), (wx, wy - 1.14, wz), .058, 10, .054)
        slide.rod(INK, (wx, wy - 1.12, wz), (wx, wy - 1.17, wz), .042, 10, .036)
        slide.rod(LAMP, (wx, wy - 1.13, wz), (wx, wy - 1.165, wz), .030, 8, .024)

        m.part('TipLaserMuzzle' + label, slide, (wx, wy - 1.22, wz))
        for clip in ('fire_ground', 'fire_air', 'fire_lasers'):
            slide.motion(clip, 'y', g_keys)

        # 4. INNER UNDERWING MISSILE (x = ±0.74): Multi-Role Strike Missile
        mx1, my1, mz1 = s * .74, .22, .81
        airframe.box(DARK, (mx1, my1, .90), (.050, .52, .14), .012, level=1)
        m_in = m.part('InnerMissile' + label, airframe, (mx1, my1, mz1))
        m_in.rod(BONE, (mx1, my1 + .46, mz1), (mx1, my1 - .46, mz1), .056, 10, .056)
        m_in.rod(TEAM, (mx1, my1 - .14, mz1), (mx1, my1 - .25, mz1), .060, 10, .060, level=1)
        m_in.rod(SILVER, (mx1, my1 - .46, mz1), (mx1, my1 - .70, mz1), .054, 10, .014)
        m_in.rod(DARK, (mx1, my1 + .46, mz1), (mx1, my1 + .54, mz1), .046, 8, .036, level=1)
        m_in.rod(LAMP, (mx1, my1 + .52, mz1), (mx1, my1 + .56, mz1), .026, 6, .020, level=0)
        for f_y, f_span, f_ch in ((my1 + .36, .22, .18), (my1 - .06, .15, .11)):
            slab(m_in, DARK, (mx1, f_y, mz1), (f_span, f_ch, .015), rot=(0, 45, 0), level=1)
            slab(m_in, DARK, (mx1, f_y, mz1), (f_span, f_ch, .015), rot=(0, -45, 0), level=1)

        m.part('InnerMissileMuzzle' + label, airframe, (mx1, my1 - .74, mz1))
        for clip in ('fire_ground', 'fire_air', 'fire_missiles'):
            m_in.motion(clip, 'y', m_in_keys)

        # 5. OUTER UNDERWING MISSILE (x = ±1.14): Sleek High-Speed Interceptor Missile
        mx2, my2, mz2 = s * 1.14, .38, .83
        airframe.box(DARK, (mx2, my2, .91), (.045, .46, .13), .012, level=1)
        m_out = m.part('OuterMissile' + label, airframe, (mx2, my2, mz2))
        m_out.rod(BONE, (mx2, my2 + .46, mz2), (mx2, my2 - .42, mz2), .042, 10, .042)
        m_out.rod(TEAM, (mx2, my2 - .12, mz2), (mx2, my2 - .21, mz2), .045, 10, .045, level=1)
        m_out.rod(SILVER, (mx2, my2 - .42, mz2), (mx2, my2 - .66, mz2), .040, 8, .010)
        m_out.rod(DARK, (mx2, my2 + .46, mz2), (mx2, my2 + .52, mz2), .034, 8, .026, level=1)
        for f_y, f_span, f_ch in ((my2 + .36, .19, .16), (my2 - .08, .13, .09)):
            slab(m_out, STEEL, (mx2, f_y, mz2), (f_span, f_ch, .013), rot=(0, 45, 0), level=1)
            slab(m_out, STEEL, (mx2, f_y, mz2), (f_span, f_ch, .013), rot=(0, -45, 0), level=1)

        m.part('OuterMissileMuzzle' + label, airframe, (mx2, my2 - .70, mz2))
        for clip in ('fire_ground', 'fire_air', 'fire_missiles'):
            m_out.motion(clip, 'y', m_out_keys)

    # Center fallback muzzle nodes
    m.part('GroundMuzzle', airframe, (0.0, -.76, .96))
    m.part('AirMuzzle', airframe, (0.0, -.72, .84))


# ---------------------------------------------------------------------------
# 3. Main Elongated Slim Light Supersonic Interceptor Assembly
# ---------------------------------------------------------------------------

def build_supersonic_jet(lod):
    m = Model('SupersonicJet', 8, lod)

    airframe = m.part('Airframe', m.root, (0.0, 0.0, 1.01))

    # 1. Long Needle-Nose Slim Supersonic Fuselage (~4.86m total length, max width 0.66m!)
    # Razor-sharp stainless-steel supersonic pitot spike (y = -2.50 to -2.84!)
    airframe.rod(SILVER, (0.0, -2.50, .92), (0.0, -2.84, .92), .015, 8, .004)
    # Longer, slimmer pointed royal-blue supersonic radome nosecone (y = -1.94 to -2.54)
    airframe.rod(TEAM, (0.0, -1.94, .94), (0.0, -2.54, .92), .172, 14, .018)
    # Slim elongated ceramic-white fuselage core (y = -1.98 to +1.74)
    airframe.shell(BONE, [
        (-1.98, 0.0, .94, .30, .21),
        (-1.38, 0.0, .98, .44, .29),
        (-.50,  0.0, 1.01, .62, .36),
        (.58,   0.0, 1.01, .66, .36),
        (1.36,  0.0, 1.00, .62, .33),
        (1.74,  0.0, .99,  .56, .29),
    ], cut=.18)
    # Slimmer, longer dark dorsal spine behind canopy + cyan circuitry vent
    slab(airframe, DARK, (0.0, -.16, 1.19), (.26, 1.14, .10), rot=(5, 0, 0), chamfer=.035, level=1)
    slab(airframe, BONE, (0.0, .74, 1.16), (.28, 1.14, .10), chamfer=.04, level=1)
    airframe.box(LAMP, (0.0, .82, 1.215), (.13, .16, .028), level=0)
    # Narrower elongated dark ventral belly keel
    airframe.box(DARK, (0.0, -.06, .85), (.40, 2.46, .095), .04)
    # Forward nose glowing cyan sensor diamond ahead of windscreen
    slab(airframe, DARK, (0.0, -1.78, 1.04), (.12, .22, .05), rot=(12, 0, 0), chamfer=.018, level=1)
    slab(airframe, LAMP, (0.0, -1.80, 1.06), (.068, .11, .022), rot=(12, 0, 0), level=0)

    # 2. Long Sleek Cyan-Tinted Tandem Bubble Canopy (slimmer & longer rake!)
    slab(airframe, INK, (0.0, -1.12, 1.18), (.31, 1.18, .24), rot=(10, 0, 0),
         chamfer=.09, taper=(.68, .86))
    slab(airframe, ACCENT, (0.0, -1.12, 1.21), (.28, 1.10, .19), rot=(10, 0, 0),
         chamfer=.075, taper=(.70, .86))
    slab(airframe, LAMP, (0.0, -1.14, 1.19), (.21, .90, .11), rot=(10, 0, 0),
         chamfer=.05, level=1)
    slab(airframe, DARK, (0.0, -1.16, 1.21), (.33, .052, .21), rot=(10, 0, 0), level=1)
    slab(airframe, TEAM, (0.0, -1.60, 1.10), (.26, .16, .09), rot=(14, 0, 0), chamfer=.025, level=1)

    # 3. Tighter Under-Strake Cheek Intakes & Longer Twin Dorsal Engine Nacelles
    for s in (-1, 1):
        # Slimmer cheek supersonic air intakes hugged tight to fuselage flanks
        ix = s * .36
        slab(airframe, BONE, (ix, -.20, .91), (.25, 1.28, .24), rot=(0, 0, s * 5), chamfer=.045)
        slab(airframe, TEAM, (ix + s * .015, -.78, .92), (.27, .22, .26), rot=(0, 0, s * 5), chamfer=.035)
        airframe.box(DARK, (ix, -.84, .91), (.20, .12, .19), .028)
        airframe.box(INK, (ix, -.88, .91), (.14, .05, .13), .018)

        # Longer, slimmer raised dorsal engine nacelles & dark slatted shoulder scoops
        airframe.box(BONE, (s * .22, .78, 1.09), (.26, 1.44, .22), .05)
        airframe.box(TEAM, (s * .22, .16, 1.17), (.22, .32, .13), .030, level=1)
        airframe.box(DARK, (s * .22, .00, 1.16), (.17, .14, .11), .022, level=1)
        airframe.box(INK, (s * .22, -.06, 1.16), (.12, .04, .08), .012, level=0)
        # Cyan fuselage circuitry trace strips along upper fuselage shoulders
        airframe.box(DARK, (s * .24, -.28, 1.10), (.15, .42, .04), .012, level=1)
        airframe.box(LAMP, (s * .24, -.28, 1.125), (.036, .34, .016), level=0)
        airframe.box(LAMP, (s * .22, 1.38, 1.19), (.14, .12, .028), level=0)

    # 4. Twin Tall Swept V-Tail Fins & Horizontal Stabilators (shifted aft on longer tail!)
    for s in (-1, 1):
        v_root = Vector((s * .27, 1.06, 1.11))
        v_tip = Vector((s * .58, 1.78, 1.94))
        e1, e2, e3 = ortho_basis(v_tip - v_root, Vector((0, -1, 0)))
        v_len = (v_tip - v_root).length
        oriented_prism(airframe, BONE, (v_root + v_tip) * .5, e1, e2, e3,
                       [(-v_len * .50, .052, .74), (v_len * .18, .040, .48), (v_len * .50, .024, .26)],
                       chamfer_ratio=.14)
        oriented_prism(airframe, TEAM, (v_root + v_tip) * .5 + e2 * .20, e1, e2, e3,
                       [(-v_len * .46, .058, .12), (v_len * .46, .028, .07)],
                       chamfer_ratio=.10, level=1)
        oriented_prism(airframe, TEAM, v_tip - e3 * .05, e1, e2, e3,
                       [(-.06, .032, .28), (.05, .025, .24)], chamfer_ratio=.08, level=1)

        airfoil_wing(
            airframe, (s * .28, 1.38, .99), (s * .98, 1.78, .97),
            root_chord=.58, tip_chord=.22, thickness=.048,
            side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)

    # 5. Tighter Twin Cobalt-Collared Exhaust Nozzles (slim twin-jet tail at x = ±0.19!)
    for s, label in ((-1, 'R'), (1, 'L')):
        ex = s * .19
        airframe.rod(TEAM, (ex, 1.56, .99), (ex, 1.74, .99), .182, 12, .172)
        airframe.rod(LAMP, (ex, 1.70, .99), (ex, 1.76, .99), .176, 12, .173, level=1)
        airframe.rod(STEEL, (ex, 1.74, .99), (ex, 1.88, .99), .168, 12, .150)
        airframe.rod(DARK, (ex, 1.80, .99), (ex, 2.02, .99), .160, 10, .132)
        airframe.rod(INK, (ex, 1.94, .99), (ex, 2.04, .99), .122, 10, .112)
        airframe.rod(LAMP, (ex, 1.97, .99), (ex, 2.05, .99), .104, 10, .092)
        m.part('Exhaust' + label, airframe, (ex, 2.08, .99))

    # Extra-Long Sleek Supersonic Cyan Afterburner Plumes
    plumes = m.part('AfterburnerPlumes', airframe, (0.0, 2.02, .99))
    for s in (-1, 1):
        ex = s * .19
        plumes.rod(LAMP, (ex, 1.96, .99), (ex, 2.60, .99), .092, 10, .018)
        plumes.rod(ACCENT, (ex, 1.94, .99), (ex, 3.16, .99), .118, 12, .014)
    waves(plumes, 'idle_loop', 'y', .06, cycles=2)
    plumes.motion('move_loop', 'y', [(0, .38), (.25, .60), (.50, .40), (.75, .62), (1, .38)])
    for clip in ('fire_ground', 'fire_air', 'fire_lasers', 'fire_missiles'):
        plumes.motion(clip, 'y', [(0, .22), (.5, .38), (1, .22)])
    fold_anim(plumes, 'y', -.54)

    # 6. Mount Articulated Forward Canards, Swept Wings, 2 Wingtip Cannons & 4 Missiles
    build_forward_canards(m, airframe)
    build_wings_and_weapons(m, airframe)

    # 7. High-Speed Supersonic Flight, Dogfight & Airbrake Animations
    waves(airframe, 'idle_loop', 'z', .050)
    waves(airframe, 'idle_loop', 'ry', 4.5)

    waves(airframe, 'move_loop', 'z', .030, cycles=2)
    airframe.motion('move_loop', 'rx', [(0, 2.0), (.5, 3.0), (1, 2.0)])

    airframe.motion('fire_ground', 'rx', [(0, 0), (.12, 8.5), (.82, 7.0), (1, 0)])
    airframe.motion('fire_air', 'rx', [(0, 0), (.12, -5.5), (.82, -4.0), (1, 0)])
    airframe.motion('fire_lasers', 'rx', [(0, 0), (.12, 3.5), (.84, 2.8), (1, 0)])
    airframe.motion('fire_missiles', 'rx', [(0, 0), (.10, -2.5), (.78, -2.0), (1, 0)])

    fold_anim(airframe, 'z', -.18)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='supersonic_jet',
        build_fn=build_supersonic_jet,
        theme=SUPERSONIC_THEME,
        accent_cfg=SUPERSONIC_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=2.1,
        cam_views=[('hero', (.62, -1, .44)), ('front', (0, -1, .05)),
                   ('side', (-1, 0, .05)), ('back', (0, 1, .05))],
        extra_clips=EXTRA_CLIPS,
    )