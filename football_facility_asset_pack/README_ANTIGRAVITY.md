# Mini Soccer Facility – Asset Starter Pack

## Contents
- `references/asset_direction_board.png`: visual direction board generated for this project.
- `blender/generate_facility_blockout.py`: Blender Python script that creates a proportioned architectural blockout with real geometry.
- `exports/`: destination for refined GLB/GLTF exports.

## Important
The Blender script creates a **starter blockout**, not a finished photorealistic model. It establishes site layout, pitch, goals, fence, stand, service buildings, entrance, parking, basic trees and a mosque-like landmark. Several assets (especially trees, vehicles, fine mesh fencing, signage, shop interiors, realistic seating details and surrounding neighbourhood) must be refined or replaced by Antigravity.

## How to run
1. Open Blender.
2. Switch to the **Scripting** workspace.
3. Open `blender/generate_facility_blockout.py`.
4. Click **Run Script**.
5. Inspect the generated scene and save it as `football_facility_blockout.blend`.

Alternatively run from a terminal:
`blender --background --python blender/generate_facility_blockout.py`

## Antigravity instructions
Use the reference board as visual guidance, but use the user's original photograph as the source of truth for layout and visible details.
Refine every named placeholder into production-quality assets:
- Detailed architectural geometry for canteen, toilets/showers, waiting lounge, rental shop and security booth.
- Individual stadium seats, realistic roof structure and mesh fencing.
- Detailed goal nets, floodlights and scoreboard.
- Realistic vehicles and motorcycles.
- High-quality trees, shrubs and planting beds.
- Mosque/mushola landmark with coherent architectural detailing.
- Surrounding buildings, roads and distant landscape.
- PBR materials, UV maps, appropriate high-resolution textures, HDRI lighting and baked lighting where useful.

Export optimized GLB files for Three.js. Keep original `.blend` files editable.
Use mesh/texture compression and LOD suitable for Windows 11, 8 GB RAM and Intel integrated graphics.

## Visual/navigation target
Browser-only architectural viewer; no people, avatars, game mechanics, keyboard walking, backend or database.
Mouse controls: left-drag orbit, wheel zoom, right-drag pan, double-click focus, single-click inspect.
Initial camera: elevated aerial view matching the supplied reference photograph.
Include day/night mode and reset camera.
