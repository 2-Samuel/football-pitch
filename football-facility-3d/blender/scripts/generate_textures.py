"""
Procedural PBR Texture Generator for Football Facility 3D
Runs inside Blender's Python (uses numpy + bpy.data.images).
Generates 4K/2K albedo, normal, roughness, and alpha maps in blender/textures/.
"""
import os
import math
import numpy as np
import bpy

OUT_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "textures")
)
os.makedirs(OUT_DIR, exist_ok=True)


def save_rgba(filename, arr_rgba, colorspace="sRGB"):
    """Save a float32 [0..1] (H, W, 4) numpy array as PNG via bpy.data.images."""
    h, w, _ = arr_rgba.shape
    img = bpy.data.images.new(filename, width=w, height=h, alpha=True, float_buffer=False)
    img.colorspace_settings.name = colorspace
    # Blender expects flat RGBA bottom-to-top
    flat = np.clip(arr_rgba, 0.0, 1.0).astype(np.float32).ravel()
    img.pixels.foreach_set(flat)
    filepath = os.path.join(OUT_DIR, filename)
    img.filepath_raw = filepath
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    print(f"Saved texture: {filepath} ({w}x{h})")


def height_to_normal(height, strength=2.0):
    """Convert 2D heightmap [0..1] to tangent-space normal map RGBA."""
    dy = np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)
    dx = np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)
    nx = -dx * strength
    ny = -dy * strength
    nz = np.ones_like(height)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-8
    nx /= norm
    ny /= norm
    nz /= norm
    rgba = np.zeros((*height.shape, 4), dtype=np.float32)
    rgba[..., 0] = nx * 0.5 + 0.5
    rgba[..., 1] = ny * 0.5 + 0.5
    rgba[..., 2] = nz * 0.5 + 0.5
    rgba[..., 3] = 1.0
    return rgba


def fbm_noise(h, w, seed=42, octaves=4):
    """Fast tileable multi-octave value noise using numpy FFT/interpolation."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    amp = 0.5
    for o in range(octaves):
        freq = 2 ** (o + 3)
        grid = rng.random((freq, freq)).astype(np.float32)
        # Upsample bilinearly with wrap
        y_idx = np.linspace(0, freq, h, endpoint=False)
        x_idx = np.linspace(0, freq, w, endpoint=False)
        y0 = np.floor(y_idx).astype(int) % freq
        x0 = np.floor(x_idx).astype(int) % freq
        y1 = (y0 + 1) % freq
        x1 = (x0 + 1) % freq
        wy = (y_idx - np.floor(y_idx))[:, None]
        wx = (x_idx - np.floor(x_idx))[None, :]
        c00 = grid[np.ix_(y0, x0)]
        c10 = grid[np.ix_(y1, x0)]
        c01 = grid[np.ix_(y0, x1)]
        c11 = grid[np.ix_(y1, x1)]
        interp = (
            c00 * (1 - wy) * (1 - wx)
            + c10 * wy * (1 - wx)
            + c01 * (1 - wy) * wx
            + c11 * wy * wx
        )
        acc += interp * amp
        amp *= 0.5
    acc = (acc - acc.min()) / (acc.max() - acc.min() + 1e-8)
    return acc


def generate_pitch_turf():
    """4K artificial turf texture with mowing stripes, blade grain, normal & roughness."""
    w, h = 4096, 2048
    rng = np.random.default_rng(101)
    # 10 alternating mown stripes along X
    x = np.linspace(0, 10, w, endpoint=False)
    stripe_mask = (np.floor(x) % 2).astype(np.float32)[None, :]  # (1, w)
    # Soften stripe edge slightly
    frac = x - np.floor(x)
    edge = np.clip((frac) * 40.0, 0.0, 1.0) * np.clip((1.0 - frac) * 40.0, 0.0, 1.0)
    stripe_val = stripe_mask * 0.85 + 0.15 * (1.0 - stripe_mask) * (1.0 - edge)

    # Fine grass fiber noise
    fine = rng.normal(0.0, 0.06, (h, w)).astype(np.float32)
    macro = fbm_noise(512, 1024, seed=7, octaves=4)
    # Upscale macro 4x2
    macro = np.repeat(np.repeat(macro, 4, axis=0), 4, axis=1)

    # Dark vs light turf greens (photorealistic artificial turf)
    dark_g = np.array([0.045, 0.22, 0.038], dtype=np.float32)
    light_g = np.array([0.085, 0.34, 0.058], dtype=np.float32)

    t = np.broadcast_to(stripe_val, (h, w))
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    for c in range(3):
        rgb[..., c] = dark_g[c] * (1.0 - t) + light_g[c] * t
    rgb += (macro[..., None] - 0.5) * 0.05 + fine[..., None]

    # Subtle rubber crumb dark speckles
    crumbs = (rng.random((h, w)) > 0.965).astype(np.float32)
    rgb *= (1.0 - crumbs[..., None] * 0.55)

    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[..., :3] = np.clip(rgb, 0.0, 1.0)
    save_rgba("pitch_turf_albedo.png", rgba, "sRGB")

    # Normal & roughness at 2048x1024 for fast load + sharp micro-detail
    nh, nw = 1024, 2048
    hmap = rng.random((nh, nw)).astype(np.float32) * 0.6 + fbm_noise(nh, nw, seed=19, octaves=3) * 0.4
    save_rgba("pitch_turf_normal.png", height_to_normal(hmap, strength=3.0), "Non-Color")

    rough = np.ones((nh, nw, 4), dtype=np.float32)
    r_val = 0.72 + (hmap - 0.5) * 0.22
    rough[..., 0] = r_val
    rough[..., 1] = r_val
    rough[..., 2] = r_val
    save_rgba("pitch_turf_roughness.png", rough, "Non-Color")


def generate_asphalt():
    """2K asphalt albedo, normal, roughness."""
    s = 2048
    rng = np.random.default_rng(202)
    macro = fbm_noise(s, s, seed=21, octaves=5)
    grain = rng.normal(0.0, 0.05, (s, s)).astype(np.float32)
    # Aggregate speckles
    speck = (rng.random((s, s)) > 0.92).astype(np.float32) * 0.08
    base = 0.075 + (macro - 0.5) * 0.045 + grain + speck

    rgba = np.ones((s, s, 4), dtype=np.float32)
    rgba[..., 0] = base
    rgba[..., 1] = base * 1.02
    rgba[..., 2] = base * 1.06
    save_rgba("asphalt_albedo.png", rgba, "sRGB")

    hmap = np.clip(macro * 0.5 + rng.random((s, s)).astype(np.float32) * 0.5, 0.0, 1.0)
    save_rgba("asphalt_normal.png", height_to_normal(hmap, strength=2.2), "Non-Color")

    rough = np.ones((s, s, 4), dtype=np.float32)
    rv = np.clip(0.78 + (macro - 0.5) * 0.18, 0.55, 0.95)
    rough[..., 0] = rv
    rough[..., 1] = rv
    rough[..., 2] = rv
    save_rgba("asphalt_roughness.png", rough, "Non-Color")


def generate_concrete():
    """2K architectural concrete with subtle panel joints."""
    s = 2048
    macro = fbm_noise(s, s, seed=33, octaves=5)
    fine = np.random.default_rng(34).normal(0.0, 0.02, (s, s)).astype(np.float32)
    # 4x4 panel seams
    seam = np.zeros((s, s), dtype=np.float32)
    step = s // 4
    for i in range(4):
        seam[i * step : i * step + 4, :] = 1.0
        seam[:, i * step : i * step + 4] = 1.0

    val = 0.56 + (macro - 0.5) * 0.12 + fine - seam * 0.10
    rgba = np.ones((s, s, 4), dtype=np.float32)
    rgba[..., 0] = val * 1.01
    rgba[..., 1] = val * 0.99
    rgba[..., 2] = val * 0.95
    save_rgba("concrete_albedo.png", rgba, "sRGB")

    hmap = np.clip(macro * 0.7 - seam * 0.4, 0.0, 1.0)
    save_rgba("concrete_normal.png", height_to_normal(hmap, strength=1.8), "Non-Color")


def generate_wood_slats():
    """1K warm timber slats for canteen and lounge."""
    s = 1024
    num_slats = 16
    slat_w = s // num_slats
    x = np.arange(s)[None, :]
    slat_idx = x // slat_w
    in_slat = (x % slat_w)
    gap = ((in_slat < 3) | (in_slat >= slat_w - 2)).astype(np.float32)

    rng = np.random.default_rng(55)
    slat_tint = rng.uniform(0.85, 1.12, num_slats).astype(np.float32)
    tint_map = np.broadcast_to(slat_tint[slat_idx], (s, s))

    grain = fbm_noise(s, 128, seed=56, octaves=4)
    grain = np.repeat(grain, 8, axis=1)

    rgb = np.zeros((s, s, 3), dtype=np.float32)
    rgb[..., 0] = (0.48 + (grain - 0.5) * 0.14) * tint_map
    rgb[..., 1] = (0.26 + (grain - 0.5) * 0.09) * tint_map
    rgb[..., 2] = (0.11 + (grain - 0.5) * 0.04) * tint_map
    rgb *= (1.0 - np.broadcast_to(gap, (s, s))[..., None] * 0.75)

    rgba = np.ones((s, s, 4), dtype=np.float32)
    rgba[..., :3] = np.clip(rgb, 0.0, 1.0)
    save_rgba("wood_slat_albedo.png", rgba, "sRGB")

    hmap = (1.0 - np.broadcast_to(gap, (s, s))) * 0.8 + grain * 0.2
    save_rgba("wood_slat_normal.png", height_to_normal(hmap, strength=2.5), "Non-Color")


def generate_tile_floor():
    """1K large-format architectural tile floor."""
    s = 1024
    macro = fbm_noise(s, s, seed=71, octaves=4)
    grout = np.zeros((s, s), dtype=np.float32)
    step = s // 4
    for i in range(4):
        grout[i * step : i * step + 5, :] = 1.0
        grout[:, i * step : i * step + 5] = 1.0

    val = 0.68 + (macro - 0.5) * 0.08 - grout * 0.25
    rgba = np.ones((s, s, 4), dtype=np.float32)
    rgba[..., 0] = val * 1.02
    rgba[..., 1] = val * 0.99
    rgba[..., 2] = val * 0.94
    save_rgba("tile_floor_albedo.png", rgba, "sRGB")
    save_rgba("tile_floor_normal.png", height_to_normal(1.0 - grout * 0.7, strength=2.0), "Non-Color")


def generate_chainlink_and_net():
    """512x512 crisp chainlink fence & goal net alpha textures."""
    s = 512
    y, x = np.mgrid[0:s, 0:s].astype(np.float32) / s
    # Diamond pattern: two diagonal sine waves
    freq = 8.0
    d1 = np.abs(np.sin(math.pi * freq * (x + y)))
    d2 = np.abs(np.sin(math.pi * freq * (x - y)))
    wire = ((d1 < 0.14) | (d2 < 0.14)).astype(np.float32)

    rgba = np.zeros((s, s, 4), dtype=np.float32)
    rgba[..., 0] = 0.22 * wire
    rgba[..., 1] = 0.24 * wire
    rgba[..., 2] = 0.26 * wire
    rgba[..., 3] = wire
    save_rgba("chainlink_fence.png", rgba, "sRGB")

    # Goal net: square mesh
    nfreq = 10.0
    gx = np.abs(np.sin(math.pi * nfreq * x))
    gy = np.abs(np.sin(math.pi * nfreq * y))
    net = ((gx < 0.13) | (gy < 0.13)).astype(np.float32)
    n_rgba = np.zeros((s, s, 4), dtype=np.float32)
    n_rgba[..., 0] = 0.92 * net
    n_rgba[..., 1] = 0.93 * net
    n_rgba[..., 2] = 0.94 * net
    n_rgba[..., 3] = net
    save_rgba("goal_net.png", n_rgba, "sRGB")


def generate_mushola_dome():
    """1K green & gold Islamic geometric pattern for Mushola dome."""
    s = 1024
    y, x = np.mgrid[0:s, 0:s].astype(np.float32) / s
    # Diamond / chevron tile ribs
    u = np.sin(2.0 * math.pi * 12.0 * (x + y))
    v = np.sin(2.0 * math.pi * 12.0 * (x - y))
    gold_line = ((np.abs(u) < 0.14) | (np.abs(v) < 0.14)).astype(np.float32)
    # Dark vs bright emerald green
    emerald = np.array([0.02, 0.30, 0.13], dtype=np.float32)
    gold = np.array([0.85, 0.68, 0.18], dtype=np.float32)

    rgba = np.ones((s, s, 4), dtype=np.float32)
    for c in range(3):
        rgba[..., c] = emerald[c] * (1.0 - gold_line) + gold[c] * gold_line
    save_rgba("mushola_dome_albedo.png", rgba, "sRGB")


def generate_roof_corrugated():
    """1K standing-seam / corrugated roof normal map."""
    s = 1024
    x = np.linspace(0, 24.0 * 2.0 * math.pi, s, endpoint=False)
    wave = (np.sin(x) * 0.5 + 0.5).astype(np.float32)
    hmap = np.broadcast_to(wave[None, :], (s, s))
    save_rgba("roof_corrugated_normal.png", height_to_normal(hmap, strength=2.6), "Non-Color")


def main():
    generate_pitch_turf()
    generate_asphalt()
    generate_concrete()
    generate_wood_slats()
    generate_tile_floor()
    generate_chainlink_and_net()
    generate_mushola_dome()
    generate_roof_corrugated()
    print("All procedural PBR textures generated successfully.")


if __name__ == "__main__":
    main()
