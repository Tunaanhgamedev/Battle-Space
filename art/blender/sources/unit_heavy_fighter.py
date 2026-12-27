"""Standalone factory unit: Apex Heavy Strike Fighter (0.8x Titan-Scale Flying Dreadnought).
Strictly aligned to 'Chiến cơ hạng nặng.png' & 'Chiến cơ hạng nặng 3d.png'.
Produced exclusively by the Air Factory ('air_factory').
Top-tier apex aircraft (~6.75m long x ~8.25m wingspan x ~3.15m tall — 0.8x Titan scale!):
  - Strongest firepower, highest HP/armor, and slowest movement speed in the Air Factory.
Armament (9 weapons across 4 distinct banks):
  - Bank 1 (Chin)   : 1x Massive Underslung Siege Plasma Cannon (MainCannonMuzzle)
  - Bank 2 (Dorsal) : 2x 360-deg Twin-Barrel Point-Defense Turrets (DorsalMuzzleR/L)
  - Bank 3 (Inboard): 2x Heavy Siege Bomb / Plasma Torpedo Pods (HeavyBombMuzzleR/L)
  - Bank 4 (Outboard): 4x Heavy Guided Strike Missiles (MidMissileMuzzleR/L, OuterMissileMuzzleR/L)
Includes retractable heavy tricycle landing gear ('deploy' / 'fold').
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

# Heavy Armored Flying Dreadnought palette: thick ceramic white, cobalt blue & cyan plasma
HEAVY_FIGHTER_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .55, .64),
    'bone': (.86, .90, .94),
    'team': (.05, .30, .86),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for twin afterburners, cannon & glass
APEX_PLASMA = {
    'name': 'BS_ApexPlasma',
    'color': (.16, .95, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .52,
    'emission': 3.6,
}
REF_IMAGE = 'Chiến cơ hạng nặng 3d.png'

# Extra dedicated clips for independent Siege Cannon, Dorsal PD Turrets & Bomb/Missile Salvo
EXTRA_CLIPS = {
    'fire_siege': (236, 18),
    'fire_turrets': (262, 16),
    'fire_bombs': (286, 22),
}


# ---------------------------------------------------------------------------
# 1. Heavy Retractable Tricycle Landing Gear (Hidden in Flight, Deployed in 'deploy')
# ---------------------------------------------------------------------------

def build_heavy_landing_gear(m, airframe):
    """Heavy tricycle landing gear concealed inside opaque hull in flight, lands flush at z=0."""
    # Front Twin-Wheel Nose Gear tucked right behind Chin Siege Cannon (y = -1.62, z = 1.64)
    # In flight: wheel spans z=1.48..1.80 (inside hull belly 1.44..2.28).
    # On deploy: Airframe drops -0.92m & gear drops -0.56m -> wheel center 0.16m -> bottom z=0.00!
    g_nose = m.part('GearNose', airframe, (0.0, -1.62, 1.64))
    g_nose.rod(STEEL, (0.0, -1.62, 2.22), (0.0, -1.62, 1.64), .055, 8, .048)
    g_nose.rod(DARK, (-.13, -1.62, 1.64), (.13, -1.62, 1.64), .042, 6, .042, level=1)
    for sx in (-1, 1):
        g_nose.rod(INK, (sx * .085, -1.62, 1.64), (sx * .160, -1.62, 1.64), .160, 12, .160)
        g_nose.rod(SILVER, (sx * .092, -1.62, 1.64), (sx * .165, -1.62, 1.64), .085, 10, .085, level=1)
    fold_anim(g_nose, 'z', -.56)

    # Left & Right Heavy Main Landing Gear tucked inside lower intake sponsons (x = ±1.06, y = +0.26)
    # On deploy: Airframe drops -0.92m & gear drops -0.58m -> wheel center 0.20m -> bottom z=0.00!
    for s, label in ((-1, 'R'), (1, 'L')):
        gx, gy, gz = s * 1.06, .26, 1.70
        g_main = m.part('GearMain' + label, airframe, (gx, gy, gz))
        g_main.rod(STEEL, (gx, gy, 2.26), (gx, gy, gz), .068, 8, .058)
        g_main.rod(DARK, (gx, gy + .18, 2.16), (gx, gy, gz + .12), .042, 6, .038, level=1)
        g_main.rod(INK, (gx - s * .075, gy, gz), (gx + s * .105, gy, gz), .200, 14, .200)
        g_main.rod(SILVER, (gx - s * .082, gy, gz), (gx + s * .112, gy, gz), .105, 10, .105, level=1)
        fold_anim(g_main, 'z', -.58)


# ---------------------------------------------------------------------------
# 2. BANK 1: Massive Underslung Chin Siege Plasma Cannon (Detail Breakdown top right!)
# ---------------------------------------------------------------------------

def build_chin_siege_cannon(m, airframe):
    """Build massive articulated under-chin Siege Plasma Cannon with glowing cyan side drums."""
    pivot = (0.0, -2.36, 1.32)
    chin = m.part('ChinPitch', airframe, pivot)

    # Heavy Armored Chin Turret Pedestal & Gimbal Yoke
    chin.box(DARK, (0.0, -2.32, 1.54), (.46, .54, .26), .05)
    chin.rod(STEEL, (0.0, -2.36, 1.44), (0.0, -2.36, 1.64), .18, 12, .16, level=1)

    # Massive Boxy Siege Cannon Receiver + Iconic Twin Glowing Circular Cyan Reactor Drums!
    chin.box(BONE, (0.0, -2.36, 1.30), (.48, .88, .44), .07)
    chin.box(DARK, (0.0, -2.36, 1.30), (.52, .56, .34), .05, level=1)
    # Circular cyan reactor drums protruding cleanly on both flanks of the cannon breech!
    chin.rod(STEEL, (-.34, -2.38, 1.30), (.34, -2.38, 1.30), .19, 14, .19)
    chin.rod(DARK, (-.36, -2.38, 1.30), (.36, -2.38, 1.30), .15, 14, .15, level=1)
    chin.rod(LAMP, (-.37, -2.38, 1.30), (.37, -2.38, 1.30), .12, 12, .12)
    chin.rod(ACCENT, (-.385, -2.38, 1.30), (.385, -2.38, 1.30), .135, 12, .135, level=0)

    # Heavy Recoiling Siege Plasma Cannon Barrel Assembly
    slide = m.part('ChinCannonSlide', chin, (0.0, -2.74, 1.30))
    # Rear heavy cylindrical collar & main barrel jacket
    slide.rod(DARK, (0.0, -2.70, 1.30), (0.0, -3.56, 1.30), .145, 14, .136)
    slide.rod(STEEL, (0.0, -2.78, 1.30), (0.0, -3.02, 1.30), .162, 14, .155, level=1)
    # Prominent Glowing Cyan Side Plasma Accelerator Slits running along the heavy barrel!
    slide.box(LAMP, (0.0, -3.16, 1.30), (.305, .64, .072), level=1)
    slide.box(ACCENT, (0.0, -3.16, 1.30), (.325, .68, .098), level=0)
    # Massive Armored Ceramic-White & Dark Muzzle Shroud + Blazing Cyan Plasma Bore!
    slide.rod(BONE, (0.0, -3.44, 1.30), (0.0, -3.86, 1.30), .172, 14, .160)
    slide.rod(DARK, (0.0, -3.48, 1.30), (0.0, -3.60, 1.30), .178, 14, .178, level=1)
    slide.rod(INK, (0.0, -3.82, 1.30), (0.0, -3.90, 1.30), .122, 12, .112)
    slide.rod(LAMP, (0.0, -3.84, 1.30), (0.0, -3.91, 1.30), .092, 12, .082)
    slide.rod(ACCENT, (0.0, -3.86, 1.30), (0.0, -3.94, 1.30), .105, 10, .062, level=0)

    m.part('MainCannonMuzzle', slide, (0.0, -4.02, 1.30))
    m.part('GroundMuzzle', slide, (0.0, -4.02, 1.30))

    # Heavy high-power siege cannon recoil (kicks back -0.28m with slow hydraulic recovery!)
    heavy_recoil = [(0, 0), (.10, .28), (.28, .22), (.68, .04), (1, 0)]
    for clip in ('fire_ground', 'fire_air', 'fire_siege'):
        slide.motion(clip, 'y', heavy_recoil)

    # Pitch downward (+12 deg) for ground siege bombardment, upward (-6 deg) for heavy air targets!
    chin.motion('fire_ground', 'rx', [(0, 0), (.12, 12), (.82, 12), (1, 0)])
    chin.motion('fire_air', 'rx', [(0, 0), (.12, -6), (.82, -6), (1, 0)])
    chin.motion('fire_siege', 'rx', [(0, 0), (.12, 8), (.80, 8), (1, 0)])
    return chin


# ---------------------------------------------------------------------------
# 3. BANK 2: Twin 360-Deg Dorsal Point-Defense Autocannon Turrets (Iso & Front/Side Views!)
# ---------------------------------------------------------------------------

def build_dorsal_pd_turrets(m, airframe):
    """Build left & right armored dorsal dual-barrel autocannon turrets on upper engine shoulders."""
    burst_r = [(0, 0), (.07, .12), (.20, .01), (.50, 0), (.57, .12), (.72, .01), (1, 0)]
    burst_l = [(0, 0), (.25, 0), (.32, .12), (.46, .01), (.75, 0), (.82, .12), (.96, .01), (1, 0)]

    for s, label, keys, phase in ((-1, 'R', burst_r, 0.0), (1, 'L', burst_l, .5)):
        tx, ty, tz = s * 1.12, -.52, 2.38

        # Stationary circular turret armored ring collar atop shoulder engine pod
        airframe.rod(DARK, (tx, ty, 2.26), (tx, ty, 2.40), .30, 12, .27)
        airframe.rod(STEEL, (tx, ty, 2.34), (tx, ty, 2.42), .26, 12, .25, level=1)

        # Independently Rotating 360-deg Turret Head (Left/Right)
        tur = m.part('DorsalTurret' + label, airframe, (tx, ty, tz))
        tur.box(BONE, (tx, ty + .02, tz + .11), (.38, .44, .22), .06)
        tur.box(TEAM, (tx, ty + .08, tz + .22), (.26, .28, .06), .025, level=1)
        tur.box(DARK, (tx, ty - .18, tz + .11), (.30, .10, .16), .02, level=1)

        # Recoiling Twin Parallel Autocannon Barrels
        slide = m.part('DorsalGunSlide' + label, tur, (tx, ty - .18, tz + .11))
        for dx_b in (-.075, .075):
            slide.rod(DARK, (tx + dx_b, ty - .16, tz + .11), (tx + dx_b, ty - .64, tz + .11), .038, 8, .032)
            slide.rod(STEEL, (tx + dx_b, ty - .58, tz + .11), (tx + dx_b, ty - .70, tz + .11), .046, 8, .042, level=1)
            slide.rod(LAMP, (tx + dx_b, ty - .68, tz + .11), (tx + dx_b, ty - .72, tz + .11), .024, 6, .020, level=0)

        m.part('DorsalMuzzle' + label, slide, (tx, ty - .78, tz + .11))

        # Slow alert scanning sweep in idle; focused forward/outward defense in combat!
        waves(tur, 'idle_loop', 'rz', 18.0, phase=phase)
        for clip in ('fire_ground', 'fire_air', 'fire_turrets'):
            slide.motion(clip, 'y', keys)


# ---------------------------------------------------------------------------
# 4. Broad Swept Wings & BANKS 3–4 (2 Heavy Siege Bombs + 4 Heavy Missiles)
# ---------------------------------------------------------------------------

def build_wings_and_heavy_ordnance(m, airframe):
    """Build massive cranked delta wings, wingtip sensor pods, 2 heavy bombs & 4 missiles."""
    # Staggered drop/launch curves for 2 inboard heavy siege bombs & 4 outboard heavy missiles!
    bomb_r = [(0, 0), (.06, -.65), (.28, -.65), (.80, -.05), (1, 0)]
    bomb_l = [(0, 0), (.22, 0), (.30, -.65), (.52, -.65), (.88, -.05), (1, 0)]
    mid_r = [(0, 0), (.04, 0), (.18, -.78), (.34, -.78), (.84, -.04), (1, 0)]
    mid_l = [(0, 0), (.18, 0), (.34, -.78), (.50, -.78), (.88, -.04), (1, 0)]
    out_r = [(0, 0), (.32, 0), (.48, -.78), (.64, -.78), (.92, -.04), (1, 0)]
    out_l = [(0, 0), (.46, 0), (.62, -.78), (.78, -.78), (.96, -.04), (1, 0)]

    for s, label, b_keys, m_keys, o_keys in (
        (-1, 'R', bomb_r, mid_r, out_r),
        (1,  'L', bomb_l, mid_l, out_l),
    ):
        # 1. Massive Broad Swept Delta Main Wing (x = ±1.48 out to ±3.98 -> ~8.25m total span!)
        airfoil_wing(
            airframe, (s * 1.44, -.04, 1.78), (s * 3.96, .88, 1.70),
            root_chord=2.36, tip_chord=.82, thickness=.19,
            side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)
        # Signature Royal-Blue Swept Leading-Edge Armor + Bright Cyan Root Nav Light (Iso View!)
        slab(airframe, TEAM, (s * 2.74, -.28, 1.76), (2.68, .26, .13),
             rot=(0, s * 1.5, s * 22), chamfer=.035, level=1)
        slab(airframe, LAMP, (s * 1.94, -.64, 1.78), (.56, .12, .09),
             rot=(0, s * 1.5, s * 22), level=1)
        # Cranked Royal-Blue Trailing-Edge Armor Trim + Dark Wing-Top Cooling Grilles (Iso View!)
        slab(airframe, TEAM, (s * 2.72, 1.18, 1.72), (2.42, .22, .09),
             rot=(0, s * 1.5, s * 8), chamfer=.025, level=1)
        airframe.box(DARK, (s * 2.04, .34, 1.88), (.58, .44, .05), .02, level=1)
        for k in range(4):
            airframe.box(STEEL, (s * 2.04, .20 + k * .095, 1.91), (.44, .04, .02), level=0)

        # Squared-Off Armored Ceramic-White Wingtip Pod & Forward Sensor Pitot Spike (Iso & Front!)
        airframe.box(BONE, (s * 4.02, .90, 1.72), (.26, .96, .16), .035)
        airframe.box(TEAM, (s * 4.02, .90, 1.78), (.16, .62, .05), .015, level=1)
        airframe.rod(STEEL, (s * 4.06, .46, 1.72), (s * 4.06, -.10, 1.72), .028, 6, .012, level=1)

        # 2. BANK 3 (INBOARD PYLON, x = ±1.76): Huge Heavy Siege Bomb / Plasma Torpedo Pod!
        # Matches the fat cylindrical white-and-blue heavy pod in Detail Breakdown middle right!
        bx, by, bz = s * 1.76, -.12, 1.34
        airframe.box(DARK, (bx, by + .10, 1.60), (.16, 1.04, .32), .03, level=1)
        bomb = m.part('InnerBomb' + label, airframe, (bx, by, bz))
        bomb.rod(BONE, (bx, by + .88, bz), (bx, by - .68, bz), .22, 14, .22)
        bomb.rod(TEAM, (bx, by - .20, bz), (bx, by - .40, bz), .232, 14, .232, level=1)
        bomb.rod(TEAM, (bx, by - .68, bz), (bx, by - 1.08, bz), .215, 14, .085)
        bomb.rod(SILVER, (bx, by - 1.06, bz), (bx, by - 1.20, bz), .088, 12, .035)
        # Rear exhaust/sensor shroud & stabilizing tail fins
        bomb.rod(DARK, (bx, by + .88, bz), (bx, by + 1.04, bz), .19, 12, .15, level=1)
        bomb.rod(LAMP, (bx, by + .98, bz), (bx, by + 1.06, bz), .12, 10, .10, level=0)
        bomb.box(DARK, (bx, by + .72, bz), (.52, .34, .032), level=1)
        bomb.box(DARK, (bx, by + .72, bz), (.032, .34, .52), level=1)

        m.part('HeavyBombMuzzle' + label, airframe, (bx, by - 1.26, bz))
        for clip in ('fire_ground', 'fire_bombs'):
            bomb.motion(clip, 'y', b_keys)

        # 3. BANK 4A (MID PYLON, x = ±2.44): Heavy Guided Strike Missile (Detail Breakdown!)
        mx1, my1, mz1 = s * 2.44, .18, 1.38
        airframe.box(DARK, (mx1, my1 + .06, 1.60), (.11, .92, .28), .02, level=1)
        m_mid = m.part('MidMissile' + label, airframe, (mx1, my1, mz1))
        m_mid.rod(BONE, (mx1, my1 + .84, mz1), (mx1, my1 - .74, mz1), .105, 12, .105)
        m_mid.rod(TEAM, (mx1, my1 - .24, mz1), (mx1, my1 - .42, mz1), .112, 12, .112, level=1)
        m_mid.rod(SILVER, (mx1, my1 - .74, mz1), (mx1, my1 - 1.16, mz1), .102, 12, .022)
        m_mid.rod(LAMP, (mx1, my1 - .70, mz1), (mx1, my1 - .76, mz1), .108, 12, .105, level=0)
        m_mid.rod(DARK, (mx1, my1 + .84, mz1), (mx1, my1 + .98, mz1), .088, 10, .068, level=1)
        for f_y, f_span, f_ch in ((my1 + .66, .42, .34), (my1 - .10, .30, .20)):
            slab(m_mid, DARK, (mx1, f_y, mz1), (f_span, f_ch, .028), rot=(0, 45, 0), level=1)
            slab(m_mid, DARK, (mx1, f_y, mz1), (f_span, f_ch, .028), rot=(0, -45, 0), level=1)

        m.part('MidMissileMuzzle' + label, airframe, (mx1, my1 - 1.24, mz1))
        for clip in ('fire_ground', 'fire_air', 'fire_bombs'):
            m_mid.motion(clip, 'y', m_keys)

        # 4. BANK 4B (OUTER PYLON, x = ±2.98): Heavy Guided Multi-Role Missile
        mx2, my2, mz2 = s * 2.98, .38, 1.42
        airframe.box(DARK, (mx2, my2 + .06, 1.60), (.095, .82, .25), .02, level=1)
        m_out = m.part('OuterMissile' + label, airframe, (mx2, my2, mz2))
        m_out.rod(BONE, (mx2, my2 + .78, mz2), (mx2, my2 - .68, mz2), .088, 12, .088)
        m_out.rod(TEAM, (mx2, my2 - .22, mz2), (mx2, my2 - .36, mz2), .094, 12, .094, level=1)
        m_out.rod(SILVER, (mx2, my2 - .68, mz2), (mx2, my2 - 1.04, mz2), .086, 10, .018)
        m_out.rod(DARK, (mx2, my2 + .78, mz2), (mx2, my2 + .90, mz2), .074, 8, .056, level=1)
        for f_y, f_span, f_ch in ((my2 + .62, .38, .30), (my2 - .10, .26, .18)):
            slab(m_out, STEEL, (mx2, f_y, mz2), (f_span, f_ch, .024), rot=(0, 45, 0), level=1)
            slab(m_out, STEEL, (mx2, f_y, mz2), (f_span, f_ch, .024), rot=(0, -45, 0), level=1)

        m.part('OuterMissileMuzzle' + label, airframe, (mx2, my2 - 1.12, mz2))
        for clip in ('fire_ground', 'fire_air', 'fire_bombs'):
            m_out.motion(clip, 'y', o_keys)

    m.part('AirMuzzle', airframe, (0.0, -1.24, 1.40))


# ---------------------------------------------------------------------------
# 5. Main Apex Heavy Strike Fighter Assembly (~0.8x Titan Scale!)
# ---------------------------------------------------------------------------

def build_heavy_fighter(lod):
    m = Model('HeavyFighter', 9, lod)

    # Massive Hovering Flying-Fortress Pivot (z = 1.85m -> drops -0.92m on landing deploy!)
    airframe = m.part('Airframe', m.root, (0.0, 0.0, 1.85))

    # 1. Broad Heavily Armored Main Fuselage (~6.75m length, wide twin-boom structure!)
    airframe.shell(BONE, [
        (-2.96, 0.0, 1.72, .56, .42),
        (-2.12, 0.0, 1.82, 1.18, .74),
        (-.88,  0.0, 1.92, 1.66, .92),
        (.88,   0.0, 1.94, 1.74, .92),
        (2.14,  0.0, 1.92, 1.56, .84),
        (2.74,  0.0, 1.90, 1.18, .66),
    ], cut=.18)
    # Blunt Royal-Blue Armored Nose Ram Cap + Twin Cyan Chin/Cheek Headlights (Iso & Front Views!)
    slab(airframe, TEAM, (0.0, -2.90, 1.74), (.62, .44, .42), rot=(16, 0, 0), chamfer=.10)
    airframe.box(DARK, (0.0, -3.02, 1.62), (.42, .16, .20), .04, level=1)
    for s in (-1, 1):
        airframe.box(LAMP, (s * .44, -2.62, 1.74), (.18, .12, .10), level=1)
        airframe.box(LAMP, (s * .60, -2.14, 1.92), (.14, .18, .08), level=0)

    # Thick Armored Ventral Belly Keel & Central Dorsal Armored Spine (Iso & Back Views!)
    airframe.box(DARK, (0.0, -.14, 1.46), (1.16, 4.18, .22), .08)
    slab(airframe, BONE, (0.0, .64, 2.38), (.92, 3.06, .34), chamfer=.10, taper=(.88, .94))
    slab(airframe, TEAM, (0.0, .68, 2.52), (.78, 1.18, .12), chamfer=.04, level=1)
    # Recessed glowing cyan side reactor vents flanking central spine (Iso View!)
    for s in (-1, 1):
        airframe.box(LAMP, (s * .46, .58, 2.38), (.05, .64, .12), level=1)
    # Twin comms whip antennas & glowing cyan roof sensor pod behind cockpit!
    airframe.box(DARK, (0.0, -.92, 2.48), (.36, .32, .14), .03, level=1)
    airframe.box(LAMP, (0.0, -1.08, 2.48), (.22, .05, .08), level=0)
    for s, idx in ((-1, '0'), (1, '1')):
        build_antenna(m, airframe, (s * .28, -.78, 2.46), height=.58, label=idx,
                      beacon=False, sway_deg=3.5)

    # 2. Multi-Pane Armored Heavy Bomber/Gunship Cockpit Bridge (Iso, Front & Side Views!)
    slab(airframe, INK, (0.0, -1.96, 2.22), (.88, 1.38, .54), rot=(26, 0, 0),
         chamfer=.14, taper=(.76, .88))
    slab(airframe, ACCENT, (0.0, -1.96, 2.26), (.78, 1.24, .42), rot=(26, 0, 0),
         chamfer=.11, taper=(.78, .88), level=1)
    # Heavy Ceramic-White Armored Window Roll-Cage Framing Ribs (distinctive 6-pane armored bridge!)
    slab(airframe, BONE, (0.0, -2.26, 2.12), (.92, .11, .48), rot=(26, 0, 0), level=1)
    slab(airframe, BONE, (0.0, -1.72, 2.38), (.90, .12, .44), rot=(26, 0, 0), level=1)
    slab(airframe, BONE, (0.0, -1.96, 2.36), (.11, 1.26, .20), rot=(26, 0, 0), level=0)

    # 3. Twin Massive Flank Air Intakes & Twin Raised Boxy Dorsal Engine Nacelles!
    for s in (-1, 1):
        # Huge Slatted Armored Side Air Intakes flanking the cockpit (Front & Iso Views!)
        ix = s * 1.12
        slab(airframe, BONE, (ix, -.38, 1.84), (.74, 2.38, .66), rot=(0, 0, s * 5), chamfer=.10)
        slab(airframe, TEAM, (ix + s * .03, -1.46, 1.84), (.78, .38, .70), rot=(0, 0, s * 5), chamfer=.08)
        airframe.box(DARK, (ix, -1.58, 1.84), (.62, .22, .54), .06)
        airframe.box(INK, (ix, -1.66, 1.84), (.48, .08, .40), .03)
        for k in range(5):
            airframe.box(STEEL, (ix - .16 + k * .08, -1.68, 1.84), (.028, .04, .34), level=0)
        # Lower armored ammo/vent bay under intake (Front View!)
        airframe.box(DARK, (s * .96, -1.16, 1.46), (.52, .68, .28), .05, level=1)
        airframe.box(STEEL, (s * .96, -1.48, 1.46), (.34, .08, .18), .02, level=0)
        # Long glowing cyan fuselage flank accent strip above wing root (Iso View!)
        airframe.box(LAMP, (s * 1.48, .16, 2.02), (.05, 1.24, .09), level=1)

        # Massive Raised Dorsal Engine Nacelle Housing (x = ±1.08, y = -0.78 to +2.46)
        airframe.box(BONE, (s * 1.08, .62, 2.18), (.82, 2.94, .48), .10)
        # Royal-Blue Rear Engine Cowl & Prominent Glowing Cyan Slatted Top Intake (Detail Breakdown!)
        airframe.box(TEAM, (s * 1.08, 1.42, 2.32), (.86, 1.44, .44), .08)
        slab(airframe, DARK, (s * 1.08, .76, 2.36), (.66, .48, .34), rot=(24, 0, 0), chamfer=.05)
        for k in range(4):
            airframe.box(LAMP, (s * 1.08, .58 + k * .065, 2.26 + k * .055), (.50, .035, .042), level=1)
        # Forward shoulder turret deck vent louver (right ahead of each dorsal turret!)
        airframe.box(DARK, (s * 1.12, -1.04, 2.26), (.48, .32, .18), .03, level=1)

    # 4. Twin Tall Outward-Canted V-Tail Fins & Swept Horizontal Tailplanes (Front/Side/Back!)
    for s in (-1, 1):
        # Tall canted twin vertical rudders rising to z = 3.68m!
        v_root = Vector((s * 1.38, 1.48, 2.06))
        v_tip = Vector((s * 1.88, 2.52, 3.68))
        e1, e2, e3 = ortho_basis(v_tip - v_root, Vector((0, -1, 0)))
        v_len = (v_tip - v_root).length
        oriented_prism(airframe, BONE, (v_root + v_tip) * .5, e1, e2, e3,
                       [(-v_len * .50, .12, 1.44), (v_len * .18, .09, .96), (v_len * .50, .055, .52)],
                       chamfer_ratio=.14)
        oriented_prism(airframe, TEAM, (v_root + v_tip) * .5 + e2 * .42, e1, e2, e3,
                       [(-v_len * .46, .13, .26), (v_len * .46, .062, .15)],
                       chamfer_ratio=.10, level=1)
        oriented_prism(airframe, TEAM, v_tip - e3 * .09, e1, e2, e3,
                       [(-.10, .072, .56), (.08, .060, .48)], chamfer_ratio=.08, level=1)

        # Swept Horizontal Rear Tailplane Stabilizer (angled slightly upward like Front/Back Views!)
        airfoil_wing(
            airframe, (s * 1.36, 1.86, 1.94), (s * 2.74, 2.54, 2.08),
            root_chord=1.12, tip_chord=.46, thickness=.11,
            side=s, main_mat=BONE, trim_mat=TEAM, glow=False, level=2)

    # 5. Twin Huge Circular Heavy Afterburner Exhaust Nozzles (Back View & Detail Breakdown!)
    for s, label in ((-1, 'R'), (1, 'L')):
        ex = s * 1.04
        airframe.rod(STEEL, (ex, 2.12, 2.06), (ex, 2.54, 2.06), .50, 16, .46)
        airframe.rod(DARK, (ex, 2.38, 2.06), (ex, 2.84, 2.06), .47, 14, .38)
        airframe.rod(INK, (ex, 2.66, 2.06), (ex, 2.86, 2.06), .35, 14, .32)
        airframe.rod(LAMP, (ex, 2.72, 2.06), (ex, 2.88, 2.06), .30, 14, .27)
        m.part('Exhaust' + label, airframe, (ex, 2.94, 2.06))

    # Twin Huge Blazing Cyan Afterburner Exhaust Plumes (tuck cleanly inside engines on deploy!)
    plumes = m.part('AfterburnerPlumes', airframe, (0.0, 2.84, 2.06))
    for s in (-1, 1):
        ex = s * 1.04
        plumes.rod(LAMP, (ex, 2.72, 2.06), (ex, 3.68, 2.06), .25, 12, .05)
        plumes.rod(ACCENT, (ex, 2.68, 2.06), (ex, 4.46, 2.06), .33, 14, .04)
    waves(plumes, 'idle_loop', 'y', .09, cycles=2)
    plumes.motion('move_loop', 'y', [(0, .42), (.25, .64), (.50, .45), (.75, .66), (1, .42)])
    for clip in ('fire_ground', 'fire_air', 'fire_siege', 'fire_turrets', 'fire_bombs'):
        plumes.motion(clip, 'y', [(0, .24), (.5, .42), (1, .24)])
    # Retract plumes cleanly inside the massive 2.84m engine bells when landed on runway!
    fold_anim(plumes, 'y', -1.78)

    # 6. Mount ALL 9 Weapons & Retractable Heavy Tricycle Landing Gear!
    build_chin_siege_cannon(m, airframe)
    build_dorsal_pd_turrets(m, airframe)
    build_wings_and_heavy_ordnance(m, airframe)
    build_heavy_landing_gear(m, airframe)

    # 7. Lumbering Heavy Flying-Dreadnought Flight, Alpha-Strike & Landing Animations!
    # Slowest, heaviest, rock-steady flying fortress motion
    waves(airframe, 'idle_loop', 'z', .065)
    waves(airframe, 'idle_loop', 'ry', 1.2)

    waves(airframe, 'move_loop', 'z', .045, cycles=2)
    airframe.motion('move_loop', 'rx', [(0, 1.8), (.5, 2.6), (1, 1.8)])

    # Heavy recoil pitch kicks when firing massive siege weaponry
    airframe.motion('fire_ground', 'rx', [(0, 0), (.12, 4.5), (.78, 3.5), (1, 0)])
    airframe.motion('fire_air', 'rx', [(0, 0), (.12, -3.5), (.78, -2.5), (1, 0)])
    airframe.motion('fire_siege', 'rx', [(0, 0), (.10, -2.8), (.45, -1.4), (1, 0)])
    airframe.motion('fire_turrets', 'rx', [(0, 0), (.14, 1.2), (.80, 1.0), (1, 0)])
    airframe.motion('fire_bombs', 'rx', [(0, 0), (.14, 3.8), (.80, 2.8), (1, 0)])

    # Heavy Runway Landing ('deploy' / 'fold'): drops -0.92m cleanly onto extended 3-wheel gear!
    fold_anim(airframe, 'z', -.92)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='heavy_fighter',
        build_fn=build_heavy_fighter,
        theme=HEAVY_FIGHTER_THEME,
        accent_cfg=APEX_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.2,
        cam_views=[('hero', (.64, -1, .48)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )