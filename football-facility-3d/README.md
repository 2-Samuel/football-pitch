# Mini Soccer Facility — 3D Architectural Visualization

A photorealistic, interactive browser-based 3D architectural recreation of the Mini Soccer Football Facility, built with **Blender 5.3** (genuine 3D architectural geometry, procedural 4K/2K PBR textures, Draco-compressed GLB exports) and **Three.js** (WebGL, `GLTFLoader`, `DRACOLoader`, `OrbitControls`, `PMREMGenerator` environment reflections, dynamic Day/Night lighting).

## Features
- **Genuine 3D Blender Architecture**: Every building, roof, mullioned glass curtain wall, door, interior counter/sofa/shelving, stadium seat, goal net, floodlight mast, vehicle, tree, and the Mushola landmark is modelled in Blender 5.3 with editable `.blend` source files in `blender/source/`.
- **PBR Materials & 4K Textures**: Procedural albedo, normal, roughness, and alpha-cutout maps (`4096×2048` striped artificial turf, `2048×2048` asphalt & concrete, `1024×1024` wood slats, architectural tiles, corrugated metal, Mushola green-and-gold dome).
- **Mouse-Only Exploration**:
  - **Left-Drag**: Orbit around the facility
  - **Scroll Wheel**: Smooth zoom in/out (aerial to ground level)
  - **Right-Drag**: Pan camera
  - **Single-Click**: Inspect any building/zone in the info panel
  - **Double-Click**: Smoothly focus camera on the clicked structure
- **Day & Night Modes**: Toggle between natural daylight with crisp shadows and illuminated night mode with stadium floodlights, glowing 3D signage, interior lighting, and street lamps.
- **Performance Optimized**: Draco mesh compression, local offline decoder (`public/draco/`), instanced stadium seats/trees, capped pixel ratio (`<= 1.5`), and `2048×2048` shadow mapping tuned for Windows 11 with 8 GB RAM and Intel integrated graphics.

## Project Structure
```text
football-facility-3d/
├── blender/
│   ├── scripts/       # Python generators for PBR textures & modular Blender scenes
│   ├── source/        # Editable .blend files for every facility module
│   └── textures/      # Generated 4K/2K PBR texture maps
├── public/
│   ├── draco/         # Local Draco WASM/JS mesh decoder
│   └── models/        # Exported Draco-compressed .glb assets
├── src/
│   ├── camera/        # OrbitControls & smooth camera transitions
│   ├── interaction/   # Raycast single-click & double-click picking
│   ├── lighting/      # Day/Night sky dome, PMREM environment & floodlights
│   ├── scene/         # Facility zone metadata & camera presets
│   ├── main.js        # Three.js application entry
│   └── style.css      # Minimal architectural HUD
├── index.html
└── package.json
```

## Running Locally

```bash
npm install
npm run dev
```
Open `http://localhost:5173` in Chrome.

### Rebuilding Blender Assets (Optional)
Requires Blender 5.3+:
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python blender/scripts/generate_textures.py
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python blender/scripts/build_site_and_pitch.py
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python blender/scripts/build_grandstand.py
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python blender/scripts/build_service_buildings.py
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python blender/scripts/build_entrance_and_security.py
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python blender/scripts/build_mushola_and_surroundings.py
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python blender/scripts/build_vehicles_and_landscaping.py
```
