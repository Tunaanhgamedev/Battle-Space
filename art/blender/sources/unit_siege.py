"""Standalone factory unit: Heavy Treaded Siege Tank (Unit 06 - Armored Siege Vehicle).
Strictly aligned to 'Heavy Treaded Siege Tank ... 3d.png' & isometric hero art.
Supports BOTH close-range combat (hydraulic V-dozer ram + dual hull sponson twin autocannons)
and long-range siege bombardment (360-deg turret heavy siege cannon + 4-tube rocket pod + anchor deploy).
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres.
"""
from pathlib import Path
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *

REF_IMAGE = 'Heavy Treaded Siege Tank Xe Tăng Công Thành Hạng Nặng Armored Siege Vehicle — tăng bánh xích có lưỡi ủi trước 3d.png'

# Extra clip for close-range Dozer Ram & point-blank sponson burst
EXTRA_CLIPS = {
    'ram_attack': (236, 18),
}


# ---------------------------------------------------------------------------
# Heavy Trapezoidal Siege Tracks (Sloped Idler & Drive Sprocket)
# ---------------------------------------------------------------------------

def build_siege_tread(chassis, side):
    """Build heavy wide trapezoidal tank tracks on left (-1) or right (+1)."""
    s = side
    cx = s * .94
    tw = .46  # Extra-wide armored siege track belt

    # 1. Lower flat ground run & upper return run
    chassis.box(DARK, (cx, 0.0, .028), (tw, 1.88, .056), .012)
    chassis.box(DARK, (cx, 0.0, .685), (tw, 2.70, .062), .012)
    chassis.box(STEEL, (cx - s * .17, 0.0, .38), (.10, 2.56, .38), .04, level=1)

    # 2. Front (-Y) & Rear (+Y) sloped track climbs
    e_x = Vector((1.0, 0.0, 0.0))
    for dir_y in (-1, 1):
        p_bot = Vector((cx, dir_y * .92, .035))
        p_end = Vector((cx, dir_y * 1.50, .385))
        p_top = Vector((cx, dir_y * 1.34, .685))

        for a, b, thick in ((p_bot, p_end, .058), (p_end, p_top, .060)):
            seg = b - a
            seg_len = seg.length
            e3 = seg.normalized()
            e2 = e3.cross(e_x).normalized()
            oriented_prism(chassis, DARK, (a + b) * .5, e_x, e2, e3,
                           [(-seg_len * .52, tw, thick), (seg_len * .52, tw, thick)],
                           chamfer_ratio=.08)

        if chassis.lod == 0:
            for k in range(5):
                q = p_bot.lerp(p_end, (k + .5) / 5)
                chassis.box(INK, (cx, q.y + dir_y * .022, q.z - .022), (tw + .012, .055, .026), level=0)
            for k in range(3):
                q = p_end.lerp(p_top, (k + .5) / 3)
                chassis.box(INK, (cx, q.y + dir_y * .026, q.z + .010), (tw + .012, .055, .026), level=0)

    if chassis.lod == 0:
        for k in range(12):
            chassis.box(INK, (cx, -1.26 + k * .228, .718), (tw + .010, .064, .020), level=0)


# ---------------------------------------------------------------------------
# Front Hydraulic V-Shaped Siege Dozer Blade (Detail Breakdown middle right)
# ---------------------------------------------------------------------------

def build_dozer_blade(m, chassis):
    """Heavy concave V-shaped front armored dozer blade with 4 hydraulic push arms & 6 teeth.
    - Move: lifts -10 deg for clean terrain clearance.
    - Deploy (Siege Anchor): slams +14 deg right onto ground (z ~ 0.004m) to brace siege cannon!
    - Ram Attack (Close-range): scoops & smashes forward against close enemies/barricades.
    """
    pivot = (0.0, -1.52, .44)
    blade = m.part('DozerBlade', chassis, pivot)

    # 1. Twin Upper Hydraulic Cylinders & Twin Lower Push Struts (Detail Breakdown!)
    for s in (-1, 1):
        # Lower main push-beam arm connecting lower glacis to blade spine
        blade.rod(DARK, (s * .54, -1.44, .34), (s * .60, -1.86, .28), .082, 8, .072)
        blade.rod(STEEL, (s * .54, -1.46, .34), (s * .54, -1.54, .34), .105, 8, .105, level=1)
        # Upper angled hydraulic ram cylinder (dark outer barrel + silver chrome piston rod)
        blade.rod(DARK, (s * .48, -1.46, .66), (s * .54, -1.70, .58), .068, 8, .064, level=1)
        blade.rod(SILVER, (s * .54, -1.68, .59), (s * .58, -1.88, .52), .044, 8, .042, level=1)
        # Rear brace collar against blade back
        blade.box(DARK, (s * .58, -1.84, .42), (.16, .14, .44), .025, level=1)

    # 2. Central V-Prow Armored Spine & Twin Angled Concave Dozer Wings (span = 2.36m!)
    blade.box(STEEL, (0.0, -1.96, .40), (.18, .18, .58), .04)
    blade.box(SILVER, (0.0, -2.01, .16), (.20, .24, .18), .03, level=1)

    for s in (-1, 1):
        # Mid main curved vertical steel moldboard plate (angled 10 deg into V-prow)
        slab(blade, STEEL, (s * .58, -1.90, .42), (1.20, .14, .46),
             rot=(-6, 0, s * 10), chamfer=.03)
        # Lower forward-biting cutting lip (leans forward at bottom; z_min = 0.095m at rest!)
        slab(blade, SILVER, (s * .58, -1.96, .17), (1.22, .16, .18),
             rot=(-30, 0, s * 10), chamfer=.025)
        # Upper protective spill-guard bevel lip
        slab(blade, SILVER, (s * .58, -1.89, .68), (1.20, .14, .14),
             rot=(22, 0, s * 10), chamfer=.025)
        # Heavy triangular armored side cheek plates capping left & right blade ends
        slab(blade, DARK, (s * 1.15, -1.82, .38), (.11, .34, .60),
             rot=(-6, 0, s * 10), chamfer=.025, level=1)
        slab(blade, SILVER, (s * 1.18, -1.84, .38), (.07, .28, .54),
             rot=(-6, 0, s * 10), chamfer=.02, level=1)

        # 3 heavy forged vertical reinforcement ribs & bottom digging teeth per side (6 total!)
        for k in range(3):
            tx = s * (.24 + k * .34)
            ty = -2.02 + abs(tx) * .175
            # Front lower digging tooth prow
            slab(blade, DARK, (tx, ty - .06, .14), (.11, .14, .16),
                 rot=(-28, 0, s * 10), chamfer=.018, level=1)
            slab(blade, SILVER, (tx, ty - .08, .12), (.075, .10, .11),
                 rot=(-28, 0, s * 10), chamfer=.012, level=0)
            # Rear backing structural vertical rib
            slab(blade, DARK, (tx, ty + .11, .40), (.07, .12, .48),
                 rot=(-6, 0, s * 10), level=0)

    # Close-range ram hit/VFX impact reference node right at front V-prow
    m.part('RamPoint', blade, (0.0, -2.14, .28))

    # --- Dozer Blade Animations (right-hand rule around +X: -rx lifts UP, +rx slams DOWN!) ---
    blade.motion('move_loop', 'rx', [(0, -10), (.5, -12), (1, -10)])
    # Siege Anchor Deploy: blade drives downward +14 deg right onto ground (z ~ 0.004m)
    blade.motion('deploy', 'rx', [(0, 0), (.20, 4), (.48, 14), (1, 14)])
    blade.motion('fold', 'rx', [(0, 14), (.38, 14), (.76, 1), (1, 0)])
    # Close-range Ram Attack: scoop up slightly -> smash forward-down -> recover
    blade.motion('ram_attack', 'rx', [(0, 0), (.22, -14), (.46, 8), (.76, 3), (1, 0)])
    return blade


# ---------------------------------------------------------------------------
# Dual Hull-Mounted Close-Range Sponson Twin Autocannons (Side & Hero Views)
# ---------------------------------------------------------------------------

def build_hull_sponson(m, chassis, side, label, delay):
    """Heavy side-mounted twin-barrel point-defense autocannon for close-range combat."""
    s = side
    px, py, pz = s * 1.28, .20, .74
    # Armored white & royal-blue sponson turret box bolted to mid track fender
    chassis.box(DARK, (px - s * .08, py, pz), (.22, .54, .32), .04)
    chassis.box(BONE, (px + s * .02, py + .04, pz + .02), (.32, .56, .34), .055)
    chassis.box(TEAM, (px + s * .03, py + .06, pz + .02), (.34, .28, .36), .04, level=1)
    chassis.box(DARK, (px + s * .02, py - .24, pz), (.26, .12, .26), .03, level=1)

    # Recoiling Twin Forward Close-Defense Barrels (slides straight along local +Y)
    slide = m.part('SponsonSlide' + label, chassis, (px, py, pz))
    for dz in (-.052, .052):
        bz = pz + dz
        slide.rod(INK, (px, py - .22, bz), (px, py - .86, bz), .038, 8, .030)
        slide.rod(STEEL, (px, py - .30, bz), (px, py - .56, bz), .052, 8, .046, level=1)
        slide.rod(LAMP, (px, py - .85, bz), (px, py - .88, bz), .024, 6, level=0)

    m.part('CloseMuzzle' + label, slide, (px, py - .94, pz))

    # Rapid close-range alternating burst recoil in BOTH ram_attack and fire_ground
    if delay > 0:
        burst = [(0, 0), (delay, 0), (delay + .10, .10), (delay + .24, .02),
                 (delay + .42, 0), (delay + .52, .10), (delay + .70, 0), (1, 0)]
    else:
        burst = [(0, 0), (.10, .10), (.24, .02), (.42, 0), (.52, .10), (.72, 0), (1, 0)]
    slide.motion('ram_attack', 'y', burst)
    slide.motion('fire_ground', 'y', burst)
    return slide


# ---------------------------------------------------------------------------
# Heavy Siege Tank Hull, Skirts, Tracks, Dozer Blade & Rear Anchor Spades
# ---------------------------------------------------------------------------

def build_siege_hull(m):
    """Build heavily armored siege tank hull with front dozer blade, sponsons & 14 wheels."""
    chassis = m.part('Chassis', m.root, (0.0, 0.0, .56))

    # 1. Central Heavy Armored Hull Tub
    chassis.box(DARK, (0.0, .02, .56), (1.38, 2.78, .44), .08)
    chassis.box(BONE, (0.0, .04, .92), (1.42, 2.70, .34), .10, bevel=.03)
    chassis.box(TEAM, (0.0, .04, 1.07), (1.32, 2.42, .08), .08, level=1)

    # Sloped Front Armored Glacis & Twin Heavy Inspection Hatches (Front & Hero Views)
    slab(chassis, BONE, (0.0, -1.10, .92), (1.30, .78, .26), rot=(20, 0, 0),
         chamfer=.07, taper=(.92, .96))
    slab(chassis, TEAM, (0.0, -1.36, .74), (1.34, .34, .18), rot=(32, 0, 0), chamfer=.04)
    chassis.box(DARK, (0.0, -1.44, .52), (1.28, .22, .32), .05)
    for s in (-1, 1):
        # Twin recessed front armored hatch plates on glacis (matches Hero & Front Views!)
        slab(chassis, DARK, (s * .42, -1.06, 1.02), (.22, .26, .08), rot=(20, 0, 0), chamfer=.02, level=1)
        slab(chassis, SILVER, (s * .42, -1.06, 1.055), (.16, .18, .035), rot=(20, 0, 0), chamfer=.01, level=0)

    # Rear Engine Bulkhead, Twin Slatted Radiator Grilles & Tow Hooks (Back View)
    chassis.box(DARK, (0.0, 1.40, .72), (1.28, .22, .62), .06)
    chassis.box(BONE, (0.0, 1.38, .94), (1.38, .24, .24), .05, level=1)
    for s in (-1, 1):
        chassis.box(INK, (s * .34, 1.515, .78), (.42, .06, .34), .02, level=1)
        for j in range(4):
            chassis.box(STEEL, (s * .34, 1.545, .67 + j * .072), (.34, .03, .035), level=0)
        # Upper rear engine deck twin raised dark louvers
        chassis.box(DARK, (s * .44, 1.06, 1.11), (.44, .56, .10), .03, level=1)
        for j in range(4):
            chassis.box(STEEL, (s * .44, .86 + j * .13, 1.165), (.34, .045, .022), level=0)

    # 2. Bulky Armored Track Fenders, Side Skirts & 14 Rolling Wheels
    for s, slabel in ((-1, 'L'), (1, 'R')):
        fx = s * .98
        # Front heavy sloped fender with royal-blue armored hood + dual cyan headlights (Hero & Front Views)
        slab(chassis, BONE, (fx, -1.14, .88), (.56, .86, .30), rot=(16, 0, 0),
             chamfer=.07, taper=(.90, .94))
        slab(chassis, TEAM, (fx, -1.18, 1.01), (.44, .36, .09), rot=(16, 0, 0), chamfer=.03, level=1)
        chassis.box(DARK, (fx, -1.42, .89), (.38, .12, .14), .02, level=1)
        for dx in (-.09, .09):
            chassis.box(LAMP, (fx + dx, -1.485, .89), (.11, .035, .075), level=0)

        # Front & Rear armored ceramic side skirt panels with angled cyan chevron accents
        chassis.box(BONE, (fx + s * .03, -.66, .72), (.50, .82, .42), .06)
        chassis.box(TEAM, (fx + s * .03, -.14, .84), (.54, .34, .48), .05, level=1)
        for k in range(3):
            chassis.box(DARK, (fx + s * .285, -.52 - k * .08, .66), (.025, .028, .16), level=0)

        # Rear fender hood with top engine grille + dual amber-red taillights (Back View)
        slab(chassis, BONE, (fx, 1.12, .92), (.56, .86, .32), rot=(-10, 0, 0), chamfer=.07)
        chassis.box(DARK, (fx, 1.02, 1.09), (.38, .44, .06), .02, level=1)
        for j in range(4):
            chassis.box(STEEL, (fx, .86 + j * .105, 1.125), (.30, .038, .018), level=0)
        chassis.box(TEAM, (fx, 1.34, 1.02), (.50, .28, .08), .03, level=1)
        chassis.box(DARK, (fx, 1.54, .86), (.42, .10, .18), .03, level=1)
        for dx in (-.09, .09):
            chassis.box(ACCENT, (fx + dx, 1.595, .86), (.12, .035, .085), level=0)

        # Heavy Trapezoidal Track & 7 Spinning Wheels per Side
        build_siege_tread(chassis, s)
        for idx in range(5):
            yw = -.90 + idx * .45
            build_wheel(m, chassis, (s * .94, yw, .26), s, slabel + str(idx),
                        radius=.215, width=.40, tracked=True)
        build_wheel(m, chassis, (s * .94, -1.32, .46), s, slabel + '5',
                    radius=.195, width=.40, tracked=True)
        build_wheel(m, chassis, (s * .94, 1.32, .46), s, slabel + '6',
                    radius=.195, width=.40, tracked=True)

        # Rear Hydraulic Siege Anchor Spade (folded up in travel, drives down to brace on deploy!)
        spade_pos = (s * .42, 1.48, .40)
        spade = m.part('Spade' + slabel, chassis, spade_pos)
        spade.box(DARK, (s * .42, 1.53, .56), (.22, .12, .34), .03, level=1)
        spade.box(STEEL, (s * .42, 1.55, .72), (.26, .10, .12), .02, level=1)
        spade.motion('deploy', 'rx', [(0, 0), (.24, -110), (.48, -134), (1, -134)])
        spade.motion('fold', 'rx', [(0, -134), (.38, -134), (.78, -6), (1, 0)])

    # 3. Front Hydraulic V-Shaped Dozer Blade & Dual Hull Close-Range Sponsons
    build_dozer_blade(m, chassis)
    build_hull_sponson(m, chassis, -1, 'L', delay=0.0)
    build_hull_sponson(m, chassis, 1, 'R', delay=.22)

    # 4. Heavy Siege Hull Motion (strictly 1 translation + 1 rotation axis per clip)
    add_ground_motion(chassis, idle_amp=.008, move_amp=.018, deploy_drop=-.06)
    chassis.motion('fire_ground', 'rx', [(0, 0), (.11, -3.0), (.36, -1.2), (.76, .3), (1, 0)])
    # Close-range Dozer Ram forward surge & impact recoil!
    chassis.motion('ram_attack', 'y', [(0, 0), (.18, .05), (.44, -.16), (.76, -.05), (1, 0)])
    chassis.motion('ram_attack', 'rx', [(0, 0), (.20, -2.0), (.46, 3.2), (.80, 0), (1, 0)])
    return chassis


# ---------------------------------------------------------------------------
# Independent 360-Degree Heavy Siege Turret (GroundYaw -> GroundPitch)
# ---------------------------------------------------------------------------

def build_siege_turret(m, chassis):
    """Build 360-degree rotating heavy siege turret with plasma-mortar cannon, coax gun & rocket pod.
    Zero GroundYaw / GroundPitch keyframes so Godot 4 aims freely 360 degrees in both travel & siege!
    """
    turret_pivot = (0.0, .06, 1.42)
    yaw, pitch = m.gun(chassis, 'Ground', turret_pivot)

    # 1. Heavy Bearing Ring & Thick Faceted Siege Turret Armor (on GroundYaw)
    yaw.rod(DARK, (0.0, .06, 1.10), (0.0, .06, 1.22), .66, 16, .62)
    yaw.rod(STEEL, (0.0, .06, 1.17), (0.0, .06, 1.23), .60, 16, .60, level=1)

    slab(yaw, DARK, (0.0, .08, 1.34), (1.24, 1.58, .26), chamfer=.28)
    slab(yaw, BONE, (0.0, .08, 1.48), (1.32, 1.62, .44), chamfer=.32, taper=(.80, .86))
    # Heavy royal-blue cheek collars & top armored mantlet brow
    slab(yaw, TEAM, (0.0, -.44, 1.34), (1.20, .54, .18), chamfer=.18)
    slab(yaw, TEAM, (0.0, -.26, 1.70), (.78, .74, .10), chamfer=.16)
    slab(yaw, BONE, (0.0, .20, 1.73), (.96, .98, .12), chamfer=.18, level=1)
    # Rear top cooling vent grid (Hero View detail!)
    yaw.box(DARK, (0.0, .54, 1.79), (.52, .38, .05), .02, level=1)
    for j in range(4):
        yaw.box(STEEL, (0.0, .41 + j * .085, 1.82), (.44, .032, .018), level=0)

    # Commander's Raised Circular Cupola Hatch
    yaw.rod(TEAM, (0.0, .14, 1.77), (0.0, .14, 1.84), .27, 14, .24)
    yaw.rod(LAMP, (0.0, .14, 1.83), (0.0, .14, 1.87), .22, 14, .21, level=1)
    yaw.rod(BONE, (0.0, .14, 1.86), (0.0, .14, 1.93), .21, 14, .16)

    for s in (-1, 1):
        # Twin forward-facing turret targeting optics (Front & Detail Views)
        yaw.box(DARK, (s * .36, -.34, 1.80), (.16, .22, .14), .03, level=1)
        yaw.box(BONE, (s * .36, -.32, 1.82), (.18, .18, .11), .03, level=1)
        yaw.box(LAMP, (s * .36, -.455, 1.80), (.095, .03, .085), level=0)
        # Rear bustle twin storage/exhaust racks (Back View)
        yaw.box(DARK, (s * .28, .90, 1.46), (.24, .14, .30), .03, level=1)
        for dx in (-.055, .055):
            yaw.rod(STEEL, (s * .28 + dx, .98, 1.36), (s * .28 + dx, .98, 1.56), .030, 6, .026, level=0)

    # Whipping Radio Antenna on Rear-Left Turret Roof
    ant = build_antenna(m, yaw, (.42, .58, 1.77), height=.66, label='0', beacon=False, sway_deg=7.5)
    ant.motion('fire_ground', 'rx', [(0, 0), (.16, -12), (.52, 5), (1, 0)])

    # 2. Right-Flank 4-Tube (2x2) Siege Rocket Pod (-X side of turret; Front & Detail Views)
    pod_pos = (-.80, -.02, 1.50)
    px, py, pz = pod_pos
    yaw.rod(DARK, (-.58, py, pz), (px + .10, py, pz), .11, 8, .10, level=1)
    pod = m.part('SideMissilePod', yaw, pod_pos)
    pod.box(BONE, (px, py + .04, pz), (.28, .46, .28), .05)
    pod.box(TEAM, (px, py - .17, pz), (.30, .12, .30), .04)
    pod.box(INK, (px, py - .235, pz), (.24, .05, .24), .02)
    for cx_m in (-.06, .06):
        for cz_m in (-.06, .06):
            pod.rod(STEEL, (px + cx_m, py - .22, pz + cz_m), (px + cx_m, py - .26, pz + cz_m),
                    .036, 6, .034, level=1)
            pod.rod(SILVER, (px + cx_m, py - .25, pz + cz_m), (px + cx_m, py - .29, pz + cz_m),
                    .028, 6, .016)
    m.part('AirMuzzle', pod, (px, py - .33, pz))
    pod.motion('fire_air', 'y', [(0, 0), (.10, .15), (.28, .09), (.65, .01), (1, 0)])

    # 3. Left-Flank Twin-Barrel Close-Defense Coaxial Autocannon (+X side of turret)
    coax_pos = (.80, -.02, 1.46)
    cx, cy, cz = coax_pos
    pitch.rod(DARK, (.58, cy, cz), (cx - .10, cy, cz), .11, 8, .10, level=1)
    pitch.box(BONE, (cx, cy + .04, cz), (.24, .44, .24), .05)
    pitch.box(TEAM, (cx, cy - .16, cz), (.26, .12, .26), .04)

    coax = m.part('CoaxSlide', pitch, coax_pos)
    for dz_c in (-.052, .052):
        coax.rod(INK, (cx, cy - .18, cz + dz_c), (cx, cy - .84, cz + dz_c), .036, 8, .028)
        coax.rod(STEEL, (cx, cy - .26, cz + dz_c), (cx, cy - .54, cz + dz_c), .048, 8, .044, level=1)
        coax.rod(LAMP, (cx, cy - .83, cz + dz_c), (cx, cy - .86, cz + dz_c), .022, 6, level=0)
    m.part('CoaxMuzzle', coax, (cx, cy - .90, cz))
    coax_burst = [(0, 0), (.18, 0), (.28, .10), (.42, .03), (.54, .10), (.78, 0), (1, 0)]
    coax.motion('fire_ground', 'y', coax_burst)
    coax.motion('ram_attack', 'y', coax_burst)

    # 4. Heavy Siege Demolition Plasma-Cannon (on GroundPitch -> CannonSlide)
    # Oversized thick armored mantlet & heavy large-caliber barrel blending 3d.png + Hero View!
    pitch.box(DARK, (0.0, -.60, 1.42), (.48, .38, .38), .08)
    pitch.box(TEAM, (0.0, -.66, 1.42), (.52, .24, .42), .07)

    slide = m.part('CannonSlide', pitch, (0.0, -.66, 1.42))
    # Thick octagonal heavy siege barrel core
    slide.rod(DARK, (0.0, -.66, 1.42), (0.0, -2.36, 1.42), .175, 8, .160)
    # Chunky ceramic-white + royal-blue siege collar shroud at breech
    slide.box(BONE, (0.0, -.94, 1.44), (.38, .56, .38), .08)
    slide.box(TEAM, (0.0, -.94, 1.60), (.28, .44, .08), .03, level=1)
    for k in range(4):
        slide.box(LAMP, (0.0, -.78 - k * .09, 1.645), (.16, .042, .022), level=0)

    # Mid-barrel reinforced rail clamps & glowing cyan plasma accelerator strips
    slide.box(STEEL, (0.0, -1.52, 1.42), (.34, .70, .31), .07, level=1)
    slide.box(TEAM, (0.0, -1.52, 1.56), (.22, .68, .065), .02, level=1)
    slide.box(TEAM, (0.0, -1.52, 1.28), (.22, .68, .065), .02, level=1)
    for s in (-1, 1):
        slide.box(DARK, (s * .165, -1.52, 1.42), (.05, .68, .14), .015, level=1)
        slide.box(LAMP, (s * .185, -1.52, 1.42), (.035, .60, .090), level=1)

    # Massive Siege Muzzle Brake with 3 Heavy Vertical Cyan Vents per Side (matches Side View!)
    slide.box(BONE, (0.0, -2.14, 1.42), (.40, .50, .38), .09)
    slide.box(DARK, (0.0, -2.34, 1.42), (.32, .16, .30), .07)
    slide.rod(INK, (0.0, -2.36, 1.42), (0.0, -2.44, 1.42), .135, 8, .125)
    slide.rod(LAMP, (0.0, -2.39, 1.42), (0.0, -2.43, 1.42), .092, 8, .080, level=0)
    for s in (-1, 1):
        for k in range(3):
            slide.box(LAMP, (s * .204, -2.02 - k * .095, 1.42), (.025, .045, .145), level=0)

    m.part('GroundMuzzle', slide, (0.0, -2.50, 1.42))
    # Heavy siege artillery recoil (+0.28m backward along +Y)
    slide.motion('fire_ground', 'y', [(0, 0), (.09, .28), (.24, .23), (.60, .06), (1, 0)])

    return yaw, pitch


def build_siege_tank(lod):
    m = Model('SiegeTank', 6, lod)
    chassis = build_siege_hull(m)
    build_siege_turret(m, chassis)
    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='siege',
        build_fn=build_siege_tank,
        theme=VEHICLE_THEME,
        accent_cfg=SIGNAL_ACCENT,
        ref_image=REF_IMAGE,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )