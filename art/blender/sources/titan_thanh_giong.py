"""Standalone Legendary Titan: 21. Thánh Gióng — Iron Hero Titan (Human Form).
Strictly aligned to '21. THANH GIONG (IRON HERO TITAN)' hero & 3-view turnaround sheet.
Also exports reusable modular builders for 'titan_thanh_giong_mounted.py' and 'hq_thanh_giong.py':
  - build_giong_helmet()      : Iconic sleek white Vietnamese Iron-Hero helmet with tall curved
                                central crest-fin, twin swept temple wings & glowing cyan visor.
  - build_iron_bamboo_spear() : Legendary Iron-Bamboo Plasma Spear (Thương Tre Sắt) with
                                segmented bamboo-node steel shaft, beveled translucent cyan
                                bamboo-shoot spearhead, 4 jagged cyan bamboo-leaf side blades
                                & crackling 3D cyan lightning arcs!
  - build_giong_jetpack()     : Twin heavy angled shoulder Jet-Booster Thruster Packs with
                                glowing cyan ribbed air-intakes & blazing rear exhaust plumes.
  - build_giong_torso_core()  : Heroic cuirass with Đông Sơn golden Lạc-Bird chest engravings,
                                glowing cyan chest core & connected shoulder sockets.
  - Dedicated Skill Clips:
      * 'skill_1' (giong_truc_thiet_quet_ngang): Massive 160° sweeping iron-bamboo spear arc!
      * 'skill_2' (giong_thiet_giap_chan_dia)  : High boost-lift -> thunderous ground-slam!
      * 'fold' / 'deploy'                      : Compact hero crouch (spear slides cleanly up).
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.82m crest apex, ~5.30m bamboo spear tip).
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

# Phù Đổng Iron Hero palette: ceramic white, heroic cobalt blue, Đông Sơn bronze-gold & cyan
GIONG_THEME = {
    'ink': (.010, .015, .026),
    'dark': (.046, .062, .096),
    'steel': (.20, .26, .35),
    'silver': (.83, .69, .37),   # Rich Đông Sơn antique gold for Lạc-Bird motifs & bamboo nodes
    'bone': (.91, .93, .96),
    'team': (.09, .34, .82),     # Heroic Đại Việt cobalt blue
    'lamp': (.18, .96, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for Iron Bamboo Spear, Jet Plumes & Flame!
GIONG_PLASMA = {
    'name': 'BS_GiongPlasma',
    'color': (.20, .95, 1.0),
    'metal': .05,
    'rough': .07,
    'alpha': .54,
    'emission': 3.7,
}
REF_IMAGE = 'Gemini_Generated_Image_fc7872c1d0779294 (1).png'

# Dedicated Titan skill clips matching giong_truc_thiet_quet_ngang & giong_thiet_giap_chan_dia
EXTRA_CLIPS = {
    'skill_1': (236, 44),   # Trúc Thiết Quét Ngang: huge 160° armor-piercing bamboo sweep!
    'skill_2': (288, 44),   # Thiết Giáp Chấn Địa: boosted lift -> thunderous ground-slam!
}


# ---------------------------------------------------------------------------
# Reusable Iron-Bamboo Spear, Jet-Booster Pods, Helmet & Armor Modules
# ---------------------------------------------------------------------------

def draw_giong_arc(part, pts, r_base=.011, sc=1.0, level=1):
    """Draw a jagged crackling 3D cyan lightning bolt along world points `pts`."""
    vecs = [Vector(p) for p in pts]
    n = len(vecs) - 1
    for i in range(n):
        t0 = 1.0 - .45 * (i / max(1, n))
        t1 = 1.0 - .45 * ((i + 1) / max(1, n))
        part.rod(LAMP, tuple(vecs[i]), tuple(vecs[i + 1]),
                 r_base * t0 * sc, 5, r_base * t1 * sc, level=level)


def build_iron_bamboo_spear(part, p_grip, e_sp, edge_hint=(-1.0, 0.0, 0.0),
                            l_below=2.42, l_above=2.82, sc=1.0, with_arcs=True):
    """Build Thánh Gióng's Legendary Iron-Bamboo Plasma Spear (Thương Tre Sắt)!
    Features:
      - Segmented Iron-Bamboo culm shaft with 10 ringed bamboo nodes & glowing cyan energy rings
      - Glowing cyan crystal butt ferrule at bottom (z = 0.06m at rest)
      - Beveled 6-point translucent cyan bamboo-shoot spearhead ('part.solid')
      - 4 Swept Sharp Plasma Bamboo-Leaf Side Blades erupting from the steel node collar!
      - Crackling 3D cyan lightning arcs dancing around the bamboo plasma head!
    Returns (p_tip, p_blade_mid).
    """
    e3 = e_sp.normalized()
    raw_ed = Vector(edge_hint)
    e_edge = (raw_ed - raw_ed.dot(e3) * e3).normalized()  # Main blade spread plane (±e_edge)
    e_flat = e_edge.cross(e3).normalized()                # Strictly right-handed: e_flat × e_edge == +e3!

    def _pt(s_v, b_v=0.0, f_v=0.0):
        return p_grip + e3 * (s_v * sc) + e_edge * (b_v * sc) + e_flat * (f_v * sc)

    s_butt = -l_below
    s_col  = l_above - 1.38   # Top iron-bamboo node socket collar
    s_b0   = s_col + .16      # Base of plasma bamboo-shoot spearhead
    s_tip  = l_above          # Razor apex tip!

    # 1. Segmented Iron-Bamboo Shaft (alternating steel bamboo internodes + raised cyan/gold nodes!)
    part.rod(DARK, tuple(_pt(s_butt + .24)), tuple(_pt(s_col + .14)), .046 * sc, 10, .050 * sc)
    n_nodes = 10
    for k in range(n_nodes):
        s_n = s_butt + .38 + (k / (n_nodes - 1)) * (s_col - s_butt - .46)
        if abs(s_n) < .10:
            continue  # Leave clean space inside fist grip
        part.rod(STEEL, tuple(_pt(s_n - .042)), tuple(_pt(s_n + .042)), .060 * sc, 10, .060 * sc, level=1)
        part.rod(LAMP if k % 2 == 0 else SILVER,
                 tuple(_pt(s_n - .016)), tuple(_pt(s_n + .016)), .066 * sc, 10, .066 * sc, level=1)

    # Crystal Bamboo Butt Ferrule (z = 0.06m at rest)
    part.rod(SILVER, tuple(_pt(s_butt + .20)), tuple(_pt(s_butt + .32)), .078 * sc, 8, .062 * sc)
    part.rod(ACCENT, tuple(_pt(s_butt)), tuple(_pt(s_butt + .22)), .012 * sc, 8, .066 * sc)
    part.rod(LAMP,   tuple(_pt(s_butt + .04)), tuple(_pt(s_butt + .20)), .016 * sc, 6, .036 * sc, level=0)

    # 2. Heavy Iron-Bamboo Socket Collar + 4 Swept Plasma Bamboo-Leaf Side Blades (Detail Art!)
    part.rod(SILVER, tuple(_pt(s_col - .12)), tuple(_pt(s_col + .08)), .084 * sc, 10, .096 * sc)
    part.rod(STEEL,  tuple(_pt(s_col + .04)), tuple(_pt(s_col + .24)), .092 * sc, 10, .072 * sc)

    # 4 Razor Translucent Cyan Bamboo-Leaf Blades fanning out from the upper bamboo node!
    leaf_specs = [
        # (s_root, dir_edge, dir_up, length, width)
        (.08,  .82,  .57, .52, .11),   # Upper-right sweeping bamboo leaf
        (.08, -.82,  .57, .52, .11),   # Upper-left sweeping bamboo leaf
        (.02,  .74, -.67, .38, .09),   # Lower-right barbed bamboo leaf
        (.02, -.74, -.67, .38, .09),   # Lower-left barbed bamboo leaf
    ]
    for s_r, de, du, ll, lw in leaf_specs:
        p0 = _pt(s_col + s_r, de * .07)
        e_lf = (e_edge * de + e3 * du).normalized()
        p1 = p0 + e_lf * (ll * sc)
        # Guarantee right-handed (e_flat, e_w, e_lf): e_w = e_lf × e_flat!
        e_lw = e_lf.cross(e_flat).normalized()
        # Steel leaf socket stem
        part.rod(STEEL, tuple(p0), tuple(p0 + e_lf * (.14 * sc)), .034 * sc, 6, .026 * sc, level=1)
        # Razor translucent cyan bamboo leaf blade tapering to sharp needle point!
        oriented_prism(part, ACCENT, (p0 + p1) * .5 + e_lf * (.04 * sc), e_flat, e_lw, e_lf,
                       [(-ll * .42 * sc, .030 * sc, lw * sc),
                        (-ll * .08 * sc, .026 * sc, lw * 1.15 * sc),
                        ( ll * .50 * sc, .006 * sc, .008 * sc)], chamfer_ratio=.14)
        part.rod(LAMP, tuple(p0 + e_lf * (.10 * sc)), tuple(p1), .013 * sc, 5, .005 * sc, level=0)

    # 3. COLOSSAL BEVELED 6-POINT BAMBOO-SHOOT PLASMA SPEARHEAD ('part.solid', ~1.22m!)
    sp_prof = [
        (0.00, .085, .034),
        (0.18, .170, .038),   # Broad flaring bamboo-shoot shoulder
        (0.42, .185, .036),   # Widest plasma blade belly
        (0.76, .140, .028),
        (1.04, .068, .016),
        (1.22, .006, .004),   # Razor spear apex!
    ]

    def _hex_ring(ds, hw, ht):
        tb = ht * .86
        pts_2d = [
            (0.0, -hw), ( tb, -hw * .46), ( tb,  hw * .46),
            (0.0,  hw), (-tb,  hw * .46), (-tb, -hw * .46),
        ]
        return [tuple(_pt(s_b0 + ds, b_v, a_v)) for a_v, b_v in pts_2d]

    part.solid([_hex_ring(ds, hw, ht) for ds, hw, ht in sp_prof], ACCENT)
    if part.lod <= 1:
        part.solid([_hex_ring(ds, hw * .36, ht * 1.06) for ds, hw, ht in sp_prof[:-1]], LAMP)

    for se in (-1, 1):
        epts = [_pt(s_b0 + ds, se * hw) for ds, hw, _ in sp_prof]
        for k in range(len(epts) - 1):
            part.rod(LAMP, tuple(epts[k]), tuple(epts[k + 1]),
                     (.013 if k < len(epts) - 2 else .008) * sc, 5,
                     (.012 if k < len(epts) - 2 else .004) * sc, level=0)

    # 4. Crackling 3D Electric Plasma Arcs wrapping the bamboo-shoot spearhead!
    if with_arcs:
        draw_giong_arc(part, [
            _pt(s_col - .08,  .06, .05), _pt(s_b0 + .16,  .22, .07),
            _pt(s_b0 + .46,  .12, .06), _pt(s_b0 + .78,  .20, .05),
            _pt(s_b0 + 1.12, .02, .02),
        ], r_base=.012, sc=sc, level=1)
        draw_giong_arc(part, [
            _pt(s_col - .06, -.06, -.05), _pt(s_b0 + .22, -.24, -.07),
            _pt(s_b0 + .56, -.10, -.06), _pt(s_b0 + .90, -.16, -.04),
            _pt(s_b0 + 1.16, -.02, -.02),
        ], r_base=.011, sc=sc, level=0)

    return _pt(s_tip), _pt(s_b0 + .48)


def build_jet_booster_pod(m, parent, name, p_mount, dir_exhaust, sc=1.0,
                          flare_clips=None):
    """Build ONE Heavy Armored Phù Đổng Jet-Booster Pod with glowing cyan intake & plume!
    Shared across Human Thánh Gióng back, Mounted Thánh Gióng back, Iron Steed haunches & HQ!
    dir_exhaust points backward-downward toward the jet exhaust flame!
    """
    pm = Vector(p_mount)
    e3 = Vector(dir_exhaust).normalized()  # From intake -> nozzle -> exhaust flame!
    uh = Vector((0.0, 0.0, 1.0)) if abs(e3.z) < .9 else Vector((0.0, -1.0, 0.0))
    e1 = uh.cross(e3).normalized()
    e2 = e3.cross(e1).normalized()  # Strictly right-handed: e1 × e2 == +e3!

    pod = m.part(name, parent, tuple(pm))

    # Armored ceramic-white & steel turbine housing with chamfered aerodynamic shell
    oriented_prism(pod, BONE, pm, e1, e2, e3,
                   [(-.44 * sc, .38 * sc, .42 * sc), (.12 * sc, .42 * sc, .46 * sc),
                    (.42 * sc, .34 * sc, .36 * sc)], chamfer_ratio=.22)
    oriented_prism(pod, STEEL, pm + e3 * (.08 * sc), e1, e2, e3,
                   [(-.26 * sc, .44 * sc, .20 * sc), (.26 * sc, .44 * sc, .18 * sc)],
                   chamfer_ratio=.14, level=1)
    # Glowing Cyan Ribbed Forward Air-Intake Grille (Front/Hero/Detail Art!)
    oriented_prism(pod, DARK, pm - e3 * (.44 * sc), e1, e2, e3,
                   [(-.04 * sc, .32 * sc, .34 * sc), (.04 * sc, .32 * sc, .34 * sc)],
                   chamfer_ratio=.16)
    oriented_prism(pod, LAMP, pm - e3 * (.46 * sc), e1, e2, e3,
                   [(-.025 * sc, .24 * sc, .26 * sc), (.025 * sc, .24 * sc, .26 * sc)],
                   chamfer_ratio=.14)
    for k in (-1, 0, 1):
        oriented_prism(pod, DARK, pm - e3 * (.48 * sc) + e2 * (k * .075 * sc), e1, e2, e3,
                       [(-.015 * sc, .26 * sc, .022 * sc), (.015 * sc, .26 * sc, .022 * sc)],
                       chamfer_ratio=.08, level=1)

    # Armored Rear Thruster Nozzle Bell + Blazing Translucent Cyan Jet Exhaust Plume!
    p_noz = pm + e3 * (.42 * sc)
    p_plm = pm + e3 * (1.08 * sc)
    pod.rod(DARK,   tuple(p_noz - e3 * (.04 * sc)), tuple(p_noz + e3 * (.16 * sc)),
            .21 * sc, 12, .18 * sc)
    pod.rod(SILVER, tuple(p_noz + e3 * (.06 * sc)), tuple(p_noz + e3 * (.18 * sc)),
            .19 * sc, 12, .17 * sc, level=1)
    pod.rod(ACCENT, tuple(p_noz + e3 * (.14 * sc)), tuple(p_plm), .165 * sc, 10, .016 * sc)
    pod.rod(LAMP,   tuple(p_noz + e3 * (.14 * sc)), tuple(p_noz.lerp(p_plm, .65)),
            .105 * sc, 8, .012 * sc, level=0)

    if flare_clips:
        for clip, ax, keys in flare_clips:
            pod.motion(clip, ax, keys)
    return pod


def build_giong_helmet(m, parent, z_base=3.86, y_off=0.0, sc=1.0):
    """Build Thánh Gióng's Iconic Heroic White Mecha Helmet: Curved Horn-Crest & Swept Wings!"""
    head = m.part('Head', parent, (0.0, y_off, z_base))

    def hp(dx, dy, dz):
        return (dx * sc, y_off + dy * sc, z_base + dz * sc)

    head.rod(DARK, hp(0, .01, -.12), hp(0, .01, .16), .20 * sc, 10, .18 * sc)

    # 1. Recessed Dark Visor Cavity & Sleek Heroic Pearl-White Helmet Dome!
    slab(head, INK,  hp(0, -.06, .26), (.38 * sc, .36 * sc, .34 * sc), chamfer=.09 * sc)
    orb(head, BONE,  hp(0,  .03, .40), .255 * sc, 16)
    slab(head, BONE, hp(0,  .21, .20), (.44 * sc, .24 * sc, .28 * sc), rot=(18, 0, 0),
         chamfer=.09 * sc, taper=(1.04, .88))
    slab(head, TEAM, hp(0,  .26, .10), (.36 * sc, .12 * sc, .08 * sc), rot=(18, 0, 0),
         chamfer=.02 * sc, level=1)

    # Sharp Angular Knight Faceguard & Blazing Cyan V-Visor Eyes!
    slab(head, BONE, hp(0, -.20, .13), (.24 * sc, .20 * sc, .20 * sc), rot=(16, 0, 0),
         chamfer=.05 * sc, taper=(.48, .72))
    slab(head, DARK, hp(0, -.265, .11), (.045 * sc, .06 * sc, .12 * sc), rot=(16, 0, 0), level=1)
    for s in (-1, 1):
        p_e0 = Vector(hp(s * .018, -.245, .260))
        p_e1 = Vector(hp(s * .182, -.190, .318))
        v_e = p_e1 - p_e0
        e_e3 = v_e.normalized()
        e_e1 = Vector((0.0, -1.0, 0.0))
        e_e2 = e_e3.cross(e_e1).normalized()
        if e_e2.z < 0:
            e_e2 = -e_e2
            e_e1 = -e_e1
        oriented_prism(head, LAMP, (p_e0 + p_e1) * .5, e_e1, e_e2, e_e3,
                       [(-v_e.length * .50, .046 * sc, .044 * sc),
                        ( v_e.length * .50, .030 * sc, .012 * sc)], chamfer_ratio=.14)
        slab(head, BONE, hp(s * .145, -.145, .18), (.145 * sc, .22 * sc, .20 * sc),
             rot=(12, -s * 12, -s * 26), chamfer=.045 * sc, taper=(.72, .82))
        head.rod(DARK,   hp(s * .215, .02, .30), hp(s * .272, .02, .30), .092 * sc, 12, .084 * sc)
        head.rod(SILVER, hp(s * .252, .02, .30), hp(s * .288, .02, .30), .064 * sc, 10, .058 * sc, level=1)

        # Iconic Twin Swept-Upward Silver-White Temple Wing-Fins (Hero & Detail Art!)
        w0 = Vector(hp(s * .20, -.04, .34))
        w1 = Vector(hp(s * .34,  .06, .58))
        w2 = Vector(hp(s * .42,  .18, .76))
        for wa, wb, ra, rb in ((w0, w1, .056, .040), (w1, w2, .040, .010)):
            head.rod(BONE, tuple(wa), tuple(wb), ra * sc, 6, rb * sc)
            head.rod(SILVER, tuple(wa + Vector((0, -.02 * sc, -.01 * sc))),
                     tuple(wb + Vector((0, -.01 * sc, -.01 * sc))), ra * .55 * sc, 5, rb * .55 * sc, level=1)

    # 2. SIGNATURE TALL CURVED CENTRAL HORN-CREST FIN RISING FROM FOREHEAD (z ~ 4.82m!)
    slab(head, SILVER, hp(0, -.235, .36), (.15 * sc, .10 * sc, .24 * sc), rot=(-14, 0, 0),
         chamfer=.03 * sc, taper=(.38, .70))
    # Sculpted curved blade fin sweeping back from forehead over crown
    c0 = Vector(hp(0, -.16, .48))
    c1 = Vector(hp(0, -.08, .76))
    c2 = Vector(hp(0,  .04, .98))
    for ca, cb, wa, wb, da, db in ((c0, c1, .085, .062, .22, .16), (c1, c2, .062, .014, .16, .025)):
        vc = cb - ca
        ec3 = vc.normalized()
        ec1 = Vector((1.0, 0.0, 0.0))
        ec2 = ec3.cross(ec1).normalized()
        oriented_prism(head, BONE, (ca + cb) * .5, ec1, ec2, ec3,
                       [(-vc.length * .50 - .01 * sc, wa * sc, da * sc),
                        ( vc.length * .50,            wb * sc, db * sc)], chamfer_ratio=.16)
    head.rod(SILVER, tuple(c0 + Vector((0, -.06 * sc, 0))), tuple(c2), .018 * sc, 5, .006 * sc, level=1)

    waves(head, 'idle_loop', 'rz', 4.5)
    return head


def build_giong_torso_core(m, torso, z_waist=2.46, y_off=0.0, sc=1.0, jet_flare_clips=None):
    """Build Thánh Gióng's Heroic Cuirass, Đông Sơn Lạc-Bird Engravings & Twin Shoulder Jetpacks!"""
    def tp(dx, dy, dz):
        return (dx * sc, y_off + dy * sc, z_waist + dz * sc)

    slab(torso, DARK, tp(0, 0, .28), (.82 * sc, .60 * sc, .58 * sc), chamfer=.09 * sc)
    for k in range(3):
        slab(torso, BONE, tp(0, -.28, .10 + k * .14),
             ((.46 + k * .08) * sc, .18 * sc, .11 * sc), chamfer=.035 * sc, level=1)
    slab(torso, DARK, tp(0, .02, .92), (1.40 * sc, .92 * sc, .88 * sc), chamfer=.17 * sc)
    slab(torso, BONE, tp(0, -.04, .96), (1.54 * sc, .98 * sc, .92 * sc),
         chamfer=.20 * sc, taper=(1.12, .92))
    slab(torso, TEAM, tp(0, -.02, 1.38), (1.30 * sc, .84 * sc, .22 * sc), chamfer=.11 * sc, level=1)
    slab(torso, BONE, tp(0, -.02, 1.44), (.74 * sc, .62 * sc, .16 * sc),
         chamfer=.09 * sc, taper=(.84, .88))

    for s in (-1, 1):
        slab(torso, BONE, tp(s * .48, -.42, 1.00), (.56 * sc, .28 * sc, .50 * sc),
             rot=(-8, -s * 12, -s * 14), chamfer=.09 * sc)
        # Signature Đông Sơn Golden Lạc-Bird Wing Engravings flanking the chest core!
        slab(torso, SILVER, tp(s * .42, -.52, 1.08), (.38 * sc, .048 * sc, .065 * sc),
             rot=(0, -s * 22, -s * 14), chamfer=.012 * sc, level=1)
        slab(torso, SILVER, tp(s * .40, -.52, .88), (.34 * sc, .048 * sc, .052 * sc),
             rot=(0, s * 16, -s * 14), chamfer=.012 * sc, level=1)
        torso.rod(DARK, tp(s * .56, 0, 1.12), tp(s * .98, 0, 1.12), .19 * sc, 12, .17 * sc)

    # Glowing Cyan Chest Reactor Core
    torso.rod(DARK,   tp(0, -.45, .96), tp(0, -.58, .96), .29 * sc, 16, .27 * sc)
    torso.rod(SILVER, tp(0, -.49, .96), tp(0, -.60, .96), .25 * sc, 16, .23 * sc)
    orb(torso, LAMP,  tp(0, -.59, .96), .19 * sc, 14)

    # Rear Armored Thruster Backpack + TWIN MASSIVE ANGLED SHOULDER JET-BOOSTER PODS ('JetPodL/R')!
    slab(torso, BONE,   tp(0, .62, .94), (1.00 * sc, .50 * sc, .96 * sc),
         chamfer=.13 * sc, taper=(.88, .92))
    slab(torso, SILVER, tp(0, .86, 1.08), (.48 * sc, .09 * sc, .36 * sc), chamfer=.04 * sc, level=1)
    for s, jtag in ((-1, 'R'), (1, 'L')):
        # Lower inner booster exhausts
        torso.rod(DARK, tp(s * .28, .66, .58), tp(s * .34, .92, .24), .19 * sc, 10, .15 * sc)
        torso.rod(LAMP, tp(s * .33, .90, .28), tp(s * .35, .94, .20), .09 * sc, 8, .072 * sc, level=0)
        # Heavy angled swing-mount + Giant Outer Shoulder Jet-Booster Pod (Hero & Back Views!)
        torso.rod(DARK, tp(s * .46, .62, 1.16), tp(s * .84, .76, 1.38), .13 * sc, 10, .12 * sc)
        build_jet_booster_pod(
            m, torso, 'JetPod' + jtag,
            p_mount=tp(s * .86, .76, 1.34),
            dir_exhaust=(s * .24, .54, -.81),
            sc=.96 * sc,
            flare_clips=jet_flare_clips,
        )


def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for downward arm segments."""
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_giong_pauldron(arm, sh_c, side_s=1, sc=1.0):
    """Build Thánh Gióng's Broad Curved Heroic Pauldron with Đông Sơn Golden Lạc-Bird Trim!"""
    sx, sy, sz = sh_c
    orb(arm, DARK, (sx, sy, sz), .21 * sc, 12)
    orb(arm, BONE, (sx + side_s * .16 * sc, sy, sz + .06 * sc), .35 * sc, 14)
    slab(arm, BONE,   (sx + side_s * .28 * sc, sy, sz + .06 * sc),
         (.64 * sc, .80 * sc, .44 * sc), rot=(0, -side_s * 24, 0), chamfer=.14 * sc, taper=(.86, .90))
    slab(arm, SILVER, (sx + side_s * .36 * sc, sy, sz - .08 * sc),
         (.62 * sc, .82 * sc, .10 * sc), rot=(0, -side_s * 30, 0), chamfer=.035 * sc)
    slab(arm, SILVER, (sx + side_s * .06 * sc, sy, sz + .24 * sc),
         (.24 * sc, .78 * sc, .18 * sc), rot=(0, -side_s * 14, 0), chamfer=.05 * sc, level=1)
    # Embossed Golden Lạc-Bird chevron motif on outer shoulder plate
    slab(arm, SILVER, (sx + side_s * .44 * sc, sy - .06 * sc, sz + .16 * sc),
         (.08 * sc, .38 * sc, .08 * sc), rot=(0, -side_s * 24, 0), chamfer=.02 * sc, level=1)
    arm.rod(DARK,   (sx, sy - .36 * sc, sz - .08 * sc), (sx, sy - .46 * sc, sz - .08 * sc),
            .17 * sc, 12, .155 * sc)
    arm.rod(SILVER, (sx, sy - .40 * sc, sz - .08 * sc), (sx, sy - .48 * sc, sz - .08 * sc),
            .115 * sc, 10, .105 * sc, level=1)


def build_giong_arm_segments(arm, p_sh, p_elb, p_wrs, side_s, sc=1.0, heavy_shield_gauntlet=False):
    """Build Heroic Armored Bicep, Elbow Drum & Cyan-Lit Forearm Vambrace (Shielded on Left!)."""
    l_ua = (p_elb - p_sh).length
    e_ux, e_ufwd, e_ua, e_uout = build_arm_basis(p_sh, p_elb, side_s)
    arm.rod(DARK, tuple(p_sh), tuple(p_elb), .13 * sc, 10, .12 * sc)
    oriented_prism(arm, BONE, (p_sh + p_elb) * .5 + e_uout * (.02 * sc), e_ux, e_ufwd, e_ua,
                   [(-l_ua * .36, .34 * sc, .36 * sc), (l_ua * .34, .30 * sc, .32 * sc)],
                   chamfer_ratio=.18)

    arm.rod(DARK, (p_elb.x - .17 * sc, p_elb.y, p_elb.z),
            (p_elb.x + .17 * sc, p_elb.y, p_elb.z), .165 * sc, 12, .165 * sc)
    arm.rod(SILVER, (p_elb.x - .20 * sc, p_elb.y, p_elb.z),
            (p_elb.x + .20 * sc, p_elb.y, p_elb.z), .088 * sc, 10, .088 * sc, level=1)

    l_fa = (p_wrs - p_elb).length
    e_fx, e_ffwd, e_fa, e_fout = build_arm_basis(p_elb, p_wrs, side_s)
    arm.rod(DARK, tuple(p_elb), tuple(p_wrs), .12 * sc, 10, .105 * sc)
    p_fa_mid = (p_elb + p_wrs) * .5
    oriented_prism(arm, BONE, p_fa_mid, e_fx, e_ffwd, e_fa,
                   [(-l_fa * .38, .35 * sc, .37 * sc), (l_fa * .38, .29 * sc, .31 * sc)],
                   chamfer_ratio=.18)
    if heavy_shield_gauntlet:
        # Signature Heavy Cybernetic Left Forearm Bracer-Shield with Glowing Cyan Slits (Detail Art!)
        oriented_prism(arm, BONE, p_fa_mid + e_fout * (.19 * sc), e_fx, e_ffwd, e_fa,
                       [(-l_fa * .46, .16 * sc, .36 * sc), (l_fa * .40, .12 * sc, .28 * sc)],
                       chamfer_ratio=.16)
        oriented_prism(arm, LAMP, p_fa_mid + e_fout * (.26 * sc), e_fx, e_ffwd, e_fa,
                       [(-l_fa * .28, .035 * sc, .10 * sc), (l_fa * .24, .030 * sc, .08 * sc)],
                       chamfer_ratio=.08, level=0)
    else:
        oriented_prism(arm, LAMP, p_fa_mid + e_fout * (.19 * sc), e_fx, e_ffwd, e_fa,
                       [(-l_fa * .20, .032 * sc, .075 * sc), (l_fa * .20, .028 * sc, .068 * sc)],
                       chamfer_ratio=.08, level=0)
    oriented_prism(arm, SILVER, p_wrs - e_fa * (.05 * sc), e_fx, e_ffwd, e_fa,
                   [(-.045 * sc, .32 * sc, .34 * sc), (.045 * sc, .28 * sc, .30 * sc)],
                   chamfer_ratio=.16)
    return e_fx, e_ffwd, e_fa, e_fout


def build_sculpted_fist(part, hx, hy, hz, side_s=-1, sc=1.0):
    """Build a sculpted heavy armored hero fist gripping the bamboo spear or rein."""
    slab(part, DARK, (hx + side_s * .038 * sc, hy + .016 * sc, hz),
         (.076 * sc, .136 * sc, .156 * sc), chamfer=.026 * sc)
    slab(part, BONE, (hx + side_s * .066 * sc, hy + .018 * sc, hz + .01 * sc),
         (.046 * sc, .122 * sc, .136 * sc), chamfer=.020 * sc)
    for k in range(4):
        fz = hz + (-.054 + k * .036) * sc
        slab(part, DARK, (hx, hy - .056 * sc, fz), (.130 * sc, .046 * sc, .029 * sc), chamfer=.008 * sc)
        slab(part, STEEL, (hx - side_s * .046 * sc, hy - .014 * sc, fz),
             (.040 * sc, .084 * sc, .025 * sc), chamfer=.006 * sc, level=1)
    slab(part, DARK, (hx - side_s * .034 * sc, hy - .036 * sc, hz + .068 * sc),
         (.096 * sc, .056 * sc, .034 * sc), rot=(0, side_s * 16, 0), chamfer=.009 * sc)
    slab(part, BONE, (hx + side_s * .016 * sc, hy - .048 * sc, hz + .072 * sc),
         (.050 * sc, .032 * sc, .028 * sc), rot=(0, side_s * 16, 0), chamfer=.007 * sc, level=1)


# ---------------------------------------------------------------------------
# 1. Human-Form Thánh Gióng Legs, Royal-Blue Tabard & Heavy Iron Greaves
# ---------------------------------------------------------------------------

def build_giong_legs(m, pelvis):
    """Build Thánh Gióng's heroic hip tassets, royal-blue tabard & heavy armored boots."""
    slab(pelvis, DARK, (0.0, 0.0, 2.26), (.94, .66, .42), chamfer=.10)
    slab(pelvis, BONE, (0.0, -.26, 2.24), (.46, .34, .44), chamfer=.09, taper=(.74, .82))
    slab(pelvis, SILVER, (0.0, -.37, 2.34), (.44, .14, .12), chamfer=.03, level=1)

    tab_f = m.part('FrontTabard', pelvis, (0.0, -.34, 2.18))
    slab(tab_f, TEAM,   (0.0, -.36, 1.72), (.38, .065, .88), rot=(-9, 0, 0),
         chamfer=.03, taper=(.66, .86))
    slab(tab_f, BONE,   (0.0, -.385, 1.88), (.24, .06, .48), rot=(-9, 0, 0),
         chamfer=.025, taper=(.68, .86), level=1)
    slab(tab_f, SILVER, (0.0, -.39, 1.32), (.28, .07, .10), rot=(-9, 0, 0), chamfer=.02, level=1)
    waves(tab_f, 'move_loop', 'rx', -10.0, cycles=2)
    tab_f.motion('fold', 'rx', [(0.00, 0.0), (.72, -26.0), (1.00, -26.0)])
    tab_f.motion('deploy', 'rx', [(0.00, -26.0), (.72, 0.0), (1.00, 0.0)])

    tab_b = m.part('BackTabard', pelvis, (0.0, .34, 2.18))
    slab(tab_b, TEAM,   (0.0, .42, 1.76), (.66, .09, .84), rot=(12, 0, 0),
         chamfer=.04, taper=(1.12, .88))
    slab(tab_b, SILVER, (0.0, .46, 1.38), (.70, .095, .07), rot=(12, 0, 0), chamfer=.02, level=1)
    waves(tab_b, 'move_loop', 'rx', 8.0, cycles=2)

    for s in (-1, 1):
        slab(pelvis, BONE,   (s * .60, -.02, 2.08), (.22, .66, .66),
             rot=(0, -s * 22, 0), chamfer=.08, taper=(.84, .88))
        slab(pelvis, TEAM,   (s * .68, -.02, 1.78), (.15, .64, .18),
             rot=(0, -s * 22, 0), chamfer=.03)
        slab(pelvis, SILVER, (s * .66, -.02, 2.34), (.15, .58, .10),
             rot=(0, -s * 22, 0), chamfer=.03, level=1)

    for s, label, phase in ((-1, 'R', 0.0), (1, 'L', .5)):
        hx, kx, fx = s * .50, s * .58, s * .66

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.16))
        hip.rod(DARK, (hx, 0.0, 2.16), (kx, -.04, 1.24), .22, 10, .20)
        p_th = Vector(((hx + kx) * .5, -.02, 1.70))
        slab(hip, BONE, (p_th.x + s * .02, -.04, 1.72), (.52, .60, .90),
             rot=(2, -s * 5, 0), chamfer=.13, taper=(.84, .88))
        slab(hip, SILVER, (p_th.x + s * .24, -.02, 1.70), (.12, .36, .50),
             rot=(2, -s * 5, 0), chamfer=.03, level=1)

        knee = m.part('Knee' + label, hip, (kx, -.04, 1.24))
        knee.rod(DARK, (kx - .22, -.02, 1.24), (kx + .22, -.02, 1.24), .21, 10, .21)
        slab(knee, BONE,   (kx, -.30, 1.26), (.42, .26, .48), chamfer=.08, taper=(.72, .84))
        slab(knee, SILVER, (kx, -.36, 1.10), (.32, .12, .14), chamfer=.03, level=1)

        knee.rod(DARK, (kx, 0.0, 1.20), (fx, .02, .24), .21, 10, .18)
        p_sh = Vector(((kx + fx) * .5, -.01, .72))
        slab(knee, BONE,   (p_sh.x + s * .02, -.02, .72), (.50, .58, .90),
             rot=(-2, -s * 4, 0), chamfer=.12, taper=(.82, .86))
        slab(knee, SILVER, (p_sh.x, -.28, .86), (.22, .08, .28), chamfer=.03, level=1)
        slab(knee, BONE,   (fx, -.02, .34), (.56, .58, .22), chamfer=.07, taper=(1.06, 1.06), level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .24))
        f_yaw = -s * 10.0
        slab(foot, BONE, (fx, -.06, .18), (.50, .64, .24), rot=(0, 0, f_yaw), chamfer=.07)
        slab(foot, TEAM, (fx, -.34, .14), (.42, .34, .16), rot=(0, 0, f_yaw), chamfer=.05, taper=(.76, .84))
        slab(foot, DARK, (fx, .20, .10),  (.42, .36, .20), rot=(0, 0, f_yaw), chamfer=.04)
        slab(foot, DARK, (fx, -.38, .07), (.46, .34, .14), rot=(0, 0, f_yaw), chamfer=.04, level=1)

        if phase == 0.0:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, -24), (.50, 0), (.75, 22), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 22), (.50, 8), (.75, 34), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, 4), (.50, -4), (.75, -16), (1, -4)])
        else:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, 22), (.50, 0), (.75, -24), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 34), (.50, 8), (.75, 22), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, -16), (.50, -4), (.75, 4), (1, -4)])

        # SKILL 2 (Thiết Giáp Chấn Địa): Boost-leap tuck (t=0.22) -> seismic ground-slam brace!
        hip.motion('skill_2', 'rx', [(0.00, 0.0), (.22, -26.0), (.46, -22.0), (.80, -18.0), (1.00, 0.0)])
        knee.motion('skill_2', 'rx', [(0.00, 0.0), (.22, 52.0), (.46, 42.0), (.80, 34.0), (1.00, 0.0)])
        foot.motion('skill_2', 'rx', [(0.00, 0.0), (.22, -16.0), (.46, -20.0), (.80, -16.0), (1.00, 0.0)])

        hip.motion('fold', 'rx', [(0.00, 0.0), (.18, -14.0), (.72, -68.0), (1.00, -68.0)])
        knee.motion('fold', 'rx', [(0.00, 0.0), (.18, 26.0), (.72, 118.0), (1.00, 118.0)])
        foot.motion('fold', 'rx', [(0.00, 0.0), (.18, -12.0), (.72, -50.0), (1.00, -50.0)])

        hip.motion('deploy', 'rx', [(0.00, -68.0), (.22, -64.0), (.76, -4.0), (1.00, 0.0)])
        knee.motion('deploy', 'rx', [(0.00, 118.0), (.22, 112.0), (.76, 8.0), (1.00, 0.0)])
        foot.motion('deploy', 'rx', [(0.00, -50.0), (.22, -48.0), (.76, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Human-Form Upper Body: Twin Jetpacks, Iron Bamboo Spear & Heavy Bracer
# ---------------------------------------------------------------------------

def build_giong_upper_body(m, pelvis):
    """Build Torso, Heroic Helmet, Twin Shoulder Jetpacks, Iron Bamboo Spear & Left Bracer."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.46))

    jet_flares = [
        ('skill_1', 'rx', [(0.00, 0.0), (.22, 18.0), (.56, 24.0), (1.00, 0.0)]),
        ('skill_2', 'rx', [(0.00, 0.0), (.22, -22.0), (.46, 26.0), (1.00, 0.0)]),
    ]
    build_giong_torso_core(m, torso, z_waist=2.46, y_off=0.0, sc=1.0, jet_flare_clips=jet_flares)

    head = build_giong_helmet(m, torso, z_base=3.86, y_off=0.0, sc=1.0)
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])

    # RIGHT ARM (-X) + LẠC-BIRD PAULDRON + IRON-BAMBOO PLASMA SPEAR ('BambooSpearPivot')!
    sh_r = (-1.00, 0.0, 3.64)
    arm_r = m.part('ArmR', torso, sh_r)
    build_giong_pauldron(arm_r, sh_r, side_s=-1, sc=1.0)

    p_sh_r  = Vector((-1.04, 0.0, 3.54))
    p_elb_r = Vector((-1.26, .04, 2.94))
    p_wrs_r = Vector((-1.42, -.38, 2.48))
    build_giong_arm_segments(arm_r, p_sh_r, p_elb_r, p_wrs_r, side_s=-1, sc=1.0)

    gx, gy, gz = p_wrs_r.x, p_wrs_r.y, p_wrs_r.z
    build_sculpted_fist(arm_r, gx, gy, gz, side_s=-1, sc=1.0)

    sp_piv = m.part('BambooSpearPivot', arm_r, (gx, gy, gz))
    sp_sld = m.part('BambooSpearSlide', sp_piv, (gx, gy, gz))
    p_sp_tip, p_sp_mid = build_iron_bamboo_spear(
        sp_sld, Vector((gx, gy, gz)), Vector((0.0, 0.0, 1.0)),
        edge_hint=(-.38, -.92, 0.0), l_below=2.42, l_above=2.82, sc=1.0
    )

    m.part('BambooSpearTip', sp_sld, tuple(p_sp_tip))
    m.part('BambooSweepOrigin', sp_sld, tuple(p_sp_mid))
    m.part('BambooButtOrigin', sp_sld, (gx, gy, .08))
    m.part('GroundMuzzle', sp_sld, tuple(p_sp_tip))
    m.part('AirMuzzle', torso, (0.0, -.80, 4.10))

    # LEFT ARM (+X) + LẠC-BIRD PAULDRON + HEAVY CYBERNETIC SHIELD-BRACER!
    sh_l = (1.00, 0.0, 3.64)
    arm_l = m.part('ArmL', torso, sh_l)
    build_giong_pauldron(arm_l, sh_l, side_s=1, sc=1.0)

    p_sh_l  = Vector((1.04, 0.0, 3.54))
    p_elb_l = Vector((1.24, -.04, 2.92))
    p_wrs_l = Vector((1.36, -.24, 2.38))
    build_giong_arm_segments(arm_l, p_sh_l, p_elb_l, p_wrs_l, side_s=1, sc=1.0,
                             heavy_shield_gauntlet=True)
    build_sculpted_fist(arm_l, p_wrs_l.x, p_wrs_l.y, p_wrs_l.z, side_s=1, sc=1.0)

    # --- Iron Hero Combat, 160° Bamboo Sweep, Ground Slam & Transform Animations ---
    waves(arm_r, 'idle_loop', 'rx', 1.5)
    waves(sp_piv, 'idle_loop', 'rx', -1.5)
    waves(arm_l, 'idle_loop', 'rx', -1.8)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 8), (.50, 0), (.75, -8), (1, 0)])
    sp_piv.motion('move_loop', 'rx', [(0, 0), (.25, -8), (.50, 0), (.75, 8), (1, 0)])
    sp_sld.motion('move_loop', 'z', [(0, .14), (.50, .16), (1, .14)])
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -12), (.50, 0), (.75, 12), (1, 0)])

    # BASIC GROUND ATTACK: Crisp sweeping bamboo spear strike across -Y
    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -62.0), (.52, -34.0), (.82, -12.0), (1.00, 0.0)])
    arm_r.motion('fire_ground', 'rz', [(0.00, 0.0), (.22, -40.0), (.52, 56.0), (.82, 18.0), (1.00, 0.0)])
    sp_piv.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, 42.0), (.52, 118.0), (.82, 46.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.24, -44.0), (.74, -32.0), (1.00, 0.0)])

    # BASIC AIR ATTACK: Upward plasma spear lance wave
    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -88.0), (.62, -56.0), (1.00, 0.0)])
    sp_piv.motion('fire_air', 'rx', [(0.00, 0.0), (.20, 68.0), (.62, 42.0), (1.00, 0.0)])
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -64.0), (.74, -52.0), (1.00, 0.0)])

    # SKILL 1 — TRÚC THIẾT QUÉT NGANG (giong_truc_thiet_quet_ngang):
    # Massive 160° horizontal sweeping iron-bamboo spear arc + torso power twist!
    arm_r.motion('skill_1', 'rx', [
        (0.00, 0.0), (.24, -50.0), (.32, -52.0), (.56, -42.0), (.82, -18.0), (1.00, 0.0),
    ])
    arm_r.motion('skill_1', 'rz', [
        (0.00, 0.0), (.24, -68.0), (.32, -70.0), (.56, 82.0), (.82, 46.0), (1.00, 0.0),
    ])
    sp_piv.motion('skill_1', 'rx', [
        (0.00, 0.0), (.24, 72.0), (.32, 76.0), (.56, 124.0), (.82, 62.0), (1.00, 0.0),
    ])
    sp_sld.motion('skill_1', 'z', [(0.00, 0.0), (.24, .30), (.56, .54), (1.00, 0.0)])
    torso.motion('skill_1', 'rz', [(0.00, 0.0), (.24, -26.0), (.56, 36.0), (.82, 16.0), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.24, -56.0), (.78, -44.0), (1.00, 0.0)])

    # SKILL 2 — THIẾT GIÁP CHẤN ĐỊA (giong_thiet_giap_chan_dia):
    # Jet-assisted hop lift (t=0.22) -> THUNDEROUS Iron-Bamboo & Armored Stomp Ground Slam (t=0.46)!
    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.22, -46.0), (.46, 10.0), (.80, 10.0), (1.00, 0.0)])
    sp_piv.motion('skill_2', 'rx', [(0.00, 0.0), (.22, 46.0), (.46, -10.0), (.80, -10.0), (1.00, 0.0)])
    sp_sld.motion('skill_2', 'z', [(0.00, 0.0), (.22, .52), (.46, .16), (.80, .16), (1.00, 0.0)])
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.22, -62.0), (.46, -24.0), (.80, -24.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'ry', [(0.00, 0.0), (.22, -24.0), (.46, -38.0), (.80, -34.0), (1.00, 0.0)])

    # FULL TRANSFORM: Compact hero crouch ('fold') — spear slides cleanly UP +1.04m!
    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -6.0), (.78, -14.0), (1.00, -14.0)])
    sp_piv.motion('fold', 'rx', [(0.00, 0.0), (.22, 6.0), (.78, 14.0), (1.00, 14.0)])
    sp_sld.motion('fold', 'z', [(0.00, 0.0), (.18, .18), (.72, 1.04), (1.00, 1.04)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -16.0), (.78, -48.0), (1.00, -48.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -14.0), (.24, -12.0), (.78, -2.0), (1.00, 0.0)])
    sp_piv.motion('deploy', 'rx', [(0.00, 14.0), (.24, 12.0), (.78, 2.0), (1.00, 0.0)])
    sp_sld.motion('deploy', 'z', [(0.00, 1.04), (.22, .98), (.76, .02), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -48.0), (.24, -42.0), (.78, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Thánh Gióng (Human Titan) Assembly
# ---------------------------------------------------------------------------

def build_thanh_giong_titan(lod):
    m = Model('ThanhGiongTitan', 103, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.26))

    build_giong_legs(m, pelvis)
    build_giong_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .028)
    waves(pelvis, 'move_loop', 'z', .056, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.24, .06), (.56, -.12), (1.00, 0.0)])
    # Skill 2: Jet-boosted hop (+0.32m) -> thunderous seismic ground-slam (-0.24m)!
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.22, .32), (.46, -.24), (.80, -.20), (1.00, 0.0)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.18), (.72, -1.06), (1.00, -1.06)])
    pelvis.motion('deploy', 'z', [(0.00, -1.06), (.22, -1.00), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='thanh_giong',
        build_fn=build_thanh_giong_titan,
        theme=GIONG_THEME,
        accent_cfg=GIONG_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )