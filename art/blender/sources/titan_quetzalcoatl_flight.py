"""Standalone Flight-Form Titan: 24B. Quetzalcoatl — Thần Xà Lăng Không (Feathered Flight Form).
Exports directly to 'game/assets/robots/quetzalcoatl_flight/quetzalcoatl_flight_lod{0,1,2}.glb'
matching JSON flight_config.flight_model_path!
Key Soaring Flight Engineering & Aerial Melee Choreography:
  - Elevated Airborne Hover Posture (+1.70m above terrain, hovering Pelvis at z = 3.96m)
    with streamlined swept-back reptilian legs & undulating 5-segment aerial serpent tail!
  - ENLARGED COLOSSAL FEATHERED PLASMA WINGS (sc = 1.26, spanning ~6.8m wide!) executing
    continuous powerful soaring wingbeats in 'idle_loop' & high-speed 'move_loop'!
  - Retains Dual Serrated Plasma Macuahuitl Blades for aerial melee combat ('attack_type: melee').
  - Dedicated Flight Skill Clips:
      * 'skill_1' (quetzal_flight_sky_cleave — Skyward Macuahuitl Dive):
          Swoops low (-1.35m dive!) tearing across terrain -> executes a lethal 360° dual
          serrated Macuahuitl whirlwind cleave -> climbs smoothly back into high flight!
      * 'skill_2' (quetzal_flight_feather_barrage — Solar Feather Barrage):
          Ascends high (+0.55m) & unleashes 4 blazing hurricane wingbeats raining 36 plasma
          feathers across a 130m-range target area!
Uses shared modules from unit_core.py + Quetzalcoatl builders from titan_quetzalcoatl.py.
Local -Y is forward, +Z is up. Blender 5, metres (~6.8m colossal wingspan).
"""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
SRC_DIR = Path(r"E:\Battle_Space_Titans\art\blender\sources")
if not SRC_DIR.exists():
    SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unit_core import *
from titan_quetzalcoatl import (
    QUETZAL_THEME, QUETZAL_PLASMA,
    wave_motion,
    build_quetzal_waist_armor, build_reptilian_clawed_legs,
    build_serpent_rattle_tail, build_quetzal_torso_core,
    build_quetzal_serpent_head, build_colossal_feathered_wing,
    build_quetzal_arm,
)

REF_IMAGE = 'Gemini_Generated_Image_fc7872c1d0779294 (4).png'

# Dedicated Flight Skill Clips matching flight_skill_1 & flight_skill_2
EXTRA_CLIPS = {
    'skill_1': (236, 48),   # Skyward Macuahuitl Dive: low terrain-ignoring swoop + 360° cleave!
    'skill_2': (288, 48),   # Solar Feather Barrage: high hover + 4-beat 36-feather aerial rain!
}


def build_quetzalcoatl_flight(lod):
    m = Model('QuetzalcoatlFlightTitan', 111, lod)
    # Airborne Hovering Elevation: +1.70m higher than Ground Form (Pelvis at z = 3.96m!)
    z_off = 1.70
    z_pel = 2.26 + z_off
    z_w   = 2.46 + z_off

    pelvis = m.part('Pelvis', m.root, (0.0, 0.0, z_pel))
    build_quetzal_waist_armor(m, pelvis, z_w=z_pel, sc=1.0)
    build_reptilian_clawed_legs(m, pelvis, z_hip=2.16 + z_off, sc=1.0, flight_mode=True)
    build_serpent_rattle_tail(m, pelvis, (0.0, .38, 2.20 + z_off), sc=1.0, flight_mode=True)

    torso = m.part('GroundYaw', pelvis, (0.0, 0.0, z_w))
    build_quetzal_torso_core(torso, z_waist=z_w, sc=1.0)
    head = build_quetzal_serpent_head(m, torso, z_base=3.86 + z_off, y_off=0.0, sc=1.0)
    # Counter-pitch head upward so Feathered Serpent eyes lock dead-level forward while soaring!
    head.motion('idle_loop', 'rx', [(0.00, -14.0), (.50, -16.0), (1.00, -14.0)])
    head.motion('move_loop', 'rx', [(0.00, -24.0), (.50, -26.0), (1.00, -24.0)])
    head.motion('skill_1',   'rx', [(0.00, -14.0), (.32, -26.0), (.78, -14.0), (1.00, -14.0)])

    # ENLARGED COLOSSAL SOARING FEATHERED WINGS (sc = 1.26, ~6.8m wingspan!)
    for s, wtag in ((-1, 'R'), (1, 'L')):
        wg = build_colossal_feathered_wing(m, torso, 'Wing' + wtag, (s * .44, .74, 3.60 + z_off),
                                           side_s=s, sc=1.26)
        # Continuous majestic hovering & soaring wingbeats!
        wave_motion(wg, 'idle_loop', amp_deg=-s * 24.0, cycles=2, axis='rz', bias=-s * 4.0)
        wave_motion(wg, 'idle_loop', amp_deg= s * 10.0, cycles=2, axis='ry')
        wave_motion(wg, 'move_loop', amp_deg=-s * 34.0, cycles=2, axis='rz', bias=-s * 6.0)
        wave_motion(wg, 'move_loop', amp_deg= s * 14.0, cycles=2, axis='ry')
        wave_motion(wg, 'fire_ground', amp_deg=-s * 28.0, cycles=2, axis='rz')
        wave_motion(wg, 'fire_air',    amp_deg=-s * 28.0, cycles=2, axis='rz')

        # SKILL 1 (Skyward Macuahuitl Dive): Sweeps wings sharply back for diving speed -> flares!
        wg.motion('skill_1', 'rz', [
            (0.00, 0.0), (.24, s * 36.0), (.42, -s * 24.0), (.76, -s * 28.0), (1.00, 0.0),
        ])
        # SKILL 2 (Solar Feather Barrage): 4 Blistering high-altitude hurricane wingbeats!
        wave_motion(wg, 'skill_2', amp_deg=-s * 44.0, cycles=4, axis='rz', bias=-s * 6.0)
        wg.motion('fold',   'rz', [(0.00, 0.0), (.76, s * 48.0), (1.00, s * 48.0)])
        wg.motion('deploy', 'rz', [(0.00, s * 48.0), (.76, -s * 8.0), (1.00, 0.0)])

    # DUAL SERRATED MACUAHUITL ARMS (Melee in Flight!)
    arm_r, bl_r, tip_r = build_quetzal_arm(m, torso, -1, 'R', z_w=z_w, sc=1.0)
    arm_l, bl_l, tip_l = build_quetzal_arm(m, torso,  1, 'L', z_w=z_w, sc=1.0)

    m.part('GroundMuzzle',       torso, (0.0, -1.45, 2.95 + z_off))
    m.part('AirMuzzle',          torso, (0.0, -1.35, 3.60 + z_off))
    m.part('SkyDiveOrigin',      torso, (0.0, -1.20, 2.90 + z_off))
    m.part('FeatherRainOrigin',  torso, (0.0, -.80,  3.55 + z_off))

    # --- Aerial Hover, Soaring Melee, Skyward Macuahuitl Dive & Solar Feather Barrage ---
    waves(arm_r, 'idle_loop', 'rx', 4.0)
    waves(arm_l, 'idle_loop', 'rx', -4.0)
    arm_r.motion('move_loop', 'rx', [(0.00, 22.0), (.50, 28.0), (1.00, 22.0)])
    arm_l.motion('move_loop', 'rx', [(0.00, 22.0), (.50, 28.0), (1.00, 22.0)])

    # Aerial Dual-Macuahuitl Swoop Slashes
    arm_r.motion('fire_ground', 'rx', [(0.00, 0.0), (.22, -76.0), (.54, 10.0), (1.00, 0.0)])
    arm_r.motion('fire_ground', 'rz', [(0.00, 0.0), (.22, -32.0), (.54, 52.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rx', [(0.00, 0.0), (.28, -72.0), (.60, 10.0), (1.00, 0.0)])
    arm_l.motion('fire_ground', 'rz', [(0.00, 0.0), (.28,  32.0), (.60, -52.0), (1.00, 0.0)])

    arm_r.motion('fire_air', 'rx', [(0.00, 0.0), (.22, -96.0), (.66, -42.0), (1.00, 0.0)])
    arm_l.motion('fire_air', 'rx', [(0.00, 0.0), (.26, -96.0), (.70, -42.0), (1.00, 0.0)])

    # SKILL 1 — SKYWARD MACUAHUITL DIVE (quetzal_flight_sky_cleave):
    # Dives low (-1.35m) with blades swept out -> FULL 360° WHIRLWIND DUAL-BLADE CLEAVE!
    arm_r.motion('skill_1', 'rx', [(0.00, 0.0), (.22, -26.0), (.42, -52.0), (.78, -52.0), (1.00, 0.0)])
    arm_r.motion('skill_1', 'ry', [(0.00, 0.0), (.22,  36.0), (.42,  66.0), (.78,  66.0), (1.00, 0.0)])
    arm_l.motion('skill_1', 'rx', [(0.00, 0.0), (.22, -26.0), (.42, -52.0), (.78, -52.0), (1.00, 0.0)])
    arm_l.motion('skill_1', 'ry', [(0.00, 0.0), (.22, -36.0), (.42, -66.0), (.78, -66.0), (1.00, 0.0)])
    torso.motion('skill_1', 'rz', [
        (0.00, 0.0), (.36, 0.0), (.46, 90.0), (.56, 180.0), (.66, 270.0), (.76, 360.0), (1.00, 360.0),
    ])

    # SKILL 2 — SOLAR FEATHER BARRAGE (quetzal_flight_feather_barrage):
    # High hovering posture spreading arms & colossal wings wide to rain 36 plasma feathers!
    arm_r.motion('skill_2', 'ry', [(0.00, 0.0), (.18,  48.0), (.82,  48.0), (1.00, 0.0)])
    arm_l.motion('skill_2', 'ry', [(0.00, 0.0), (.18, -48.0), (.82, -48.0), (1.00, 0.0)])

    # Airborne Hovering Bob & Flight Pitch Dynamics on Pelvis!
    wave_motion(pelvis, 'idle_loop', amp_deg=.22, cycles=2, axis='z')
    pelvis.motion('idle_loop', 'rx', [(0.00, 14.0), (.50, 18.0), (1.00, 14.0)])
    wave_motion(pelvis, 'move_loop', amp_deg=.26, cycles=2, axis='z')
    pelvis.motion('move_loop', 'rx', [(0.00, 26.0), (.50, 30.0), (1.00, 26.0)])

    # Skill 1 Dive Altitude Profile: climbs slightly -> swoops low (-1.35m) -> ascends back!
    pelvis.motion('skill_1', 'z', [
        (0.00, 0.0), (.16, .28), (.38, -1.35), (.76, -1.30), (1.00, 0.0),
    ])
    pelvis.motion('skill_1', 'rx', [
        (0.00, 14.0), (.24, 38.0), (.42, 10.0), (.78, 12.0), (1.00, 14.0),
    ])

    # Skill 2 High Hover Altitude Profile (+0.55m ascent while raining feathers!)
    pelvis.motion('skill_2', 'z',  [(0.00, 0.0), (.18, .55), (.82, .60), (1.00, 0.0)])
    pelvis.motion('skill_2', 'rx', [(0.00, 14.0), (.18, 24.0), (.82, 24.0), (1.00, 14.0)])

    # Transform: glides down smoothly to ground crouch ('fold') / ascends into sky ('deploy')
    pelvis.motion('fold',   'z', [(0.00, 0.0), (.76, -2.10), (1.00, -2.10)])
    pelvis.motion('deploy', 'z', [(0.00, -2.10), (.76, .12), (1.00, 0.0)])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='quetzalcoatl_flight',
        build_fn=build_quetzalcoatl_flight,
        theme=QUETZAL_THEME,
        accent_cfg=QUETZAL_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.4,
        cam_views=[('hero', (.64, -1, .42)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
        extra_clips=EXTRA_CLIPS,
    )