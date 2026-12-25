"""Standalone Titan Vigilante script (aerial interceptor / armored vigilante build).
Strictly aligned to Vigilante_3d.png; uses shared heroic chassis from titan_core.py.
Local -Y is forward, +Z is up.
"""
from pathlib import Path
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
    'bone': (.82, .87, .92),
    'team': (.03, .24, .88),
    'lamp': (.05, .94, 1.0),
}
# 4th material slot: tactical amber-gold caution accents & weapon sensor blocks
ACCENT_CFG = {
    'name': 'BS_Amber',
    'color': (.98, .66, .10),
    'metal': .45,
    'rough': .26,
    'alpha': 1.0,
    'emission': .45,
}
REF_IMAGE = 'Vigilante_3d.png'


# ---------------------------------------------------------------------------
# Precision orthonormal geometry helpers (guaranteed outward normals)
# ---------------------------------------------------------------------------

def ortho_basis(axis, up_hint=Vector((0, 0, 1))):
    """Return right-handed orthonormal basis (e1, e2, e3) with e3 = unit(axis)."""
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


def wing_blade(part, root_pt, tip_pt, root_chord, tip_chord, thickness,
               side, trim_mat=TEAM, glow=True, amber_mark=False, level=2):
    """Swept fighter-jet airfoil blade with guaranteed top leading-edge trim on both sides."""
    if part.lod > level:
        return
    root = Vector(root_pt)
    tip = Vector(tip_pt)
    span_vec = tip - root
    span_len = span_vec.length
    e_span = span_vec.normalized()

    # Keep thickness oriented front-to-back and chord strictly top-to-bottom (+Z leading edge)
    thick_hint = Vector((-side * .22, 1.0, 0.0))
    e_thick = (thick_hint - e_span * thick_hint.dot(e_span)).normalized()
    e_chord = e_span.cross(e_thick).normalized()
    if e_chord.z < 0:
        e_chord = -e_chord

    mid = (root + tip) * .5
    # Main ceramic-white aerodynamic airfoil body
    oriented_prism(
        part, BONE, mid, e_chord, e_thick, e_span,
        [(-span_len * .50, root_chord, thickness),
         (span_len * .24, root_chord * .72 + tip_chord * .28, thickness * .86),
         (span_len * .50, tip_chord, thickness * .48)],
        chamfer_ratio=.16, level=level)

    # Royal-blue leading-edge flap along top (+e_chord) edge
    lead_off = root_chord * .38
    oriented_prism(
        part, trim_mat, mid + e_chord * lead_off, e_chord, e_thick, e_span,
        [(-span_len * .48, root_chord * .30, thickness * 1.14),
         (span_len * .22, (root_chord * .24 + tip_chord * .20) * .72, thickness * .96),
         (span_len * .46, tip_chord * .34, thickness * .60)],
        chamfer_ratio=.12, level=min(level, 2))

    # Glowing cyan plasma seam along the airfoil centerline (LOD 0-1)
    if glow:
        oriented_prism(
            part, LAMP, mid + e_chord * (root_chord * .14), e_chord, e_thick, e_span,
            [(-span_len * .36, .048, thickness * 1.24),
             (span_len * .34, .026, thickness * .92)],
            chamfer_ratio=0.0, level=1)

    # Tactical amber caution stripe near wing root (LOD 0)
    if amber_mark:
        oriented_prism(
            part, ACCENT, root + e_span * (span_len * .30) - e_chord * (root_chord * .14),
            e_chord, e_thick, e_span,
            [(-.08, .055, thickness * 1.18), (.08, .055, thickness * 1.18)],
            chamfer_ratio=0.0, level=0)


# ---------------------------------------------------------------------------
# Vigilante Signature Modules (matching Vigilante_3d.png)
# ---------------------------------------------------------------------------

def build_vigilante_helmet(head):
    """Sleek armored superhero cowl with fierce V-brow & twin swept ear-horns."""
    # Royal-blue tactical superhero cowl wrapping brow, crown & temples
    slab(head, TEAM, (0, -.14, 3.83), (.44, .36, .16), rot=(12, 0, 0), chamfer=.06, taper=(.88, .92))
    slab(head, TEAM, (0, -.29, 3.74), (.12, .08, .12), rot=(-12, 0, 0), chamfer=.02)  # center cowl nose bridge
    # Glowing cyan forehead diamond sensor
    slab(head, LAMP, (0, -.305, 3.84), (.09, .06, .12), rot=(18, 0, 0), chamfer=.02)
    # Sleek center helmet ridge
    slab(head, BONE, (0, .06, 3.93), (.12, .38, .09), rot=(-8, 0, 0), chamfer=.02, level=1)

    for s in (-1, 1):
        # Armored circular ear comms hubs
        head.rod(DARK, (s * .23, -.02, 3.66), (s * .29, -.02, 3.66), .11, 10, .10, level=1)
        head.rod(SILVER, (s * .28, -.02, 3.66), (s * .31, -.02, 3.66), .085, 10, .078, level=1)
        head.rod(LAMP, (s * .305, -.02, 3.66), (s * .328, -.02, 3.66), .045, 8, .04, level=0)

        # Iconic tall swept Vigilante twin ear-horns (layered blue outer + white/cyan bevel)
        e_base = Vector((s * .23, -.02, 3.74))
        e_tip = Vector((s * .34, .18, 4.30))
        e1, e2, e3 = ortho_basis(e_tip - e_base, Vector((0, 1, 0)))
        e_len = (e_tip - e_base).length
        e_mid = (e_base + e_tip) * .5
        oriented_prism(head, TEAM, e_mid, e1, e2, e3,
                       [(-e_len * .5, .14, .065), (e_len * .18, .11, .052), (e_len * .5, .022, .018)],
                       chamfer_ratio=.14)
        oriented_prism(head, BONE, e_mid + Vector((-s * .018, -.018, 0)), e1, e2, e3,
                       [(-e_len * .46, .085, .055), (e_len * .24, .055, .040), (e_len * .46, .015, .014)],
                       chamfer_ratio=.10, level=1)
        head.rod(LAMP, (s * .24, -.04, 3.78), (s * .31, .08, 4.14), .018, 5, .008, level=0)


def build_vigilante_chassis_upgrades(m, hips, yaw, arm_r, arm_l):
    """Heroic superhero chest armor, high-speed shoulder pauldrons & aero leg trim."""
    # Reinforced hexagonal chest Arc Reactor & blue collar armor
    yaw.rod(TEAM, (0, -.42, 2.98), (0, -.50, 2.98), .23, 6, .20)
    yaw.rod(LAMP, (0, -.48, 2.98), (0, -.55, 2.98), .16, 6, .13)
    slab(yaw, TEAM, (0, -.37, 3.25), (.44, .18, .22), rot=(22, 0, 0), chamfer=.04)
    # Waist amber tactical caution markings (matches hero art)
    for s in (-1, 1):
        slab(hips, ACCENT, (s * .26, -.27, 2.28), (.12, .04, .045), rot=(-12, 0, s * 14), level=0)
        slab(yaw, ACCENT, (s * .38, -.28, 3.39), (.14, .06, .04), rot=(8, s * 14, 0), level=0)
        # Prominent forward shoulder-chest circular joints (Front View)
        yaw.rod(DARK, (s * .72, -.24, 3.14), (s * .78, -.37, 3.14), .14, 10, .13, level=1)
        yaw.rod(TEAM, (s * .75, -.34, 3.14), (s * .78, -.40, 3.14), .10, 8, .09, level=1)
        yaw.rod(LAMP, (s * .76, -.38, 3.14), (s * .78, -.42, 3.14), .055, 8, .05, level=0)

    # Sharp swept superhero pauldrons mounted directly on ArmR / ArmL (move cleanly with arms!)
    for arm, s in ((arm_r, -1), (arm_l, 1)):
        slab(arm, BONE, (s * 1.08, 0.0, 3.28), (.72, .70, .30), rot=(0, -s * 20, 0),
             chamfer=.08, taper=(.86, .92))
        slab(arm, TEAM, (s * 1.14, 0.0, 3.41), (.70, .72, .12), rot=(0, -s * 22, 0),
             chamfer=.05, taper=(.88, .94))
        # Outer downward shoulder armor skirt + glowing cyan maneuvering vent
        slab(arm, TEAM, (s * 1.32, 0.0, 3.14), (.16, .62, .26), rot=(0, -s * 12, 0),
             chamfer=.04, level=1)
        slab(arm, LAMP, (s * 1.39, -.06, 3.18), (.05, .24, .11), rot=(0, -s * 12, 0), level=0)
        # Tactical amber caution pip on upper pauldron
        slab(arm, ACCENT, (s * 1.04, -.32, 3.32), (.14, .04, .05), rot=(0, -s * 20, 0), level=0)

    # Sharp knee shields & ankle stabilizer discs
    for s, label in ((-1, 'R'), (1, 'L')):
        shin = m.parts['Shin' + label]
        slab(shin, TEAM, (s * .49, -.35, 1.30), (.30, .15, .36), rot=(15, 0, 0),
             chamfer=.05, taper=(.82, .88))
        slab(shin, LAMP, (s * .49, -.39, 1.12), (.16, .04, .06), rot=(-8, 0, 0), level=0)


def build_vigilante_xwings(m, yaw):
    """Tall twin shoulder air-intake pylons + dramatic fighter-jet X-Wing thruster array."""
    wings = []
    for s, label in ((-1, 'R'), (1, 'L')):
        # 1. Tall Shoulder Jet-Intake Pylons (iconic Back & Front View silhouette)
        p_base = Vector((s * .38, .58, 3.28))
        p_top = Vector((s * .50, .66, 4.14))
        e1, e2, e3 = ortho_basis(p_top - p_base, Vector((0, -1, 0)))
        h_len = (p_top - p_base).length
        mid = (p_base + p_top) * .5
        oriented_prism(yaw, BONE, mid, e1, e2, e3,
                       [(-h_len * .5, .28, .28), (h_len * .34, .24, .24), (h_len * .5, .18, .20)],
                       chamfer_ratio=.18)
        oriented_prism(yaw, TEAM, p_top - e3 * .06, e1, e2, e3,
                       [(-.08, .24, .23), (.08, .17, .19)], chamfer_ratio=.15, level=1)
        # Rear dark radiator louvers (Back View)
        oriented_prism(yaw, DARK, mid + Vector((0, .12, 0)), e1, e2, e3,
                       [(-h_len * .38, .16, .08), (h_len * .34, .14, .08)],
                       chamfer_ratio=.10, level=1)
        for j in range(4):
            f_z = -h_len * .26 + j * (h_len * .17)
            oriented_prism(yaw, STEEL, mid + e3 * f_z + Vector((0, .155, 0)), e1, e2, e3,
                           [(-.02, .13, .035), (.02, .13, .035)], chamfer_ratio=0.0, level=0)

        # Intense cyan afterburner exhaust plumes from lower main backpack thrusters (LOD 0)
        yaw.rod(LAMP, (s * .36, .74, 2.48), (s * .48, 1.00, 2.08), .135, 8, .025, level=0)

        # 2. Articulated X-Wing Thruster Assembly (clear behind pauldrons at y >= 0.56)
        pivot = (s * .54, .54, 3.16)
        wing = m.part('Wing' + label, yaw, pivot)

        # Heavy armored thruster pod hub (matches Vigilante_3d.png wing breakdown)
        slab(wing, DARK, (s * .68, .58, 3.16), (.34, .26, .34), rot=(0, -s * 14, s * 10), chamfer=.05)
        slab(wing, BONE, (s * .76, .60, 3.18), (.42, .30, .40), rot=(0, -s * 16, s * 12), chamfer=.06)
        wing.rod(TEAM, (s * .76, .58, 3.18), (s * .76, .43, 3.18), .13, 10, .11, level=1)
        wing.rod(LAMP, (s * .76, .45, 3.18), (s * .76, .41, 3.18), .075, 8, .068, level=0)

        # Upper Primary Swept Fighter-Jet Wing (broad, dramatic ~2.05m blade)
        wing_blade(
            wing,
            root_pt=(s * .78, .62, 3.24),
            tip_pt=(s * 2.42, 1.18, 4.46),
            root_chord=.46, tip_chord=.14, thickness=.085,
            side=s, trim_mat=TEAM, glow=True, amber_mark=True, level=2)

        # Lower Secondary Swept X-Wing Blade (~1.26m blade angling downward-outward)
        wing_blade(
            wing,
            root_pt=(s * .78, .62, 3.06),
            tip_pt=(s * 1.92, 1.06, 2.42),
            root_chord=.34, tip_chord=.10, thickness=.072,
            side=s, trim_mat=TEAM, glow=True, amber_mark=False, level=2)

        # Inner Ventral Stabilizer Sub-Fin (Detail Breakdown of Vigilante_3d.png)
        wing_blade(
            wing,
            root_pt=(s * .72, .62, 2.98),
            tip_pt=(s * 1.02, .78, 2.48),
            root_chord=.20, tip_chord=.07, thickness=.055,
            side=s, trim_mat=BONE, glow=False, amber_mark=False, level=1)

        wings.append((wing, s))
    return wings


def build_forearm_blaster(m, arm, side, label, pivot, rest_deg, delay):
    """Symmetrical twin-barrel over-and-under forearm plasma cannon with recoiling slide."""
    px, py, pz = pivot
    gun = m.part('Blaster' + label, arm, pivot)
    gun.rest_angle = rest_deg

    # Mounting clamp securely bolting blaster to outer forearm armor
    gun.box(DARK, (px - side * .09, py, pz), (.14, .42, .18), .02, level=1)
    gun.box(TEAM, (px - side * .07, py - .08, pz + .08), (.10, .24, .08), .02, level=1)

    # Armored white & dark receiver housing (matches Detail Breakdown top right)
    gun.box(DARK, (px, py - .02, pz), (.17, .64, .27), .04)
    slab(gun, BONE, (px + side * .02, py + .03, pz + .02), (.20, .54, .24),
         chamfer=.04, taper=(.90, .94))
    # Rear dark breach cap
    gun.box(STEEL, (px, py + .32, pz + .01), (.15, .14, .21), .03, level=1)
    # Royal-blue upper sight rail + amber tactical sensor block
    gun.box(TEAM, (px + side * .01, py - .04, pz + .145), (.15, .42, .065), .02, level=1)
    gun.box(ACCENT, (px + side * .01, py - .14, pz + .18), (.10, .14, .04), .01, level=1)
    # Glowing cyan side plasma cell + cooling slits
    gun.box(LAMP, (px + side * .12, py - .06, pz + .01), (.026, .24, .065), level=0)
    gun.box(DARK, (px + side * .105, py + .14, pz + .01), (.025, .14, .11), level=0)
    # Underside curved energy conduit hose (LOD 1)
    for a, b in [((px, py + .24, pz - .10), (px, py + .06, pz - .19)),
                 ((px, py + .06, pz - .19), (px, py - .16, pz - .12))]:
        gun.rod(INK, a, b, .030, 6, level=1)

    # Recoiling Twin Over-and-Under Plasma Barrels (slides straight back along local +Y)
    slide = m.part('CannonSlide' + label, gun, pivot)
    slide.box(TEAM, (px, py - .35, pz), (.14, .11, .21), .02, level=1)
    for dz in (.068, -.068):
        z_b = pz + dz
        # Inner dark barrel & glowing cyan plasma accelerator core
        slide.rod(DARK, (px, py - .28, z_b), (px, py - .90, z_b), .046, 8, .042)
        slide.rod(LAMP, (px, py - .37, z_b), (px, py - .74, z_b), .054, 8, .052, level=1)
        # Reinforced heavy muzzle shroud & glowing bore tip
        slide.rod(STEEL, (px, py - .72, z_b), (px, py - .92, z_b), .058, 8, .050)
        slide.rod(DARK, (px, py - .86, z_b), (px, py - .93, z_b), .062, 8, .056, level=1)
        slide.rod(LAMP, (px, py - .92, z_b), (px, py - .96, z_b), .036, 6, .028, level=0)

    m.part('GroundMuzzle' + label, slide, (px, py - 1.00, pz))

    # Staggered twin-cannon recoil for both ground & anti-air firing clips
    if delay > 0:
        keys = [(0, 0), (delay, 0), (delay + .12, .18), (delay + .28, .12), (delay + .56, .02), (1, 0)]
    else:
        keys = [(0, 0), (.12, .18), (.28, .12), (.58, .02), (1, 0)]
    slide.motion('fire_ground', 'y', keys)
    slide.motion('fire_air', 'y', keys)
    return gun, slide


# ---------------------------------------------------------------------------
# Main Vigilante Model Assembly & Animations
# ---------------------------------------------------------------------------

def build_vigilante(lod):
    m = Model('Vigilante', 24, lod)
    rig = build_heroic_chassis(m)
    hips, yaw, head, arm_r, arm_l = (
        rig['hips'], rig['yaw'], rig['head'], rig['arm_r'], rig['arm_l']
    )

    build_vigilante_helmet(head)
    build_vigilante_chassis_upgrades(m, hips, yaw, arm_r, arm_l)
    wings = build_vigilante_xwings(m, yaw)

    # Dual Forearm Plasma Cannons (exact alignment to titan_core.py forearm angles)
    build_forearm_blaster(m, arm_r, -1, 'R', (-1.21, -.20, 2.38), rest_deg=42, delay=0.0)
    build_forearm_blaster(m, arm_l, 1, 'L', (1.21, -.09, 2.28), rest_deg=68, delay=.26)

    # --- Vigilante Dual-Gunner & Aerial Striker Animations (1 axis per part per clip) ---
    # Ground barrage: BOTH cannons snap dead-horizontal with rapid twin-burst torso weave
    arm_r.motion('fire_ground', 'rx', [(0, 0), (.14, -42), (.62, -42), (.86, -12), (1, 0)])
    arm_l.motion('fire_ground', 'rx', [(0, 0), (.18, -68), (.68, -68), (.88, -18), (1, 0)])
    yaw.motion('fire_ground', 'rz', [(0, 0), (.14, -10), (.40, 10), (.76, 4), (1, 0)])

    # Anti-air barrage: BOTH cannons pitch +32 deg skyward
    arm_r.motion('fire_air', 'rx', [(0, 0), (.16, -74), (.66, -74), (.88, -20), (1, 0)])
    arm_l.motion('fire_air', 'rx', [(0, 0), (.20, -100), (.70, -100), (.90, -24), (1, 0)])
    yaw.motion('fire_air', 'rz', [(0, 0), (.16, -8), (.44, 8), (1, 0)])

    # X-Wings aerodynamic hover, combat flare & compact deploy fold
    for wing, s in wings:
        waves(wing, 'idle_loop', 'rz', -s * 3.2)
        waves(wing, 'move_loop', 'rz', -s * 6.5)
        wing.motion('fire_ground', 'rz', [(0, 0), (.16, s * 14), (.66, s * 10), (1, 0)])
        wing.motion('fire_air', 'rz', [(0, 0), (.18, s * 18), (.68, s * 14), (1, 0)])
        fold_anim(wing, 'rz', -s * 42)

    return m


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument('--no-render', action='store_true')
    args = parser.parse_args(argv)

    end_frame = reset_clips()
    run_build(
        slug='vigilante',
        blend_name='BattleSpace_Vigilante.blend',
        build_fn=build_vigilante,
        theme=THEME,
        accent_cfg=ACCENT_CFG,
        frame_end=end_frame,
        light_scale=2.2,
        ref_image=REF_IMAGE,
        do_render=not args.no_render,
    )