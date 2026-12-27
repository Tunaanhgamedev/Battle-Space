"""Standalone factory unit: Supersonic Fighter Jet (Interceptor & Strike Fighter).
Strictly aligned to 'máy bay chiến đấu 3d.png' (Front / Side / Back / Detail Breakdown).
Produced exclusively by the Air Factory ('air_factory').
Armament (7 hardpoints):
  - 1x Nose Chin Plasma Autocannon (NoseGunMuzzle): fast air & ground bursts
  - 2x Inner Underwing Strike Pods/Bombs (InnerPodMuzzleR/L): ground strike
  - 2x Mid Underwing Multi-Role Missiles (MidMissileMuzzleR/L): air & ground
  - 2x Wingtip Interceptor Missiles (TipMissileMuzzleR/L): high-speed air-to-air
Features twin serrated cyan afterburner nozzles, pulsing exhaust plumes,
and fully retractable tricycle landing gear ('deploy' / 'fold').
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

# Crisp Supersonic Aerospace Fighter palette: white fuselage, cobalt trim & cyan burners
FIGHTER_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .55, .64),
    'bone': (.86, .90, .94),
    'team': (.05, .30, .86),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: translucent radiant cyan plasma for twin afterburners & tinted canopy
JET_AFTERBURNER = {
    'name': 'BS_JetAfterburner',
    'color': (.16, .95, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .52,
    'emission': 3.6,
}
REF_IMAGE = 'máy bay chiến đấu 3d.png'

# Extra clips for independent nose-cannon strafing & inner bomb-pod strike
EXTRA_CLIPS = {
    'fire_gun': (236, 16),
    'fire_bombs': (260, 20),
}


# ---------------------------------------------------------------------------
# 1. Retractable Tricycle Landing Gear (Hidden in Flight, Deployed in 'deploy')
# ---------------------------------------------------------------------------

def build_retractable_gear(m, airframe):
    """Tricycle landing gear concealed inside opaque fuselage in flight, extends on deploy."""
    # Front Nose Gear (twin small wheels tucked inside nose bay at z = 0.97)
    g_nose = m.part('GearNose', airframe, (0.0, -1.16, .97))
    g_nose.rod(STEEL, (0.0, -1.16, 1.18), (0.0, -1.16, .97), .028, 8, .024)
    g_nose.rod(DARK, (-.065, -1.16, .97), (.065, -1.16, .97), .022, 6, .022, level=1)
    for sx in (-1, 1):
        g_nose.rod(INK, (sx * .045, -1.16, .97), (sx * .085, -1.16, .97), .088, 12, .088)
        g_nose.rod(SILVER, (sx * .050, -1.16, .97), (sx * .088, -1.16, .97), .046, 10, .046, level=1)
    # Drops -0.43m while airframe drops -0.44m -> wheel bottom sits flush at z = 0.012m!
    fold_anim(g_nose, 'z', -.43)

    # Left & Right Main Landing Gear tucked inside lower intake bays at x = ±0.50, y = +0.20
    for s, label in ((-1, 'R'), (1, 'L')):
        gx, gy, gz = s * .50, .20, .99
        g_main = m.part('GearMain' + label, airframe, (gx, gy, gz))
        g_main.rod(STEEL, (gx, gy, gz + .24), (gx, gy, gz), .034, 8, .030)
        g_main.rod(DARK, (gx, gy + .08, gz + .20), (gx, gy, gz + .04), .022, 6, .020, level=1)
        # Main landing wheel
        g_main.rod(INK, (gx - s * .035, gy, gz), (gx + s * .055, gy, gz), .105, 14, .105)
        g_main.rod(SILVER, (gx - s * .040, gy, gz), (gx + s * .060, gy, gz), .055, 10, .055, level=1)
        fold_anim(g_main, 'z', -.43)


# ---------------------------------------------------------------------------
# 2. Main Swept Wings & 6 Hardpoint Weapons (3 per Wing, Front & Detail Views)
# ---------------------------------------------------------------------------

def build_wings_and_hardpoints(m, airframe):
    """Build swept main wings, blue leading edges & 3 ordnance pylons per wing (6 total)."""
    # Crisp staggered launch kicks for missiles & strike pods
    launch_r = [(0, 0), (.06, -.44), (.24, -.44), (.74, -.04), (1, 0)]
    launch_l = [(0, 0), (.20, 0), (.28, -.44), (.46, -.44), (.88, -.04), (1, 0)]

    for s, label, l_keys in ((-1, 'R', launch_r), (1, 'L', launch_l)):
        # 1. Leading-Edge Root Extension (LEX) strake blending nose into main wing (Top/Iso View!)
        airfoil_wing(
            airframe, (s * .32, -.88, 1.04), (s * .56, -.10, 1.04),
            root_chord=.96, tip_chord=1.18, thickness=.095,
            side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)

        # 2. Sleek Swept Main Fighter Wing (x = ±0.50 out to ±1.92, Front & Side Views!)
        airfoil_wing(
            airframe, (s * .48, -.08, 1.04), (s * 1.92, .44, 1.00),
            root_chord=1.16, tip_chord=.36, thickness=.082,
            side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)
        # Signature Royal-Blue Swept Leading-Edge Stripe & Trailing Flap Trim
        slab(airframe, TEAM, (s * 1.22, -.22, 1.03), (1.46, .13, .062),
             rot=(0, s * 1.5, s * 20), chamfer=.02, level=1)
        slab(airframe, DARK, (s * 1.20, .54, 1.01), (1.28, .10, .048),
             rot=(0, s * 1.5, s * 6), chamfer=.012, level=1)
        # Wingtip Launch Rail Housing at x = ±1.94
        airframe.box(DARK, (s * 1.94, .42, 1.00), (.06, .52, .055), .012, level=1)

        # 3. HARDPOINT 1 (INNER, x = ±0.78): Heavy Air-to-Ground Strike Pod / Glide Bomb
        # Matches the cylindrical pod with glowing cyan core ring in Front & Back Views!
        px1, py1, pz1 = s * .78, .06, .84
        airframe.box(DARK, (px1, py1, .95), (.06, .52, .16), .015, level=1)
        pod = m.part('InnerPod' + label, airframe, (px1, py1, pz1))
        pod.rod(BONE, (px1, py1 + .42, pz1), (px1, py1 - .38, pz1), .088, 12, .088)
        pod.rod(DARK, (px1, py1 - .14, pz1), (px1, py1 - .30, pz1), .092, 12, .092, level=1)
        pod.rod(STEEL, (px1, py1 - .38, pz1), (px1, py1 - .58, pz1), .086, 12, .036)
        pod.rod(LAMP, (px1, py1 - .54, pz1), (px1, py1 - .60, pz1), .046, 10, .036, level=0)
        # Glowing cyan tail core ring visible in Back View!
        pod.rod(DARK, (px1, py1 + .42, pz1), (px1, py1 + .50, pz1), .076, 10, .062, level=1)
        pod.rod(LAMP, (px1, py1 + .47, pz1), (px1, py1 + .52, pz1), .054, 10, .048)
        # Compact rear stabilizing fins
        pod.box(DARK, (px1, py1 + .32, pz1), (.22, .18, .018), level=1)
        pod.box(DARK, (px1, py1 + .32, pz1), (.018, .18, .22), level=1)

        m.part('InnerPodMuzzle' + label, pod, (px1, py1 - .64, pz1))
        pod.motion('fire_ground', 'y', l_keys)
        pod.motion('fire_bombs', 'y', l_keys)

        # 4. HARDPOINT 2 (MID, x = ±1.24): Medium Multi-Role Guided Missile (Detail Breakdown!)
        px2, py2, pz2 = s * 1.24, .20, .86
        airframe.box(DARK, (px2, py2, .96), (.055, .48, .15), .012, level=1)
        msl = m.part('MidMissile' + label, airframe, (px2, py2, pz2))
        msl.rod(BONE, (px2, py2 + .46, pz2), (px2, py2 - .44, pz2), .056, 10, .056)
        msl.rod(TEAM, (px2, py2 - .12, pz2), (px2, py2 - .22, pz2), .060, 10, .060, level=1)
        msl.rod(SILVER, (px2, py2 - .44, pz2), (px2, py2 - .68, pz2), .054, 10, .012)
        msl.rod(DARK, (px2, py2 + .46, pz2), (px2, py2 + .54, pz2), .046, 8, .036, level=1)
        msl.rod(LAMP, (px2, py2 + .52, pz2), (px2, py2 + .56, pz2), .028, 6, .020, level=0)
        # Prominent cruciform tail & mid fins (matches X-silhouette in Front/Back Views!)
        for f_y, f_span, f_ch in ((py2 + .36, .24, .18), (py2 - .06, .18, .12)):
            slab(msl, DARK, (px2, f_y, pz2), (f_span, f_ch, .016), rot=(0, 45, 0), level=1)
            slab(msl, DARK, (px2, f_y, pz2), (f_span, f_ch, .016), rot=(0, -45, 0), level=1)

        m.part('MidMissileMuzzle' + label, msl, (px2, py2 - .72, pz2))
        msl.motion('fire_ground', 'y', l_keys)
        msl.motion('fire_air', 'y', l_keys)

        # 5. HARDPOINT 3 (WINGTIP, x = ±2.02): Sleek Sidewinder Interceptor Missile (Air-to-Air!)
        px3, py3, pz3 = s * 2.02, .42, 1.00
        tip_m = m.part('TipMissile' + label, airframe, (px3, py3, pz3))
        tip_m.rod(BONE, (px3, py3 + .42, pz3), (px3, py3 - .40, pz3), .040, 10, .040)
        tip_m.rod(TEAM, (px3, py3 - .16, pz3), (px3, py3 - .24, pz3), .043, 10, .043, level=1)
        tip_m.rod(SILVER, (px3, py3 - .40, pz3), (px3, py3 - .58, pz3), .038, 8, .010)
        tip_m.rod(DARK, (px3, py3 + .42, pz3), (px3, py3 + .48, pz3), .034, 8, .026, level=1)
        # X-fins at rear & forward canards on wingtip interceptor missile
        for f_y, f_span, f_ch in ((py3 + .34, .20, .15), (py3 - .32, .13, .08)):
            slab(tip_m, STEEL, (px3, f_y, pz3), (f_span, f_ch, .014), rot=(0, 45, 0), level=1)
            slab(tip_m, STEEL, (px3, f_y, pz3), (f_span, f_ch, .014), rot=(0, -45, 0), level=1)

        m.part('TipMissileMuzzle' + label, tip_m, (px3, py3 - .62, pz3))
        tip_m.motion('fire_air', 'y', l_keys)

    # Fallback centered air & ground muzzle nodes
    m.part('AirMuzzle', airframe, (0.0, -.62, .94))


# ---------------------------------------------------------------------------
# 3. Main Supersonic Twin-Engine Fighter Jet Assembly
# ---------------------------------------------------------------------------

def build_fighter_jet(lod):
    m = Model('FighterJet', 6, lod)

    # Elevated flight pivot (z = 1.08m) so airframe flies cleanly & lands flush on deploy!
    airframe = m.part('Airframe', m.root, (0.0, 0.0, 1.08))

    # 1. Sleek Pointed Supersonic Fuselage & Nose Radome (y = -2.18 nose to +1.60 engine deck)
    airframe.shell(BONE, [
        (-2.18, 0.0, .96, .06, .06),
        (-1.74, 0.0, .99, .30, .24),
        (-1.24, 0.0, 1.03, .56, .38),
        (-.48,  0.0, 1.07, .82, .48),
        (.48,   0.0, 1.07, .88, .48),
        (1.24,  0.0, 1.05, .82, .44),
        (1.58,  0.0, 1.04, .74, .38),
    ], cut=.18)
    # Signature Royal-Blue Collar Stripe around Nose Radome & Dorsal Spine (Front/Side/Iso Views!)
    slab(airframe, TEAM, (0.0, -1.52, 1.02), (.42, .26, .30), rot=(6, 0, 0), chamfer=.08, level=1)
    slab(airframe, BONE, (0.0, .28, 1.29), (.48, 1.62, .14), chamfer=.06, taper=(.84, .92))
    slab(airframe, TEAM, (0.0, -.36, 1.32), (.44, .42, .10), rot=(8, 0, 0), chamfer=.05, level=1)
    # Dark ventral keel fairing along lower centerline
    airframe.box(DARK, (0.0, -.04, .85), (.56, 2.18, .12), .05)

    # 2. Curved Tandem Bubble Cockpit Canopy (Front / Side / Detail Top-Right Views!)
    slab(airframe, INK, (0.0, -.92, 1.28), (.42, 1.08, .32), rot=(12, 0, 0),
         chamfer=.12, taper=(.68, .86))
    slab(airframe, ACCENT, (0.0, -.92, 1.31), (.38, .98, .24), rot=(12, 0, 0),
         chamfer=.10, taper=(.70, .86), level=1)
    # Canopy framing bow separating front pilot & rear WSO seats + HUD glow
    slab(airframe, DARK, (0.0, -.94, 1.32), (.44, .065, .28), rot=(12, 0, 0), level=1)
    slab(airframe, TEAM, (0.0, -1.36, 1.18), (.36, .16, .12), rot=(18, 0, 0), chamfer=.03, level=1)
    airframe.box(LAMP, (0.0, -1.24, 1.20), (.12, .05, .05), level=0)

    # 3. Angular Side Cheek Air Intakes under Wing Roots (Front & Side Views!)
    for s in (-1, 1):
        ix = s * .52
        slab(airframe, BONE, (ix, -.16, .95), (.36, 1.16, .34), rot=(0, 0, s * 6), chamfer=.06)
        # Signature Royal-Blue Angled Chevron Trim wrapping front intake rim!
        slab(airframe, TEAM, (ix + s * .02, -.68, .96), (.38, .22, .36),
             rot=(0, 0, s * 6), chamfer=.05)
        slab(airframe, TEAM, (ix + s * .18, -.52, .94), (.04, .46, .22),
             rot=(18, 0, s * 6), level=1)
        # Recessed dark supersonic air intake throat facing -Y
        airframe.box(DARK, (ix, -.74, .94), (.30, .14, .28), .04)
        airframe.box(INK, (ix, -.79, .94), (.22, .06, .20), .02)

    # 4. Under-Chin Internal Plasma Autocannon (NoseGunSlide -> NoseGunMuzzle)
    airframe.box(DARK, (0.0, -1.42, .88), (.16, .42, .12), .03, level=1)
    gun_slide = m.part('NoseGunSlide', airframe, (0.0, -1.48, .87))
    gun_slide.rod(STEEL, (0.0, -1.48, .87), (0.0, -1.84, .87), .032, 8, .026)
    gun_slide.rod(DARK, (0.0, -1.76, .87), (0.0, -1.90, .87), .042, 8, .036)
    gun_slide.rod(LAMP, (0.0, -1.88, .87), (0.0, -1.92, .87), .022, 6, .018, level=0)
    m.part('NoseGunMuzzle', gun_slide, (0.0, -1.98, .87))
    m.part('GroundMuzzle', gun_slide, (0.0, -1.98, .87))

    # Crisp 4-round rapid supersonic cannon burst!
    gun_burst = [(0, 0), (.06, .085), (.16, .005),
                 (.24, 0), (.30, .085), (.40, .005),
                 (.48, 0), (.54, .085), (.64, .005),
                 (.72, 0), (.78, .085), (.90, .005), (1, 0)]
    for clip in ('fire_ground', 'fire_air', 'fire_gun'):
        gun_slide.motion(clip, 'y', gun_burst)

    # 5. Twin Outward-Canted Vertical Tail Fins & Swept Horizontal Stabilators (Front/Side/Back!)
    for s in (-1, 1):
        # Tall swept canted twin rudders (rising to z = 2.02m, exact F/A-18 angle!)
        v_root = Vector((s * .38, .96, 1.18))
        v_tip = Vector((s * .68, 1.56, 2.02))
        e1, e2, e3 = ortho_basis(v_tip - v_root, Vector((0, -1, 0)))
        v_len = (v_tip - v_root).length
        oriented_prism(airframe, BONE, (v_root + v_tip) * .5, e1, e2, e3,
                       [(-v_len * .50, .065, .72), (v_len * .18, .050, .48), (v_len * .50, .028, .26)],
                       chamfer_ratio=.14)
        # Signature Royal-Blue Leading Edge & Top Fin Cap!
        oriented_prism(airframe, TEAM, (v_root + v_tip) * .5 + e2 * .20, e1, e2, e3,
                       [(-v_len * .46, .072, .13), (v_len * .46, .034, .08)],
                       chamfer_ratio=.10, level=1)
        oriented_prism(airframe, TEAM, v_tip - e3 * .05, e1, e2, e3,
                       [(-.06, .038, .28), (.05, .030, .24)], chamfer_ratio=.08, level=1)

        # Swept Horizontal Rear Tailplane Stabilators
        airfoil_wing(
            airframe, (s * .42, 1.24, 1.04), (s * 1.18, 1.62, 1.02),
            root_chord=.58, tip_chord=.22, thickness=.060,
            side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)

    # 6. Twin Large Circular Variable Jet Exhaust Nozzles (Back View & Detail Breakdown bottom right!)
    for s, label in ((-1, 'R'), (1, 'L')):
        ex = s * .24
        # Faceted dark-steel variable engine petals + glowing cyan afterburner interior!
        airframe.rod(STEEL, (ex, 1.44, 1.04), (ex, 1.68, 1.04), .215, 14, .195)
        airframe.rod(DARK, (ex, 1.58, 1.04), (ex, 1.82, 1.04), .205, 12, .165)
        airframe.rod(INK, (ex, 1.72, 1.04), (ex, 1.84, 1.04), .155, 12, .142)
        airframe.rod(LAMP, (ex, 1.76, 1.04), (ex, 1.85, 1.04), .132, 12, .118)
        m.part('Exhaust' + label, airframe, (ex, 1.88, 1.04))

    # Pulsing Supersonic Cyan Afterburner Plumes (retract hidden inside engines when landed in deploy!)
    plumes = m.part('AfterburnerPlumes', airframe, (0.0, 1.82, 1.04))
    for s in (-1, 1):
        ex = s * .24
        plumes.rod(LAMP, (ex, 1.76, 1.04), (ex, 2.26, 1.04), .112, 10, .025)
        plumes.rod(ACCENT, (ex, 1.74, 1.04), (ex, 2.66, 1.04), .145, 12, .018)
    waves(plumes, 'idle_loop', 'y', .06, cycles=2)
    # Roaring full-afterburner extension during high-speed cruise/intercept!
    plumes.motion('move_loop', 'y', [(0, .28), (.25, .44), (.50, .30), (.75, .46), (1, .28)])
    for clip in ('fire_ground', 'fire_air', 'fire_gun', 'fire_bombs'):
        plumes.motion(clip, 'y', [(0, .18), (.5, .34), (1, .18)])
    # Tuck plumes cleanly inside engines when landing/parked on runway!
    fold_anim(plumes, 'y', -.94)

    # 7. Mount Swept Wings, 6 Underwing/Wingtip Hardpoints & Retractable Tricycle Landing Gear
    build_wings_and_hardpoints(m, airframe)
    build_retractable_gear(m, airframe)

    # 8. High-Speed Supersonic Flight, Dogfight & Landing Animations (1 trans + 1 rot axis per clip!)
    waves(airframe, 'idle_loop', 'z', .055)
    waves(airframe, 'idle_loop', 'ry', 3.5)

    waves(airframe, 'move_loop', 'z', .035, cycles=2)
    airframe.motion('move_loop', 'rx', [(0, 2.5), (.5, 3.5), (1, 2.5)])

    airframe.motion('fire_ground', 'rx', [(0, 0), (.12, 9.0), (.82, 7.5), (1, 0)])
    airframe.motion('fire_air', 'rx', [(0, 0), (.12, -5.5), (.82, -4.0), (1, 0)])
    airframe.motion('fire_gun', 'rx', [(0, 0), (.12, 4.0), (.84, 3.5), (1, 0)])
    airframe.motion('fire_bombs', 'rx', [(0, 0), (.14, 7.5), (.82, 6.0), (1, 0)])

    # Landing / Hangar Rest Mode ('deploy' / 'fold'): lowers -0.44m onto extended tricycle gear!
    fold_anim(airframe, 'z', -.44)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='fighter',
        build_fn=build_fighter_jet,
        theme=FIGHTER_THEME,
        accent_cfg=JET_AFTERBURNER,
        ref_image=REF_IMAGE,
        light_scale=2.1,
        cam_views=[('hero', (.62, -1, .44)), ('front', (0, -1, .05)),
                   ('side', (-1, 0, .05)), ('back', (0, 1, .05))],
        extra_clips=EXTRA_CLIPS,
    )