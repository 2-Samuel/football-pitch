"""
Shared PBR Material Library for Football Facility 3D (Blender 5.3).
Loads procedural/generated 4K & 2K textures from blender/textures/.
"""
import os
import bpy

TEX_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "textures")
)

_IMAGE_CACHE = {}


def load_image(filename, colorspace="sRGB"):
    if filename in _IMAGE_CACHE:
        return _IMAGE_CACHE[filename]
    path = os.path.join(TEX_DIR, filename)
    if not os.path.exists(path):
        print(f"WARNING: Texture not found: {path}")
        return None
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = colorspace
    _IMAGE_CACHE[filename] = img
    return img


def get_or_create_mat(name, builder_fn):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    builder_fn(mat)
    return mat


def _clear_and_get_bsdf(mat):
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (400, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt, bsdf, out


def make_pbr_tex_mat(
    name,
    albedo_file=None,
    normal_file=None,
    rough_file=None,
    base_color=(0.8, 0.8, 0.8),
    metallic=0.0,
    roughness=0.6,
    uv_scale=(1.0, 1.0),
    normal_strength=1.0,
    alpha_blend=False,
):
    def _build(mat):
        nt, bsdf, _ = _clear_and_get_bsdf(mat)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        mat.diffuse_color = (*base_color, 1.0)

        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        tex_coord.location = (-800, 0)
        mapping = nt.nodes.new("ShaderNodeMapping")
        mapping.location = (-600, 0)
        mapping.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
        nt.links.new(tex_coord.outputs["UV"], mapping.inputs["Vector"])

        if albedo_file:
            img = load_image(albedo_file, "sRGB")
            if img:
                tex = nt.nodes.new("ShaderNodeTexImage")
                tex.image = img
                tex.location = (-320, 220)
                nt.links.new(mapping.outputs["Vector"], tex.inputs["Vector"])
                nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
                if alpha_blend:
                    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
                    if hasattr(mat, "blend_method"):
                        mat.blend_method = "CLIP"
                    if hasattr(mat, "alpha_threshold"):
                        mat.alpha_threshold = 0.35
        else:
            bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)

        if rough_file:
            img = load_image(rough_file, "Non-Color")
            if img:
                tex = nt.nodes.new("ShaderNodeTexImage")
                tex.image = img
                tex.location = (-320, -40)
                nt.links.new(mapping.outputs["Vector"], tex.inputs["Vector"])
                nt.links.new(tex.outputs["Color"], bsdf.inputs["Roughness"])

        if normal_file:
            img = load_image(normal_file, "Non-Color")
            if img:
                tex = nt.nodes.new("ShaderNodeTexImage")
                tex.image = img
                tex.location = (-320, -300)
                nt.links.new(mapping.outputs["Vector"], tex.inputs["Vector"])
                nmap = nt.nodes.new("ShaderNodeNormalMap")
                nmap.location = (-100, -300)
                nmap.inputs["Strength"].default_value = normal_strength
                nt.links.new(tex.outputs["Color"], nmap.inputs["Color"])
                nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    return get_or_create_mat(name, _build)


def make_solid_mat(
    name,
    color=(0.8, 0.8, 0.8),
    metallic=0.0,
    roughness=0.5,
    emission=None,
    emission_strength=0.0,
    alpha=1.0,
    ior=1.45,
):
    def _build(mat):
        _, bsdf, _ = _clear_and_get_bsdf(mat)
        mat.diffuse_color = (*color, alpha)
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["IOR"].default_value = ior
        if alpha < 1.0:
            bsdf.inputs["Alpha"].default_value = alpha
            if hasattr(mat, "blend_method"):
                mat.blend_method = "BLEND"
        if emission is not None and emission_strength > 0.0:
            bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength

    return get_or_create_mat(name, _build)


def get_library():
    """Return dictionary of all standard architectural PBR materials."""
    return {
        "pitch_turf": make_pbr_tex_mat(
            "PBR_Pitch_Turf",
            albedo_file="pitch_turf_albedo.png",
            normal_file="pitch_turf_normal.png",
            rough_file="pitch_turf_roughness.png",
            base_color=(0.06, 0.28, 0.05),
            roughness=0.78,
            uv_scale=(1.0, 1.0),
            normal_strength=0.85,
        ),
        "asphalt": make_pbr_tex_mat(
            "PBR_Asphalt",
            albedo_file="asphalt_albedo.png",
            normal_file="asphalt_normal.png",
            rough_file="asphalt_roughness.png",
            base_color=(0.08, 0.085, 0.09),
            roughness=0.85,
            uv_scale=(8.0, 8.0),
            normal_strength=0.9,
        ),
        "concrete": make_pbr_tex_mat(
            "PBR_Concrete",
            albedo_file="concrete_albedo.png",
            normal_file="concrete_normal.png",
            base_color=(0.56, 0.54, 0.50),
            roughness=0.78,
            uv_scale=(4.0, 4.0),
            normal_strength=0.7,
        ),
        "tile_floor": make_pbr_tex_mat(
            "PBR_Tile_Floor",
            albedo_file="tile_floor_albedo.png",
            normal_file="tile_floor_normal.png",
            base_color=(0.68, 0.65, 0.60),
            roughness=0.32,
            uv_scale=(4.0, 4.0),
            normal_strength=0.6,
        ),
        "wood_slats": make_pbr_tex_mat(
            "PBR_Wood_Slats",
            albedo_file="wood_slat_albedo.png",
            normal_file="wood_slat_normal.png",
            base_color=(0.45, 0.24, 0.10),
            roughness=0.52,
            uv_scale=(2.0, 2.0),
            normal_strength=0.85,
        ),
        "roof_corrugated": make_pbr_tex_mat(
            "PBR_Roof_Corrugated",
            normal_file="roof_corrugated_normal.png",
            base_color=(0.11, 0.13, 0.16),
            metallic=0.75,
            roughness=0.35,
            uv_scale=(6.0, 6.0),
            normal_strength=1.1,
        ),
        "chainlink": make_pbr_tex_mat(
            "PBR_Chainlink_Fence",
            albedo_file="chainlink_fence.png",
            base_color=(0.25, 0.27, 0.29),
            metallic=0.8,
            roughness=0.35,
            uv_scale=(14.0, 4.0),
            alpha_blend=True,
        ),
        "goal_net": make_pbr_tex_mat(
            "PBR_Goal_Net",
            albedo_file="goal_net.png",
            base_color=(0.94, 0.94, 0.94),
            metallic=0.0,
            roughness=0.6,
            uv_scale=(6.0, 3.0),
            alpha_blend=True,
        ),
        "mushola_dome": make_pbr_tex_mat(
            "PBR_Mushola_Dome",
            albedo_file="mushola_dome_albedo.png",
            base_color=(0.03, 0.32, 0.14),
            metallic=0.35,
            roughness=0.25,
            uv_scale=(2.0, 2.0),
        ),
        "line_white": make_solid_mat("Pitch_Line_White", (0.95, 0.96, 0.93), 0.0, 0.55),
        "charcoal_metal": make_solid_mat("Charcoal_Metal", (0.045, 0.055, 0.065), 0.65, 0.36),
        "galv_steel": make_solid_mat("Galvanized_Steel", (0.55, 0.58, 0.60), 0.85, 0.28),
        "dark_fascia": make_solid_mat("Dark_Fascia", (0.04, 0.045, 0.055), 0.25, 0.42),
        "cream_stucco": make_solid_mat("Cream_Stucco", (0.88, 0.85, 0.78), 0.0, 0.78),
        "warm_beige_wall": make_solid_mat("Warm_Beige_Wall", (0.80, 0.74, 0.64), 0.0, 0.80),
        "sage_wall": make_solid_mat("Sage_Stucco_Wall", (0.74, 0.78, 0.72), 0.0, 0.80),
        "stone_clad": make_solid_mat("Stone_Cladding", (0.34, 0.33, 0.31), 0.0, 0.82),
        "glass_clear": make_solid_mat("Arch_Glass_Clear", (0.14, 0.28, 0.34), 0.15, 0.08, alpha=0.38, ior=1.52),
        "glass_tinted": make_solid_mat("Arch_Glass_Tinted", (0.08, 0.18, 0.24), 0.2, 0.06, alpha=0.52, ior=1.52),
        "seat_blue": make_solid_mat("Stadium_Seat_Blue", (0.02, 0.18, 0.82), 0.05, 0.32),
        "banner_blue": make_solid_mat("Sponsor_Banner_Blue", (0.03, 0.14, 0.45), 0.05, 0.45),
        "gold_trim": make_solid_mat("Gold_Trim", (0.85, 0.65, 0.15), 0.88, 0.22),
        "barrier_red": make_solid_mat("Barrier_Red", (0.82, 0.08, 0.06), 0.1, 0.35),
        "safety_yellow": make_solid_mat("Safety_Yellow", (0.95, 0.62, 0.04), 0.05, 0.40),
        "terracotta": make_solid_mat("Terracotta_Roof", (0.58, 0.20, 0.10), 0.0, 0.68),
        "roof_brown": make_solid_mat("Roof_Brown_Tile", (0.28, 0.16, 0.10), 0.0, 0.72),
        "roof_grey": make_solid_mat("Roof_Slate_Grey", (0.20, 0.22, 0.25), 0.05, 0.62),
        "sofa_beige": make_solid_mat("Sofa_Beige_Fabric", (0.76, 0.69, 0.58), 0.0, 0.88),
        "warm_wood": make_solid_mat("Warm_Wood", (0.36, 0.18, 0.07), 0.0, 0.48),
        "soil_dark": make_solid_mat("Garden_Soil", (0.12, 0.08, 0.05), 0.0, 0.92),
        "grass_lawn": make_solid_mat("Landscape_Grass", (0.06, 0.23, 0.06), 0.0, 0.88),
        "hill_green": make_solid_mat("Distant_Hill_BlueGreen", (0.11, 0.23, 0.24), 0.0, 0.92),
        "emissive_sign_warm": make_solid_mat(
            "Emissive_Sign_Warm", (1.0, 0.82, 0.45), 0.0, 0.2,
            emission=(1.0, 0.78, 0.38), emission_strength=2.2
        ),
        "emissive_sign_white": make_solid_mat(
            "Emissive_Sign_White", (0.96, 0.97, 1.0), 0.0, 0.2,
            emission=(0.95, 0.97, 1.0), emission_strength=1.8
        ),
        "emissive_floodlight": make_solid_mat(
            "Emissive_Floodlight_LED", (0.98, 0.98, 1.0), 0.0, 0.1,
            emission=(0.95, 0.97, 1.0), emission_strength=4.0
        ),
        "emissive_interior": make_solid_mat(
            "Emissive_Interior_Warm", (1.0, 0.86, 0.60), 0.0, 0.2,
            emission=(1.0, 0.82, 0.52), emission_strength=2.5
        ),
        "emissive_tv": make_solid_mat(
            "Emissive_TV_Screen", (0.15, 0.45, 0.85), 0.0, 0.1,
            emission=(0.20, 0.55, 0.95), emission_strength=1.6
        ),
        "emissive_scoreboard": make_solid_mat(
            "Emissive_Scoreboard_Digits", (1.0, 0.65, 0.08), 0.0, 0.2,
            emission=(1.0, 0.58, 0.05), emission_strength=2.4
        ),
        "car_white": make_solid_mat("Car_Paint_White", (0.92, 0.93, 0.95), 0.35, 0.14),
        "car_black": make_solid_mat("Car_Paint_Black", (0.03, 0.035, 0.045), 0.55, 0.12),
        "car_silver": make_solid_mat("Car_Paint_Silver", (0.68, 0.71, 0.75), 0.80, 0.18),
        "car_grey": make_solid_mat("Car_Paint_Grey", (0.24, 0.26, 0.29), 0.60, 0.16),
        "moto_red": make_solid_mat("Moto_Paint_Red", (0.68, 0.06, 0.05), 0.45, 0.18),
        "tire_rubber": make_solid_mat("Tire_Rubber", (0.04, 0.04, 0.045), 0.0, 0.82),
        "headlight": make_solid_mat(
            "Car_Headlight", (0.95, 0.97, 1.0), 0.1, 0.05,
            emission=(0.95, 0.97, 1.0), emission_strength=1.2
        ),
        "taillight": make_solid_mat(
            "Car_Taillight", (0.85, 0.05, 0.04), 0.1, 0.1,
            emission=(0.9, 0.06, 0.04), emission_strength=1.0
        ),
        "bark": make_solid_mat("Tree_Bark", (0.22, 0.14, 0.08), 0.0, 0.88),
        "foliage_green": make_solid_mat("Tree_Foliage_Green", (0.05, 0.24, 0.06), 0.0, 0.72),
        "foliage_light": make_solid_mat("Tree_Foliage_Light", (0.09, 0.33, 0.08), 0.0, 0.70),
        "foliage_dark": make_solid_mat("Tree_Foliage_Dark", (0.03, 0.16, 0.04), 0.0, 0.75),
        "foliage_palm": make_solid_mat("Palm_Frond_Green", (0.07, 0.30, 0.07), 0.0, 0.65),
        "flower_red": make_solid_mat("Flower_Red", (0.82, 0.12, 0.14), 0.0, 0.65),
        "flower_yellow": make_solid_mat("Flower_Yellow", (0.95, 0.75, 0.08), 0.0, 0.65),
        "bin_green": make_solid_mat("Bin_Green", (0.05, 0.45, 0.15), 0.1, 0.38),
        "bin_blue": make_solid_mat("Bin_Blue", (0.06, 0.25, 0.72), 0.1, 0.38),
        "soccer_ball_white": make_solid_mat("Soccer_Ball_White", (0.92, 0.92, 0.90), 0.0, 0.38),
        "soccer_ball_orange": make_solid_mat("Soccer_Ball_Orange", (0.92, 0.38, 0.06), 0.0, 0.38),
    }
