"""Standalone Historical Titan: 05. Napoleon — Imperial Artillery Titan.
Strictly aligned to '05. NAPOLEON (IMPERIAL ARTILLERY TITAN)' hero & 3-view turnaround sheet.
Key Rigging & Skill Architecture:
  - Iconic French Imperial Bicorne Hat Helmet with gold brim trim & Golden Imperial Eagle crest,
    double-breasted armored officer cuirass, golden fringed epaulets, and 5-panel sweeping
    white/cobalt/gold officer tailcoat ('CoatL', 'CoatR', 'CoatBack', 'CoatFrontL/R').
  - Twin Shoulder-Mounted Siege Artillery Cannons ('CannonPitchL/R' -> 'CannonSlideL/R' ->
    'CannonMuzzleL/R') with glowing cyan plasma coils & axial bore recoil:
      * 'fire_ground' / 'fire_air': crisp alternating cannon fire.
      * 'skill_1' (Imperial Volley): right-hand saber command point + simultaneous heavy twin salvo!
      * 'skill_2' (Artillery Barrage Mode, 10s self-root): wide braced siege stance, left arm
        raises Wrist Holographic Targeting Grid ('HoloGrid'), cannons elevate & rapid-fire!
  - Right Hand ('ArmR' -> 'SaberPivot'): Sculpted 5-finger armored fist gripping an Officer's
    Energy Sabre inside a curved D-guard; points forward-up at rest and aims straight forward
    (-Y) when issuing volley commands (never inverted!).
  - Left Forearm ('ArmL' -> 'HoloGrid'): Collinear wrist holo-projector emitting a crisp cyan
    artillery targeting grid & crosshair that extends outward in 'skill_2'.
  - Full Titan <-> Commander Transformation: synchronized deep crouch 'fold' & rising 'deploy'.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.68m bicorne apex, ~5.35m cannon muzzles).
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

# Imperial Artillery Titan palette: ceramic white, French imperial blue, gunmetal & cyan plasma
NAPOLEON_THEME = {
    'ink': (.012, .016, .028),
    'dark': (.050, .066, .100),
    'steel': (.20, .26, .34),
    'silver': (.54, .60, .68),
    'bone': (.88, .91, .95),
    'team': (.07, .30, .78),
    'lamp': (.16, .95, 1.0),
}
# 4th material slot: brushed French Imperial Gold for bicorne trim, eagle, epaulets & coat borders
NAPOLEON_GOLD = {
    'name': 'BS_NapoleonGold',
    'color': (.86, .69, .32),
    'metal': .84,
    'rough': .24,
    'alpha': 1.0,
    'emission': .08,
}
REF_IMAGE = 'Gemini_Generated_Image_7dc832b5c5054bac.png'

# Dedicated Titan skill clips matching napoleon_imperial_volley & napoleon_artillery_barrage_mode
EXTRA_CLIPS = {
    'skill_1': (236, 36),
    'skill_2': (280, 48),
}


# ---------------------------------------------------------------------------
# Reusable Imperial Siege Cannon & Right-Handed Arm Basis (Shared with HQ)
# ---------------------------------------------------------------------------

def build_imperial_artillery_cannon(m, parent, name, px, py, pz, side_s=1, sc=1.0, elev_deg=24.0):
    """Build a heavy shoulder-mounted Imperial Siege Artillery Cannon with axial recoiling slide.
    Right-handed local frame:
      - e_side (e1) = (+1, 0, 0)
      - e_up   (e2) = (0, sin(el), cos(el))
      - e_fwd  (e3) = (0, -cos(el), sin(el))  [barrel bore direction!]
    Positive +rx pitches barrel DOWN toward ground; negative -rx elevates barrel UP skyward!
    """
    pitch = m.part(f'{name}Pitch', parent, (px, py, pz))
    el_rad = elev_deg * pi / 180.0
    ce, se = cos(el_rad), sin(el_rad)
    e_side = Vector((1.0, 0.0, 0.0))
    e_up = Vector((0.0, se, ce)).normalized()
    e_fwd = Vector((0.0, -ce, se)).normalized()
    p0 = Vector((px, py, pz))

    # 1. Heavy Armored Trunnion Mount & Slotted Rear Breech Receiver Housing (stays fixed on pitch)
    pitch.rod(DARK, (px - .24 * sc, py, pz), (px + .24 * sc, py, pz), .18 * sc, 12, .18 * sc)
    pitch.rod(SILVER, (px - .26 * sc, py, pz), (px + .26 * sc, py, pz), .10 * sc, 10, .10 * sc, level=1)

    p_breech = p0 - e_fwd * (.22 * sc) + e_up * (.16 * sc)
    oriented_prism(pitch, STEEL, p_breech, e_side, e_up, e_fwd,
                   [(-.68 * sc, .44 * sc, .48 * sc), (.56 * sc, .42 * sc, .44 * sc)],
                   chamfer_ratio=.16)
    oriented_prism(pitch, DARK, p_breech - e_fwd * (.44 * sc) - e_up * (.04 * sc), e_side, e_up, e_fwd,
                   [(-.26 * sc, .48 * sc, .38 * sc), (.22 * sc, .46 * sc, .36 * sc)],
                   chamfer_ratio=.14, level=1)
    # Rear breech exhaust cap & side glowing cyan charge status cells (Side View!)
    pitch.rod(DARK, tuple(p_breech - e_fwd * (.62 * sc)), tuple(p_breech - e_fwd * (.82 * sc)),
              .18 * sc, 12, .15 * sc, level=1)
    for k in range(3):
        p_led = p_breech + e_side * (side_s * .23 * sc) - e_fwd * ((.38 - k * .14) * sc) - e_up * (.04 * sc)
        oriented_prism(pitch, LAMP, p_led, e_side, e_up, e_fwd,
                       [(-.035 * sc, .03 * sc, .09 * sc), (.035 * sc, .03 * sc, .09 * sc)],
                       chamfer_ratio=.08, level=0)

    # 2. Axial Recoiling Heavy Artillery Barrel & Cyan Plasma Accelerator Coil ('{name}Slide')
    p_bore0 = p0 + e_up * (.18 * sc)
    slide = m.part(f'{name}Slide', pitch, tuple(p_bore0))

    # Rear barrel collar -> Glowing Cyan Plasma Accelerator Chamber with 4 dark rib bands!
    slide.rod(STEEL, tuple(p_bore0 + e_fwd * (.26 * sc)), tuple(p_bore0 + e_fwd * (.56 * sc)),
              .23 * sc, 14, .22 * sc)
    slide.rod(LAMP, tuple(p_bore0 + e_fwd * (.54 * sc)), tuple(p_bore0 + e_fwd * (1.16 * sc)),
              .19 * sc, 14, .19 * sc)
    for k in range(5):
        p_rib = p_bore0 + e_fwd * ((.60 + k * .125) * sc)
        slide.rod(DARK, tuple(p_rib - e_fwd * (.028 * sc)), tuple(p_rib + e_fwd * (.028 * sc)),
                  .215 * sc, 14, .215 * sc, level=1)
    # Top & bottom steel accelerator guide rails framing the glowing plasma coil
    for s_r in (-1, 1):
        oriented_prism(slide, DARK, p_bore0 + e_fwd * (.85 * sc) + e_up * (s_r * .20 * sc),
                       e_side, e_up, e_fwd,
                       [(-.34 * sc, .14 * sc, .07 * sc), (.34 * sc, .12 * sc, .06 * sc)],
                       chamfer_ratio=.12, level=1)

    # Thick Tapered Siege Barrel Tube -> Stepped Muzzle Brake Collar -> Recessed Dark Bore!
    slide.rod(STEEL, tuple(p_bore0 + e_fwd * (1.14 * sc)), tuple(p_bore0 + e_fwd * (1.88 * sc)),
              .22 * sc, 14, .195 * sc)
    slide.rod(DARK, tuple(p_bore0 + e_fwd * (1.82 * sc)), tuple(p_bore0 + e_fwd * (2.14 * sc)),
              .24 * sc, 14, .225 * sc)
    slide.rod(SILVER, tuple(p_bore0 + e_fwd * (1.86 * sc)), tuple(p_bore0 + e_fwd * (2.06 * sc)),
              .252 * sc, 14, .248 * sc, level=1)
    slide.rod(INK, tuple(p_bore0 + e_fwd * (2.10 * sc)), tuple(p_bore0 + e_fwd * (2.16 * sc)),
              .145 * sc, 12, .145 * sc, level=0)

    p_muz = p_bore0 + e_fwd * (2.22 * sc)
    m.part(f'{name}Muzzle', slide, tuple(p_muz))
    return pitch, slide, ce, se


def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for oriented_prism(..., e1, e2, e3)."""
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_imperial_arm_segments(arm, p_sh, p_elb, p_wrs, side_s):
    """Build detailed collinear officer armored arm with gold-trimmed wrist cuffs."""
    orb(arm, DARK, tuple(p_sh), .20, 10)
    arm.rod(STEEL, (p_sh.x, p_sh.y - .18, p_sh.z), (p_sh.x, p_sh.y + .18, p_sh.z), .15, 10, .15, level=1)

    l_ua = (p_elb - p_sh).length
    e_ux, e_ufwd, e_ua, e_uout = build_arm_basis(p_sh, p_elb, side_s)
    arm.rod(DARK, tuple(p_sh), tuple(p_elb), .12, 10, .11)
    arm.rod(SILVER, tuple(p_sh + e_ufwd * .10 + e_ua * .08),
            tuple(p_elb + e_ufwd * .09 - e_ua * .06), .034, 8, .032, level=1)
    p_ua_mid = (p_sh + p_elb) * .5
    oriented_prism(arm, BONE, p_ua_mid + e_uout * .02, e_ux, e_ufwd, e_ua,
                   [(-l_ua * .36, .32, .34), (l_ua * .34, .28, .30)], chamfer_ratio=.18)
    oriented_prism(arm, TEAM, p_ua_mid + e_uout * .14, e_ux, e_ufwd, e_ua,
                   [(-l_ua * .26, .08, .20), (l_ua * .24, .07, .18)], chamfer_ratio=.14, level=1)

    # Circular elbow drum + silver hub cap + rear guard
    arm.rod(DARK, (p_elb.x - .16, p_elb.y, p_elb.z), (p_elb.x + .16, p_elb.y, p_elb.z), .16, 12, .16)
    arm.rod(SILVER, (p_elb.x - .19, p_elb.y, p_elb.z), (p_elb.x + .19, p_elb.y, p_elb.z), .075, 8, .075, level=1)
    slab(arm, BONE, (p_elb.x + side_s * .04, p_elb.y + .14, p_elb.z + .02),
         (.22, .13, .26), rot=(16, 0, 0), chamfer=.04, level=1)

    l_fa = (p_wrs - p_elb).length
    e_fx, e_ffwd, e_fa, e_fout = build_arm_basis(p_elb, p_wrs, side_s)
    arm.rod(DARK, tuple(p_elb), tuple(p_wrs), .11, 10, .095)
    p_fa_mid = (p_elb + p_wrs) * .5
    oriented_prism(arm, BONE, p_fa_mid, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .36, .32, .33), (l_fa * .36, .27, .28)], chamfer_ratio=.18)
    oriented_prism(arm, TEAM, p_fa_mid + e_fout * .14, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .28, .08, .22), (l_fa * .28, .07, .18)], chamfer_ratio=.14, level=1)
    # Iconic Imperial Officer Brushed-Gold Wrist Cuff Band!
    oriented_prism(arm, ACCENT, p_wrs - e_fa * .06, e_fx, e_ffwd, e_fa,
                   [(-.055, .30, .31), (.045, .26, .27)], chamfer_ratio=.16)
    oriented_prism(arm, DARK, p_wrs - e_fa * .01, e_fx, e_ffwd, e_fa,
                   [(-.02, .25, .25), (.02, .24, .24)], chamfer_ratio=.14, level=1)

    return e_fx, e_ffwd, e_fa, e_fout


def build_golden_epaulet(arm, side_s):
    """Build Napoleon's signature Royal-Blue, White & Gold Shoulder Pauldron with hanging gold fringes."""
    sx = side_s * 1.16
    # Layered ceramic-white & imperial-blue curved officer shoulder plate + thick gold border
    slab(arm, BONE, (sx, 0.0, 3.74), (.74, .82, .44), rot=(0, -side_s * 18, 0), chamfer=.10, taper=(.90, .90))
    slab(arm, TEAM, (sx + side_s * .06, 0.0, 3.84), (.62, .72, .22), rot=(0, -side_s * 18, 0), chamfer=.06)
    slab(arm, ACCENT, (sx - side_s * .06, 0.0, 3.94), (.36, .76, .12), rot=(0, -side_s * 12, 0), chamfer=.03, level=1)
    slab(arm, ACCENT, (sx + side_s * .28, 0.0, 3.68), (.16, .80, .14), rot=(0, -side_s * 22, 0), chamfer=.03)

    # Row of 7 sculpted hanging brushed-gold epaulet fringe tassels!
    for k in range(7):
        fy = -.32 + k * .106
        arm.rod(ACCENT, (sx + side_s * .32, fy, 3.64),
                (sx + side_s * .40, fy, 3.30), .036, 6, .026, level=1 if k % 2 == 1 else 2)


# ---------------------------------------------------------------------------
# 1. Napoleon Legs, Sweeping Officer Tailcoat & Siege Barrage Braced Stance
# ---------------------------------------------------------------------------

def build_napoleon_legs(m, pelvis):
    """Build Imperial Titan legs, 5-panel gold-trimmed tailcoat & braced siege/crouch stances."""
    # Sculpted Waist Core & Officer Sash Buckle
    slab(pelvis, DARK, (0.0, 0.0, 2.30), (.92, .66, .42), chamfer=.10)
    slab(pelvis, BONE, (0.0, -.28, 2.26), (.42, .34, .54), chamfer=.09, taper=(.74, .80))
    slab(pelvis, TEAM, (0.0, -.40, 2.36), (.26, .14, .18), chamfer=.04, level=1)
    slab(pelvis, ACCENT, (0.0, -.42, 2.18), (.22, .12, .12), chamfer=.02, level=1)

    # Sweeping 5-Panel French Imperial Officer Tailcoat (White exterior, Cobalt lining, Gold trim!)
    for s, tag in ((-1, 'L'), (1, 'R')):
        # Front upper officer coat flaps
        cf = m.part('CoatFront' + tag, pelvis, (s * .44, -.28, 2.20))
        slab(cf, BONE, (s * .52, -.34, 1.80), (.36, .10, .82),
             rot=(-10, -s * 14, -s * 16), chamfer=.05, taper=(1.10, .90))
        slab(cf, ACCENT, (s * .56, -.36, 1.40), (.38, .11, .09),
             rot=(-10, -s * 14, -s * 16), chamfer=.02, level=1)
        waves(cf, 'move_loop', 'rx', -8.0, cycles=2)
        cf.motion('fold', 'rx', [(0.00, 0.0), (.72, -26.0), (1.00, -26.0)])
        cf.motion('deploy', 'rx', [(0.00, -26.0), (.72, 0.0), (1.00, 0.0)])

        # Long sweeping side coat-tails flaring dramatically outward!
        cs = m.part('Coat' + tag, pelvis, (s * .58, .08, 2.20))
        slab(cs, BONE, (s * .84, .32, 1.32), (.12, .88, 1.84),
             rot=(12, -s * 18, -s * 24), chamfer=.05, taper=(.95, 1.24))
        slab(cs, TEAM, (s * .78, .28, 1.32), (.07, .82, 1.76),
             rot=(12, -s * 18, -s * 24), chamfer=.03, taper=(.95, 1.22), level=1)
        slab(cs, TEAM, (s * .72, -.02, 2.02), (.14, .48, .36),
             rot=(4, -s * 18, -s * 18), chamfer=.04, level=1)
        slab(cs, ACCENT, (s * 1.04, .54, .48), (.13, .98, .12),
             rot=(12, -s * 18, -s * 24), chamfer=.02, level=1)
        waves(cs, 'idle_loop', 'ry', -s * 2.0)
        waves(cs, 'move_loop', 'rx', 8.0, cycles=2)
        cs.motion('skill_2', 'ry', [(0.00, -s * 12.0), (.50, -s * 14.0), (1.00, -s * 12.0)])
        cs.motion('fold', 'ry', [(0.00, 0.0), (.72, -s * 22.0), (1.00, -s * 22.0)])
        cs.motion('deploy', 'ry', [(0.00, -s * 22.0), (.72, 0.0), (1.00, 0.0)])

    # Central Back Imperial Tailcoat Panel (Blue center stripe + gold hem; Back View!)
    cb = m.part('CoatBack', pelvis, (0.0, .34, 2.18))
    slab(cb, BONE, (0.0, .58, 1.30), (1.04, .10, 1.78), rot=(16, 0, 0),
         chamfer=.05, taper=(1.32, .90))
    slab(cb, TEAM, (0.0, .54, 1.34), (.46, .12, 1.66), rot=(16, 0, 0),
         chamfer=.04, taper=(1.24, .90), level=1)
    slab(cb, ACCENT, (0.0, .82, .48), (1.32, .12, .12), rot=(16, 0, 0), chamfer=.02, level=1)
    waves(cb, 'move_loop', 'rx', 7.5, cycles=2)

    # Sturdy A-Stance Artillery Legs (Hip ±0.48 -> Knee ±0.56 -> Foot ±0.64)
    for s, label, phase in ((-1, 'L', 0.0), (1, 'R', .5)):
        hx, kx, fx = s * .48, s * .56, s * .64

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.20))
        hip.rod(DARK, (hx, 0.0, 2.20), (kx, -.04, 1.24), .22, 10, .20)
        p_th = Vector(((hx + kx) * .5, -.02, 1.72))
        slab(hip, BONE, (p_th.x + s * .02, -.05, 1.74), (.50, .58, .92),
             rot=(2, -s * 5, 0), chamfer=.12, taper=(.86, .88))
        slab(hip, STEEL, (p_th.x + s * .24, -.02, 1.72), (.14, .36, .54),
             rot=(2, -s * 5, 0), chamfer=.04, level=1)

        knee = m.part('Knee' + label, hip, (kx, -.04, 1.24))
        knee.rod(DARK, (kx - .22, -.02, 1.24), (kx + .22, -.02, 1.24), .21, 10, .21)
        # White & Gold Sculpted Imperial Knee Guard
        slab(knee, BONE, (kx, -.30, 1.26), (.40, .26, .48), chamfer=.08, taper=(.78, .86))
        slab(knee, ACCENT, (kx, -.35, 1.06), (.32, .14, .16), chamfer=.03, level=1)

        knee.rod(DARK, (kx, 0.0, 1.20), (fx, .02, .24), .21, 10, .19)
        p_sh = Vector(((kx + fx) * .5, -.01, .72))
        slab(knee, BONE, (p_sh.x + s * .02, -.02, .72), (.50, .58, .92),
             rot=(-2, -s * 4, 0), chamfer=.12, taper=(.84, .88))
        slab(knee, ACCENT, (p_sh.x, -.28, .88), (.28, .12, .22), chamfer=.03, level=1)
        slab(knee, TEAM, (p_sh.x + s * .22, .08, .66), (.16, .36, .52), chamfer=.04, level=1)
        slab(knee, BONE, (fx, -.02, .34), (.54, .56, .24), chamfer=.07, taper=(1.08, 1.06), level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .24))
        f_yaw = -s * 10.0
        # Heavy Braced Artillery Boots planted flush at z = 0.00m
        slab(foot, BONE, (fx, -.06, .18), (.50, .64, .24), rot=(0, 0, f_yaw), chamfer=.07)
        slab(foot, TEAM, (fx, -.32, .14), (.44, .36, .16), rot=(0, 0, f_yaw), chamfer=.05, taper=(.82, .88))
        slab(foot, DARK, (fx, .20, .10), (.42, .36, .20), rot=(0, 0, f_yaw), chamfer=.04)
        slab(foot, DARK, (fx, -.38, .07), (.46, .34, .14), rot=(0, 0, f_yaw), chamfer=.04, level=1)

        if phase == 0.0:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, -24), (.50, 0), (.75, 22), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 22), (.50, 8), (.75, 34), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, 4), (.50, -4), (.75, -16), (1, -4)])
        else:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, 22), (.50, 0), (.75, -24), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 34), (.50, 8), (.75, 22), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, -16), (.50, -4), (.75, 4), (1, -4)])

        # SKILL 2 (Artillery Barrage Mode — self_root braced siege lock; feet stay flat on z=0!)
        hip.motion('skill_2', 'rx', [(0.00, -24.0), (.50, -26.0), (1.00, -24.0)])
        knee.motion('skill_2', 'rx', [(0.00, 44.0), (.50, 48.0), (1.00, 44.0)])
        foot.motion('skill_2', 'rx', [(0.00, -20.0), (.50, -22.0), (1.00, -20.0)])

        # FULL TRANSFORM: Deep crouch ('fold') & heroic stand-up ('deploy')
        hip.motion('fold', 'rx', [(0.00, 0.0), (.18, -14.0), (.72, -68.0), (1.00, -68.0)])
        knee.motion('fold', 'rx', [(0.00, 0.0), (.18, 26.0), (.72, 118.0), (1.00, 118.0)])
        foot.motion('fold', 'rx', [(0.00, 0.0), (.18, -12.0), (.72, -50.0), (1.00, -50.0)])

        hip.motion('deploy', 'rx', [(0.00, -68.0), (.22, -64.0), (.76, -4.0), (1.00, 0.0)])
        knee.motion('deploy', 'rx', [(0.00, 118.0), (.22, 112.0), (.76, 8.0), (1.00, 0.0)])
        foot.motion('deploy', 'rx', [(0.00, -50.0), (.22, -48.0), (.76, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Napoleon Upper Body: Bicorne, Twin Cannons, Officer Sabre & Wrist Holo
# ---------------------------------------------------------------------------

def build_napoleon_upper_body(m, pelvis):
    """Build Officer Cuirass, Bicorne Hat, Twin Siege Cannons, Energy Sabre & Left Holo Grid."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.48))

    # 1. Double-Breasted Imperial Officer Cuirass, Lapels, Gold Buttons & Cyan Core
    slab(torso, DARK, (0.0, 0.0, 2.74), (.74, .56, .56), chamfer=.08)
    for k in range(3):
        slab(torso, STEEL, (0.0, -.26, 2.56 + k * .14), (.44 + k * .08, .16, .10),
             chamfer=.03, level=1)
    slab(torso, DARK, (0.0, .02, 3.38), (1.30, .86, .84), chamfer=.16)
    slab(torso, BONE, (0.0, -.04, 3.42), (1.44, .92, .88), chamfer=.18, taper=(1.12, .92))
    # High Royal-Blue & Gold Imperial Officer Collar framing neck!
    slab(torso, TEAM, (0.0, -.02, 3.82), (1.16, .74, .24), chamfer=.10)
    slab(torso, ACCENT, (0.0, -.04, 3.92), (1.04, .68, .08), chamfer=.06, level=1)
    # Twin Royal-Blue & Gold-Trimmed Double-Breasted Officer Chest Lapels + Buttons!
    for s in (-1, 1):
        slab(torso, TEAM, (s * .44, -.42, 3.46), (.34, .18, .54),
             rot=(-8, -s * 12, -s * 14), chamfer=.05)
        slab(torso, ACCENT, (s * .48, -.48, 3.46), (.07, .12, .52),
             rot=(-8, -s * 12, -s * 14), level=1)
        for j in range(3):
            orb(torso, ACCENT, (s * .38, -.49, 3.60 - j * .14), .036, 6, level=0)

    # Central Glowing Cyan Circular Reactor Core
    torso.rod(DARK, (0.0, -.42, 3.38), (0.0, -.54, 3.38), .26, 14, .24)
    torso.rod(SILVER, (0.0, -.48, 3.38), (0.0, -.56, 3.38), .22, 14, .20, level=1)
    orb(torso, LAMP, (0.0, -.55, 3.38), .18, 12)

    # Heavy Artillery Backpack & Dual Cannon Support Swing-Arms (Back & Side Views!)
    slab(torso, BONE, (0.0, .66, 3.44), (1.06, .54, 1.00), chamfer=.12, taper=(.88, .92))
    slab(torso, ACCENT, (0.0, .90, 3.58), (.52, .10, .38), chamfer=.04, level=1)
    for s in (-1, 1):
        torso.rod(DARK, (s * .30, .70, 3.04), (s * .36, .92, 2.74), .19, 10, .15)
        torso.rod(LAMP, (s * .35, .90, 2.78), (s * .37, .94, 2.70), .10, 8, .08, level=0)
        # Sturdy rear-upward gun-mount arm holding each shoulder artillery cannon!
        torso.rod(DARK, (s * .48, .72, 3.66), (s * .94, .58, 4.38), .15, 10, .13)
        torso.rod(STEEL, (s * .52, .70, 3.68), (s * .94, .58, 4.38), .11, 8, .10, level=1)

    # 2. NAPOLEON IMPERIAL BICORNE HAT HELMET + GOLDEN EAGLE CREST!
    head = m.part('Head', torso, (0.0, 0.0, 3.90))
    head.rod(DARK, (0.0, 0.0, 3.80), (0.0, 0.0, 4.04), .18, 10, .16)
    # Sleek armored officer face helmet + glowing cyan visor
    slab(head, BONE, (0.0, .02, 4.24), (.40, .44, .38), chamfer=.11, taper=(.84, .84))
    slab(head, DARK, (0.0, -.15, 4.18), (.30, .20, .22), chamfer=.06)
    slab(head, BONE, (0.0, -.23, 4.08), (.22, .16, .16), rot=(12, 0, 0), chamfer=.04)
    slab(head, LAMP, (0.0, -.25, 4.22), (.26, .05, .062), chamfer=.02)

    # Iconic Wide French Imperial Bicorne Hat (worn sideways 'en bataille', Blue + Gold Trim!)
    slab(head, TEAM, (0.0, -.02, 4.46), (1.06, .52, .36), chamfer=.12, taper=(.46, .76))
    slab(head, TEAM, (0.0, -.04, 4.62), (.54, .36, .24), chamfer=.10, taper=(.56, .72))
    # Brushed Gold Tricolore/Imperial Rim Framing the Bicorne Crest!
    slab(head, ACCENT, (0.0, -.04, 4.68), (.58, .38, .08), chamfer=.06, taper=(.60, .74))
    for s in (-1, 1):
        slab(head, ACCENT, (s * .44, -.04, 4.46), (.42, .12, .12),
             rot=(0, -s * 34, -s * 10), chamfer=.03)
        # Side gold fastening strap & button
        slab(head, ACCENT, (s * .20, -.20, 4.54), (.10, .10, .28),
             rot=(0, s * 22, 0), chamfer=.02, level=1)
    # Front Golden Imperial Eagle Emblem centered on the Bicorne brow!
    slab(head, ACCENT, (0.0, -.26, 4.44), (.22, .06, .11), chamfer=.02)
    slab(head, ACCENT, (0.0, -.27, 4.40), (.08, .06, .12), chamfer=.015, level=1)

    waves(head, 'idle_loop', 'rz', 5.5)
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])

    # 3. TWIN SHOULDER-MOUNTED SIEGE ARTILLERY CANNONS ('CannonL', 'CannonR')!
    # Built at +24° rest elevation; recoil strictly along -e_fwd = (0, +ce, -se)!
    for s, tag, is_first in ((-1, 'R', True), (1, 'L', False)):
        pitch, slide, ce, se = build_imperial_artillery_cannon(
            m, torso, 'Cannon' + tag, s * .96, .58, 4.40, side_s=s, sc=1.0, elev_deg=24.0
        )

        # Axial recoil helpers (distance d along -e_fwd)
        def rec_y(d):
            return d * ce

        def rec_z(d):
            return -d * se

        # BASIC GROUND FIRE: pitches down (+16°) & fires alternating heavy cannon shots!
        pitch.motion('fire_ground', 'rx', [(0.00, 0.0), (.16, 16.0), (.78, 16.0), (1.00, 0.0)])
        # BASIC AIR FIRE: elevates skyward (-28°) & fires alternating flak shells!
        pitch.motion('fire_air', 'rx', [(0.00, 0.0), (.16, -28.0), (.78, -28.0), (1.00, 0.0)])
        # SKILL 1 — IMPERIAL VOLLEY: aims ahead (+12°) & BOTH cannons fire simultaneously!
        pitch.motion('skill_1', 'rx', [(0.00, 0.0), (.24, 12.0), (.46, 12.0), (.56, 2.0), (.82, 10.0), (1.00, 0.0)])
        # SKILL 2 — ARTILLERY BARRAGE MODE: elevates (-18° -> 42° siege arc) for rapid barrage!
        pitch.motion('skill_2', 'rx', [(0.00, -18.0), (.50, -20.0), (1.00, -18.0)])
        # TRANSFORM: folds cannons neatly down-forward over shoulders in 'fold'
        pitch.motion('fold', 'rx', [(0.00, 0.0), (.20, 6.0), (.78, 34.0), (1.00, 34.0)])
        pitch.motion('deploy', 'rx', [(0.00, 34.0), (.22, 30.0), (.78, -2.0), (1.00, 0.0)])

        # Recoil keys for Basic Ground & Air (alternating Left & Right!)
        alt_a = [(0.00, 0.0), (.18, 0.0), (.26, .28), (.46, .02), (1.00, 0.0)]
        alt_b = [(0.00, 0.0), (.46, 0.0), (.54, .28), (.74, .02), (1.00, 0.0)]
        b_keys = alt_a if is_first else alt_b
        for c in ('fire_ground', 'fire_air'):
            slide.motion(c, 'y', [(t, rec_y(d)) for t, d in b_keys])
            slide.motion(c, 'z', [(t, rec_z(d)) for t, d in b_keys])

        # Skill 1 (Imperial Volley): massive synchronized double recoil at t = 0.48!
        s1_keys = [(0.00, 0.0), (.44, 0.0), (.52, .42), (.78, .04), (1.00, 0.0)]
        slide.motion('skill_1', 'y', [(t, rec_y(d)) for t, d in s1_keys])
        slide.motion('skill_1', 'z', [(t, rec_z(d)) for t, d in s1_keys])

        # Skill 2 (Artillery Barrage Mode): rapid high-fire-rate (+80%) alternating 6-shot loop!
        if is_first:
            s2_keys = [
                (0.00, 0.0), (.06, .34), (.18, .02),
                (.34, 0.0), (.40, .34), (.52, .02),
                (.66, 0.0), (.72, .34), (.84, .02), (1.00, 0.0),
            ]
        else:
            s2_keys = [
                (0.00, .02), (.16, 0.0), (.22, .34), (.34, .02),
                (.50, 0.0), (.56, .34), (.68, .02),
                (.82, 0.0), (.88, .34), (1.00, .02),
            ]
        slide.motion('skill_2', 'y', [(t, rec_y(d)) for t, d in s2_keys])
        slide.motion('skill_2', 'z', [(t, rec_z(d)) for t, d in s2_keys])

    m.part('GroundMuzzle', torso, (0.0, -1.60, 5.20))
    m.part('AirMuzzle', torso, (0.0, -1.60, 5.20))

    # 4. RIGHT ARM (-X = character's right) + GOLDEN EPAULET + OFFICER ENERGY SABRE ('SaberPivot')!
    sh_r = (-.98, 0.0, 3.66)
    arm_r = m.part('ArmR', torso, sh_r)
    build_golden_epaulet(arm_r, side_s=-1)

    p_sh_r = Vector((-1.04, 0.0, 3.56))
    p_elb_r = Vector((-1.24, -.06, 2.94))
    p_wrs_r = Vector((-1.40, -.32, 2.48))
    build_imperial_arm_segments(arm_r, p_sh_r, p_elb_r, p_wrs_r, side_s=-1)

    # INDEPENDENT WRIST PIVOT ('SaberPivot' at Right Fist) — Officer's Energy Sabre!
    # Rest pose points UP-FORWARD-OUTWARD (heroic commanding stance from Hero & Showcase images!)
    saber = m.part('SaberPivot', arm_r, tuple(p_wrs_r))
    e_bl = Vector((-.42, -.48, .77)).normalized()
    raw_g = Vector((-.20, -.80, -.56))
    e_guard = (raw_g - raw_g.dot(e_bl) * e_bl).normalized()  # Outward knuckle-bow direction
    e_side = e_guard.cross(e_bl).normalized()                 # Guaranteed e_side × e_guard == +e_bl!
    p_grip = p_wrs_r + e_bl * .02

    # Sculpted 5-Finger Armored Officer Fist gripping the saber hilt inside the curved D-guard!
    oriented_prism(saber, DARK, p_grip - e_guard * .02, e_side, e_guard, e_bl,
                   [(-.095, .15, .16), (.095, .15, .16)], chamfer_ratio=.22)
    oriented_prism(saber, BONE, p_grip + e_guard * .055 - e_side * .02, e_side, e_guard, e_bl,
                   [(-.08, .12, .06), (.08, .12, .06)], chamfer_ratio=.20)
    for k in range(4):
        s_f = -.064 + k * .042
        oriented_prism(saber, DARK, p_grip + e_bl * s_f + e_guard * .060, e_side, e_guard, e_bl,
                       [(-.016, .14, .048), (.016, .14, .048)], chamfer_ratio=.18)
    oriented_prism(saber, BONE, p_grip + e_bl * .072 - e_guard * .048, e_side, e_guard, e_bl,
                   [(-.048, .052, .048), (.048, .045, .042)], chamfer_ratio=.18)

    # Ornate French Officer Sabre Hilt, Pommel Gem & Curved D-Guard Knuckle-Bow (Detail bottom right!)
    p_pom = p_grip - e_bl * .24
    p_grd = p_grip + e_bl * .16
    saber.rod(DARK, tuple(p_pom), tuple(p_grd), .042, 8, .042)
    orb(saber, LAMP, tuple(p_pom - e_bl * .04), .045, 8, level=1)
    saber.rod(SILVER, tuple(p_pom - e_bl * .02), tuple(p_pom + e_bl * .04), .058, 8, .052, level=1)
    # Crossguard bar & curved D-guard bow protecting the knuckles!
    oriented_prism(saber, STEEL, p_grd, e_side, e_guard, e_bl,
                   [(-.028, .10, .34), (.028, .10, .34)], chamfer_ratio=.16)
    d_pts = [
        p_grd + e_guard * .16,
        p_grd + e_guard * .20 - e_bl * .10,
        p_grip + e_guard * .20 - e_bl * .08,
        p_pom + e_guard * .12,
        p_pom,
    ]
    for dp0, dp1 in zip(d_pts, d_pts[1:]):
        saber.rod(SILVER, tuple(dp0), tuple(dp1), .024, 6, .024, level=1)

    # Radiant Cyan Imperial Officer's Energy Sabre Blade (~1.62m long; crisp single tapered point!)
    p_sb0 = p_grd + e_bl * .04
    p_sb1 = p_sb0 + e_bl * 1.18
    p_sb_tip = p_sb1 + e_bl * .42
    # Ornate steel blade collar at hilt root
    oriented_prism(saber, STEEL, p_sb0 + e_bl * .08, e_side, e_guard, e_bl,
                   [(-.08, .072, .16), (.10, .046, .11)], chamfer_ratio=.14)
    # Glowing cyan plasma blade body + sharp single point!
    oriented_prism(saber, LAMP, (p_sb0 + p_sb1) * .5, e_side, e_guard, e_bl,
                   [(-.59, .036, .15), (.59, .028, .125)], chamfer_ratio=.18)
    oriented_prism(saber, LAMP, (p_sb1 + p_sb_tip) * .5, e_side, e_guard, e_bl,
                   [(-.21, .028, .125), (.21, .008, .012)], chamfer_ratio=.18)
    # Crisp silver central fuller spine inside the glowing blade
    saber.rod(SILVER, tuple(p_sb0 + e_bl * .08), tuple(p_sb1 + e_bl * .12), .022, 6, .010, level=1)

    m.part('SaberTip', saber, tuple(p_sb_tip))

    # 5. LEFT ARM (+X = character's left) + GOLDEN EPAULET + WRIST HOLO TARGETING GRID!
    sh_l = (.98, 0.0, 3.66)
    arm_l = m.part('ArmL', torso, sh_l)
    build_golden_epaulet(arm_l, side_s=1)

    p_sh_l = Vector((1.04, 0.0, 3.56))
    p_elb_l = Vector((1.24, -.06, 2.94))
    p_wrs_l = Vector((1.34, -.26, 2.44))
    e_out_l, e_fwd_l, e_len_l, _ = build_imperial_arm_segments(
        arm_l, p_sh_l, p_elb_l, p_wrs_l, side_s=1
    )

    # Detailed Clenched Armored Left Fist seated cleanly at wrist end (+e_len_l)
    p_fist_l = p_wrs_l + e_len_l * .09
    oriented_prism(arm_l, DARK, p_fist_l, e_out_l, e_fwd_l, e_len_l,
                   [(-.09, .15, .17), (.09, .14, .16)], chamfer_ratio=.22)
    oriented_prism(arm_l, BONE, p_fist_l + e_out_l * .065 + e_fwd_l * .01, e_out_l, e_fwd_l, e_len_l,
                   [(-.075, .06, .15), (.075, .055, .14)], chamfer_ratio=.20)
    for k in range(4):
        s_f = -.06 + k * .04
        oriented_prism(arm_l, DARK, p_fist_l + e_fwd_l * s_f - e_out_l * .055 + e_len_l * .03,
                       e_out_l, e_fwd_l, e_len_l, [(-.045, .07, .034), (.045, .07, .034)], chamfer_ratio=.18)
    oriented_prism(arm_l, BONE, p_fist_l + e_fwd_l * .085 - e_out_l * .035,
                   e_out_l, e_fwd_l, e_len_l, [(-.045, .065, .048), (.045, .055, .042)], chamfer_ratio=.18)

    # Collinear Left Wrist Artillery Holo-Projector Emitter + Glowing Cyan Coordinate Grid!
    p_fa_mid_l = (p_elb_l + p_wrs_l) * .5
    p_emit_l = p_fa_mid_l + e_out_l * .17
    oriented_prism(arm_l, DARK, p_emit_l, e_out_l, e_fwd_l, e_len_l,
                   [(-.16, .08, .20), (.16, .07, .18)], chamfer_ratio=.14)
    oriented_prism(arm_l, LAMP, p_emit_l + e_out_l * .04, e_out_l, e_fwd_l, e_len_l,
                   [(-.10, .03, .12), (.10, .03, .11)], chamfer_ratio=.10)

    # Projected Holographic Artillery Grid ('HoloGrid' -> extends outward in 'skill_2'!)
    holo = m.part('HoloGrid', arm_l, tuple(p_emit_l + e_out_l * .06))
    p_hg = p_emit_l + e_out_l * .32
    w_hg, h_hg = .46, .42
    # Crisp glowing cyan outer border & 4x4 tactical ballistic coordinate wireframe + trajectory arc!
    for k in range(5):
        t = -.5 + k * .25
        # Horizontal grid lines (along e_fwd_l)
        holo.rod(LAMP, tuple(p_hg + e_len_l * (t * h_hg) - e_fwd_l * (w_hg * .5)),
                 tuple(p_hg + e_len_l * (t * h_hg) + e_fwd_l * (w_hg * .5)),
                 .009 if k in (0, 4) else .005, 6, .009 if k in (0, 4) else .005, level=0 if k not in (0, 4) else 1)
        # Vertical grid lines (along e_len_l)
        holo.rod(LAMP, tuple(p_hg + e_fwd_l * (t * w_hg) - e_len_l * (h_hg * .5)),
                 tuple(p_hg + e_fwd_l * (t * w_hg) + e_len_l * (h_hg * .5)),
                 .009 if k in (0, 4) else .005, 6, .009 if k in (0, 4) else .005, level=0 if k not in (0, 4) else 1)
    # Ballistic artillery trajectory line inside the holo-grid
    holo.rod(LAMP, tuple(p_hg - e_fwd_l * .18 + e_len_l * .14),
             tuple(p_hg + e_fwd_l * .18 - e_len_l * .14), .010, 6, .010, level=1)
    # Subtle holographic projection beam rays from wrist lens to grid corners
    for sf in (-.5, .5):
        for sl in (-.5, .5):
            holo.rod(LAMP, tuple(p_emit_l + e_out_l * .04),
                     tuple(p_hg + e_fwd_l * (sf * w_hg) + e_len_l * (sl * h_hg)),
                     .004, 4, .004, level=0)

    m.part('HoloGridOrigin', holo, tuple(p_hg))
    # Projects further outward in 'skill_2' (Artillery Barrage Mode) & tucks close in 'fold'!
    holo.motion('skill_2', 'x', [(0.00, .14), (.50, .18), (1.00, .14)])
    holo.motion('fold', 'x', [(0.00, 0.0), (.72, -.24), (1.00, -.24)])
    holo.motion('deploy', 'x', [(0.00, -.24), (.72, 0.0), (1.00, 0.0)])

    # --- Imperial Officer Command, Volley, Siege Barrage & Transform Arm Animations ---
    waves(arm_r, 'idle_loop', 'rx', 2.2)
    waves(arm_l, 'idle_loop', 'rx', -2.2)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 12), (.50, 0), (.75, -12), (1, 0)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -12), (.50, 0), (.75, 12), (1, 0)])

    # BASIC GROUND & AIR FIRE: Saber directs fire forward cleanly (ArmR -42° + Saber +76° = +34°!)
    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.18, -42.0), (.74, -40.0), (1.00, 0.0)])
    saber.motion('fire_ground', 'rx', [(0.00, 0.0), (.18, 76.0), (.74, 72.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.18, -48.0), (.74, -46.0), (1.00, 0.0)])

    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.18, -56.0), (.74, -54.0), (1.00, 0.0)])
    saber.motion('fire_air', 'rx', [(0.00, 0.0), (.18, 58.0), (.74, 56.0), (1.00, 0.0)])
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.18, -64.0), (.74, -62.0), (1.00, 0.0)])

    # SKILL 1 — IMPERIAL VOLLEY: Raises saber high, then slashes straight forward ("FIRE!") at t=0.46!
    arm_r.motion('skill_1', 'rx', [
        (0.00, 0.0), (.24, -66.0), (.36, -66.0), (.48, -48.0), (.78, -46.0), (1.00, 0.0),
    ])
    saber.motion('skill_1', 'rx', [
        (0.00, 0.0), (.24, 34.0), (.36, 34.0), (.48, 86.0), (.78, 84.0), (1.00, 0.0),
    ])
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.24, -66.0), (.76, -64.0), (1.00, 0.0)])

    # SKILL 2 — ARTILLERY BARRAGE MODE (10s self-root): Left arm holds HoloGrid up to lock targets!
    arm_l.motion('skill_2', 'rx', [(0.00, -76.0), (.50, -78.0), (1.00, -76.0)])
    arm_l.motion('skill_2', 'rz', [(0.00, -24.0), (.50, -26.0), (1.00, -24.0)])
    arm_r.motion('skill_2', 'rx', [(0.00, -34.0), (.50, -38.0), (1.00, -34.0)])
    saber.motion('skill_2', 'rx', [(0.00, 56.0), (.50, 60.0), (1.00, 56.0)])

    # FULL TRANSFORM: Compact crouch-lock ('fold') & heroic rise ('deploy')
    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -10.0), (.78, -26.0), (1.00, -26.0)])
    saber.motion('fold', 'rx', [(0.00, 0.0), (.22, 10.0), (.78, 32.0), (1.00, 32.0)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -14.0), (.78, -42.0), (1.00, -42.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -26.0), (.24, -22.0), (.78, -4.0), (1.00, 0.0)])
    saber.motion('deploy', 'rx', [(0.00, 32.0), (.24, 28.0), (.78, 4.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -42.0), (.24, -36.0), (.78, -5.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Napoleon Titan Assembly
# ---------------------------------------------------------------------------

def build_napoleon_titan(lod):
    m = Model('NapoleonTitan', 69, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.30))

    build_napoleon_legs(m, pelvis)
    build_napoleon_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .028)
    waves(pelvis, 'move_loop', 'z', .054, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.24, .06), (.48, -.10), (.78, -.06), (1.00, 0.0)])
    # Synchronized braced siege stance drop in 'skill_2' (Hip -24°, Knee +44°, Foot -20°!)
    pelvis.motion('skill_2', 'z', [(0.00, -.24), (.50, -.28), (1.00, -.24)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.18), (.72, -1.08), (1.00, -1.08)])
    pelvis.motion('deploy', 'z', [(0.00, -1.08), (.22, -1.02), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='napoleon',
        build_fn=build_napoleon_titan,
        theme=NAPOLEON_THEME,
        accent_cfg=NAPOLEON_GOLD,
        ref_image=REF_IMAGE,
        light_scale=3.2,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )