"""Standalone factory unit: Bipedal Recon Walker (UNIT_WALKER_03).
Strictly aligned to 'Bipedal Recon Walker (Recon Walker) Robot Đi Bộ Trinh Sát 2 Chân.png'.
Agile reverse-joint scout mech (~2.55m tall):
- Upper twin 6-tube Light Missile Pods: engage BOTH air and ground targets.
- Lower twin rapid-fire Rifle Autocannons: ground-only fast alternating fire.
- Ground full-salvo ('fire_ground') fires ALL 4 weapons simultaneously!
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres.
"""
from pathlib import Path
from math import cos, sin, pi, sqrt, atan2, acos
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *

# Agile Recon Walker palette: crisp ceramic white, royal blue double-stripes & dark joints
WALKER_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .070, .112),
    'steel': (.18, .24, .32),
    'silver': (.48, .55, .64),
    'bone': (.85, .89, .93),
    'team': (.04, .26, .82),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: translucent glowing cyan energy for optical dome glass & jump-thruster plumes
JET_GLOW = {
    'name': 'BS_JetGlow',
    'color': (.16, .95, 1.0),
    'metal': .05,
    'rough': .10,
    'alpha': .56,
    'emission': 3.0,
}
REF_IMAGE = 'Bipedal Recon Walker (Recon Walker) Robot Đi Bộ Trinh Sát 2 Chân.png'

# Extra clip for rapid lower-rifles-only fire while upper missile pods are on cooldown
EXTRA_CLIPS = {
    'fire_rifles': (236, 16),
}


# ---------------------------------------------------------------------------
# Agile Reverse-Joint (Digitigrade) Mechanical Legs with Exact 2-Link IK
# ---------------------------------------------------------------------------

def solve_reverse_ik(hip, knee, foot, dy, dz):
    """Exact 2-link IK angles (deg) for reverse-joint walker leg (hip -> knee -> foot)."""
    x, y, z = hip
    i, j, k = knee
    a, b, c = foot
    d1 = sqrt((j - y) ** 2 + (k - z) ** 2)
    d2 = sqrt((b - j) ** 2 + (c - k) ** 2)
    t1, t2 = atan2(j - y, z - k), atan2(b - j, k - c)
    direction = 1 if t1 > t2 else -1
    dist = sqrt(dy * dy + dz * dz)

    def angle(length, other):
        return acos(max(-1.0, min(1.0, (length ** 2 + dist ** 2 - other ** 2) / (2 * dist * length))))

    q1 = atan2(dy, dz) + direction * angle(d1, d2) - t1
    q2 = atan2(dy, dz) - direction * angle(d2, d1) - t2
    return q1 * 180 / pi, (q2 - q1) * 180 / pi, -q2 * 180 / pi


def build_recon_walker_leg(m, parent, side, label, phase):
    """Build sleek chicken-walker reverse-joint leg (matching Front / Side / Iso Views)."""
    s = side  # -1 = Right (-X), +1 = Left (+X)
    hip = (s * .44, .04, 1.18)
    knee = (s * .50, -.32, .80)
    hock = (s * .50, .18, .50)
    foot = (s * .52, -.02, .13)

    p_hip = Vector(hip)
    p_knee = Vector(knee)
    p_hock = Vector(hock)
    p_foot = Vector(foot)

    thigh = m.part('Thigh' + label, parent, hip)
    shin = m.part('Shin' + label, thigh, knee)
    sole = m.part('Foot' + label, shin, foot)

    # 1. Upper Thigh (Angling Forward-Down from Hip to Forward Knee)
    thigh.rod(DARK, (s * .26, .04, 1.18), (s * .48, .04, 1.18), .125, 10, .115)
    thigh.rod(STEEL, (s * .46, .04, 1.18), (s * .52, .04, 1.18), .085, 8, .078, level=1)
    thigh.rod(DARK, hip, knee, .082, 8, .072)

    e1, e2, e3 = ortho_basis(p_knee - p_hip, Vector((0, 0, 1)))
    t_len = (p_knee - p_hip).length
    t_mid = (p_hip + p_knee) * .5
    oriented_prism(thigh, BONE, t_mid + e2 * .035, e1, e2, e3,
                   [(-t_len * .46, .20, .20), (t_len * .44, .18, .18)], chamfer_ratio=.18)
    oriented_prism(thigh, TEAM, t_mid + e1 * (s * .055) + e2 * .035, e1, e2, e3,
                   [(-t_len * .36, .10, .065), (t_len * .34, .09, .055)], chamfer_ratio=.12, level=1)
    # Rear hydraulic damper piston along thigh
    thigh.rod(SILVER, (s * .44, .12, 1.10), (s * .49, -.18, .78), .030, 6, .028, level=0)

    # Forward Knee Joint Drum & Prominent Dark-Blue Armored Knee Shield (Iso & Side Views!)
    shin.rod(DARK, (knee[0] - .11, knee[1], knee[2]), (knee[0] + .11, knee[1], knee[2]), .115, 10, .115)
    shin.rod(STEEL, (knee[0] - .125, knee[1], knee[2]), (knee[0] + .125, knee[1], knee[2]), .076, 8, .076, level=1)
    slab(shin, TEAM, (knee[0], knee[1] - .105, knee[2] - .03), (.185, .11, .24),
         rot=(18, 0, 0), chamfer=.032, taper=(.80, .88))
    slab(shin, DARK, (knee[0], knee[1] - .135, knee[2] - .09), (.13, .05, .10),
         rot=(18, 0, 0), chamfer=.015, level=1)

    # 2. Reverse-Joint Mid-Strut (Knee -> Rear Hock) & Lower Strut (Rear Hock -> Ankle)
    # Mid-strut angling backward-down
    shin.rod(DARK, knee, hock, .076, 8, .068)
    me1, me2, me3 = ortho_basis(p_hock - p_knee, Vector((0, 0, 1)))
    m_len = (p_hock - p_knee).length
    m_mid = (p_knee + p_hock) * .5
    oriented_prism(shin, STEEL, m_mid, me1, me2, me3,
                   [(-m_len * .42, .16, .15), (m_len * .42, .15, .14)], chamfer_ratio=.18, level=1)
    oriented_prism(shin, BONE, m_mid + me2 * .045, me1, me2, me3,
                   [(-m_len * .36, .18, .09), (m_len * .36, .16, .08)], chamfer_ratio=.16)
    shin.rod(SILVER, (knee[0], knee[1] + .06, knee[2] - .11), (hock[0], hock[1] - .04, hock[2] - .08),
             .028, 6, .026, level=0)

    # Rear Hock Drum Joint (the unmistakable backward chicken-walker knee!)
    shin.rod(DARK, (hock[0] - .10, hock[1], hock[2]), (hock[0] + .10, hock[1], hock[2]), .105, 10, .105)
    shin.rod(STEEL, (hock[0] - .115, hock[1], hock[2]), (hock[0] + .115, hock[1], hock[2]), .068, 8, .068, level=1)

    # Lower Shin Strut angling forward-down to Ankle (BONE armored fairing + dark rear piston)
    shin.rod(DARK, hock, foot, .068, 8, .058)
    le1, le2, le3 = ortho_basis(p_foot - p_hock, Vector((0, -1, 0)))
    l_len = (p_foot - p_hock).length
    l_mid = (p_hock + p_foot) * .5
    oriented_prism(shin, BONE, l_mid + Vector((0, -.03, 0)), le1, le2, le3,
                   [(-l_len * .44, .17, .14), (l_len * .44, .15, .12)], chamfer_ratio=.18)
    oriented_prism(shin, TEAM, l_mid + Vector((0, -.095, .04)), le1, le2, le3,
                   [(-l_len * .22, .10, .035), (l_len * .22, .09, .032)], chamfer_ratio=.10, level=1)
    shin.rod(SILVER, (hock[0], hock[1] + .06, hock[2] - .06), (foot[0], foot[1] + .08, foot[2] + .04),
             .026, 6, .024, level=0)

    # 3. Three-Toed Mechanical Talon Foot resting flush at z = 0.000!
    ax, ay, az = foot
    sole.rod(DARK, (ax - .09, ay, az), (ax + .09, ay, az), .088, 10, .088)
    sole.box(DARK, (ax, ay, .072), (.20, .24, .11), .03)
    sole.box(BONE, (ax, ay - .02, .115), (.17, .18, .06), .02, level=1)
    # Twin splayed forward armored walker toes (Iso & Front Views)
    for sx_t in (-1, 1):
        tx = ax + sx_t * .095
        slab(sole, DARK, (tx, ay - .17, .048), (.105, .24, .092),
             rot=(14, 0, sx_t * 14), chamfer=.022)
        slab(sole, BONE, (tx, ay - .16, .078), (.085, .18, .052),
             rot=(16, 0, sx_t * 14), chamfer=.016, level=1)
        sole.box(INK, (tx + sx_t * .025, ay - .27, .026), (.095, .095, .052), .015, level=1)
    # Rear stabilizer heel talon claw
    slab(sole, DARK, (ax, ay + .16, .048), (.125, .22, .088), rot=(-16, 0, 0), chamfer=.022)
    slab(sole, BONE, (ax, ay + .14, .078), (.095, .15, .048), rot=(-16, 0, 0), chamfer=.015, level=1)

    # 4. High-Speed Agile Sprint IK Walk Cycle (move_loop)
    keys = [[], [], []]
    for n in range(25):
        t = n / 24
        u = (t + phase) % 1.0
        dy = (foot[1] - hip[1]) + .21 * (4 * u - 1 if u < .5 else cos((u - .5) * 2 * pi))
        dz = (hip[2] - foot[2]) - (.15 * sin((u - .5) * 2 * pi) ** 2 if u > .5 else 0.0)
        angles = solve_reverse_ik(hip, knee, foot, dy, dz)
        for store, val in zip(keys, angles):
            store.append((t, val))
    for p, values in zip([thigh, shin, sole], keys):
        p.motion('move_loop', 'rx', values)

    # 5. Exact Flat-Foot Crouch for deploy / fold (matches Pelvis z = -0.22m!)
    c_angles = solve_reverse_ik(hip, knee, foot, foot[1] - hip[1], (hip[2] - foot[2]) - .22)
    for p, val in zip([thigh, shin, sole], c_angles):
        fold_anim(p, 'rx', val)


# ---------------------------------------------------------------------------
# Upper Agile Cockpit Pod, Optical Sensor Dome, Jump Jets & 4 Weapons
# ---------------------------------------------------------------------------

def build_recon_walker_upper(m, hips):
    """Build sloped armored scout fuselage, optical dome, twin missile pods & twin chin rifles.
    GroundYaw & GroundPitch carry ZERO conflicting keyframes so Godot tracks targets freely!
    """
    turret_pivot = (0.0, .02, 1.34)
    yaw, pitch = m.gun(hips, 'Ground', turret_pivot)

    # 1. Waist Turret Bearing Ring (on GroundYaw)
    yaw.rod(DARK, (0.0, .02, 1.24), (0.0, .02, 1.40), .38, 14, .36)
    yaw.rod(STEEL, (0.0, .02, 1.30), (0.0, .02, 1.38), .35, 14, .35, level=1)

    # 2. Sloped Aerodynamic Armored Scout Cockpit Hull (Iso, Front, Side & Top Views!)
    # Lower heavy armored belly & forward chin keel (y = -1.24 to +0.76)
    yaw.box(DARK, (0.0, -.12, 1.48), (.74, 1.62, .26), .08)
    slab(yaw, BONE, (0.0, -.22, 1.68), (.88, 1.76, .42), rot=(12, 0, 0),
         chamfer=.14, taper=(.84, .92))
    # Front protruding sloped chin nose fairing with dark recessed nose & twin cyan optics!
    slab(yaw, BONE, (0.0, -.96, 1.56), (.56, .64, .34), rot=(22, 0, 0),
         chamfer=.10, taper=(.82, .88))
    slab(yaw, DARK, (0.0, -1.24, 1.49), (.38, .12, .24), rot=(20, 0, 0), chamfer=.04)
    for s in (-1, 1):
        # Twin front chin cyan sensor lights (Front View!) & cheek cyan markers (Iso View!)
        yaw.box(LAMP, (s * .10, -1.295, 1.49), (.072, .030, .062), level=0)
        yaw.box(DARK, (s * .28, -.92, 1.52), (.08, .20, .11), .02, level=1)
        yaw.box(LAMP, (s * .325, -.94, 1.52), (.025, .11, .062), level=0)

    # Signature Double Royal-Blue Diagonal Tactical Stripes on Both Cockpit Flanks (Iso & Side Views!)
    for s in (-1, 1):
        for dy_st, thick_st in ((-.46, .09), (-.24, .065)):
            slab(yaw, TEAM, (s * .455, dy_st, 1.68 - dy_st * .14), (.045, thick_st, .42),
                 rot=(26, 0, 0), level=1)
        # Rear flanking armored thruster shoulder cowls (Top & Side Views)
        slab(yaw, BONE, (s * .38, .44, 1.80), (.28, .78, .36), rot=(-8, 0, 0), chamfer=.07)
        slab(yaw, TEAM, (s * .52, .48, 1.80), (.04, .56, .16), rot=(-12, 0, 0), level=1)

    # Rear Armored Engine Core Block & Twin Angled Jump-Thruster Nozzles (Side & Iso Views!)
    yaw.box(DARK, (0.0, .62, 1.78), (.68, .46, .42), .08)
    yaw.box(BONE, (0.0, .42, 2.02), (.64, .68, .16), .06, level=1)
    yaw.box(DARK, (0.0, .48, 2.10), (.42, .44, .05), .02, level=1)
    for s in (-1, 1):
        # Prominent angled jump-jet thruster bells jutting out rear underside of cockpit!
        p0 = Vector((s * .24, .54, 1.58))
        p1 = Vector((s * .28, .80, 1.32))
        d_jet = (p1 - p0).normalized()
        yaw.rod(DARK, tuple(p0), tuple(p1), .14, 12, .17)
        yaw.rod(TEAM, tuple(p0 + d_jet * .14), tuple(p1), .165, 12, .16, level=1)
        yaw.rod(LAMP, tuple(p1 - d_jet * .04), tuple(p1 + d_jet * .04), .115, 10, .095)
        yaw.rod(ACCENT, tuple(p1 + d_jet * .03), tuple(p1 + d_jet * .34), .105, 8, .020, level=0)

    # 3. Optical Sensor Dome Head atop Cockpit Brow (Front / Side / Top / Iso Views!)
    # Sculpted armored dorsal cowl housing the large glowing cyclops optical sensor dome
    slab(yaw, BONE, (0.0, -.16, 2.04), (.54, .92, .32), rot=(14, 0, 0),
         chamfer=.10, taper=(.80, .86))
    slab(yaw, TEAM, (0.0, -.26, 2.16), (.32, .56, .08), rot=(14, 0, 0), chamfer=.04, level=1)
    # Recessed dark front optical bay facing -Y
    slab(yaw, INK, (0.0, -.58, 1.98), (.38, .14, .28), rot=(16, 0, 0), chamfer=.06)

    # Active Scanning Cyclops Optical Sensor Eye inside the dome bay!
    eye_pos = (0.0, -.61, 1.98)
    eye = m.part('SensorEye', yaw, eye_pos)
    eye.rod(DARK, (0.0, -.54, 1.98), (0.0, -.64, 1.98), .145, 14, .132)
    eye.rod(TEAM, (0.0, -.62, 1.98), (0.0, -.67, 1.98), .125, 14, .112)
    eye.rod(LAMP, (0.0, -.65, 1.98), (0.0, -.70, 1.98), .092, 12, .082)
    eye.rod(ACCENT, (0.0, -.685, 1.98), (0.0, -.725, 1.98), .074, 12, .052, level=0)
    waves(eye, 'idle_loop', 'rz', 14)
    waves(eye, 'move_loop', 'rz', 8)

    # Twin Tall Comms Whip Antennae on Rear-Left Top (+X, +Y; matches Front & Side Views!)
    for idx, (ax, ay, h_ant) in enumerate(((.24, .58, .72), (.32, .48, .44))):
        ant = build_antenna(m, yaw, (ax, ay, 2.04), height=h_ant, label=str(idx),
                            beacon=False, sway_deg=8.5 if idx == 0 else 5.5)
        ant.motion('fire_ground', 'rx', [(0, 0), (.14, -9), (.52, 4), (1, 0)])
        ant.motion('fire_air', 'rx', [(0, 0), (.16, -12), (.56, 5), (1, 0)])

    # 4. WEAPON GROUP 1 (TOP): Twin 6-Tube (2x3) Light Missile Pods — AIR & GROUND!
    # Mounted cleanly on outer flanks of cockpit at |x| = 0.72, y = -0.14, z = 1.90
    for s, label, delay in ((-1, 'R', 0.0), (1, 'L', .22)):
        px, py, pz = s * .72, -.14, 1.90
        # Heavy circular armored shoulder mount pylon
        yaw.rod(DARK, (s * .42, py, pz), (px - s * .10, py, pz), .13, 10, .12)

        # Articulated Mount: stays horizontal for ground salvo, pitches UP -24 deg for anti-air!
        mount = m.part('MissileMount' + label, yaw, (px, py, pz))
        mount.motion('fire_air', 'rx', [(0, 0), (.14, -24), (.74, -24), (.94, -4), (1, 0)])
        fold_anim(mount, 'rx', -10)

        # Recoiling 6-Tube (2 cols x 3 rows) Light Missile Pod (Front & Iso Views!)
        pod = m.part('MissilePod' + label, mount, (px, py, pz))
        pod.box(BONE, (px, py + .14, pz), (.30, .74, .44), .055, bevel=.02)
        pod.box(TEAM, (px, py - .19, pz), (.32, .14, .46), .045)
        pod.box(INK, (px, py - .265, pz), (.25, .06, .39), .02)
        pod.box(DARK, (px, py + .50, pz), (.25, .09, .38), .035, level=1)
        # Blue diagonal tactical stripe matching cockpit styling on outer pod wall (Iso View!)
        slab(pod, TEAM, (px + s * .154, py + .22, pz), (.022, .085, .36), rot=(26, 0, 0), level=1)
        # Rear exhaust vents (LOD 0)
        pod.box(LAMP, (px, py + .548, pz), (.12, .02, .22), level=0)

        # 2 columns x 3 rows = 6 recessed missile launch tubes & metallic warheads!
        for col in (-.058, .058):
            for row in (-.115, 0.0, .115):
                pod.rod(STEEL, (px + col, py - .25, pz + row), (px + col, py - .30, pz + row),
                        .038, 8, .036, level=1)
                pod.rod(SILVER, (px + col, py - .285, pz + row), (px + col, py - .345, pz + row),
                        .030, 6, .014)

        m.part('AirMuzzle' + label, pod, (px, py - .38, pz))

        # Recoils in BOTH fire_ground (4-weapon ground salvo!) AND fire_air (anti-air salvo!)
        if delay > 0:
            m_keys = [(0, 0), (delay, 0), (delay + .10, .15), (delay + .28, .09), (.80, .01), (1, 0)]
        else:
            m_keys = [(0, 0), (.10, .15), (.28, .09), (.64, .01), (1, 0)]
        pod.motion('fire_ground', 'y', m_keys)
        pod.motion('fire_air', 'y', m_keys)

    # 5. WEAPON GROUP 2 (BOTTOM): Twin Rapid-Fire Chin Rifle Autocannons — GROUND ONLY!
    # Mounted under forward chin on GroundPitch -> RifleSlideL / RifleSlideR
    pitch.box(DARK, (0.0, -.76, 1.32), (.68, .38, .18), .04)

    # Rapid 4-round alternating rifle-style burst recoil curves!
    keys_r = [(0, 0), (.07, .095), (.20, .008), (.50, 0), (.57, .095), (.72, .008), (1, 0)]
    keys_l = [(0, 0), (.25, 0), (.32, .095), (.46, .008), (.75, 0), (.82, .095), (.96, .008), (1, 0)]

    for s, label, keys in ((-1, 'R', keys_r), (1, 'L', keys_l)):
        bx = s * .25
        by = -.82
        bz = 1.30

        # Stationary dark chin rifle receiver block & twin cooling shroud under nose
        pitch.box(DARK, (bx, by, bz), (.18, .44, .18), .035)
        pitch.box(STEEL, (bx, by - .04, bz + .07), (.14, .34, .045), .012, level=1)
        pitch.box(TEAM, (bx + s * .085, by + .04, bz), (.035, .24, .10), .01, level=1)

        # Crisp recoiling slim rifle-style autocannon barrel (GROUND ONLY!)
        slide = m.part('RifleSlide' + label, pitch, (bx, by, bz))
        # Perforated outer heat-shroud sleeve near breech
        slide.rod(DARK, (bx, by - .18, bz), (bx, by - .56, bz), .054, 10, .048)
        for k in range(3):
            slide.rod(STEEL, (bx, by - .26 - k * .09, bz), (bx, by - .30 - k * .09, bz),
                      .060, 8, .060, level=0)
        # Slim rapid-fire rifle barrel + underslung gas piston tube (Side & Iso Views!)
        slide.rod(STEEL, (bx, by - .54, bz), (bx, by - .96, bz), .036, 8, .032)
        slide.rod(DARK, (bx, by - .22, bz - .055), (bx, by - .70, bz - .055), .022, 6, .020, level=1)
        # Ported rifle muzzle brake & glowing bore
        slide.rod(DARK, (bx, by - .92, bz), (bx, by - 1.12, bz), .048, 8, .044)
        slide.rod(INK, (bx, by - 1.10, bz), (bx, by - 1.15, bz), .028, 6, .025)
        slide.rod(LAMP, (bx, by - 1.11, bz), (bx, by - 1.14, bz), .018, 6, .015, level=0)

        m.part('GroundMuzzle' + label, slide, (bx, by - 1.20, bz))

        # Fires rapidly in BOTH fire_ground (4-gun salvo) AND fire_rifles (rifles-only burst);
        # stays completely STILL in fire_air (ground-only rifle constraint)!
        slide.motion('fire_ground', 'y', keys)
        slide.motion('fire_rifles', 'y', keys)

    # Center fallback ground muzzle between twin chin rifles
    m.part('GroundMuzzle', pitch, (0.0, -2.02, 1.30))
    return yaw, pitch


# ---------------------------------------------------------------------------
# Main Bipedal Recon Walker Assembly
# ---------------------------------------------------------------------------

def build_recon_walker(lod):
    m = Model('ReconWalker', 3, lod)

    # 1. Suspended Reverse-Joint Pelvis Hub
    hips = m.part('Pelvis', m.root, (0.0, 0.0, 1.18))
    hips.box(DARK, (0.0, .02, 1.16), (.56, .46, .24), .06)
    hips.box(BONE, (0.0, -.04, 1.14), (.46, .44, .18), .05, level=1)
    hips.box(TEAM, (0.0, -.22, 1.14), (.26, .10, .14), .03, level=1)

    # Twin Agile Reverse-Joint Legs (Phase 0.0 and 0.5)
    build_recon_walker_leg(m, hips, -1, 'R', phase=0.0)
    build_recon_walker_leg(m, hips, 1, 'L', phase=0.5)

    # Upper Cockpit, Optical Dome, Jump Jets, 2 Top Missile Pods & 2 Bottom Rifles
    build_recon_walker_upper(m, hips)

    # Pelvis Agile Motion (strictly 1 axis per clip!)
    waves(hips, 'idle_loop', 'z', .016)
    hips.motion('move_loop', 'z', [(k / 8, .052 * abs(sin(k * pi / 4))) for k in range(9)])
    # Crisp firing brace kicks
    hips.motion('fire_ground', 'rx', [(0, 0), (.10, -2.2), (.32, -1.0), (.64, -1.6), (1, 0)])
    hips.motion('fire_rifles', 'rx', [(0, 0), (.12, -1.2), (.54, -1.2), (1, 0)])
    hips.motion('fire_air', 'rx', [(0, 0), (.14, -4.5), (.66, -3.2), (1, 0)])
    # Stabilized low crouch deploy / fold (synced exactly with -0.22m reverse-joint IK!)
    fold_anim(hips, 'z', -.22)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='recon_walker',
        build_fn=build_recon_walker,
        theme=WALKER_THEME,
        accent_cfg=JET_GLOW,
        ref_image=REF_IMAGE,
        light_scale=1.9,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )