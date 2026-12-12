"""
Build Site Podium, Roads, Parking, LARGE Dominant Artificial Turf Pitch (54m x 34m),
Goals, Fence, Perimeter Banners, Scoreboard, and 6 Floodlight Masts.
Exports: public/models/site_and_pitch.glb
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
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(BLEND_DIR, exist_ok=True)


def create_turf_plane(name, cx, cy, w, d, z, mat, col):
    """Create pitch turf slab with exact [0..1] UV mapping on top face."""
    obj = make_box(name, (cx, cy, z), (w, d, 0.22), mat=mat, bevel=0.04, col=col)
    mesh = obj.data
    uv_layer = mesh.uv_layers.active.data
    verts = mesh.vertices
    min_x, max_x = cx - w * 0.5, cx + w * 0.5
    min_y, max_y = cy - d * 0.5, cy + d * 0.5
    for poly in mesh.polygons:
        for loop_idx in poly.loop_indices:
            v = verts[mesh.loops[loop_idx].vertex_index].co
            u = (v.x - min_x) / w
            vv = (v.y - min_y) / d
            uv_layer[loop_idx].uv = (u, vv)
    return obj


def build_pitch_markings(cx, cy, pw, pd, z_top, mat, col):
    """Build crisp 3D flush pitch markings for a 54m x 34m pitch."""
    hw, hd = pw * 0.5 - 0.8, pd * 0.5 - 0.8
    lw = 0.14
    t = 0.02

    # Touchlines & Goal lines
    make_box("Pitch_Line_Left", (cx - hw, cy, z_top), (lw, hd * 2, t), mat, col=col)
    make_box("Pitch_Line_Right", (cx + hw, cy, z_top), (lw, hd * 2, t), mat, col=col)
    make_box("Pitch_Line_Front", (cx, cy - hd, z_top), (hw * 2 + lw, lw, t), mat, col=col)
    make_box("Pitch_Line_Back", (cx, cy + hd, z_top), (hw * 2 + lw, lw, t), mat, col=col)

    # Halfway line
    make_box("Pitch_Halfway_Line", (cx, cy, z_top), (hw * 2, lw, t), mat, col=col)

    # Center circle & spot
    bpy.ops.mesh.primitive_torus_add(
        major_radius=4.5, minor_radius=0.07, major_segments=64, minor_segments=8,
        location=(cx, cy, z_top)
    )
    cc = bpy.context.object
    cc.name = "Pitch_Centre_Circle"
    cc.scale = (1.0, 1.0, 0.25)
    cc.data.materials.append(mat)
    link_to_collection(cc, col)
    make_cyl("Pitch_Centre_Spot", (cx, cy, z_top), 0.16, t, mat, vertices=20, col=col)

    # Penalty areas, goal areas, penalty spots at both ends
    for sign in (-1, 1):
        gy = cy + sign * hd
        inward = -sign
        pb_w, pb_d = 16.0, 6.2
        make_box(f"PenBox_Front_{sign}", (cx, gy + inward * pb_d, z_top), (pb_w + lw, lw, t), mat, col=col)
        make_box(f"PenBox_L_{sign}", (cx - pb_w * 0.5, gy + inward * pb_d * 0.5, z_top), (lw, pb_d, t), mat, col=col)
        make_box(f"PenBox_R_{sign}", (cx + pb_w * 0.5, gy + inward * pb_d * 0.5, z_top), (lw, pb_d, t), mat, col=col)

        gb_w, gb_d = 7.6, 2.5
        make_box(f"GoalBox_Front_{sign}", (cx, gy + inward * gb_d, z_top), (gb_w + lw, lw, t), mat, col=col)
        make_box(f"GoalBox_L_{sign}", (cx - gb_w * 0.5, gy + inward * gb_d * 0.5, z_top), (lw, gb_d, t), mat, col=col)
        make_box(f"GoalBox_R_{sign}", (cx + gb_w * 0.5, gy + inward * gb_d * 0.5, z_top), (lw, gb_d, t), mat, col=col)

        make_cyl(f"PenSpot_{sign}", (cx, gy + inward * 4.5, z_top), 0.12, t, mat, vertices=16, col=col)


def build_goal(name_prefix, gx, gy, sign, z_base, white_mat, net_mat, col):
    gw = 5.4
    gh = 2.25
    gd = 1.35
    hw = gw * 0.5
    out = sign

    make_tube(f"{name_prefix}_Post_L", (gx - hw, gy, z_base), (gx - hw, gy, z_base + gh), 0.065, white_mat, 12, col)
    make_tube(f"{name_prefix}_Post_R", (gx + hw, gy, z_base), (gx + hw, gy, z_base + gh), 0.065, white_mat, 12, col)
    make_tube(f"{name_prefix}_Crossbar", (gx - hw, gy, z_base + gh), (gx + hw, gy, z_base + gh), 0.065, white_mat, 12, col)

    by = gy + out * gd
    make_tube(f"{name_prefix}_Base_L", (gx - hw, gy, z_base + 0.03), (gx - hw, by, z_base + 0.03), 0.04, white_mat, 10, col)
    make_tube(f"{name_prefix}_Base_R", (gx + hw, gy, z_base + 0.03), (gx + hw, by, z_base + 0.03), 0.04, white_mat, 10, col)
    make_tube(f"{name_prefix}_Base_Back", (gx - hw, by, z_base + 0.03), (gx + hw, by, z_base + 0.03), 0.04, white_mat, 10, col)
    make_tube(f"{name_prefix}_Top_L", (gx - hw, gy, z_base + gh), (gx - hw, by, z_base + gh * 0.92), 0.04, white_mat, 10, col)
    make_tube(f"{name_prefix}_Top_R", (gx + hw, gy, z_base + gh), (gx + hw, by, z_base + gh * 0.92), 0.04, white_mat, 10, col)
    make_tube(f"{name_prefix}_Back_L", (gx - hw, by, z_base + 0.03), (gx - hw, by, z_base + gh * 0.92), 0.04, white_mat, 10, col)
    make_tube(f"{name_prefix}_Back_R", (gx + hw, by, z_base + 0.03), (gx + hw, by, z_base + gh * 0.92), 0.04, white_mat, 10, col)
    make_tube(f"{name_prefix}_Back_Top", (gx - hw, by, z_base + gh * 0.92), (gx + hw, by, z_base + gh * 0.92), 0.04, white_mat, 10, col)

    make_box(f"{name_prefix}_Net_Back", (gx, by, z_base + gh * 0.46), (gw, 0.02, gh * 0.92), net_mat, col=col, uv_scale=0.6)
    make_box(f"{name_prefix}_Net_SideL", (gx - hw, (gy + by) * 0.5, z_base + gh * 0.46), (0.02, gd, gh * 0.92), net_mat, col=col, uv_scale=0.6)
    make_box(f"{name_prefix}_Net_SideR", (gx + hw, (gy + by) * 0.5, z_base + gh * 0.46), (0.02, gd, gh * 0.92), net_mat, col=col, uv_scale=0.6)
    make_box(f"{name_prefix}_Net_Top", (gx, (gy + by) * 0.5, z_base + gh * 0.94), (gw, gd, 0.02), net_mat, col=col, uv_scale=0.6)


def build_perimeter_fence(cx, cy, fw, fd, z_base, mats, col):
    x0, x1 = cx - fw * 0.5, cx + fw * 0.5
    y0, y1 = cy - fd * 0.5, cy + fd * 0.5
    h_fence = 3.8
    dark = mats["charcoal_metal"]
    mesh_mat = mats["chainlink"]

    xs = [x0 + i * (fw / 20) for i in range(21)]
    ys = [y0 + i * (fd / 14) for i in range(15)]
    for x in xs:
        make_tube("Fence_Post_S", (x, y0, z_base), (x, y0, z_base + h_fence), 0.055, dark, 8, col)
        make_tube("Fence_Post_N", (x, y1, z_base), (x, y1, z_base + h_fence), 0.055, dark, 8, col)
    for y in ys[1:-1]:
        make_tube("Fence_Post_W", (x0, y, z_base), (x0, y, z_base + h_fence), 0.055, dark, 8, col)
        make_tube("Fence_Post_E", (x1, y, z_base), (x1, y, z_base + h_fence), 0.055, dark, 8, col)

    for hz in (1.1, 2.45, h_fence):
        make_tube("Fence_Rail_S", (x0, y0, z_base + hz), (x1, y0, z_base + hz), 0.035, dark, 8, col)
        make_tube("Fence_Rail_N", (x0, y1, z_base + hz), (x1, y1, z_base + hz), 0.035, dark, 8, col)
        make_tube("Fence_Rail_W", (x0, y0, z_base + hz), (x0, y1, z_base + hz), 0.035, dark, 8, col)
        make_tube("Fence_Rail_E", (x1, y0, z_base + hz), (x1, y1, z_base + hz), 0.035, dark, 8, col)

    mh = h_fence - 1.05
    mz = z_base + 1.05 + mh * 0.5
    make_box("Fence_Mesh_S", (cx, y0, mz), (fw, 0.02, mh), mesh_mat, col=col, uv_scale=0.35)
    make_box("Fence_Mesh_N", (cx, y1, mz), (fw, 0.02, mh), mesh_mat, col=col, uv_scale=0.35)
    make_box("Fence_Mesh_W", (x0, cy, mz), (0.02, fd, mh), mesh_mat, col=col, uv_scale=0.35)
    make_box("Fence_Mesh_E", (x1, cy, mz), (0.02, fd, mh), mesh_mat, col=col, uv_scale=0.35)

    # Blue perimeter sponsor banners
    bh = 1.05
    bz = z_base + bh * 0.5
    make_box("Banner_North", (cx, y1 - 0.06, bz), (fw - 0.4, 0.06, bh), mats["banner_blue"], col=col)
    make_box("Banner_East", (x1 - 0.06, cy, bz), (0.06, fd - 0.4, bh), mats["banner_blue"], col=col)
    make_box("Banner_South", (cx, y0 + 0.06, bz), (fw - 0.4, 0.06, bh), mats["banner_blue"], col=col)

    make_3d_text(
        "Banner_Text_N", "MINI-SOCCER   |   SPORT • HEALTH • FRIENDSHIP",
        (cx, y1 - 0.11, bz), size=0.55, extrude=0.02,
        mat=mats["safety_yellow"], rot=(math.radians(90), 0, 0), col=col
    )
    make_3d_text(
        "Banner_Text_E", "MINI-SOCCER   •   SPORT HEALTH FRIENDSHIP",
        (x1 - 0.11, cy, bz), size=0.45, extrude=0.02,
        mat=mats["safety_yellow"], rot=(math.radians(90), 0, math.radians(-90)), col=col
    )


def build_scoreboard(cx, y_pos, mats, col):
    dark = mats["charcoal_metal"]
    for dx in (-2.8, 2.8):
        make_tube(f"Scoreboard_Col_{dx}", (cx + dx, y_pos, 0.2), (cx + dx, y_pos, 6.8), 0.15, dark, 12, col)
    make_box("Scoreboard_Cabinet", (cx, y_pos, 5.6), (7.2, 0.48, 3.1), mats["dark_fascia"], bevel=0.04, col=col)
    make_box("Scoreboard_Face", (cx, y_pos - 0.25, 5.6), (6.7, 0.04, 2.7), mats["charcoal_metal"], col=col)
    make_3d_text(
        "Scoreboard_Teams", "HOME        AWAY",
        (cx, y_pos - 0.29, 6.45), size=0.46, extrude=0.02,
        mat=mats["emissive_sign_white"], rot=(math.radians(90), 0, 0), col=col
    )
    make_3d_text(
        "Scoreboard_Score", "0   :   0",
        (cx, y_pos - 0.29, 5.60), size=0.82, extrude=0.02,
        mat=mats["emissive_scoreboard"], rot=(math.radians(90), 0, 0), col=col
    )
    make_3d_text(
        "Scoreboard_Time", "00:00",
        (cx, y_pos - 0.29, 4.75), size=0.50, extrude=0.02,
        mat=mats["emissive_sign_warm"], rot=(math.radians(90), 0, 0), col=col
    )


def build_floodlights(cx, cy, mats, col):
    mast_coords = [
        (cx - 29.0, cy - 17.5, 0.65),
        (cx - 29.0, cy + 17.5, 0.65),
        (cx - 29.0, cy, 0.65),
        (cx + 29.0, cy - 17.5, -0.65),
        (cx + 29.0, cy + 17.5, -0.65),
        (cx + 29.0, cy, -0.65),
    ]
    dark = mats["charcoal_metal"]
    for idx, (mx, my, yaw) in enumerate(mast_coords):
        make_box(f"Flood_Base_{idx}", (mx, my, 0.35), (0.75, 0.75, 0.7), mats["concrete"], bevel=0.04, col=col)
        make_tube(f"Flood_Pole_Lower_{idx}", (mx, my, 0.5), (mx, my, 7.0), 0.17, dark, 12, col)
        make_tube(f"Flood_Pole_Upper_{idx}", (mx, my, 6.9), (mx, my, 12.8), 0.12, dark, 12, col)
        make_box(f"Flood_Crossbar_{idx}", (mx, my, 12.8), (2.4, 0.18, 0.16), dark, col=col)
        head = make_box(f"Flood_Head_{idx}", (mx, my, 13.15), (2.3, 0.45, 0.90), mats["dark_fascia"], bevel=0.03, col=col)
        head.rotation_euler = (math.radians(28), 0, yaw)
        lens = make_box(f"Flood_Lens_{idx}", (mx, my, 13.15), (2.1, 0.48, 0.76), mats["emissive_floodlight"], col=col)
        lens.rotation_euler = (math.radians(28), 0, yaw)


def main():
    clear_scene()
    mats = get_library()
    col_site = ensure_collection("Site_And_Pitch")

    # 1. Site Podium, Foreground Road, Parking Apron
    make_box("Site_Podium", (0, 6, -0.25), (96, 78, 0.5), mats["concrete"], bevel=0.12, col=col_site, uv_scale=0.07)
    make_box("Perimeter_Road", (0, -34.0, -0.18), (150, 11, 0.3), mats["asphalt"], col=col_site, uv_scale=0.10)
    for rx in range(-66, 68, 7):
        make_box(f"Road_Dash_{rx}", (rx, -34.0, -0.02), (3.4, 0.16, 0.02), mats["line_white"], col=col_site)

    # Parking Asphalt & Bay Lines (y = -18.5)
    make_box("Parking_Asphalt", (-3, -18.5, 0.03), (76, 12.5, 0.10), mats["asphalt"], col=col_site, uv_scale=0.12)
    for px in range(-32, 0, 3):
        make_box(f"Parking_Line_L_{px}", (px, -17.5, 0.09), (0.09, 5.2, 0.02), mats["line_white"], col=col_site)
    for px in range(10, 26, 3):
        make_box(f"Parking_Line_R_{px}", (px, -17.5, 0.09), (0.09, 4.5, 0.02), mats["line_white"], col=col_site)

    # Pedestrian walkway in front of service buildings
    make_box("Service_Walkway", (0, -8.5, 0.08), (74, 3.2, 0.12), mats["tile_floor"], bevel=0.03, col=col_site, uv_scale=0.35)

    # 2. LARGE DOMINANT Artificial Turf Pitch (54m x 34m centered at (0, 12.5))
    pcx, pcy = 0.0, 12.5
    pw, pd = 54.0, 34.0
    create_turf_plane("Artificial_Turf_Pitch", pcx, pcy, pw, pd, 0.12, mats["pitch_turf"], col_site)
    build_pitch_markings(pcx, pcy, pw, pd, 0.24, mats["line_white"], col_site)

    # 3. Goals at front (y = -3.7) and rear (y = 28.7)
    build_goal("Goal_South", pcx, pcy - pd * 0.5 + 0.8, -1, 0.23, mats["line_white"], mats["goal_net"], col_site)
    build_goal("Goal_North", pcx, pcy + pd * 0.5 - 0.8, 1, 0.23, mats["line_white"], mats["goal_net"], col_site)

    # 4. Perimeter Fence & Sponsor Banners
    build_perimeter_fence(pcx, pcy, pw + 2.4, pd + 2.4, 0.18, mats, col_site)

    # 5. Rear Scoreboard & 6 Floodlight Masts
    build_scoreboard(pcx - 4.5, pcy + pd * 0.5 + 2.4, mats, col_site)
    build_floodlights(pcx, pcy, mats, col_site)

    blend_path = os.path.join(BLEND_DIR, "site_and_pitch.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    export_glb(os.path.join(MODELS_DIR, "site_and_pitch.glb"))


if __name__ == "__main__":
    main()
