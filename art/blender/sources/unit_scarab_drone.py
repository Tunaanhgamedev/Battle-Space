"""Standalone Companion / Swarm Unit: Cleopatra's Royal Scarab Mechanical Drone.
Exports 'game/assets/robots/scarab_drone/scarab_drone_lod{0,1,2}.glb' for independent
targetable/destructible Royal Scarab Guards (3 max) and Nile Drone Strike swarms (15 drones).
Uses shared modules from unit_core.py + build_scarab_drone() from titan_cleopatra.py.
Local -Y is forward, +Z is up.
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
from titan_cleopatra import CLEO_THEME, CLEO_PLASMA, build_scarab_drone

REF_IMAGE = 'Gemini_Generated_Image_5e17eaea4b08422a (3).png'


def build_standalone_scarab(lod):
    m = Model('ScarabDrone', 98, lod)
    hull = m.part('GroundYaw', m.root, (0.0, 0.0, .65))
    drone = build_scarab_drone(m, hull, 'ScarabBody', (0.0, 0.0, .65),
                               yaw_deg=0.0, sc=1.15, with_muzzle=True)

    waves(drone, 'idle_loop', 'z', .08)
    waves(drone, 'move_loop', 'z', .10, cycles=2)
    drone.motion('move_loop', 'rx', [(0.00, 14.0), (.50, 18.0), (1.00, 14.0)])
    drone.motion('fire_ground', 'y', [(0.00, 0.0), (.18, .16), (.48, .02), (1.00, 0.0)])
    drone.motion('fire_air', 'rx', [(0.00, 0.0), (.18, -22.0), (.78, -20.0), (1.00, 0.0)])

    m.part('GroundMuzzle', drone, (0.0, -.52, .60))
    m.part('AirMuzzle', drone, (0.0, -.52, .60))
    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='scarab_drone',
        build_fn=build_standalone_scarab,
        theme=CLEO_THEME,
        accent_cfg=CLEO_PLASMA,
        ref_image=REF_IMAGE,
        light_scale=3.0,
        cam_views=[('hero', (.65, -1, .45)), ('front', (0, -1, .06)),
                   ('side', (-1, 0, .06)), ('back', (0, 1, .06))],
    )