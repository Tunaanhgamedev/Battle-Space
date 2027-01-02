"""Standalone Legendary Titan: 24. Quetzalcoatl — Feathered Serpent Titan (Ground Form).
Strictly aligned to '24. QUETZALCOATL (FEATHERED SERPENT TITAN)' hero & 3-view turnaround sheet.
Also exports reusable modular builders for 'titan_quetzalcoatl_flight.py' & 'hq_quetzalcoatl.py':
  - build_quetzal_serpent_head()  : Fierce mechanical predator Feathered Serpent head with
                                    articulated roaring lower jaw ('SerpentJaw'), 8 sharp fangs,
                                    blazing cyan eyes, golden Aztec brow crest & 13-feather
                                    radial plumed crown (white/blue/translucent cyan tips)!
  - build_macuahuitl_sword()      : Iconic Aztec serrated plasma Macuahuitl greatsword with
                                    broad steel core, 14 razor translucent cyan obsidian-plasma
                                    sawteeth (7 per edge), crackling cyan lightning spine & tip!
  - build_colossal_feathered_wing(): Massive articulated 9-feather mechanical wing (gold-trimmed
                                    white spar, cobalt inner coverts, ceramic white mid-feathers
                                    & blazing translucent cyan plasma feather blades!).
  - build_serpent_rattle_tail()   : Articulated 5-segment armored serpent tail with glowing cyan
                                    dorsal plates & cyan rattlesnake tip swaying in S-waves!
  - Dedicated Ground Skill Clips:
      * 'skill_1' (quetzal_macuahuitl_rend): Blistering 120° alternating serrated Macuahuitl rend!
      * 'skill_2' (quetzal_feathered_gale) : Spreads colossal wings wide -> VIOLENT forward flap
        launching the 30-feather cyclone wave!
      * 'fold' / 'deploy'                  : Deep crouch transform with wings folding tightly back.
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.82m feather crown, ~5.40m wingspan).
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

# Feathered Serpent Aztec palette: alabaster white, temple cobalt blue, Aztec gold & cyan plasma
QUETZAL_THEME = {
    'ink': (.010, .015, .026),
    'dark': (.046, .062, .094),
    'steel': (.20, .26, .35),
    'silver': (.85, .70, .34),   # Rich Aztec solar gold for step-fret trim, wing spars & claws
    'bone': (.90, .92, .96),
    'team': (.09, .34, .82),     # Temple cobalt-royal blue feather coverts & loincloth
    'lamp': (.18, .96, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for Macuahuitl Teeth, Wing Tips & Tail!
QUETZAL_PLASMA = {
    'name': 'BS_QuetzalPlasma',
    'color': (.20, .95, 1.0),
    'metal': .05,
    'rough': .06,
    'alpha': .54,
    'emission': 3.8,
}
REF_IMAGE = 'Gemini_Generated_Image_fc7872c1d0779294 (4).png'

# Dedicated Ground Skill Clips matching quetzal_macuahuitl_rend & quetzal_feathered_gale
EXTRA_CLIPS = {
    'skill_1': (236, 44),   # Macuahuitl Rend: fierce 120° dual serrated blade cleave combo!
    'skill_2': (288, 48),   # Feathered Gale: massive wing spread -> hurricane forward flap!
}


# ---------------------------------------------------------------------------
# Reusable Serpent Head, Serrated Macuahuitl, Colossal Wings & Rattle Tail
# ---------------------------------------------------------------------------

def wave_motion(part, clip, amp_deg, phase_deg=0.0, cycles=1, axis='rz', bias=0.0):
    """Apply seamless periodic traveling wave to tail segments or wing hover."""
    n = 16
    part.motion(clip, axis, [
        (k / n, bias + amp_deg * sin(2.0 * pi * cycles * (k / n) + radians(phase_deg)))
        for k in range(n + 1)
    ])


def build_macuahuitl_sword(part, p_grip, e_bl, edge_hint=(0.0, -1.0, 0.0),
                           blade_len=1.58, sc=1.0, with_hand=True):
    """Build Quetzalcoatl's Iconic Serrated Plasma Aztec MACUAHUITL Sword (Shared w/ Flight & HQ!).
    Features:
      - Broad dark-steel & white paddle core with golden framing rails & cyan lightning center
      - 14 Razor Translucent Cyan Serrated Obsidian-Plasma Teeth (7 protruding along EACH edge!)
      - Sharp translucent cyan diamond-crystal spearhead tip!
    Returns p_tip world Vector.
    """
    e3 = e_bl.normalized()  # Grip -> blade tip
    raw_ed = Vector(edge_hint)
    e_edge = (raw_ed - raw_ed.dot(e3) * e3).normalized()  # Blade width axis (±e_edge)
    e_flat = e_edge.cross(e3).normalized()                # Strictly right-handed: e_flat × e_edge == +e3!

    def _pt(s_v, b_v=0.0, f_v=0.0):
        return p_grip + e3 * (s_v * sc) + e_edge * (b_v * sc) + e_flat * (f_v * sc)

    # 1. Sculpted Heavy 5-Finger Reptilian-Mecha Fist locked solidly around the hilt
    if with_hand:
        oriented_prism(part, DARK, _pt(0.0, 0.0, .016), e_flat, e_edge, e3,
                       [(-.082 * sc, .134 * sc, .148 * sc), (.082 * sc, .134 * sc, .148 * sc)],
                       chamfer_ratio=.22)
        oriented_prism(part, BONE, _pt(0.0, 0.0, .056), e_flat, e_edge, e3,
                       [(-.072 * sc, .056 * sc, .132 * sc), (.072 * sc, .056 * sc, .132 * sc)],
                       chamfer_ratio=.20)
        for k in range(4):
            sf = -.054 + k * .036
            oriented_prism(part, DARK, _pt(sf, 0.0, -.054), e_flat, e_edge, e3,
                           [(-.015 * sc, .046 * sc, .136 * sc), (.015 * sc, .046 * sc, .136 * sc)],
                           chamfer_ratio=.18)
        oriented_prism(part, BONE, _pt(.062, .058, -.016), e_flat, e_edge, e3,
                       [(-.044 * sc, .050 * sc, .046 * sc), (.044 * sc, .042 * sc, .038 * sc)],
                       chamfer_ratio=.18)

    # 2. Ribbed Aztec Bronze-Steel Grip, Pommel & Stepped Gold Crossguard
    part.rod(DARK,   tuple(_pt(-.34)), tuple(_pt(.15)), .038 * sc, 8, .040 * sc)
    part.rod(SILVER, tuple(_pt(-.38)), tuple(_pt(-.30)), .064 * sc, 10, .052 * sc)
    orb(part, LAMP,  tuple(_pt(-.39)), .028 * sc, 6, level=0)
    oriented_prism(part, SILVER, _pt(.16), e_flat, e_edge, e3,
                   [(-.046 * sc, .112 * sc, .38 * sc), (.046 * sc, .102 * sc, .34 * sc)],
                   chamfer_ratio=.18)
    orb(part, LAMP, tuple(_pt(.22, 0.0, .048)), .038 * sc, 8)
    orb(part, LAMP, tuple(_pt(.22, 0.0, -.048)), .038 * sc, 8, level=1)

    # 3. BROAD AZTEC MACUAHUITL PADDLE CORE + CRACKLING CYAN LIGHTNING CENTERLINE!
    s_b0 = .20
    s_b1 = s_b0 + blade_len * .82   # End of rectangular serrated body
    s_tip = s_b0 + blade_len        # Sharp crystal apex!
    l_core = s_b1 - s_b0

    oriented_prism(part, STEEL, _pt((s_b0 + s_b1) * .5), e_flat, e_edge, e3,
                   [(-l_core * .50, .062 * sc, .195 * sc), (l_core * .50, .054 * sc, .210 * sc)],
                   chamfer_ratio=.18)
    # Recessed dark inner energy channel along both faces + stepped gold edge framing
    oriented_prism(part, DARK, _pt((s_b0 + s_b1) * .5), e_flat, e_edge, e3,
                   [(-l_core * .44, .068 * sc, .105 * sc), (l_core * .44, .062 * sc, .115 * sc)],
                   chamfer_ratio=.12, level=1)
    # Crackling zigzag cyan lightning vein running down BOTH faces of the Macuahuitl!
    n_z = 7
    for sf in (-1, 1):
        z_pts = [_pt(s_b0 + .06 + (k / n_z) * (l_core - .08),
                     (.038 if k % 2 == 1 else -.038) if 0 < k < n_z else 0.0,
                     sf * .038) for k in range(n_z + 1)]
        for za, zb in zip(z_pts, z_pts[1:]):
            part.rod(LAMP, tuple(za), tuple(zb), .011 * sc, 4, .011 * sc, level=1)

    # 4. FOURTEEN RAZOR SERRATED TRANSLUCENT CYAN OBSIDIAN-PLASMA TEETH (7 PER SIDE — Hero Art!)
    # Each tooth is a crisp beveled cyan plasma rectangular-blade block slotted into the edges!
    n_teeth = 7
    tooth_step = (l_core - .10) / n_teeth
    for k in range(n_teeth):
        st = s_b0 + .06 + (k + .5) * tooth_step
        for se in (-1, 1):
            p_t = _pt(st, se * .135)
            # Crisp serrated tooth sticking boldly out to ±0.195m with clean gaps between teeth!
            oriented_prism(part, ACCENT, p_t, e_flat, e_edge, e3,
                           [(-tooth_step * .34 * sc, .036 * sc, .135 * sc),
                            ( tooth_step * .34 * sc, .036 * sc, .135 * sc)],
                           chamfer_ratio=.14)
            # Glowing bright cyan razor edge along the outer cutting tip of each obsidian tooth!
            part.rod(LAMP,
                     tuple(_pt(st - tooth_step * .32, se * .198)),
                     tuple(_pt(st + tooth_step * .32, se * .198)),
                     .011 * sc, 5, .011 * sc, level=0)

    # 5. RAZOR TRANSLUCENT CYAN DIAMOND-CRYSTAL MACUAHUITL TIP!
    l_tp = s_tip - s_b1
    oriented_prism(part, ACCENT, _pt(s_b1 + l_tp * .5), e_flat, e_edge, e3,
                   [(-l_tp * .50, .048 * sc, .24 * sc), (-l_tp * .18, .044 * sc, .32 * sc),
                    ( l_tp * .50, .008 * sc, .010 * sc)], chamfer_ratio=.14)
    for se in (-1, 1):
        part.rod(LAMP, tuple(_pt(s_b1 + l_tp * .32, se * .16)),
                 tuple(_pt(s_tip)), .013 * sc, 5, .005 * sc, level=0)
    part.rod(LAMP, tuple(_pt(s_b1)), tuple(_pt(s_tip)), .016 * sc, 5, .006 * sc, level=1)

    return _pt(s_tip)


def build_colossal_feathered_wing(m, parent, name, p_hinge, side_s=1, sc=1.0,
                                  spread_deg=0.0):
    """Build ONE Colossal 9-Feather Mechanical Aztec Plasma Wing (Shared across Ground/Flight/HQ!).
    Mounted cleanly on rear backpack axle ('p_hinge'), angled gently back so arms NEVER clip!
    """
    ph = Vector(p_hinge)
    wing = m.part(name, parent, tuple(ph))

    # 1. Heavy Circular Mechanical Wing Hinge Axle & Stepped Golden Leading-Edge Wing Arm!
    wing.rod(DARK,   (ph.x - .08 * sc, ph.y - .12 * sc, ph.z),
             (ph.x + .08 * sc, ph.y + .12 * sc, ph.z), .20 * sc, 12, .20 * sc)
    wing.rod(SILVER, (ph.x - .09 * sc, ph.y - .14 * sc, ph.z),
             (ph.x + .09 * sc, ph.y + .14 * sc, ph.z), .11 * sc, 10, .11 * sc, level=1)

    p0 = ph
    p1 = ph + Vector((side_s * .68, .20, .38)) * sc     # Mid wing elbow axle!
    p2 = ph + Vector((side_s * 1.54, .44, .92)) * sc    # Outer leading-edge spar!

    for pa, pb, ra, rb in ((p0, p1, .14, .13), (p1, p2, .12, .07)):
        v = pb - pa
        l = v.length
        e3 = v.normalized()
        e1 = Vector((0.0, 1.0, 0.0))
        e2 = e3.cross(e1).normalized()
        e1 = e2.cross(e3).normalized()
        oriented_prism(wing, BONE, (pa + pb) * .5, e1, e2, e3,
                       [(-l * .50 - .02 * sc, .12 * sc, ra * 2.0 * sc),
                        ( l * .50 + .02 * sc, .10 * sc, rb * 2.0 * sc)], chamfer_ratio=.20)
        wing.rod(SILVER, tuple(pa + Vector((0, -.04 * sc, .08 * sc))),
                 tuple(pb + Vector((0, -.04 * sc, .06 * sc))), .042 * sc, 6, .028 * sc, level=1)
    # Prominent Circular Mechanical Wing-Elbow Joint Hub (Detail Right!)
    wing.rod(DARK,   (p1.x, p1.y - .10 * sc, p1.z), (p1.x, p1.y + .10 * sc, p1.z), .18 * sc, 12, .18 * sc)
    wing.rod(SILVER, (p1.x, p1.y - .12 * sc, p1.z), (p1.x, p1.y + .12 * sc, p1.z), .09 * sc, 10, .09 * sc, level=1)

    # 2. NINE COLOSSAL LAYERED AZTEC PLASMA FEATHERS FANNING OUTWARD-UPWARD!
    # Format: (root_on_spar_t [0..1 from p0..p2], tip_offset_from_p0, chord_w, thick)
    # Upper 5 primary soaring feathers sweep wide & high; lower 4 secondary feathers fan downward!
    feather_specs = [
        (0.95, Vector((side_s * 2.48, .66,  1.66)), .26, .055),  # Tallest primary wingtip feather!
        (0.84, Vector((side_s * 2.38, .64,  1.20)), .25, .052),
        (0.72, Vector((side_s * 2.22, .62,   .76)), .24, .050),
        (0.60, Vector((side_s * 2.00, .58,   .34)), .23, .048),
        (0.48, Vector((side_s * 1.76, .54,  -.06)), .22, .046),
        (0.38, Vector((side_s * 1.48, .50,  -.44)), .21, .044),
        (0.28, Vector((side_s * 1.18, .44,  -.76)), .20, .042),
        (0.18, Vector((side_s * .88,  .38, -1.04)), .18, .040),
        (0.10, Vector((side_s * .56,  .32, -1.24)), .16, .038),
    ]

    for idx_f, (t_sp, tip_off, cw, th) in enumerate(feather_specs):
        if t_sp <= .45:
            p_root = p0.lerp(p1, t_sp / .45)
        else:
            p_root = p1.lerp(p2, (t_sp - .45) / .55)
        p_tip = p0 + tip_off * sc
        p_mid = p_root.lerp(p_tip, .62)  # Where ceramic-white feather transitions to glowing cyan plasma!

        v_tot = p_tip - p_root
        e_f = v_tot.normalized()
        n_hint = Vector((-side_s * .22, 1.0, 0.0)).normalized()
        e_n = (n_hint - n_hint.dot(e_f) * e_f).normalized()
        e_w = e_f.cross(e_n).normalized()  # Strictly right-handed: e_n × e_w == +e_f!

        # A) Royal-Blue Inner Feather Covert Layer (root -> 38%)
        p_cov = p_root.lerp(p_tip, .38)
        l_c = (p_cov - p_root).length
        oriented_prism(wing, TEAM, (p_root + p_cov) * .5, e_n, e_w, e_f,
                       [(-l_c * .50 - .02 * sc, th * 1.35 * sc, cw * 1.08 * sc),
                        ( l_c * .50,            th * 1.15 * sc, cw * .96 * sc)],
                       chamfer_ratio=.18, level=2 if idx_f < 7 else 1)

        # B) Ceramic-White Armored Mid-Feather Blade (32% -> 64%)
        p_w0 = p_root.lerp(p_tip, .32)
        l_w = (p_mid - p_w0).length
        oriented_prism(wing, BONE, (p_w0 + p_mid) * .5, e_n, e_w, e_f,
                       [(-l_w * .50, th * sc, cw * .98 * sc),
                        ( l_w * .50, th * .82 * sc, cw * .82 * sc)],
                       chamfer_ratio=.16, level=2 if idx_f < 8 else 1)

        # C) Blazing Translucent Cyan Plasma Razor Feather Tip (60% -> 100% tip!)
        p_p0 = p_root.lerp(p_tip, .60)
        l_p = (p_tip - p_p0).length
        oriented_prism(wing, ACCENT, (p_p0 + p_tip) * .5, e_n, e_w, e_f,
                       [(-l_p * .50, th * .76 * sc, cw * .82 * sc),
                        ( l_p * .50, .008 * sc, .014 * sc)],
                       chamfer_ratio=.14)
        # Glowing central cyan energy quill running to the razor tip
        wing.rod(LAMP, tuple(p_p0), tuple(p_tip), .013 * sc, 5, .005 * sc, level=0)

    return wing


def build_quetzal_serpent_head(m, parent, z_base=3.86, y_off=0.0, sc=1.0, extra_jaw_clips=None):
    """Build Quetzalcoatl's Fierce Mechanical Predator Feathered-Serpent Head ('Head' -> 'SerpentJaw')!
    Features roaring articulated lower jaw, 8 sharp fangs, angry glowing cyan predator eyes,
    Aztec golden brow crest & 13-feather radial plumed headdress!
    """
    head = m.part('Head', parent, (0.0, y_off, z_base))

    def hp(dx, dy, dz):
        return (dx * sc, y_off + dy * sc, z_base + dz * sc)

    head.rod(DARK, hp(0, .02, -.12), hp(0, .02, .18), .21 * sc, 10, .19 * sc)

    # 1. FIERCE PREDATOR SERPENT CRANIUM, STEPPED UPPER SNOUT & FLARED NOSTRILS!
    slab(head, BONE, hp(0,  .02, .32), (.44 * sc, .52 * sc, .38 * sc), chamfer=.10 * sc)
    # Tapered reptilian upper jaw / snout jutting fiercely forward (-Y)!
    slab(head, BONE, hp(0, -.30, .26), (.34 * sc, .44 * sc, .20 * sc), rot=(-6, 0, 0),
         chamfer=.07 * sc, taper=(.66, .84))
    # Sculpted Aztec Golden Stepped Nose-Bridge Crest & Forehead Crown!
    slab(head, SILVER, hp(0, -.26, .40), (.24 * sc, .34 * sc, .12 * sc), rot=(-12, 0, 0),
         chamfer=.035 * sc, taper=(.62, .78))
    slab(head, BONE,   hp(0, -.26, .44), (.12 * sc, .24 * sc, .08 * sc), rot=(-12, 0, 0),
         chamfer=.02 * sc, level=1)
    # Recessed dark roaring throat & mouth roof cavity!
    slab(head, INK,    hp(0, -.22, .16), (.28 * sc, .40 * sc, .18 * sc), chamfer=.04 * sc)

    # Fierce Angry Brow Ridges, Glowing Slanted Cyan Predator Eyes, Upper Fangs & Ear Hubs!
    for s in (-1, 1):
        # Swept angry serpent brow ridge + blazing cyan predator eye!
        slab(head, SILVER, hp(s * .17, -.16, .37), (.16 * sc, .26 * sc, .08 * sc),
             rot=(-12, s * 16, -s * 18), chamfer=.02 * sc)
        slab(head, INK,    hp(s * .16, -.20, .31), (.12 * sc, .20 * sc, .09 * sc),
             rot=(0, 0, -s * 16), chamfer=.02 * sc)
        orb(head, LAMP,    hp(s * .17, -.22, .31), .048 * sc, 8)
        # Flared dark nostril slit near snout tip
        orb(head, DARK,    hp(s * .09, -.49, .28), .024 * sc, 6, level=1)
        # 2 Sharp Upper Serpent Fangs per side!
        head.rod(BONE, hp(s * .11, -.45, .20), hp(s * .10, -.46, .08), .022 * sc, 5, .005 * sc)
        head.rod(BONE, hp(s * .12, -.34, .20), hp(s * .11, -.35, .11), .018 * sc, 5, .005 * sc, level=1)
        # Circular Aztec Golden/Cyan Ear Axle Bosses (Detail Middle Right!)
        head.rod(DARK,   hp(s * .21, .02, .26), hp(s * .28, .02, .26), .115 * sc, 12, .105 * sc)
        head.rod(SILVER, hp(s * .25, .02, .26), hp(s * .30, .02, .26), .088 * sc, 10, .082 * sc, level=1)
        orb(head, LAMP,  hp(s * .30, .02, .26), .048 * sc, 8, level=0)

    # 2. ARTICULATED ROARING LOWER SERPENT JAW ('SerpentJaw') WITH 4 LOWER FANGS!
    jaw = m.part('SerpentJaw', head, hp(0, -.04, .16))
    slab(jaw, BONE, hp(0, -.26, .07), (.28 * sc, .42 * sc, .12 * sc), rot=(12, 0, 0),
         chamfer=.045 * sc, taper=(.64, .82))
    slab(jaw, DARK, hp(0, -.24, .11), (.22 * sc, .34 * sc, .08 * sc), rot=(12, 0, 0),
         chamfer=.02 * sc, level=1)
    for s in (-1, 1):
        jaw.rod(BONE, hp(s * .09, -.42, .08), hp(s * .09, -.43, .18), .018 * sc, 5, .005 * sc)
        jaw.rod(BONE, hp(s * .10, -.30, .10), hp(s * .10, -.31, .17), .015 * sc, 5, .005 * sc, level=1)
    # Roaring jaw animations (subtle fierce breathing + wide primal roar on skills!)
    jaw.motion('idle_loop',   'rx', [(0.00, 6.0), (.50, 12.0), (1.00, 6.0)])
    jaw.motion('fire_ground', 'rx', [(0.00, 6.0), (.24, 24.0), (.68, 18.0), (1.00, 6.0)])
    jaw.motion('skill_1',     'rx', [(0.00, 6.0), (.22, 30.0), (.74, 26.0), (1.00, 6.0)])
    jaw.motion('skill_2',     'rx', [(0.00, 6.0), (.20, 34.0), (.76, 30.0), (1.00, 6.0)])
    if extra_jaw_clips:
        for clip, keys in extra_jaw_clips:
            jaw.motion(clip, 'rx', keys)

    # 3. MAJESTIC 13-FEATHER RADIAL AZTEC PLUMED HEADDRESS CROWN (Hero & 3-View Art!)
    # Fanning from ear-to-ear over the crown: cobalt inner layer + white mid + glowing cyan tips!
    c_cr = Vector(hp(0, .06, .34))
    for k in range(13):
        frac = (k - 6) / 6.0                # -1.0 (right ear) .. 0.0 (top crown) .. +1.0 (left ear)
        ang = radians(frac * 98.0)
        len_f = (.78 - .14 * abs(frac)) * sc
        u_dir = Vector((sin(ang), .36 + .10 * abs(frac), cos(ang))).normalized()
        p_f0 = c_cr + u_dir * (.20 * sc)
        p_fm = p_f0 + u_dir * (len_f * .58)
        p_ft = p_f0 + u_dir * len_f

        n_h = Vector((0.0, 1.0, 0.0))
        e_n = (n_h - n_h.dot(u_dir) * u_dir).normalized()
        e_w = u_dir.cross(e_n).normalized()
        fw = .135 * sc

        # Inner cobalt covert base + white mid plume + razor translucent cyan tip!
        l1 = (p_fm - p_f0).length
        l2 = (p_ft - p_fm).length
        oriented_prism(head, BONE if k % 2 == 0 else TEAM, (p_f0 + p_fm) * .5, e_n, e_w, u_dir,
                       [(-l1 * .50, .048 * sc, fw), (l1 * .50, .040 * sc, fw * .84)],
                       chamfer_ratio=.16, level=2 if k % 2 == 0 else 1)
        oriented_prism(head, ACCENT, (p_fm + p_ft) * .5, e_n, e_w, u_dir,
                       [(-l2 * .50, .036 * sc, fw * .84), (l2 * .50, .008 * sc, .012 * sc)],
                       chamfer_ratio=.14)
        head.rod(LAMP, tuple(p_fm), tuple(p_ft), .010 * sc, 4, .004 * sc, level=0)

    waves(head, 'idle_loop', 'rz', 5.0)
    return head


def build_serpent_rattle_tail(m, pelvis, p_root, sc=1.0, flight_mode=False, extra_clips=None):
    """Build Quetzalcoatl's Articulated 5-Segment Armored Serpent Tail with Glowing Cyan Rattle!
    Sways organically in continuous traveling S-waves across ALL clips!
    """
    pr = Vector(p_root)
    if flight_mode:
        # Sweeping streamlined aerial serpent tail trailing backward in flight!
        pts = [
            pr,
            pr + Vector((0.0, .64, -.28)) * sc,
            pr + Vector((0.0, 1.32, -.48)) * sc,
            pr + Vector((0.0, 1.98, -.42)) * sc,
            pr + Vector((0.0, 2.54, -.16)) * sc,
            pr + Vector((0.0, 3.00,  .18)) * sc,
        ]
    else:
        # Iconic S-curved ground serpent tail sweeping down & curling gracefully up at rattle tip!
        pts = [
            pr,
            pr + Vector((0.0, .54, -.52)) * sc,
            pr + Vector((0.0, 1.06, -1.10)) * sc,
            pr + Vector((0.0, 1.56, -1.48)) * sc,
            pr + Vector((0.0, 2.02, -1.42)) * sc,
            pr + Vector((0.0, 2.38, -1.04)) * sc,
        ]

    radii = [(.24, .21), (.21, .18), (.18, .15), (.15, .11), (.11, .055)]
    parent_p = pelvis
    segs = []
    for k in range(5):
        pa, pb = pts[k], pts[k + 1]
        r0, r1 = radii[k]
        seg = m.part(f'SerpentTail{k + 1}', parent_p, tuple(pa))
        v = pb - pa
        l = v.length
        e3 = v.normalized()
        e1 = Vector((1.0, 0.0, 0.0))
        e2 = e3.cross(e1).normalized()

        # Armored dark core + pearl-white overlapping reptilian plates + glowing cyan dorsal scale!
        seg.rod(DARK, tuple(pa), tuple(pb), r0 * .86 * sc, 10, r1 * .86 * sc)
        if k < 4:
            oriented_prism(seg, BONE, (pa + pb) * .5, e1, e2, e3,
                           [(-l * .44, r0 * 2.1 * sc, r0 * 1.9 * sc),
                            ( l * .44, r1 * 2.1 * sc, r1 * 1.9 * sc)], chamfer_ratio=.22)
            # Glowing cyan Aztec dorsal spine plate along top of every tail segment (Back View!)
            oriented_prism(seg, LAMP, (pa + pb) * .5 - e2 * (r0 * .85 * sc), e1, e2, e3,
                           [(-l * .30, r0 * .85 * sc, .055 * sc),
                            ( l * .30, r1 * .85 * sc, .048 * sc)], chamfer_ratio=.14, level=1)
        else:
            # ICONIC GLOWING CYAN RATTLESNAKE PLASMA RATTLE TIP (Detail Bottom Right!)
            for j in range(4):
                p_r0 = pa.lerp(pb, j / 4.0)
                p_r1 = pa.lerp(pb, (j + .82) / 4.0)
                r_rt = (.115 - j * .020) * sc
                seg.rod(LAMP if j % 2 == 0 else ACCENT, tuple(p_r0), tuple(p_r1),
                        r_rt, 10, r_rt * .88)
                seg.rod(SILVER, tuple(p_r0), tuple(p_r0 + e3 * (.025 * sc)),
                        r_rt * 1.06, 10, r_rt * 1.06, level=1)

        segs.append(seg)
        parent_p = seg

    # Continuous traveling S-wave motion across all clips!
    tail_clips = [
        ('idle_loop',   1,  6.0, 10.0, 14.0, 18.0, 22.0),
        ('move_loop',   2, 10.0, 15.0, 20.0, 26.0, 32.0),
        ('fire_ground', 1,  9.0, 14.0, 19.0, 24.0, 28.0),
        ('fire_air',    1,  9.0, 14.0, 19.0, 24.0, 28.0),
        ('skill_1',     2, 12.0, 18.0, 24.0, 30.0, 36.0),
        ('skill_2',     2, 14.0, 20.0, 26.0, 32.0, 38.0),
        ('fold',        1,  5.0,  8.0, 10.0, 12.0, 14.0),
        ('deploy',      1,  8.0, 12.0, 16.0, 20.0, 24.0),
    ]
    if extra_clips:
        tail_clips.extend(extra_clips)

    for clip, cyc, *amps in tail_clips:
        for k, seg in enumerate(segs):
            wave_motion(seg, clip, amps[k], phase_deg=-k * 58.0, cycles=cyc, axis='rz')
            if flight_mode and k >= 1:
                wave_motion(seg, clip, amps[k] * .38, phase_deg=-k * 50.0, cycles=cyc, axis='rx')

    return segs


def build_arm_basis(p_start, p_end, side_s):
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_quetzal_torso_core(torso, z_waist=2.46, sc=1.0):
    """Build Quetzalcoatl's Aztec Stepped-Fret Cuirass, Solar-Gear Core & Thruster Backpack."""
    def tp(dx, dy, dz):
        return (dx * sc, dy * sc, z_waist + dz * sc)

    slab(torso, DARK, tp(0, 0, .28), (.80 * sc, .60 * sc, .58 * sc), chamfer=.09 * sc)
    for k in range(3):
        slab(torso, BONE, tp(0, -.27, .10 + k * .14),
             ((.46 + k * .08) * sc, .18 * sc, .11 * sc), chamfer=.035 * sc, level=1)
    slab(torso, DARK,   tp(0, .02, .92), (1.38 * sc, .90 * sc, .86 * sc), chamfer=.17 * sc)
    slab(torso, BONE,   tp(0, -.04, .96), (1.52 * sc, .96 * sc, .90 * sc),
         chamfer=.20 * sc, taper=(1.12, .92))
    slab(torso, SILVER, tp(0, -.02, 1.38), (1.28 * sc, .82 * sc, .16 * sc), chamfer=.09 * sc, level=1)

    for s in (-1, 1):
        slab(torso, BONE,   tp(s * .46, -.40, 1.00), (.54 * sc, .28 * sc, .50 * sc),
             rot=(-8, -s * 12, -s * 14), chamfer=.09 * sc)
        # Stepped Aztec golden chest trim & glowing circular shoulder-collar discs!
        slab(torso, SILVER, tp(s * .40, -.50, 1.08), (.36 * sc, .05 * sc, .055 * sc),
             rot=(0, -s * 18, -s * 14), level=1)
        torso.rod(SILVER, tp(s * .54, -.42, 1.24), tp(s * .54, -.50, 1.24), .12 * sc, 12, .11 * sc)
        orb(torso, LAMP,  tp(s * .54, -.50, 1.24), .068 * sc, 8)
        # Solid shoulder axles bridging torso -> ArmR/ArmL (ZERO gap!)
        torso.rod(DARK,   tp(s * .56, 0, 1.12), tp(s * .96, 0, 1.12), .19 * sc, 12, .17 * sc)

    # Iconic Glowing Cyan Aztec Sun-Stone Gear Chest Reactor!
    torso.rod(DARK,   tp(0, -.44, .96), tp(0, -.57, .96), .30 * sc, 16, .28 * sc)
    torso.rod(SILVER, tp(0, -.48, .96), tp(0, -.59, .96), .26 * sc, 16, .24 * sc)
    orb(torso, LAMP,  tp(0, -.58, .96), .20 * sc, 14)
    for k in range(8):
        ang = k * (2.0 * pi / 8.0)
        torso.rod(ACCENT, tp(.21 * cos(ang), -.54, .96 + .21 * sin(ang)),
                  tp(.33 * cos(ang), -.54, .96 + .33 * sin(ang)), .034 * sc, 6, .026 * sc, level=1)

    # Rear Armored Wing-Mount Backpack & Twin Boost Thrusters (Back View!)
    slab(torso, BONE,   tp(0, .62, .94), (1.02 * sc, .50 * sc, .96 * sc),
         chamfer=.13 * sc, taper=(.88, .92))
    slab(torso, SILVER, tp(0, .86, 1.08), (.48 * sc, .09 * sc, .36 * sc), chamfer=.04 * sc, level=1)
    for s in (-1, 1):
        torso.rod(DARK, tp(s * .28, .66, .58), tp(s * .35, .92, .26), .19 * sc, 10, .15 * sc)
        torso.rod(LAMP, tp(s * .34, .90, .30), tp(s * .36, .94, .22), .095 * sc, 8, .075 * sc, level=0)


def build_quetzal_arm(m, torso, side_s, tag, z_w=2.46, sc=1.0):
    """Build ONE Aztec-Armored Quetzalcoatl Arm + Serrated Plasma Macuahuitl Blade!"""
    sh = (side_s * .96 * sc, 0.0, z_w + 1.14 * sc)
    arm = m.part('Arm' + tag, torso, sh)
    orb(arm, DARK, sh, .20 * sc, 12)

    # Aztec Stepped-Fret Gold-Trimmed Pauldron!
    slab(arm, BONE,   (side_s * 1.16 * sc, 0.0, z_w + 1.24 * sc), (.64 * sc, .80 * sc, .38 * sc),
         rot=(0, -side_s * 22, 0), chamfer=.12 * sc)
    slab(arm, SILVER, (side_s * 1.24 * sc, 0.0, z_w + 1.10 * sc), (.62 * sc, .82 * sc, .095 * sc),
         rot=(0, -side_s * 28, 0), chamfer=.03 * sc)
    slab(arm, TEAM,   (side_s * 1.28 * sc, 0.0, z_w + .96 * sc),  (.52 * sc, .74 * sc, .12 * sc),
         rot=(0, -side_s * 34, 0), chamfer=.03 * sc, level=1)

    p_sh  = Vector((side_s * 1.00 * sc, 0.0, z_w + 1.06 * sc))
    p_elb = Vector((side_s * 1.24 * sc, -.06 * sc, z_w + .46 * sc))
    p_wrs = Vector((side_s * 1.40 * sc, -.34 * sc, z_w - .02 * sc))

    l_ua = (p_elb - p_sh).length
    e_ux, e_uf, e_ul, _ = build_arm_basis(p_sh, p_elb, side_s)
    arm.rod(DARK, tuple(p_sh), tuple(p_elb), .125 * sc, 10, .115 * sc)
    oriented_prism(arm, BONE, (p_sh + p_elb) * .5, e_ux, e_uf, e_ul,
                   [(-l_ua * .36, .34 * sc, .36 * sc), (l_ua * .34, .30 * sc, .32 * sc)], chamfer_ratio=.18)
    arm.rod(DARK, (p_elb.x - .16 * sc, p_elb.y, p_elb.z),
            (p_elb.x + .16 * sc, p_elb.y, p_elb.z), .16 * sc, 12, .16 * sc)

    l_fa = (p_wrs - p_elb).length
    e_fx, e_ff, e_fl, e_fo = build_arm_basis(p_elb, p_wrs, side_s)
    arm.rod(DARK, tuple(p_elb), tuple(p_wrs), .115 * sc, 10, .105 * sc)
    p_fa = (p_elb + p_wrs) * .5
    oriented_prism(arm, BONE,   p_fa, e_fx, e_ff, e_fl,
                   [(-l_fa * .36, .34 * sc, .36 * sc), (l_fa * .36, .28 * sc, .30 * sc)], chamfer_ratio=.18)
    oriented_prism(arm, TEAM,   p_fa + e_fo * (.16 * sc), e_fx, e_ff, e_fl,
                   [(-l_fa * .28, .09 * sc, .24 * sc), (l_fa * .28, .08 * sc, .20 * sc)], chamfer_ratio=.14, level=1)
    oriented_prism(arm, LAMP,   p_fa + e_fo * (.20 * sc), e_fx, e_ff, e_fl,
                   [(-l_fa * .16, .035 * sc, .08 * sc), (l_fa * .16, .030 * sc, .07 * sc)], chamfer_ratio=.08, level=0)
    oriented_prism(arm, SILVER, p_wrs - e_fl * (.05 * sc), e_fx, e_ff, e_fl,
                   [(-.045 * sc, .31 * sc, .33 * sc), (.045 * sc, .27 * sc, .29 * sc)], chamfer_ratio=.16)

    # SERRATED AZTEC MACUAHUITL PLASMA BLADE ('MacuahuitlR' / 'MacuahuitlL')!
    bl_piv = m.part('Macuahuitl' + tag, arm, tuple(p_wrs))
    e_bl = Vector((side_s * .32, -.66, -.68)).normalized()
    p_tip = build_macuahuitl_sword(bl_piv, p_wrs, e_bl, edge_hint=(side_s * .20, -.72, -.66),
                                   blade_len=1.58, sc=sc, with_hand=True)
    m.part('MacuahuitlTip' + tag, bl_piv, tuple(p_tip))
    return arm, bl_piv, p_tip


def build_quetzal_waist_armor(m, pelvis, z_w=2.26, sc=1.0):
    """Build Aztec Stepped-Fret Gold & Cobalt Loincloth + Layered Hip Tassets."""
    slab(pelvis, DARK,   (0.0, 0.0, z_w), (.92 * sc, .64 * sc, .40 * sc), chamfer=.10 * sc)
    slab(pelvis, BONE,   (0.0, -.25 * sc, z_w - .02 * sc), (.44 * sc, .32 * sc, .42 * sc),
         chamfer=.09 * sc, taper=(.74, .82))
    slab(pelvis, SILVER, (0.0, -.36 * sc, z_w + .08 * sc), (.52 * sc, .16 * sc, .15 * sc), chamfer=.04 * sc)
    orb(pelvis, LAMP,    (0.0, -.43 * sc, z_w + .08 * sc), .082 * sc, 10)

    apron = m.part('AztecApron', pelvis, (0.0, -.32 * sc, z_w - .08 * sc))
    slab(apron, TEAM,   (0.0, -.34 * sc, z_w - .64 * sc), (.38 * sc, .062 * sc, .98 * sc),
         rot=(-9, 0, 0), chamfer=.03 * sc, taper=(.68, .86))
    slab(apron, BONE,   (0.0, -.36 * sc, z_w - .44 * sc), (.28 * sc, .058 * sc, .56 * sc),
         rot=(-9, 0, 0), chamfer=.025 * sc, taper=(.64, .86), level=1)
    slab(apron, SILVER, (0.0, -.37 * sc, z_w - 1.06 * sc), (.30 * sc, .070 * sc, .10 * sc),
         rot=(-9, 0, 0), chamfer=.02 * sc, level=1)
    waves(apron, 'move_loop', 'rx', -10.0, cycles=2)
    apron.motion('fold',   'rx', [(0.00, 0.0), (.72, -26.0), (1.00, -26.0)])
    apron.motion('deploy', 'rx', [(0.00, -26.0), (.72, 0.0), (1.00, 0.0)])

    for s in (-1, 1):
        for zt_o, ox, td in ((-.12, .58, .66), (-.32, .66, .66)):
            slab(pelvis, TEAM,   (s * ox * sc, -.02 * sc, z_w + zt_o * sc),
                 (.15 * sc, td * sc, .18 * sc), rot=(0, -s * 24, 0), chamfer=.035 * sc)
            slab(pelvis, SILVER, (s * (ox + .04) * sc, -.02 * sc, z_w + (zt_o - .065) * sc),
                 (.10 * sc, td * .98 * sc, .036 * sc), rot=(0, -s * 24, 0), level=1)


def build_reptilian_clawed_legs(m, pelvis, z_hip=2.16, sc=1.0, flight_mode=False):
    """Build Powerful Armored Legs with Iconic 3-Clawed Reptilian Serpent-God Feet!"""
    for s, label, phase in ((-1, 'R', 0.0), (1, 'L', .5)):
        hx, kx, fx = s * .50 * sc, s * .58 * sc, s * .64 * sc

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, z_hip))
        hip.rod(DARK, (hx, 0.0, z_hip), (kx, -.04 * sc, z_hip - .92 * sc), .22 * sc, 10, .20 * sc)
        slab(hip, BONE, ((hx + kx) * .5 + s * .02 * sc, -.04 * sc, z_hip - .44 * sc),
             (.52 * sc, .60 * sc, .90 * sc), rot=(2, -s * 5, 0), chamfer=.13 * sc, taper=(.84, .88))

        knee = m.part('Knee' + label, hip, (kx, -.04 * sc, z_hip - .92 * sc))
        knee.rod(DARK, (kx - .21 * sc, -.02 * sc, z_hip - .92 * sc),
                 (kx + .21 * sc, -.02 * sc, z_hip - .92 * sc), .21 * sc, 10, .21 * sc)
        slab(knee, BONE,   (kx, -.30 * sc, z_hip - .90 * sc), (.42 * sc, .26 * sc, .48 * sc),
             chamfer=.08 * sc, taper=(.72, .84))
        slab(knee, SILVER, (kx, -.34 * sc, z_hip - 1.06 * sc), (.32 * sc, .12 * sc, .12 * sc),
             chamfer=.03 * sc, level=1)

        knee.rod(DARK, (kx, 0.0, z_hip - .96 * sc), (fx, .02 * sc, z_hip - 1.92 * sc), .21 * sc, 10, .18 * sc)
        slab(knee, BONE, ((kx + fx) * .5 + s * .02 * sc, -.02 * sc, z_hip - 1.44 * sc),
             (.50 * sc, .58 * sc, .90 * sc), rot=(-2, -s * 4, 0), chamfer=.12 * sc, taper=(.82, .86))
        slab(knee, TEAM, ((kx + fx) * .5, -.28 * sc, z_hip - 1.32 * sc),
             (.24 * sc, .08 * sc, .32 * sc), chamfer=.03 * sc, level=1)

        # Iconic 3-Clawed Reptilian Serpent-God Feet (planted flush at z = 0.00m on ground!)
        z_ft = z_hip - 1.92 * sc
        foot = m.part('Foot' + label, knee, (fx, 0.0, z_ft))
        f_yaw = -s * 10.0
        slab(foot, BONE, (fx, -.06 * sc, z_ft - .06 * sc), (.48 * sc, .56 * sc, .22 * sc),
             rot=(0, 0, f_yaw), chamfer=.07 * sc)
        slab(foot, TEAM, (fx, .18 * sc, z_ft - .14 * sc), (.42 * sc, .32 * sc, .20 * sc),
             rot=(0, 0, f_yaw), chamfer=.04 * sc)
        # 3 sharp curved metallic reptilian claws gripping forward (-Y)!
        for dx_c, l_c in ((-.15, .34), (0.0, .42), (.15, .34)):
            p_c0 = (fx + dx_c * sc, -.24 * sc, z_ft - .12 * sc)
            p_c1 = (fx + dx_c * 1.15 * sc, (-.24 - l_c) * sc, z_ft - .22 * sc)
            foot.rod(STEEL, p_c0, p_c1, .062 * sc, 6, .016 * sc)

        if not flight_mode:
            if phase == 0.0:
                hip.motion('move_loop',  'rx', [(0, 0), (.25, -24), (.50, 0), (.75, 22), (1, 0)])
                knee.motion('move_loop', 'rx', [(0, 8), (.25, 22), (.50, 8), (.75, 34), (1, 8)])
                foot.motion('move_loop', 'rx', [(0, -4), (.25, 4), (.50, -4), (.75, -16), (1, -4)])
            else:
                hip.motion('move_loop',  'rx', [(0, 0), (.25, 22), (.50, 0), (.75, -24), (1, 0)])
                knee.motion('move_loop', 'rx', [(0, 8), (.25, 34), (.50, 8), (.75, 22), (1, 8)])
                foot.motion('move_loop', 'rx', [(0, -4), (.25, -16), (.50, -4), (.75, 4), (1, -4)])

            hip.motion('fold',    'rx', [(0.00, 0.0), (.18, -14.0), (.72, -68.0), (1.00, -68.0)])
            knee.motion('fold',   'rx', [(0.00, 0.0), (.18, 26.0), (.72, 118.0), (1.00, 118.0)])
            foot.motion('fold',   'rx', [(0.00, 0.0), (.18, -12.0), (.72, -50.0), (1.00, -50.0)])
            hip.motion('deploy',  'rx', [(0.00, -68.0), (.22, -64.0), (.76, -4.0), (1.00, 0.0)])
            knee.motion('deploy', 'rx', [(0.00, 118.0), (.22, 112.0), (.76, 8.0), (1.00, 0.0)])
            foot.motion('deploy', 'rx', [(0.00, -50.0), (.22, -48.0), (.76, -4.0), (1.00, 0.0)])
        else:
            # Aerodynamic swept-back soaring flight legs!
            for clip, h_a, k_a, f_a in (
                ('idle_loop',  18.0, 22.0, 24.0),
                ('move_loop',  34.0, 26.0, 32.0),
                ('fire_ground',22.0, 28.0, 24.0),
                ('fire_air',   24.0, 26.0, 24.0),
                ('skill_1',    36.0, 34.0, 30.0),
                ('skill_2',    16.0, 24.0, 22.0),
            ):
                hip.motion(clip,  'rx', [(0.00, h_a), (.50, h_a + 4.0), (1.00, h_a)])
                knee.motion(clip, 'rx', [(0.00, k_a), (.50, k_a + 5.0), (1.00, k_a)])
                foot.motion(clip, 'rx', [(0.00, f_a), (.50, f_a + 4.0), (1.00, f_a)])


# ---------------------------------------------------------------------------
# Main Quetzalcoatl (Ground Titan) Assembly
# ---------------------------------------------------------------------------

def build_quetzalcoatl_titan(lod):
    m = Model('QuetzalcoatlTitan', 110, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.26))

    build_quetzal_waist_armor(m, pelvis, z_w=2.26, sc=1.0)
    build_reptilian_clawed_legs(m, pelvis, z_hip=2.16, sc=1.0, flight_mode=False)
    build_serpent_rattle_tail(m, pelvis, (0.0, .38, 2.20), sc=1.0, flight_mode=False)

    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.46))
    build_quetzal_torso_core(torso, z_waist=2.46, sc=1.0)
    head = build_quetzal_serpent_head(m, torso, z_base=3.86, y_off=0.0, sc=1.0)
    head.motion('fold',   'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])

    # COLOSSAL FEATHERED PLASMA WINGS ('WingR' & 'WingL', ~5.4m wingspan on ground!)
    for s, wtag in ((-1, 'R'), (1, 'L')):
        wg = build_colossal_feathered_wing(m, torso, 'Wing' + wtag, (s * .44, .74, 3.60),
                                           side_s=s, sc=1.05)
        waves(wg, 'idle_loop', 'rz', -s * 5.0)
        waves(wg, 'move_loop', 'rz', -s * 10.0, cycles=2)
        wg.motion('fire_ground', 'rz', [(0.00, 0.0), (.22, s * 16.0), (.56, -s * 14.0), (1.00, 0.0)])
        wg.motion('fire_air',    'rz', [(0.00, 0.0), (.20, s * 22.0), (.60, -s * 24.0), (1.00, 0.0)])
        wg.motion('skill_1',     'rz', [(0.00, 0.0), (.22, s * 18.0), (.56, -s * 16.0), (1.00, 0.0)])
        # SKILL 2 (Feathered Gale): Wide windup spread -> VIOLENT HURRICANE FORWARD WING FLAP!
        wg.motion('skill_2', 'rz', [
            (0.00, 0.0), (.22, s * 34.0), (.32, s * 38.0),
            (.52, -s * 48.0), (.68, s * 26.0), (.84, -s * 42.0), (1.00, 0.0),
        ])
        wg.motion('fold',   'rz', [(0.00, 0.0), (.76, s * 46.0), (1.00, s * 46.0)])
        wg.motion('deploy', 'rz', [(0.00, s * 46.0), (.76, -s * 4.0), (1.00, 0.0)])

    # DUAL SERRATED MACUAHUITL ARMS ('ArmR' & 'ArmL')
    arm_r, bl_r, tip_r = build_quetzal_arm(m, torso, -1, 'R', z_w=2.46, sc=1.0)
    arm_l, bl_l, tip_l = build_quetzal_arm(m, torso,  1, 'L', z_w=2.46, sc=1.0)

    m.part('GroundMuzzle',        torso, (0.0, -1.40, 2.95))
    m.part('AirMuzzle',           torso, (0.0, -1.25, 3.60))
    m.part('FeatheredGaleOrigin', torso, (0.0, -1.00, 3.45))

    # --- Ground Combat, Macuahuitl Rend, Feathered Gale & Transform Animations ---
    waves(arm_r, 'idle_loop', 'rx', 2.0)
    waves(arm_l, 'idle_loop', 'rx', -2.0)
    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 14), (.50, 0), (.75, -14), (1, 0)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -14), (.50, 0), (.75, 14), (1, 0)])

    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -78.0), (.52, 8.0), (.82, -6.0), (1.00, 0.0)])
    arm_r.motion('fire_ground', 'rz', [(0.00, 0.0), (.22, -32.0), (.52, 48.0), (.82, 16.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.26, -74.0), (.58, 8.0), (.84, -6.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rz', [(0.00, 0.0), (.26, 32.0), (.58, -48.0), (.84, -16.0), (1.00, 0.0)])

    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -108.0), (.74, -84.0), (1.00, 0.0)])
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.24, -108.0), (.76, -84.0), (1.00, 0.0)])

    # SKILL 1 — MACUAHUITL REND: Savage 120° alternating serrated blade rending flurry!
    arm_r.motion('skill_1', 'rx', [(0.00, 0.0), (.18, -86.0), (.36, 12.0), (.56, -88.0), (.76, 14.0), (1.00, 0.0)])
    arm_r.motion('skill_1', 'rz', [(0.00, 0.0), (.18, -42.0), (.36, 56.0), (.56, -44.0), (.76, 62.0), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.26, -86.0), (.46, 12.0), (.66, -88.0), (.82, 14.0), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rz', [(0.00, 0.0), (.26,  42.0), (.46, -56.0), (.66,  44.0), (.82, -62.0), (1.00, 0.0)])
    torso.motion('skill_1', 'rz', [(0.00, 0.0), (.20, -24.0), (.40, 26.0), (.60, -24.0), (.78, 28.0), (1.00, 0.0)])

    # SKILL 2 — FEATHERED GALE: Throws arms wide bracing for colossal cyclone wingbeats!
    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.24, -26.0), (.52, 18.0), (.84, 14.0), (1.00, 0.0)])
    arm_r.motion('skill_2', 'ry', [(0.00, 0.0), (.24,  44.0), (.52, 34.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.24, -26.0), (.52, 18.0), (.84, 14.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'ry', [(0.00, 0.0), (.24, -44.0), (.52, -34.0), (1.00, 0.0)])

    arm_r.motion('fold',   'rx', [(0.00, 0.0), (.76, -30.0), (1.00, -30.0)])
    arm_l.motion('fold',   'rx', [(0.00, 0.0), (.76, -30.0), (1.00, -30.0)])
    arm_r.motion('deploy', 'rx', [(0.00, -30.0), (.76, 0.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -30.0), (.76, 0.0), (1.00, 0.0)])

    waves(pelvis, 'idle_loop', 'z', .028)
    waves(pelvis, 'move_loop', 'z', .056, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.18, -.10), (.78, -.12), (1.00, 0.0)])
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.24, .18), (.52, -.12), (.84, -.08), (1.00, 0.0)])
    pelvis.motion('fold',    'z', [(0.00, 0.0), (.18, -.18), (.72, -1.06), (1.00, -1.06)])
    pelvis.motion('deploy',  'z', [(0.00, -1.06), (.22, -1.00), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='quetzalcoatl',
        build_fn=build_quetzalcoatl_titan,
        theme=QUETZAL_THEME,
        accent_cfg=QUETZAL_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.64, -1, .44)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )