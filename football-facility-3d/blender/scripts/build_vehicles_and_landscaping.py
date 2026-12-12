"""
Build Detailed 3D Vehicles (6 Cars + 4 Motorcycles), Dense Mature Tropical Trees,
Palm Trees, Hedges, Flower Beds, Park Benches, and Recycling Bins.
Exports: public/models/vehicles_and_landscaping.glb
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
    make_cyl,
    make_tube,
    export_glb,
)

PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
MODELS_DIR = os.path.join(PROJECT_ROOT, "public", "models")
BLEND_DIR = os.path.join(PROJECT_ROOT, "blender", "source")


def build_car(name, cx, cy, yaw_deg, paint_mat, is_suv, mats, col):
    z0 = 0.08
    length = 4.45 if is_suv else 4.55
    width = 1.85
    body_h = 0.72 if is_suv else 0.60
    cabin_h = 0.62 if is_suv else 0.50

    parts = []
    parts.append(make_box(f"{name}_Chassis", (0, 0, 0.52), (width, length, body_h), paint_mat, bevel=0.10))
    cab_len = length * (0.58 if is_suv else 0.48)
    cab_y = 0.25 if is_suv else 0.15
    parts.append(make_box(f"{name}_Cabin", (0, cab_y, 0.52 + body_h * 0.5 + cabin_h * 0.42), (width * 0.86, cab_len, cabin_h), paint_mat, bevel=0.09))
    parts.append(make_box(f"{name}_Glass", (0, cab_y, 0.52 + body_h * 0.5 + cabin_h * 0.40), (width * 0.88, cab_len * 0.94, cabin_h * 0.78), mats["glass_tinted"], bevel=0.04))
    parts.append(make_box(f"{name}_Grille", (0, -length * 0.5 - 0.01, 0.48), (width * 0.55, 0.06, 0.28), mats["charcoal_metal"], bevel=0.01))

    for sx in (-width * 0.34, width * 0.34):
        parts.append(make_box(f"{name}_HL_{sx}", (sx, -length * 0.5 - 0.01, 0.56), (0.32, 0.06, 0.14), mats["headlight"]))
        parts.append(make_box(f"{name}_TL_{sx}", (sx, length * 0.5 + 0.01, 0.62), (0.34, 0.06, 0.14), mats["taillight"]))
        parts.append(make_box(f"{name}_Mirror_{sx}", (sx * 1.48, -0.55, 0.95), (0.22, 0.14, 0.12), paint_mat, bevel=0.02))

    wb = length * 0.31
    for wx in (-width * 0.46, width * 0.46):
        for wy in (-wb, wb):
            parts.append(make_cyl(f"{name}_Tire_{wx}_{wy}", (wx, wy, 0.34), 0.34, 0.22, mats["tire_rubber"], 20, rot=(0, math.radians(90), 0)))
            parts.append(make_cyl(f"{name}_Rim_{wx}_{wy}", (wx, wy, 0.34), 0.21, 0.23, mats["galv_steel"], 14, rot=(0, math.radians(90), 0)))

    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    car = bpy.context.object
    car.name = name
    car.location = (cx, cy, z0)
    car.rotation_euler = (0, 0, math.radians(yaw_deg))
    link_to_collection(car, col)
    return car


def build_motorcycle(name, mx, my, yaw_deg, mats, col):
    parts = []
    parts.append(make_cyl(f"{name}_WheelF", (0, -0.62, 0.28), 0.28, 0.11, mats["tire_rubber"], 16, rot=(0, math.radians(90), 0)))
    parts.append(make_cyl(f"{name}_WheelR", (0, 0.62, 0.28), 0.28, 0.13, mats["tire_rubber"], 16, rot=(0, math.radians(90), 0)))
    parts.append(make_box(f"{name}_Frame", (0, 0, 0.46), (0.24, 1.05, 0.32), mats["charcoal_metal"], bevel=0.03))
    parts.append(make_box(f"{name}_Tank", (0, -0.22, 0.72), (0.30, 0.52, 0.24), mats["moto_red"], bevel=0.05))
    parts.append(make_box(f"{name}_Seat", (0, 0.28, 0.70), (0.28, 0.62, 0.14), mats["tire_rubber"], bevel=0.04))
    parts.append(make_tube(f"{name}_Fork", (0, -0.62, 0.28), (0, -0.35, 0.88), 0.035, mats["galv_steel"], 8))
    parts.append(make_tube(f"{name}_Bar", (-0.34, -0.35, 0.88), (0.34, -0.35, 0.88), 0.025, mats["charcoal_metal"], 8))
    parts.append(make_box(f"{name}_Headlight", (0, -0.52, 0.78), (0.16, 0.12, 0.14), mats["headlight"]))

    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    moto = bpy.context.object
    moto.name = name
    moto.location = (mx, my, 0.08)
    moto.rotation_euler = (0, 0, math.radians(yaw_deg))
    link_to_collection(moto, col)
    return moto


def create_palm_prototype(mats):
    parts = []
    segs = 6
    z, x_off = 0.0, 0.0
    for i in range(segs):
        nz = z + 0.98
        nx = x_off + 0.05 * i
        parts.append(make_tube(f"Palm_Seg_{i}", (x_off, 0, z), (nx, 0, nz), 0.22 - i * 0.018, mats["bark"], 10))
        z, x_off = nz, nx

    top = (x_off, 0, z)
    for k in range(12):
        ang = math.radians(k * 30.0)
        dx, dy = math.cos(ang), math.sin(ang)
        mid = (top[0] + dx * 1.45, top[1] + dy * 1.45, top[2] + 0.45)
        tip = (top[0] + dx * 2.75, top[1] + dy * 2.75, top[2] - 0.60)
        parts.append(make_tube(f"Palm_Stem_{k}", top, mid, 0.04, mats["foliage_palm"], 6))
        blade = make_box(f"Palm_Blade_{k}", ((mid[0] + tip[0]) * 0.5, (mid[1] + tip[1]) * 0.5, (mid[2] + tip[2]) * 0.5), (1.45, 0.62, 0.04), mats["foliage_palm"])
        blade.rotation_euler = (0, math.radians(25), ang)
        parts.append(blade)

    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    palm = bpy.context.object
    palm.name = "Palm_Tree_Proto"
    return palm


def create_leafy_tree_prototype(mats):
    parts = []
    parts.append(make_tube("Tree_Trunk_Main", (0, 0, 0), (0, 0, 3.1), 0.26, mats["bark"], 10))
    for ang_deg in (0, 120, 240):
        ang = math.radians(ang_deg)
        parts.append(make_tube(f"Tree_Branch_{ang_deg}", (0, 0, 2.5), (math.cos(ang) * 1.25, math.sin(ang) * 1.25, 4.3), 0.12, mats["bark"], 8))

    canopy_offsets = [
        (0, 0, 4.9, 2.1, mats["foliage_green"]),
        (1.35, 0.45, 4.3, 1.55, mats["foliage_light"]),
        (-1.15, 0.95, 4.4, 1.60, mats["foliage_dark"]),
        (-0.45, -1.25, 4.2, 1.50, mats["foliage_light"]),
        (0.5, -0.35, 5.7, 1.45, mats["foliage_green"]),
        (0.0, 1.2, 5.0, 1.30, mats["foliage_light"]),
    ]
    for i, (cx, cy, cz, rad, fmat) in enumerate(canopy_offsets):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rad, location=(cx, cy, cz))
        c = bpy.context.object
        c.name = f"Tree_Canopy_{i}"
        c.scale = (1.15, 1.15, 0.80)
        c.data.materials.append(fmat)
        parts.append(c)

    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    tree = bpy.context.object
    tree.name = "Leafy_Tree_Proto"
    return tree


def build_landscaping_props(mats, col):
    planters = [
        (-12.5, -26.2, 5.0, 0.9),
        (-3.2, -26.2, 3.2, 0.9),
        (10.5, -26.2, 4.0, 0.9),
        (-35.0, -18.5, 1.2, 11.0),
        (34.5, -18.5, 1.2, 11.0),
    ]
    for i, (px, py, pw, pd) in enumerate(planters):
        make_box(f"Planter_Curb_{i}", (px, py, 0.20), (pw + 0.25, pd + 0.25, 0.40), mats["concrete"], col=col)
        make_box(f"Planter_Hedge_{i}", (px, py, 0.62), (pw, pd, 0.55), mats["foliage_green"], bevel=0.08, col=col)
        fmat = mats["flower_red"] if i % 2 == 0 else mats["flower_yellow"]
        make_box(f"Planter_Flowers_{i}", (px, py, 0.92), (pw * 0.7, pd * 0.6, 0.16), fmat, bevel=0.04, col=col)

    bx_start = 14.5
    for i, bmat in enumerate((mats["safety_yellow"], mats["bin_green"], mats["bin_blue"])):
        bx = bx_start + i * 0.72
        make_box(f"Trash_Bin_{i}", (bx, -10.2, 0.52), (0.55, 0.55, 0.90), bmat, bevel=0.04, col=col)
        make_box(f"Trash_Bin_Lid_{i}", (bx, -10.2, 1.00), (0.58, 0.58, 0.10), mats["dark_fascia"], bevel=0.02, col=col)

    for bx in (-14.5, 1.0):
        make_box(f"Bench_Seat_{bx}", (bx, -10.0, 0.48), (1.8, 0.52, 0.08), mats["warm_wood"], col=col)
        make_box(f"Bench_Back_{bx}", (bx, -9.75, 0.80), (1.8, 0.08, 0.42), mats["warm_wood"], col=col)
        for lx in (bx - 0.75, bx + 0.75):
            make_box(f"Bench_Leg_{bx}_{lx}", (lx, -10.0, 0.24), (0.08, 0.48, 0.48), mats["charcoal_metal"], col=col)


def main():
    clear_scene()
    mats = get_library()
    col = ensure_collection("Vehicles_And_Landscaping")

    # 6 Detailed Cars in Left Parking Bays (angled slightly like reference)
    build_car("Car_Black_SUV", -29.0, -17.5, 155, mats["car_black"], True, mats, col)
    build_car("Car_Silver_Sedan", -25.0, -17.5, 155, mats["car_silver"], False, mats, col)
    build_car("Car_White_Sedan", -21.0, -17.5, 155, mats["car_white"], False, mats, col)
    build_car("Car_Grey_SUV", -17.0, -17.5, 155, mats["car_grey"], True, mats, col)
    build_car("Car_White_SUV", -13.0, -17.5, 155, mats["car_white"], True, mats, col)
    build_car("Car_Black_Sedan", -35.5, -16.5, 120, mats["car_black"], False, mats, col)

    # 4 Motorcycles parked near Lounge / Rental
    for i, mx in enumerate((13.5, 14.8, 16.1, 17.4)):
        build_motorcycle(f"Motorcycle_{i}", mx, -17.2, 165, mats, col)

    # Dense Palm Trees around facility perimeter & entrance
    palm_proto = create_palm_prototype(mats)
    palm_mesh = palm_proto.data
    bpy.data.objects.remove(palm_proto, do_unlink=True)
    palm_coords = [
        (34.5, -12), (35.5, 2), (35.5, 16), (35.5, 28), (34.5, 39),
        (-38.5, -12), (-38.5, 28), (12.5, -22.5), (16.5, -22.5), (32.5, -23.5),
    ]
    for i, (px, py) in enumerate(palm_coords):
        p = bpy.data.objects.new(f"Palm_Tree_{i}", palm_mesh)
        p.location = (px, py, 0.0)
        p.rotation_euler = (0, 0, math.radians(i * 47))
        sc = 0.92 + (i % 3) * 0.14
        p.scale = (sc, sc, sc)
        link_to_collection(p, col)

    # Dense Mature Tropical Trees around facility & between neighborhood houses
    tree_proto = create_leafy_tree_prototype(mats)
    tree_mesh = tree_proto.data
    bpy.data.objects.remove(tree_proto, do_unlink=True)
    tree_coords = [
        # Facility perimeter
        (-42, -24), (-41, -4), (-41, 14), (-41, 29),
        (-34, 38), (-20, 38), (-6, 38), (8, 38),
        (41, -22), (42, -4), (42, 14), (42, 29),
        (-34, -29), (-16, -29), (34, -29),
        # Dense neighborhood greenery between houses
        (-50, 42), (-34, 48), (-16, 50), (2, 50), (20, 50), (36, 48), (52, 36),
        (-62, 22), (-62, -2), (62, 16), (62, -6),
        (-46, 58), (-24, 60), (-2, 62), (18, 60), (42, 56),
    ]
    for i, (tx, ty) in enumerate(tree_coords):
        t = bpy.data.objects.new(f"Leafy_Tree_{i}", tree_mesh)
        t.location = (tx, ty, 0.0)
        t.rotation_euler = (0, 0, math.radians(i * 63))
        sc = 0.85 + (i % 4) * 0.15
        t.scale = (sc, sc, sc)
        link_to_collection(t, col)

    build_landscaping_props(mats, col)

    blend_path = os.path.join(BLEND_DIR, "vehicles_and_landscaping.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    export_glb(os.path.join(MODELS_DIR, "vehicles_and_landscaping.glb"))


if __name__ == "__main__":
    main()
