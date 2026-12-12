"""
Build Covered Spectator Stand along the West (left) long side of the 54m x 34m pitch.
Stepped concrete tiers, handrails, steel trusses, corrugated canopy roof, 88 blue seats.
Exports: public/models/grandstand.glb
"""
import os
import sys
import math
import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from materials_lib import get_library
from build_common import (
    clear_scene,
    ensure_collection,
    link_to_collection,
    make_box,
    make_tube,
    export_glb,
)

PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
MODELS_DIR = os.path.join(PROJECT_ROOT, "public", "models")
BLEND_DIR = os.path.join(PROJECT_ROOT, "blender", "source")


def create_seat_prototype(mat_blue, mat_metal):
    pan = make_box("Seat_Pan", (0, 0, 0.22), (0.48, 0.44, 0.08), mat_blue, bevel=0.025)
    back = make_box("Seat_Back", (-0.19, 0, 0.46), (0.08, 0.46, 0.44), mat_blue, bevel=0.025)
    back.rotation_euler = (0, math.radians(-10), 0)
    bracket = make_box("Seat_Bracket", (-0.05, 0, 0.11), (0.28, 0.12, 0.18), mat_metal, bevel=0.01)

    bpy.ops.object.select_all(action="DESELECT")
    for o in (pan, back, bracket):
        o.select_set(True)
    bpy.context.view_layer.objects.active = pan
    bpy.ops.object.join()
    pan.name = "Stadium_Seat_Proto"
    return pan


def main():
    clear_scene()
    mats = get_library()
    col = ensure_collection("Grandstand")

    # Stand positioned along West side of pitch (pitch x in [-27, 27], y in [-4.5, 29.5])
    sx, sy = -32.2, 12.5
    stand_len = 30.0

    # 4 Stepped Concrete Tiers
    for tier in range(4):
        tx = sx + 2.2 - tier * 1.15
        tz = 0.25 + tier * 0.22
        th = 0.50 + tier * 0.44
        make_box(f"Stand_Tier_{tier}", (tx, sy, tz + th * 0.5 - 0.25), (1.25, stand_len, th), mats["concrete"], bevel=0.03, col=col)

    # Rear & Side Concrete Retaining Walls
    make_box("Stand_Rear_Wall", (sx - 2.3, sy, 1.3), (0.30, stand_len, 2.4), mats["concrete"], bevel=0.03, col=col)
    for dy in (-stand_len * 0.5 + 0.15, stand_len * 0.5 - 0.15):
        make_box(f"Stand_End_Wall_{dy}", (sx, sy + dy, 1.1), (5.2, 0.28, 2.0), mats["concrete"], bevel=0.03, col=col)

    # Blue fascia front skirt
    make_box("Stand_Front_Fascia", (sx + 2.85, sy, 0.42), (0.12, stand_len, 0.65), mats["banner_blue"], col=col)

    # Safety handrails
    dark = mats["charcoal_metal"]
    for dy in (-stand_len * 0.5 + 0.2, stand_len * 0.5 - 0.2):
        make_tube(f"Handrail_Side_{dy}", (sx + 2.7, sy + dy, 1.05), (sx - 2.1, sy + dy, 2.55), 0.035, dark, 8, col)
    make_tube("Handrail_Front_Top", (sx + 2.8, sy - stand_len * 0.5, 1.15), (sx + 2.8, sy + stand_len * 0.5, 1.15), 0.035, dark, 8, col)

    # Steel Roof Columns & Sloped Canopy Trusses (6 bays)
    for idx, y in enumerate([sy - 14.0, sy - 8.4, sy - 2.8, sy + 2.8, sy + 8.4, sy + 14.0]):
        make_tube(f"Stand_Col_Back_{idx}", (sx - 2.1, y, 2.0), (sx - 2.1, y, 4.7), 0.11, dark, 10, col)
        make_tube(f"Stand_Col_Front_{idx}", (sx + 2.6, y, 0.5), (sx + 2.6, y, 5.25), 0.11, dark, 10, col)
        make_tube(f"Stand_Truss_{idx}", (sx - 2.5, y, 4.65), (sx + 3.6, y, 5.38), 0.12, dark, 8, col)

    # Corrugated Metal Canopy Roof
    roof = make_box("Grandstand_Canopy_Roof", (sx + 0.5, sy, 5.12), (7.0, stand_len + 1.4, 0.16), mats["roof_corrugated"], bevel=0.02, col=col, uv_scale=0.3)
    roof.rotation_euler = (0, math.radians(-6.5), 0)
    trim = make_box("Grandstand_Roof_Fascia", (sx + 3.95, sy, 5.50), (0.14, stand_len + 1.45, 0.28), mats["dark_fascia"], col=col)
    trim.rotation_euler = (0, math.radians(-6.5), 0)

    # 88 Individual Blue Seats (4 rows x 22 columns, central aisle)
    proto = create_seat_prototype(mats["seat_blue"], dark)
    seat_mesh = proto.data
    bpy.data.objects.remove(proto, do_unlink=True)

    for row in range(4):
        rx = sx + 2.0 - row * 1.15
        rz = 0.52 + row * 0.44
        for c in range(22):
            ry = sy - 13.0 + c * 1.24
            if c in (10, 11):
                continue
            seat_obj = bpy.data.objects.new(f"Seat_R{row}_C{c}", seat_mesh)
            seat_obj.location = (rx, ry, rz)
            link_to_collection(seat_obj, col)

    blend_path = os.path.join(BLEND_DIR, "grandstand.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    export_glb(os.path.join(MODELS_DIR, "grandstand.glb"))


if __name__ == "__main__":
    main()
