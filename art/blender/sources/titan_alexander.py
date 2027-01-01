"""Standalone Historical Titan: 12. Alexander — Macedonian Conqueror Titan.
Strictly aligned to '12. ALEXANDER (MACEDONIAN CONQUEROR TITAN)' hero & 3-view turnaround sheet.
Signature Macedonian Conqueror Design, Long Sarissa & 16-Ray Vergina Sun Shield:
  - Colossal Macedonian Sarissa Plasma Spear ('ArmR' -> 'SarissaPivot' -> 'SarissaSlide',
    ~5.42m total height):
      * Sculpted 5-finger right gauntlet permanently anchored to 'ArmR' (NEVER detaches!).
      * 'SarissaSlide' glides collinearly along the shaft during 'skill_1' (Sarissa Thrust)
        for a massive piercing forward lunge, and slides up during 'fold'/'deploy' so the
        glowing crystal butt-spike rests cleanly above z = 0.04m with zero ground clipping!
      * Features ornate twin winged guard-flanges, glowing cyan circular conduit loop at the
        spear neck, razor translucent cyan plasma spearhead & ribbed cyan energy grip rings.
  - Ultra-Crisp 16-Ray Circular Vergina Sun Shield ('ArmL' -> 'VerginaShieldPivot', 1.56m dia):
      * Deeply domed 24-sided Macedonian Aspis with antique-gold rim, royal-blue stud band
        (12 gold bosses), pearl-white recessed dish, central glowing cyan sun core, and
        16 alternating long & medium razor-sharp glowing cyan sunburst rays!
  - Lion-Crested Macedonian Corinthian Helmet, Greek Muscle Cuirass, Gold Pteruges, Twin
    Articulated Shoulder Railguns ('RailTurretL/R'), and Flowing 3-Panel Conqueror's Cape.
  - Dedicated Skill Clips:
      * 'skill_1' (alex_sarissa_thrust)     : Cocked stance -> massive piercing Sarissa lunge!
      * 'skill_2' (alex_macedonian_phalanx) : Locks Vergina Shield dead-ahead + rapid railgun fire!
      * 'fold' / 'deploy'                   : Deep conqueror crouch transform (zero floor clip).
Uses shared modules & Blender 5 exporter from unit_core.py.
Local -Y is forward, +Z is up. Blender 5, metres (~4.92m plume crest, ~5.42m Sarissa tip).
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

# Macedonian Conqueror palette: pearl white, royal Macedonian blue, antique gold (silver) & cyan
ALEX_THEME = {
    'ink': (.010, .015, .026),
    'dark': (.048, .064, .100),
    'steel': (.20, .26, .35),
    'silver': (.83, .69, .38),   # Rich antique Macedonian gold for rims, lion crest & pteruges
    'bone': (.90, .92, .96),
    'team': (.08, .33, .82),
    'lamp': (.18, .95, 1.0),
}
# 4th material slot: radiant translucent cyan plasma for Sarissa Spearhead & Vergina Sunburst!
ALEX_PLASMA = {
    'name': 'BS_AlexanderPlasma',
    'color': (.22, .94, 1.0),
    'metal': .06,
    'rough': .08,
    'alpha': .55,
    'emission': 3.6,
}
REF_IMAGE = 'Gemini_Generated_Image_96f94924ab494827 (1).png'

# Dedicated Titan skill clips matching alex_sarissa_thrust & alex_macedonian_phalanx
EXTRA_CLIPS = {
    'skill_1': (236, 44),   # Piercing horizontal Sarissa Spear thrust & shockwave!
    'skill_2': (288, 52),   # Vergina Shield Phalanx lock + twin shoulder railgun barrage!
}


# ---------------------------------------------------------------------------
# Reusable 16-Ray Vergina Sun Shield, Long Sarissa Spear & Shoulder Railguns
# ---------------------------------------------------------------------------

def build_vergina_sun_shield(part, cx, cy, cz, normal_dir, radius=.78, sc=1.0):
    """Build Alexander's Ultra-Crisp Domed Circular 16-Ray Vergina Sun Shield (Aspis)!
    Shared across Titan left arm, HQ Crown Monument & HQ Flank Discs.
    normal_dir points straight outward from the front embossed sunburst face!
    """
    c = Vector((cx, cy, cz))
    e_out = Vector(normal_dir).normalized()
    up_hint = Vector((0.0, 0.0, 1.0)) if abs(e_out.z) < .9 else Vector((0.0, -1.0, 0.0))
    e_lat = up_hint.cross(e_out).normalized()
    e_up  = e_out.cross(e_lat).normalized()  # Strictly right-handed: e_out × e_lat == +e_up!
    r = radius * sc

    def pt(d_out, d_lat=0.0, d_up=0.0):
        return tuple(c + e_out * (d_out * sc) + e_lat * (d_lat * sc) + e_up * (d_up * sc))

    # 1. Deeply Domed 24-Sided Macedonian Aspis Shell (layered gold rim -> blue stud band -> dish)
    part.rod(DARK,   pt(-.05), pt(.02), r * .97, 24, r * .99)
    part.rod(SILVER, pt(-.01), pt(.05), r * 1.00, 24, r * .97)           # Heavy beveled gold outer rim
    part.rod(DARK,   pt(.035), pt(.062), r * .92, 24, r * .91, level=1)  # Crisp shadow groove
    part.rod(TEAM,   pt(.050), pt(.082), r * .89, 24, r * .85)           # Macedonian royal-blue band
    part.rod(SILVER, pt(.072), pt(.104), r * .76, 24, r * .73)           # Inner raised antique-gold ring
    part.rod(DARK,   pt(.094), pt(.112), r * .71, 24, r * .70, level=1)  # Dark contrast rim
    part.rod(BONE,   pt(.100), pt(.132), r * .69, 24, r * .60)           # Domed pearl-white sunburst dish

    # 12 Crisp Antique-Gold Perimeter Studs around the Royal-Blue Rim Band (Detail bottom right!)
    for k in range(12):
        ang = k * (2 * pi / 12)
        p_st0 = c + e_out * (.066 * sc) + (e_lat * cos(ang) + e_up * sin(ang)) * (r * .83)
        p_st1 = p_st0 + e_out * (.036 * sc)
        part.rod(SILVER, tuple(p_st0), tuple(p_st1), .036 * sc, 8, .024 * sc, level=1)

    # 2. ICONIC 16-RAY STAR OF VERGINA (8 Long Primary Rays + 8 Medium Secondary Rays!)
    # Every ray is a crisp raised 3D faceted cyan plasma spear-point on a dark recessed bezel!
    for k in range(16):
        ang = k * (2 * pi / 16)
        is_major = (k % 2 == 0)
        u_ray = (e_lat * cos(ang) + e_up * sin(ang)).normalized()
        e_r3 = u_ray
        e_r1 = e_out
        e_r2 = e_r3.cross(e_r1).normalized()  # Strictly right-handed: e_r1 × e_r2 == +e_r3!

        r_start = r * .17
        r_end   = r * (.66 if is_major else .50)
        l_ray   = r_end - r_start
        w_base  = (.105 if is_major else .072) * sc
        p_rmid  = c + e_out * (.138 * sc) + u_ray * ((r_start + r_end) * .5)

        # Dark contrast outline backing so the 16 rays stay super crisp in Solid & Render views!
        oriented_prism(part, DARK, p_rmid - e_out * (.010 * sc), e_r1, e_r2, e_r3,
                       [(-l_ray * .50, .026 * sc, w_base * 1.18),
                        ( l_ray * .50, .010 * sc, .012 * sc)], chamfer_ratio=.12, level=1)
        # Translucent cyan plasma faceted ray body
        oriented_prism(part, ACCENT, p_rmid + e_out * (.010 * sc), e_r1, e_r2, e_r3,
                       [(-l_ray * .50, .032 * sc, w_base),
                        ( l_ray * .50, .012 * sc, .008 * sc)], chamfer_ratio=.14)
        # Blazing cyan central spine needle running straight to ray tip
        part.rod(LAMP,
                 tuple(c + e_out * (.148 * sc) + u_ray * (r_start * 1.05)),
                 tuple(c + e_out * (.142 * sc) + u_ray * (r_end * .96)),
                 (.016 if is_major else .011) * sc, 5, .005 * sc, level=0)

    # 3. Elevated Central Vergina Sun Boss (Gold Collar + Blazing Cyan Plasma Core!)
    part.rod(DARK,   pt(.120), pt(.165), r * .22, 16, r * .20)
    part.rod(SILVER, pt(.140), pt(.185), r * .19, 16, r * .17)
    part.rod(LAMP,   pt(.172), pt(.205), r * .135, 14, r * .115)
    orb(part, ACCENT, pt(.188), r * .130, 12, level=1)
    orb(part, LAMP,   pt(.195), r * .085, 10, level=0)


def build_sarissa_spear(part, p_grip, e_sp, blade_dir=(-1.0, 0.0, 0.0),
                        l_below=2.42, l_above=2.84, sc=1.0):
    """Build Alexander's Colossal Macedonian Sarissa Plasma Spear along unit vector e_sp.
    Includes cyan energy grip wraps, glowing neck plasma loop, winged steel guard, razor
    translucent cyan spearhead & glowing crystal sauroter butt-spike!
    Returns p_tip world Vector.
    """
    e3 = e_sp.normalized()
    raw_bl = Vector(blade_dir)
    e_bl = (raw_bl - raw_bl.dot(e3) * e3).normalized()
    e_flat = e_bl.cross(e3).normalized()  # Strictly right-handed: e_flat × e_bl == +e3!

    p_butt = p_grip - e3 * (l_below * sc)
    p_soc  = p_grip + e3 * ((l_above - 1.32) * sc)  # Ornate spear socket collar
    p_b0   = p_soc  + e3 * (.26 * sc)               # Base of razor plasma spearhead
    p_b1   = p_b0   + e3 * (.32 * sc)               # Widest spearhead shoulder
    p_tip  = p_grip + e3 * (l_above * sc)           # Needle razor tip!

    # 1. Long Reinforced Sarissa Pole Shaft + Cyan Energy Grip Rings + Crystal Butt-Spike!
    part.rod(DARK, tuple(p_butt + e3 * (.24 * sc)), tuple(p_soc + e3 * (.18 * sc)),
             .044 * sc, 10, .048 * sc)
    # Glowing cyan energy rings wrapped above & below the grip (matches Hero & Detail Art!)
    for s_off in (-.52, -.42, -.32, -.22, .22, .32, .42, .52, .62, .72):
        pr = p_grip + e3 * (s_off * sc)
        part.rod(LAMP, tuple(pr - e3 * (.020 * sc)), tuple(pr + e3 * (.020 * sc)),
                 .052 * sc, 8, .052 * sc, level=1)
    # Antique-gold shaft reinforcement bands
    for s_g in (-.98, -.16, .16, .88):
        pg = p_grip + e3 * (s_g * sc)
        part.rod(SILVER, tuple(pg - e3 * (.045 * sc)), tuple(pg + e3 * (.045 * sc)),
                 .060 * sc, 10, .060 * sc, level=1)
    # Lower Sauroter Counterweight Collar & Glowing Cyan Crystal Butt-Spike (z = 0.04m at rest!)
    part.rod(SILVER, tuple(p_butt + e3 * (.20 * sc)), tuple(p_butt + e3 * (.30 * sc)),
             .074 * sc, 8, .058 * sc)
    part.rod(ACCENT, tuple(p_butt), tuple(p_butt + e3 * (.22 * sc)), .010 * sc, 8, .062 * sc)
    part.rod(LAMP, tuple(p_butt + e3 * (.04 * sc)), tuple(p_butt + e3 * (.20 * sc)),
             .014 * sc, 6, .036 * sc, level=0)

    # 2. ORNATE SPEAR NECK, GLOWING CYAN CONDUIT LOOP & WINGED GUARD FLANGES (Detail Art!)
    p_loop_c = p_soc - e3 * (.14 * sc)
    part.rod(SILVER, tuple(p_soc - e3 * (.32 * sc)), tuple(p_soc + e3 * (.02 * sc)),
             .068 * sc, 10, .084 * sc)
    # Circular glowing cyan plasma energy ring looping around the neck of the Sarissa!
    n_lp = 12
    r_lp = .145 * sc
    for k in range(n_lp):
        a0 = k * (2 * pi / n_lp)
        a1 = (k + 1) * (2 * pi / n_lp)
        lp0 = p_loop_c + (e_bl * cos(a0) + e3 * sin(a0)) * r_lp
        lp1 = p_loop_c + (e_bl * cos(a1) + e3 * sin(a1)) * r_lp
        part.rod(LAMP, tuple(lp0), tuple(lp1), .022 * sc, 6, .022 * sc, level=1)

    # Sculpted steel spear socket & twin swept-upward barbed wing-guards flanking the blade root!
    oriented_prism(part, STEEL, p_soc + e3 * (.12 * sc), e_flat, e_bl, e3,
                   [(-.14 * sc, .11 * sc, .18 * sc), (.14 * sc, .09 * sc, .15 * sc)],
                   chamfer_ratio=.16)
    oriented_prism(part, LAMP, p_soc + e3 * (.14 * sc), e_flat, e_bl, e3,
                   [(-.09 * sc, .125 * sc, .062 * sc), (.09 * sc, .115 * sc, .054 * sc)],
                   chamfer_ratio=.12)
    for sw in (-1, 1):
        p_w0 = p_soc + e_bl * (sw * .08 * sc) + e3 * (.04 * sc)
        p_w1 = p_soc + e_bl * (sw * .26 * sc) + e3 * (.16 * sc)
        p_w2 = p_soc + e_bl * (sw * .22 * sc) + e3 * (.42 * sc)
        part.rod(SILVER, tuple(p_w0), tuple(p_w1), .046 * sc, 6, .040 * sc)
        part.rod(STEEL, tuple(p_w1), tuple(p_w2), .042 * sc, 6, .010 * sc)

    # 3. RAZOR-SHARP TRANSLUCENT CYAN PLASMA SARISSA SPEARHEAD (~1.06m tall!)
    l_lo = (p_b1 - p_b0).length
    l_hi = (p_tip - p_b1).length
    # Lower flaring blade belly
    oriented_prism(part, ACCENT, (p_b0 + p_b1) * .5, e_flat, e_bl, e3,
                   [(-l_lo * .50, .044 * sc, .14 * sc), (l_lo * .50, .040 * sc, .32 * sc)],
                   chamfer_ratio=.14)
    # Long tapering razor-sharp upper lance blade converging to needle point!
    oriented_prism(part, ACCENT, (p_b1 + p_tip) * .5, e_flat, e_bl, e3,
                   [(-l_hi * .50, .040 * sc, .32 * sc), (l_hi * .50, .008 * sc, .010 * sc)],
                   chamfer_ratio=.14)
    # Bright central steel-and-cyan fuller spine
    oriented_prism(part, STEEL, p_b0 + e3 * (.22 * sc), e_flat, e_bl, e3,
                   [(-.20 * sc, .058 * sc, .11 * sc), (.20 * sc, .036 * sc, .042 * sc)],
                   chamfer_ratio=.14, level=1)
    part.rod(LAMP, tuple(p_b0 + e3 * (.12 * sc)), tuple(p_tip), .020 * sc, 6, .006 * sc, level=1)
    # Blazing continuous cyan cutting edges running down BOTH edges of the spearhead!
    for se in (-1, 1):
        p_e0 = p_b0 + e_bl * (se * .07 * sc)
        p_e1 = p_b1 + e_bl * (se * .16 * sc)
        part.rod(LAMP, tuple(p_e0), tuple(p_e1), .013 * sc, 5, .013 * sc, level=0)
        part.rod(LAMP, tuple(p_e1), tuple(p_tip), .013 * sc, 5, .005 * sc, level=0)

    return p_tip


def build_shoulder_railgun_turret(m, parent, name, px, py, pz, side_s=1, sc=1.0):
    """Build one articulated Macedonian Shoulder Plasma Railgun Turret (Detail middle right!)."""
    tur = m.part(name, parent, (px, py, pz))
    # Rear dark-steel breech housing + gold gyro axle ring
    tur.rod(DARK, (px - .12 * sc, py + .14 * sc, pz), (px + .12 * sc, py + .14 * sc, pz),
            .15 * sc, 10, .15 * sc)
    tur.rod(SILVER, (px - .14 * sc, py + .14 * sc, pz), (px + .14 * sc, py + .14 * sc, pz),
            .08 * sc, 10, .08 * sc, level=1)
    slab(tur, STEEL, (px, py + .08 * sc, pz + .14 * sc), (.28 * sc, .62 * sc, .32 * sc),
         rot=(-16, 0, 0), chamfer=.06 * sc)
    # Twin parallel railgun accelerator rails framing 4 glowing cyan energy coil cells!
    for dz_r in (-.085, .085):
        slab(tur, DARK, (px, py - .36 * sc, pz + (.26 + dz_r) * sc),
             (.24 * sc, .66 * sc, .085 * sc), rot=(-16, 0, 0), chamfer=.025 * sc)
    for k in range(4):
        yc = py - .14 * sc - k * .13 * sc
        zc = pz + .20 * sc + k * .038 * sc
        slab(tur, LAMP, (px, yc, zc), (.26 * sc, .075 * sc, .090 * sc),
             rot=(-16, 0, 0), chamfer=.015 * sc, level=0)
    # Glowing plasma railgun bore muzzle
    tur.rod(LAMP, (px, py - .64 * sc, pz + .34 * sc), (px, py - .72 * sc, pz + .36 * sc),
            .065 * sc, 8, .052 * sc, level=0)
    m.part(f'{name}Muzzle', tur, (px, py - .76 * sc, pz + .38 * sc))
    return tur


def build_arm_basis(p_start, p_end, side_s):
    """Return guaranteed right-handed (e_x, e_fwd, e_len, e_out) for downward arm segments."""
    e_len = (p_end - p_start).normalized()
    raw_out = Vector((side_s, 0.0, 0.0))
    e_out = (raw_out - raw_out.dot(e_len) * e_len).normalized()
    e_fwd = (e_len.cross(e_out) * side_s).normalized()
    e_x = e_out * side_s
    return e_x, e_fwd, e_len, e_out


def build_sculpted_grip_hand(part, hx, hy, hz, side_s=-1):
    """Build a sculpted heavy armored fist gripping a vertical spear/shield handle at (hx, hy, hz)."""
    slab(part, DARK, (hx + side_s * .040, hy + .016, hz), (.078, .138, .158), chamfer=.026)
    slab(part, BONE, (hx + side_s * .068, hy + .018, hz + .01), (.048, .124, .138), chamfer=.020)
    for k in range(4):
        fz = hz - .054 + k * .036
        slab(part, DARK, (hx, hy - .058, fz), (.132, .048, .030), chamfer=.008)
        slab(part, STEEL, (hx - side_s * .048, hy - .014, fz), (.042, .086, .026),
             chamfer=.006, level=1)
    slab(part, DARK, (hx - side_s * .035, hy - .038, hz + .070), (.098, .058, .035),
         rot=(0, side_s * 16, 0), chamfer=.009)
    slab(part, BONE, (hx + side_s * .016, hy - .050, hz + .074), (.052, .034, .030),
         rot=(0, side_s * 16, 0), chamfer=.007, level=1)


# ---------------------------------------------------------------------------
# 1. Lion-Crested Macedonian Corinthian Helmet & 12-Blade Royal-Blue Plume
# ---------------------------------------------------------------------------

def build_alexander_helmet(m, torso):
    """Build Alexander's Lion-Crested Macedonian Corinthian Helmet & bold 12-blade blue plume."""
    head = m.part('Head', torso, (0.0, 0.0, 3.86))
    head.rod(DARK, (0.0, .01, 3.74), (0.0, .01, 4.02), .21, 10, .19)

    # 1. Deep Recessed Dark Corinthian T-Visor Core & Smooth Domed Pearl-White Helm Shell
    slab(head, INK, (0.0, -.07, 4.14), (.40, .38, .36), chamfer=.10)
    orb(head, BONE, (0.0, .03, 4.27), .262, 16)
    slab(head, BONE, (0.0, .20, 4.06), (.46, .26, .30), rot=(18, 0, 0),
         chamfer=.09, taper=(1.04, .88))
    slab(head, SILVER, (0.0, .26, 3.96), (.40, .12, .06), rot=(18, 0, 0), chamfer=.02, level=1)
    for s in (-1, 1):
        slab(head, BONE, (s * .212, -.01, 4.18), (.11, .34, .28),
             rot=(0, -s * 8, -s * 10), chamfer=.045)

    # 2. SCULPTED GILDED LION-FACE RELIEF EMBOSSED ON FOREHEAD BROW (matches all 3 art sheets!)
    # Sleek regal bas-relief lion brow crowning the T-visor — clean & heroic!
    slab(head, BONE, (0.0, -.21, 4.35), (.28, .18, .17), rot=(-14, 0, 0),
         chamfer=.055, taper=(.74, .84))
    slab(head, SILVER, (0.0, -.28, 4.30), (.11, .08, .085), rot=(-10, 0, 0),
         chamfer=.025, taper=(.44, .78), level=1)  # Sculpted relief lion snout/nose
    for s in (-1, 1):
        # Sculpted relief lion ears & arched gilded brow ridges curving over the T-visor!
        slab(head, BONE, (s * .14, -.19, 4.44), (.095, .09, .10),
             rot=(-14, -s * 16, -s * 14), chamfer=.03, level=1)
        slab(head, SILVER, (s * .11, -.25, 4.26), (.18, .08, .052),
             rot=(-10, s * 18, -s * 24), chamfer=.016)
    # Crisp central Corinthian nasal bar dividing the dark T-visor slit!
    slab(head, BONE, (0.0, -.272, 4.17), (.056, .10, .14), rot=(6, 0, 0),
         chamfer=.015, taper=(.50, .74))

    # 3. FIERCE SLANTED GLOWING CYAN V-EYES + SLEEK GILDED-TRIM CORINTHIAN CHEEK PLATES!
    for s in (-1, 1):
        p_e0 = Vector((s * .038, -.254, 4.168))
        p_e1 = Vector((s * .194, -.198, 4.228))
        v_e = p_e1 - p_e0
        e_e3 = v_e.normalized()
        e_e1 = Vector((0.0, -1.0, 0.0))
        e_e2 = e_e3.cross(e_e1).normalized()
        if e_e2.z < 0:
            e_e2 = -e_e2
            e_e1 = -e_e1
        oriented_prism(head, LAMP, (p_e0 + p_e1) * .5, e_e1, e_e2, e_e3,
                       [(-v_e.length * .50, .046, .042), (v_e.length * .50, .030, .012)],
                       chamfer_ratio=.14)

        p_ch_top = Vector((s * .162, -.164, 4.148))
        p_ch_bot = Vector((s * .124, -.210, 3.925))
        v_ch = p_ch_bot - p_ch_top
        e_c3 = v_ch.normalized()
        raw_cf = Vector((s * .44, -.90, 0.0)).normalized()
        e_c1 = (raw_cf - raw_cf.dot(e_c3) * e_c3).normalized()
        e_c2 = e_c3.cross(e_c1).normalized()
        oriented_prism(head, BONE, (p_ch_top + p_ch_bot) * .5, e_c1, e_c2, e_c3,
                       [(-v_ch.length * .52, .122, .172), (v_ch.length * .52, .106, .150)],
                       chamfer_ratio=.14)
        # Antique-gold Corinthian cheek-plate trim line
        slab(head, SILVER, (s * .152, -.205, 4.04), (.042, .055, .21),
             rot=(12, -s * 12, -s * 24), chamfer=.012, level=1)
        # Gilded ear axle bosses
        head.rod(DARK, (s * .218, .02, 4.18), (s * .272, .02, 4.18), .092, 12, .084)
        head.rod(SILVER, (s * .252, .02, 4.18), (s * .288, .02, 4.18), .068, 10, .062, level=1)

    # 4. ANTIQUE-GOLD CREST HOLDER & LUSH 12-BLADE ROYAL-BLUE HORSEHAIR MOHAWK CREST!
    slab(head, SILVER, (0.0, .03, 4.50), (.16, .54, .16), rot=(-8, 0, 0), chamfer=.045, taper=(.78, .86))
    c_cr = Vector((0.0, .04, 4.28))
    for k in range(12):
        frac = k / 11.0
        ang_d = -30.0 + frac * 118.0
        ar = radians(ang_d)
        u_r = Vector((0.0, sin(ar), cos(ar)))
        u_t = Vector((0.0, cos(ar), -sin(ar)))
        r_in = .24
        r_out = .72 - .08 * abs(frac - .34)
        p_mid = c_cr + u_r * ((r_in + r_out) * .5)
        l_rad = r_out - r_in
        w_b = .16 if k == 0 else .18
        w_t = .14 if k < 10 else .09
        oriented_prism(
            head, TEAM, p_mid, Vector((1.0, 0.0, 0.0)), u_t, u_r,
            [(-l_rad * .50, .165, w_b), (l_rad * .50, .125, w_t)],
            chamfer_ratio=.14,
        )

    waves(head, 'idle_loop', 'rz', 5.0)
    head.motion('fold', 'z', [(0.00, 0.0), (.24, 0.0), (.82, -.16), (1.00, -.16)])
    head.motion('deploy', 'z', [(0.00, -.16), (.22, -.14), (.78, .02), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 2. Greek Pteruges Skirt, Lion-Relief Knee Greaves & Conqueror Legs
# ---------------------------------------------------------------------------

def build_alexander_legs(m, pelvis):
    """Build Macedonian gilded pteruges waist skirt, lion-embossed knee greaves & heroic legs."""
    slab(pelvis, DARK, (0.0, 0.0, 2.26), (.94, .66, .42), chamfer=.10)
    slab(pelvis, BONE, (0.0, -.26, 2.24), (.46, .34, .44), chamfer=.09, taper=(.74, .82))
    # Iconic Antique-Gold Vergina Waist Belt Buckle!
    pelvis.rod(SILVER, (0.0, -.36, 2.34), (0.0, -.46, 2.34), .145, 14, .135)
    pelvis.rod(DARK, (0.0, -.42, 2.34), (0.0, -.48, 2.34), .092, 12, .088, level=1)
    pelvis.rod(SILVER, (0.0, -.45, 2.34), (0.0, -.49, 2.34), .048, 10, .044, level=1)

    # 1. Hanging Macedonian Royal-Blue & Gold Pteruges Strips (Front + Left/Right Hip Aprons!)
    pt_f = m.part('PterugesFront', pelvis, (0.0, -.34, 2.20))
    for dx_p, l_p in ((-.20, .64), (0.0, .74), (.20, .64)):
        slab(pt_f, TEAM, (dx_p, -.36, 2.16 - l_p * .5), (.155, .062, l_p),
             rot=(-8, 0, 0), chamfer=.024, taper=(.86, .88))
        slab(pt_f, SILVER, (dx_p, -.385, 2.16 - l_p * .92), (.145, .045, .068),
             rot=(-8, 0, 0), chamfer=.012, level=1)
    waves(pt_f, 'move_loop', 'rx', -10.0, cycles=2)
    pt_f.motion('fold', 'rx', [(0.00, 0.0), (.72, -26.0), (1.00, -26.0)])
    pt_f.motion('deploy', 'rx', [(0.00, -26.0), (.72, 0.0), (1.00, 0.0)])

    for s, tag in ((-1, 'L'), (1, 'R')):
        slab(pelvis, BONE, (s * .58, -.02, 2.14), (.22, .64, .56),
             rot=(0, -s * 20, 0), chamfer=.08, taper=(.84, .88))
        slab(pelvis, SILVER, (s * .64, -.02, 2.34), (.14, .56, .12),
             rot=(0, -s * 20, 0), chamfer=.03, level=1)
        for dy_p in (-.18, 0.0, .18):
            slab(pelvis, TEAM, (s * .68, dy_p, 1.72), (.072, .155, .52),
                 rot=(0, -s * 18, 0), chamfer=.02, level=1)
            slab(pelvis, SILVER, (s * .72, dy_p, 1.50), (.055, .145, .058),
                 rot=(0, -s * 18, 0), chamfer=.01, level=1)

    # 2. Athletic Macedonian Conqueror Legs with Lion-Embossed Gilded Knee Guards!
    for s, label, phase in ((-1, 'L', 0.0), (1, 'R', .5)):
        hx, kx, fx = s * .50, s * .58, s * .66

        hip = m.part('Hip' + label, pelvis, (hx, 0.0, 2.16))
        hip.rod(DARK, (hx, 0.0, 2.16), (kx, -.04, 1.24), .22, 10, .20)
        p_th = Vector(((hx + kx) * .5, -.02, 1.70))
        slab(hip, BONE, (p_th.x + s * .02, -.04, 1.72), (.52, .60, .90),
             rot=(2, -s * 5, 0), chamfer=.13, taper=(.84, .88))
        slab(hip, SILVER, (p_th.x + s * .24, -.02, 1.70), (.12, .36, .52),
             rot=(2, -s * 5, 0), chamfer=.03, level=1)

        knee = m.part('Knee' + label, hip, (kx, -.04, 1.24))
        knee.rod(DARK, (kx - .22, -.02, 1.24), (kx + .22, -.02, 1.24), .21, 10, .21)
        # Sculpted Lion-Face Relief Macedonian Knee Shield (matches Front & Hero Views!)
        slab(knee, SILVER, (kx, -.30, 1.26), (.42, .24, .50), chamfer=.08, taper=(.74, .84))
        slab(knee, BONE, (kx, -.36, 1.28), (.32, .16, .34), chamfer=.07, taper=(.78, .82))
        slab(knee, SILVER, (kx, -.42, 1.24), (.16, .08, .12), chamfer=.025, level=1)
        for sl in (-1, 1):
            slab(knee, DARK, (kx + sl * .08, -.42, 1.32), (.07, .04, .032),
                 rot=(0, sl * 16, 0), level=0)

        knee.rod(DARK, (kx, 0.0, 1.20), (fx, .02, .24), .21, 10, .18)
        p_sh = Vector(((kx + fx) * .5, -.01, .72))
        slab(knee, BONE, (p_sh.x + s * .02, -.02, .72), (.50, .58, .90),
             rot=(-2, -s * 4, 0), chamfer=.12, taper=(.82, .86))
        slab(knee, SILVER, (p_sh.x, -.28, .86), (.22, .08, .28), chamfer=.03, level=1)
        slab(knee, BONE, (fx, -.02, .34), (.56, .58, .22), chamfer=.07, taper=(1.06, 1.06), level=1)

        foot = m.part('Foot' + label, knee, (fx, 0.0, .24))
        f_yaw = -s * 10.0
        slab(foot, BONE, (fx, -.06, .18), (.50, .64, .24), rot=(0, 0, f_yaw), chamfer=.07)
        slab(foot, TEAM, (fx, -.34, .14), (.42, .34, .16), rot=(0, 0, f_yaw), chamfer=.05, taper=(.76, .84))
        slab(foot, DARK, (fx, .20, .10), (.42, .36, .20), rot=(0, 0, f_yaw), chamfer=.04)
        slab(foot, DARK, (fx, -.38, .07), (.46, .34, .14), rot=(0, 0, f_yaw), chamfer=.04, level=1)

        if phase == 0.0:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, -24), (.50, 0), (.75, 22), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 22), (.50, 8), (.75, 34), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, 4), (.50, -4), (.75, -16), (1, -4)])
        else:
            hip.motion('move_loop', 'rx', [(0, 0), (.25, 22), (.50, 0), (.75, -24), (1, 0)])
            knee.motion('move_loop', 'rx', [(0, 8), (.25, 34), (.50, 8), (.75, 22), (1, 8)])
            foot.motion('move_loop', 'rx', [(0, -4), (.25, -16), (.50, -4), (.75, 4), (1, -4)])

        # SKILL 1 (Sarissa Thrust): Wide braced forward spear-lunge stance!
        hip.motion('skill_1', 'rx', [(0.00, 0.0), (.22, 10.0), (.46, -24.0), (.78, -20.0), (1.00, 0.0)])
        knee.motion('skill_1', 'rx', [(0.00, 0.0), (.22, -6.0), (.46, 44.0), (.78, 36.0), (1.00, 0.0)])
        foot.motion('skill_1', 'rx', [(0.00, 0.0), (.22, -4.0), (.46, -20.0), (.78, -16.0), (1.00, 0.0)])

        # SKILL 2 (Macedonian Phalanx): Locked defensive shield-wall stance!
        hip.motion('skill_2', 'rx', [(0.00, 0.0), (.16, -18.0), (.84, -18.0), (1.00, 0.0)])
        knee.motion('skill_2', 'rx', [(0.00, 0.0), (.16, 34.0), (.84, 34.0), (1.00, 0.0)])
        foot.motion('skill_2', 'rx', [(0.00, 0.0), (.16, -16.0), (.84, -16.0), (1.00, 0.0)])

        hip.motion('fold', 'rx', [(0.00, 0.0), (.18, -14.0), (.72, -68.0), (1.00, -68.0)])
        knee.motion('fold', 'rx', [(0.00, 0.0), (.18, 26.0), (.72, 118.0), (1.00, 118.0)])
        foot.motion('fold', 'rx', [(0.00, 0.0), (.18, -12.0), (.72, -50.0), (1.00, -50.0)])

        hip.motion('deploy', 'rx', [(0.00, -68.0), (.22, -64.0), (.76, -4.0), (1.00, 0.0)])
        knee.motion('deploy', 'rx', [(0.00, 118.0), (.22, 112.0), (.76, 8.0), (1.00, 0.0)])
        foot.motion('deploy', 'rx', [(0.00, -50.0), (.22, -48.0), (.76, -4.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# 3. Upper Body: Muscle Cuirass, Cape, Railguns, Long Sarissa & Vergina Shield
# ---------------------------------------------------------------------------

def build_alexander_upper_body(m, pelvis):
    """Build Greek Muscle Cuirass, Flowing Cape, Twin Railguns, Long Sarissa & Vergina Shield."""
    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, 2.46))

    # 1. SCULPTED GREEK MUSCLE CUIRASS, GOLD CLAVICLE CLASPS & TWIN THRUSTER BACKPACK!
    slab(torso, DARK, (0.0, 0.0, 2.74), (.82, .60, .58), chamfer=.09)
    # Sculpted 6-pack armored Greek abdomen plates with antique-gold border lines!
    for k in range(3):
        for s in (-1, 1):
            slab(torso, BONE, (s * .16, -.28, 2.58 + k * .15), (.28, .18, .13),
                 chamfer=.04, level=1)
    slab(torso, DARK, (0.0, .02, 3.38), (1.40, .92, .88), chamfer=.17)
    slab(torso, BONE, (0.0, -.04, 3.42), (1.54, .98, .92), chamfer=.20, taper=(1.12, .92))
    slab(torso, TEAM, (0.0, -.02, 3.84), (1.30, .84, .22), chamfer=.11, level=1)
    slab(torso, BONE, (0.0, -.02, 3.90), (.74, .62, .16), chamfer=.09, taper=(.84, .88))

    for s in (-1, 1):
        slab(torso, BONE, (s * .48, -.42, 3.46), (.56, .28, .50),
             rot=(-8, -s * 12, -s * 14), chamfer=.09)
        # Antique-gold Greek meander trim bars & circular cloak-clasp medallions on upper chest!
        slab(torso, SILVER, (s * .44, -.51, 3.28), (.44, .05, .055),
             rot=(0, s * 14, -s * 14), level=1)
        torso.rod(SILVER, (s * .54, -.44, 3.74), (s * .54, -.52, 3.74), .115, 12, .105)
        torso.rod(DARK, (s * .54, -.48, 3.74), (s * .54, -.53, 3.74), .062, 10, .058, level=1)

    torso.rod(DARK, (0.0, -.45, 3.42), (0.0, -.58, 3.42), .29, 16, .27)
    torso.rod(SILVER, (0.0, -.49, 3.42), (0.0, -.60, 3.42), .25, 16, .23, level=1)
    orb(torso, LAMP, (0.0, -.59, 3.42), .19, 14)

    # Rear Armored Backpack & Twin Angled Boost Thrusters (Back View!)
    slab(torso, BONE, (0.0, .64, 3.40), (1.02, .50, .96), chamfer=.13, taper=(.88, .92))
    slab(torso, SILVER, (0.0, .88, 3.54), (.50, .09, .36), chamfer=.04, level=1)
    for s in (-1, 1):
        torso.rod(DARK, (s * .30, .68, 3.04), (s * .36, .94, 2.70), .195, 12, .16)
        torso.rod(LAMP, (s * .35, .92, 2.74), (s * .37, .96, 2.66), .095, 8, .078, level=0)
        # Articulated shoulder turret mount arm behind shoulder
        torso.rod(DARK, (s * .46, .64, 3.66), (s * .84, .54, 4.18), .115, 10, .105)

    # 2. FLOWING 3-PANEL MACEDONIAN CONQUEROR'S CAPE (Royal Blue inner + Pearl White outer + Gold hem!)
    cape_c = m.part('CapeCenter', torso, (0.0, .48, 3.66))
    slab(cape_c, BONE, (0.0, .88, 1.98), (1.28, .065, 2.50), rot=(13, 0, 0),
         chamfer=.035, taper=(1.44, .88))
    slab(cape_c, TEAM, (0.0, .82, 2.18), (1.18, .055, 2.18), rot=(13, 0, 0),
         chamfer=.03, taper=(1.40, .88), level=1)
    slab(cape_c, SILVER, (0.0, 1.15, .82), (1.76, .075, .10), rot=(13, 0, 0), chamfer=.02, level=1)
    waves(cape_c, 'idle_loop', 'rx', 2.8)
    waves(cape_c, 'move_loop', 'rx', 10.5, cycles=2)
    cape_c.motion('skill_1', 'rx', [(0.00, 0.0), (.24, 14.0), (.52, 24.0), (1.00, 0.0)])
    cape_c.motion('skill_2', 'rx', [(0.00, 0.0), (.20, 10.0), (.80, 12.0), (1.00, 0.0)])
    cape_c.motion('fold', 'rx', [(0.00, 0.0), (.72, 28.0), (1.00, 28.0)])
    cape_c.motion('deploy', 'rx', [(0.00, 28.0), (.72, 0.0), (1.00, 0.0)])

    for s, tag in ((-1, 'L'), (1, 'R')):
        cp_s = m.part('CapeSide' + tag, torso, (s * .52, .38, 3.64))
        slab(cp_s, TEAM, (s * .96, .58, 2.08), (.065, .88, 2.40),
             rot=(12, -s * 18, -s * 22), chamfer=.03, taper=(.94, 1.32))
        slab(cp_s, BONE, (s * 1.02, .62, 2.08), (.052, .80, 2.34),
             rot=(12, -s * 18, -s * 22), chamfer=.025, taper=(.94, 1.30), level=1)
        slab(cp_s, SILVER, (s * 1.24, .74, .92), (.072, 1.04, .09),
             rot=(12, -s * 18, -s * 22), chamfer=.02, level=1)
        waves(cp_s, 'idle_loop', 'ry', -s * 2.5)
        waves(cp_s, 'move_loop', 'rx', 9.0, cycles=2)
        cp_s.motion('fold', 'ry', [(0.00, 0.0), (.72, -s * 20.0), (1.00, -s * 20.0)])
        cp_s.motion('deploy', 'ry', [(0.00, -s * 20.0), (.72, 0.0), (1.00, 0.0)])

    # 3. LION-CRESTED MACEDONIAN CORINTHIAN HELMET & 12-BLADE BLUE PLUME
    build_alexander_helmet(m, torso)

    # 4. TWIN ARTICULATED SHOULDER RAILGUN TURRETS ('RailTurretL/R' -> Phalanx Continuous Fire!)
    for s, tag, is_first in ((-1, 'R', True), (1, 'L', False)):
        rt = build_shoulder_railgun_turret(m, torso, 'RailTurret' + tag, s * .88, .52, 4.22, side_s=s, sc=1.0)
        waves(rt, 'idle_loop', 'rx', 2.0)
        rt.motion('fire_air', 'rx', [(0.00, 0.0), (.16, -34.0), (.82, -34.0), (1.00, 0.0)])
        rt.motion('fire_air', 'y', [(0.00, 0.0), (.24, 0.0), (.30, .18), (.46, .02), (.62, .18), (.78, .02), (1.00, 0.0)])

        # SKILL 2 — MACEDONIAN PHALANX: levels railguns dead-ahead (+16° rx) & fires rapid salvos!
        rt.motion('skill_2', 'rx', [(0.00, 0.0), (.12, 16.0), (.88, 16.0), (1.00, 0.0)])
        if is_first:
            rail_y = [
                (0.00, 0.0), (.16, 0.0), (.20, .20), (.28, .02),
                (.36, 0.0), (.40, .20), (.48, .02),
                (.56, 0.0), (.60, .20), (.68, .02),
                (.76, 0.0), (.80, .20), (.88, .02), (1.00, 0.0),
            ]
        else:
            rail_y = [
                (0.00, 0.0), (.26, 0.0), (.30, .20), (.38, .02),
                (.46, 0.0), (.50, .20), (.58, .02),
                (.66, 0.0), (.70, .20), (.78, .02), (1.00, 0.0),
            ]
        rt.motion('skill_2', 'y', rail_y)
        rt.motion('fold', 'rx', [(0.00, 0.0), (.76, 26.0), (1.00, 26.0)])
        rt.motion('deploy', 'rx', [(0.00, 26.0), (.76, -2.0), (1.00, 0.0)])

    m.part('AirMuzzle', torso, (0.0, -.20, 4.58))

    # 5. RIGHT ARM (-X) + GILDED PTERUGES PAULDRON + COLOSSAL LONG SARISSA SPEAR!
    sh_r = (-1.02, 0.0, 3.66)
    arm_r = m.part('ArmR', torso, sh_r)
    orb(arm_r, BONE, (-1.18, 0.0, 3.72), .36, 14)
    slab(arm_r, BONE, (-1.30, 0.0, 3.72), (.64, .82, .44), rot=(0, 24, 0), chamfer=.14, taper=(.86, .90))
    slab(arm_r, SILVER, (-1.38, 0.0, 3.58), (.60, .80, .12), rot=(0, 28, 0), chamfer=.04)
    arm_r.rod(SILVER, (-1.02, -.38, 3.56), (-1.02, -.48, 3.56), .165, 12, .150)
    # Hanging Macedonian Royal-Blue & Gold Shoulder Pteruges Fringes (Hero & Side Views!)
    for dy_sp in (-.22, -.07, .08, .23):
        slab(arm_r, TEAM, (-1.42, dy_sp, 3.38), (.072, .125, .36),
             rot=(0, 18, 0), chamfer=.02, level=1)
        slab(arm_r, SILVER, (-1.46, dy_sp, 3.22), (.055, .118, .046),
             rot=(0, 18, 0), chamfer=.01, level=1)

    # Heroic Side-View Sarissa Arm Posture: Upper arm hangs down, Forearm bends forward gripping Sarissa!
    p_sh_r = Vector((-1.06, 0.0, 3.56))
    p_elb_r = Vector((-1.26, .06, 2.94))
    p_wrs_r = Vector((-1.42, -.38, 2.48))
    l_ua_r = (p_elb_r - p_sh_r).length
    e_ux, e_uf, e_ul, e_uo = build_arm_basis(p_sh_r, p_elb_r, side_s=-1)
    arm_r.rod(DARK, tuple(p_sh_r), tuple(p_elb_r), .13, 10, .12)
    oriented_prism(arm_r, BONE, (p_sh_r + p_elb_r) * .5, e_ux, e_uf, e_ul,
                   [(-l_ua_r * .36, .34, .36), (l_ua_r * .34, .30, .32)], chamfer_ratio=.18)
    arm_r.rod(DARK, (p_elb_r.x - .17, p_elb_r.y, p_elb_r.z), (p_elb_r.x + .17, p_elb_r.y, p_elb_r.z),
              .165, 12, .165)

    v_fa_r = p_wrs_r - p_elb_r
    l_fa_r = v_fa_r.length
    e_fl_r = v_fa_r.normalized()
    e_fu_r = (Vector((0, 0, 1)) - Vector((0, 0, 1)).dot(e_fl_r) * e_fl_r).normalized()
    e_fs_r = e_fu_r.cross(e_fl_r).normalized()
    arm_r.rod(DARK, tuple(p_elb_r), tuple(p_wrs_r), .12, 10, .105)
    oriented_prism(arm_r, BONE, (p_elb_r + p_wrs_r) * .5, e_fs_r, e_fu_r, e_fl_r,
                   [(-l_fa_r * .36, .34, .36), (l_fa_r * .36, .28, .30)], chamfer_ratio=.18)
    oriented_prism(arm_r, SILVER, p_wrs_r - e_fl_r * .05, e_fs_r, e_fu_r, e_fl_r,
                   [(-.045, .30, .32), (.045, .26, .28)], chamfer_ratio=.16, level=1)

    # RIGHT FIST PERMANENTLY BOLTED TO 'arm_r' -> ZERO WRIST DETACHMENT IN ANY ANIMATION!
    sx, sy, sz = p_wrs_r.x, p_wrs_r.y, p_wrs_r.z
    build_sculpted_grip_hand(arm_r, sx, sy, sz, side_s=-1)

    # TWO-STAGE COLOSSAL SARISSA SPEAR RIG ('SarissaPivot' -> 'SarissaSlide'):
    #   * Built strictly vertical along (0, 0, +1) so 'SarissaSlide' glides 100% collinearly
    #     along local 'z' during both 'skill_1' (long piercing lunge!) and 'fold'/'deploy'!
    #   * Butt crystal sits cleanly at z = 2.48 - 2.44 = 0.04m; Razor tip towers at z = 5.42m!
    sar_piv = m.part('SarissaPivot', arm_r, (sx, sy, sz))
    sar_sld = m.part('SarissaSlide', sar_piv, (sx, sy, sz))
    p_sar_tip = build_sarissa_spear(
        sar_sld, Vector((sx, sy, sz)), Vector((0.0, 0.0, 1.0)),
        blade_dir=(-.34, -.94, 0.0), l_below=2.44, l_above=2.94, sc=1.0
    )

    m.part('SarissaTip', sar_sld, tuple(p_sar_tip))
    m.part('GroundMuzzle', sar_sld, tuple(p_sar_tip))

    # 6. LEFT ARM (+X) + GILDED PTERUGES PAULDRON + 16-RAY CIRCULAR VERGINA SUN SHIELD!
    sh_l = (1.02, 0.0, 3.66)
    arm_l = m.part('ArmL', torso, sh_l)
    orb(arm_l, BONE, (1.18, 0.0, 3.72), .36, 14)
    slab(arm_l, BONE, (1.30, 0.0, 3.72), (.64, .82, .44), rot=(0, -24, 0), chamfer=.14, taper=(.86, .90))
    slab(arm_l, SILVER, (1.38, 0.0, 3.58), (.60, .80, .12), rot=(0, -28, 0), chamfer=.04)
    arm_l.rod(SILVER, (1.02, -.38, 3.56), (1.02, -.48, 3.56), .165, 12, .150)
    for dy_sp in (-.22, -.07, .08, .23):
        slab(arm_l, TEAM, (1.42, dy_sp, 3.38), (.072, .125, .36),
             rot=(0, -18, 0), chamfer=.02, level=1)
        slab(arm_l, SILVER, (1.46, dy_sp, 3.22), (.055, .118, .046),
             rot=(0, -18, 0), chamfer=.01, level=1)

    p_sh_l = Vector((1.06, 0.0, 3.56))
    p_elb_l = Vector((1.26, -.04, 2.94))
    p_wrs_l = Vector((1.36, -.26, 2.40))
    l_ua_l = (p_elb_l - p_sh_l).length
    e_ux, e_uf, e_ul, _ = build_arm_basis(p_sh_l, p_elb_l, side_s=1)
    arm_l.rod(DARK, tuple(p_sh_l), tuple(p_elb_l), .13, 10, .12)
    oriented_prism(arm_l, BONE, (p_sh_l + p_elb_l) * .5, e_ux, e_uf, e_ul,
                   [(-l_ua_l * .36, .34, .36), (l_ua_l * .34, .30, .32)], chamfer_ratio=.18)
    arm_l.rod(DARK, (p_elb_l.x - .17, p_elb_l.y, p_elb_l.z), (p_elb_l.x + .17, p_elb_l.y, p_elb_l.z),
              .165, 12, .165)

    l_fa_l = (p_wrs_l - p_elb_l).length
    e_fx, e_ff, e_fl, _ = build_arm_basis(p_elb_l, p_wrs_l, side_s=1)
    arm_l.rod(DARK, tuple(p_elb_l), tuple(p_wrs_l), .12, 10, .105)
    oriented_prism(arm_l, BONE, (p_elb_l + p_wrs_l) * .5, e_fx, e_ff, e_fl,
                   [(-l_fa_l * .36, .34, .36), (l_fa_l * .36, .28, .30)], chamfer_ratio=.18)
    oriented_prism(arm_l, SILVER, p_wrs_l - e_fl * .05, e_fx, e_ff, e_fl,
                   [(-.045, .30, .32), (.045, .26, .28)], chamfer_ratio=.16, level=1)

    lhx, lhy, lhz = p_wrs_l.x, p_wrs_l.y, p_wrs_l.z
    build_sculpted_grip_hand(arm_l, lhx, lhy, lhz, side_s=1)

    # CIRCULAR 16-RAY VERGINA SUN SHIELD ('VerginaShieldPivot') clamped cleanly to left arm!
    sh_yaw = -30.0
    sh_n = Vector((cos(radians(sh_yaw)), sin(radians(sh_yaw)), 0.0)).normalized()
    shx, shy, shz = 1.56, -.28, 2.54
    p_sh_back = Vector((shx, shy, shz)) - sh_n * .04

    shield = m.part('VerginaShieldPivot', arm_l, (lhx, lhy, lhz))
    build_vergina_sun_shield(shield, shx, shy, shz, normal_dir=sh_n, radius=.78, sc=1.0)

    # Heavy Armored Forearm Clamp & Inner Grip Bar (ZERO gap between shield & left fist!)
    shield.rod(DARK, (1.32, -.16, 2.66), tuple(p_sh_back + Vector((0, 0, .08))), .078, 8, .066)
    shield.rod(SILVER, (1.31, -.14, 2.68), (1.34, -.19, 2.58), .175, 10, .165, level=1)
    shield.rod(DARK, (lhx, lhy, lhz - .15), (lhx, lhy, lhz + .16), .046, 8, .046)
    shield.rod(STEEL, (lhx, lhy, lhz + .15), tuple(p_sh_back + Vector((0, 0, -.04))), .044, 6, .044)
    shield.rod(STEEL, (lhx, lhy, lhz - .14), tuple(p_sh_back + Vector((0, 0, -.24))), .042, 6, .042)

    m.part('VerginaShieldCenter', shield, tuple(Vector((shx, shy, shz)) + sh_n * .22))

    # --- Heroic Macedonian Conqueror Combat, Sarissa Thrust, Phalanx & Transform Animations ---
    waves(arm_r, 'idle_loop', 'rx', 1.6)
    waves(sar_piv, 'idle_loop', 'rx', -1.6)   # Keeps Sarissa spear crisp & steady during idle!
    waves(arm_l, 'idle_loop', 'rx', -1.8)

    arm_r.motion('move_loop', 'rx', [(0, 0), (.25, 8), (.50, 0), (.75, -8), (1, 0)])
    sar_piv.motion('move_loop', 'rx', [(0, 0), (.25, -8), (.50, 0), (.75, 8), (1, 0)])
    sar_sld.motion('move_loop', 'z', [(0, .16), (.50, .18), (1, .16)])  # Lifts butt slightly while marching!
    arm_l.motion('move_loop', 'rx', [(0, 0), (.25, -12), (.50, 0), (.75, 12), (1, 0)])

    # BASIC GROUND ATTACK: Lowers Sarissa horizontal (total rx = +90° -> dead -Y!) & lunges forward!
    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, 18.0), (.50, -28.0), (.78, -14.0), (1.00, 0.0)])
    sar_piv.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, 72.0), (.50, 118.0), (.78, 104.0), (1.00, 0.0)])
    sar_sld.motion('fire_ground', 'z', [(0.00, 0.0), (.22, -.28), (.50, .58), (.78, .24), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -46.0), (.76, -40.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rz', [(0.00, 0.0), (.22, -24.0), (.76, -20.0), (1.00, 0.0)])

    # BASIC AIR ATTACK: Aims Sarissa +36° skyward (total rx = +54°) while shoulder railguns fire!
    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -26.0), (.76, -26.0), (1.00, 0.0)])
    sar_piv.motion('fire_air', 'rx', [(0.00, 0.0), (.20, 80.0), (.76, 80.0), (1.00, 0.0)])
    sar_sld.motion('fire_air', 'z', [(0.00, 0.0), (.20, .36), (.76, .36), (1.00, 0.0)])
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.20, -52.0), (.76, -48.0), (1.00, 0.0)])

    # SKILL 1 — SARISSA THRUST (alex_sarissa_thrust):
    # Deep cocked pull-back (t=0.22) -> MASSIVE piercing horizontal Sarissa lunge (+0.78m slide!)
    arm_r.motion('skill_1', 'rx', [(0.00, 0.0), (.22, 24.0), (.46, -34.0), (.76, -30.0), (1.00, 0.0)])
    sar_piv.motion('skill_1', 'rx', [(0.00, 0.0), (.22, 66.0), (.46, 124.0), (.76, 120.0), (1.00, 0.0)])
    sar_sld.motion('skill_1', 'z', [(0.00, 0.0), (.22, -.42), (.46, .78), (.76, .68), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.22, -58.0), (.76, -54.0), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rz', [(0.00, 0.0), (.22, -32.0), (.76, -30.0), (1.00, 0.0)])
    shield.motion('skill_1', 'rz', [(0.00, 0.0), (.22, -22.0), (.76, -20.0), (1.00, 0.0)])

    # SKILL 2 — MACEDONIAN PHALANX (alex_macedonian_phalanx):
    # Locks Vergina Sun Shield DEAD-AHEAD across front while Sarissa couches forward & railguns fire!
    arm_l.motion('skill_2', 'rx', [(0.00, 0.0), (.14, -64.0), (.86, -64.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'rz', [(0.00, 0.0), (.14, -34.0), (.86, -34.0), (1.00, 0.0)])
    shield.motion('skill_2', 'rz', [(0.00, 0.0), (.14, -26.0), (.86, -26.0), (1.00, 0.0)])
    arm_r.motion('skill_2', 'rx', [(0.00, 0.0), (.16, 12.0), (.84, 12.0), (1.00, 0.0)])
    sar_piv.motion('skill_2', 'rx', [(0.00, 0.0), (.16, 78.0), (.84, 78.0), (1.00, 0.0)])
    sar_sld.motion('skill_2', 'z', [(0.00, 0.0), (.16, .28), (.84, .28), (1.00, 0.0)])

    # FULL TRANSFORM: Deep crouch ('fold') — Sarissa slides cleanly UP +1.04m through fist!
    arm_r.motion('fold', 'rx', [(0.00, 0.0), (.22, -6.0), (.78, -14.0), (1.00, -14.0)])
    sar_piv.motion('fold', 'rx', [(0.00, 0.0), (.22, 6.0), (.78, 14.0), (1.00, 14.0)])
    sar_sld.motion('fold', 'z', [(0.00, 0.0), (.18, .18), (.72, 1.04), (1.00, 1.04)])
    arm_l.motion('fold', 'rx', [(0.00, 0.0), (.22, -16.0), (.78, -50.0), (1.00, -50.0)])
    arm_l.motion('fold', 'rz', [(0.00, 0.0), (.22, -10.0), (.78, -28.0), (1.00, -28.0)])

    arm_r.motion('deploy', 'rx', [(0.00, -14.0), (.24, -12.0), (.78, -2.0), (1.00, 0.0)])
    sar_piv.motion('deploy', 'rx', [(0.00, 14.0), (.24, 12.0), (.78, 2.0), (1.00, 0.0)])
    sar_sld.motion('deploy', 'z', [(0.00, 1.04), (.22, .98), (.76, .02), (1.00, 0.0)])
    arm_l.motion('deploy', 'rx', [(0.00, -50.0), (.24, -44.0), (.78, -5.0), (1.00, 0.0)])
    arm_l.motion('deploy', 'rz', [(0.00, -28.0), (.24, -24.0), (.78, -3.0), (1.00, 0.0)])


# ---------------------------------------------------------------------------
# Main Alexander Titan Assembly
# ---------------------------------------------------------------------------

def build_alexander_titan(lod):
    m = Model('AlexanderTitan', 83, lod)
    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, 2.26))

    build_alexander_legs(m, pelvis)
    build_alexander_upper_body(m, pelvis)

    waves(pelvis, 'idle_loop', 'z', .028)
    waves(pelvis, 'move_loop', 'z', .054, cycles=2)
    pelvis.motion('skill_1', 'z', [(0.00, 0.0), (.22, .04), (.46, -.20), (.76, -.16), (1.00, 0.0)])
    pelvis.motion('skill_2', 'z', [(0.00, 0.0), (.16, -.16), (.84, -.16), (1.00, 0.0)])

    pelvis.motion('fold', 'z', [(0.00, 0.0), (.18, -.18), (.72, -1.06), (1.00, -1.06)])
    pelvis.motion('deploy', 'z', [(0.00, -1.06), (.22, -1.00), (.76, .04), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='alexander',
        build_fn=build_alexander_titan,
        theme=ALEX_THEME,
        accent_cfg=ALEX_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.62, -1, .46)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )