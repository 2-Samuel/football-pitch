"""
Build Main Entrance Portal (x=3.5, y=-25.5), Security Office (x=-7.5, y=-24.5),
Barrier Gate, and Right Feature Wall (x=21.5, y=-25.5) matching reference foreground.
Exports: public/models/entrance_and_security.glb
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
    make_3d_text,
    export_glb,
)

PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
MODELS_DIR = os.path.join(PROJECT_ROOT, "public", "models")
BLEND_DIR = os.path.join(PROJECT_ROOT, "blender", "source")


def build_entrance_portal(mats, col):
    ex, ey = 3.5, -25.5
    for side, px in (("L", ex - 6.5), ("R", ex + 6.5)):
        make_box(f"Entrance_Pillar_Base_{side}", (px, ey, 0.25), (1.6, 1.6, 0.5), mats["concrete"], bevel=0.04, col=col)
        make_box(f"Entrance_Pillar_{side}", (px, ey, 2.35), (1.25, 1.25, 4.2), mats["stone_clad"], bevel=0.05, col=col)
        make_box(f"Entrance_Pillar_LED_{side}", (px, ey - 0.64, 2.35), (0.14, 0.05, 3.5), mats["emissive_sign_warm"], col=col)

    make_box("Entrance_Sign_Beam", (ex, ey, 4.35), (14.8, 1.35, 1.40), mats["dark_fascia"], bevel=0.05, col=col)
    make_box("Entrance_Beam_Trim", (ex, ey - 0.70, 5.02), (14.9, 0.08, 0.10), mats["emissive_sign_warm"], col=col)

    make_3d_text("Entrance_Title", "MINI SOCCER", (ex, ey - 0.72, 4.52), size=0.62, extrude=0.05, mat=mats["emissive_sign_white"], col=col)
    make_3d_text("Entrance_Sub", "Play Hard • Be Healthy • Make Friends", (ex, ey - 0.72, 3.94), size=0.25, extrude=0.02, mat=mats["emissive_sign_warm"], col=col)

    # Soccer ball emblem discs on left & right of beam
    for dx in (-5.6, 5.6):
        make_cyl(f"Entrance_Ball_Badge_{dx}", (ex + dx, ey - 0.70, 4.35), 0.48, 0.06, mats["soccer_ball_white"], 20, col, rot=(math.radians(90), 0, 0))

    # Barrier Gate Arm
    make_box("Barrier_Motor_Box", (ex - 4.8, ey + 0.4, 0.55), (0.45, 0.45, 1.1), mats["safety_yellow"], bevel=0.03, col=col)
    for idx in range(9):
        ax = ex - 4.2 + idx * 0.75
        bmat = mats["barrier_red"] if idx % 2 == 0 else mats["line_white"]
        make_box(f"Barrier_Arm_Seg_{idx}", (ax, ey + 0.4, 0.96), (0.75, 0.10, 0.14), bmat, col=col)


def build_security_booth(mats, col):
    sx, sy = -7.5, -24.5
    bw, bd, bh = 4.6, 3.8, 2.75
    z0 = 0.20

    make_box("Security_Base", (sx, sy, 0.15), (bw + 0.5, bd + 0.5, 0.30), mats["stone_clad"], bevel=0.03, col=col)
    make_box("Security_Floor", (sx, sy, z0 + 0.05), (bw, bd, 0.10), mats["tile_floor"], col=col)
    make_box("Security_Knee_Wall", (sx, sy, z0 + 0.42), (bw, bd, 0.85), mats["stone_clad"], col=col)

    for dx in (-bw * 0.5 + 0.12, bw * 0.5 - 0.12):
        for dy in (-bd * 0.5 + 0.12, bd * 0.5 - 0.12):
            make_box(f"Security_Col_{dx}_{dy}", (sx + dx, sy + dy, z0 + bh * 0.5), (0.22, 0.22, bh), mats["charcoal_metal"], col=col)

    make_box("Security_Glass_F", (sx, sy - bd * 0.5 + 0.08, z0 + 1.65), (bw - 0.5, 0.05, 1.55), mats["glass_clear"], col=col)
    make_box("Security_Glass_B", (sx, sy + bd * 0.5 - 0.08, z0 + 1.65), (bw - 0.5, 0.05, 1.55), mats["glass_clear"], col=col)
    make_box("Security_Glass_L", (sx - bw * 0.5 + 0.08, sy, z0 + 1.65), (0.05, bd - 0.5, 1.55), mats["glass_clear"], col=col)
    make_box("Security_Glass_R", (sx + bw * 0.5 - 0.08, sy, z0 + 1.65), (0.05, bd - 0.5, 1.55), mats["glass_clear"], col=col)

    make_box("Security_Fascia", (sx, sy, z0 + bh + 0.12), (bw + 0.45, bd + 0.45, 0.46), mats["dark_fascia"], bevel=0.03, col=col)
    make_3d_text("Sign_Security", "SECURITY", (sx, sy - bd * 0.5 - 0.25, z0 + bh + 0.12), size=0.34, extrude=0.03, mat=mats["emissive_sign_white"], col=col)

    bpy.ops.mesh.primitive_cone_add(
        vertices=4, radius1=3.8, radius2=0.15, depth=1.25,
        location=(sx, sy, z0 + bh + 0.96), rotation=(0, 0, math.radians(45))
    )
    roof = bpy.context.object
    roof.name = "Security_Hip_Roof"
    roof.scale = (1.0, 0.85, 1.0)
    roof.data.materials.append(mats["roof_corrugated"])
    link_to_collection(roof, col)

    make_box("Security_Desk", (sx, sy - 0.7, z0 + 0.40), (2.8, 0.70, 0.72), mats["warm_wood"], col=col)
    make_box("Security_Monitor", (sx - 0.4, sy - 0.8, z0 + 1.0), (0.60, 0.06, 0.38), mats["emissive_tv"], col=col)
    make_box("Security_Light", (sx, sy, z0 + bh - 0.12), (1.6, 0.22, 0.04), mats["emissive_interior"], col=col)


def build_feature_wall(mats, col):
    wx, wy = 21.5, -25.5
    make_box("Feature_Wall_Base", (wx, wy, 0.25), (17.5, 0.8, 0.5), mats["stone_clad"], col=col)
    make_box("Feature_Wall_Main", (wx, wy, 2.0), (17.0, 0.45, 3.1), mats["dark_fascia"], bevel=0.04, col=col)
    make_box("Feature_Wall_Cap", (wx, wy, 3.60), (17.2, 0.55, 0.12), mats["charcoal_metal"], col=col)
    make_3d_text("Feature_Wall_T1", "SPORT", (wx - 3.2, wy - 0.25, 2.55), size=0.52, extrude=0.04, mat=mats["emissive_sign_white"], col=col)
    make_3d_text("Feature_Wall_T2", "HEALTH", (wx - 3.2, wy - 0.25, 1.90), size=0.52, extrude=0.04, mat=mats["emissive_sign_white"], col=col)
    make_3d_text("Feature_Wall_T3", "FRIENDSHIP", (wx - 3.2, wy - 0.25, 1.25), size=0.52, extrude=0.04, mat=mats["emissive_sign_warm"], col=col)
    make_cyl("Feature_Wall_Emblem", (wx + 4.4, wy - 0.25, 2.0), 0.90, 0.08, mats["safety_yellow"], 24, col, rot=(math.radians(90), 0, 0))


def main():
    clear_scene()
    mats = get_library()
    col = ensure_collection("Entrance_And_Security")

    build_entrance_portal(mats, col)
    build_security_booth(mats, col)
    build_feature_wall(mats, col)

    blend_path = os.path.join(BLEND_DIR, "entrance_and_security.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    export_glb(os.path.join(MODELS_DIR, "entrance_and_security.glb"))


if __name__ == "__main__":
    main()
