"""High-precision green-screen chroma-key + despill + anti-aliased alpha matting to RGBA PNGs."""
import os
import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, gaussian_filter, label

ART_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/bec88639-0075-42e6-bb9c-5aecb680e023"
OUT_DIR = "/home/antigravity/pediatrics_video/project/assets/img"
os.makedirs(OUT_DIR, exist_ok=True)

FILES = [
    ("baby_cute_raw_1798590149887.jpg", "baby_cute.png"),
    ("baby_fever_raw_1798590147403.jpg", "baby_fever.png"),
    ("baby_sleep_raw_1798590150783.jpg", "baby_sleep.png"),
]


def chroma_key_clean(in_path: str, out_path: str):
    img = Image.open(in_path).convert("RGB")
    arr = np.asarray(img, dtype=np.float32) / 255.0
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Green dominance metric: pure chroma green has g >> max(r, b)
    rb_max = np.maximum(r, b)
    green_excess = g - rb_max

    # Identify definite background connected to image borders (including soft green shadow)
    bg_seed = (green_excess > 0.14) & (g > 0.30)
    lbl, _ = label(bg_seed)
    border_labels = set(np.unique(np.concatenate([
        lbl[0, :], lbl[-1, :], lbl[:, 0], lbl[:, -1]
    ]))) - {0}
    bg_mask = np.isin(lbl, list(border_labels))

    # Build smooth soft alpha around the foreground silhouette
    # Distance-like soft matte from green_excess inside a small band near bg_mask
    fg_core = ~bg_mask
    # Slight 1-pixel trim of very green fringe + smooth anti-alias
    alpha = np.where(fg_core, 1.0, 0.0).astype(np.float32)

    # Soft transition for semi-green edge pixels (shadows / anti-aliased hair)
    edge_green = np.clip((0.20 - green_excess) / 0.14, 0.0, 1.0)
    near_bg = ~binary_erosion(fg_core, iterations=4)
    alpha = np.where(near_bg & fg_core, np.minimum(alpha, edge_green), alpha)
    alpha = np.where(bg_mask, 0.0, alpha)

    # Smooth alpha slightly for crisp anti-aliased edges
    alpha = gaussian_filter(alpha, sigma=0.75)
    alpha = np.clip((alpha - 0.12) / 0.80, 0.0, 1.0)

    # Strong green despill on RGB everywhere near edges (clamp G <= 0.5*(R+B) + small allowance)
    despill_limit = 0.52 * r + 0.48 * b + 0.03
    g_despilled = np.minimum(g, np.maximum(rb_max * 0.96, despill_limit))
    # Apply despill aggressively on edge halo, gently elsewhere where green > rb_max
    spill_strength = np.where(near_bg, 1.0, np.clip((green_excess - 0.04) * 5.0, 0.0, 1.0))
    g_out = g * (1.0 - spill_strength) + g_despilled * spill_strength

    # Slightly warm/neutralize darkened green shadow edges on the perimeter
    r_out = r
    b_out = b

    rgba = np.stack([
        np.clip(r_out * 255, 0, 255),
        np.clip(g_out * 255, 0, 255),
        np.clip(b_out * 255, 0, 255),
        np.clip(alpha * 255, 0, 255),
    ], axis=-1).astype(np.uint8)

    out_img = Image.fromarray(rgba, mode="RGBA")
    # Crop tightly to non-transparent bounding box with 12px padding
    bbox = out_img.getbbox()
    if bbox:
        x0, y0, x1, y1 = bbox
        pad = 12
        x0 = max(0, x0 - pad)
        y0 = max(0, y0 - pad)
        x1 = min(out_img.width, x1 + pad)
        y1 = min(out_img.height, y1 + pad)
        out_img = out_img.crop((x0, y0, x1, y1))

    # Resize nicely for crisp 1080p HyperFrames rendering
    out_img.thumbnail((640, 640), Image.Resampling.LANCZOS)
    out_img.save(out_path, "PNG", optimize=True)
    return out_img


previews = []
for src, dst in FILES:
    im = chroma_key_clean(os.path.join(ART_DIR, src), os.path.join(OUT_DIR, dst))
    # Composite onto dark slate #1D252D to visually inspect edge cleanliness
    bg = Image.new("RGBA", (660, 660), (29, 37, 45, 255))
    bg.alpha_composite(im, ((660 - im.width) // 2, (660 - im.height) // 2))
    previews.append(bg.convert("RGB"))
    print(f"Saved {dst}: {im.size}")

strip = Image.new("RGB", (660 * 3, 660))
for i, p in enumerate(previews):
    strip.paste(p, (i * 660, 0))
strip.save("/home/antigravity/pediatrics_video/sprites_preview.jpg", quality=92)
print("Preview saved to /home/antigravity/pediatrics_video/sprites_preview.jpg")
