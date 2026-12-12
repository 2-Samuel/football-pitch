"""
Shared Geometry & UV Helpers for Football Facility 3D (Blender 5.3).
"""
import math
import bpy
from mathutils import Vector


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for col in list(bpy.data.collections):
        if col.users == 0:
            bpy.data.collections.remove(col)


def ensure_collection(name):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_to_collection(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def apply_box_uv(obj, scale=1.0):
    """Ensure object has a clean UV map using box projection."""
    mesh = obj.data
    if not hasattr(mesh, "uv_layers"):
        return
    if not mesh.uv_layers:
        mesh.uv_layers.new(name="UVMap")
    uv_layer = mesh.uv_layers.active.data
    verts = mesh.vertices
    for poly in mesh.polygons:
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop_idx in poly.loop_indices:
            v = verts[mesh.loops[loop_idx].vertex_index].co
            if az >= ax and az >= ay:
                uv = (v.x * scale, v.y * scale)
            elif ax >= ay and ax >= az:
                uv = (v.y * scale, v.z * scale)
            else:
                uv = (v.x * scale, v.z * scale)
            uv_layer[loop_idx].uv = uv


def make_box(name, loc, dims, mat=None, bevel=0.0, col=None, uv_scale=0.25):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        obj.data.materials.append(mat)
    if bevel > 0.0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        bpy.ops.object.modifier_apply(modifier=mod.name)
    apply_box_uv(obj, scale=uv_scale)
    if col:
        link_to_collection(obj, col)
    return obj


def make_cyl(name, loc, radius, depth, mat=None, vertices=20, col=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=radius, depth=depth, location=loc, rotation=rot
    )
    obj = bpy.context.object
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    apply_box_uv(obj, scale=0.5)
    if col:
        link_to_collection(obj, col)
    return obj


def make_tube(name, a, b, radius, mat=None, vertices=10, col=None):
    va, vb = Vector(a), Vector(b)
    d = vb - va
    if d.length < 1e-5:
        return None
    obj = make_cyl(name, (va + vb) * 0.5, radius, d.length, mat=mat, vertices=vertices, col=col)
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = d.to_track_quat("Z", "Y")
    return obj


def make_3d_text(
    name,
    text_str,
    loc,
    size=0.45,
    extrude=0.04,
    mat=None,
    rot=(math.radians(90), 0, 0),
    align="CENTER",
    col=None,
):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    obj = bpy.context.object
    obj.name = name
    obj.data.body = text_str
    obj.data.size = size
    obj.data.extrude = extrude
    obj.data.align_x = align
    obj.data.align_y = "CENTER"
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.object
    if mat:
        obj.data.materials.append(mat)
    if col:
        link_to_collection(obj, col)
    return obj


def export_glb(filepath, selected_only=False):
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format="GLB",
        use_selection=selected_only,
        export_apply=True,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_cameras=False,
        export_lights=False,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
    )
    print(f"Exported GLB: {filepath}")
