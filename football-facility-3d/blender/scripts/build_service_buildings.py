"""
Build the 4 Sleek Low Front-Row Service Buildings (y = -11.5, h = 2.95m)
so the huge 54m x 34m football pitch behind them is completely open and visible:
  1. CANTEEN (x=-21.5)
  2. TOILET & SHOWER (x=-7.0)
  3. WAITING LOUNGE (x=7.5)
  4. RENTAL SHOP (x=21.5)
Exports: public/models/service_buildings.glb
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
    make_3d_text,
    export_glb,
)

PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
MODELS_DIR = os.path.join(PROJECT_ROOT, "public", "models")
BLEND_DIR = os.path.join(PROJECT_ROOT, "blender", "source")


def build_shell(prefix, cx, cy, w, d, h, mats, col, open_front=True, roof_overhang=0.45):
    wt = 0.20
    z0 = 0.14
    make_box(f"{prefix}_Floor", (cx, cy, z0 - 0.05), (w, d, 0.14), mats["tile_floor"], bevel=0.02, col=col, uv_scale=0.5)
    make_box(f"{prefix}_Wall_Back", (cx, cy + d * 0.5 - wt * 0.5, z0 + h * 0.5), (w, wt, h), mats["cream_stucco"], col=col)
    make_box(f"{prefix}_Wall_L", (cx - w * 0.5 + wt * 0.5, cy, z0 + h * 0.5), (wt, d - wt, h), mats["cream_stucco"], col=col)
    make_box(f"{prefix}_Wall_R", (cx + w * 0.5 - wt * 0.5, cy, z0 + h * 0.5), (wt, d - wt, h), mats["cream_stucco"], col=col)

    make_box(f"{prefix}_Ceiling", (cx, cy, z0 + h - 0.08), (w - wt * 2, d - wt * 2, 0.10), mats["cream_stucco"], col=col)
    make_box(f"{prefix}_Light_Strip", (cx, cy, z0 + h - 0.14), (w * 0.65, 0.22, 0.04), mats["emissive_interior"], col=col)

    rw = w + roof_overhang * 2
    rd = d + roof_overhang * 2
    make_box(f"{prefix}_Roof_Canopy", (cx, cy - 0.12, z0 + h + 0.24), (rw, rd, 0.14), mats["roof_corrugated"], bevel=0.02, col=col, uv_scale=0.4)
    make_box(f"{prefix}_Soffit", (cx, cy - 0.12, z0 + h + 0.12), (rw - 0.12, rd - 0.12, 0.08), mats["wood_slats"], col=col, uv_scale=0.4)
    make_box(f"{prefix}_Fascia", (cx, cy - d * 0.5 - roof_overhang + 0.08, z0 + h + 0.04), (rw, 0.20, 0.64), mats["dark_fascia"], bevel=0.03, col=col)

    if open_front:
        fy = cy - d * 0.5 + 0.08
        gh = h - 0.30
        make_box(f"{prefix}_Glass_Front", (cx, fy, z0 + gh * 0.5), (w - wt * 2 - 0.2, 0.04, gh), mats["glass_clear"], col=col)
        n_bays = max(3, int(w // 2.4))
        for i in range(n_bays + 1):
            mx = (cx - w * 0.5 + wt) + i * ((w - wt * 2) / n_bays)
            make_box(f"{prefix}_Mullion_{i}", (mx, fy, z0 + gh * 0.5), (0.08, 0.12, gh), mats["charcoal_metal"], col=col)
        make_box(f"{prefix}_Transom_Top", (cx, fy, z0 + gh), (w - wt * 2, 0.12, 0.08), mats["charcoal_metal"], col=col)
        make_box(f"{prefix}_Transom_Bot", (cx, fy, z0 + 0.05), (w - wt * 2, 0.12, 0.08), mats["charcoal_metal"], col=col)
        for dx in (-0.85, 0.85):
            make_box(f"{prefix}_Door_Handle_{dx}", (cx + dx * 0.15, fy - 0.08, z0 + 1.0), (0.04, 0.06, 0.40), mats["galv_steel"], col=col)

    return z0, cy - d * 0.5 - roof_overhang


def build_canteen(cx, cy, mats, col):
    w, d, h = 13.5, 4.8, 2.95
    z0, front_y = build_shell("Canteen", cx, cy, w, d, h, mats, col, open_front=True)
    make_3d_text("Sign_Canteen", "CANTEEN", (cx, front_y - 0.06, z0 + h + 0.04), size=0.48, extrude=0.04, mat=mats["emissive_sign_warm"], col=col)

    # Interior counter & menu board
    make_box("Canteen_Counter", (cx, cy + 0.8, z0 + 0.48), (7.5, 0.80, 0.96), mats["wood_slats"], bevel=0.02, col=col)
    make_box("Canteen_Counter_Top", (cx, cy + 0.8, z0 + 0.98), (7.6, 0.90, 0.06), mats["concrete"], col=col)
    make_box("Canteen_Menu_Board", (cx, cy + 2.05, z0 + 1.95), (4.6, 0.08, 0.95), mats["dark_fascia"], col=col)
    make_3d_text("Canteen_Menu_Txt", "DRINKS • SNACKS • COFFEE", (cx, cy + 1.99, z0 + 1.95), size=0.24, extrude=0.02, mat=mats["emissive_sign_warm"], col=col)

    for px in (-2.4, 0.0, 2.4):
        make_tube(f"Canteen_Pend_Cord_{px}", (cx + px, cy + 0.8, z0 + h - 0.1), (cx + px, cy + 0.8, z0 + 1.95), 0.015, mats["charcoal_metal"], 6, col)
        make_cyl(f"Canteen_Pend_Shade_{px}", (cx + px, cy + 0.8, z0 + 1.90), 0.17, 0.14, mats["emissive_sign_warm"], 14, col)

    # Warm-lit patio canopy awning + 3 cafe tables & chairs
    awning = make_box("Canteen_Patio_Awning", (cx, cy - 3.3, z0 + 2.35), (w - 0.6, 2.2, 0.08), mats["emissive_sign_warm"], col=col)
    awning.rotation_euler = (math.radians(12), 0, 0)
    for tx in (cx - 3.8, cx, cx + 3.8):
        ty = cy - 3.4
        make_cyl(f"Patio_Table_Leg_{tx}", (tx, ty, z0 + 0.36), 0.05, 0.72, mats["charcoal_metal"], 10, col)
        make_cyl(f"Patio_Table_Top_{tx}", (tx, ty, z0 + 0.74), 0.56, 0.05, mats["warm_wood"], 20, col)
        for dx in (-0.72, 0.72):
            make_box(f"Patio_Chair_Seat_{tx}_{dx}", (tx + dx, ty, z0 + 0.44), (0.40, 0.40, 0.05), mats["warm_wood"], col=col)
            make_box(f"Patio_Chair_Back_{tx}_{dx}", (tx + dx + (0.17 if dx > 0 else -0.17), ty, z0 + 0.68), (0.05, 0.40, 0.40), mats["charcoal_metal"], col=col)


def build_toilet_shower(cx, cy, mats, col):
    w, d, h = 11.0, 4.8, 2.95
    z0, front_y = build_shell("Toilet", cx, cy, w, d, h, mats, col, open_front=False)
    fy = cy - d * 0.5 + 0.11
    make_box("Toilet_Wall_Front_L", (cx - 3.65, fy, z0 + h * 0.5), (3.7, 0.22, h), mats["stone_clad"], col=col)
    make_box("Toilet_Wall_Front_R", (cx + 3.65, fy, z0 + h * 0.5), (3.7, 0.22, h), mats["stone_clad"], col=col)
    make_box("Toilet_Wall_Front_Top", (cx, fy, z0 + h - 0.42), (3.8, 0.22, 0.85), mats["stone_clad"], col=col)
    for dx in (-0.85, 0.85):
        make_box(f"Toilet_Door_{dx}", (cx + dx, fy, z0 + 1.05), (1.55, 0.08, 2.1), mats["charcoal_metal"], bevel=0.015, col=col)
        make_box(f"Toilet_Door_Handle_{dx}", (cx + dx * 0.35, fy - 0.08, z0 + 1.0), (0.04, 0.06, 0.36), mats["galv_steel"], col=col)
    for sx in (-2.7, 2.7):
        make_box(f"Toilet_Sconce_{sx}", (cx + sx, fy - 0.15, z0 + 1.75), (0.18, 0.14, 0.28), mats["emissive_sign_warm"], col=col)
    for ix in (-3.4, -1.7, 1.7, 3.4):
        make_box(f"Toilet_Partition_{ix}", (cx + ix, cy + 1.0, z0 + 1.0), (0.06, 2.0, 2.0), mats["charcoal_metal"], col=col)
    make_box("Toilet_Vanity", (cx, cy + 1.85, z0 + 0.45), (3.2, 0.65, 0.90), mats["concrete"], col=col)
    make_box("Toilet_Mirror", (cx, cy + 2.18, z0 + 1.35), (2.8, 0.04, 0.85), mats["glass_clear"], col=col)

    make_3d_text("Sign_Toilet", "TOILET & SHOWER", (cx, front_y - 0.06, z0 + h + 0.04), size=0.42, extrude=0.04, mat=mats["emissive_sign_white"], col=col)


def build_waiting_lounge(cx, cy, mats, col):
    w, d, h = 14.0, 4.8, 2.95
    z0, front_y = build_shell("Lounge", cx, cy, w, d, h, mats, col, open_front=True)
    make_3d_text("Sign_Lounge", "WAITING LOUNGE", (cx, front_y - 0.06, z0 + h + 0.04), size=0.46, extrude=0.04, mat=mats["emissive_sign_white"], col=col)

    make_box("Lounge_Sofa_Back", (cx - 1.2, cy + 1.2, z0 + 0.26), (4.8, 0.90, 0.42), mats["sofa_beige"], bevel=0.05, col=col)
    make_box("Lounge_Sofa_Backrest", (cx - 1.2, cy + 1.60, z0 + 0.58), (4.8, 0.22, 0.50), mats["sofa_beige"], bevel=0.04, col=col)
    make_box("Lounge_Sofa_Side", (cx - 3.2, cy + 0.1, z0 + 0.26), (0.90, 2.2, 0.42), mats["sofa_beige"], bevel=0.05, col=col)
    make_box("Lounge_Coffee_Table", (cx - 1.0, cy - 0.1, z0 + 0.20), (1.9, 0.95, 0.34), mats["warm_wood"], bevel=0.02, col=col)
    make_box("Lounge_TV_Frame", (cx + 3.6, cy + 2.08, z0 + 1.55), (2.2, 0.08, 1.25), mats["dark_fascia"], col=col)
    make_box("Lounge_TV_Screen", (cx + 3.6, cy + 2.02, z0 + 1.55), (2.05, 0.04, 1.12), mats["emissive_tv"], col=col)


def build_rental_shop(cx, cy, mats, col):
    w, d, h = 10.5, 4.8, 2.95
    z0, front_y = build_shell("Rental", cx, cy, w, d, h, mats, col, open_front=True)
    make_3d_text("Sign_Rental", "RENTAL", (cx, front_y - 0.06, z0 + h + 0.14), size=0.44, extrude=0.04, mat=mats["emissive_sign_white"], col=col)
    make_3d_text("Sign_Rental_Sub", "SPORT • BALL • GLOVES", (cx, front_y - 0.06, z0 + h - 0.16), size=0.22, extrude=0.02, mat=mats["emissive_sign_warm"], col=col)

    make_box("Rental_Counter", (cx + 2.2, cy - 0.3, z0 + 0.48), (2.6, 0.70, 0.96), mats["wood_slats"], bevel=0.02, col=col)
    make_box("Rental_Shelf_Back", (cx - 1.5, cy + 1.85, z0 + 1.15), (4.8, 0.50, 2.1), mats["charcoal_metal"], col=col)
    for sz in (0.60, 1.15, 1.70):
        make_box(f"Rental_Shelf_Plank_{sz}", (cx - 1.5, cy + 1.72, z0 + sz), (4.6, 0.48, 0.06), mats["warm_wood"], col=col)
        for bx in (-3.2, -2.3, -1.4, -0.5, 0.4):
            ball_mat = mats["soccer_ball_white"] if int((bx + sz) * 10) % 2 == 0 else mats["soccer_ball_orange"]
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.14, location=(cx + bx, cy + 1.62, z0 + sz + 0.17))
            b = bpy.context.object
            b.name = f"Rental_Ball_{bx}_{sz}"
            b.data.materials.append(ball_mat)
            link_to_collection(b, col)


def main():
    clear_scene()
    mats = get_library()
    col = ensure_collection("Service_Buildings")

    y = -11.5
    build_canteen(-21.5, y, mats, col)
    build_toilet_shower(-7.0, y, mats, col)
    build_waiting_lounge(7.5, y, mats, col)
    build_rental_shop(21.5, y, mats, col)

    blend_path = os.path.join(BLEND_DIR, "service_buildings.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    export_glb(os.path.join(MODELS_DIR, "service_buildings.glb"))


if __name__ == "__main__":
    main()
