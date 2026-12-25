"""Standalone Titan Wukong script (strictly aligned to Wukong_3d.png).
Uses shared heroic chassis & Blender 5 safe exporter from titan_core.py.
Local -Y is forward, +Z is up.
"""
from pathlib import Path
from math import cos, sin, pi
import argparse
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from titan_core import *

THEME = {
    'bone': (.82, .86, .91),
    'team': (.03, .22, .84),
    'lamp': (.05, .94, 1.0),
}
ACCENT_CFG = {
    'name': 'BS_Gold',
    'color': (.95, .70, .14),
    'metal': .82,
    'rough': .22,
    'alpha': 1.0,
    'emission': 0.0,
}
REF_IMAGE = 'Wukong_3d.png'


# ---------------------------------------------------------------------------
# Precision orthonormal geometry helpers (guaranteed outward normals)
# ---------------------------------------------------------------------------

def ortho_basis(axis, up_hint=Vector((0, 0, 1))):
    """Return a guaranteed right-handed orthonormal basis (e1, e2, e3) with e3 = unit(axis)."""
    e3 = axis.normalized()
    ref = up_hint if abs(e3.dot(up_hint.normalized())) < .92 else Vector((0, 1, 0))
    e1 = ref.cross(e3).normalized()
    e2 = e3.cross(e1).normalized()
    return e1, e2, e3


def oriented_prism(part, m, center, e1, e2, e3, sections, chamfer_ratio=.18, level=2):
    """Sweep convex cross-sections along right-handed (e1, e2, e3).
    sections: [(pos_along_e3, size_e1, size_e2)] in strictly increasing pos order.
    """
    if part.lod > level:
        return
    if e1.cross(e2).dot(e3) < 0:
        e2 = -e2
    if part.lod == 2 and len(sections) > 2:
        sections = [sections[0], sections[-1]]
    use_chamfer = chamfer_ratio > 0 and part.lod < 2
    rings = []
    for k, s1, s2 in sections:
        c = chamfer_ratio * min(s1, s2) if use_chamfer else 0.0
        ring = []
        for a, b in corners(s1, s2, c):
            p = center + e1 * a + e2 * b + e3 * k
            ring.append((p.x, p.y, p.z))
        rings.append(ring)
    part.solid(rings, m)


def catmull_point(pts, t):
    """Smooth piecewise cubic interpolation along control points for t in [0, 1]."""
    n = len(pts) - 1
    u = max(0.0, min(1.0, t)) * n
    i = min(int(u), n - 1)
    f = u - i
    p0 = pts[max(0, i - 1)]
    p1 = pts[i]
    p2 = pts[min(n, i + 1)]
    p3 = pts[min(n, i + 2)]
    f2, f3 = f * f, f * f * f
    return (0.5 * ((2 * p1) + (-p0 + p2) * f
                   + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f2
                   + (-p0 + 3 * p1 - 3 * p2 + p3) * f3))


# ---------------------------------------------------------------------------
# Wukong Signature Modules (matching Wukong_3d.png Front / Side / Back)
# ---------------------------------------------------------------------------

def build_wukong_helmet(m, head):
    """Golden Monkey King crown, golden face mask, swept ear fins & twin cyan phoenix plumes."""
    # Golden armored lower jaw/face mask
    slab(head, ACCENT, (0, -.275, 3.56), (.22, .16, .18), rot=(-14, 0, 0),
         chamfer=.04, taper=(.68, .82))
    slab(head, ACCENT, (0, -.285, 3.74), (.36, .10, .07), rot=(12, 0, 0), chamfer=.02)

    # Golden V-crown forehead diadem + glowing cyan central diamond gem
    slab(head, LAMP, (0, -.305, 3.83), (.085, .065, .13), rot=(18, 0, 0), chamfer=.02)
    poly_slab(head, ACCENT, [(0, -.04), (.12, .05), (.04, .34), (-.04, .10)], .055,
              (0, -.20, 3.86), rot=(0, 90, 0))
    for s in (-1, 1):
        # Twin angled golden brow-crown prongs
        head.rod(ACCENT, (s * .07, -.28, 3.80), (s * .27, -.22, 4.10), .055, 6, .014)
        # Golden ear hub + swept cheek/ear wing blades
        head.rod(DARK, (s * .23, -.02, 3.66), (s * .29, -.02, 3.66), .11, 10, .10, level=1)
        head.rod(ACCENT, (s * .28, -.02, 3.66), (s * .315, -.02, 3.66), .095, 10, .085, level=1)
        head.rod(LAMP, (s * .31, -.02, 3.66), (s * .335, -.02, 3.66), .055, 8, .048, level=0)
        head.rod(ACCENT, (s * .25, -.06, 3.68), (s * .44, .18, 4.08), .058, 6, .012)
        # Plume root armored sockets on top of helmet
        head.rod(BONE, (s * .11, -.04, 3.86), (s * .14, -.02, 4.02), .068, 6, .052, level=1)
        head.rod(TEAM, (s * .13, -.02, 3.98), (s * .15, -.01, 4.06), .056, 6, .044, level=1)

    # Twin long sweeping glowing cyan Phoenix Plumes (parented to Head for fluid sway)
    plumes = []
    for s, label in ((-1, 'R'), (1, 'L')):
        root = (s * .14, -.01, 4.02)
        plume = m.part('Plume' + label, head, root)
        ctrl = [
            Vector((s * .14, -.01, 4.02)),
            Vector((s * .30, .14, 4.54)),
            Vector((s * .58, .38, 4.94)),
            Vector((s * .90, .64, 4.78)),
            Vector((s * 1.12, .88, 4.34)),
            Vector((s * 1.24, 1.14, 4.04)),
        ]
        steps = 10 if m.lod == 0 else (7 if m.lod == 1 else 5)
        pts = [catmull_point(ctrl, k / steps) for k in range(steps + 1)]
        for k in range(steps):
            a, b = pts[k], pts[k + 1]
            frac = k / steps
            r0 = .052 * (1.0 - .62 * frac)
            r1 = .052 * (1.0 - .62 * ((k + 1) / steps))
            # Glowing cyan inner energy quill
            plume.rod(LAMP, tuple(a), tuple(b), r0, 6, r1)
            # Swept ceramic-white feather vane blades along the spine (LOD 0-1)
            if m.lod <= 1 and k < steps - 1:
                seg_vec = b - a
                seg_len = seg_vec.length
                e1, e2, e3 = ortho_basis(seg_vec, Vector((0, 0, 1)))
                vane_w = (.15 + .07 * sin(frac * pi)) * (1.0 - .45 * frac)
                mid = (a + b) * .5
                oriented_prism(
                    plume, BONE if k % 2 == 0 else LAMP, mid, e1, e2, e3,
                    [(-seg_len * .52, vane_w * .75, .026),
                     (0.0, vane_w, .032),
                     (seg_len * .52, vane_w * .70, .022)],
                    chamfer_ratio=0.0, level=1)
        plumes.append((plume, s))
    return plumes


def build_wukong_backpack(m, yaw):
    """High-mobility twin-pylon thruster pack + articulated gold-tipped booster fins."""
    fins = []
    for s, label in ((-1, 'R'), (1, 'L')):
        # Tall angled upper intake pylons rising behind shoulders (matches Back View)
        p_base = Vector((s * .38, .58, 3.32))
        p_top = Vector((s * .52, .68, 4.06))
        e1, e2, e3 = ortho_basis(p_top - p_base, Vector((0, -1, 0)))
        mid = (p_base + p_top) * .5
        h_len = (p_top - p_base).length
        oriented_prism(yaw, BONE, mid, e1, e2, e3,
                       [(-h_len * .5, .28, .26), (h_len * .36, .24, .22), (h_len * .5, .18, .18)],
                       chamfer_ratio=.18)
        # Royal blue top cap on pylon
        oriented_prism(yaw, TEAM, p_top - e3 * .06, e1, e2, e3,
                       [(-.07, .24, .21), (.07, .17, .16)], chamfer_ratio=.16, level=1)
        # Rear dark radiator vent housing + horizontal fins (Back View detail)
        oriented_prism(yaw, DARK, mid + Vector((0, .11, 0)), e1, e2, e3,
                       [(-h_len * .36, .16, .08), (h_len * .32, .14, .08)],
                       chamfer_ratio=.10, level=1)
        for j in range(4):
            f_z = -h_len * .24 + j * (h_len * .16)
            oriented_prism(yaw, STEEL, mid + e3 * f_z + Vector((0, .145, 0)), e1, e2, e3,
                           [(-.02, .13, .035), (.02, .13, .035)], chamfer_ratio=0.0, level=0)

        # Side glowing circular booster hub (Side View detail)
        yaw.rod(DARK, (s * .44, .56, 3.12), (s * .58, .58, 3.14), .17, 10, .15, level=1)
        yaw.rod(LAMP, (s * .56, .58, 3.14), (s * .61, .59, 3.15), .105, 8, .095, level=0)

        # Articulated swept mechanical thruster wing-fins with metallic gold tips
        pivot = (s * .46, .58, 3.04)
        fin = m.part('Fin' + label, yaw, pivot)
        # Primary lower long swept blade (white + royal blue + gold tip)
        f_root = Vector((s * .46, .58, 3.02))
        f_tip = Vector((s * 1.12, 1.06, 2.38))
        fe1, fe2, fe3 = ortho_basis(f_tip - f_root, Vector((0, 0, 1)))
        f_len = (f_tip - f_root).length
        f_mid = (f_root + f_tip) * .5
        oriented_prism(fin, BONE, f_mid, fe1, fe2, fe3,
                       [(-f_len * .5, .07, .22), (f_len * .22, .065, .20), (f_len * .46, .04, .08)],
                       chamfer_ratio=.14)
        oriented_prism(fin, TEAM, f_mid + fe2 * .05, fe1, fe2, fe3,
                       [(-f_len * .44, .082, .09), (f_len * .28, .072, .08)],
                       chamfer_ratio=.10, level=1)
        oriented_prism(fin, ACCENT, f_tip - fe3 * .09, fe1, fe2, fe3,
                       [(-.08, .055, .13), (.11, .025, .04)], chamfer_ratio=.12)

        # Upper shorter royal-blue & white stabilizer fin
        u_root = Vector((s * .46, .60, 3.14))
        u_tip = Vector((s * 1.06, 1.00, 3.06))
        ue1, ue2, ue3 = ortho_basis(u_tip - u_root, Vector((0, 0, 1)))
        u_len = (u_tip - u_root).length
        oriented_prism(fin, TEAM, (u_root + u_tip) * .5, ue1, ue2, ue3,
                       [(-u_len * .5, .06, .16), (u_len * .30, .05, .14), (u_len * .5, .025, .04)],
                       chamfer_ratio=.12, level=1)
        oriented_prism(fin, LAMP, (u_root + u_tip) * .5, ue1, ue2, ue3,
                       [(-u_len * .36, .072, .035), (u_len * .26, .06, .025)],
                       chamfer_ratio=0.0, level=0)
        fins.append((fin, s))
    return fins


def build_wukong_armor_upgrades(m, yaw, arm_r, arm_l):
    """Sharp upturned samurai-mecha pauldrons, golden trims & forearm energy bracers."""
    # Chest golden collarbone accent bars
    for s in (-1, 1):
        slab(yaw, ACCENT, (s * .38, -.26, 3.39), (.24, .10, .055), rot=(8, s * 14, 0),
             chamfer=.015, level=1)

    # Sharp angular upturned pauldrons mounted directly on ArmR / ArmL (zero floating!)
    for arm, s in ((arm_r, -1), (arm_l, 1)):
        # Main upturned angular shoulder shield
        slab(arm, BONE, (s * 1.10, 0.0, 3.34), (.74, .66, .24), rot=(0, -s * 28, 0),
             chamfer=.07, taper=(.88, .92))
        # Crisp royal-blue upper edge crest
        slab(arm, TEAM, (s * 1.16, 0.0, 3.45), (.78, .68, .10), rot=(0, -s * 30, 0),
             chamfer=.04, taper=(.90, .94))
        # Metallic gold lower wing-flare trim
        slab(arm, ACCENT, (s * 1.24, 0.0, 3.16), (.34, .56, .09), rot=(0, -s * 16, 0),
             chamfer=.03, level=1)
        # Forward circular mechanical shoulder disc (matches Front View)
        arm.rod(DARK, (s * .96, -.28, 3.18), (s * .96, -.36, 3.18), .145, 10, .135, level=1)
        arm.rod(STEEL, (s * .96, -.35, 3.18), (s * .96, -.38, 3.18), .085, 8, .08, level=0)
        # Glowing outer shoulder slit
        slab(arm, LAMP, (s * 1.38, -.08, 3.38), (.07, .24, .055), rot=(0, -s * 28, 0), level=0)

    # Forearm royal-blue & glowing cyan armor guards (aligned exactly to forearm slope)
    slab(arm_r, TEAM, (-1.12, -.20, 2.38), (.14, .42, .22), rot=(-48, 6, 0), chamfer=.03, level=1)
    slab(arm_r, LAMP, (-1.16, -.22, 2.36), (.05, .20, .06), rot=(-48, 6, 0), level=0)
    slab(arm_l, TEAM, (1.13, -.09, 2.28), (.14, .24, .44), rot=(-18, -5, 0), chamfer=.03, level=1)
    slab(arm_l, LAMP, (1.17, -.09, 2.28), (.05, .07, .22), rot=(-18, -5, 0), level=0)

    # Subtle gold shin/knee trim stripes (matching Wukong_3d.png legs)
    for s, label in ((-1, 'R'), (1, 'L')):
        thigh = m.parts['Thigh' + label]
        shin = m.parts['Shin' + label]
        slab(thigh, ACCENT, (s * .56, -.10, 1.56), (.07, .24, .07), rot=(-8, -s * 8, 0), level=1)
        slab(shin, ACCENT, (s * .49, -.33, 1.10), (.24, .07, .055), rot=(-10, 0, 0), level=1)


def build_monkey_tail(m, hips):
    """Articulated 12-segment mechanical monkey tail curving clear behind the left leg."""
    root = (0.0, .28, 2.12)
    tail = m.part('Tail', hips, root)
    # Control points sweep down-back, staying at y >= +0.62 behind left calf (zero leg clipping!)
    ctrl = [
        Vector((0.00, .28, 2.12)),
        Vector((.14, .58, 1.82)),
        Vector((.46, .80, 1.48)),
        Vector((.88, .82, 1.24)),
        Vector((1.22, .68, 1.18)),
        Vector((1.34, .52, 1.40)),
    ]
    segs = 12 if m.lod == 0 else (8 if m.lod == 1 else 5)
    pts = [catmull_point(ctrl, k / segs) for k in range(segs + 1)]

    # Tail base armored socket on rear pelvis
    tail.rod(TEAM, (0.0, .24, 2.14), tuple(pts[1]), .11, 8, .085)

    for k in range(segs):
        a, b = pts[k], pts[k + 1]
        frac = k / segs
        r_core = .062 * (1.0 - .30 * frac)
        # Dark flexible mechanical spine core
        tail.rod(DARK, tuple(a), tuple(b), r_core, 6, r_core * .96)
        # Armored ceramic white vertebrae ring at segment midpoint
        seg_vec = b - a
        seg_len = seg_vec.length
        e1, e2, e3 = ortho_basis(seg_vec)
        mid = (a + b) * .5
        w_ring = .145 * (1.0 - .28 * frac)
        mat = TEAM if k == segs - 1 else (BONE if k % 2 == 0 else SILVER)
        oriented_prism(tail, mat, mid, e1, e2, e3,
                       [(-seg_len * .34, w_ring, w_ring), (seg_len * .34, w_ring * .94, w_ring * .94)],
                       chamfer_ratio=.24, level=2 if k % 2 == 0 else 1)

    # Glowing cyan energy tip on tail end
    tip_dir = (pts[-1] - pts[-2]).normalized()
    tail.rod(LAMP, tuple(pts[-1]), tuple(pts[-1] + tip_dir * .14), .058, 8, .036)
    return tail


def build_ruyi_staff(m, arm_r):
    """Precision full-length Ruyi Jingu Bang power staff held cleanly in Right Fist."""
    # Right fist center in titan_core.py is (-1.02, -.46, 2.15)
    p_grip = Vector((-1.04, -.48, 2.15))
    # Slight outward-forward rake clears the right pauldron (+0.29m) AND stays above floor (z >= 0.16m)
    u_staff = Vector((-0.09, -0.10, 0.99)).normalized()
    e1, e2, e3 = ortho_basis(u_staff, Vector((1, 0, 0)))

    staff = m.part('Staff', arm_r, tuple(p_grip))

    # 1. Long Segmented Central Shaft (-1.34m to +1.34m around grip)
    staff.rod(DARK, tuple(p_grip - e3 * 1.34), tuple(p_grip + e3 * 1.34), .058, 10, .058)
    # Metallic gold central handgrip collars flanking the fist
    for s in (-1, 1):
        p0 = p_grip + e3 * (s * .13)
        p1 = p_grip + e3 * (s * .21)
        staff.rod(ACCENT, tuple(p0), tuple(p1), .082, 10, .078)
    # Metallic silver sleeves & glowing cyan energy rings along shaft
    for d in (-.96, -.52, .52, .96):
        staff.rod(SILVER, tuple(p_grip + e3 * (d - .18)), tuple(p_grip + e3 * (d + .18)),
                  .066, 8, .066, level=1)
        staff.rod(LAMP, tuple(p_grip + e3 * (d - .03)), tuple(p_grip + e3 * (d + .03)),
                  .072, 8, .072, level=0)

    # 2. Heavy Twin Power-Emitter Caps on BOTH Ends (matching Wukong_3d.png Detail Breakdown)
    for s in (-1, 1):
        end_dir = e3 * s
        # Stepped ceramic + golden transition collar
        staff.rod(BONE, tuple(p_grip + end_dir * 1.24), tuple(p_grip + end_dir * 1.40), .098, 10, .118)
        staff.rod(ACCENT, tuple(p_grip + end_dir * 1.38), tuple(p_grip + end_dir * 1.44), .124, 10, .124, level=1)
        staff.rod(TEAM, tuple(p_grip + end_dir * 1.44), tuple(p_grip + end_dir * 1.50), .118, 10, .114, level=1)

        # Dark octagonal plasma chamber core
        c_chamber = p_grip + end_dir * 1.69
        oriented_prism(staff, DARK, c_chamber, e1, e2, e3,
                       [(-.21, .21, .21), (.21, .21, .21)], chamfer_ratio=.24)

        # 4 glowing cyan energy bars recessed around the 4 sides + 4 white/blue armor clamp ribs
        for k in range(4):
            ang = k * pi / 2
            ang_rib = ang + pi / 4
            radial = e1 * cos(ang) + e2 * sin(ang)
            tang = -e1 * sin(ang) + e2 * cos(ang)
            p_bar = c_chamber + radial * .108
            oriented_prism(staff, LAMP, p_bar, radial, tang, e3,
                           [(-.14, .028, .055), (.14, .028, .055)], chamfer_ratio=0.0, level=0)

            r_rib = e1 * cos(ang_rib) + e2 * sin(ang_rib)
            t_rib = -e1 * sin(ang_rib) + e2 * cos(ang_rib)
            p_rib = c_chamber + r_rib * .118
            oriented_prism(staff, BONE, p_rib, r_rib, t_rib, e3,
                           [(-.19, .052, .072), (.19, .052, .072)], chamfer_ratio=.14, level=1)

        # Broad outer emitter head & glowing cyan energy emitter lens
        staff.rod(BONE, tuple(p_grip + end_dir * 1.88), tuple(p_grip + end_dir * 1.98), .136, 12, .128)
        staff.rod(TEAM, tuple(p_grip + end_dir * 1.97), tuple(p_grip + end_dir * 2.01), .118, 12, .110, level=1)
        staff.rod(LAMP, tuple(p_grip + end_dir * 2.00), tuple(p_grip + end_dir * 2.05), .092, 10, .078)

        # Crackling lightning arcs hugging both power caps (LOD 0)
        for k in range(2):
            a0 = k * pi + .4
            r0 = e1 * cos(a0) + e2 * sin(a0)
            r1 = e1 * cos(a0 + 1.1) + e2 * sin(a0 + 1.1)
            r2 = e1 * cos(a0 + 2.2) + e2 * sin(a0 + 2.2)
            q0 = p_grip + end_dir * 1.46 + r0 * .145
            q1 = p_grip + end_dir * 1.70 + r1 * .175
            q2 = p_grip + end_dir * 1.96 + r2 * .145
            staff.rod(LAMP, tuple(q0), tuple(q1), .015, 4, .012, level=0)
            staff.rod(LAMP, tuple(q1), tuple(q2), .014, 4, .010, level=0)

    m.part('GroundMuzzle', staff, tuple(p_grip + e3 * 2.08))
    return staff


# ---------------------------------------------------------------------------
# Main Wukong Model Assembly & Animations
# ---------------------------------------------------------------------------

def build_wukong(lod):
    m = Model('Wukong', 26, lod)
    rig = build_heroic_chassis(m)
    hips, yaw, head, arm_r, arm_l = (
        rig['hips'], rig['yaw'], rig['head'], rig['arm_r'], rig['arm_l']
    )

    plumes = build_wukong_helmet(m, head)
    fins = build_wukong_backpack(m, yaw)
    build_wukong_armor_upgrades(m, yaw, arm_r, arm_l)
    tail = build_monkey_tail(m, hips)
    staff = build_ruyi_staff(m, arm_r)

    # --- Wukong Agile Martial Animations (strictly 1 axis per part per clip) ---
    # Dynamic staff whip-strike in fire_ground
    arm_r.motion('fire_ground', 'rx', [(0, 0), (.18, 42), (.44, -76), (.78, -16), (1, 0)])
    staff.motion('fire_ground', 'rx', [(0, 0), (.18, 28), (.44, -64), (.78, -12), (1, 0)])
    arm_l.motion('fire_ground', 'rx', [(0, 0), (.20, -34), (.58, -24), (1, 0)])
    yaw.motion('fire_ground', 'rz', [(0, 0), (.18, 18), (.44, -26), (.80, -6), (1, 0)])

    # Tuck staff safely upward-forward during crouch deploy/fold so bottom tip never hits floor
    fold_anim(staff, 'rx', 34)

    # Articulated tail sway & combat whip
    waves(tail, 'idle_loop', 'rz', 9)
    waves(tail, 'move_loop', 'rz', 16)
    tail.motion('fire_ground', 'rz', [(0, 0), (.18, -22), (.46, 26), (1, 0)])
    fold_anim(tail, 'rx', 24)

    # Phoenix plumes secondary trail motion
    for plume, s in plumes:
        waves(plume, 'idle_loop', 'rx', 4.5, phase=0.0 if s < 0 else .4)
        waves(plume, 'move_loop', 'rx', 9.0, phase=0.0 if s < 0 else .3)
        plume.motion('fire_ground', 'rx', [(0, 0), (.22, -12), (.52, 16), (1, 0)])
        fold_anim(plume, 'rx', -26)

    # Backpack booster fins flare & tuck
    for fin, s in fins:
        waves(fin, 'idle_loop', 'rz', -s * 3.0)
        fin.motion('fire_ground', 'rz', [(0, 0), (.20, s * 14), (.62, s * 8), (1, 0)])
        fold_anim(fin, 'rz', -s * 38)

    return m


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument('--no-render', action='store_true')
    args = parser.parse_args(argv)

    end_frame = reset_clips()
    run_build(
        slug='wukong',
        blend_name='BattleSpace_Wukong.blend',
        build_fn=build_wukong,
        theme=THEME,
        accent_cfg=ACCENT_CFG,
        frame_end=end_frame,
        light_scale=2.2,
        ref_image=REF_IMAGE,
        do_render=not args.no_render,
    )