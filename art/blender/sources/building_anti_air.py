"""Standalone Defensive Turret: Anti-Air Turret (Retractable 2-Tier Telescoping Pedestal,
Quad Plasma, Hollow 6-Tube Octagonal Missile Pod & Concave 10-Petal Stealth Radar).
Combines BOTH stances cleanly in one rig:
  - STOWED / IDLE ('idle_loop'): Compact low-profile stance (~4.15m tall, lower knuckle & mid
    collar tucked completely inside the armored octagonal base).
  - STAND-UP / ALERT ('deploy' -> 'combat_idle_loop' & all fire/reload clips): Telescopes up
    +1.56m ('LiftLower' +1.32m + 'HeadLift' +0.24m) into the tall 2-tier double-knuckle
    combat stance to engage airborne threats, then retracts cleanly in 'fold'.
Core Mechanics & Rigging:
  - ANTI-AIR ONLY: Barrels are built elevated +22 deg skyward at rest; cannot target ground/sea.
  - 360-degree unobstructed base yaw ('GroundYaw') & skyward elevation ('GroundPitch'):
    ZERO rz/rx keyframes on GroundYaw & GroundPitch so Godot 4 tracks air targets freely.
  - Stealth-Air Detection Radar ('RadarDish' + 'RadarOrigin') spinning 360 deg.
  - Alternating Mutually Exclusive Fire & Reload Cycles:
      * 'fire_plasma' / 'reload_plasma'
      * 'fire_missiles' / 'reload_missiles'
      * 'fire_plasma_reload_missiles' (Quad Plasma fires ONLY while Missiles reload!)
      * 'fire_missiles_reload_plasma' (AA Missiles fire ONLY while Plasma reloads!)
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

# Heavy Anti-Air Defense Turret palette: ceramic white, cobalt blue, gunmetal & cyan plasma
AA_THEME = {
    'ink': (.012, .018, .030),
    'dark': (.046, .068, .108),
    'steel': (.19, .24, .32),
    'silver': (.48, .55, .64),
    'bone': (.86, .90, .94),
    'team': (.05, .30, .86),
    'lamp': (.05, .95, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for 4 barrel cores, radar & muzzle bursts
AA_PLASMA = {
    'name': 'BS_AAPlasma',
    'color': (.16, .95, 1.0),
    'metal': .05,
    'rough': .08,
    'alpha': .54,
    'emission': 3.8,
}
REF_IMAGE = 'Súng phòng không (Anti-Air Turret) 3d.png'

# Dedicated raised-alert idle + individual & synchronized alternating Fire/Reload clips
EXTRA_CLIPS = {
    'combat_idle_loop': (236, 36),
    'fire_plasma': (280, 20),
    'reload_plasma': (308, 36),
    'fire_missiles': (352, 24),
    'reload_missiles': (384, 36),
    'fire_plasma_reload_missiles': (428, 36),
    'fire_missiles_reload_plasma': (472, 36),
}

# Clips where the turret holds full 2-tier STAND-UP combat elevation
RAISED_CLIPS = (
    'combat_idle_loop', 'fire_air', 'fire_plasma', 'reload_plasma',
    'fire_missiles', 'reload_missiles',
    'fire_plasma_reload_missiles', 'fire_missiles_reload_plasma',
)


# ---------------------------------------------------------------------------
# 1. Compact Octagonal Fortified Base, 4 Diagonal Hydraulic Legs & Ring
# ---------------------------------------------------------------------------

def build_aa_octagonal_base(base):
    """Build stout octagonal bunker base concealing the retracted lower pedestal tier."""
    base.rod(DARK, (0.0, 0.0, .00), (0.0, 0.0, .22), 2.00, 8, 1.96)
    base.rod(BONE, (0.0, 0.0, .20), (0.0, 0.0, 1.18), 1.86, 8, 1.32)
    base.rod(DARK, (0.0, 0.0, 1.14), (0.0, 0.0, 1.24), 1.38, 16, 1.34)

    # 8 Sloped Ceramic-White Armor Wall Panels
    for k in range(8):
        ang = k * (pi / 4)
        nx, ny = sin(ang), -cos(ang)
        e_right = Vector((cos(ang), sin(ang), 0.0))
        e_up = Vector((-nx * sin(.42), -ny * sin(.42), cos(.42))).normalized()
        e_out = e_right.cross(e_up).normalized()
        center = Vector((nx * 1.58, ny * 1.58, .69))
        oriented_prism(base, BONE, center, e_right, e_out, e_up,
                       [(-.46, 1.24, .18), (.46, .88, .16)], chamfer_ratio=.12)

    # 4 Diagonal Hydraulic Anchor Legs (45°, 135°, 225°, 315°)
    for ang_deg in (45.0, 135.0, 225.0, 315.0):
        ang = ang_deg * pi / 180.0
        rad = Vector((cos(ang), sin(ang), 0.0))
        e1, e2, e3 = ortho_basis(rad, Vector((0, 0, 1)))
        p_top = rad * 1.50 + Vector((0.0, 0.0, 1.02))
        p_mid = rad * 1.86 + Vector((0.0, 0.0, .58))
        p_foot = rad * 2.10 + Vector((0.0, 0.0, .18))

        oriented_prism(base, BONE, p_top - rad * .08, e1, e2, e3,
                       [(-.26, .52, .46), (.18, .44, .40)], chamfer_ratio=.12)
        oriented_prism(base, TEAM, p_top + Vector((0, 0, .15)) - rad * .04, e1, e2, e3,
                       [(-.22, .36, .15), (.14, .32, .13)], chamfer_ratio=.10, level=1)
        base.rod(DARK, tuple(p_top), tuple(p_mid), .115, 10, .105)
        base.rod(SILVER, tuple(p_mid), tuple(p_foot), .082, 10, .076)
        fp = rad * 2.14
        base.box(DARK, (fp.x, fp.y, .08), (.54, .54, .16), .06)
        base.box(STEEL, (fp.x, fp.y, .16), (.40, .40, .08), .04, level=1)

    # 4 Cardinal Architectural Bays (Front console + cyan tubes, Doors & Vents)
    for ang_deg, mode in ((0.0, 'front'), (90.0, 'door'), (180.0, 'door'), (270.0, 'vent')):
        ang = ang_deg * pi / 180.0
        nx, ny = sin(ang), -cos(ang)
        rad = Vector((nx, ny, 0.0))
        e_right = Vector((cos(ang), sin(ang), 0.0))
        e_up = Vector((-nx * sin(.42), -ny * sin(.42), cos(.42))).normalized()
        e_out = e_right.cross(e_up).normalized()
        rot_z = ang_deg

        for s_r in (-1, 1):
            rp = Vector((nx * 1.60, ny * 1.60, .71)) + e_right * (s_r * .46)
            oriented_prism(base, TEAM, rp, e_right, e_out, e_up,
                           [(-.48, .20, .20), (.48, .18, .18)], chamfer_ratio=.10)

        if mode == 'front':
            p_c = rad * 1.68 + Vector((0, 0, .54))
            slab(base, DARK, (p_c.x, p_c.y, .54), (.72, .32, .64), rot=(0, 0, rot_z), chamfer=.04)
            slab(base, BONE, (p_c.x, p_c.y, .70), (.66, .28, .40), rot=(0, 0, rot_z), chamfer=.03, level=1)
            p_sc = rad * 1.83 + Vector((0, 0, .72))
            slab(base, LAMP, (p_sc.x, p_sc.y, .72), (.34, .04, .11), rot=(0, 0, rot_z), level=1)
            for dx_b in (-.16, .16):
                pb = rad * 1.82 + e_right * dx_b
                slab(base, STEEL, (pb.x, pb.y, .30), (.12, .12, .28), rot=(0, 0, rot_z), level=1)
            for dx_p in (.68, .82):
                pp = rad * 1.70 + e_right * dx_p
                base.rod(LAMP, (pp.x, pp.y, .20), (pp.x, pp.y, .58), .040, 8, .040, level=1)
        elif mode == 'door':
            p_d = rad * 1.70 + Vector((0, 0, .46))
            slab(base, DARK, (p_d.x, p_d.y, .46), (.68, .32, .78), rot=(0, 0, rot_z), chamfer=.04)
            p_di = rad * 1.82 + Vector((0, 0, .48))
            slab(base, STEEL, (p_di.x, p_di.y, .48), (.48, .08, .60), rot=(0, 0, rot_z), chamfer=.02, level=1)
            p_dl = rad * 1.86 + Vector((0, 0, .65))
            slab(base, LAMP, (p_dl.x, p_dl.y, .65), (.22, .03, .08), rot=(0, 0, rot_z), level=0)
            p_st = rad * 1.96 + Vector((0, 0, .10))
            slab(base, STEEL, (p_st.x, p_st.y, .10), (.58, .28, .18), rot=(0, 0, rot_z), chamfer=.02, level=1)
            for dx_p in (-.70, -.58):
                pp = rad * 1.70 + e_right * dx_p
                base.rod(DARK, (pp.x, pp.y, .16), (pp.x, pp.y, .44), .036, 6, .036, level=1)
        else:
            p_v = rad * 1.66 + Vector((0, 0, .56))
            slab(base, DARK, (p_v.x, p_v.y, .56), (.58, .26, .48), rot=(0, 0, rot_z), chamfer=.03, level=1)
            for k in range(4):
                p_sl = rad * 1.80 + Vector((0, 0, .42 + k * .085))
                slab(base, STEEL, (p_sl.x, p_sl.y, .42 + k * .085), (.42, .04, .04),
                     rot=(0, 0, rot_z), level=0)

    # Heavy Circular 360-Deg Bearing Ring at top of Base (z = 1.20 to 1.48m)
    base.rod(DARK, (0.0, 0.0, 1.20), (0.0, 0.0, 1.40), 1.30, 20, 1.26)
    base.rod(STEEL, (0.0, 0.0, 1.26), (0.0, 0.0, 1.38), 1.32, 20, 1.30, level=1)
    for k in range(12):
        ang = k * (2 * pi / 12)
        slab(base, DARK, (1.31 * cos(ang), 1.31 * sin(ang), 1.32), (.13, .11, .15),
             rot=(0, 0, ang * 180 / pi + 90.0), chamfer=.02, level=1)
    base.rod(BONE, (0.0, 0.0, 1.38), (0.0, 0.0, 1.48), 1.18, 18, 1.10)


# ---------------------------------------------------------------------------
# 2. Retractable 2-Tier Telescoping Pedestal (GroundYaw -> LiftLower -> HeadLift)
# ---------------------------------------------------------------------------

def build_aa_telescoping_pedestal(m, base):
    """Build compact-at-rest pedestal that telescopes UP +1.56m into the tall 2-tier stance!
      - Stowed ('idle_loop'): LiftLower=0.0, HeadLift=0.0 -> compact low turret (trunnion z=2.52m).
      - Deployed ('deploy' -> combat): LiftLower=+1.32m, HeadLift=+0.24m -> tall 2-tier double-knuckle
        pedestal matching FRONT VIEW 1:1 (trunnion z=4.08m)!
      - GroundYaw has ZERO rz keyframes -> Godot rotates 360° freely in EVERY stance!
    """
    yaw = m.part('GroundYaw', base, (0.0, 0.0, 1.46))

    # Stationary circular rotating collar cap bolted onto GroundYaw (z = 1.46..1.58)
    yaw.rod(DARK, (0.0, 0.0, 1.46), (0.0, 0.0, 1.56), 1.06, 18, 1.00)
    yaw.rod(BONE, (0.0, 0.0, 1.52), (0.0, 0.0, 1.59), .98, 18, .94)

    # --- STAGE 1: LiftLower (rises +1.32m out of bunker base on 'deploy'!) ---
    # Built in STOWED coordinates (z = 0.20..2.28):
    #   * Lower Knuckle (0.20..0.90) + Twin Pillars (0.86..1.16) + Mid Flared Saucer (1.12..1.46)
    #     sit 100% hidden inside the opaque armored Base when stowed!
    #   * Upper Knuckle (1.46..2.28) sits flush on top of Base ring when stowed (compact look!),
    #     and rises cleanly to z = 2.78..3.60 when deployed!
    lift_low = m.part('LiftLower', yaw, (0.0, 0.0, 1.46))

    # A. Lower Knuckle Joint (stowed z = 0.20..0.90 -> deployed z = 1.52..2.22!)
    lift_low.box(DARK, (0.0, 0.0, .34), (1.14, .80, .24), .04)
    for sy in (-.41, .41):
        lift_low.box(LAMP, (0.0, sy, .36), (.26, .035, .075), level=1)
    lift_low.rod(DARK, (-.38, 0.0, .62), (.38, 0.0, .62), .25, 14, .25)
    for k in range(5):
        lift_low.rod(STEEL, (-.26 + k * .13, 0.0, .62), (-.21 + k * .13, 0.0, .62),
                     .27, 14, .27, level=1)
    for s in (-1, 1):
        slab(lift_low, BONE, (s * .48, 0.0, .60), (.24, .66, .56), chamfer=.07)
        lift_low.rod(DARK, (s * .52, 0.0, .62), (s * .68, 0.0, .62), .18, 12, .18, level=1)
        lift_low.rod(STEEL, (s * .60, 0.0, .62), (s * .71, 0.0, .62), .11, 10, .11, level=0)

    # B. Twin Lower Pillars & Mid Flared White Saucer Collar (stowed 0.84..1.46 -> deployed 2.16..2.78!)
    for s in (-1, 1):
        lift_low.box(DARK, (s * .25, 0.0, 1.00), (.19, .42, .44), .04)
        lift_low.box(STEEL, (s * .25, 0.0, 1.00), (.11, .46, .34), .02, level=1)
    lift_low.rod(DARK, (0.0, 0.0, 1.06), (0.0, 0.0, 1.28), .46, 16, .64)
    lift_low.rod(STEEL, (0.0, 0.0, 1.18), (0.0, 0.0, 1.30), .56, 16, .68, level=1)
    lift_low.rod(BONE, (0.0, 0.0, 1.24), (0.0, 0.0, 1.46), .70, 16, .92)
    lift_low.rod(DARK, (0.0, 0.0, 1.42), (0.0, 0.0, 1.50), .86, 16, .82)

    # C. Upper Wide Knuckle Joint (stowed z = 1.48..2.28 -> deployed z = 2.80..3.60!)
    lift_low.box(DARK, (0.0, 0.0, 1.66), (1.28, .88, .26), .04)
    for sy in (-.45, .45):
        lift_low.box(LAMP, (0.0, sy, 1.68), (.30, .035, .080), level=1)
    lift_low.rod(DARK, (-.44, 0.0, 1.96), (.44, 0.0, 1.96), .29, 14, .29)
    for k in range(5):
        lift_low.rod(STEEL, (-.30 + k * .15, 0.0, 1.96), (-.24 + k * .15, 0.0, 1.96),
                     .31, 14, .31, level=1)
    for s in (-1, 1):
        slab(lift_low, BONE, (s * .56, 0.0, 1.94), (.28, .76, .66), chamfer=.08)
        lift_low.rod(DARK, (s * .60, 0.0, 1.96), (s * .78, 0.0, 1.96), .21, 12, .21, level=1)
        lift_low.rod(STEEL, (s * .70, 0.0, 1.96), (s * .81, 0.0, 1.96), .13, 10, .13, level=0)

    # --- STAGE 2: HeadLift (child of LiftLower; extends extra +0.24m to lock tall combat head!) ---
    head_lift = m.part('HeadLift', lift_low, (0.0, 0.0, 2.02))
    # Twin sturdy vertical dark support arms linking Upper Knuckle drum cleanly to Pitch Trunnion
    for s in (-1, 1):
        head_lift.box(DARK, (s * .30, 0.0, 2.26), (.22, .44, .62), .04)
        head_lift.box(STEEL, (s * .30, 0.0, 2.26), (.14, .48, .48), .02, level=1)
        # Twin Rear Curved Hydraulic/Power Conduits riding seamlessly with the upper neck!
        head_lift.rod(DARK, (s * .24, .42, 2.42), (s * .26, .62, 2.16), .055, 8, .052, level=1)
        head_lift.rod(STEEL, (s * .26, .62, 2.16), (s * .24, .48, 1.84), .052, 8, .052, level=1)
    # Central pitch axle trunnion drum (stowed z = 2.52m -> deployed z = 4.08m!)
    head_lift.rod(DARK, (-.44, 0.0, 2.52), (.44, 0.0, 2.52), .22, 12, .22)

    # --- Stand-Up ('deploy') & Retract ('fold') Telescoping Animations (pure single-axis 'z'!) ---
    lift_low.motion('deploy', 'z', [(0.00, 0.0), (.14, .12), (.64, 1.24), (.82, 1.32), (1.00, 1.32)])
    head_lift.motion('deploy', 'z', [(0.00, 0.0), (.34, 0.0), (.78, .22), (.92, .24), (1.00, .24)])

    lift_low.motion('fold', 'z', [(0.00, 1.32), (.22, 1.30), (.78, .08), (1.00, 0.0)])
    head_lift.motion('fold', 'z', [(0.00, .24), (.38, .02), (.55, 0.0), (1.00, 0.0)])

    # Hold FULL 2-tier standing height across combat_idle_loop & every fire/reload clip!
    for clip in RAISED_CLIPS:
        lift_low.motion(clip, 'z', [(0.00, 1.32), (1.00, 1.32)])
        head_lift.motion(clip, 'z', [(0.00, .24), (1.00, .24)])

    return yaw, head_lift


# ---------------------------------------------------------------------------
# 3. Skyward AA Head, 4 Quad Plasma, Hollow 6-Tube Pod & Concave 10-Petal Radar
# ---------------------------------------------------------------------------

def build_aa_turret_head(m, head_lift):
    """Build +22° skyward AA head with Quad Plasma, Hollow 6-Tube Pod & Concave 10-Petal Radar."""
    trunnion = (0.0, 0.0, 2.52)

    # GroundPitch carries ZERO animation keyframes -> Godot tracks airborne targets freely!
    pitch = m.part('GroundPitch', head_lift, trunnion)
    head = m.part('TurretHead', pitch, trunnion)

    # Permanent +22° upward skyward basis vectors (clears base by +0.38m even when stowed!)
    el_rad = 22.0 * pi / 180.0
    ce = cos(el_rad)
    se = sin(el_rad)
    P0 = Vector(trunnion)
    e_x = Vector((1.0, 0.0, 0.0))
    e_fwd = Vector((0.0, -ce, se))   # Forward along skyward bore (-Y, +Z at 22°)
    e_up = Vector((0.0, se, ce))     # Perpendicular upward normal of turret head

    def pt(s_len, ox=0.0, ou=0.0):
        return tuple(P0 + e_fwd * s_len + e_x * ox + e_up * ou)

    # --- A. Main Skyward Armored Housing & Twin-Strip Vertical Cyan Chest Core ---
    u0 = .18
    oriented_prism(head, DARK, P0 + e_fwd * -.16 + e_up * u0, e_x, e_up, e_fwd,
                   [(-.72, 1.48, 1.18), (.50, 1.52, 1.20)], chamfer_ratio=.14)
    for s in (-1, 1):
        oriented_prism(head, BONE, P0 + e_fwd * -.14 + e_x * (s * .28) + e_up * (u0 + .02),
                       e_x, e_up, e_fwd, [(-.68, .15, 1.30), (.56, .15, 1.30)], chamfer_ratio=.12)
        oriented_prism(head, BONE, P0 + e_fwd * -.16 + e_x * (s * .64) + e_up * u0,
                       e_x, e_up, e_fwd, [(-.70, .50, 1.20), (.54, .48, 1.20)], chamfer_ratio=.18)
        oriented_prism(head, TEAM, P0 + e_fwd * -.80 + e_x * (s * .54) + e_up * u0,
                       e_x, e_up, e_fwd, [(-.14, .48, 1.06), (.14, .54, 1.10)], chamfer_ratio=.14)
        for k in range(4):
            oriented_prism(head, DARK,
                           P0 + e_fwd * (-.62 + k * .09) + e_x * (s * .90) + e_up * (u0 + .26),
                           e_x, e_up, e_fwd, [(-.02, .04, .17), (.02, .04, .17)],
                           chamfer_ratio=0.0, level=0)
        for dx_sl in (-.065, .065):
            oriented_prism(head, LAMP,
                           P0 + e_fwd * .54 + e_x * (s * .62 + dx_sl) + e_up * u0,
                           e_x, e_up, e_fwd, [(-.02, .042, .13), (.02, .042, .13)],
                           chamfer_ratio=0.0, level=0)

    oriented_prism(head, TEAM, P0 + e_fwd * -.18 + e_up * (u0 + .66), e_x, e_up, e_fwd,
                   [(-.64, .48, .12), (.52, .44, .10)], chamfer_ratio=.12)
    oriented_prism(head, BONE, P0 + e_fwd * -.24 + e_up * (u0 + .60), e_x, e_up, e_fwd,
                   [(-.64, 1.40, .12), (.48, 1.34, .10)], chamfer_ratio=.12, level=1)

    build_antenna(m, head, pt(-.26, -.26, u0 + .68), height=.78, label='0', beacon=False, sway_deg=4.5)
    build_antenna(m, head, pt(-.38, -.38, u0 + .68), height=.48, label='1', beacon=False, sway_deg=3.0)

    # Signature TWIN-STRIP Vertical Glowing Cyan Central Core on Front Chest
    oriented_prism(head, INK, P0 + e_fwd * .46 + e_up * (u0 + .02), e_x, e_up, e_fwd,
                   [(-.08, .42, 1.10), (.08, .40, 1.08)], chamfer_ratio=.08)
    oriented_prism(head, STEEL, P0 + e_fwd * .48 + e_up * (u0 + .02), e_x, e_up, e_fwd,
                   [(-.04, .16, .98), (.04, .15, .96)], chamfer_ratio=.06, level=1)
    core = m.part('PlasmaCore', head, pt(.50, 0.0, u0 + .02))
    for sx_c in (-.14, .14):
        oriented_prism(core, LAMP, P0 + e_fwd * .52 + e_x * sx_c + e_up * (u0 + .02),
                       e_x, e_up, e_fwd, [(-.025, .052, .92), (.025, .048, .90)],
                       chamfer_ratio=.04)
        oriented_prism(core, ACCENT, P0 + e_fwd * .535 + e_x * sx_c + e_up * (u0 + .02),
                       e_x, e_up, e_fwd, [(-.020, .080, .96), (.020, .074, .94)],
                       chamfer_ratio=.05, level=0)
    core_pulse = [(0.00, 0.0), (.18, .07), (.36, -.02), (.54, .08), (.74, -.02), (.90, .06), (1.00, 0.0)]
    for clip in ('reload_plasma', 'fire_missiles_reload_plasma'):
        core.motion(clip, 'z', core_pulse)

    # --- B. Detailed Back Architecture (Rear Hex Reactor Core + Twin Exhausts + Cooling Vents) ---
    oriented_prism(head, BONE, P0 + e_fwd * -.92 + e_up * u0, e_x, e_up, e_fwd,
                   [(-.14, .64, .86), (.14, .70, .92)], chamfer_ratio=.18)
    oriented_prism(head, TEAM, P0 + e_fwd * -.94 + e_up * (u0 + .36), e_x, e_up, e_fwd,
                   [(-.12, .48, .17), (.12, .52, .19)], chamfer_ratio=.14, level=1)
    oriented_prism(head, DARK, P0 + e_fwd * -1.03 + e_up * (u0 - .10), e_x, e_up, e_fwd,
                   [(-.06, .40, .44), (.06, .44, .48)], chamfer_ratio=.14)
    for k in range(4):
        oriented_prism(head, LAMP, P0 + e_fwd * -1.08 + e_up * (u0 - .20 + k * .062),
                       e_x, e_up, e_fwd, [(-.015, .22, .03), (.015, .22, .03)],
                       chamfer_ratio=0.0, level=0)
    for s, label in ((-1, 'R'), (1, 'L')):
        head.rod(DARK, pt(-.80, s * .44, u0 - .32), pt(-1.12, s * .44, u0 - .44), .18, 12, .15)
        head.rod(INK, pt(-1.04, s * .44, u0 - .41), pt(-1.14, s * .44, u0 - .45), .12, 10, .11)
        head.rod(LAMP, pt(-1.06, s * .44, u0 - .42), pt(-1.15, s * .44, u0 - .46), .095, 10, .085)
        oriented_prism(head, LAMP, P0 + e_fwd * -.98 + e_x * (s * .56) + e_up * (u0 - .10),
                       e_x, e_up, e_fwd, [(-.02, .19, .055), (.02, .19, .055)],
                       chamfer_ratio=0.0, level=0)
        vent = m.part('CoolingVent' + label, head, pt(-.94, s * .56, u0 + .24))
        oriented_prism(vent, DARK, P0 + e_fwd * -.94 + e_x * (s * .56) + e_up * (u0 + .24),
                       e_x, e_up, e_fwd, [(-.08, .30, .44), (.08, .30, .44)], chamfer_ratio=.10)
        for k in range(5):
            oriented_prism(vent, STEEL,
                           P0 + e_fwd * -1.01 + e_x * (s * .56) + e_up * (u0 + .09 + k * .074),
                           e_x, e_up, e_fwd, [(-.02, .21, .030), (.02, .21, .030)],
                           chamfer_ratio=0.0, level=0)
        vent_open = [(0.00, 0.0), (.14, s * .14), (.78, s * .14), (.94, s * .02), (1.00, 0.0)]
        for clip in ('reload_plasma', 'fire_missiles_reload_plasma'):
            vent.motion(clip, 'x', vent_open)

    # --- C. CONCAVE 10-PETAL PARABOLIC RADAR DISH ON UPPER-RIGHT ROOF (+X) ---
    rx, ry, rz = pt(-.30, .58, u0 + .66)
    head.rod(BONE, (rx, ry, rz - .06), (rx, ry, rz + .08), .28, 8, .24)
    head.rod(DARK, (rx, ry, rz + .06), (rx, ry, rz + .15), .20, 8, .18, level=1)

    dish = m.part('RadarDish', head, (rx, ry, rz + .14))
    dish.box(DARK, (rx, ry + .04, rz + .25), (.18, .22, .20), .03)
    dish.rod(STEEL, (rx - .13, ry + .04, rz + .26), (rx + .13, ry + .04, rz + .26),
             .065, 10, .065, level=1)
    dish.rod(DARK, (rx, ry + .06, rz + .28), (rx, ry + .13, rz + .50), .088, 8, .080)

    c_bowl = Vector((rx, ry + .05, rz + .58))
    d_fwd = Vector((0.0, -cos(.44), sin(.44))).normalized()
    d_x = Vector((1.0, 0.0, 0.0))
    d_up = d_fwd.cross(d_x).normalized()

    dish.rod(DARK, tuple(c_bowl - d_fwd * .07), tuple(c_bowl + d_fwd * .05), .11, 10, .095)
    dish.rod(STEEL, tuple(c_bowl + d_fwd * .02), tuple(c_bowl + d_fwd * .07), .085, 10, .068, level=1)
    for k in range(10):
        ang = k * (2 * pi / 10)
        rad_d = d_x * cos(ang) + d_up * sin(ang)
        tan_d = -d_x * sin(ang) + d_up * cos(ang)
        p_in = c_bowl + rad_d * .085
        p_out = c_bowl + rad_d * .42 + d_fwd * .15
        v_p = p_out - p_in
        l_p = v_p.length
        e_len = v_p.normalized()
        e_norm = tan_d.cross(e_len).normalized()
        oriented_prism(dish, BONE, (p_in + p_out) * .5, tan_d, e_norm, e_len,
                       [(-l_p * .50, .072, .032), (l_p * .50, .280, .026)], chamfer_ratio=.06)
        oriented_prism(dish, STEEL, (p_in + p_out) * .5 - e_norm * .020, tan_d, e_norm, e_len,
                       [(-l_p * .46, .058, .015), (l_p * .46, .252, .013)], chamfer_ratio=.04, level=1)

    p_tip = c_bowl + d_fwd * .35
    for k in range(3):
        ang = (k * 2 * pi / 3) + .52
        rad_t = d_x * cos(ang) + d_up * sin(ang)
        p_anchor = c_bowl + rad_t * .28 + d_fwd * .09
        dish.rod(DARK, tuple(p_anchor), tuple(p_tip), .020, 6, .015)
    dish.rod(DARK, tuple(p_tip - d_fwd * .04), tuple(p_tip + d_fwd * .02), .050, 10, .048, level=1)
    orb(dish, LAMP, tuple(p_tip + d_fwd * .03), .062, 10)
    orb(dish, ACCENT, tuple(p_tip + d_fwd * .03), .086, 10, level=0)

    # Side-mounted 4-bar transmitter pod + curved cyan cable + upright whip antenna
    tx, ty, tz = rx + .35, ry + .05, rz + .40
    dish.rod(DARK, (rx + .09, ty, tz + .05), (tx - .05, ty, tz + .02), .042, 6, .038, level=1)
    slab(dish, DARK, (tx, ty, tz), (.17, .20, .29), rot=(0, -14, 0), chamfer=.03)
    slab(dish, STEEL, (tx, ty, tz), (.18, .16, .22), rot=(0, -14, 0), chamfer=.02, level=1)
    for k in range(4):
        slab(dish, LAMP, (tx + .075, ty - .055, tz - .08 + k * .052), (.038, .10, .024),
             rot=(0, -14, 0), level=0)
    dish.rod(LAMP, (tx - .02, ty, tz - .14), (tx - .08, ty, rz + .20), .022, 6, .022, level=1)
    dish.rod(LAMP, (tx - .08, ty, rz + .20), (rx + .11, ty, rz + .24), .022, 6, .022, level=1)
    dish.rod(DARK, (tx - .02, ty + .05, tz + .13), (tx - .02, ty + .05, tz + .29), .034, 6, .022)
    dish.rod(STEEL, (tx - .02, ty + .05, tz + .27), (tx - .02, ty + .05, tz + .74), .018, 6, .009, level=1)

    for clip, turns in (
        ('idle_loop', 1), ('deploy', 2), ('fold', 1), ('combat_idle_loop', 2),
        ('fire_air', 2), ('fire_plasma', 2), ('reload_plasma', 2),
        ('fire_missiles', 2), ('reload_missiles', 2),
        ('fire_plasma_reload_missiles', 2), ('fire_missiles_reload_plasma', 2),
    ):
        dish.motion(clip, 'rz', [(k / 24, 360.0 * turns * k / 24) for k in range(25)])
    m.part('RadarOrigin', head, tuple(c_bowl + d_fwd * .18))

    # --- D. FOUR QUAD SKYWARD PLASMA CANNONS (2x2: TL, TR, BL, BR) ---
    d_rec = .22
    ry_a = [
        (0.00, 0.0), (.07, d_rec * ce), (.20, d_rec * .15 * ce),
        (.50, 0.0), (.57, d_rec * ce), (.72, d_rec * .15 * ce), (1.00, 0.0),
    ]
    rz_a = [
        (0.00, 0.0), (.07, -d_rec * se), (.20, -d_rec * .15 * se),
        (.50, 0.0), (.57, -d_rec * se), (.72, -d_rec * .15 * se), (1.00, 0.0),
    ]
    ry_b = [
        (0.00, 0.0), (.24, 0.0), (.31, d_rec * ce), (.45, d_rec * .15 * ce),
        (.74, 0.0), (.81, d_rec * ce), (.95, d_rec * .15 * ce), (1.00, 0.0),
    ]
    rz_b = [
        (0.00, 0.0), (.24, 0.0), (.31, -d_rec * se), (.45, -d_rec * .15 * se),
        (.74, 0.0), (.81, -d_rec * se), (.95, -d_rec * .15 * se), (1.00, 0.0),
    ]

    d_cool = .16
    cool_y = [(0.00, 0.0), (.12, d_cool * ce), (.80, d_cool * ce), (.94, d_cool * .10 * ce), (1.00, 0.0)]
    cool_z = [(0.00, 0.0), (.12, -d_cool * se), (.80, -d_cool * se), (.94, -d_cool * .10 * se), (1.00, 0.0)]

    fl_d = 1.54
    fl_ya = [
        (0.00, 0.0), (.04, -fl_d * ce), (.14, 0.0),
        (.50, 0.0), (.54, -fl_d * ce), (.64, 0.0), (1.00, 0.0),
    ]
    fl_za = [
        (0.00, 0.0), (.04, fl_d * se), (.14, 0.0),
        (.50, 0.0), (.54, fl_d * se), (.64, 0.0), (1.00, 0.0),
    ]
    fl_yb = [
        (0.00, 0.0), (.24, 0.0), (.28, -fl_d * ce), (.38, 0.0),
        (.74, 0.0), (.78, -fl_d * ce), (.88, 0.0), (1.00, 0.0),
    ]
    fl_zb = [
        (0.00, 0.0), (.24, 0.0), (.28, fl_d * se), (.38, 0.0),
        (.74, 0.0), (.78, fl_d * se), (.88, 0.0), (1.00, 0.0),
    ]

    barrel_specs = [
        ('TL', -.62, u0 + .28, ry_a, rz_a, fl_ya, fl_za),
        ('TR',  .62, u0 + .28, ry_b, rz_b, fl_yb, fl_zb),
        ('BL', -.62, u0 - .28, ry_b, rz_b, fl_yb, fl_zb),
        ('BR',  .62, u0 - .28, ry_a, rz_a, fl_ya, fl_za),
    ]
    for tag, ox, ou, k_ry, k_rz, k_fy, k_fz in barrel_specs:
        b_piv = pt(.24, ox, ou)
        rec_y = m.part('PlasmaRecY' + tag, head, b_piv)
        slide = m.part('PlasmaSlide' + tag, rec_y, b_piv)

        oriented_prism(slide, TEAM, P0 + e_fwd * .54 + e_x * ox + e_up * ou,
                       e_x, e_up, e_fwd, [(-.36, .32, .32), (.36, .30, .30)], chamfer_ratio=.16)
        oriented_prism(slide, DARK, P0 + e_fwd * .56 + e_x * ox + e_up * ou,
                       e_x, e_up, e_fwd, [(-.26, .34, .12), (.26, .34, .12)],
                       chamfer_ratio=.08, level=1)
        slide.rod(DARK, pt(.86, ox, ou), pt(1.64, ox, ou), .122, 10, .114)
        for k in range(3):
            slide.rod(TEAM, pt(.92 + k * .08, ox, ou), pt(.97 + k * .08, ox, ou),
                      .142, 10, .142, level=1)
        oriented_prism(slide, LAMP, P0 + e_fwd * 1.30 + e_x * ox + e_up * ou,
                       e_x, e_up, e_fwd, [(-.30, .254, .056), (.30, .254, .056)],
                       chamfer_ratio=.04, level=1)
        oriented_prism(slide, ACCENT, P0 + e_fwd * 1.30 + e_x * ox + e_up * ou,
                       e_x, e_up, e_fwd, [(-.32, .274, .082), (.32, .274, .082)],
                       chamfer_ratio=.06, level=0)
        slide.rod(BONE, pt(1.58, ox, ou), pt(2.12, ox, ou), .158, 8, .150)
        for k in range(2):
            oriented_prism(slide, DARK, P0 + e_fwd * (1.82 + k * .11) + e_x * ox + e_up * ou,
                           e_x, e_up, e_fwd, [(-.024, .316, .072), (.024, .316, .072)],
                           chamfer_ratio=0.0, level=0)
        slide.rod(DARK, pt(2.06, ox, ou), pt(2.16, ox, ou), .122, 8, .114)
        slide.rod(INK, pt(2.11, ox, ou), pt(2.18, ox, ou), .082, 8, .076)
        slide.rod(LAMP, pt(2.10, ox, ou), pt(2.15, ox, ou), .048, 6, .042, level=0)

        m.part('PlasmaMuzzle' + tag, slide, pt(2.24, ox, ou))

        fl_piv = pt(.70, ox, ou)
        fl_y = m.part('PlasmaFlashY' + tag, slide, fl_piv)
        fl_z = m.part('PlasmaFlashZ' + tag, fl_y, fl_piv)
        fl_z.rod(LAMP, pt(.60, ox, ou), pt(.92, ox, ou), .085, 8, .022)
        fl_z.rod(ACCENT, pt(.56, ox, ou), pt(1.10, ox, ou), .118, 10, .016)

        for clip in ('fire_air', 'fire_plasma', 'fire_plasma_reload_missiles'):
            rec_y.motion(clip, 'y', k_ry)
            slide.motion(clip, 'z', k_rz)
            fl_y.motion(clip, 'y', k_fy)
            fl_z.motion(clip, 'z', k_fz)

        for clip in ('reload_plasma', 'fire_missiles_reload_plasma'):
            rec_y.motion(clip, 'y', cool_y)
            slide.motion(clip, 'z', cool_z)

    # --- E. HOLLOW 6-TUBE OCTAGONAL MISSILE POD (+X) & 4-TUBE SHOULDER POD (-X) ---
    m_fire_d = .34
    mf_y_l = [(0.00, 0.0), (.10, -m_fire_d * ce), (.28, -m_fire_d * ce), (.74, -.04 * ce), (1.00, 0.0)]
    mf_z_l = [(0.00, 0.0), (.10, m_fire_d * se), (.28, m_fire_d * se), (.74, .04 * se), (1.00, 0.0)]
    mf_y_r = [(0.00, 0.0), (.24, 0.0), (.34, -m_fire_d * ce), (.52, -m_fire_d * ce), (.88, -.04 * ce), (1.00, 0.0)]
    mf_z_r = [(0.00, 0.0), (.24, 0.0), (.34, m_fire_d * se), (.52, m_fire_d * se), (.88, .04 * se), (1.00, 0.0)]

    m_rel_d = .28
    mr_y = [(0.00, 0.0), (.16, m_rel_d * ce), (.62, m_rel_d * ce), (.88, .02 * ce), (1.00, 0.0)]
    mr_z = [(0.00, 0.0), (.16, -m_rel_d * se), (.62, -m_rel_d * se), (.88, -.02 * se), (1.00, 0.0)]

    # 1. Right-Flank (+X) HOLLOW 6-Tube (2x3) Octagonal AA Missile Pod
    lx, lu, ls = 1.10, u0 - .02, -.12
    oriented_prism(head, TEAM, P0 + e_fwd * (ls - .32) + e_x * lx + e_up * lu,
                   e_x, e_up, e_fwd, [(-.14, .42, .56), (.14, .44, .58)], chamfer_ratio=.22)
    oriented_prism(head, BONE, P0 + e_fwd * (ls - .02) + e_x * lx + e_up * lu,
                   e_x, e_up, e_fwd, [(-.22, .44, .58), (.22, .44, .58)], chamfer_ratio=.22)
    oriented_prism(head, TEAM, P0 + e_fwd * (ls + .12) + e_x * lx + e_up * lu,
                   e_x, e_up, e_fwd, [(-.055, .46, .60), (.055, .46, .60)], chamfer_ratio=.22, level=1)
    oriented_prism(head, INK, P0 + e_fwd * (ls + .19) + e_x * lx + e_up * lu,
                   e_x, e_up, e_fwd, [(-.02, .32, .46), (.02, .32, .46)], chamfer_ratio=.18)
    oriented_prism(head, DARK, P0 + e_fwd * (ls + .12) + e_x * (lx + .225) + e_up * lu,
                   e_x, e_up, e_fwd, [(-.05, .04, .24), (.05, .04, .24)], chamfer_ratio=.08, level=1)
    oriented_prism(head, LAMP, P0 + e_fwd * (ls + .12) + e_x * (lx + .242) + e_up * lu,
                   e_x, e_up, e_fwd, [(-.025, .02, .17), (.025, .02, .17)], chamfer_ratio=0.0, level=0)
    for k in range(4):
        oriented_prism(head, DARK, P0 + e_fwd * (ls - .16 + k * .045) + e_x * (lx + .225) + e_up * (lu + .15),
                       e_x, e_up, e_fwd, [(-.012, .02, .08), (.012, .02, .08)],
                       chamfer_ratio=0.0, level=0)

    s_mouth = ls + .31
    for dx_w, du_w, w_w, h_w in (
        (0.0,  .265, .23, .060),
        (0.0, -.265, .23, .060),
        (-.195, 0.0, .060, .33),
        ( .195, 0.0, .060, .33),
    ):
        oriented_prism(head, BONE, P0 + e_fwd * s_mouth + e_x * (lx + dx_w) + e_up * (lu + du_w),
                       e_x, e_up, e_fwd, [(-.13, w_w, h_w), (.13, w_w * .94, h_w * .94)],
                       chamfer_ratio=.08)
    for sx_c in (-1, 1):
        for su_c in (-1, 1):
            c_dir = (e_x * sx_c + e_up * su_c).normalized()
            c_tan = (-e_x * su_c + e_up * sx_c).normalized()
            p_cn = P0 + e_fwd * s_mouth + e_x * (lx + sx_c * .150) + e_up * (lu + su_c * .208)
            oriented_prism(head, BONE, p_cn, c_tan, c_dir, e_fwd,
                           [(-.13, .155, .060), (.13, .145, .054)], chamfer_ratio=.06, level=1)

    mp_yl = m.part('MissilePackYL', head, pt(ls, lx, lu))
    mp_zl = m.part('MissilePackZL', mp_yl, pt(ls, lx, lu))
    for dx_m in (-.074, .074):
        for du_m in (-.138, 0.0, .138):
            mp_zl.rod(DARK, pt(ls + .18, lx + dx_m, lu + du_m),
                      pt(ls + .30, lx + dx_m, lu + du_m), .046, 8, .046)
            mp_zl.rod(TEAM, pt(ls + .29, lx + dx_m, lu + du_m),
                      pt(ls + .34, lx + dx_m, lu + du_m), .048, 8, .046, level=1)
            mp_zl.rod(BONE, pt(ls + .33, lx + dx_m, lu + du_m),
                      pt(ls + .51, lx + dx_m, lu + du_m), .045, 8, .009)
    m.part('MissileMuzzleL', head, pt(ls + .56, lx, lu))

    # 2. Top-Left Shoulder (-X Top) Compact 4-Tube (2x2) AA Missile Pod
    rx_p, ru_p, rs_p = -.56, u0 + .74, -.10
    oriented_prism(head, BONE, P0 + e_fwd * rs_p + e_x * rx_p + e_up * ru_p,
                   e_x, e_up, e_fwd, [(-.32, .34, .32), (.32, .32, .30)], chamfer_ratio=.14)
    oriented_prism(head, TEAM, P0 + e_fwd * (rs_p - .08) + e_x * rx_p + e_up * ru_p,
                   e_x, e_up, e_fwd, [(-.11, .36, .34), (.11, .36, .34)], chamfer_ratio=.12, level=1)
    oriented_prism(head, DARK, P0 + e_fwd * (rs_p + .30) + e_x * rx_p + e_up * ru_p,
                   e_x, e_up, e_fwd, [(-.06, .30, .28), (.06, .28, .26)], chamfer_ratio=.10)
    oriented_prism(head, INK, P0 + e_fwd * (rs_p + .34) + e_x * rx_p + e_up * ru_p,
                   e_x, e_up, e_fwd, [(-.02, .24, .22), (.02, .24, .22)], chamfer_ratio=.06)

    mp_yr = m.part('MissilePackYR', head, pt(rs_p, rx_p, ru_p))
    mp_zr = m.part('MissilePackZR', mp_yr, pt(rs_p, rx_p, ru_p))
    for dx_m in (-.062, .062):
        for du_m in (-.060, .060):
            mp_zr.rod(DARK, pt(rs_p + .12, rx_p + dx_m, ru_p + du_m),
                      pt(rs_p + .30, rx_p + dx_m, ru_p + du_m), .038, 8, .036)
            mp_zr.rod(BONE, pt(rs_p + .29, rx_p + dx_m, ru_p + du_m),
                      pt(rs_p + .43, rx_p + dx_m, ru_p + du_m), .036, 8, .009)
    m.part('MissileMuzzleR', head, pt(rs_p + .50, rx_p, ru_p))

    # 3. Left-Flank (-X) Compact 2-Cell Countermeasure/Sensor Pod
    oriented_prism(head, BONE, P0 + e_fwd * -.16 + e_x * -1.02 + e_up * (u0 - .02),
                   e_x, e_up, e_fwd, [(-.30, .26, .42), (.30, .24, .40)], chamfer_ratio=.16, level=1)
    oriented_prism(head, DARK, P0 + e_fwd * .15 + e_x * -1.02 + e_up * (u0 - .02),
                   e_x, e_up, e_fwd, [(-.04, .20, .32), (.04, .20, .32)], chamfer_ratio=.08, level=1)
    for du_s in (-.080, .080):
        head.rod(SILVER, pt(.13, -1.02, u0 - .02 + du_s), pt(.21, -1.02, u0 - .02 + du_s),
                 .048, 8, .042, level=0)

    # Wire up Alternating Missile Launch & Reload clips
    for clip in ('fire_missiles', 'fire_missiles_reload_plasma'):
        mp_yl.motion(clip, 'y', mf_y_l)
        mp_zl.motion(clip, 'z', mf_z_l)
        mp_yr.motion(clip, 'y', mf_y_r)
        mp_zr.motion(clip, 'z', mf_z_r)
    for clip in ('reload_missiles', 'fire_plasma_reload_missiles'):
        mp_yl.motion(clip, 'y', mr_y)
        mp_zl.motion(clip, 'z', mr_z)
        mp_yr.motion(clip, 'y', mr_y)
        mp_zr.motion(clip, 'z', mr_z)

    m.part('AirMuzzle', head, pt(2.24, 0.0, u0))
    return pitch


# ---------------------------------------------------------------------------
# Main Retractable Anti-Air Turret Assembly
# ---------------------------------------------------------------------------

def build_anti_air_turret(lod):
    m = Model('AntiAirTurret', 46, lod)
    base = m.part('Base', m.root, (0.0, 0.0, 0.0))

    build_aa_octagonal_base(base)
    _, head_lift = build_aa_telescoping_pedestal(m, base)
    build_aa_turret_head(m, head_lift)

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='anti_air',
        build_fn=build_anti_air_turret,
        theme=AA_THEME,
        accent_cfg=AA_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=2.7,
        cam_views=[('hero', (.64, -1, .50)), ('front', (0, -1, .08)),
                   ('side', (1, 0, .08)), ('back', (0, 1, .08))],
        extra_clips=EXTRA_CLIPS,
    )