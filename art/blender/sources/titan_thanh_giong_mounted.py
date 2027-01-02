"""Standalone Mounted Cavalry Titan: 21B. Thánh Gióng — Mounted on Iron Steed (Ngựa Sắt Phun Lửa).
Strictly aligned to '21B. IRON STEED' & '21. THANH GIONG — MOUNTED' turnaround & hero sheets.
Exports directly to 'game/assets/robots/thanh_giong_mounted/thanh_giong_mounted_lod{0,1,2}.glb'
matching JSON mount_config.mount_model_path!
Key Legendary Cavalry Engineering & 4-Booster Aerial Leap Choreography:
  - 21B. Flame-Breathing Iron Steed ('IronSteedBody'):
      * Muscular pearl-white & cobalt mechanical warhorse with Đông Sơn golden Lạc-Bird
        chestplate & shoulder barding, glowing cyan chest reactor, and articulated armored neck.
      * Iconic Single Iron-Unicorn Forehead Horn, twin golden winged ear plates, blazing cyan
        eyes, flowing 6-lock cyan plasma mane, continuously waving 3-segment plasma tail, and
        an ARTICULATED FLAME-BREATHING LOWER JAW ('HorseLowerJaw' -> 'IronSteedMouthMuzzle')!
      * Twin Massive Armored Hind-Flank Jet-Booster Pods ('SteedJetL/R') pairing with Thánh
        Gióng's Twin Back Jetpacks ('JetPodL/R') = FULL 4 JET BOOSTERS!
      * 4 Fully Articulated 3-Joint Mechanical Horse Legs ('LegFL/FR/RL/RR') flush at z = 0.00m.
  - Master-Horseman Mounted Thánh Gióng ('RiderPelvis' -> 'GroundYaw'):
      * Straddles cleanly outside Iron Steed's barrel (±0.48 -> ±0.68m) with boots flush atop
        gilded stirrups (z = 1.23m), twin curved reins connected straight into his left fist
        (0.64, -0.64, 3.10), and diagonal Iron-Bamboo Plasma Spear held proudly forward-up!
  - Dedicated Mounted Skill Clips:
      * 'skill_1' (giong_mounted_thiet_ma_phun_hoa — Thiết Mã Phun Hỏa):
          Iron Steed braces & stretches neck forward snapping 'HorseLowerJaw' wide open (+34°)
          to unleash a sustained 60° cyan plasma flame cone while Thánh Gióng couches his spear!
      * 'skill_2' (giong_mounted_dang_van_xung_kich — Đằng Vân Xung Kích):
          Fires ALL 4 JET BOOSTERS launching Iron Steed airborne (+1.15m leap over terrain!)
          with legs tucked -> dives & slams down as Thánh Gióng drives the Iron Bamboo Spear!
Uses shared modules from unit_core.py + Thánh Gióng parts from titan_thanh_giong.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.98m rider crest, ~5.35m spear tip).
"""
from pathlib import Path
from math import cos, sin, pi, radians
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *
from titan_thanh_giong import (
    GIONG_THEME, GIONG_PLASMA,
    build_iron_bamboo_spear, build_jet_booster_pod,
    build_giong_helmet, build_giong_torso_core,
    build_giong_pauldron, build_giong_arm_segments,
    build_sculpted_fist,
)

REF_IMAGE = 'Gemini_Generated_Image_e2651ce747047a4a (1).png'

# Dedicated Mounted Skill Clips matching mounted_skill_1 & mounted_skill_2
EXTRA_CLIPS = {
    'skill_1': (236, 44),   # Thiết Mã Phun Hỏa: Iron Steed opens jaw breathing 60° cyan plasma cone!
    'skill_2': (288, 52),   # Đằng Vân Xung Kích: 4-booster airborne jet leap -> thunderous spear slam!
}

# Exact shared rider left-fist rein anchor (connects Iron Steed bridle -> rider left gauntlet!)
REIN_HAND_PT = Vector((.64, -.64, 3.10))


# ---------------------------------------------------------------------------
# Helpers: Flowing Plasma Ribbon, Mechanical Leg Segment & Diagonal Spear Fist
# ---------------------------------------------------------------------------

def _plasma_wave(part, clip, amp_deg, phase_deg, cycles=1, axis='rz'):
    n = 16
    part.motion(clip, axis, [
        (k / n, amp_deg * sin(2.0 * pi * cycles * (k / n) + radians(phase_deg)))
        for k in range(n + 1)
    ])


def _flame_strip(part, mat, pa, pb, w0, w1, up_hint, sc=1.0, ov=.014):
    v = pb - pa
    l = v.length
    e_seg = v.normalized()
    uh = Vector(up_hint)
    e_up = uh - uh.dot(e_seg) * e_seg
    if e_up.length < 1e-4:
        e_up = Vector((0.0, 0.0, 1.0)).cross(e_seg)
    e_up = e_up.normalized()
    e_n = e_up.cross(e_seg).normalized()
    oriented_prism(
        part, mat, (pa + pb) * .5, e_n, e_up, e_seg,
        [(-l * .50 - ov * sc, .020 * sc, w0), (l * .50 + ov * sc, .014 * sc, w1)],
        chamfer_ratio=.12,
    )


def _horse_limb_seg(part, p0, p1, r_core, w_arm, d_arm, mat=BONE, level=2):
    v = p1 - p0
    l = v.length
    e3 = v.normalized()
    e1 = Vector((1.0, 0.0, 0.0))
    e2 = e3.cross(e1).normalized()  # Strictly right-handed: e1 × e2 == +e3!
    part.rod(DARK, tuple(p0), tuple(p1), r_core, 10, r_core * .88)
    oriented_prism(part, mat, (p0 + p1) * .5, e1, e2, e3,
                   [(-l * .42, w_arm, d_arm), (l * .42, w_arm * .84, d_arm * .84)],
                   chamfer_ratio=.18, level=level)


def build_diagonal_spear_fist(part, p_grip, e_sp, edge_hint, sc=1.0):
    """Build a sculpted 5-finger right gauntlet wrapped strictly perpendicular to diagonal e_sp!"""
    e3 = e_sp.normalized()
    raw_ed = Vector(edge_hint)
    e_edge = (raw_ed - raw_ed.dot(e3) * e3).normalized()
    e_flat = e_edge.cross(e3).normalized()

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
    oriented_prism(part, BONE, p_grip + e3 * (.068 * sc) - e_edge * (.062 * sc), e_flat, e_edge, e3,
                   [(-.048 * sc, .054 * sc, .046 * sc), (.048 * sc, .046 * sc, .040 * sc)],
                   chamfer_ratio=.18)


# ---------------------------------------------------------------------------
# 1. 21B. Flame-Breathing Iron Steed (Horned Head, Flame Jaw, Twin Jets & Legs)
# ---------------------------------------------------------------------------

def build_iron_steed(m, horse_root):
    """Build 21B. Iron Steed with Flame-Breathing Jaw, Twin Hind Jet Boosters & 4 Gallop Legs."""
    # 1. Muscular Iron Warhorse Barrel, Đông Sơn Lạc-Bird Chestplate & Twin Hind Jet Pods!
    slab(horse_root, DARK, (0.0, .02, 2.04), (.92, 2.40, .80), chamfer=.18)
    slab(horse_root, BONE, (0.0, .02, 2.08), (1.02, 2.52, .88), chamfer=.24, taper=(.94, .92))
    slab(horse_root, BONE, (0.0, -1.16, 2.04), (.96, .66, .88), rot=(12, 0, 0),
         chamfer=.20, taper=(.84, .88))
    slab(horse_root, BONE, (0.0, 1.06, 2.10), (1.02, .78, .86), rot=(-10, 0, 0),
         chamfer=.22, taper=(.88, .88))

    # Glowing Cyan Chest Reactor + Golden Đông Sơn Lạc-Bird Chest Engravings + Front Banner!
    horse_root.rod(DARK,   (0.0, -1.42, 1.98), (0.0, -1.56, 1.98), .25, 16, .23)
    horse_root.rod(SILVER, (0.0, -1.46, 1.98), (0.0, -1.58, 1.98), .21, 16, .19)
    orb(horse_root, LAMP,  (0.0, -1.57, 1.98), .15, 12)
    for s in (-1, 1):
        slab(horse_root, SILVER, (s * .34, -1.44, 2.08), (.34, .06, .07),
             rot=(12, -s * 22, -s * 16), chamfer=.015, level=1)
        slab(horse_root, SILVER, (s * .32, -1.46, 1.90), (.30, .06, .05),
             rot=(12, s * 16, -s * 16), chamfer=.012, level=1)
    slab(horse_root, TEAM,   (0.0, -1.48, 1.48), (.46, .065, .64), rot=(-10, 0, 0),
         chamfer=.03, taper=(.76, .86))
    slab(horse_root, SILVER, (0.0, -1.53, 1.18), (.40, .072, .07), rot=(-10, 0, 0),
         chamfer=.02, level=1)

    # Armored Royal-Blue & Gold Saddle Cradle + High Cantle + Aligned Stirrups (z = 1.23m)
    slab(horse_root, DARK,   (0.0, .06, 2.50), (.82, 1.16, .22), chamfer=.08)
    slab(horse_root, TEAM,   (0.0, .04, 2.56), (.72, .92, .14), chamfer=.06)
    slab(horse_root, BONE,   (0.0, .56, 2.74), (.82, .24, .42), rot=(-18, 0, 0), chamfer=.08)
    slab(horse_root, BONE,   (0.0, -.52, 2.68), (.76, .20, .30), rot=(16, 0, 0), chamfer=.06)
    horse_root.rod(SILVER, (0.0, -.56, 2.78), (0.0, -.56, 2.94), .055, 8, .048, level=1)

    # Flank Shoulder Barding + TWIN MASSIVE HIND-FLANK JET BOOSTER PODS ('SteedJetL/R')!
    steed_jet_flares = [
        ('skill_2', 'rx', [(0.00, 0.0), (.18, -18.0), (.56, 14.0), (1.00, 0.0)]),
    ]
    for s, tag in ((-1, 'R'), (1, 'L')):
        # Front gilded Lạc-Bird shoulder armor plate & blue heraldic pennant
        slab(horse_root, BONE,   (s * .56, -.86, 1.92), (.15, .82, .62),
             rot=(0, -s * 14, 0), chamfer=.06)
        slab(horse_root, SILVER, (s * .63, -.86, 2.16), (.11, .74, .11),
             rot=(0, -s * 14, 0), chamfer=.03, level=1)
        slab(horse_root, TEAM,   (s * .64, -.86, 1.48), (.09, .62, .42),
             rot=(0, -s * 14, 0), chamfer=.025, taper=(.80, .86))
        slab(horse_root, SILVER, (s * .66, -.86, 1.28), (.09, .54, .06),
             rot=(0, -s * 14, 0), chamfer=.015, level=1)

        # Hind haunch blue-gold armor + MASSIVE ARMORED JET-BOOSTER POD (Detail Callout!)
        slab(horse_root, BONE,   (s * .58, .96, 1.84), (.15, .86, .66),
             rot=(0, -s * 14, 0), chamfer=.06)
        slab(horse_root, TEAM,   (s * .64, .96, 1.46), (.09, .68, .30),
             rot=(0, -s * 14, 0), chamfer=.025)
        build_jet_booster_pod(
            m, horse_root, 'SteedJet' + tag,
            p_mount=(s * .76, .88, 2.16),
            dir_exhaust=(s * .14, .96, -.24),
            sc=.98,
            flare_clips=steed_jet_flares,
        )

        # Stirrup strap & gilded footplate directly under Thánh Gióng's armored boot sole!
        horse_root.rod(DARK, (s * .56, -.12, 2.46), (s * .68, -.18, 1.24), .028, 6, .028, level=1)
        slab(horse_root, SILVER, (s * .68, -.20, 1.23), (.22, .26, .055), chamfer=.015, level=1)

    m.part('IronSteedBoostOrigin', horse_root, (0.0, 1.48, 2.10))

    # 2. ARTICULATED ARMORED NECK, SINGLE-HORNED IRON HEAD, PLASMA MANE & FLAME-BREATHING JAW!
    neck = m.part('HorseNeck', horse_root, (0.0, -1.16, 2.26))
    for nx, ny, nz, nw, nd, nh in (
        (0.0, -1.18, 2.34, .64, .56, .30),
        (0.0, -1.34, 2.60, .58, .52, .28),
        (0.0, -1.50, 2.86, .52, .48, .26),
        (0.0, -1.66, 3.12, .46, .44, .26),
        (0.0, -1.80, 3.36, .40, .40, .24),
    ):
        slab(neck, DARK,   (nx, ny, nz), (nw * .88, nd * .88, nh), rot=(-32, 0, 0), chamfer=.08)
        slab(neck, BONE,   (nx, ny - .04, nz), (nw, nd * .82, nh * .86), rot=(-32, 0, 0), chamfer=.09)
        slab(neck, SILVER, (nx, ny - .14, nz - .04), (nw * .92, .12, .04),
             rot=(-32, 0, 0), chamfer=.012, level=1)

    # Blazing 6-Lock Sweeping Translucent Cyan Plasma Mane along the neck crest!
    for k in range(6):
        frac = k / 5.0
        p_m0 = Vector((0.0, -1.82 + frac * .70, 3.48 - frac * 1.02))
        p_m1 = p_m0 + Vector((0.0, .40 + .08 * sin(frac * pi), .18 - .06 * frac))
        p_m2 = p_m1 + Vector((0.0, .38, -.10))
        _flame_strip(neck, ACCENT, p_m0, p_m1, .26, .18, Vector((0, 0, 1)), sc=1.0)
        _flame_strip(neck, ACCENT, p_m1, p_m2, .18, .02, Vector((0, 0, 1)), sc=1.0, ov=.01)
        neck.rod(LAMP, tuple(p_m0), tuple(p_m1), .024, 5, .016, level=0)
        neck.rod(LAMP, tuple(p_m1), tuple(p_m2), .016, 5, .006, level=0)

    # Horned Flame-Breathing Mechanical Horse Head ('HorseHead')
    h_head = m.part('HorseHead', neck, (0.0, -1.84, 3.42))
    p_sk0 = Vector((0.0, -1.82, 3.42))
    p_muz = Vector((0.0, -2.44, 2.94))
    v_hd = p_muz - p_sk0
    e_h3 = v_hd.normalized()
    e_h1 = Vector((1.0, 0.0, 0.0))
    e_h2 = e_h3.cross(e_h1).normalized()
    oriented_prism(h_head, BONE, (p_sk0 + p_muz) * .5, e_h1, e_h2, e_h3,
                   [(-v_hd.length * .50, .42, .38), (v_hd.length * .10, .34, .30),
                    ( v_hd.length * .50, .24, .18)], chamfer_ratio=.18)
    # Recessed dark plasma throat cavity + blazing cyan plasma flame emitter inside mouth!
    slab(h_head, INK, (0.0, -2.26, 2.92), (.24, .30, .18), rot=(34, 0, 0), chamfer=.04)
    orb(h_head, LAMP,   (0.0, -2.38, 2.86), .11, 10)
    orb(h_head, ACCENT, (0.0, -2.44, 2.84), .16, 10, level=1)

    # ICONIC SINGLE FORWARD-TILTED IRON UNICORN HORN + TWIN GOLDEN TEMPLE WINGS (Detail Art!)
    h_head.rod(SILVER, (0.0, -1.96, 3.48), (0.0, -2.06, 3.60), .092, 10, .072)
    h_head.rod(BONE,   (0.0, -2.02, 3.56), (0.0, -2.36, 4.02), .072, 10, .012)
    h_head.rod(SILVER, (0.0, -2.06, 3.58), (0.0, -2.34, 3.98), .028, 6, .008, level=1)
    for s in (-1, 1):
        # Fierce slanted cyan glowing equine eyes
        slab(h_head, LAMP, (s * .17, -2.08, 3.24), (.06, .15, .065),
             rot=(26, s * 14, -s * 18), chamfer=.014)
        # Signature Golden Winged Ear-Armor Plates + pointed iron ears!
        slab(h_head, SILVER, (s * .20, -1.86, 3.38), (.07, .32, .16),
             rot=(-28, -s * 18, -s * 14), chamfer=.03, taper=(.46, .78))
        h_head.rod(BONE, (s * .18, -1.78, 3.46), (s * .22, -1.72, 3.74), .052, 6, .012)
        orb(h_head, SILVER, (s * .16, -2.26, 2.94), .048, 8, level=1)

    # ARTICULATED FLAME-BREATHING LOWER JAW ('HorseLowerJaw') — snaps wide open in 'skill_1'!
    h_jaw = m.part('HorseLowerJaw', h_head, (0.0, -1.98, 3.06))
    slab(h_jaw, BONE, (0.0, -2.26, 2.84), (.24, .44, .12), rot=(30, 0, 0), chamfer=.04)
    slab(h_jaw, DARK, (0.0, -2.36, 2.82), (.20, .24, .09), rot=(30, 0, 0), chamfer=.02, level=1)
    # Visible cyan plasma flame wisps flickering out of the nostrils & jaw!
    h_jaw.rod(ACCENT, (0.0, -2.42, 2.84), (0.0, -2.68, 2.74), .075, 8, .012, level=0)
    h_jaw.motion('idle_loop', 'rx', [(0.00, 4.0), (.50, 9.0), (1.00, 4.0)])
    h_jaw.motion('skill_1',   'rx', [(0.00, 4.0), (.16, 34.0), (.84, 34.0), (1.00, 4.0)])
    h_jaw.motion('skill_2',   'rx', [(0.00, 4.0), (.24, 24.0), (.60, 12.0), (1.00, 4.0)])

    m.part('IronSteedMouthMuzzle', h_head, (0.0, -2.56, 2.84))

    # TWIN CURVED REINS RUNNING SEAMLESSLY FROM BRIDLE BIT RINGS STRAIGHT INTO RIDER'S LEFT FIST!
    rh = tuple(REIN_HAND_PT)
    for a, b in (((.16, -2.26, 2.94), (.40, -1.46, 2.86)), ((.40, -1.46, 2.86), rh)):
        horse_root.rod(DARK, a, b, .020, 6, .020, level=1)
    for a, b in (((-.16, -2.26, 2.94), (-.36, -1.46, 2.82)),
                 ((-.36, -1.46, 2.82), ( .08, -.78,  2.90)), (( .08, -.78,  2.90), rh)):
        horse_root.rod(DARK, a, b, .020, 6, .020, level=1)

    waves(neck, 'idle_loop', 'rx', 2.2)
    waves(neck, 'move_loop', 'rx', 7.5, cycles=2)
    # Skill 1 (Thiết Mã Phun Hỏa): stretches neck forward-level to sweep 60° plasma fire cone!
    neck.motion('skill_1', 'rx', [(0.00, 0.0), (.16, 18.0), (.84, 18.0), (1.00, 0.0)])
    neck.motion('skill_1', 'rz', [(0.00, 0.0), (.24, -22.0), (.56, 24.0), (.84, 0.0), (1.00, 0.0)])
    # Skill 2 (Đằng Vân Xung Kích): thrusts head proudly forward during airborne jet leap!
    neck.motion('skill_2', 'rx', [(0.00, 0.0), (.22, 16.0), (.64, 14.0), (1.00, 0.0)])

    # 3. LUSH 3-SEGMENT CONTINUOUSLY WAVING CYAN PLASMA HORSE TAIL ('HorseTail1..3')!
    t0 = Vector((0.0, 1.44, 2.26))
    t1 = Vector((0.0, 1.98, 2.40))
    t2 = Vector((0.0, 2.46, 2.02))
    t3 = Vector((0.0, 2.86, 1.48))
    ht1 = m.part('HorseTail1', horse_root, tuple(t0))
    _flame_strip(ht1, ACCENT, t0, t1, .34, .42, Vector((0, 0, 1)), sc=1.0)
    ht1.rod(LAMP, tuple(t0), tuple(t1), .036, 6, .028, level=1)
    ht2 = m.part('HorseTail2', ht1, tuple(t1))
    _flame_strip(ht2, ACCENT, t1, t2, .42, .32, Vector((0, 0, 1)), sc=1.0)
    ht2.rod(LAMP, tuple(t1), tuple(t2), .028, 6, .020, level=1)
    ht3 = m.part('HorseTail3', ht2, tuple(t2))
    _flame_strip(ht3, ACCENT, t2, t3, .32, .03, Vector((0, 0, 1)), sc=1.0, ov=.014)
    ht3.rod(LAMP, tuple(t2), tuple(t3), .020, 5, .008, level=0)

    for clip, cyc, a1, a2, a3 in (
        ('idle_loop', 1, 8.0, 14.0, 20.0), ('move_loop', 2, 14.0, 24.0, 34.0),
        ('fire_ground', 1, 12.0, 20.0, 28.0), ('fire_air', 1, 12.0, 20.0, 28.0),
        ('skill_1', 2, 16.0, 26.0, 36.0), ('skill_2', 3, 20.0, 30.0, 42.0),
        ('fold', 1, 6.0, 10.0, 14.0), ('deploy', 1, 9.0, 15.0, 20.0),
    ):
        _plasma_wave(ht1, clip, a1,    0.0, cycles=cyc, axis='rz')
        _plasma_wave(ht2, clip, a2,  -85.0, cycles=cyc, axis='rz')
        _plasma_wave(ht3, clip, a3, -170.0, cycles=cyc, axis='rz')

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

        fl_up.motion('move_loop', 'rx', gallop_pts(32, ph_f, -6))
        fl_lo.motion('move_loop', 'rx', gallop_pts(26, ph_f + .18, 22))
        fl_hf.motion('move_loop', 'rx', gallop_pts(14, ph_f + .25, -8))
        rl_up.motion('move_loop', 'rx', gallop_pts(30, ph_r, 4))
        rl_lo.motion('move_loop', 'rx', gallop_pts(24, ph_r + .16, -12))
        rl_hf.motion('move_loop', 'rx', gallop_pts(14, ph_r + .24, 6))

        # SKILL 2 (Đằng Vân Xung Kích): Dynamic airborne jet-leap tuck (t=0.22..0.58) -> hard landing!
        fl_up.motion('skill_2', 'rx', [(0.00, 0.0), (.24, -46.0), (.56, -34.0), (.74, 8.0), (1.00, 0.0)])
        fl_lo.motion('skill_2', 'rx', [(0.00, 0.0), (.24, 72.0),  (.56, 56.0),  (.74, 0.0), (1.00, 0.0)])
        rl_up.motion('skill_2', 'rx', [(0.00, 0.0), (.24, 38.0),  (.56, 44.0),  (.74, -6.0), (1.00, 0.0)])
        rl_lo.motion('skill_2', 'rx', [(0.00, 0.0), (.24, -42.0), (.56, -48.0), (.74, 6.0), (1.00, 0.0)])

        # FULL TRANSFORM ('fold' / 'deploy')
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

    m.part('IronSteedLandOrigin', horse_root, (0.0, -1.00, .06))


# ---------------------------------------------------------------------------
# 2. Mounted Thánh Gióng seated cleanly in Saddle w/ 4-Booster Synergy & Spear
# ---------------------------------------------------------------------------

def build_mounted_giong_rider(m, horse_root):
    """Build Mounted Thánh Gióng with balanced saddle seat, connected reins & diagonal spear."""
    z_pel = 2.66
    rider_pel = m.part('RiderPelvis', horse_root, (0.0, .02, z_pel))
    slab(rider_pel, DARK, (0.0, .02, z_pel + .02), (.80, .54, .34), chamfer=.08)
    slab(rider_pel, TEAM,   (0.0, -.30, z_pel - .06), (.36, .10, .34), rot=(-22, 0, 0), chamfer=.035)
    slab(rider_pel, SILVER, (0.0, -.34, z_pel - .18), (.34, .08, .04), rot=(-22, 0, 0), chamfer=.01, level=1)

    for s in (-1, 1):
        p_h = Vector((s * .48, .02, z_pel - .04))
        p_k = Vector((s * .68, -.34, 2.02))
        p_f = Vector((s * .68, -.18, 1.38))
        _horse_limb_seg(rider_pel, p_h, p_k, .145, .28, .34, mat=BONE)
        orb(rider_pel, DARK, tuple(p_k), .155, 10)
        slab(rider_pel, BONE,   (p_k.x, p_k.y - .14, p_k.z + .02), (.26, .14, .32), chamfer=.05)
        slab(rider_pel, SILVER, (p_k.x, p_k.y - .18, p_k.z - .06), (.22, .08, .09), chamfer=.02, level=1)
        _horse_limb_seg(rider_pel, p_k, p_f, .135, .26, .30, mat=BONE)

        slab(rider_pel, BONE, (p_f.x, p_f.y - .06, 1.34), (.26, .44, .18), chamfer=.05)
        slab(rider_pel, TEAM, (p_f.x, p_f.y - .26, 1.32), (.22, .20, .13), chamfer=.03, level=1)
        slab(rider_pel, DARK, (p_f.x, p_f.y + .10, 1.30), (.22, .16, .12), chamfer=.02, level=1)

        slab(rider_pel, TEAM,   (s * .58, -.02, z_pel - .18), (.14, .54, .44),
             rot=(0, -s * 24, 0), chamfer=.04, level=1)
        slab(rider_pel, SILVER, (s * .64, -.02, z_pel - .36), (.11, .52, .04),
             rot=(0, -s * 24, 0), level=1)

    rider_pel.motion('move_loop', 'rx', [(0.00, 5.0), (.50, 7.0), (1.00, 5.0)])
    rider_pel.motion('skill_1',   'rx', [(0.00, 0.0), (.16, 8.0), (.84, 8.0), (1.00, 0.0)])
    rider_pel.motion('skill_2',   'rx', [(0.00, 0.0), (.24, 14.0), (.62, 18.0), (1.00, 0.0)])

    z_w = 2.86
    torso = m.part('GroundYaw', rider_pel, (0.0, .02, z_w))
    sc_r = .90
    rider_jet_flares = [
        ('skill_2', 'rx', [(0.00, 0.0), (.24, -22.0), (.62, 18.0), (1.00, 0.0)]),
    ]
    build_giong_torso_core(m, torso, z_waist=z_w, y_off=.02, sc=sc_r, jet_flare_clips=rider_jet_flares)
    build_giong_helmet(m, torso, z_base=z_w + 1.40 * sc_r, y_off=.02, sc=sc_r)

    # RIGHT ARM (-X) + DIAGONAL CAVALRY IRON-BAMBOO PLASMA SPEAR!
    sh_r = (-.90, .02, z_w + 1.06)
    arm_r = m.part('ArmR', torso, sh_r)
    build_giong_pauldron(arm_r, sh_r, side_s=-1, sc=sc_r)

    p_sh_r  = Vector((-.94, .02, z_w + .96))
    p_elb_r = Vector((-1.18, -.04, z_w + .44))
    p_wrs_r = Vector((-1.34, -.40, z_w + .08))
    build_giong_arm_segments(arm_r, p_sh_r, p_elb_r, p_wrs_r, side_s=-1, sc=sc_r)

    e_sp = Vector((-.24, -.58, .778)).normalized()
    edge_h = Vector((-.18, -.78, -.60)).normalized()
    build_diagonal_spear_fist(arm_r, p_wrs_r, e_sp, edge_h, sc=sc_r)

    gx, gy, gz = p_wrs_r.x, p_wrs_r.y, p_wrs_r.z
    sp_piv = m.part('BambooSpearPivot', arm_r, (gx, gy, gz))
    sp_sld = m.part('BambooSpearSlide', sp_piv, (gx, gy, gz))
    p_sp_tip, p_sp_mid = build_iron_bamboo_spear(
        sp_sld, Vector((gx, gy, gz)), e_sp, edge_hint=edge_h,
        l_below=2.04, l_above=2.76, sc=.96
    )

    m.part('BambooSpearTip', sp_sld, tuple(p_sp_tip))
    m.part('BambooSweepOrigin', sp_sld, tuple(p_sp_mid))
    m.part('GroundMuzzle', sp_sld, tuple(p_sp_tip))

    # LEFT ARM (+X) + SYMMETRICAL REIN-GRIPPING GAUNTLET!
    sh_l = (.90, .02, z_w + 1.06)
    arm_l = m.part('ArmL', torso, sh_l)
    build_giong_pauldron(arm_l, sh_l, side_s=1, sc=sc_r)

    p_sh_l  = Vector((.94, .02, z_w + .96))
    p_elb_l = Vector((.96, -.24, z_w + .48))
    p_wrs_l = REIN_HAND_PT.copy()
    build_giong_arm_segments(arm_l, p_sh_l, p_elb_l, p_wrs_l, side_s=1, sc=sc_r,
                             heavy_shield_gauntlet=True)
    build_sculpted_fist(arm_l, p_wrs_l.x, p_wrs_l.y, p_wrs_l.z, side_s=1, sc=sc_r)
    arm_l.rod(DARK, (p_wrs_l.x - .05, p_wrs_l.y - .04, p_wrs_l.z - .07),
              (p_wrs_l.x + .04, p_wrs_l.y - .04, p_wrs_l.z + .07), .024, 6, .024, level=1)

    m.part('AirMuzzle', torso, (0.0, -1.25, 4.42))

    # --- Mounted Cavalry Combat, Thiết Mã Phun Hỏa & Đằng Vân Xung Kích Leap Slam! ---
    waves(arm_r, 'idle_loop', 'rx', 1.8)
    waves(sp_piv, 'idle_loop', 'rx', -1.2)
    arm_r.motion('move_loop', 'rx', [(0, -8), (.50, -14), (1, -8)])
    sp_piv.motion('move_loop', 'rx', [(0, 16), (.50, 22), (1, 16)])

    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -52.0), (.52, -16.0), (.82, -8.0), (1.00, 0.0)])
    arm_r.motion('fire_ground', 'rz', [(0.00, 0.0), (.22, -36.0), (.52, 48.0), (.82, 16.0), (1.00, 0.0)])
    sp_piv.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, 12.0), (.52, 56.0), (.82, 18.0), (1.00, 0.0)])

    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -76.0), (.64, -52.0), (1.00, 0.0)])
    sp_piv.motion('fire_air', 'rx', [(0.00, 0.0), (.20, 44.0), (.64, 28.0), (1.00, 0.0)])

    # SKILL 1 — THIẾT MÃ PHUN HỎA (giong_mounted_thiet_ma_phun_hoa):
    # Couches Iron-Bamboo Spear forward-ready while Iron Steed sweeps 60° plasma flame cone!
    arm_r.motion('skill_1', 'rx', [(0.00, 0.0), (.16, -24.0), (.84, -24.0), (1.00, 0.0)])
    sp_piv.motion('skill_1', 'rx', [(0.00, 0.0), (.16, 36.0), (.84, 36.0), (1.00, 0.0)])

    # SKILL 2 — ĐẰNG VÂN XUNG KÍCH (giong_mounted_dang_van_xung_kich):
    # Raises Iron-Bamboo Spear high during airborne jet-leap (t=0.24..0.58) -> SLAMS DOWN on impact (t=0.72)!
    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.24, -84.0), (.56, -88.0), (.72, -16.0), (.86, -12.0), (1.00, 0.0)])
    sp_piv.motion('skill_2', 'rx', [(0.00, 0.0), (.24, 16.0), (.56, 20.0), (.72, 68.0), (.86, 52.0), (1.00, 0.0)])

    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.74, -20.0), (1.00, -20.0)])
    sp_piv.motion('fold', 'rx', [(0.00, 0.0), (.74, 16.0), (1.00, 16.0)])
    arm_r.motion('deploy', 'rx', [(0.00, -20.0), (.74, 0.0), (1.00, 0.0)])
    sp_piv.motion('deploy', 'rx', [(0.00, 16.0), (.74, 0.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Thánh Gióng Mounted (Iron Steed Cavalry Titan) Assembly
# ---------------------------------------------------------------------------

def build_thanh_giong_mounted(lod):
    m = Model('ThanhGiongMountedTitan', 104, lod)
    horse = m.part('IronSteedBody', m.root, (0.0, .96, 1.40))

    build_iron_steed(m, horse)
    build_mounted_giong_rider(m, horse)

    waves(horse, 'idle_loop', 'z', .026)
    waves(horse, 'move_loop', 'z', .082, cycles=2)
    waves(horse, 'move_loop', 'rx', 5.2, cycles=2)

    # SKILL 1 (Thiết Mã Phun Hỏa): Braced recoil stance while breathing flame cone
    horse.motion('skill_1', 'z',  [(0.00, 0.0), (.16, -.08), (.84, -.08), (1.00, 0.0)])
    horse.motion('skill_1', 'rx', [(0.00, 0.0), (.16, -6.0), (.84, -6.0), (1.00, 0.0)])

    # SKILL 2 (Đằng Vân Xung Kích): FULL 4-BOOSTER AIRBORNE JET LEAP (+1.15m!) -> SLAM LANDING!
    horse.motion('skill_2', 'z', [
        (0.00, 0.0), (.12, -.16), (.28, .92), (.46, 1.15), (.62, .72), (.74, -.12), (.86, 0.0), (1.00, 0.0),
    ])
    horse.motion('skill_2', 'rx', [
        (0.00, 0.0), (.12, -8.0), (.28, -22.0), (.48, -6.0), (.64, 18.0), (.74, 4.0), (.86, 0.0), (1.00, 0.0),
    ])

    horse.motion('fold',   'z', [(0.00, 0.0), (.74, -.74), (1.00, -.74)])
    horse.motion('deploy', 'z', [(0.00, -.74), (.74, 0.0), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='thanh_giong_mounted',
        build_fn=build_thanh_giong_mounted,
        theme=GIONG_THEME,
        accent_cfg=GIONG_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.64, -1, .44)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )