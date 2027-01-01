#!/usr/bin/env python3
"""
High-precision chroma-key cutout + aggressive despill + optional warm sunset rim
harmonization for mawaiz 3D diorama props (brass dallah, glowing heart, sparrow,
horse, sword, lantern, rose, shield, globe, gavel, etc.).

Pure PIL + NumPy + SciPy (zero cv2 requirement).
"""
import argparse
import os
import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, gaussian_filter, label


def key_excess_and_channel(r, g, b, key_color: str):
    if key_color == "green":
        other_max = np.maximum(r, b)
        return g - other_max, g, other_max
    if key_color == "blue":
        other_max = np.maximum(r, g)
        return b - other_max, b, other_max
    # magenta
    other_max = g
    min_rb = np.minimum(r, b)
    return min_rb - g, min_rb, other_max


def cutout_prop(
    in_path: str,
    out_path: str,
    key_color: str = "green",
    max_size: int = 900,
    pad: int = 16,
    warm_rim: float = 0.0,
    qa_strip_path: str = None,
):
    img = Image.open(in_path).convert("RGB")
    arr = np.asarray(img, dtype=np.float32) / 255.0
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    excess, dom, other_max = key_excess_and_channel(r, g, b, key_color)

    # Border-connected flood fill to preserve interior objects of similar hue
    bg_seed = (excess > 0.14) & (dom > 0.28)
    lbl, _ = label(bg_seed)
    border_labels = set(np.unique(np.concatenate([
        lbl[0, :], lbl[-1, :], lbl[:, 0], lbl[:, -1]
    ]))) - {0}
    bg_mask = np.isin(lbl, list(border_labels))

    fg_core = ~bg_mask
    alpha = np.where(fg_core, 1.0, 0.0).astype(np.float32)

    edge_soft = np.clip((0.20 - excess) / 0.14, 0.0, 1.0)
    near_bg = ~binary_erosion(fg_core, iterations=4)
    alpha = np.where(near_bg & fg_core, np.minimum(alpha, edge_soft), alpha)
    alpha = np.where(bg_mask, 0.0, alpha)

    alpha = gaussian_filter(alpha, sigma=0.75)
    alpha = np.clip((alpha - 0.12) / 0.80, 0.0, 1.0)

    r_out, g_out, b_out = r.copy(), g.copy(), b.copy()
    spill_strength = np.where(near_bg, 1.0, np.clip((excess - 0.04) * 5.0, 0.0, 1.0))

    if key_color == "green":
        limit = 0.52 * r + 0.48 * b + 0.03
        g_clean = np.minimum(g, np.maximum(other_max * 0.96, limit))
        g_out = g * (1.0 - spill_strength) + g_clean * spill_strength
    elif key_color == "blue":
        limit = 0.50 * r + 0.50 * g + 0.03
        b_clean = np.minimum(b, np.maximum(other_max * 0.96, limit))
        b_out = b * (1.0 - spill_strength) + b_clean * spill_strength
    else:  # magenta
        avg_rb = np.minimum(r, g + 0.08)
        r_out = r * (1.0 - spill_strength * 0.7) + avg_rb * (spill_strength * 0.7)
        avg_bb = np.minimum(b, g + 0.08)
        b_out = b * (1.0 - spill_strength * 0.7) + avg_bb * (spill_strength * 0.7)

    # Optional subtle sunset amber rim harmonization along the outer 3px edge
    if warm_rim > 0.0:
        rim_band = (~binary_erosion(alpha > 0.2, iterations=3)) & (alpha > 0.05)
        w = float(np.clip(warm_rim, 0.0, 0.45))
        r_out = np.where(rim_band, np.clip(r_out * (1.0 - w) + 0.98 * w, 0, 1), r_out)
        g_out = np.where(rim_band, np.clip(g_out * (1.0 - w) + 0.72 * w, 0, 1), g_out)
        b_out = np.where(rim_band, np.clip(b_out * (1.0 - w) + 0.34 * w, 0, 1), b_out)

    rgba = np.stack([
        np.clip(r_out * 255, 0, 255),
        np.clip(g_out * 255, 0, 255),
        np.clip(b_out * 255, 0, 255),
        np.clip(alpha * 255, 0, 255),
    ], axis=-1).astype(np.uint8)

    out_img = Image.fromarray(rgba, mode="RGBA")
    bbox = out_img.getbbox()
    if bbox:
        x0, y0, x1, y1 = bbox
        x0 = max(0, x0 - pad)
        y0 = max(0, y0 - pad)
        x1 = min(out_img.width, x1 + pad)
        y1 = min(out_img.height, y1 + pad)
        out_img = out_img.crop((x0, y0, x1, y1))

    out_img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    out_img.save(out_path, "PNG", optimize=True)

    if qa_strip_path:
        size = 520
        tile = out_img.copy()
        tile.thumbnail((size - 40, size - 40), Image.Resampling.LANCZOS)
        # Left panel: dark slate-teal mood background; Right panel: sunset peach-sky gradient
        dark = Image.new("RGBA", (size, size), (22, 42, 54, 255))
        grad = np.zeros((size, size, 4), dtype=np.uint8)
        t = np.linspace(0, 1, size)[:, None]
        grad[:, :, 0] = (46 + t * 185).astype(np.uint8)
        grad[:, :, 1] = (92 + t * 72).astype(np.uint8)
        grad[:, :, 2] = (122 + t * 28).astype(np.uint8)
        grad[:, :, 3] = 255
        sky = Image.fromarray(grad, mode="RGBA")
        pos = ((size - tile.width) // 2, (size - tile.height) // 2)
        dark.alpha_composite(tile, pos)
        sky.alpha_composite(tile, pos)
        strip = Image.new("RGB", (size * 2, size))
        strip.paste(dark.convert("RGB"), (0, 0))
        strip.paste(sky.convert("RGB"), (size, 0))
        os.makedirs(os.path.dirname(os.path.abspath(qa_strip_path)), exist_ok=True)
        strip.save(qa_strip_path, quality=92)

    return out_img.size


def main():
    ap = argparse.ArgumentParser(description="Chroma-key cutout and despill for mawaiz 3D diorama props.")
    ap.add_argument("--input", required=True, help="Input RGB image on flat chroma backdrop")
    ap.add_argument("--output", required=True, help="Output RGBA PNG path")
    ap.add_argument("--key", choices=["green", "blue", "magenta"], default="green")
    ap.add_argument("--max-size", type=int, default=900)
    ap.add_argument("--pad", type=int, default=16)
    ap.add_argument("--warm-rim", type=float, default=0.08, help="Subtle sunset rim blend 0..0.45")
    ap.add_argument("--qa-strip", default=None, help="Optional side-by-side dark & sunset QA JPG")
    args = ap.parse_args()

    sz = cutout_prop(
        args.input, args.output,
        key_color=args.key, max_size=args.max_size,
        pad=args.pad, warm_rim=args.warm_rim,
        qa_strip_path=args.qa_strip,
    )
    print(f"Saved {args.output}: {sz[0]}x{sz[1]} RGBA")


if __name__ == "__main__":
    main()
