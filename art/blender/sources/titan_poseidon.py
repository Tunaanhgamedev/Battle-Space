"""Standalone Titan Poseidon script (Majestic Sea-God Juggernaut build).
Strictly aligned to Poseidon_3d.png; uses shared heroic chassis from titan_core.py.
Local -Y is forward, +Z is up. Blender 5, metres.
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
    'bone': (.82, .88, .93),
    'team': (.02, .25, .86),
    'lamp': (.04, .95, 1.0),
}
# 4th material slot: radiant translucent aqua-plasma crystal for Trident blades & hydro plumes
ACCENT_CFG = {
    'name': 'BS_Trident',
    'color': (.16, .95, 1.0),
    'metal': .08,
    'rough': .10,
    'alpha': .62,
    'emission': 3.2,
}
REF_IMAGE = 'Poseidon_3d.png'


# ---------------------------------------------------------------------------
# Precision orthonormal geometry helpers (guaranteed outward normals & convex solids)
# ---------------------------------------------------------------------------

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


def shark_fin(part, base_pt, tip_pt, root_chord, tip_chord, thickness,
              chord_hint, main_mat=BONE, edge_mat=TEAM, glow=False, level=2):
    """Swept hydrodynamic shark-fin blade with contrasting leading/trailing armor bevel."""
    if part.lod > level:
        return
    base = Vector(base_pt)
    tip = Vector(tip_pt)
    span_vec = tip - base
    span_len = span_vec.length
    e_span = span_vec.normalized()

    e_chord = (chord_hint - e_span * chord_hint.dot(e_span)).normalized()
    e_thick = e_span.cross(e_chord).normalized()

    mid = (base + tip) * .5
    oriented_prism(
        part, main_mat, mid, e_chord, e_thick, e_span,
        [(-span_len * .50, root_chord, thickness),
         (span_len * .16, root_chord * .62 + tip_chord * .38, thickness * .78),
         (span_len * .50, tip_chord, thickness * .34)],
        chamfer_ratio=.14, level=level)

    # Contrasting hydrodynamic trim rib along the leading edge
    oriented_prism(
        part, edge_mat, mid + e_chord * (root_chord * .26), e_chord, e_thick, e_span,
        [(-span_len * .46, root_chord * .34, thickness * 1.15),
         (span_len * .20, (root_chord * .24 + tip_chord * .24) * .72, thickness * .90),
         (span_len * .46, tip_chord * .42, thickness * .44)],
        chamfer_ratio=.12, level=min(level, 2))

    if glow:
        oriented_prism(
            part, LAMP, mid + e_chord * (root_chord * .05), e_chord, e_thick, e_span,
            [(-span_len * .34, .036, thickness * 1.24),
             (span_len * .34, .018, thickness * .86)],
            chamfer_ratio=0.0, level=0)


# ---------------------------------------------------------------------------
# Poseidon Sea-King Signature Modules (matching Poseidon_3d.png)
# ---------------------------------------------------------------------------

def build_poseidon_helmet(head):
    """Regal Sea-King helmet: tall shark dorsal crest, 3-prong trident crown & ear hydro-fins."""
    # Radiant cyan forehead crystal diamond
    slab(head, LAMP, (0, -.305, 3.83), (.085, .065, .14), rot=(18, 0, 0), chamfer=.02)

    # Tall swept central shark dorsal crest rising majestically from helmet crown
    shark_fin(
        head,
        base_pt=(0.0, .02, 3.86),
        tip_pt=(0.0, .28, 4.46),
        root_chord=.46, tip_chord=.06, thickness=.072,
        chord_hint=Vector((0, -1, 0)),
        main_mat=TEAM, edge_mat=BONE, glow=True, level=2)

    # Twin forward trident-crown horns + swept hydrodynamic cheek/ear fins
    for s in (-1, 1):
        # Forward crown spikes flanking forehead crystal (3-prong royal silhouette)
        head.rod(BONE, (s * .13, -.20, 3.82), (s * .28, -.14, 4.30), .062, 6, .012)
        head.rod(TEAM, (s * .13, -.18, 3.82), (s * .23, -.12, 4.14), .042, 6, .010, level=1)

        # Glowing circular hydro-acoustic ear hubs
        head.rod(DARK, (s * .23, -.02, 3.66), (s * .29, -.02, 3.66), .115, 10, .105, level=1)
        head.rod(TEAM, (s * .28, -.02, 3.66), (s * .315, -.02, 3.66), .092, 10, .084, level=1)
        head.rod(LAMP, (s * .31, -.02, 3.66), (s * .338, -.02, 3.66), .058, 8, .052, level=0)

        # Swept twin ear hydro-fins
        shark_fin(
            head,
            base_pt=(s * .24, .02, 3.74),
            tip_pt=(s * .48, .28, 4.24),
            root_chord=.22, tip_chord=.04, thickness=.048,
            chord_hint=Vector((0, -1, 0)),
            main_mat=BONE, edge_mat=TEAM, glow=False, level=1)


def build_poseidon_torso_and_pauldrons(m, yaw, arm_r, arm_l):
    """Anchor emblem chest, broad shark-fin pauldrons & live spinning shoulder hydro-turbines."""
    # Majestic reinforced hexagonal hydro-core & regal blue collar
    yaw.rod(TEAM, (0, -.42, 2.98), (0, -.51, 2.98), .24, 6, .21)
    yaw.rod(LAMP, (0, -.49, 2.98), (0, -.56, 2.98), .165, 6, .14)
    slab(yaw, TEAM, (0, -.37, 3.26), (.48, .18, .22), rot=(22, 0, 0), chamfer=.04)

    # Sculpted Nautical Anchor Emblem on Left Pectoral Armor (+X, matching Poseidon.png)
    ax, ay, az = .38, -.46, 3.10
    slab(yaw, TEAM, (ax, ay, az), (.042, .035, .20), rot=(12, 12, -16), level=1)       # anchor shank
    slab(yaw, TEAM, (ax, ay - .005, az + .055), (.13, .035, .032), rot=(12, 12, -16), level=1)  # crossbar
    slab(yaw, TEAM, (ax, ay + .005, az - .085), (.16, .035, .036), rot=(12, 12, -16), level=1)  # fluke base
    for ds in (-1, 1):
        slab(yaw, TEAM, (ax + ds * .072, ay + .002, az - .055), (.034, .035, .072),
             rot=(12, 12 + ds * 24, -16), level=0)  # upturned anchor flukes

    # Broad Imposing Shark-Fin Pauldrons + Spinning Front Hydro-Turbines (parented to ArmR/ArmL)
    rotors = []
    for arm, s, label in ((arm_r, -1, 'R'), (arm_l, 1, 'L')):
        # Massive tiered shoulder armor shell
        slab(arm, TEAM, (s * 1.08, 0.0, 3.26), (.78, .78, .34), rot=(0, -s * 20, 0),
             chamfer=.09, taper=(.88, .92))
        slab(arm, BONE, (s * 1.12, 0.0, 3.36), (.72, .72, .24), rot=(0, -s * 22, 0),
             chamfer=.08, taper=(.84, .90))
        # Outer royal-blue angled shoulder flare skirt
        slab(arm, TEAM, (s * 1.38, 0.0, 3.16), (.22, .68, .24), rot=(0, -s * 26, 0),
             chamfer=.05)
        slab(arm, LAMP, (s * 1.44, -.04, 3.22), (.05, .26, .06), rot=(0, -s * 26, 0), level=0)

        # Iconic Swept Shark Dorsal Fin atop each Shoulder Pauldron!
        shark_fin(
            arm,
            base_pt=(s * 1.16, .02, 3.44),
            tip_pt=(s * 1.48, .12, 3.96),
            root_chord=.46, tip_chord=.06, thickness=.075,
            chord_hint=Vector((-s * .25, -1, 0)),
            main_mat=BONE, edge_mat=TEAM, glow=True, level=2)

        # Front & Rear Circular Hydro-Turbine Intake Housings built into Pauldron
        for y_dir in (-1, 1):
            ty = y_dir * .38
            arm.rod(DARK, (s * .96, y_dir * .24, 3.18), (s * .96, ty, 3.18), .19, 12, .17)
            arm.rod(TEAM, (s * .96, ty - y_dir * .04, 3.18), (s * .96, ty + y_dir * .03, 3.18),
                    .17, 12, .155, level=1)
            arm.rod(LAMP, (s * .96, ty + y_dir * .01, 3.18), (s * .96, ty + y_dir * .045, 3.18),
                    .125, 10, .115, level=0)

        # Live Spinning Hydro-Turbine Rotor inside Front Shoulder Intake!
        r_pos = (s * .96, -.415, 3.18)
        rotor = m.part('TurbineRotor' + label, arm, r_pos)
        rotor.rod(DARK, (r_pos[0], r_pos[1] + .02, r_pos[2]), (r_pos[0], r_pos[1] - .015, r_pos[2]),
                  .055, 8, .042)
        for k in range(6):
            ang = k * pi / 3
            rotor.rod(STEEL, r_pos,
                      (r_pos[0] + .11 * cos(ang), r_pos[1] - .005, r_pos[2] + .11 * sin(ang)),
                      .018, 4, .012, level=0)
        rotor.rod(LAMP, (r_pos[0], r_pos[1] - .01, r_pos[2]), (r_pos[0], r_pos[1] - .032, r_pos[2]),
                  .042, 8, .030, level=1)
        rotors.append((rotor, s))

    # Sleek Hydrodynamic Shark Fins on Outer Shins & Rear Calves (Front / Side / Back Views)
    for s, label in ((-1, 'R'), (1, 'L')):
        shin = m.parts['Shin' + label]
        # Prominent royal-blue marine knee prow
        slab(shin, TEAM, (s * .49, -.36, 1.30), (.31, .16, .38), rot=(15, 0, 0),
             chamfer=.05, taper=(.82, .88))
        # Outer sweeping leg hydro-fin
        shark_fin(
            shin,
            base_pt=(s * .68, -.02, .90),
            tip_pt=(s * 1.12, .18, .54),
            root_chord=.36, tip_chord=.05, thickness=.065,
            chord_hint=Vector((0, -1, .35)),
            main_mat=BONE, edge_mat=TEAM, glow=False, level=2)
        # Rear vertical calf stabilizer fin (Side & Back Views)
        shark_fin(
            shin,
            base_pt=(s * .52, .22, .88),
            tip_pt=(s * .52, .56, .52),
            root_chord=.34, tip_chord=.05, thickness=.065,
            chord_hint=Vector((0, .2, 1)),
            main_mat=BONE, edge_mat=TEAM, glow=False, level=1)

    return rotors


def build_poseidon_backpack(m, yaw):
    """Abyssal Hydro-Jet Backpack with twin tall dorsal fins, radiator pylons & plasma jets."""
    fins = []
    for s, label in ((-1, 'R'), (1, 'L')):
        # Armored vertical radiator intake pylons on back (matches Back View)
        p_base = Vector((s * .38, .58, 3.24))
        p_top = Vector((s * .46, .66, 3.84))
        e1, e2, e3 = ortho_basis(p_top - p_base, Vector((0, -1, 0)))
        h_len = (p_top - p_base).length
        mid = (p_base + p_top) * .5
        oriented_prism(yaw, BONE, mid, e1, e2, e3,
                       [(-h_len * .5, .26, .26), (h_len * .35, .23, .23), (h_len * .5, .18, .18)],
                       chamfer_ratio=.18)
        oriented_prism(yaw, DARK, mid + Vector((0, .11, 0)), e1, e2, e3,
                       [(-h_len * .36, .15, .08), (h_len * .34, .14, .08)],
                       chamfer_ratio=.10, level=1)
        for j in range(4):
            fz = -h_len * .24 + j * (h_len * .16)
            oriented_prism(yaw, STEEL, mid + e3 * fz + Vector((0, .145, 0)), e1, e2, e3,
                           [(-.02, .12, .035), (.02, .12, .035)], chamfer_ratio=0.0, level=0)

        # Powerful dual hydro-jet thruster nozzles & glowing plasma jet plumes
        yaw.rod(DARK, (s * .30, .54, 2.74), (s * .42, .80, 2.40), .165, 10, .205)
        yaw.rod(TEAM, (s * .38, .72, 2.50), (s * .43, .82, 2.38), .215, 10, .195, level=1)
        yaw.rod(LAMP, (s * .40, .77, 2.44), (s * .44, .85, 2.34), .14, 8, .11, level=1)
        yaw.rod(ACCENT, (s * .43, .83, 2.36), (s * .56, 1.12, 1.92), .125, 8, .022, level=0)

        # Articulated Monumental Dorsal Sea-Fins rising high above shoulders!
        pivot = (s * .48, .66, 3.68)
        fin = m.part('Fin' + label, yaw, pivot)
        # Tall primary shark-like abyssal fin
        shark_fin(
            fin,
            base_pt=(s * .48, .66, 3.64),
            tip_pt=(s * .96, .96, 4.64),
            root_chord=.54, tip_chord=.07, thickness=.088,
            chord_hint=Vector((-s * .20, -1, 0)),
            main_mat=BONE, edge_mat=TEAM, glow=True, level=2)
        # Secondary lower hydro-stabilizer blade sweeping back-outward
        shark_fin(
            fin,
            base_pt=(s * .52, .68, 3.36),
            tip_pt=(s * 1.18, 1.06, 3.56),
            root_chord=.34, tip_chord=.06, thickness=.068,
            chord_hint=Vector((0, -.35, 1)),
            main_mat=TEAM, edge_mat=BONE, glow=True, level=1)
        fins.append((fin, s))
    return fins


def build_trident_blade(part, base_pt, length, half_w, thick, barb_scale=1.0, level=2):
    """Razor-sharp barbed energy trident prong (built from strictly convex glowing plates)."""
    if part.lod > level:
        return
    bx, by, bz = base_pt
    # Main tapered translucent aqua crystal spearhead pointing along -Y
    poly_slab(
        part, ACCENT,
        [(0.0, 0.0), (half_w, -.24 * length), (0.0, -length), (-half_w, -.24 * length)],
        thick, (bx, by, bz), rot=(0, 0, 0), level=level)
    # Bright inner solid cyan plasma core spine
    poly_slab(
        part, LAMP,
        [(0.0, -.04 * length), (half_w * .46, -.26 * length),
         (0.0, -.86 * length), (-half_w * .46, -.26 * length)],
        thick * 1.38, (bx, by, bz), rot=(0, 0, 0), level=min(level, 1))
    # Rearward-swept side hydro-barbs for unmistakable mythological Trident profile
    if barb_scale > 0:
        bw = half_w * 1.48 * barb_scale
        for sx in (-1, 1):
            poly_slab(
                part, ACCENT,
                [(sx * half_w * .35, -.18 * length),
                 (sx * bw, -.06 * length),
                 (sx * half_w * .85, -.34 * length)],
                thick * .92, (bx, by, bz), rot=(0, 0, 0), level=min(level, 1))


def build_trident_cannon(m, arm_r):
    """Monumental 2.85m Hydro-Plasma Trident Cannon in Right Arm (-X), zero clipping."""
    # Right fist is at (-1.02, -.46, 2.15). Cannon spine sits slightly below & outside at (-1.12, -.46, 2.02)
    # so the rear shaft clears the forearm & bicep cleanly in every animation frame!
    pivot = (-1.12, -.46, 2.02)
    gx, gy, gz = pivot
    trident = m.part('Trident', arm_r, pivot)
    trident.rest_angle = 32  # Heroic angled downward-forward stance (tip stays >= 0.85m off ground!)

    # Sculpted Pistol Grip & Handguard Bridge rising cleanly into Right Fist (-1.02, -.46, 2.15)
    trident.box(DARK, (gx + .07, gy, gz + .11), (.14, .18, .22), .02)
    trident.box(TEAM, (gx + .04, gy - .02, gz + .19), (.18, .28, .06), .02, level=1)

    # 1. Rear Counterweight Shaft & Armored Hydro-Conduit (+Y behind grip)
    trident.rod(DARK, (gx, gy + .06, gz), (gx, gy + .74, gz), .082, 10, .068)
    trident.rod(STEEL, (gx, gy + .32, gz), (gx, gy + .66, gz), .094, 10, .086, level=1)
    trident.rod(TEAM, (gx, gy + .66, gz), (gx, gy + .78, gz), .105, 10, .092)
    trident.rod(LAMP, (gx, gy + .77, gz), (gx, gy + .82, gz), .074, 8, .060, level=1)

    # 2. Heavy Sculpted Cannon Receiver Housing (Detail Breakdown top right of Poseidon_3d.png)
    trident.box(DARK, (gx, gy - .26, gz), (.23, .76, .28), .045)
    slab(trident, BONE, (gx, gy - .28, gz + .03), (.27, .66, .24), chamfer=.05, taper=(.90, .94))
    # Upper ribbed accelerator cooling spine (LOD 0-1)
    trident.box(TEAM, (gx, gy - .26, gz + .15), (.18, .54, .07), .02, level=1)
    for k in range(5):
        trident.box(STEEL, (gx, gy - .08 - k * .11, gz + .19), (.14, .055, .045), level=0)
    # Glowing cyan plasma core chambers along both sides of receiver
    for sx in (-1, 1):
        trident.box(LAMP, (gx + sx * .142, gy - .36, gz), (.030, .34, .078), level=0)
    # Underside curved hydro-pressure hose
    for a, b in [((gx, gy + .04, gz - .11), (gx, gy - .20, gz - .23)),
                 ((gx, gy - .20, gz - .23), (gx, gy - .54, gz - .14))]:
        trident.rod(INK, a, b, .036, 6, level=1)

    # 3. Recoiling Trident Crossguard Emitter & 3 Barbed Aqua-Plasma Blades
    slide = m.part('TridentSlide', trident, pivot)
    # Heavy circular muzzle collar & plasma focus ring
    slide.rod(DARK, (gx, gy - .62, gz), (gx, gy - .96, gz), .125, 10, .105)
    slide.rod(TEAM, (gx, gy - .74, gz), (gx, gy - .92, gz), .142, 10, .132, level=1)
    slide.rod(LAMP, (gx, gy - .82, gz), (gx, gy - .87, gz), .150, 10, .150, level=0)

    # Curved 3-Prong Mechanical Fork Crossguard (splits cleanly into 3 trident emitters)
    for sx in (-1, 1):
        p0 = (gx, gy - .84, gz)
        p1 = (gx + sx * .28, gy - .98, gz)
        p2 = (gx + sx * .34, gy - 1.24, gz)
        slide.rod(DARK, p0, p1, .068, 8, .058)
        slide.rod(BONE, p1, p2, .064, 8, .052)
        slide.rod(TEAM, (gx + sx * .34, gy - 1.18, gz), (gx + sx * .34, gy - 1.28, gz), .072, 8, .064, level=1)
        # Side plasma blade emitter nozzle
        slide.rod(LAMP, (gx + sx * .34, gy - 1.26, gz), (gx + sx * .34, gy - 1.33, gz), .050, 8, .038)
        # Side Barbed Energy Trident Blade (0.72m sharp glowing prong)
        build_trident_blade(slide, (gx + sx * .34, gy - 1.28, gz),
                            length=.72, half_w=.12, thick=.042, barb_scale=.85, level=2)

    # Central Heavy Emitter Nozzle & Colossal Central Trident Spearhead (1.06m!)
    slide.rod(BONE, (gx, gy - .94, gz), (gx, gy - 1.16, gz), .102, 10, .086)
    slide.rod(LAMP, (gx, gy - 1.14, gz), (gx, gy - 1.24, gz), .078, 8, .056)
    build_trident_blade(slide, (gx, gy - 1.18, gz),
                        length=1.06, half_w=.165, thick=.052, barb_scale=1.05, level=2)

    # Crackling aquatic plasma energy arcs connecting the 3 trident prongs (LOD 0)
    for sx in (-1, 1):
        slide.rod(LAMP, (gx + sx * .34, gy - 1.48, gz), (gx + sx * .16, gy - 1.62, gz + .06),
                  .016, 4, .012, level=0)
        slide.rod(LAMP, (gx + sx * .16, gy - 1.62, gz + .06), (gx, gy - 1.74, gz),
                  .015, 4, .010, level=0)

    m.part('GroundMuzzleR', slide, (gx, gy - 2.28, gz))
    recoil(slide, .22, axis='y', kind='ground')
    slide.motion('fire_air', 'y', [(0, 0), (.12, .22), (.28, .15), (.64, .03), (1, 0)])

    # Sleek Auxiliary Hydro-Torpedo Barrel on outer upper Right Forearm (matches Poseidon.png)
    slab(arm_r, TEAM, (-1.16, -.18, 2.45), (.13, .36, .16), rot=(-48, 6, 0), chamfer=.025, level=1)
    arm_r.rod(STEEL, (-1.18, -.06, 2.58), (-1.20, -.36, 2.28), .054, 8, .048, level=1)
    arm_r.rod(LAMP, (-1.20, -.35, 2.29), (-1.21, -.40, 2.24), .042, 6, .034, level=0)

    return trident


def build_triple_hydro_cannon_l(m, arm_l):
    """Triple-Barrel Triangular Hydro-Plasma Cannon on Left Arm (+X, Detail Breakdown middle right)."""
    pivot = (1.21, -.09, 2.28)
    px, py, pz = pivot
    gun = m.part('BlasterL', arm_l, pivot)
    gun.rest_angle = 68  # Aligns local -Y dead-parallel to titan_core left forearm!

    # Mounting clamp securely bolting housing to outer left forearm
    gun.box(DARK, (px - .09, py, pz), (.14, .44, .20), .02, level=1)
    # Armored white & dark triple-barrel receiver housing
    gun.box(DARK, (px, py + .02, pz), (.21, .64, .29), .045)
    slab(gun, BONE, (px + .02, py + .06, pz + .02), (.23, .54, .26), chamfer=.045, taper=(.90, .94))
    gun.box(TEAM, (px + .01, py + .02, pz + .16), (.16, .42, .07), .02, level=1)
    gun.box(LAMP, (px + .13, py - .02, pz + .02), (.026, .24, .065), level=0)
    # Underside curved hydro-power cable (LOD 1)
    for a, b in [((px, py + .24, pz - .11), (px, py + .04, pz - .20)),
                 ((px, py + .04, pz - .20), (px, py - .18, pz - .13))]:
        gun.rod(INK, a, b, .032, 6, level=1)

    # Recoiling Triple-Barrel Triangular Cluster (3 parallel glowing cyan plasma barrels)
    slide = m.part('HydroSlideL', gun, pivot)
    slide.box(TEAM, (px, py - .32, pz), (.22, .12, .24), .03, level=1)
    barrel_offsets = [(.068, -.058), (-.068, -.058), (0.0, .068)]
    for dx, dz in barrel_offsets:
        bx, bz = px + dx, pz + dz
        slide.rod(DARK, (bx, py - .26, bz), (bx, py - .86, bz), .046, 8, .042)
        slide.rod(ACCENT, (bx, py - .34, bz), (bx, py - .74, bz), .055, 8, .053, level=1)
        slide.rod(STEEL, (bx, py - .72, bz), (bx, py - .88, bz), .058, 8, .050)
        slide.rod(LAMP, (bx, py - .87, bz), (bx, py - .92, bz), .038, 6, .030, level=0)

    m.part('GroundMuzzleL', slide, (px, py - .96, pz))

    # Staggered triple-barrel recoil synced with Trident Cannon
    keys = [(0, 0), (.24, 0), (.36, .18), (.52, .12), (.78, .02), (1, 0)]
    slide.motion('fire_ground', 'y', keys)
    slide.motion('fire_air', 'y', keys)
    return gun


# ---------------------------------------------------------------------------
# Main Poseidon Model Assembly & Regal Combat Animations
# ---------------------------------------------------------------------------

def build_poseidon(lod):
    m = Model('Poseidon', 23, lod)
    rig = build_heroic_chassis(m)
    yaw, head, arm_r, arm_l = rig['yaw'], rig['head'], rig['arm_r'], rig['arm_l']

    build_poseidon_helmet(head)
    rotors = build_poseidon_torso_and_pauldrons(m, yaw, arm_r, arm_l)
    fins = build_poseidon_backpack(m, yaw)
    trident = build_trident_cannon(m, arm_r)
    build_triple_hydro_cannon_l(m, arm_l)

    # --- Poseidon Regal & Overwhelming Combat Animations (1 axis per part per clip) ---
    # Ground tidal barrage: raise Trident horizontal (-32 deg) & snap Triple-Cannon horizontal (-68 deg)
    arm_r.motion('fire_ground', 'rx', [(0, 0), (.16, -32), (.56, -32), (.84, -10), (1, 0)])
    arm_l.motion('fire_ground', 'rx', [(0, 0), (.20, -68), (.66, -68), (.88, -18), (1, 0)])
    yaw.motion('fire_ground', 'rz', [(0, 0), (.16, -12), (.46, 10), (.80, 3), (1, 0)])

    # Anti-air abyssal volley: both weapons surge skyward
    arm_r.motion('fire_air', 'rx', [(0, 0), (.16, -64), (.62, -64), (.86, -16), (1, 0)])
    arm_l.motion('fire_air', 'rx', [(0, 0), (.20, -98), (.68, -98), (.88, -22), (1, 0)])
    yaw.motion('fire_air', 'rz', [(0, 0), (.16, -8), (.46, 8), (1, 0)])

    # Lift trident slightly upward during crouch deploy/fold for generous floor clearance
    fold_anim(trident, 'rx', -22)

    # Monumental dorsal sea-fins sway, flare aggressively on fire, and fold compactly
    for fin, s in fins:
        waves(fin, 'idle_loop', 'rz', -s * 2.8)
        waves(fin, 'move_loop', 'rz', -s * 5.5)
        fin.motion('fire_ground', 'rz', [(0, 0), (.16, s * 14), (.64, s * 10), (1, 0)])
        fin.motion('fire_air', 'rz', [(0, 0), (.18, s * 18), (.68, s * 14), (1, 0)])
        fold_anim(fin, 'rz', -s * 44)

    # Continuous spinning front shoulder hydro-turbines!
    for rotor, s in rotors:
        for clip, turns, steps in (('idle_loop', 1, 24), ('move_loop', 3, 24),
                                   ('fire_ground', 2, 16), ('fire_air', 2, 16)):
            rotor.motion(clip, 'ry', [(k / steps, 360 * turns * s * k / steps) for k in range(steps + 1)])

    return m


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument('--no-render', action='store_true')
    args = parser.parse_args(argv)

    end_frame = reset_clips()
    run_build(
        slug='poseidon',
        blend_name='BattleSpace_Poseidon.blend',
        build_fn=build_poseidon,
        theme=THEME,
        accent_cfg=ACCENT_CFG,
        frame_end=end_frame,
        light_scale=2.2,
        ref_image=REF_IMAGE,
        do_render=not args.no_render,
    )