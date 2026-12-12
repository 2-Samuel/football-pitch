"""
Build Ornate Arched Mushola Landmark (rear-right), Realistic Varied Multi-Volume
Residential Houses (NO cube-and-cone placeholders), Street Lamps, and
Sculpted Rolling Mountain Skyline.
Exports: public/models/mushola_and_surroundings.glb
"""
import os
import sys
import math
import bpy
import bmesh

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
    apply_box_uv,
    export_glb,
)

PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
MODELS_DIR = os.path.join(PROJECT_ROOT, "public", "models")
BLEND_DIR = os.path.join(PROJECT_ROOT, "blender", "source")


def make_gable_roof(name, loc, w, d, ridge_h, mat, rot_z=0.0, col=None):
    """Create a proper architectural gabled roof with overhanging eaves."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    hw, hd = w * 0.5, d * 0.5
    v0 = bm.verts.new((-hw, -hd, 0.0))
    v1 = bm.verts.new((hw, -hd, 0.0))
    v2 = bm.verts.new((hw, hd, 0.0))
    v3 = bm.verts.new((-hw, hd, 0.0))
    r0 = bm.verts.new((-hw, 0.0, ridge_h))
    r1 = bm.verts.new((hw, 0.0, ridge_h))
    bm.faces.new((v0, v1, r1, r0))
    bm.faces.new((v2, v3, r0, r1))
    bm.faces.new((v3, v0, r0))
    bm.faces.new((v1, v2, r1))
    bm.faces.new((v3, v2, v1, v0))
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = (0, 0, rot_z)
    obj.data.materials.append(mat)
    apply_box_uv(obj, scale=0.35)
    if col:
        link_to_collection(obj, col)
    return obj


def make_hip_roof(name, loc, w, d, ridge_h, mat, rot_z=0.0, col=None):
    """Create a proper architectural hipped roof."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    hw, hd = w * 0.5, d * 0.5
    inset = min(hw, hd) * 0.65
    rx = max(0.3, hw - inset)
    v0 = bm.verts.new((-hw, -hd, 0.0))
    v1 = bm.verts.new((hw, -hd, 0.0))
    v2 = bm.verts.new((hw, hd, 0.0))
    v3 = bm.verts.new((-hw, hd, 0.0))
    r0 = bm.verts.new((-rx, 0.0, ridge_h))
    r1 = bm.verts.new((rx, 0.0, ridge_h))
    bm.faces.new((v0, v1, r1, r0))
    bm.faces.new((v2, v3, r0, r1))
    bm.faces.new((v3, v0, r0))
    bm.faces.new((v1, v2, r1))
    bm.faces.new((v3, v2, v1, v0))
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = (0, 0, rot_z)
    obj.data.materials.append(mat)
    apply_box_uv(obj, scale=0.35)
    if col:
        link_to_collection(obj, col)
    return obj


def build_mushola(mx, my, mats, col):
    w, d, h = 13.0, 10.0, 4.8
    z0 = 0.30

    # Stepped granite/concrete plinth & wide entrance steps
    make_box("Mushola_Plinth", (mx, my, 0.15), (w + 1.8, d + 2.4, 0.30), mats["concrete"], bevel=0.03, col=col)
    make_box("Mushola_Steps", (mx, my - d * 0.5 - 1.35, 0.10), (6.4, 1.2, 0.20), mats["tile_floor"], col=col)

    # Main prayer hall + corner pilasters
    make_box("Mushola_Body", (mx, my, z0 + h * 0.5), (w, d, h), mats["cream_stucco"], bevel=0.04, col=col)
    for dx in (-w * 0.5 + 0.2, w * 0.5 - 0.2):
        for dy in (-d * 0.5 + 0.2, d * 0.5 - 0.2):
            make_box(f"Mushola_Pilaster_{dx}_{dy}", (mx + dx, my + dy, z0 + h * 0.5), (0.65, 0.65, h + 0.15), mats["warm_beige_wall"], col=col)

    # Front Portico Columns & Arched Entrance Bays
    fy = my - d * 0.5 - 0.75
    for cx in (-4.4, -2.1, 2.1, 4.4):
        make_box(f"Mushola_Col_Base_{cx}", (mx + cx, fy, z0 + 0.25), (0.62, 0.62, 0.5), mats["stone_clad"], col=col)
        make_cyl(f"Mushola_Col_{cx}", (mx + cx, fy, z0 + 2.15), 0.22, 3.6, mats["cream_stucco"], 16, col)
    make_box("Mushola_Portico_Roof", (mx, my - d * 0.5 - 0.4, z0 + 4.1), (w * 0.85, 1.6, 0.35), mats["cream_stucco"], col=col)

    # Recessed arched central doors + warm interior glow
    wall_f = my - d * 0.5 - 0.02
    make_box("Mushola_Door_Frame", (mx, wall_f, z0 + 1.55), (3.2, 0.16, 3.1), mats["charcoal_metal"], col=col)
    make_box("Mushola_Door_Glass", (mx, wall_f - 0.02, z0 + 1.50), (2.9, 0.06, 2.85), mats["glass_clear"], col=col)
    make_box("Mushola_Interior_Glow", (mx, wall_f + 0.25, z0 + 1.65), (6.5, 0.2, 2.4), mats["emissive_interior"], col=col)

    for wx in (-4.2, 4.2):
        make_box(f"Mushola_Win_Frame_{wx}", (mx + wx, wall_f, z0 + 1.95), (1.3, 0.14, 2.2), mats["charcoal_metal"], col=col)
        make_box(f"Mushola_Win_Glass_{wx}", (mx + wx, wall_f - 0.02, z0 + 1.95), (1.1, 0.05, 2.0), mats["glass_clear"], col=col)
        make_cyl(f"Mushola_Win_Arch_{wx}", (mx + wx, wall_f, z0 + 3.05), 0.55, 0.14, mats["gold_trim"], 16, col, rot=(math.radians(90), 0, 0))

    # Dark Fascia + Illuminated "MUSHOLA" 3D Sign
    make_box("Mushola_Fascia", (mx, fy - 0.22, z0 + h - 0.10), (w + 0.6, 0.35, 0.90), mats["dark_fascia"], bevel=0.03, col=col)
    make_3d_text("Sign_Mushola", "MUSHOLA", (mx, fy - 0.42, z0 + h - 0.10), size=0.58, extrude=0.04, mat=mats["emissive_sign_warm"], col=col)

    # Roof Parapet & Octagonal Drum with Clerestory Windows
    make_box("Mushola_Roof", (mx, my, z0 + h + 0.38), (w + 0.8, d + 0.8, 0.32), mats["roof_corrugated"], col=col)
    make_cyl("Mushola_Dome_Drum", (mx, my, z0 + h + 1.05), 3.1, 1.05, mats["cream_stucco"], vertices=8, col=col)
    make_cyl("Mushola_Drum_Trim", (mx, my, z0 + h + 1.60), 3.25, 0.16, mats["gold_trim"], vertices=8, col=col)

    # Green & Gold Patterned Dome + Finial
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=2.95, location=(mx, my, z0 + h + 1.65))
    dome = bpy.context.object
    dome.name = "Mushola_Dome"
    dome.scale = (1.0, 1.0, 0.85)
    dome.data.materials.append(mats["mushola_dome"])
    apply_box_uv(dome, scale=0.35)
    link_to_collection(dome, col)

    make_tube("Mushola_Finial", (mx, my, z0 + h + 4.0), (mx, my, z0 + h + 5.2), 0.07, mats["gold_trim"], 10, col)
    make_cyl("Mushola_Finial_Orb", (mx, my, z0 + h + 4.45), 0.20, 0.20, mats["gold_trim"], 14, col)

    # Tall Minaret on Right-Rear Corner
    tx, ty = mx + w * 0.5 + 1.6, my + 1.2
    make_box("Minaret_Base", (tx, ty, 2.5), (2.1, 2.1, 5.0), mats["cream_stucco"], bevel=0.04, col=col)
    make_cyl("Minaret_Shaft", (tx, ty, 7.2), 0.88, 4.8, mats["cream_stucco"], vertices=8, col=col)
    make_cyl("Minaret_Balcony", (tx, ty, 9.6), 1.35, 0.42, mats["dark_fascia"], vertices=8, col=col)
    make_cyl("Minaret_Lantern", (tx, ty, 10.4), 0.70, 1.35, mats["emissive_sign_warm"], vertices=8, col=col)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.92, location=(tx, ty, 11.2))
    mdome = bpy.context.object
    mdome.name = "Minaret_Dome"
    mdome.scale = (1.0, 1.0, 1.15)
    mdome.data.materials.append(mats["mushola_dome"])
    link_to_collection(mdome, col)
    make_tube("Minaret_Finial", (tx, ty, 12.2), (tx, ty, 13.1), 0.045, mats["gold_trim"], 8, col)


def build_realistic_house(idx, hx, hy, yaw_deg, stories, w, d, wall_mat, roof_mat, mats, col):
    """Multi-volume realistic residential house with gabled/hipped roof, porch, windows, garden wall."""
    h = 3.2 if stories == 1 else 5.8
    yaw = math.radians(yaw_deg)

    # Main volume
    body = make_box(f"House_{idx}_Main", (hx, hy, h * 0.5), (w, d, h), wall_mat, bevel=0.03, col=col)
    body.rotation_euler = (0, 0, yaw)

    # Secondary side wing / garage porch for organic silhouette
    wing_w, wing_d, wing_h = w * 0.48, d * 0.65, 3.0
    dx = math.cos(yaw) * (w * 0.45) - math.sin(yaw) * (-d * 0.15)
    dy = math.sin(yaw) * (w * 0.45) + math.cos(yaw) * (-d * 0.15)
    wing = make_box(f"House_{idx}_Wing", (hx + dx, hy + dy, wing_h * 0.5), (wing_w, wing_d, wing_h), wall_mat, bevel=0.03, col=col)
    wing.rotation_euler = (0, 0, yaw)

    # Proper architectural hipped/gabled roofs with overhanging eaves
    if idx % 2 == 0:
        make_hip_roof(f"House_{idx}_RoofMain", (hx, hy, h), w + 0.9, d + 0.9, 2.2, roof_mat, yaw, col)
    else:
        make_gable_roof(f"House_{idx}_RoofMain", (hx, hy, h), w + 0.9, d + 0.9, 2.3, roof_mat, yaw, col)
    make_hip_roof(f"House_{idx}_RoofWing", (hx + dx, hy + dy, wing_h), wing_w + 0.7, wing_d + 0.7, 1.4, roof_mat, yaw, col)

    # Recessed framed windows & front door
    for wy_floor in ([1.6] if stories == 1 else [1.6, 4.3]):
        for wx_off in (-w * 0.25, w * 0.25):
            rx = hx + math.cos(yaw) * wx_off - math.sin(yaw) * (-d * 0.5 - 0.04)
            ry = hy + math.sin(yaw) * wx_off + math.cos(yaw) * (-d * 0.5 - 0.04)
            win = make_box(f"House_{idx}_Win_{wy_floor}_{wx_off}", (rx, ry, wy_floor), (1.35, 0.10, 1.25), mats["glass_tinted"], col=col)
            win.rotation_euler = (0, 0, yaw)

    # Low garden perimeter wall
    gw = make_box(f"House_{idx}_GardenWall", (hx, hy - d * 0.5 - 2.2, 0.55), (w + 2.5, 0.22, 1.1), mats["concrete"], col=col)
    gw.rotation_euler = (0, 0, yaw)


def build_street_lamps(mats, col):
    for lx in (-48, -28, -8, 16, 36, 54):
        ly = -29.2
        make_tube(f"StreetLamp_Pole_{lx}", (lx, ly, 0.0), (lx, ly, 6.2), 0.09, mats["charcoal_metal"], 10, col)
        make_tube(f"StreetLamp_Arm_{lx}", (lx, ly, 6.1), (lx, ly - 1.1, 6.35), 0.06, mats["charcoal_metal"], 8, col)
        make_box(f"StreetLamp_Head_{lx}", (lx, ly - 1.2, 6.3), (0.45, 0.75, 0.14), mats["emissive_sign_warm"], col=col)


def build_sculpted_horizon_hills(mats, col):
    """Create a continuous sculpted mountain/hill ridge around the distant horizon."""
    mesh = bpy.data.meshes.new("Horizon_Hills_Mesh")
    bm = bmesh.new()
    segs = 72
    rings = 5
    radii = [105.0, 125.0, 150.0, 185.0, 230.0]

    grid = []
    for r_idx, rad in enumerate(radii):
        ring_verts = []
        for s in range(segs):
            ang = (s / segs) * 2.0 * math.pi
            x = math.cos(ang) * rad
            y = math.sin(ang) * rad + 20.0
            # Higher rolling hills in North/West/East, lower in South-front
            north_weight = max(0.15, (math.sin(ang) + 1.0) * 0.5)
            ridge = (
                math.sin(ang * 3.0 + 0.5) * 6.5
                + math.cos(ang * 7.0 - 1.2) * 3.8
                + math.sin(ang * 13.0) * 1.8
            )
            if r_idx == 0:
                z = -0.5
            elif r_idx == 1:
                z = (6.0 + ridge * 0.45) * north_weight
            elif r_idx == 2:
                z = (15.0 + ridge * 0.9) * north_weight
            elif r_idx == 3:
                z = (22.0 + ridge * 1.1) * north_weight
            else:
                z = -2.0
            ring_verts.append(bm.verts.new((x, y, z)))
        grid.append(ring_verts)

    for r_idx in range(rings - 1):
        for s in range(segs):
            ns = (s + 1) % segs
            bm.faces.new((
                grid[r_idx][s],
                grid[r_idx][ns],
                grid[r_idx + 1][ns],
                grid[r_idx + 1][s],
            ))

    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Distant_Hill_Ridge", mesh)
    obj.data.materials.append(mats["hill_green"])
    link_to_collection(obj, col)


def build_surroundings(mats, col):
    make_box("Surrounding_Ground", (0, 20, -0.55), (420, 420, 0.4), mats["grass_lawn"], col=col, uv_scale=0.02)

    wall_mats = [mats["cream_stucco"], mats["warm_beige_wall"], mats["sage_wall"]]
    roof_mats = [mats["terracotta"], mats["roof_brown"], mats["roof_grey"]]

    houses = [
        (-56, 34, 8, 2, 11, 8),
        (-42, 46, -4, 1, 10, 7.5),
        (-25, 48, 3, 2, 12, 8.5),
        (-8, 49, -6, 1, 10.5, 8),
        (10, 48, 5, 2, 11.5, 8),
        (46, 44, -10, 2, 12, 8.5),
        (58, 26, -82, 1, 10, 7.5),
        (56, 2, -92, 2, 11, 8),
        (54, -18, -86, 1, 10, 7.5),
        (-56, 12, 86, 2, 11, 8),
        (-55, -12, 93, 1, 10, 8),
        (-36, 64, 12, 2, 12, 9),
        (2, 66, -5, 2, 13, 8.5),
        (36, 62, 6, 1, 11, 8),
    ]
    for i, (hx, hy, yaw, st, w, d) in enumerate(houses):
        build_realistic_house(
            i, hx, hy, yaw, st, w, d,
            wall_mats[i % len(wall_mats)],
            roof_mats[i % len(roof_mats)],
            mats, col
        )

    build_sculpted_horizon_hills(mats, col)


def main():
    clear_scene()
    mats = get_library()
    col = ensure_collection("Mushola_And_Surroundings")

    build_mushola(22.5, 37.5, mats, col)
    build_street_lamps(mats, col)
    build_surroundings(mats, col)

    blend_path = os.path.join(BLEND_DIR, "mushola_and_surroundings.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    export_glb(os.path.join(MODELS_DIR, "mushola_and_surroundings.glb"))


if __name__ == "__main__":
    main()
