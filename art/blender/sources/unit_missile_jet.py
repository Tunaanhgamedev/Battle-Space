"""Standalone factory unit: Light Missile Fighter (Fast Light Interceptor & Missile Jet).
Strictly aligned to 'Chiến cơ tên lửa hạng nhẹ 3d.png' & 'Chiến cơ tên lửa hạng nhẹ.png'.
Produced exclusively by the Air Factory ('air_factory').
Armament (6 hardpoints):
  - 2x Inner Underwing Boxy Plasma Rail-Cannons (PlasmaMuzzleR/L): fast air & ground bursts
  - 2x Mid Underwing Multi-Role Guided Missiles (MidMissileMuzzleR/L): air & ground rapid ripple
  - 2x Wingtip Glowing-Seeker Light Missiles (TipMissileMuzzleR/L): rapid light missile salvo
Features bright cyan-tinted bubble canopy, glowing shoulder intake vents, twin cobalt-collared
afterburner nozzles, and retractable tricycle landing gear ('deploy' / 'fold').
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

# Crisp Light Interceptor palette: ceramic white, cobalt blue accents, dark steel & vivid cyan
LIGHT_JET_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .55, .64),
    'bone': (.86, .90, .94),
    'team': (.05, .30, .86),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: luminous translucent cyan glass & afterburner plasma
LIGHT_JET_PLASMA = {
    'name': 'BS_LightJetPlasma',
    'color': (.16, .95, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .52,
    'emission': 3.5,
}
REF_IMAGE = 'Chiến cơ tên lửa hạng nhẹ 3d.png'

# Extra clips for rapid 4-missile ripple opener & inner plasma-only strafing
EXTRA_CLIPS = {
    'fire_plasma': (236, 16),
    'fire_missiles': (260, 22),
}


# ---------------------------------------------------------------------------
# 1. Retractable Tricycle Landing Gear (Hidden in Flight, Deployed in 'deploy')
# ---------------------------------------------------------------------------

def build_light_gear(m, airframe):
    """Compact tricycle landing gear tucked inside hull in flight, deploys flush to z ~ 0.01m."""
    # Front Twin-Wheel Nose Gear (wheel bottom at rest = 0.88m -> lands at 0.01m on deploy!)
    g_nose = m.part('GearNose', airframe, (0.0, -1.04, .96))
    g_nose.rod(STEEL, (0.0, -1.04, 1.16), (0.0, -1.04, .96), .026, 8, .022)
    g_nose.rod(DARK, (-.060, -1.04, .96), (.060, -1.04, .96), .020, 6, .020, level=1)
    for sx in (-1, 1):
        g_nose.rod(INK, (sx * .042, -1.04, .96), (sx * .078, -1.04, .96), .080, 12, .080)
        g_nose.rod(SILVER, (sx * .046, -1.04, .96), (sx * .082, -1.04, .96), .042, 10, .042, level=1)
    fold_anim(g_nose, 'z', -.47)

    # Left & Right Main Gear tucked inside lower side intake bays (wheel bottom = 0.885m -> 0.01m!)
    for s, label in ((-1, 'R'), (1, 'L')):
        gx, gy, gz = s * .46, .16, .98
        g_main = m.part('GearMain' + label, airframe, (gx, gy, gz))
        g_main.rod(STEEL, (gx, gy, gz + .22), (gx, gy, gz), .032, 8, .028)
        g_main.rod(DARK, (gx, gy + .07, gz + .18), (gx, gy, gz + .04), .020, 6, .018, level=1)
        g_main.rod(INK, (gx - s * .032, gy, gz), (gx + s * .050, gy, gz), .095, 14, .095)
        g_main.rod(SILVER, (gx - s * .036, gy, gz), (gx + s * .054, gy, gz), .050, 10, .050, level=1)
        fold_anim(g_main, 'z', -.475)


# ---------------------------------------------------------------------------
# 2. Swept Delta Wings & 6 Hardpoint Weapons (2 Plasma Cannons + 4 Missiles)
# ---------------------------------------------------------------------------

def build_wings_and_armament(m, airframe):
    """Build compact swept wings, 2 inner boxy plasma cannons & 4 fast guided missiles."""
    # Rapid alternating 4-round burst recoil for the 2 INNER boxy plasma rail-cannons!
    gun_r = [(0, 0), (.07, .11), (.20, .01), (.50, 0), (.57, .11), (.72, .01), (1, 0)]
    gun_l = [(0, 0), (.25, 0), (.32, .11), (.46, .01), (.75, 0), (.82, .11), (.96, .01), (1, 0)]

    # Rapid 4-missile sequential ripple launch: MidR -> MidL -> TipR -> TipL!
    mid_r = [(0, 0), (.04, 0), (.18, -.52), (.32, -.52), (.82, -.04), (1, 0)]
    mid_l = [(0, 0), (.18, 0), (.32, -.52), (.46, -.52), (.88, -.04), (1, 0)]
    tip_r = [(0, 0), (.32, 0), (.46, -.52), (.60, -.52), (.92, -.04), (1, 0)]
    tip_l = [(0, 0), (.46, 0), (.60, -.52), (.74, -.52), (.96, -.04), (1, 0)]

    for s, label, g_keys, m_keys, t_keys in (
        (-1, 'R', gun_r, mid_r, tip_r),
        (1,  'L', gun_l, mid_l, tip_l),
    ):
        # 1. Compact Leading-Edge Root Extension (LEX) strake blending forward intake into wing
        airfoil_wing(
            airframe, (s * .30, -.78, 1.00), (s * .52, -.08, 1.00),
            root_chord=.86, tip_chord=1.08, thickness=.088,
            side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)

        # 2. Swept Light Delta-Trapezoidal Main Wing (x = ±0.46 to ±1.76; Hero & Front Views!)
        airfoil_wing(
            airframe, (s * .46, -.04, 1.00), (s * 1.76, .42, .96),
            root_chord=1.12, tip_chord=.38, thickness=.078,
            side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)
        # Signature Royal-Blue Swept Leading Edge + Bright Cyan Wing-Root Nav Light Strip (Hero View!)
        slab(airframe, TEAM, (s * 1.12, -.16, .99), (1.34, .12, .058),
             rot=(0, s * 1.5, s * 19), chamfer=.018, level=1)
        slab(airframe, LAMP, (s * .84, -.24, 1.00), (.34, .06, .048),
             rot=(0, s * 1.5, s * 19), level=1)
        slab(airframe, DARK, (s * 1.10, .52, .97), (1.16, .09, .044),
             rot=(0, s * 1.5, s * 5), chamfer=.012, level=1)
        # Compact Wingtip Launch Rail at x = ±1.78
        airframe.box(DARK, (s * 1.78, .40, .96), (.055, .52, .052), .012, level=1)

        # 3. HARDPOINT 1 (INNER, x = ±0.68): Boxy Plasma Rail-Cannon Pod (Detail Breakdown middle right!)
        gx, gy, gz = s * .68, .06, .80
        airframe.box(DARK, (gx, gy + .08, .92), (.08, .54, .16), .015, level=1)
        # Stationary rear power receiver housing under inner wing
        airframe.box(DARK, (gx, gy + .24, gz), (.16, .46, .16), .035)
        airframe.box(STEEL, (gx, gy + .24, gz + .06), (.12, .38, .05), .015, level=1)
        airframe.box(LAMP, (gx, gy + .47, gz), (.09, .03, .08), level=0)  # Rear glowing power port

        # Recoiling Boxy Plasma Rail-Cannon Barrel with Cyan Side Slit & Square Glowing Muzzle!
        slide = m.part('InnerGunSlide' + label, airframe, (gx, gy, gz))
        slide.box(DARK, (gx, gy - .24, gz), (.12, .62, .12), .022)
        slide.box(STEEL, (gx, gy - .22, gz + .045), (.10, .50, .04), .01, level=1)
        # Prominent glowing cyan plasma rail glowing along both flanks (Detail Breakdown & Hero View!)
        slide.box(LAMP, (gx, gy - .26, gz), (.132, .42, .046), level=1)
        slide.box(ACCENT, (gx, gy - .26, gz), (.142, .44, .062), level=0)
        # Boxy armored front emitter shroud + glowing square cyan muzzle bore!
        slide.box(DARK, (gx, gy - .54, gz), (.155, .18, .155), .028)
        slide.box(INK, (gx, gy - .635, gz), (.105, .04, .105), .012)
        slide.box(LAMP, (gx, gy - .645, gz), (.072, .03, .072), level=0)

        m.part('PlasmaMuzzle' + label, slide, (gx, gy - .70, gz))
        for clip in ('fire_ground', 'fire_air', 'fire_plasma'):
            slide.motion(clip, 'y', g_keys)

        # 4. HARDPOINT 2 (MID, x = ±1.08): Sleek Multi-Role Guided Missile (Front/Back/Hero Views!)
        mx, my, mz = s * 1.08, .20, .82
        airframe.box(DARK, (mx, my, .92), (.055, .48, .15), .012, level=1)
        msl = m.part('MidMissile' + label, airframe, (mx, my, mz))
        msl.rod(BONE, (mx, my + .44, mz), (mx, my - .40, mz), .054, 10, .054)
        msl.rod(TEAM, (mx, my - .10, mz), (mx, my - .20, mz), .058, 10, .058, level=1)
        msl.rod(SILVER, (mx, my - .40, mz), (mx, my - .64, mz), .052, 10, .012)
        msl.rod(DARK, (mx, my + .44, mz), (mx, my + .52, mz), .044, 8, .034, level=1)
        msl.rod(LAMP, (mx, my + .50, mz), (mx, my + .54, mz), .028, 6, .020, level=0)
        # Cruciform X tail & mid stabilizer fins
        for f_y, f_span, f_ch in ((my + .34, .23, .17), (my - .06, .16, .11)):
            slab(msl, TEAM if f_y > my else DARK, (mx, f_y, mz), (f_span, f_ch, .015),
                 rot=(0, 45, 0), level=1)
            slab(msl, TEAM if f_y > my else DARK, (mx, f_y, mz), (f_span, f_ch, .015),
                 rot=(0, -45, 0), level=1)

        m.part('MidMissileMuzzle' + label, airframe, (mx, my - .68, mz))
        for clip in ('fire_ground', 'fire_air', 'fire_missiles'):
            msl.motion(clip, 'y', m_keys)

        # 5. HARDPOINT 3 (WINGTIP, x = ±1.86): Light Missile with Glowing Cyan Seeker Nose!
        tx, ty, tz = s * 1.86, .40, .96
        tip_m = m.part('TipMissile' + label, airframe, (tx, ty, tz))
        tip_m.rod(BONE, (tx, ty + .40, tz), (tx, ty - .36, tz), .042, 10, .042)
        tip_m.rod(TEAM, (tx, ty - .14, tz), (tx, ty - .22, tz), .045, 10, .045, level=1)
        # Signature Glowing Cyan Seeker Nosecone (Front View & Hero View!)
        tip_m.rod(LAMP, (tx, ty - .36, tz), (tx, ty - .54, tz), .040, 8, .010)
        tip_m.rod(ACCENT, (tx, ty - .34, tz), (tx, ty - .56, tz), .046, 8, .014, level=0)
        tip_m.rod(DARK, (tx, ty + .40, tz), (tx, ty + .46, tz), .034, 8, .026, level=1)
        for f_y, f_span, f_ch in ((ty + .32, .20, .15), (ty - .28, .12, .08)):
            slab(tip_m, STEEL, (tx, f_y, tz), (f_span, f_ch, .014), rot=(0, 45, 0), level=1)
            slab(tip_m, STEEL, (tx, f_y, tz), (f_span, f_ch, .014), rot=(0, -45, 0), level=1)

        m.part('TipMissileMuzzle' + label, airframe, (tx, ty - .58, tz))
        for clip in ('fire_ground', 'fire_air', 'fire_missiles'):
            tip_m.motion(clip, 'y', t_keys)

    # Center fallback muzzle nodes
    m.part('GroundMuzzle', airframe, (0.0, -.64, .80))
    m.part('AirMuzzle', airframe, (0.0, -.58, .86))


# ---------------------------------------------------------------------------
# 3. Main Light Missile Fighter Assembly
# ---------------------------------------------------------------------------

def build_light_missile_jet(lod):
    m = Model('LightMissileJet', 7, lod)

    # Elevated flight pivot (z = 1.04m); drops -0.40m on 'deploy' to sit flush on landing gear!
    airframe = m.part('Airframe', m.root, (0.0, 0.0, 1.04))

    # 1. Compact Pointed Aerodynamic Fuselage (y = -1.96 nose to +1.42 engine deck)
    airframe.shell(BONE, [
        (-1.96, 0.0, .92, .05, .05),
        (-1.54, 0.0, .95, .28, .22),
        (-1.08, 0.0, .99, .54, .36),
        (-.38,  0.0, 1.03, .80, .46),
        (.48,   0.0, 1.03, .86, .46),
        (1.16,  0.0, 1.01, .80, .42),
        (1.42,  0.0, 1.00, .72, .36),
    ], cut=.18)
    # Royal-Blue Nose Collar & Dorsal Spine Armor Fairings (Hero & Detail Top-Right Views!)
    slab(airframe, TEAM, (0.0, -1.36, .98), (.40, .24, .28), rot=(6, 0, 0), chamfer=.07, level=1)
    slab(airframe, BONE, (0.0, .26, 1.24), (.46, 1.48, .14), chamfer=.06, taper=(.84, .92))
    slab(airframe, TEAM, (0.0, -.30, 1.28), (.42, .38, .10), rot=(8, 0, 0), chamfer=.05, level=1)
    # Compact dorsal VHF blade antenna right behind canopy (Hero & Side Views!)
    slab(airframe, STEEL, (0.0, -.26, 1.42), (.024, .12, .16), rot=(-22, 0, 0), level=1)
    # Dark ventral belly fairing
    airframe.box(DARK, (0.0, -.04, .82), (.54, 1.96, .12), .05)

    # 2. Luminous Cyan-Tinted Bubble Cockpit Canopy (Detail Breakdown top right & Hero View!)
    slab(airframe, INK, (0.0, -.82, 1.24), (.40, .96, .30), rot=(12, 0, 0),
         chamfer=.11, taper=(.68, .86))
    slab(airframe, ACCENT, (0.0, -.82, 1.27), (.36, .88, .24), rot=(12, 0, 0),
         chamfer=.09, taper=(.70, .86))
    slab(airframe, LAMP, (0.0, -.84, 1.25), (.28, .72, .14), rot=(12, 0, 0),
         chamfer=.06, level=1)
    # Armored canopy bow framing ribs (2 transverse ribs matching Detail Breakdown!)
    slab(airframe, DARK, (0.0, -.86, 1.28), (.42, .058, .26), rot=(12, 0, 0), level=1)
    slab(airframe, TEAM, (0.0, -1.24, 1.14), (.34, .14, .11), rot=(18, 0, 0), chamfer=.03, level=1)

    # 3. Angular Cheek Air Intakes + Glowing Cyan Ribbed Shoulder Vents (Front & Hero Views!)
    for s in (-1, 1):
        ix = s * .48
        slab(airframe, BONE, (ix, -.14, .92), (.34, 1.06, .32), rot=(0, 0, s * 6), chamfer=.055)
        slab(airframe, TEAM, (ix + s * .02, -.62, .94), (.36, .20, .34),
             rot=(0, 0, s * 6), chamfer=.045)
        airframe.box(DARK, (ix, -.68, .92), (.28, .12, .26), .035)
        airframe.box(INK, (ix, -.72, .92), (.20, .05, .18), .02)
        # Signature Upper Ribbed Glowing Cyan Intake Louvers above cheek intakes (Hero & Front Views!)
        airframe.box(DARK, (s * .42, -.34, 1.14), (.22, .26, .14), .03, level=1)
        airframe.box(LAMP, (s * .42, -.47, 1.14), (.15, .04, .085), level=1)
        # Twin raised dorsal engine nacelles with mid-body blue scoops & rear glowing cyan strips!
        airframe.box(BONE, (s * .28, .56, 1.14), (.34, 1.16, .26), .06, level=1)
        airframe.box(TEAM, (s * .28, .08, 1.24), (.26, .30, .12), .03, level=1)
        airframe.box(LAMP, (s * .28, 1.08, 1.24), (.18, .12, .04), level=0)

    # 4. Twin Tall Outward-Canted V-Tail Fins & Swept Horizontal Stabilators
    for s in (-1, 1):
        v_root = Vector((s * .36, .88, 1.14))
        v_tip = Vector((s * .66, 1.44, 1.98))
        e1, e2, e3 = ortho_basis(v_tip - v_root, Vector((0, -1, 0)))
        v_len = (v_tip - v_root).length
        oriented_prism(airframe, BONE, (v_root + v_tip) * .5, e1, e2, e3,
                       [(-v_len * .50, .062, .68), (v_len * .18, .048, .44), (v_len * .50, .026, .24)],
                       chamfer_ratio=.14)
        oriented_prism(airframe, TEAM, (v_root + v_tip) * .5 + e2 * .18, e1, e2, e3,
                       [(-v_len * .46, .068, .12), (v_len * .46, .032, .07)],
                       chamfer_ratio=.10, level=1)
        oriented_prism(airframe, TEAM, v_tip - e3 * .05, e1, e2, e3,
                       [(-.06, .036, .26), (.05, .028, .22)], chamfer_ratio=.08, level=1)

        airfoil_wing(
            airframe, (s * .38, 1.12, 1.00), (s * 1.10, 1.48, .98),
            root_chord=.54, tip_chord=.22, thickness=.058,
            side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)

    # 5. Twin Cobalt-Collared Circular Exhaust Nozzles (Back View & Detail Breakdown bottom right!)
    for s, label in ((-1, 'R'), (1, 'L')):
        ex = s * .23
        airframe.rod(TEAM, (ex, 1.28, 1.00), (ex, 1.44, 1.00), .225, 14, .212)
        airframe.rod(STEEL, (ex, 1.40, 1.00), (ex, 1.56, 1.00), .208, 14, .185)
        airframe.rod(DARK, (ex, 1.48, 1.00), (ex, 1.68, 1.00), .198, 12, .162)
        airframe.rod(INK, (ex, 1.60, 1.00), (ex, 1.70, 1.00), .150, 12, .138)
        airframe.rod(LAMP, (ex, 1.64, 1.00), (ex, 1.71, 1.00), .128, 12, .114)
        m.part('Exhaust' + label, airframe, (ex, 1.74, 1.00))

    # Pulsing Cyan Afterburner Exhaust Plumes (tucked inside engines when landed in deploy!)
    plumes = m.part('AfterburnerPlumes', airframe, (0.0, 1.68, 1.00))
    for s in (-1, 1):
        ex = s * .23
        plumes.rod(LAMP, (ex, 1.62, 1.00), (ex, 2.08, 1.00), .108, 10, .024)
        plumes.rod(ACCENT, (ex, 1.60, 1.00), (ex, 2.46, 1.00), .138, 12, .016)
    waves(plumes, 'idle_loop', 'y', .06, cycles=2)
    plumes.motion('move_loop', 'y', [(0, .26), (.25, .42), (.50, .28), (.75, .44), (1, .26)])
    for clip in ('fire_ground', 'fire_air', 'fire_plasma', 'fire_missiles'):
        plumes.motion(clip, 'y', [(0, .18), (.5, .34), (1, .18)])
    fold_anim(plumes, 'y', -.88)

    # 6. Mount Swept Wings, 2 Inner Plasma Cannons, 4 Light Missiles & Retractable Gear
    build_wings_and_armament(m, airframe)
    build_light_gear(m, airframe)

    # 7. Nimble Light Interceptor Flight, Salvo & Landing Animations (1 trans + 1 rot axis per clip!)
    waves(airframe, 'idle_loop', 'z', .055)
    waves(airframe, 'idle_loop', 'ry', 4.0)

    waves(airframe, 'move_loop', 'z', .035, cycles=2)
    airframe.motion('move_loop', 'rx', [(0, 3.0), (.5, 4.2), (1, 3.0)])

    airframe.motion('fire_ground', 'rx', [(0, 0), (.12, 8.5), (.82, 7.0), (1, 0)])
    airframe.motion('fire_air', 'rx', [(0, 0), (.12, -5.0), (.82, -3.5), (1, 0)])
    airframe.motion('fire_plasma', 'rx', [(0, 0), (.12, 4.0), (.84, 3.2), (1, 0)])
    airframe.motion('fire_missiles', 'rx', [(0, 0), (.10, -2.5), (.78, -2.0), (1, 0)])

    # Landing / Parked Stance ('deploy' / 'fold'): lowers -0.40m onto extended tricycle gear!
    fold_anim(airframe, 'z', -.40)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='missile_jet',
        build_fn=build_light_missile_jet,
        theme=LIGHT_JET_THEME,
        accent_cfg=LIGHT_JET_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=2.0,
        cam_views=[('hero', (.62, -1, .44)), ('front', (0, -1, .05)),
                   ('side', (-1, 0, .05)), ('back', (0, 1, .05))],
        extra_clips=EXTRA_CLIPS,
    )