"""Shared library for all standalone Titan scripts and the shared Command HQ."""
from pathlib import Path
from math import cos, sin, pi, sqrt, radians, atan2, acos
import sys
import traceback
import bpy
from mathutils import Vector, Euler

sys.dont_write_bytecode = True

SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from studio import *
from forge import *
from export import attach_clips

REF_DIRS = [ART / 'references', ART / 'refs', SRC_DIR]

# 4th material slot (index 7 -> group 3 in studio.assemble, stays within material_limit=4)
ACCENT = 7
BASE_PALETTE = list(PALETTE[:7])
if len(PALETTE) == 7:
    PALETTE.append((.12, .88, 1.0))

BASE_CLIPS = {
    'idle_loop': (1, 48),
    'move_loop': (61, 24),
    'fire_ground': (97, 12),
    'fire_air': (121, 16),
    'deploy': (145, 36),
    'fold': (190, 36),
}


def reset_clips(extra_clips=None):
    """Reset forge.CLIPS cleanly and return final timeline end frame."""
    CLIPS.clear()
    CLIPS.update(BASE_CLIPS)
    if extra_clips:
        CLIPS.update(extra_clips)
    return max(start + dur for start, dur in CLIPS.values()) + 6


def apply_palette(theme, accent_rgb):
    for idx, rgb in enumerate(BASE_PALETTE):
        PALETTE[idx] = rgb
    for key, idx in [('ink', INK), ('dark', DARK), ('steel', STEEL),
                     ('silver', SILVER), ('bone', BONE), ('team', TEAM), ('lamp', LAMP)]:
        if key in theme:
            PALETTE[idx] = theme[key]
    PALETTE[ACCENT] = accent_rgb


def build_materials(theme, accent_cfg):
    """Build 4 materials: BS_Alloy (vertex), BS_Team, BS_Optic, + custom 4th accent."""
    apply_palette(theme, accent_cfg['color'])
    mats = create_materials()

    rgb = accent_cfg['color']
    alpha = accent_cfg.get('alpha', 1.0)
    mat = bpy.data.materials.new(accent_cfg.get('name', 'BS_Accent'))
    if mat.node_tree is None:
        mat.use_nodes = True
    mat.diffuse_color = (*rgb, alpha)
    bs = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value = (*rgb, 1.0)
    bs.inputs['Metallic'].default_value = accent_cfg.get('metal', .25)
    bs.inputs['Roughness'].default_value = accent_cfg.get('rough', .28)
    if alpha < 1.0:
        bs.inputs['Alpha'].default_value = alpha
    emit = accent_cfg.get('emission', 0.0)
    if emit > 0.0:
        bs.inputs['Emission Color'].default_value = (*rgb, 1.0)
        bs.inputs['Emission Strength'].default_value = emit
    mats.append(mat)
    return mats


# ---------------------------------------------------------------------------
# Convex hard-surface geometry helpers
# ---------------------------------------------------------------------------

def slab(part, m, center, size, rot=(0, 0, 0), chamfer=0.0, taper=(1.0, 1.0), level=2):
    if part.lod > level:
        return
    w, d, h = size
    if part.lod == 2 or (part.lod == 1 and min(w, d) < .30):
        chamfer = 0.0
    rot_m = Euler((radians(rot[0]), radians(rot[1]), radians(rot[2]))).to_matrix()
    cx, cy, cz = center
    tx, ty = taper
    rings = []
    for k, sx, sy in ((-h * .5, 1.0, 1.0), (h * .5, tx, ty)):
        c_val = chamfer * min(sx, sy) if chamfer > 0 else 0.0
        ring = []
        for a, b in corners(w * sx, d * sy, c_val):
            p = rot_m @ Vector((a, b, k))
            ring.append((cx + p.x, cy + p.y, cz + p.z))
        rings.append(ring)
    part.solid(rings, m)


def poly_slab(part, m, pts_xy, thickness, center, rot=(0, 0, 0), level=2):
    if part.lod > level:
        return
    area = sum(a * d - b * c for (a, b), (c, d) in zip(pts_xy, pts_xy[1:] + pts_xy[:1]))
    if area < 0:
        pts_xy = list(reversed(pts_xy))
    rot_m = Euler((radians(rot[0]), radians(rot[1]), radians(rot[2]))).to_matrix()
    cx, cy, cz = center
    hz = thickness * .5
    rings = []
    for k in (-hz, hz):
        ring = []
        for a, b in pts_xy:
            p = rot_m @ Vector((a, b, k))
            ring.append((cx + p.x, cy + p.y, cz + p.z))
        rings.append(ring)
    part.solid(rings, m)


def orb(part, m, center, r, n=10, level=2):
    if part.lod > level:
        return
    cx, cy, cz = center
    seg = [n, max(6, n - 2), 4][part.lod]
    rings = []
    for lat in (-.88, -.45, 0.0, .45, .88):
        rad = r * sqrt(max(.04, 1.0 - lat * lat))
        z = cz + r * lat
        rings.append([(cx + rad * cos(2 * pi * k / seg),
                       cy + rad * sin(2 * pi * k / seg), z) for k in range(seg)])
    part.solid(rings, m)


def fold_anim(part, axis, val, deploy_clip='deploy', fold_clip='fold',
              pause=.18, overshoot=-.04):
    """Symmetric deploy/fold keyframe curve (supports custom per-Titan clip names)."""
    keys = [(0, val), (pause, val * .92), (.78, val * overshoot), (1, 0)]
    part.motion(deploy_clip, axis, keys)
    part.motion(fold_clip, axis, [(1 - t, v) for t, v in reversed(keys)])


def build_lightning_wing(m, parent, side, label, pivot, scale=1.0):
    """Multi-layered angular mechanical wing (shared by Zeus & Commander HQ)."""
    s = side
    px, py, pz = pivot
    wing = m.part('Wing' + label, parent, pivot)
    wing.hub(px + s * .12 * scale, py + .02 * scale, pz + .02 * scale, .16 * scale, s, 1)
    slab(wing, DARK, (px + s * .22 * scale, py + .04 * scale, pz + .04 * scale),
         (.36 * scale, .16 * scale, .24 * scale), rot=(0, -s * 18, s * 10), chamfer=.04 * scale)

    specs = [
        (1.98, .28, 38, .06, TEAM, True),
        (1.76, .25, 25, .09, TEAM, True),
        (1.50, .23, 12, .12, TEAM, True),
        (1.22, .21, -1, .15, BONE, False),
        (.96, .19, -14, .18, BONE, False),
    ]
    for idx, (length, width, pitch_deg, y_off, mat, glow) in enumerate(specs):
        l, w = length * scale, width * scale
        ang = radians(pitch_deg)
        pts = [(0.0, -w * .32), (s * l * .68, -w * .48), (s * l, 0.0),
               (s * l * .78, w * .46), (0.0, w * .36)]
        rot = (8, -s * pitch_deg, s * (12 + idx * 1.5))
        origin = (px + s * (.12 + idx * .03) * scale,
                  py + (.04 + y_off) * scale,
                  pz + (.06 - idx * .09) * scale)
        poly_slab(wing, mat, pts, .065 * scale, origin, rot=rot, level=2 if idx < 3 else 1)

        if mat == TEAM:
            inner_pts = [(0.0, -w * .26), (s * l * .46, -w * .34), (s * l * .58, 0.0),
                         (s * l * .48, w * .32), (0.0, w * .28)]
            poly_slab(wing, BONE, inner_pts, .088 * scale,
                      (origin[0], origin[1] - .015 * scale, origin[2]), rot=rot, level=1)
        if glow:
            dx = s * l * .72 * cos(ang)
            dz = l * .72 * sin(ang)
            wing.rod(LAMP,
                     (origin[0] + s * .14 * scale, origin[1] - .02 * scale, origin[2]),
                     (origin[0] + dx, origin[1] + .10 * scale, origin[2] + dz),
                     .026 * scale, 6, .012 * scale, level=0)

    for j in range(3):
        l2 = (.76 - j * .14) * scale
        rot2 = (12, -s * (26 - j * 14), s * 16)
        pts2 = [(0, -.08 * scale), (s * l2 * .7, -.11 * scale), (s * l2, 0),
                (s * l2 * .7, .10 * scale), (0, .08 * scale)]
        poly_slab(wing, BONE, pts2, .055 * scale,
                  (px + s * (.18 + j * .06) * scale, py - .04 * scale, pz - (.02 + j * .09) * scale),
                  rot=rot2, level=1)
    return wing


def build_tesla_coil(part, base_pt, tip_pt, scale=1.0, arc_targets=()):
    """5-ring Tesla coil + glowing plasma orb + optional lightning arcs."""
    base = Vector(base_pt)
    tip = Vector(tip_pt)
    axis = tip - base
    part.rod(DARK, tuple(base - axis * .08), tuple(base + axis * .12), .14 * scale, 10, .11 * scale)
    part.rod(STEEL, tuple(base + axis * .08), tuple(tip - axis * .04), .048 * scale, 8, .036 * scale)
    for j in range(5):
        f = .20 + j * .155
        rad = (.135 - j * .014) * scale
        part.rod(BONE, tuple(base + axis * (f - .026)), tuple(base + axis * (f + .026)),
                 rad, 10, rad * .92, level=1 if j % 2 else 2)
        part.rod(LAMP, tuple(base + axis * (f + .026)), tuple(base + axis * (f + .055)),
                 rad * .72, 8, rad * .68, level=0)
    orb(part, LAMP, tuple(tip), .095 * scale, 10)
    for mid_pt, end_pt in arc_targets:
        part.rod(LAMP, tuple(tip), mid_pt, .018 * scale, 4, .014 * scale, level=0)
        part.rod(LAMP, mid_pt, end_pt, .016 * scale, 4, .010 * scale, level=0)


# ---------------------------------------------------------------------------
# Shared Heroic Mecha Chassis (used by every standalone titan_<name>.py)
# ---------------------------------------------------------------------------

def build_heroic_leg(model, parent, side, label, phase):
    s = side
    hip, knee, foot = (s * .43, 0.0, 2.16), (s * .49, -.16, 1.24), (s * .55, .02, .24)
    x, y, z = hip
    i, j, k = knee
    a, b, c = foot

    thigh = model.part('Thigh' + label, parent, hip)
    shin = model.part('Shin' + label, thigh, knee)
    sole = model.part('Foot' + label, shin, foot)

    thigh.rod(DARK, hip, knee, .16, 8, .14)
    thigh.rod(STEEL, (x, y + .11, z - .06), (i, j + .12, k + .06), .075, 6, level=1)
    mx, my, mz = (x + i) * .5, (y + j) * .5, (z + k) * .5
    slab(thigh, BONE, (mx, my - .04, mz + .03), (.34, .38, .76), rot=(-8, -s * 4, 0),
         chamfer=.07, taper=(.88, .92))
    slab(thigh, BONE, (mx + s * .14, my + .02, mz + .06), (.14, .32, .62), rot=(-8, -s * 8, 0),
         chamfer=.03, level=1)
    slab(thigh, DARK, (mx, my + .16, mz - .04), (.24, .14, .56), rot=(-8, 0, 0),
         chamfer=.03, level=1)
    thigh.hub(x + s * .17, y, z, .16, s, 1)

    shin.rod(INK, knee, foot, .15, 8, .12)
    shin.hub(i + s * .18, j, k, .17, s)
    shin.hub(i - s * .17, j, k, .14, -s, 1)
    slab(shin, TEAM, (i, j - .19, k + .06), (.26, .16, .34), rot=(16, 0, 0),
         chamfer=.05, taper=(.80, .85))
    slab(shin, BONE, (i, j - .14, k - .14), (.28, .18, .24), rot=(-10, 0, 0),
         chamfer=.04, level=1)
    slab(shin, LAMP, (i, j - .24, k - .11), (.15, .04, .055), rot=(-10, 0, 0), level=0)

    sx, sy, sz = (i + a) * .5, (j + b) * .5, (k + c) * .5
    slab(shin, BONE, (sx, sy - .03, sz + .02), (.38, .44, .82), rot=(10, -s * 3, 0),
         chamfer=.08, taper=(.86, .90))
    slab(shin, BONE, (sx + s * .16, sy + .03, sz - .04), (.16, .40, .74), rot=(10, -s * 6, 0),
         chamfer=.04, level=1)
    slab(shin, TEAM, (a, b - .14, c + .16), (.34, .22, .22), rot=(18, 0, 0), chamfer=.04)
    slab(shin, DARK, (sx, sy + .22, sz + .06), (.24, .18, .54), rot=(12, 0, 0), chamfer=.04, level=1)
    slab(shin, LAMP, (sx, sy + .30, sz - .06), (.12, .05, .10), rot=(12, 0, 0), level=0)
    poly_slab(shin, TEAM, [(0, 0), (.24, -.34), (.18, -.40), (-.04, -.16)], .08,
              (sx, sy + .26, sz + .16), rot=(0, 90, 0), level=1)

    sole.box(INK, (a, b - .06, .065), (.44, .76, .13), .08)
    slab(sole, BONE, (a, b - .18, .16), (.38, .52, .18), rot=(12, 0, 0), chamfer=.07, taper=(.84, .88))
    slab(sole, TEAM, (a, b - .40, .12), (.30, .28, .15), rot=(22, 0, 0), chamfer=.05, taper=(.78, .82))
    slab(sole, BONE, (a, b + .24, .14), (.32, .28, .16), rot=(-16, 0, 0), chamfer=.05)
    slab(sole, TEAM, (a, b + .34, .09), (.24, .16, .11), rot=(-12, 0, 0), chamfer=.03, level=1)
    sole.hub(a + s * .19, b + .02, c, .13, s, 1)
    sole.hub(a - s * .17, b + .02, c, .11, -s, 1)

    d1 = sqrt((j - y) ** 2 + (k - z) ** 2)
    d2 = sqrt((b - j) ** 2 + (c - k) ** 2)
    t1, t2 = atan2(j - y, z - k), atan2(b - j, k - c)
    direction = 1 if t1 > t2 else -1
    keys = [[], [], []]
    for n in range(25):
        t = n / 24
        u = (t + phase) % 1
        dy = b - y + .22 * (4 * u - 1 if u < .5 else cos((u - .5) * 2 * pi))
        dz = z - c - (.14 * sin((u - .5) * 2 * pi) ** 2 if u > .5 else 0)
        dist = sqrt(dy * dy + dz * dz)

        def angle(length, other):
            return acos(max(-1.0, min(1.0, (length ** 2 + dist ** 2 - other ** 2) / (2 * dist * length))))

        q1 = atan2(dy, dz) + direction * angle(d1, d2) - t1
        q2 = atan2(dy, dz) - direction * angle(d2, d1) - t2
        for store, val in zip(keys, (q1, q2 - q1, -q2)):
            store.append((t, val * 180 / pi))
    for p, values in zip([thigh, shin, sole], keys):
        p.motion('move_loop', 'rx', values)


def build_heroic_chassis(m):
    """Build standard heroic Titan body and return key attachment nodes as a dict."""
    hips = m.part('Pelvis', m.root, (0, 0, 2.16))
    hips.box(DARK, (0, 0, 2.18), (.86, .48, .32), .10)
    slab(hips, BONE, (0, -.25, 2.14), (.28, .18, .44), rot=(-10, 0, 0), chamfer=.05, taper=(.76, .82))
    slab(hips, TEAM, (0, -.33, 2.18), (.18, .08, .22), rot=(-10, 0, 0), chamfer=.02, level=1)
    slab(hips, BONE, (0, .24, 2.18), (.42, .16, .34), rot=(10, 0, 0), chamfer=.06)
    slab(hips, TEAM, (0, .31, 2.22), (.22, .07, .16), rot=(10, 0, 0), chamfer=.02, level=1)
    for s in (-1, 1):
        slab(hips, BONE, (s * .28, -.23, 2.14), (.26, .12, .32), rot=(-14, -s * 10, s * 14),
             chamfer=.04, level=1)
        slab(hips, BONE, (s * .50, .02, 2.20), (.18, .40, .36), rot=(0, -s * 14, 0), chamfer=.05)
        slab(hips, DARK, (s * .56, .02, 2.18), (.07, .26, .22), rot=(0, -s * 14, 0),
             chamfer=.02, level=1)
    hips.shell(DARK, [(-.24, 0, 2.48, .50, .42), (0.0, 0, 2.50, .58, .44), (.24, 0, 2.48, .52, .40)])
    for s in (-1, 1):
        slab(hips, LAMP, (s * .21, -.25, 2.52), (.12, .05, .14), rot=(-8, 0, s * 18), level=0)

    build_heroic_leg(m, hips, -1, 'R', 0.0)
    build_heroic_leg(m, hips, 1, 'L', 0.5)

    yaw, pitch = m.gun(hips, 'Ground', (0, 0, 2.66))
    yaw.shell(DARK, [(-.36, 0, 2.96, .76, .62), (-.06, 0, 3.04, 1.18, .76),
                     (.36, 0, 3.02, 1.06, .72), (.50, 0, 3.00, .74, .54)])
    for s in (-1, 1):
        slab(yaw, BONE, (s * .38, -.28, 3.08), (.52, .34, .44), rot=(12, s * 12, -s * 16),
             chamfer=.06, taper=(.90, .94))
        slab(yaw, LAMP, (s * .36, -.44, 2.94), (.26, .05, .055), rot=(10, 0, -s * 14), level=1)
        slab(yaw, BONE, (s * .36, -.10, 3.36), (.34, .44, .16), rot=(8, s * 14, 0),
             chamfer=.04, level=1)
        slab(yaw, TEAM, (s * .38, -.22, 3.38), (.20, .18, .08), rot=(8, s * 14, 0),
             chamfer=.02, level=1)
    yaw.rod(DARK, (0, -.32, 2.98), (0, -.47, 2.98), .21, 6, .18)
    yaw.rod(LAMP, (0, -.45, 2.98), (0, -.51, 2.98), .14, 6, .12)
    slab(yaw, TEAM, (0, -.38, 3.24), (.32, .16, .20), rot=(22, 0, 0), chamfer=.04)
    yaw.box(DARK, (0, -.04, 3.38), (.34, .34, .22), .08)

    # Backpack & Dual Thrusters
    yaw.box(BONE, (0, .54, 3.04), (.94, .44, .74), .10, bevel=.03)
    yaw.box(TEAM, (0, .62, 3.26), (.66, .34, .26), .06, level=1)
    yaw.box(DARK, (0, .74, 2.94), (.38, .12, .26), .04, level=1)
    yaw.box(LAMP, (0, .80, 2.94), (.22, .04, .10), level=0)
    for s in (-1, 1):
        slab(yaw, DARK, (s * .38, .66, 3.22), (.24, .22, .52), rot=(12, 0, 0), chamfer=.04)
        for j in range(4):
            slab(yaw, STEEL, (s * .38, .77, 3.06 + j * .095), (.16, .04, .035), rot=(12, 0, 0), level=0)
        yaw.rod(DARK, (s * .26, .52, 2.74), (s * .36, .74, 2.48), .15, 10, .19)
        yaw.rod(LAMP, (s * .34, .71, 2.51), (s * .37, .76, 2.45), .12, 8, .10, level=1)

    head = m.part('Head', yaw, (0, -.04, 3.44))
    head.rod(DARK, (0, -.04, 3.38), (0, -.04, 3.54), .13, 8)
    head.shell(BONE, [(-.31, 0, 3.66, .24, .30), (-.14, 0, 3.70, .48, .44),
                      (.18, 0, 3.72, .46, .42), (.30, 0, 3.70, .30, .28)], .22)
    head.box(INK, (0, -.25, 3.65), (.34, .12, .16), .03)
    for s in (-1, 1):
        slab(head, LAMP, (s * .09, -.30, 3.68), (.14, .045, .05), rot=(0, -s * 14, -s * 12))
    slab(head, BONE, (0, -.26, 3.55), (.20, .16, .16), rot=(-14, 0, 0), chamfer=.04, taper=(.72, .85))

    arm_r = m.part('ArmR', pitch, (-.84, 0.0, 3.16))
    arm_l = m.part('ArmL', pitch, (.84, 0.0, 3.16))
    for arm, s in ((arm_r, -1), (arm_l, 1)):
        slab(arm, DARK, (s * .92, 0.0, 3.18), (.44, .54, .34), rot=(0, -s * 14, 0), chamfer=.07)
        slab(arm, BONE, (s * .98, 0.0, 3.26), (.56, .62, .26), rot=(0, -s * 18, 0),
             chamfer=.08, taper=(.86, .92))
        slab(arm, TEAM, (s * 1.04, 0.0, 3.38), (.42, .48, .10), rot=(0, -s * 18, 0),
             chamfer=.05, level=1)
        arm.hub(s * 1.24, 0.0, 3.14, .14, s, 1)
        arm.rod(DARK, (s * .90, 0.0, 3.12), (s * .96, .02, 2.58), .14, 8, .12)
        slab(arm, BONE, (s * .95, -.02, 2.84), (.26, .28, .44), rot=(0, -s * 6, 0), chamfer=.05)
        arm.hub(s * 1.07, .02, 2.56, .12, s, 1)

    arm_r.rod(DARK, (-.96, .02, 2.56), (-1.02, -.40, 2.18), .13, 8, .11)
    slab(arm_r, BONE, (-.99, -.20, 2.38), (.30, .32, .56), rot=(-48, 6, 0), chamfer=.06)
    slab(arm_r, TEAM, (-1.01, -.32, 2.28), (.32, .34, .16), rot=(-48, 6, 0), chamfer=.04, level=1)
    arm_r.box(DARK, (-1.02, -.46, 2.15), (.20, .20, .20), .04)

    arm_l.rod(DARK, (.96, .02, 2.56), (1.00, -.18, 2.02), .13, 8, .11)
    slab(arm_l, BONE, (.99, -.08, 2.29), (.30, .32, .56), rot=(-18, -5, 0), chamfer=.06)
    slab(arm_l, TEAM, (1.00, -.14, 2.12), (.32, .34, .16), rot=(-18, -5, 0), chamfer=.04, level=1)
    arm_l.box(DARK, (1.00, -.20, 1.94), (.20, .20, .20), .04)

    # Default shared idle/walk/crouch animations
    waves(hips, 'idle_loop', 'z', .022)
    waves(head, 'idle_loop', 'rz', 9)
    hips.motion('move_loop', 'z', [(k / 8, .055 * abs(sin(k * pi / 4))) for k in range(9)])
    waves(head, 'move_loop', 'z', .02, 0, 2)
    waves(arm_r, 'move_loop', 'rx', 7)
    waves(arm_l, 'move_loop', 'rx', -11)

    fold_anim(hips, 'z', -.41)
    fold_anim(arm_r, 'ry', -24)
    fold_anim(arm_l, 'ry', 24)
    for label in ('R', 'L'):
        fold_anim(m.parts['Thigh' + label], 'rx', -38)
        fold_anim(m.parts['Shin' + label], 'rx', 76)
        fold_anim(m.parts['Foot' + label], 'rx', -38)

    return {'hips': hips, 'yaw': yaw, 'pitch': pitch, 'head': head, 'arm_r': arm_r, 'arm_l': arm_l}


# ---------------------------------------------------------------------------
# Blender 5 Safe GLB Exporter, Reference Loader & Scene Runner
# ---------------------------------------------------------------------------

def _gltf_export(path, root_obj):
    override = {'active_object': root_obj}
    win = getattr(bpy.context, 'window', None)
    if win and win.screen:
        area = next((a for a in win.screen.areas if a.type == 'VIEW_3D'), None)
        if area:
            override['window'] = win
            override['area'] = area
            region = next((r for r in area.regions if r.type == 'WINDOW'), None)
            if region:
                override['region'] = region
    with bpy.context.temp_override(**override):
        res = bpy.ops.export_scene.gltf(
            filepath=str(path), check_existing=False, export_format='GLB',
            export_animations=False, export_yup=True, export_vertex_color='MATERIAL',
            export_cameras=False, export_lights=False, export_materials='EXPORT',
            export_apply=False)
    assert 'FINISHED' in res


def export_unit(slug, build_fn, theme, accent_cfg):
    counts = []
    for lod in range(3):
        init_scene()
        mats = build_materials(theme, accent_cfg)
        m = build_fn(lod)
        coll = collection('Export')
        objs = assemble(m, mats, coll)
        folder = ROOT / 'game' / 'assets' / 'robots' / slug
        folder.mkdir(exist_ok=True, parents=True)
        path = folder / f'{slug}_lod{lod}.glb'
        bpy.context.view_layer.update()
        _gltf_export(path, objs[m.name])
        attach_clips(path, m, material_limit=4)
        counts.append(m.tri())
    assert counts[0] > counts[1] > counts[2] > 0, (slug, counts)
    print(f'Exported {slug} LOD triangles:', counts)


def attach_reference_image(coll, filename, location=(0, 3.8, 2.3), size=5.0):
    if not filename:
        return
    src = next((d / filename for d in REF_DIRS if (d / filename).exists()), None)
    if not src:
        return
    img = bpy.data.images.load(str(src), check_existing=True)
    emp = bpy.data.objects.new('Ref_' + src.stem, None)
    emp.empty_display_type = 'IMAGE'
    emp.empty_display_size = size
    emp.data = img
    emp.location = location
    emp.rotation_euler = (radians(90), 0, 0)
    emp.use_empty_image_alpha = True
    emp.color = (1.0, 1.0, 1.0, .65)
    emp.hide_render = True
    coll.objects.link(emp)


def run_build(slug, blend_name, build_fn, theme, accent_cfg,
              frame_end=232, light_scale=2.2, cam_views=None,
              ref_image=None, do_render=True):
    """Export 3 LOD GLBs, build animated .blend scene, and optionally render previews."""
    try:
        export_unit(slug, build_fn, theme, accent_cfg)
    except Exception:
        print(f'=== GLB EXPORT ERROR ({slug}) ===')
        traceback.print_exc()

    sc = init_scene()
    sc.frame_end = frame_end
    rig = collection('Lighting')
    cam = camera(sc, rig)
    lights(rig, light_scale)
    mats = build_materials(theme, accent_cfg)

    m = build_fn(0)
    coll = collection(m.name)
    objs = assemble(m, mats, coll, m.name + '_')
    animate(m, objs)
    sc.frame_set(1)

    if ref_image:
        attach_reference_image(collection('References'), ref_image)

    views = cam_views or [('hero', (.56, -1, .34)), ('front', (0, -1, .02)),
                          ('side', (-1, 0, .02)), ('back', (0, 1, .02))]
    if do_render:
        fit(cam, objs.values(), views[0][1], 1.12)
        render(sc, ROOT / 'game' / 'assets' / 'portraits' / (slug + '.png'), 256, 256, 6)
        for suffix, vec in views:
            fit(cam, objs.values(), vec, 1.12)
            render(sc, OUT / f'{slug}_{suffix}.png', 1024, 1024, 6)

    fit(cam, objs.values(), views[0][1], 1.12)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                area.spaces.active.shading.type = 'MATERIAL'

    bpy.context.preferences.filepaths.save_version = 0
    blend_out = ART / 'blender' / blend_name
    blend_out.parent.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_out), compress=True)
    print('Saved:', blend_out)