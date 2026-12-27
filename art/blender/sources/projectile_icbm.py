"""Standalone Flying Strategic ICBM Projectile (matches Missile Launcher Pad 1:1).
Oriented along local -Y forward (maps directly to Godot -Z for Node3D.look_at() tracking!).
Includes continuous aerodynamic spin & pulsing plasma exhaust flame in 'move_loop'.
Uses shared modules & Blender 5 exporter from unit_core.py.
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
from building_missile_pad import (
    PAD_THEME, LAUNCH_FLAME,
    build_icbm_geometry, build_exhaust_plume_geometry,
)


def build_flying_icbm(lod):
    m = Model('StrategicICBM', 32, lod)

    # Center of mass at (0, 0, 0): nozzle at y = +2.50, warhead apex at y = -2.88 (-Y forward!)
    body = m.part('MissileBody', m.root, (0.0, 0.0, 0.0))
    build_icbm_geometry(body, (0.0, 2.50, 0.0), (0, -1, 0), (1, 0, 0), (0, 0, 1))

    # Blazing plasma exhaust tail trailing along +Y behind the engine nozzle
    plume = m.part('FlightPlume', body, (0.0, 2.50, 0.0))
    build_exhaust_plume_geometry(plume, (0.0, 2.50, 0.0), (0, 1, 0))

    # Godot VFX attachment markers (warhead impact point + smoke trail emitter at nozzle)
    m.part('WarheadTip', body, (0.0, -2.92, 0.0))
    m.part('ThrustTrail', body, (0.0, 2.75, 0.0))

    # Sleek slow aerodynamic roll around longitudinal axis (Y) + live thrust plume flutter!
    for clip in ('idle_loop', 'move_loop'):
        body.motion(clip, 'ry', [(k / 24, 360.0 * k / 24) for k in range(25)])
        plume.motion(clip, 'y', [
            (0.00, 0.00), (.16, .18), (.33, -.06), (.50, .20),
            (.66, -.04), (.83, .16), (1.00, 0.00),
        ])

    return m


if __name__ == '__main__':
    run_vehicle_cli(
        default_slug='icbm_missile',
        build_fn=build_flying_icbm,
        theme=PAD_THEME,
        accent_cfg=LAUNCH_FLAME,
        light_scale=2.2,
        cam_views=[('hero', (.62, -1, .42)), ('front', (0, -1, .05)),
                   ('side', (-1, 0, .05)), ('back', (0, 1, .05))],
    )