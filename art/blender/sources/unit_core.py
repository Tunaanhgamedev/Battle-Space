"""Shared library for all factory-produced units (ground vehicles, aircraft, naval ships).
Built cleanly on top of titan_core.py so Blender 5 GLB export, 3-LOD generation,
and the 4-material pipeline stay in one single source of truth.
Local -Y is forward, +Z is up. Blender 5, metres.
"""
from pathlib import Path
from math import cos, sin, pi, radians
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

# Default Battle Space faction palette for factory units
VEHICLE_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .070, .112),
    'steel': (.17, .23, .31),
    'silver': (.42, .50, .59),
    'bone': (.82, .87, .91),
    'team': (.03, .24, .85),
    'lamp': (.05, .94, 1.0),
}

# Ready-to-use 4th material presets (keeps every unit within material_limit=4)
SIGNAL_ACCENT = {
    'name': 'BS_Signal',
    'color': (.96, .30, .08),
    'metal': .20,
    'rough': .25,
    'alpha': 1.0,
    'emission': 1.9,
}
GLASS_ACCENT = {
    'name': 'BS_Canopy',
    'color': (.05, .36, .58),
    'metal': .15,
    'rough': .08,
    'alpha': .76,
    'emission': .45,
}
GOLD_ACCENT = {
    'name': 'BS_Gold',
    'color': (.96, .62, .10),
    'metal': .75,
    'rough': .24,
    'alpha': 1.0,
    'emission': 0.0,
}


# ===========================================================================
# 1. PRECISION GEOMETRY HELPERS (REUSABLE BY ALL VEHICLES / AIRCRAFT / SHIPS)
# ===========================================================================

def ortho_basis(axis, up_hint=Vector((0, 0, 1))):
    """Return guaranteed right-handed orthonormal basis (e1, e2, e3) with e3 = unit(axis)."""
    e3 = axis.normalized()
    ref = up_hint if abs(e3.dot(up_hint.normalized())) < .92 else Vector((0, 1, 0))
    e1 = ref.cross(e3).normalized()
    e2 = e3.cross(e1).normalized()
    return e1, e2, e3


def oriented_prism(part, m, center, e1, e2, e3, sections, chamfer_ratio=.18, level=2):
    """Sweep strictly convex cross-sections along right-handed (e1, e2, e3).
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


def airfoil_wing(part, root_pt, tip_pt, root_chord, tip_chord, thickness,
                 side, main_mat=BONE, trim_mat=TEAM, glow=True, level=2):
    """Swept aircraft/ship wing or hydrofoil with royal-blue leading edge & cyan seam."""
    if part.lod > level:
        return
    root, tip = Vector(root_pt), Vector(tip_pt)
    span_vec = tip - root
    span_len = span_vec.length
    e_span = span_vec.normalized()
    # Keep chord horizontal along -Y (nose) and thickness vertical along +Z
    chord_hint = Vector((0.0, -1.0, 0.0))
    e_chord = (chord_hint - e_span * chord_hint.dot(e_span)).normalized()
    e_thick = e_span.cross(e_chord).normalized()
    if e_thick.z < 0:
        e_thick = -e_thick
    mid = (root + tip) * .5

    oriented_prism(
        part, main_mat, mid, e_chord, e_thick, e_span,
        [(-span_len * .50, root_chord, thickness),
         (span_len * .22, root_chord * .70 + tip_chord * .30, thickness * .82),
         (span_len * .50, tip_chord, thickness * .42)],
        chamfer_ratio=.16, level=level)
    oriented_prism(
        part, trim_mat, mid + e_chord * (root_chord * .34), e_chord, e_thick, e_span,
        [(-span_len * .46, root_chord * .28, thickness * 1.12),
         (span_len * .46, tip_chord * .34, thickness * .54)],
        chamfer_ratio=.12, level=min(level, 2))
    if glow:
        oriented_prism(
            part, LAMP, mid + e_chord * (root_chord * .12), e_chord, e_thick, e_span,
            [(-span_len * .34, .04, thickness * 1.24),
             (span_len * .34, .02, thickness * .86)],
            chamfer_ratio=0.0, level=1)


# ===========================================================================
# 2. REUSABLE GROUND VEHICLE MODULES (WHEELS, TRACKS, TURRETS, RACKS, RAMPS)
# ===========================================================================

def build_wheel(m, parent, pos, side, label, radius=.355, width=.30, tracked=False):
    """Heavy military wheel spinning +360 deg around +X for forward -Y travel."""
    cx, cy, cz = pos
    s = side
    r_tire = radius * (.945 if tracked else 1.0)
    half_w = width * (.45 if tracked else .50)

    w = m.part('Wheel' + label, parent, pos)
    w.rod(INK, (cx - half_w, cy, cz), (cx + half_w, cy, cz), r_tire, 12, r_tire)
    w.rod(TEAM, (cx + s * (half_w - .01), cy, cz), (cx + s * (half_w + .022), cy, cz),
          r_tire * .66, 10, r_tire * .62)
    w.rod(SILVER, (cx + s * (half_w + .018), cy, cz), (cx + s * (half_w + .035), cy, cz),
          r_tire * .47, 10, r_tire * .44, level=1)
    w.rod(DARK, (cx + s * (half_w + .030), cy, cz), (cx + s * (half_w + .046), cy, cz),
          r_tire * .22, 8, r_tire * .19, level=1)

    if w.lod == 0:
        for k in range(8):
            ang = k * pi / 4
            ry = cy + (r_tire - .005) * cos(ang)
            rz = cz + (r_tire - .005) * sin(ang)
            slab(w, DARK, (cx, ry, rz), (half_w * 1.92, .055, .035),
                 rot=(k * 45, 0, 0), level=0)
            if k % 2 == 0:
                w.box(DARK, (cx + s * (half_w + .034),
                             cy + r_tire * .34 * cos(ang),
                             cz + r_tire * .34 * sin(ang)), (.015, .042, .042), level=0)

    w.motion('move_loop', 'rx', [(k / 12, 360.0 * k / 12) for k in range(13)])
    return w


def build_track_unit(parent, x, y_front, y_rear, z=.36, radius=.355, width=.30, side=1):
    """Armored rubber/steel track belt wrapping wheels from y_front (-Y) to y_rear (+Y).
    Works for both half-tracks (Transport) and full-length heavy tracks (Tanks, Artillery).
    """
    y_mid = (y_front + y_rear) * .5
    span = abs(y_rear - y_front)
    parent.box(DARK, (x, y_mid, z + radius), (width, span + .04, .058), .015)
    parent.box(DARK, (x, y_mid, max(.026, z - radius + .026)), (width, span + .04, .052), .015)
    for y_end, dy_dir in ((y_front, -1), (y_rear, 1)):
        for deg in (-55, -20, 20, 55):
            a = radians(deg)
            ty = y_end + dy_dir * radius * cos(a)
            tz = z + radius * sin(a)
            slab(parent, DARK, (x, ty, tz), (width, .055, radius * .48),
                 rot=(dy_dir * deg, 0, 0), level=1)
    cleats = max(4, int(span / .12))
    for k in range(cleats):
        cy = y_front + .06 + k * (span - .12) / max(1, cleats - 1)
        parent.box(INK, (x, cy, z + radius + .033), (width + .008, .048, .022), level=0)
    parent.box(STEEL, (x - side * (width * .46), y_mid, z + .02), (.09, max(.2, span - .06), radius * .62),
               .03, level=1)


def build_antenna(m, parent, pos, height=.60, label='0', beacon=False, sway_deg=7.0):
    """Swaying radio/comms antenna with optional glowing tip beacon."""
    ax, ay, az = pos
    ant = m.part('Antenna' + label, parent, pos)
    ant.rod(DARK, (ax, ay, az - .02), (ax, ay, az + .08), .038, 6, .026, level=1)
    ant.rod(STEEL, (ax, ay, az + .06), (ax, ay, az + height), .016, 6, .008, level=1)
    if beacon:
        orb(ant, ACCENT, (ax, ay, az + height + .02), .026, 6, level=0)
    waves(ant, 'move_loop', 'rx', sway_deg)
    return ant


def build_turret(m, parent, pos, label='', barrels=1, barrel_len=.60, barrel_r=.036,
                 body_size=(.24, .30, .14), spread=.10, recoil_dist=.12, delay=0.0,
                 idle_sweep=15, pitch_deg=0, fire_clip='fire_ground'):
    """Modular armored turret (1-3 barrels) with optional elevation pitch & recoiling slide."""
    x, y, z = pos
    bw, bd, bh = body_size
    tur = m.part('Turret' + label, parent, pos)
    tur.rod(DARK, (x, y, z - bh * .42), (x, y, z + bh * .32), min(bw, bd) * .62, 10, min(bw, bd) * .54)
    tur.box(TEAM, (x, y + bd * .06, z + bh * .70), (bw, bd, bh), min(bw, bd) * .16)
    tur.box(BONE, (x, y + bd * .10, z + bh * 1.14), (bw * .84, bd * .78, bh * .38), min(bw, bd) * .10, level=1)
    tur.box(LAMP, (x, y - bd * .46, z + bh * .74), (bw * .42, .035, bh * .28), level=0)

    gun_parent = tur
    if pitch_deg != 0:
        pitch = m.part('TurretPitch' + label, tur, (x, y, z + bh * .75))
        pitch.rest_angle = -pitch_deg
        gun_parent = pitch

    slide = m.part('GunSlide' + label, gun_parent, (x, y, z + bh * .75))
    offsets = [0.0] if barrels == 1 else [((k - (barrels - 1) * .5) * spread) for k in range(barrels)]
    bz = z + bh * .75
    for dx in offsets:
        bx = x + dx
        slide.rod(INK, (bx, y - bd * .20, bz), (bx, y - barrel_len, bz), barrel_r, 8, barrel_r * .80)
        slide.rod(STEEL, (bx, y - bd * .42, bz), (bx, y - barrel_len * .62, bz),
                  barrel_r * 1.38, 8, barrel_r * 1.24, level=1)
        slide.rod(LAMP, (bx, y - barrel_len + .01, bz), (bx, y - barrel_len - .025, bz),
                  barrel_r * .68, 6, level=0)

    muzzle_prefix = 'AirMuzzle' if fire_clip == 'fire_air' else 'GroundMuzzle'
    m.part(muzzle_prefix + label, slide, (x, y - barrel_len - .05, bz))

    if idle_sweep:
        waves(tur, 'idle_loop', 'rz', idle_sweep)
    if delay > 0:
        keys = [(0, 0), (delay, 0), (delay + .12, recoil_dist), (delay + .30, recoil_dist * .55), (1, 0)]
    else:
        keys = [(0, 0), (.12, recoil_dist), (.30, recoil_dist * .55), (.65, recoil_dist * .08), (1, 0)]
    slide.motion(fire_clip, 'y', keys)
    return tur, slide


def build_missile_rack(m, parent, pos, label='', cols=3, rows=2, pod_size=(.52, .72, .42),
                       pitch_deg=18, delay=0.0, fire_clip='fire_air', warhead_mat=ACCENT):
    """Modular armored multi-tube missile launcher rack for vehicles, boats & AA platforms."""
    x, y, z = pos
    pw, pd, ph = pod_size
    mount = m.part('MissileMount' + label, parent, pos)
    mount.rest_angle = -pitch_deg
    pod = m.part('MissilePod' + label, mount, pos)

    pod.box(BONE, (x, y + .04, z), (pw, pd, ph), .06, bevel=.025)
    pod.box(TEAM, (x, y - pd * .36, z), (pw * 1.05, pd * .24, ph * 1.05), .05)
    pod.box(INK, (x, y - pd * .47, z), (pw * .88, .08, ph * .88), .03)
    pod.box(DARK, (x, y + pd * .50, z), (pw * .82, .12, ph * .82), .04, level=1)

    dx_step = (pw * .72) / max(1, cols)
    dz_step = (ph * .70) / max(1, rows)
    r_tube = min(dx_step, dz_step) * .36
    for c in range(cols):
        mx = x + (c - (cols - 1) * .5) * dx_step
        for r in range(rows):
            mz = z + (r - (rows - 1) * .5) * dz_step
            pod.rod(STEEL, (mx, y - pd * .46, mz), (mx, y - pd * .54, mz), r_tube, 8, r_tube, level=1)
            pod.rod(warhead_mat, (mx, y - pd * .52, mz), (mx, y - pd * .62, mz),
                    r_tube * .80, 6, r_tube * .32)

    muzzle_prefix = 'AirMuzzle' if fire_clip == 'fire_air' else 'GroundMuzzle'
    m.part(muzzle_prefix + label, pod, (x, y - pd * .66, z))
    if delay > 0:
        keys = [(0, 0), (delay, 0), (delay + .10, .16), (delay + .26, .10), (1, 0)]
    else:
        keys = [(0, 0), (.10, .16), (.26, .10), (.60, .02), (1, 0)]
    pod.motion(fire_clip, 'y', keys)
    return mount, pod


def build_ramp(m, parent, hinge_pos, length=1.12, width=1.48, rest_deg=48, drop_deg=-89, label='Ramp'):
    """Folding hydraulic rear drop ramp (for APC transports and amphibious ferries)."""
    hinge = Vector(hinge_pos)
    ramp = m.part(label, parent, hinge_pos)
    ang = radians(rest_deg)
    e_len = Vector((0.0, cos(ang), sin(ang)))
    e_wide = Vector((1.0, 0.0, 0.0))
    e_norm = e_wide.cross(e_len).normalized()
    mid = hinge + e_len * (length * .50)

    oriented_prism(ramp, BONE, mid, e_wide, e_norm, e_len,
                   [(-length * .50, width, .11), (length * .36, width * .97, .10),
                    (length * .50, width * .89, .06)], chamfer_ratio=.14)
    oriented_prism(ramp, DARK, mid + e_norm * .038, e_wide, e_norm, e_len,
                   [(-length * .44, width * .84, .05), (length * .44, width * .80, .04)],
                   chamfer_ratio=.08, level=1)
    for s in (-1, 1):
        oriented_prism(ramp, TEAM, mid + e_wide * (s * width * .46) + e_norm * .045, e_wide, e_norm, e_len,
                       [(-length * .48, .14, .09), (length * .46, .12, .06)],
                       chamfer_ratio=.14, level=1)
        oriented_prism(ramp, LAMP, mid + e_wide * (s * width * .38) + e_norm * .065, e_wide, e_norm, e_len,
                       [(-length * .36, .035, .02), (length * .36, .035, .02)],
                       chamfer_ratio=0.0, level=0)
        ramp.rod(DARK, (s * width * .36, hinge.y - .02, hinge.z),
                 (s * width * .48, hinge.y - .02, hinge.z), .075, 8, .075, level=1)
    for k in range(5):
        off = -length * .34 + k * (length * .17)
        oriented_prism(ramp, STEEL, mid + e_len * off + e_norm * .066, e_wide, e_norm, e_len,
                       [(-.032, width * .70, .020), (.032, width * .70, .020)], chamfer_ratio=0.0, level=0)

    ramp.motion('deploy', 'rx', [(0, 0), (.12, drop_deg * .09), (.42, drop_deg * .98),
                                 (.54, drop_deg), (1, drop_deg)])
    ramp.motion('fold', 'rx', [(0, drop_deg), (.44, drop_deg), (.58, drop_deg * .90),
                               (.88, drop_deg * .04), (1, 0)])
    return ramp


def build_gantry_arm(m, parent, side, tag, y_pos, wall_x=.76, pivot_z=1.56):
    """Hydraulic cargo clamp arm: wall post + articulated boom swinging outward on deploy."""
    s = side
    px = s * wall_x
    parent.box(TEAM, (px, y_pos, pivot_z - .24), (.16, .18, .50), .03)
    parent.box(DARK, (px - s * .03, y_pos, pivot_z - .22), (.12, .11, .38), .02, level=1)
    parent.box(LAMP, (px - s * .07, y_pos, pivot_z - .22), (.05, .065, .30), level=0)
    parent.hub(px + s * .02, y_pos, pivot_z, .10, s, 1)

    pivot = (px, y_pos, pivot_z)
    arm = m.part('Clamp' + tag, parent, pivot)
    p0 = Vector((px, y_pos, pivot_z))
    p1 = Vector((px - s * .06, y_pos, pivot_z + .38))
    p2 = Vector((px - s * .47, y_pos, pivot_z + .34))
    arm.rod(TEAM, tuple(p0), tuple(p1), .068, 8, .060)
    arm.rod(LAMP, (px - s * .03, y_pos, pivot_z + .06), (px - s * .06, y_pos, pivot_z + .32),
            .032, 6, .028, level=0)
    arm.rod(DARK, (p1.x, y_pos - .06, p1.z), (p1.x, y_pos + .06, p1.z), .075, 8, .075, level=1)
    arm.rod(BONE, tuple(p1), tuple(p2), .058, 8, .048)
    arm.rod(DARK, tuple(p2), (p2.x, y_pos, pivot_z + .22), .040, 6, .035, level=1)
    for dy in (-.055, .055):
        arm.rod(STEEL, (p2.x, y_pos + dy, pivot_z + .23),
                (p2.x - s * .04, y_pos + dy * 1.15, pivot_z + .15), .024, 5, .016, level=0)

    waves(arm, 'idle_loop', 'ry', s * 1.4)
    arm.motion('deploy', 'ry', [(0, 0), (.20, 0), (.52, s * 52), (.66, s * 54), (1, s * 54)])
    arm.motion('fold', 'ry', [(0, s * 54), (.30, s * 54), (.66, s * 4), (.82, 0), (1, 0)])
    return arm


def build_mini_trooper(m, parent, label, pos, deploy_shift=.52, delay_frac=.50):
    """Compact armored infantry robot cargo figure (reusable on APCs, dropships & ferries)."""
    x0, y0, z0 = pos
    bot = m.part('Trooper' + label, parent, pos)
    for s in (-1, 1):
        lx = x0 + s * .155
        bot.box(TEAM, (lx, y0 - .03, z0 + .05), (.14, .22, .10), .025)
        bot.box(BONE, (lx, y0, z0 + .19), (.13, .14, .20), .025)
        bot.box(TEAM, (lx, y0 - .07, z0 + .28), (.10, .05, .09), .015, level=1)
        bot.box(BONE, (lx, y0, z0 + .37), (.13, .14, .18), .025)
        ax = x0 + s * .30
        bot.box(BONE, (ax, y0, z0 + .64), (.16, .18, .15), .03)
        bot.box(TEAM, (ax + s * .05, y0, z0 + .68), (.10, .17, .06), .02, level=1)
        bot.box(DARK, (ax, y0, z0 + .52), (.10, .10, .13), .02, level=1)
        bot.box(BONE, (ax, y0 - .04, z0 + .41), (.12, .15, .15), .025)
        bot.box(TEAM, (ax + s * .03, y0 - .04, z0 + .39), (.07, .12, .10), .015, level=1)
        bot.box(DARK, (ax, y0 - .06, z0 + .31), (.08, .08, .08), .015, level=1)

    bot.box(DARK, (x0, y0, z0 + .45), (.30, .18, .11), .03)
    bot.box(BONE, (x0, y0, z0 + .59), (.40, .28, .24), .05)
    bot.box(TEAM, (x0, y0 - .13, z0 + .62), (.24, .06, .14), .02, level=1)
    bot.box(LAMP, (x0, y0 - .165, z0 + .62), (.11, .03, .06), level=0)
    bot.box(BONE, (x0, y0, z0 + .79), (.24, .24, .18), .04)
    bot.box(TEAM, (x0, y0 + .02, z0 + .87), (.16, .20, .06), .02, level=1)
    bot.box(INK, (x0, y0 - .12, z0 + .79), (.18, .04, .07), .01)
    bot.box(LAMP, (x0, y0 - .135, z0 + .79), (.13, .03, .04), level=0)
    for s in (-1, 1):
        bot.rod(BONE, (x0 + s * .11, y0 + .02, z0 + .84),
                (x0 + s * .16, y0 + .09, z0 + .97), .018, 5, .008, level=1)

    waves(bot, 'idle_loop', 'z', .008)
    waves(bot, 'move_loop', 'z', .018, cycles=2)
    t0 = delay_frac
    bot.motion('deploy', 'y', [(0, 0), (t0, 0), (t0 + .26, deploy_shift * .65),
                               (t0 + .40, deploy_shift), (1, deploy_shift)])
    bot.motion('deploy', 'rx', [(0, 0), (t0 - .04, 0), (t0 + .12, -10),
                                (t0 + .38, -6), (1, -6)])
    bot.motion('fold', 'y', [(0, deploy_shift), (.08, deploy_shift),
                             (.38, deploy_shift * .20), (.52, 0), (1, 0)])
    bot.motion('fold', 'rx', [(0, -6), (.12, -6), (.42, 0), (1, 0)])
    return bot


# ===========================================================================
# 3. REUSABLE AIRCRAFT & NAVAL MODULES + STANDARD MOTION PRESETS
# ===========================================================================

def build_jet_nozzle(part, start_pt, end_pt, radius=.18, plume_len=.38):
    """Armored jet exhaust nozzle with glowing cyan afterburner core."""
    p0, p1 = Vector(start_pt), Vector(end_pt)
    d = (p1 - p0).normalized()
    part.rod(DARK, tuple(p0), tuple(p1), radius, 10, radius * .86)
    part.rod(STEEL, tuple(p0 + (p1 - p0) * .35), tuple(p1), radius * .96, 10, radius * .90, level=1)
    part.rod(LAMP, tuple(p1 - d * .04), tuple(p1 + d * .05), radius * .66, 8, radius * .54)
    if plume_len > 0:
        part.rod(LAMP, tuple(p1 + d * .04), tuple(p1 + d * plume_len), radius * .48, 8, .02, level=0)


def build_rotor_fan(m, parent, pos, label='0', radius=.24, blades=4, axis='ry', direction=1):
    """Spinning turbine fan or VTOL ducted rotor for jets, gunships & hovercraft."""
    cx, cy, cz = pos
    fan = m.part('Rotor' + label, parent, pos)
    fan.rod(DARK, (cx, cy, cz - .03), (cx, cy, cz + .03), radius * .24, 8)
    for k in range(blades):
        ang = k * 2 * pi / blades
        if axis == 'rz':
            tip = (cx + radius * cos(ang), cy + radius * sin(ang), cz)
        else:
            tip = (cx + radius * cos(ang), cy, cz + radius * sin(ang))
        fan.rod(STEEL, pos, tip, .024, 4, .016, level=0)
    fan.rod(LAMP, pos, (cx, cy - .04 if axis == 'ry' else cy, cz + .04 if axis == 'rz' else cz),
            radius * .18, 6, .015, level=1)
    for clip, turns in (('idle_loop', 1), ('move_loop', 4)):
        fan.motion(clip, axis, [(k / 24, 360.0 * turns * direction * k / 24) for k in range(25)])
    return fan


def add_ground_motion(chassis, idle_amp=.012, move_amp=.028, deploy_drop=-.09):
    """Standard ground vehicle engine idle hum, terrain suspension bounce & deploy kneel."""
    waves(chassis, 'idle_loop', 'z', idle_amp)
    waves(chassis, 'move_loop', 'z', move_amp, cycles=2)
    if deploy_drop:
        chassis.motion('deploy', 'z', [(0, 0), (.18, deploy_drop * .88), (.32, deploy_drop), (1, deploy_drop)])
        chassis.motion('fold', 'z', [(0, deploy_drop), (.68, deploy_drop), (.86, deploy_drop * .10), (1, 0)])


def add_air_motion(frame, hover_amp=.065, move_bank=7.0, idle_bank=2.0):
    """Standard aircraft hover bob and aerodynamic banking roll."""
    waves(frame, 'idle_loop', 'z', hover_amp)
    waves(frame, 'idle_loop', 'ry', idle_bank)
    waves(frame, 'move_loop', 'ry', move_bank)
    waves(frame, 'move_loop', 'z', hover_amp * .65, cycles=2)


def add_naval_motion(hull, roll_deg=2.4, bob_amp=.048):
    """Standard naval ship gentle sea-swell roll and forward heave."""
    waves(hull, 'idle_loop', 'ry', roll_deg)
    waves(hull, 'move_loop', 'z', bob_amp)


# ===========================================================================
# 4. SHARED CLI & BUILD RUNNER FOR ALL STANDALONE unit_<name>.py FILES
# ===========================================================================

def run_vehicle_cli(default_slug, build_fn, theme=None, accent_cfg=None,
                    ref_image=None, cam_views=None, light_scale=2.0, extra_clips=None):
    """Standard entry point so every standalone unit_<name>.py stays clean and concise."""
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument('--slug', default=default_slug,
                        help='Output folder & filename prefix under game/assets/robots/')
    parser.add_argument('--no-render', action='store_true')
    args = parser.parse_args(argv)

    end_frame = reset_clips(extra_clips)
    run_build(
        slug=args.slug,
        blend_name=f'BattleSpace_{args.slug.capitalize()}.blend',
        build_fn=build_fn,
        theme=theme or VEHICLE_THEME,
        accent_cfg=accent_cfg or SIGNAL_ACCENT,
        frame_end=end_frame,
        light_scale=light_scale,
        cam_views=cam_views or [('hero', (.64, -1, .52)), ('front', (0, -1, .08)),
                                ('side', (-1, 0, .08)), ('back', (0, 1, .08))],
        ref_image=ref_image,
        do_render=not args.no_render,
    )