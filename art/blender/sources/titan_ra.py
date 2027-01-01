"""Standalone Mythology Titan: 01. Ra — Solar Falcon Titan (Full Transform + Heroic Sculpt).
Strictly aligned to '01. RA SOLAR FALCON TITAN' hero & 3-view turnaround sheet.
Key Rigging & Animations:
  - Full Titan <-> Commander Transformation:
      * 'fold'   (190..226): Titan -> Commander crouch-lock (Pelvis drops -1.08m, knees fold
        deep with feet planted flush on z=0, shield locks front, staff stows, halo drops &
        wings fold tight ±54°).
      * 'deploy' (145..181): Commander -> Titan heroic rise (unfolds from compact stance up
        to full standing height, wings flare & halo rises into combat readiness).
  - Dedicated Wrist Weapon Pivot ('StaffPivot' inside 'ArmR'):
      * 'fire_ground' : ArmR (-32°) + StaffPivot (+118°) = +86° -> staff TIP aims straight -Y!
      * 'fire_air'    : ArmR (-48°) + StaffPivot (+96°)  = +48° -> staff TIP aims skyward!
      * 'skill_1'     : Solar Flare (ra_solar_flare) — charges upright then thrusts TIP forward.
      * 'skill_2'     : Corona Halo (ra_corona_halo) — braces shield, flares wings & surges halo.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.68m head, ~5.52m halo apex).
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

# Solar Falcon Titan palette: ceramic white, royal cobalt blue, gunmetal & electric cyan
RA_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.048, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.52, .59, .68),
    'bone': (.88, .91, .95),
    'team': (.07, .32, .84),
    'lamp': (.14, .95, 1.0),
}
# 4th material slot: brushed antique Pharaoh gold for Nemes stripes, halo, shield & staff trim
RA_GOLD = {
    'name': 'BS_RaGold',
    'color': (.86, .70, .36),
    'metal': .84,
    'rough': .24,
    'alpha': 1.0,
    'emission': .10,
}
REF_IMAGE = 'Gemini_Generated_Image_2ef8fc7312147351.png'

# Dedicated Titan skill clips matching ra_solar_flare & ra_corona_halo
EXTRA_CLIPS = {
    'skill_1': (236, 36),
    'skill_2': (280, 48),
}


# ---------------------------------------------------------------------------
# Reusable Sculpted Pharaoh Falcon Head, Solar Halo & 4-Feather Falcon Wings
# ---------------------------------------------------------------------------

def build_ra_pharaoh_head(part, cx, cy, cz, sc=1.0, include_back_nemes=True):
    """Build sleek sculpted Falcon Helmet, curved Gold/Cobalt Nemes & 8-ray cyan Sun Disk Crown."""
    slab(part, BONE, (cx, cy + .02 * sc, cz + .26 * sc), (.38 * sc, .46 * sc, .42 * sc),
         chamfer=.11 * sc, taper=(.82, .84))
    slab(part, DARK, (cx, cy - .13 * sc, cz + .19 * sc), (.30 * sc, .24 * sc, .29 * sc),
         chamfer=.07 * sc)
    slab(part, BONE, (cx, cy - .26 * sc, cz + .14 * sc), (.12 * sc, .20 * sc, .17 * sc),
         rot=(24, 0, 0), chamfer=.035 * sc, taper=(.65, .75))
    slab(part, ACCENT, (cx, cy - .23 * sc, cz + .32 * sc), (.22 * sc, .16 * sc, .10 * sc),
         rot=(-16, 0, 0), chamfer=.03 * sc, taper=(.70, .80))
    slab(part, DARK, (cx, cy - .20 * sc, cz + .05 * sc), (.16 * sc, .14 * sc, .08 * sc),
         chamfer=.02 * sc, level=1)

    for s in (-1, 1):
        slab(part, LAMP, (cx + s * .095 * sc, cy - .24 * sc, cz + .22 * sc),
             (.105 * sc, .045 * sc, .042 * sc), rot=(0, s * 18, -s * 22))
        slab(part, BONE, (cx + s * .23 * sc, cy + .06 * sc, cz + .40 * sc),
             (.065 * sc, .40 * sc, .11 * sc), rot=(-32, s * 10, -s * 24),
             chamfer=.02 * sc, taper=(.55, .75))
        slab(part, TEAM, (cx + s * .22 * sc, cy + .08 * sc, cz + .35 * sc),
             (.045 * sc, .32 * sc, .055 * sc), rot=(-32, s * 10, -s * 24), level=1)

    # Curved Sculpted Pharaoh Nemes Headdress draping cheeks onto chest (Gold/Cobalt bands)
    for s in (-1, 1):
        for k in range(6):
            zk = cz + (.35 - k * .095) * sc
            xk = cx + s * (.22 + k * .026 - (k * k * .002)) * sc
            yk = cy + (-.06 - k * .022) * sc
            mat = ACCENT if k % 2 == 0 else TEAM
            w_seg = (.15 + k * .008) * sc
            slab(part, mat, (xk, yk, zk), (w_seg, .24 * sc, .082 * sc),
                 rot=(8, -s * (16 - k * 1.5), -s * 8), chamfer=.02 * sc)

    if include_back_nemes:
        for k in range(6):
            zk = cz + (.36 - k * .090) * sc
            mat = ACCENT if k % 2 == 0 else TEAM
            slab(part, mat, (cx, cy + (.24 + k * .018) * sc, zk),
                 ((.38 + k * .036) * sc, .13 * sc, .078 * sc),
                 rot=(12, 0, 0), chamfer=.02 * sc, level=1)

    # Radiant Cyan Sun Disk Crown cradled in a Gold Crescent Mount with 8 crisp rays
    sz = cz + .61 * sc
    sy = cy - .16 * sc
    for s in (-1, 1):
        slab(part, ACCENT, (cx + s * .14 * sc, sy, sz - .08 * sc),
             (.07 * sc, .08 * sc, .18 * sc), rot=(0, -s * 28, 0), chamfer=.015 * sc)
    part.rod(LAMP, (cx, sy - .04 * sc, sz), (cx, sy + .04 * sc, sz), .155 * sc, 16, .155 * sc)
    part.rod(ACCENT, (cx, sy - .022 * sc, sz), (cx, sy + .05 * sc, sz), .182 * sc, 16, .182 * sc, level=1)
    for k in range(8):
        ang = k * (2 * pi / 8)
        r_out = .31 * sc if k % 2 == 0 else .24 * sc
        p0 = (cx + .15 * sc * cos(ang), sy, sz + .15 * sc * sin(ang))
        p1 = (cx + r_out * cos(ang), sy, sz + r_out * sin(ang))
        part.rod(LAMP, p0, p1, .022 * sc, 6, .005 * sc, level=0)


def build_solar_halo_and_wings(m, parent, cx, cy, cz, sc=1.0, prefix=''):
    """Build sleek Solar Corona Halo (6 beam markers) & razor-sharp 4-feather Falcon Wings."""
    halo_name = f'{prefix}CoronaHalo'
    halo = m.part(halo_name, parent, (cx, cy, cz))

    n_seg = 24
    r_halo = 1.12 * sc
    sw = 2.0 * r_halo * sin(pi / n_seg) * 1.12
    for k in range(n_seg):
        ang = k * (2 * pi / n_seg)
        hx = cx + r_halo * cos(ang)
        hz = cz + r_halo * sin(ang)
        slab(halo, DARK, (hx, cy, hz), (sw, .13 * sc, .13 * sc),
             rot=(0, -ang * 180 / pi + 90.0, 0), chamfer=.02 * sc)
        slab(halo, ACCENT, (cx + (r_halo + .06 * sc) * cos(ang), cy,
                            cz + (r_halo + .06 * sc) * sin(ang)),
             (sw * .92, .11 * sc, .065 * sc), rot=(0, -ang * 180 / pi + 90.0, 0), level=1)
        slab(halo, LAMP, (cx + (r_halo - .055 * sc) * cos(ang), cy,
                          cz + (r_halo - .055 * sc) * sin(ang)),
             (sw * 1.05, .15 * sc, .055 * sc), rot=(0, -ang * 180 / pi + 90.0, 0))

    for s in (-1, 1):
        slab(halo, ACCENT, (cx + s * .21 * sc, cy, cz + (r_halo + .22 * sc)),
             (.13 * sc, .15 * sc, .38 * sc), rot=(0, s * 12, 0),
             chamfer=.03 * sc, taper=(.65, .85))
    orb(halo, LAMP, (cx, cy, cz + r_halo + .02 * sc), .165 * sc, 12)
    halo.rod(ACCENT, (cx, cy - .08 * sc, cz + r_halo + .02 * sc),
             (cx, cy + .08 * sc, cz + r_halo + .02 * sc), .195 * sc, 12, .195 * sc, level=1)

    beam_angles_deg = (90.0, 35.0, 145.0, -18.0, 198.0, 270.0)
    for idx, deg in enumerate(beam_angles_deg, start=1):
        rad = deg * pi / 180.0
        bx = cx + r_halo * cos(rad)
        bz = cz + r_halo * sin(rad)
        if idx in (2, 3, 4, 5):
            halo.rod(ACCENT, (bx, cy - .10 * sc, bz), (bx, cy + .10 * sc, bz),
                     .145 * sc, 10, .145 * sc)
            orb(halo, LAMP, (bx, cy, bz), .105 * sc, 10)
        m.part(f'{prefix}HaloBeamOrigin{idx}', halo, (bx, cy - .16 * sc, bz))

    wings = []
    for s, label in ((-1, 'L'), (1, 'R')):
        w_piv = (cx + s * (r_halo * .90), cy + .05 * sc, cz - .08 * sc)
        wing = m.part(f'{prefix}Wing{label}', parent, w_piv)
        slab(wing, DARK, (w_piv[0] + s * .14 * sc, w_piv[1], w_piv[2]),
             (.30 * sc, .18 * sc, .62 * sc), chamfer=.04 * sc)
        slab(wing, ACCENT, (w_piv[0] + s * .12 * sc, w_piv[1] - .06 * sc, w_piv[2] + .18 * sc),
             (.18 * sc, .08 * sc, .18 * sc), chamfer=.02 * sc, level=1)

        feather_specs = [
            (1.78 * sc, .26 * sc,  35.0,  .28 * sc),
            (1.52 * sc, .23 * sc,  17.0,  .08 * sc),
            (1.24 * sc, .20 * sc,  -3.0, -.10 * sc),
            ( .96 * sc, .18 * sc, -24.0, -.26 * sc),
        ]
        for f_len, f_w, ang_deg, dz_off in feather_specs:
            ar = ang_deg * pi / 180.0
            e_dir = Vector((s * cos(ar), .16, sin(ar))).normalized()
            e_y = Vector((0.0, 1.0, 0.0))
            e_up = e_dir.cross(e_y).normalized()
            if e_up.z < 0:
                e_up = -e_up
            p_root = Vector((w_piv[0] + s * .10 * sc, w_piv[1], w_piv[2] + dz_off))
            p_mid = p_root + e_dir * (f_len * .52)
            oriented_prism(wing, BONE, p_mid, e_up, e_y, e_dir,
                           [(-f_len * .50, f_w, .072 * sc), (f_len * .50, f_w * .24, .028 * sc)],
                           chamfer_ratio=.16)
            oriented_prism(wing, TEAM, p_root + e_dir * (f_len * .16), e_up, e_y, e_dir,
                           [(-f_len * .15, f_w * 1.12, .092 * sc), (f_len * .15, f_w * .88, .080 * sc)],
                           chamfer_ratio=.12, level=1)
            oriented_prism(wing, LAMP, p_mid + e_dir * (.05 * sc), e_up, e_y, e_dir,
                           [(-f_len * .42, f_w * .22, .086 * sc), (f_len * .42, f_w * .10, .042 * sc)],
                           chamfer_ratio=.08)
        wings.append((wing, s))

    return halo, wings


# ---------------------------------------------------------------------------
# 1. Ra Titan Heroic Athletic A-Stance Legs & Full Transform Crouch Rig
# ---------------------------------------------------------------------------

def build_ra_legs(m, pelvis):
    """Build heroic A-stance legs with synchronized fold (Titan->HQ) & deploy (HQ->Titan) crouch!"""
    slab(pelvis, DARK, (0.0, 0.0, 2.30), (.92, .66, .42), chamfer=.10)
    slab(pelvis, BONE, (0.0, -.28, 2.26), (.40, .34, .56), chamfer=.09, taper=(.72, .78))
    slab(pelvis, TEAM, (0.0, -.40, 2.12), (.26, .16, .28), chamfer=.04, level=1)
    slab(pelvis, ACCENT, (0.0, -.42, 2.40), (.28, .12, .10), chamfer=.02, level=1)

    slab(pelvis, TEAM, (0.0, .38, 2.02), (.68, .16, .80), rot=(10, 0, 0),
         chamfer=.08, taper=(1.18, .90))
    slab(pelvis, ACCENT, (0.0, .44, 1.66), (.78, .10, .12), rot=(10, 0, 0), chamfer=.02, level=1)

    for s in (-1, 1):
        slab(pelvis, BONE, (s * .60, -.04, 2.18), (.26, .70, .68),
             rot=(0, -s * 18, 0), chamfer=.09, taper=(.86, .90))
        slab(pelvis, ACCENT, (s * .68, -.04, 2.44), (.16, .58, .18),
             rot=(0, -s * 18, 0), chamfer=.03, level=1)
        slab(pelvis, TEAM, (s * .64, -.04, 1.92), (.18, .54, .22),
             rot=(0, -s * 18, 0), chamfer=.03, level=1)

    for s, label, phase in ((-1, 'L', 0.0), (1, 'R', .5)):
        hx = s * .48
        kx = s * .56
        fx = s * .63

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.20))
        hip.rod(DARK, (hx, 0.0, 2.20), (kx, -.04, 1.24), .22, 10, .20)
        p_th = Vector(((hx + kx) * .5, -.02, 1.72))
        slab(hip, BONE, (p_th.x + s * .02, -.05, 1.74), (.50, .58, .92),
             rot=(2, -s * 5, 0), chamfer=.12, taper=(.86, .88))
        slab(hip, TEAM, (p_th.x + s * .24, -.02, 1.72), (.14, .38, .56),
             rot=(2, -s * 5, 0), chamfer=.04, level=1)
        slab(hip, ACCENT, (p_th.x, -.32, 1.96), (.28, .08, .14),
             rot=(2, -s * 5, 0), chamfer=.02, level=0)

        knee = m.part('Knee' + label, hip, (kx, -.04, 1.24))
        knee.rod(DARK, (kx - .22, -.02, 1.24), (kx + .22, -.02, 1.24), .21, 10, .21)
        slab(knee, TEAM, (kx, -.30, 1.26), (.40, .26, .48), chamfer=.08, taper=(.78, .86))
        slab(knee, ACCENT, (kx, -.35, 1.04), (.28, .14, .16), chamfer=.03, level=1)

        knee.rod(DARK, (kx, 0.0, 1.20), (fx, .02, .24), .21, 10, .19)
        p_sh = Vector(((kx + fx) * .5, -.01, .72))
        slab(knee, BONE, (p_sh.x + s * .02, -.02, .72), (.50, .58, .92),
             rot=(-2, -s * 4, 0), chamfer=.12, taper=(.84, .88))
        slab(knee, ACCENT, (p_sh.x, -.28, .86), (.30, .12, .28), chamfer=.04, level=1)
        slab(knee, TEAM, (p_sh.x + s * .22, .08, .66), (.16, .38, .56), chamfer=.04, level=1)
        slab(knee, BONE, (fx, -.02, .34), (.54, .56, .24), chamfer=.07, taper=(1.08, 1.06), level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .24))
        f_yaw = -s * 10.0
        slab(foot, BONE, (fx, -.06, .18), (.52, .64, .24), rot=(0, 0, f_yaw), chamfer=.07)
        slab(foot, DARK, (fx, .20, .10), (.42, .36, .20), rot=(0, 0, f_yaw), chamfer=.04)
        for tx_o, ty_l, tw in ((0.0, -.46, .19), (-.20, -.38, .15), (.20, -.38, .15)):
            slab(foot, DARK, (fx + tx_o, ty_l, .09), (tw, .40, .18),
                 rot=(0, 0, f_yaw), chamfer=.04)
            slab(foot, TEAM if tx_o == 0.0 else BONE, (fx + tx_o, ty_l + .04, .15),
                 (tw * .84, .28, .09), rot=(0, 0, f_yaw), chamfer=.02, level=1)

        # Walking stride in 'move_loop'
        if phase == 0.0:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, -24), (.50, 0), (.75, 22), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 22), (.50, 8), (.75, 34), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, 4), (.50, -4), (.75, -16), (1, -4)])
        else:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, 22), (.50, 0), (.75, -24), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 34), (.50, 8), (.75, 22), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, -16), (.50, -4), (.75, 4), (1, -4)])

        # FULL TRANSFORM: 'fold' (Titan -> Commander compact crouch; feet stay flat at z=0!)
        # Sum of angles (-68 + 118 - 50 = 0°) keeps foot soles strictly level with ground!
        hip.motion('fold', 'rx', [(0.00, 0.0), (.18, -14.0), (.72, -68.0), (1.00, -68.0)])
        knee.motion('fold', 'rx', [(0.00, 0.0), (.18, 26.0), (.72, 118.0), (1.00, 118.0)])
        foot.motion('fold', 'rx', [(0.00, 0.0), (.18, -12.0), (.72, -50.0), (1.00, -50.0)])

        # FULL TRANSFORM: 'deploy' (Commander -> Titan heroic stand-up rise!)
        hip.motion('deploy', 'rx', [(0.00, -68.0), (.22, -64.0), (.76, -4.0), (1.00, 0.0)])
        knee.motion('deploy', 'rx', [(0.00, 118.0), (.22, 112.0), (.76, 8.0), (1.00, 0.0)])
        foot.motion('deploy', 'rx', [(0.00, -50.0), (.22, -48.0), (.76, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Ra Titan Upper Body, Flared Pauldrons, StaffPivot Weapon, Shield & Wings
# ---------------------------------------------------------------------------

def build_ra_upper_body(m, pelvis):
    """Build heroic V-taper Torso, Pharaoh Head, StaffPivot Solar Staff, Shield, Halo & Wings."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.48))

    # 1. Cinched Segmented Abdomen & Broad Multi-Layered Heroic Chest
    slab(torso, DARK, (0.0, 0.0, 2.74), (.72, .56, .56), chamfer=.08)
    for k in range(3):
        slab(torso, TEAM, (0.0, -.26, 2.56 + k * .14), (.42 + k * .08, .16, .10),
             chamfer=.03, level=1)
    slab(torso, DARK, (0.0, .02, 3.38), (1.30, .86, .84), chamfer=.16)
    slab(torso, BONE, (0.0, -.04, 3.42), (1.44, .92, .88), chamfer=.18, taper=(1.14, .92))
    slab(torso, TEAM, (0.0, -.02, 3.80), (1.26, .78, .22), chamfer=.10, level=1)
    for s in (-1, 1):
        slab(torso, BONE, (s * .42, -.38, 3.46), (.52, .26, .48),
             rot=(-8, -s * 12, -s * 14), chamfer=.08)
        slab(torso, ACCENT, (s * .46, -.48, 3.48), (.34, .10, .12),
             rot=(-8, -s * 12, -s * 14), chamfer=.02, level=1)
        slab(torso, DARK, (s * .46, -.47, 3.34), (.30, .10, .10),
             rot=(-8, -s * 12, -s * 14), level=1)
        slab(torso, BONE, (s * .34, -.06, 3.92), (.26, .52, .22),
             rot=(0, -s * 18, 0), chamfer=.05, level=1)

    torso.rod(DARK, (0.0, -.42, 3.38), (0.0, -.54, 3.38), .27, 14, .25)
    torso.rod(ACCENT, (0.0, -.48, 3.38), (0.0, -.56, 3.38), .24, 14, .22, level=1)
    orb(torso, LAMP, (0.0, -.55, 3.38), .19, 12)

    slab(torso, BONE, (0.0, .64, 3.40), (.96, .50, .94), chamfer=.12, taper=(.88, .92))
    slab(torso, ACCENT, (0.0, .86, 3.52), (.58, .10, .38), chamfer=.04, level=1)
    for s in (-1, 1):
        torso.rod(DARK, (s * .28, .68, 3.04), (s * .34, .88, 2.72), .19, 10, .15)
        torso.rod(LAMP, (s * .33, .86, 2.76), (s * .35, .90, 2.69), .11, 8, .08, level=0)

    # 2. Sculpted Falcon Pharaoh Head (tucks slightly in 'fold' -> locks upright in 'deploy')
    head = m.part('Head', torso, (0.0, 0.0, 3.90))
    head.rod(DARK, (0.0, 0.0, 3.80), (0.0, 0.0, 4.04), .18, 10, .16)
    build_ra_pharaoh_head(head, 0.0, -.02, 4.04, sc=1.02, include_back_nemes=True)
    waves(head, 'idle_loop', 'rz', 6.0)
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])

    # 3. Back Solar Corona Halo & Razor-Sharp 4-Feather Falcon Wings
    halo, wings = build_solar_halo_and_wings(m, torso, 0.0, .76, 4.44, sc=1.04, prefix='')
    waves(halo, 'idle_loop', 'z', .032)
    halo.motion('skill_2', 'z', [(0.00, 0.0), (.18, .30), (.78, .34), (1.00, 0.0)])
    # Transform: fold drops Halo tight behind shoulders; deploy rises Halo into radiant arch!
    halo.motion('fold', 'z', [(0.00, 0.0), (.22, -.04), (.82, -.34), (1.00, -.34)])
    halo.motion('deploy', 'z', [(0.00, -.34), (.24, -.30), (.80, .06), (1.00, 0.0)])

    for wing, s in wings:
        waves(wing, 'idle_loop', 'rz', s * 4.0)
        waves(wing, 'move_loop', 'rz', s * 6.0, cycles=2)
        wing.motion('skill_1', 'rz', [(0.00, 0.0), (.25, -s * 18.0), (.75, -s * 14.0), (1.00, 0.0)])
        wing.motion('skill_2', 'rz', [(0.00, 0.0), (.16, -s * 28.0), (.82, -s * 26.0), (1.00, 0.0)])
        # Transform: fold sweeps wings tightly backward (+s*54°); deploy spreads wings wide!
        wing.motion('fold', 'rz', [(0.00, 0.0), (.20, s * 10.0), (.80, s * 54.0), (1.00, s * 54.0)])
        wing.motion('deploy', 'rz', [(0.00, s * 54.0), (.22, s * 48.0), (.78, -s * 8.0), (1.00, 0.0)])

    # 4. RIGHT ARM (-X = character's right) + INDEPENDENT 'StaffPivot' SOLAR FALCON STAFF
    sh_r = (-.98, 0.0, 3.66)
    arm_r = m.part('ArmR', torso, sh_r)
    slab(arm_r, BONE, (-1.14, 0.0, 3.78), (.76, .82, .48), rot=(0, 18, 0), chamfer=.12, taper=(.88, .90))
    slab(arm_r, TEAM, (-1.30, 0.0, 3.58), (.56, .78, .22), rot=(0, 26, 0), chamfer=.06)
    slab(arm_r, ACCENT, (-1.06, 0.0, 3.98), (.46, .62, .12), rot=(0, 14, 0), chamfer=.03, level=1)
    arm_r.rod(ACCENT, (-1.00, -.38, 3.58), (-1.00, -.49, 3.58), .18, 12, .16)
    arm_r.rod(DARK, (-1.00, -.40, 3.58), (-1.00, -.51, 3.58), .11, 10, .10, level=1)

    arm_r.rod(DARK, (-1.08, 0.0, 3.56), (-1.26, -.08, 2.96), .17, 10, .16)
    slab(arm_r, BONE, (-1.18, -.04, 3.26), (.36, .40, .56), rot=(8, 14, 0), chamfer=.07)
    arm_r.rod(DARK, (-1.26, -.08, 2.96), (-1.40, -.36, 2.54), .16, 10, .14)
    slab(arm_r, BONE, (-1.33, -.22, 2.74), (.36, .38, .52), rot=(32, 16, 0), chamfer=.07)
    slab(arm_r, TEAM, (-1.42, -.24, 2.74), (.14, .28, .36), rot=(32, 16, 0), level=1)
    orb(arm_r, DARK, (-1.42, -.40, 2.52), .14, 8)

    sx, sy, sz_grip = -1.48, -.44, 2.52
    staff = m.part('StaffPivot', arm_r, (sx, sy, sz_grip))

    staff.rod(DARK, (sx, sy, .30), (sx, sy, 2.96), .058, 10, .058)
    staff.rod(LAMP, (sx, sy, 1.06), (sx, sy, 1.26), .064, 8, .064, level=0)
    staff.rod(ACCENT, (sx, sy, .18), (sx, sy, .44), .092, 8, .042)
    staff.rod(ACCENT, (sx, sy, 2.16), (sx - .20, sy - .08, 2.34), .042, 6, .038)
    staff.rod(ACCENT, (sx - .20, sy - .08, 2.34), (sx - .20, sy - .08, 2.74), .042, 6, .038)
    staff.rod(ACCENT, (sx - .20, sy - .08, 2.74), (sx, sy, 2.90), .042, 6, .038)
    staff.rod(ACCENT, (sx, sy, 2.86), (sx, sy, 3.16), .12, 10, .16)
    staff.rod(LAMP, (sx, sy - .09, 3.02), (sx, sy - .15, 3.02), .058, 8, .058, level=1)
    staff.rod(LAMP, (sx, sy, 3.18), (sx, sy, 3.60), .155, 12, .155)
    staff.rod(DARK, (sx, sy, 3.14), (sx, sy, 3.22), .19, 10, .19)
    staff.rod(DARK, (sx, sy, 3.56), (sx, sy, 3.64), .19, 10, .19)
    for s_p in (-1, 1):
        slab(staff, BONE, (sx, sy + s_p * .18, 3.74), (.16, .15, 1.18),
             chamfer=.04, taper=(.68, .62))
        slab(staff, DARK, (sx, sy + s_p * .11, 3.84), (.10, .06, .88), level=1)
        slab(staff, LAMP, (sx, sy + s_p * .08, 3.88), (.05, .03, .78), level=0)
        for k in range(4):
            slab(staff, STEEL, (sx, sy + s_p * .065, 3.66 + k * .15),
                 (.07, .05, .04), level=0)

    m.part('GroundMuzzle', staff, (sx, sy, 4.38))
    m.part('AirMuzzle', staff, (sx, sy, 4.38))
    m.part('SolarFlareOrigin', staff, (sx, sy, 3.92))

    # 5. LEFT ARM (+X = character's left) + SCULPTED AEGIS SOLAR KITE SHIELD
    sh_l = (.98, 0.0, 3.66)
    arm_l = m.part('ArmL', torso, sh_l)
    slab(arm_l, BONE, (1.14, 0.0, 3.78), (.76, .82, .48), rot=(0, -18, 0), chamfer=.12, taper=(.88, .90))
    slab(arm_l, TEAM, (1.30, 0.0, 3.58), (.56, .78, .22), rot=(0, -26, 0), chamfer=.06)
    slab(arm_l, ACCENT, (1.06, 0.0, 3.98), (.46, .62, .12), rot=(0, -14, 0), chamfer=.03, level=1)
    arm_l.rod(ACCENT, (1.00, -.38, 3.58), (1.00, -.49, 3.58), .18, 12, .16)
    arm_l.rod(DARK, (1.00, -.40, 3.58), (1.00, -.51, 3.58), .11, 10, .10, level=1)

    arm_l.rod(DARK, (1.08, 0.0, 3.56), (1.24, -.06, 2.96), .17, 10, .16)
    slab(arm_l, BONE, (1.18, -.03, 3.26), (.36, .40, .56), rot=(8, -14, 0), chamfer=.07)
    arm_l.rod(DARK, (1.24, -.06, 2.96), (1.30, -.26, 2.46), .16, 10, .14)
    slab(arm_l, BONE, (1.27, -.16, 2.70), (.36, .38, .52), rot=(18, -10, 0), chamfer=.07)
    orb(arm_l, DARK, (1.30, -.28, 2.40), .14, 8)

    shx, shy, shz = 1.54, -.22, 2.66
    syaw = 22.0
    slab(arm_l, DARK, (shx - .04, shy, shz), (.12, .86, 1.52),
         rot=(0, 0, syaw), chamfer=.16, taper=(.84, .64))
    slab(arm_l, BONE, (shx + .03, shy, shz), (.14, .82, 1.44),
         rot=(0, 0, syaw), chamfer=.16, taper=(.84, .62))
    slab(arm_l, TEAM, (shx + .07, shy, shz), (.10, .62, 1.22),
         rot=(0, 0, syaw), chamfer=.12, taper=(.80, .60), level=1)
    slab(arm_l, ACCENT, (shx + .06, shy, shz + .70), (.13, .38, .24),
         rot=(0, 0, syaw), chamfer=.05, taper=(.56, .56))
    slab(arm_l, ACCENT, (shx + .06, shy, shz - .70), (.13, .32, .26),
         rot=(0, 0, syaw), chamfer=.05, taper=(.46, .46))
    slab(arm_l, ACCENT, (shx + .12, shy, shz), (.14, .32, .36),
         rot=(0, 0, syaw), chamfer=.08)
    slab(arm_l, LAMP, (shx + .11, shy, shz + .38), (.035, .07, .46), rot=(0, 0, syaw), level=0)
    slab(arm_l, LAMP, (shx + .11, shy, shz - .38), (.035, .07, .46), rot=(0, 0, syaw), level=0)

    # --- Combat, Stride, Skill & Full Commander Transform Arm Animations ---
    waves(arm_r, 'idle_loop', 'rx', 2.5)
    waves(arm_l, 'idle_loop', 'rx', -2.5)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 14), (.50, 0), (.75, -14), (1, 0)])
    staff.motion('move_loop', 'rx', [(0, 10), (.25, -4), (.50, 10), (.75, 22), (1, 10)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -14), (.50, 0), (.75, 14), (1, 0)])

    # BASIC GROUND ATTACK (Staff TIP points +86° straight forward -Y!)
    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.18, -32.0), (.56, -32.0), (.82, -10.0), (1.00, 0.0)])
    staff.motion('fire_ground', 'rx', [(0.00, 0.0), (.18, 118.0), (.44, 118.0), (.56, 108.0), (.82, 34.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.20, -24.0), (.74, -20.0), (1.00, 0.0)])

    # BASIC AIR ATTACK (Staff TIP points +48° skyward!)
    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.18, -48.0), (.56, -48.0), (.82, -14.0), (1.00, 0.0)])
    staff.motion('fire_air', 'rx', [(0.00, 0.0), (.18, 96.0), (.48, 96.0), (.58, 86.0), (.82, 26.0), (1.00, 0.0)])
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -34.0), (.74, -28.0), (1.00, 0.0)])

    # SKILL 1 — SOLAR FLARE (charges overhead, then thrusts TIP +84° forward!)
    arm_r.motion('skill_1', 'rx', [(0.00, 0.0), (.26, -50.0), (.40, -48.0), (.56, -28.0), (.80, -26.0), (1.00, 0.0)])
    staff.motion('skill_1', 'rx', [(0.00, 0.0), (.26, 48.0), (.40, 48.0), (.56, 112.0), (.78, 110.0), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.26, -34.0), (.72, -26.0), (1.00, 0.0)])

    # SKILL 2 — CORONA HALO
    arm_r.motion('skill_2', 'ry', [(0.00, 0.0), (.20, 22.0), (.80, 20.0), (1.00, 0.0)])
    staff.motion('skill_2', 'rx', [(0.00, 0.0), (.20, 22.0), (.80, 20.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.18, -46.0), (.82, -44.0), (1.00, 0.0)])

    # FULL TRANSFORM: 'fold' (Titan -> Commander compact fortress lock!)
    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -8.0), (.78, -22.0), (1.00, -22.0)])
    staff.motion('fold', 'rx', [(0.00, 0.0), (.22, 8.0), (.78, 22.0), (1.00, 22.0)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -12.0), (.78, -42.0), (1.00, -42.0)])

    # FULL TRANSFORM: 'deploy' (Commander -> Titan heroic deployment!)
    arm_r.motion('deploy', 'rx', [(0.00, -22.0), (.24, -20.0), (.78, -4.0), (1.00, 0.0)])
    staff.motion('deploy', 'rx', [(0.00, 22.0), (.24, 20.0), (.78, 4.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -42.0), (.24, -38.0), (.78, -6.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Ra Titan Assembly
# ---------------------------------------------------------------------------

def build_ra_titan(lod):
    m = Model('RaTitan', 61, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.30))

    build_ra_legs(m, pelvis)
    build_ra_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .032)
    waves(pelvis, 'move_loop', 'z', .058, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.28, .08), (.58, -.06), (1.00, 0.0)])
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.20, -.08), (.80, -.08), (1.00, 0.0)])

    # FULL TRANSFORM Pelvis Drop/Rise (-1.08m synchronized with Hip/Knee/Foot crouch!)
    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.18), (.72, -1.08), (1.00, -1.08)])
    pelvis.motion('deploy', 'z', [(0.00, -1.08), (.22, -1.02), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='ra',
        build_fn=build_ra_titan,
        theme=RA_THEME,
        accent_cfg=RA_GOLD,
        ref_image=REF_IMAGE,
        light_scale=3.2,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )