"""Standalone Mounted Cavalry Titan: 14B. Guan Yu — Mounted on Red Hare (Chiến Mã Xích Thố).
Strictly aligned to '14B. RED HARE' & '14. GUAN YU — MOUNTED' turnaround & hero showcase sheets.
Exports directly to 'game/assets/robots/guan_yu_mounted/guan_yu_mounted_lod{0,1,2}.glb'
matching JSON mount_config.mount_model_path!
Key Posture, Rein & Cavalry Glaive Upgrades:
  - Authentic Master-Horseman Seated Posture:
      * Rider hips/thighs straddle cleanly OUTSIDE Red Hare's armored barrel (±0.48 -> ±0.68m)
        with boots resting flush atop gilded stirrups (z = 1.23m) and a gilded lamellar front
        tasset bridging the waist-to-saddle seam.
      * Dynamic rider balance ('RiderPelvis.rx'): leans forward +6° at gallop, +10° during
        'skill_1' blitz dash, and counter-leans +18° into Red Hare's neck when the steed
        rears up -28° in 'skill_2' (Xích Thố Liệt Địa)!
  - Connected Reins & Symmetrical Left Rein Arm:
      * Balanced left upper/forearm lengths (~0.55m each) placing the left fist cleanly at
        (0.64, -0.64, 3.10) with twin curved dark-steel reins running seamlessly from Red Hare's
        bridle bit rings (±0.16, -2.26, 2.94) straight into the rider's left gauntlet!
  - Commanding Cavalry Diagonal Guandao Stance (Frame 0, idle & combat):
      * Electrified single-edged Green Dragon Crescent Blade held at a bold forward-upward
        cavalry angle (e_gl = (-0.24, -0.58, 0.778), ~39° forward) with the dragon's crest on
        top, razor plasma cutting edge facing downward-forward, and a collinear 5-finger fist!
      * Cleared rear butt (z = 1.41m) never clips horse barding or floor, with re-tuned
        'fire_ground', 'skill_1' (Quá Ngũ Quan Trảm) & 360° 'skill_2' (Xích Thố Liệt Địa)!
Uses shared modules from unit_core.py + Guan Yu parts from titan_guan_yu.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.96m mounted crown, ~5.04m glaive tip).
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
from titan_guan_yu import (
    GUAN_THEME, GUAN_PLASMA,
    ribbon_wave, _ribbon_strip,
    build_dragon_head, build_guandao_glaive,
    build_guan_yu_head, build_guan_yu_pauldron,
    build_guan_yu_arm_segments, build_sculpted_fist,
    build_guan_yu_torso_core,
)

REF_IMAGE = 'Gemini_Generated_Image_85528676491de88b.png'

# Dedicated Mounted Skill Clips matching mounted_skill_1 & mounted_skill_2
EXTRA_CLIPS = {
    'skill_1': (236, 44),   # Quá Ngũ Quan Trảm: Red Hare blitz dash + horizontal glaive sweep!
    'skill_2': (288, 52),   # Xích Thố Liệt Địa: Red Hare rears up & stomps + 360° whirlwind!
}

# Exact shared rider left-fist rein anchor point (connects horse bridle -> rider left gauntlet!)
REIN_HAND_PT = Vector((.64, -.64, 3.10))


# ---------------------------------------------------------------------------
# Helpers: Mechanical Equine Limb Segment & Collinear Diagonal Glaive Fist
# ---------------------------------------------------------------------------

def _horse_limb_seg(part, p0, p1, r_core, w_arm, d_arm, mat=BONE, level=2):
    """Build one clean right-handed armored mechanical leg bone between p0 and p1."""
    v = p1 - p0
    l = v.length
    e3 = v.normalized()
    e1 = Vector((1.0, 0.0, 0.0))
    e2 = e3.cross(e1).normalized()  # Strictly right-handed: e1 × e2 == +e3!
    part.rod(DARK, tuple(p0), tuple(p1), r_core, 10, r_core * .88)
    oriented_prism(part, mat, (p0 + p1) * .5, e1, e2, e3,
                   [(-l * .42, w_arm, d_arm), (l * .42, w_arm * .84, d_arm * .84)],
                   chamfer_ratio=.18, level=level)


def build_diagonal_grip_fist(part, p_grip, e_gl, edge_hint, sc=1.0):
    """Build a sculpted 5-finger right War Saint gauntlet wrapped strictly perpendicular to e_gl!"""
    e3 = e_gl.normalized()
    raw_ed = Vector(edge_hint)
    e_edge = (raw_ed - raw_ed.dot(e3) * e3).normalized()
    e_flat = e_edge.cross(e3).normalized()  # +e_flat points OUTWARD (-X), e_flat × e_edge == +e3!

    oriented_prism(part, DARK, p_grip + e_flat * (.018 * sc), e_flat, e_edge, e3,
                   [(-.086 * sc, .142 * sc, .156 * sc), (.086 * sc, .142 * sc, .156 * sc)],
                   chamfer_ratio=.22)
    oriented_prism(part, BONE, p_grip + e_flat * (.062 * sc), e_flat, e_edge, e3,
                   [(-.076 * sc, .060 * sc, .138 * sc), (.076 * sc, .060 * sc, .138 * sc)],
                   chamfer_ratio=.20)
    for k in range(4):
        sf = (-.058 + k * .038) * sc
        oriented_prism(part, DARK, p_grip + e3 * sf - e_flat * (.058 * sc), e_flat, e_edge, e3,
                       [(-.016 * sc, .050 * sc, .146 * sc), (.016 * sc, .050 * sc, .146 * sc)],
                       chamfer_ratio=.18)
        oriented_prism(part, STEEL, p_grip + e3 * sf + e_edge * (.062 * sc), e_flat, e_edge, e3,
                       [(-.014 * sc, .098 * sc, .042 * sc), (.014 * sc, .098 * sc, .042 * sc)],
                       chamfer_ratio=.14, level=1)
    # Opposing armored thumb locking over upper-inner side of the diagonal shaft
    oriented_prism(part, BONE, p_grip + e3 * (.068 * sc) - e_edge * (.062 * sc), e_flat, e_edge, e3,
                   [(-.048 * sc, .054 * sc, .046 * sc), (.048 * sc, .046 * sc, .040 * sc)],
                   chamfer_ratio=.18)


# ---------------------------------------------------------------------------
# 1. Red Hare Mecha Steed: Armored Barrel, Horned Head, Reins, Mane/Tail & 4 Legs
# ---------------------------------------------------------------------------

def build_red_hare_steed(m, horse_root):
    """Build Red Hare (14B) War Saint Mecha Steed with 4 articulated gallop legs & rearing rig."""
    # 1. Muscular Equine Barrel, Dragon Chestplate, Gilded Scale Barding & Twin Hind Boosters
    slab(horse_root, DARK, (0.0, .02, 2.04), (.92, 2.40, .80), chamfer=.18)
    slab(horse_root, BONE, (0.0, .02, 2.08), (1.02, 2.52, .88), chamfer=.24, taper=(.94, .92))
    slab(horse_root, BONE, (0.0, -1.16, 2.04), (.96, .66, .88), rot=(12, 0, 0),
         chamfer=.20, taper=(.84, .88))
    slab(horse_root, BONE, (0.0, 1.06, 2.10), (1.02, .78, .86), rot=(-10, 0, 0),
         chamfer=.22, taper=(.88, .88))

    # Iconic Golden Roaring Dragon Head Breastplate + Glowing Cyan Core + Front Drape
    build_dragon_head(horse_root, (0.0, -1.46, 2.12), forward_dir=(0.0, -1.0, -.10),
                      up_dir=(0.0, 0.0, 1.0), sc=.74, mat_main=SILVER, mat_horn=SILVER, open_jaw=True)
    horse_root.rod(DARK,   (0.0, -1.44, 1.82), (0.0, -1.56, 1.82), .22, 14, .20)
    horse_root.rod(SILVER, (0.0, -1.48, 1.82), (0.0, -1.58, 1.82), .18, 14, .16, level=1)
    orb(horse_root, LAMP,  (0.0, -1.57, 1.82), .13, 12)
    slab(horse_root, TEAM,   (0.0, -1.48, 1.44), (.44, .065, .64), rot=(-10, 0, 0),
         chamfer=.03, taper=(.78, .86))
    slab(horse_root, SILVER, (0.0, -1.53, 1.15), (.38, .072, .07), rot=(-10, 0, 0),
         chamfer=.02, level=1)

    # Armored Saddle Cradle, High Cantle Backrest & Aligned Gilded Stirrups (seat z = 2.63m)
    slab(horse_root, DARK,   (0.0, .06, 2.50), (.82, 1.16, .22), chamfer=.08)
    slab(horse_root, TEAM,   (0.0, .04, 2.56), (.72, .92, .14), chamfer=.06)
    slab(horse_root, BONE,   (0.0, .56, 2.74), (.82, .24, .42), rot=(-18, 0, 0), chamfer=.08)
    slab(horse_root, BONE,   (0.0, -.52, 2.68), (.76, .20, .30), rot=(16, 0, 0), chamfer=.06)
    horse_root.rod(SILVER, (0.0, -.56, 2.78), (0.0, -.56, 2.94), .055, 8, .048, level=1)

    for s in (-1, 1):
        # Front shoulder scale barding & royal-blue/gold fringes
        slab(horse_root, BONE, (s * .56, -.86, 1.88), (.15, .84, .74),
             rot=(0, -s * 14, 0), chamfer=.06)
        slab(horse_root, SILVER, (s * .62, -.86, 2.18), (.11, .76, .12),
             rot=(0, -s * 14, 0), chamfer=.03, level=1)
        slab(horse_root, TEAM, (s * .64, -.86, 1.46), (.09, .76, .18),
             rot=(0, -s * 14, 0), chamfer=.025)
        for dy_f in (-.24, 0.0, .24):
            slab(horse_root, TEAM, (s * .64, -.86 + dy_f, 1.24), (.06, .18, .32),
                 rot=(0, -s * 12, 0), chamfer=.02, level=1)
        slab(horse_root, LAMP, (s * .53, -1.10, 1.98), (.04, .44, .05),
             rot=(14, 0, -s * 14), level=0)

        # Hind haunch scale barding + Twin Angled Jet Boost Thrusters (2x2)
        slab(horse_root, BONE, (s * .58, .96, 1.90), (.15, .90, .72),
             rot=(0, -s * 14, 0), chamfer=.06)
        slab(horse_root, TEAM, (s * .65, .96, 1.48), (.09, .80, .16),
             rot=(0, -s * 14, 0), chamfer=.025)
        for dz_b, dy_b in ((.14, .00), (-.04, .08)):
            p_b0 = (s * .60, .68 + dy_b, 2.24 + dz_b)
            p_b1 = (s * .74, 1.22 + dy_b, 2.04 + dz_b)
            horse_root.rod(DARK, p_b0, p_b1, .115, 10, .135)
            horse_root.rod(SILVER, tuple(Vector(p_b0).lerp(Vector(p_b1), .78)),
                           p_b1, .142, 10, .138, level=1)
            horse_root.rod(LAMP, tuple(Vector(p_b0).lerp(Vector(p_b1), .90)),
                           tuple(Vector(p_b1) + Vector((s * .03, .08, -.03))),
                           .088, 8, .052, level=0)

        # Stirrup strap & gilded footplate aligned DIRECTLY under Guan Yu's armored boot sole!
        horse_root.rod(DARK, (s * .56, -.12, 2.46), (s * .68, -.18, 1.24), .028, 6, .028, level=1)
        slab(horse_root, SILVER, (s * .68, -.20, 1.23), (.22, .26, .055), chamfer=.015, level=1)

    m.part('RedHareBoostOrigin', horse_root, (0.0, 1.38, 2.16))

    # 2. Articulated Armored Neck, Horned Dragon-Horse Head & Flowing Cyan Plasma Mane
    neck = m.part('HorseNeck', horse_root, (0.0, -1.16, 2.26))
    neck_pts = [
        (0.0, -1.18, 2.34, .64, .56, .30),
        (0.0, -1.34, 2.60, .58, .52, .28),
        (0.0, -1.50, 2.86, .52, .48, .26),
        (0.0, -1.66, 3.12, .46, .44, .26),
        (0.0, -1.80, 3.36, .40, .40, .24),
    ]
    for nx, ny, nz, nw, nd, nh in neck_pts:
        slab(neck, DARK,   (nx, ny, nz), (nw * .88, nd * .88, nh), rot=(-32, 0, 0), chamfer=.08)
        slab(neck, BONE,   (nx, ny - .04, nz), (nw, nd * .82, nh * .86), rot=(-32, 0, 0), chamfer=.09)
        slab(neck, SILVER, (nx, ny - .14, nz - .04), (nw * .92, .12, .04),
             rot=(-32, 0, 0), chamfer=.012, level=1)

    for k in range(6):
        frac = k / 5.0
        p_m0 = Vector((0.0, -1.82 + frac * .70, 3.48 - frac * 1.02))
        p_m1 = p_m0 + Vector((0.0, .38 + .08 * sin(frac * pi), .18 - .06 * frac))
        p_m2 = p_m1 + Vector((0.0, .36, -.10))
        _ribbon_strip(neck, ACCENT, p_m0, p_m1, .24, .18, Vector((0, 0, 1)), sc=1.0)
        _ribbon_strip(neck, ACCENT, p_m1, p_m2, .18, .02, Vector((0, 0, 1)), sc=1.0, ov=.01)
        neck.rod(LAMP, tuple(p_m0), tuple(p_m1), .022, 5, .016, level=0)
        neck.rod(LAMP, tuple(p_m1), tuple(p_m2), .016, 5, .006, level=0)

    h_head = m.part('HorseHead', neck, (0.0, -1.84, 3.42))
    p_sk0 = Vector((0.0, -1.82, 3.42))
    p_muz = Vector((0.0, -2.44, 2.86))
    v_hd = p_muz - p_sk0
    e_h3 = v_hd.normalized()
    e_h1 = Vector((1.0, 0.0, 0.0))
    e_h2 = e_h3.cross(e_h1).normalized()
    oriented_prism(h_head, BONE, (p_sk0 + p_muz) * .5, e_h1, e_h2, e_h3,
                   [(-v_hd.length * .50, .42, .42), (v_hd.length * .10, .34, .34),
                    ( v_hd.length * .50, .24, .22)], chamfer_ratio=.18)
    slab(h_head, DARK,   (0.0, -2.40, 2.84), (.26, .20, .18), rot=(38, 0, 0), chamfer=.05)
    slab(h_head, SILVER, (0.0, -2.06, 3.36), (.22, .10, .38), rot=(42, 0, 0),
         chamfer=.03, taper=(.56, .78))
    orb(h_head, LAMP, (0.0, -2.14, 3.38), .058, 10)
    for s in (-1, 1):
        slab(h_head, LAMP, (s * .17, -2.08, 3.24), (.06, .15, .065),
             rot=(26, s * 14, -s * 18), chamfer=.014)
        h_head.rod(SILVER, (s * .11, -1.94, 3.50), (s * .18, -1.80, 3.84), .042, 8, .026)
        h_head.rod(SILVER, (s * .18, -1.80, 3.84), (s * .22, -1.66, 4.04), .026, 6, .009)
        h_head.rod(SILVER, (s * .18, -1.80, 3.84), (s * .14, -1.92, 3.96), .020, 5, .007, level=1)
        h_head.rod(BONE,   (s * .18, -1.78, 3.46), (s * .22, -1.72, 3.74), .052, 6, .012)
        orb(h_head, SILVER, (s * .16, -2.26, 2.94), .048, 8, level=1)

    # TWIN CURVED REINS RUNNING SEAMLESSLY FROM BRIDLE BIT RINGS STRAIGHT INTO LEFT FIST!
    rh = tuple(REIN_HAND_PT)
    # Left (+X) rein draping cleanly along left side of neck straight into Guan Yu's left fist
    for a, b in (((.16, -2.26, 2.94), (.40, -1.46, 2.86)),
                 ((.40, -1.46, 2.86), rh)):
        horse_root.rod(DARK, a, b, .020, 6, .020, level=1)
    # Right (-X) rein curving cleanly around right side of neck, above withers, into left fist!
    for a, b in (((-.16, -2.26, 2.94), (-.36, -1.46, 2.82)),
                 ((-.36, -1.46, 2.82), ( .08, -.78,  2.90)),
                 (( .08, -.78,  2.90), rh)):
        horse_root.rod(DARK, a, b, .020, 6, .020, level=1)

    waves(neck, 'idle_loop', 'rx', 2.2)
    waves(neck, 'move_loop', 'rx', 7.5, cycles=2)
    neck.motion('skill_1', 'rx', [(0.00, 0.0), (.16, 14.0), (.82, 14.0), (1.00, 0.0)])
    neck.motion('skill_2', 'rx', [(0.00, 0.0), (.24, 18.0), (.48, -10.0), (1.00, 0.0)])

    # 3. Lush 3-Segment Continuously Waving Translucent Cyan Plasma Horse Tail ('HorseTail1..3')
    t0 = Vector((0.0, 1.44, 2.26))
    t1 = Vector((0.0, 1.98, 2.40))
    t2 = Vector((0.0, 2.46, 2.02))
    t3 = Vector((0.0, 2.86, 1.48))
    ht1 = m.part('HorseTail1', horse_root, tuple(t0))
    _ribbon_strip(ht1, ACCENT, t0, t1, .34, .42, Vector((0, 0, 1)), sc=1.0)
    ht1.rod(LAMP, tuple(t0), tuple(t1), .036, 6, .028, level=1)
    ht2 = m.part('HorseTail2', ht1, tuple(t1))
    _ribbon_strip(ht2, ACCENT, t1, t2, .42, .32, Vector((0, 0, 1)), sc=1.0)
    ht2.rod(LAMP, tuple(t1), tuple(t2), .028, 6, .020, level=1)
    ht3 = m.part('HorseTail3', ht2, tuple(t2))
    _ribbon_strip(ht3, ACCENT, t2, t3, .32, .03, Vector((0, 0, 1)), sc=1.0, ov=.014)
    ht3.rod(LAMP, tuple(t2), tuple(t3), .020, 5, .008, level=0)

    for clip, cyc, a1, a2, a3 in (
        ('idle_loop', 1, 8.0, 14.0, 20.0), ('move_loop', 2, 14.0, 24.0, 34.0),
        ('fire_ground', 1, 12.0, 20.0, 28.0), ('fire_air', 1, 12.0, 20.0, 28.0),
        ('skill_1', 2, 16.0, 26.0, 36.0), ('skill_2', 2, 18.0, 28.0, 38.0),
        ('fold', 1, 6.0, 10.0, 14.0), ('deploy', 1, 9.0, 15.0, 20.0),
    ):
        ribbon_wave(ht1, clip, a1,    0.0, cycles=cyc, axis='rz')
        ribbon_wave(ht2, clip, a2,  -85.0, cycles=cyc, axis='rz')
        ribbon_wave(ht3, clip, a3, -170.0, cycles=cyc, axis='rz')
        ribbon_wave(ht2, clip, a2 * .35, -40.0, cycles=cyc, axis='rx')
        ribbon_wave(ht3, clip, a3 * .45, -120.0, cycles=cyc, axis='rx')

    # 4. Four Articulated 3-Segment Mechanical Horse Legs planted flush at z = 0.00m
    for s, tag, ph_f, ph_r in ((-1, 'L', 0.0, .50), (1, 'R', .16, .66)):
        pf0 = Vector((s * .48, -1.00, 1.98))
        pf1 = Vector((s * .48, -1.02, 1.08))
        pf2 = Vector((s * .48, -1.00, .24))

        fl_up = m.part('LegF' + tag, horse_root, tuple(pf0))
        _horse_limb_seg(fl_up, pf0, pf1, .16, .34, .38, mat=BONE)
        orb(fl_up, DARK, tuple(pf0), .18, 10)

        fl_lo = m.part('KneeF' + tag, fl_up, tuple(pf1))
        fl_lo.rod(DARK, (pf1.x - .16, pf1.y, pf1.z), (pf1.x + .16, pf1.y, pf1.z), .15, 10, .15)
        slab(fl_lo, SILVER, (pf1.x, pf1.y - .14, pf1.z + .02), (.22, .12, .26), chamfer=.04, level=1)
        _horse_limb_seg(fl_lo, pf1, pf2, .125, .26, .28, mat=BONE)
        orb(fl_lo, LAMP, (pf2.x + s * .14, pf2.y, pf2.z + .04), .045, 6, level=0)

        fl_hf = m.part('HoofF' + tag, fl_lo, tuple(pf2))
        slab(fl_hf, SILVER, (pf2.x, pf2.y - .02, .22), (.28, .30, .10), chamfer=.03, level=1)
        slab(fl_hf, DARK,   (pf2.x, pf2.y - .06, .10), (.30, .38, .20), chamfer=.05, taper=(.88, .86))
        slab(fl_hf, STEEL,  (pf2.x, pf2.y - .14, .08), (.26, .22, .16), chamfer=.04, level=1)

        pr0 = Vector((s * .50,  .98, 2.04))
        pr1 = Vector((s * .50, 1.32, 1.12))
        pr2 = Vector((s * .50, 1.12, .24))

        rl_up = m.part('LegR' + tag, horse_root, tuple(pr0))
        _horse_limb_seg(rl_up, pr0, pr1, .17, .36, .42, mat=BONE)
        orb(rl_up, DARK, tuple(pr0), .19, 10)

        rl_lo = m.part('KneeR' + tag, rl_up, tuple(pr1))
        rl_lo.rod(DARK, (pr1.x - .16, pr1.y, pr1.z), (pr1.x + .16, pr1.y, pr1.z), .15, 10, .15)
        slab(rl_lo, SILVER, (pr1.x, pr1.y + .14, pr1.z + .02), (.22, .12, .26), chamfer=.04, level=1)
        _horse_limb_seg(rl_lo, pr1, pr2, .125, .26, .28, mat=BONE)
        orb(rl_lo, LAMP, (pr2.x + s * .14, pr2.y, pr2.z + .04), .045, 6, level=0)

        rl_hf = m.part('HoofR' + tag, rl_lo, tuple(pr2))
        slab(rl_hf, SILVER, (pr2.x, pr2.y - .02, .22), (.28, .30, .10), chamfer=.03, level=1)
        slab(rl_hf, DARK,   (pr2.x, pr2.y - .06, .10), (.30, .38, .20), chamfer=.05, taper=(.88, .86))
        slab(rl_hf, STEEL,  (pr2.x, pr2.y - .14, .08), (.26, .22, .16), chamfer=.04, level=1)

        def gallop_pts(amp, offset, bias=0.0):
            return [(k / 16, bias + amp * sin(2 * pi * (k / 16 + offset))) for k in range(17)]

        for clip, amp_m in (('move_loop', 1.0), ('skill_1', 1.25)):
            fl_up.motion(clip, 'rx', gallop_pts(32 * amp_m, ph_f, -6))
            fl_lo.motion(clip, 'rx', gallop_pts(26 * amp_m, ph_f + .18, 22))
            fl_hf.motion(clip, 'rx', gallop_pts(14 * amp_m, ph_f + .25, -8))

            rl_up.motion(clip, 'rx', gallop_pts(30 * amp_m, ph_r, 4))
            rl_lo.motion(clip, 'rx', gallop_pts(24 * amp_m, ph_r + .16, -12))
            rl_hf.motion(clip, 'rx', gallop_pts(14 * amp_m, ph_r + .24, 6))

        fl_up.motion('skill_2', 'rx', [(0.00, 0.0), (.24, -48.0), (.34, -52.0), (.48, 8.0), (.82, 4.0), (1.00, 0.0)])
        fl_lo.motion('skill_2', 'rx', [(0.00, 0.0), (.24, 78.0), (.34, 82.0), (.48, 0.0), (1.00, 0.0)])
        fl_hf.motion('skill_2', 'rx', [(0.00, 0.0), (.24, 24.0), (.48, 0.0), (1.00, 0.0)])
        rl_up.motion('skill_2', 'rx', [(0.00, 0.0), (.24, 26.0), (.34, 28.0), (.48, -4.0), (1.00, 0.0)])
        rl_lo.motion('skill_2', 'rx', [(0.00, 0.0), (.24, -8.0), (.48, 8.0), (1.00, 0.0)])

        fl_up.motion('fold', 'rx', [(0.00, 0.0), (.74, -56.0), (1.00, -56.0)])
        fl_lo.motion('fold', 'rx', [(0.00, 0.0), (.74, 108.0), (1.00, 108.0)])
        fl_hf.motion('fold', 'rx', [(0.00, 0.0), (.74, -52.0), (1.00, -52.0)])
        rl_up.motion('fold', 'rx', [(0.00, 0.0), (.74, 48.0), (1.00, 48.0)])
        rl_lo.motion('fold', 'rx', [(0.00, 0.0), (.74, -88.0), (1.00, -88.0)])
        rl_hf.motion('fold', 'rx', [(0.00, 0.0), (.74, 40.0), (1.00, 40.0)])

        fl_up.motion('deploy', 'rx', [(0.00, -56.0), (.74, 0.0), (1.00, 0.0)])
        fl_lo.motion('deploy', 'rx', [(0.00, 108.0), (.74, 0.0), (1.00, 0.0)])
        fl_hf.motion('deploy', 'rx', [(0.00, -52.0), (.74, 0.0), (1.00, 0.0)])
        rl_up.motion('deploy', 'rx', [(0.00, 48.0), (.74, 0.0), (1.00, 0.0)])
        rl_lo.motion('deploy', 'rx', [(0.00, -88.0), (.74, 0.0), (1.00, 0.0)])
        rl_hf.motion('deploy', 'rx', [(0.00, 40.0), (.74, 0.0), (1.00, 0.0)])

    m.part('RedHareStompOrigin', horse_root, (0.0, -1.00, .06))


# ---------------------------------------------------------------------------
# 2. Mounted War Saint Guan Yu: Refined Seat, Connected Reins & Cavalry Glaive
# ---------------------------------------------------------------------------

def build_mounted_guan_yu_rider(m, horse_root):
    """Build Mounted Guan Yu with balanced saddle seat, connected reins & diagonal cavalry glaive."""
    z_pel = 2.66
    rider_pel = m.part('RiderPelvis', horse_root, (0.0, .02, z_pel))
    slab(rider_pel, DARK, (0.0, .02, z_pel + .02), (.80, .54, .34), chamfer=.08)

    # Gilded Front Lamellar Rider Tasset draping cleanly over the saddle pommel!
    slab(rider_pel, BONE,   (0.0, -.30, z_pel - .04), (.38, .10, .34), rot=(-22, 0, 0), chamfer=.035)
    slab(rider_pel, SILVER, (0.0, -.34, z_pel - .16), (.36, .08, .04), rot=(-22, 0, 0), chamfer=.01, level=1)
    slab(rider_pel, TEAM,   (0.0, -.36, z_pel - .24), (.30, .06, .16), rot=(-24, 0, 0), chamfer=.02, level=1)

    # Master-Horseman Seated Legs straddling cleanly OUTSIDE Red Hare's barrel onto gilded stirrups!
    for s in (-1, 1):
        p_h = Vector((s * .48, .02, z_pel - .04))
        p_k = Vector((s * .68, -.34, 2.02))
        p_f = Vector((s * .68, -.18, 1.38))
        _horse_limb_seg(rider_pel, p_h, p_k, .145, .28, .34, mat=BONE)
        orb(rider_pel, DARK, tuple(p_k), .155, 10)
        slab(rider_pel, BONE,   (p_k.x, p_k.y - .14, p_k.z + .02), (.26, .14, .32), chamfer=.05)
        slab(rider_pel, SILVER, (p_k.x, p_k.y - .18, p_k.z - .06), (.22, .08, .09), chamfer=.02, level=1)
        _horse_limb_seg(rider_pel, p_k, p_f, .135, .26, .30, mat=BONE)

        # Armored War Saint Boot planted flush ON TOP of Red Hare's gilded stirrup (z = 1.25m)!
        slab(rider_pel, BONE, (p_f.x, p_f.y - .06, 1.34), (.26, .44, .18), chamfer=.05)
        slab(rider_pel, TEAM, (p_f.x, p_f.y - .26, 1.32), (.22, .20, .13), chamfer=.03, level=1)
        slab(rider_pel, DARK, (p_f.x, p_f.y + .10, 1.30), (.22, .16, .12), chamfer=.02, level=1)

        # Gilded hip scale & flowing War-Saint side robe clear outside horse flanks!
        slab(rider_pel, BONE,   (s * .56, -.02, z_pel - .18), (.14, .54, .44),
             rot=(0, -s * 24, 0), chamfer=.04, level=1)
        slab(rider_pel, SILVER, (s * .62, -.02, z_pel - .36), (.11, .52, .04),
             rot=(0, -s * 24, 0), level=1)
        slab(rider_pel, BONE, (s * .68, .28, 2.08), (.12, .62, 1.06),
             rot=(14, -s * 18, 0), chamfer=.035, taper=(.92, 1.16))
        slab(rider_pel, TEAM, (s * .74, .36, 1.58), (.10, .70, .12),
             rot=(14, -s * 18, 0), chamfer=.02, level=1)

    # Dynamic Master-Horseman Rider Balance (forward lean in gallop/dash & counter-lean on rear-up!)
    rider_pel.motion('move_loop', 'rx', [(0.00, 5.0), (.50, 7.0), (1.00, 5.0)])
    rider_pel.motion('skill_1',   'rx', [(0.00, 0.0), (.16, 10.0), (.82, 10.0), (1.00, 0.0)])
    rider_pel.motion('skill_2',   'rx', [(0.00, 0.0), (.24, 18.0), (.34, 20.0), (.48, -2.0), (1.00, 0.0)])

    # Upper Body inside 'GroundYaw' (spins 360° whirlwind on stomp landing in 'skill_2'!)
    z_w = 2.86
    torso = m.part('GroundYaw', rider_pel, (0.0, .02, z_w))
    sc_r = .90
    build_guan_yu_torso_core(torso, z_waist=z_w, y_off=.02, sc=sc_r)
    build_guan_yu_head(
        m, torso, z_base=z_w + 1.40 * sc_r, y_off=.02, sc=sc_r,
        extra_ribbon_clips=[
            ('skill_1', 2, 16.0, 26.0, 34.0),
            ('skill_2', 3, 18.0, 28.0, 38.0),
        ],
    )

    # RIGHT ARM (-X) + DRAGON PAULDRON + HEROIC DIAGONAL CAVALRY GREEN DRAGON GLAIVE!
    sh_r = (-.90, .02, z_w + 1.06)
    arm_r = m.part('ArmR', torso, sh_r)
    build_guan_yu_pauldron(arm_r, sh_r, side_s=-1, sc=sc_r)

    p_sh_r = Vector((-.94, .02, z_w + .96))
    p_elb_r = Vector((-1.18, -.04, z_w + .44))
    p_wrs_r = Vector((-1.34, -.40, z_w + .08))  # (-1.34, -0.40, 2.94)
    build_guan_yu_arm_segments(arm_r, p_sh_r, p_elb_r, p_wrs_r, side_s=-1, sc=sc_r)

    # HEROIC CAVALRY DIAGONAL ANGLE (~39° forward-outward from vertical, dragon crest on TOP,
    # razor electrified crescent cutting edge sweeping DOWNWARD-FORWARD ready to cleave!)
    e_gl = Vector((-.24, -.58, .778)).normalized()
    edge_h = Vector((-.18, -.78, -.60)).normalized()
    build_diagonal_grip_fist(arm_r, p_wrs_r, e_gl, edge_h, sc=sc_r)

    gx, gy, gz = p_wrs_r.x, p_wrs_r.y, p_wrs_r.z
    gl_piv = m.part('GlaivePivot', arm_r, (gx, gy, gz))
    gl_sld = m.part('GlaiveSlide', gl_piv, (gx, gy, gz))
    p_gl_tip, p_gl_mid = build_guandao_glaive(
        gl_sld, Vector((gx, gy, gz)), e_gl,
        edge_hint=edge_h, l_below=2.05, l_above=2.76, sc=.96
    )

    m.part('GlaiveTip', gl_sld, tuple(p_gl_tip))
    m.part('GlaiveArcOrigin', gl_sld, tuple(p_gl_mid))
    m.part('GroundMuzzle', gl_sld, tuple(p_gl_tip))

    # LEFT ARM (+X) + DRAGON PAULDRON + SYMMETRICAL REIN-GRIPPING GAUNTLET!
    sh_l = (.90, .02, z_w + 1.06)
    arm_l = m.part('ArmL', torso, sh_l)
    build_guan_yu_pauldron(arm_l, sh_l, side_s=1, sc=sc_r)

    p_sh_l = Vector((.94, .02, z_w + .96))
    p_elb_l = Vector((.96, -.24, z_w + .48))    # Upper arm L = 0.546m
    p_wrs_l = REIN_HAND_PT.copy()               # (0.64, -0.64, 3.10) -> Forearm L = 0.566m!
    build_guan_yu_arm_segments(arm_l, p_sh_l, p_elb_l, p_wrs_l, side_s=1, sc=sc_r)
    build_sculpted_fist(arm_l, p_wrs_l.x, p_wrs_l.y, p_wrs_l.z, side_s=1, sc=sc_r)
    # Rein grip loop clamped inside left fist
    arm_l.rod(DARK, (p_wrs_l.x - .05, p_wrs_l.y - .04, p_wrs_l.z - .07),
              (p_wrs_l.x + .04, p_wrs_l.y - .04, p_wrs_l.z + .07), .024, 6, .024, level=1)

    m.part('AirMuzzle', torso, (0.0, -1.25, 4.42))

    # --- Mounted Cavalry Combat, Quá Ngũ Quan Trảm & 360° Xích Thố Liệt Địa Whirlwind! ---
    waves(arm_r, 'idle_loop', 'rx', 1.8)
    waves(gl_piv, 'idle_loop', 'rx', -1.2)
    # Gallop: slight aggressive forward dip of the diagonal glaive (+10° net forward)
    arm_r.motion('move_loop', 'rx', [(0, -8), (.50, -14), (1, -8)])
    gl_piv.motion('move_loop', 'rx', [(0, 16), (.50, 22), (1, 16)])

    # BASIC GROUND ATTACK: High cavalry windup -> crisp edge-first downward-across cleave!
    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -52.0), (.52, -16.0), (.82, -8.0), (1.00, 0.0)])
    arm_r.motion('fire_ground', 'rz', [(0.00, 0.0), (.22, -36.0), (.52, 48.0), (.82, 16.0), (1.00, 0.0)])
    gl_piv.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, 12.0), (.52, 56.0), (.82, 18.0), (1.00, 0.0)])

    # BASIC AIR ATTACK: Rising skyward dragon crescent slash!
    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -76.0), (.64, -52.0), (1.00, 0.0)])
    gl_piv.motion('fire_air', 'rx', [(0.00, 0.0), (.20, 44.0), (.64, 28.0), (1.00, 0.0)])

    # SKILL 1 — QUÁ NGŨ QUAN TRẢM (guanyu_mounted_qua_ngu_quan):
    # Couches diagonal glaive wide right during Red Hare's blitz dash -> huge horizontal cleave!
    arm_r.motion('skill_1', 'rx', [(0.00, 0.0), (.20, -20.0), (.52, -34.0), (.78, -18.0), (1.00, 0.0)])
    arm_r.motion('skill_1', 'rz', [(0.00, 0.0), (.20, -52.0), (.52, 66.0), (.78, 36.0), (1.00, 0.0)])
    gl_piv.motion('skill_1', 'rx', [(0.00, 0.0), (.20, 44.0), (.52, 74.0), (.78, 34.0), (1.00, 0.0)])
    # Collinear forward lunge along e_gl during the blitz slash!
    for ax, comp in (('x', e_gl.x), ('y', e_gl.y), ('z', e_gl.z)):
        gl_sld.motion('skill_1', ax, [(0.00, 0.0), (.20, .20 * comp), (.52, .44 * comp), (1.00, 0.0)])

    # SKILL 2 — XÍCH THỐ LIỆT ĐỊA (guanyu_mounted_xich_tho_liet_dia):
    # Raises blade high during Red Hare's rear-up -> FULL 360° WHIRLWIND CLEAVE on stomp landing!
    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.24, -56.0), (.44, -34.0), (.84, -34.0), (1.00, 0.0)])
    arm_r.motion('skill_2', 'ry', [(0.00, 0.0), (.24, 22.0), (.44, 46.0), (.84, 46.0), (1.00, 0.0)])
    gl_piv.motion('skill_2', 'rx', [(0.00, 0.0), (.24, 14.0), (.44, 62.0), (.84, 62.0), (1.00, 0.0)])
    # Left hand tucks cleanly during the 360° whirlwind spin, then re-grips the reins at landing!
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.42, -16.0), (.84, -16.0), (1.00, 0.0)])
    torso.motion('skill_2', 'rz', [
        (0.00, 0.0), (.42, 0.0), (.53, 90.0), (.64, 180.0), (.75, 270.0), (.86, 360.0), (1.00, 360.0),
    ])

    # FULL TRANSFORM: Compact rider tuck keeping diagonal glaive well clear above z = 0.70m!
    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.74, -20.0), (1.00, -20.0)])
    gl_piv.motion('fold', 'rx', [(0.00, 0.0), (.74, 16.0), (1.00, 16.0)])
    arm_r.motion('deploy', 'rx', [(0.00, -20.0), (.74, 0.0), (1.00, 0.0)])
    gl_piv.motion('deploy', 'rx', [(0.00, 16.0), (.74, 0.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Guan Yu Mounted (Red Hare Cavalry Titan) Assembly
# ---------------------------------------------------------------------------

def build_guan_yu_mounted(lod):
    m = Model('GuanYuMountedTitan', 88, lod)
    horse = m.part('RedHareBody', m.root, (0.0, .96, 1.40))

    build_red_hare_steed(m, horse)
    build_mounted_guan_yu_rider(m, horse)

    waves(horse, 'idle_loop', 'z', .026)
    waves(horse, 'move_loop', 'z', .082, cycles=2)
    waves(horse, 'move_loop', 'rx', 5.2, cycles=2)

    # SKILL 1 (Quá Ngũ Quan Trảm): Aggressive forward cavalry blitz lean (+8° rx)
    horse.motion('skill_1', 'rx', [(0.00, 0.0), (.16, 8.0), (.82, 8.0), (1.00, 0.0)])
    waves(horse, 'skill_1', 'z', .092, cycles=2)

    # SKILL 2 (Xích Thố Liệt Địa): Dramatic rear-up (-28° rx) with hind hooves planted at z=0.00m!
    horse.motion('skill_2', 'rx', [
        (0.00, 0.0), (.24, -26.0), (.34, -28.0), (.48, 4.0), (.60, 0.0), (1.00, 0.0),
    ])
    horse.motion('skill_2', 'z', [
        (0.00, 0.0), (.24, .08), (.34, .09), (.48, -.08), (.62, 0.0), (1.00, 0.0),
    ])

    horse.motion('fold', 'z', [(0.00, 0.0), (.74, -.74), (1.00, -.74)])
    horse.motion('deploy', 'z', [(0.00, -.74), (.74, 0.0), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='guan_yu_mounted',
        build_fn=build_guan_yu_mounted,
        theme=GUAN_THEME,
        accent_cfg=GUAN_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.64, -1, .44)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )