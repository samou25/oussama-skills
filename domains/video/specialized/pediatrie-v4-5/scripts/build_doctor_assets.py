"""Extract crisp circular Dr. Touhami Abir logo and 6 lip-sync viseme + blink frames of the cropped doctor.
Uses pure PIL + NumPy + SciPy (no OpenCV dependency)."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import binary_dilation, gaussian_filter, label

SRC = "/home/antigravity/upload/9bf2b7ac-bd74-4897-bcad-ebac16e29045/photo-20261230-111650-gu3gey.jpg"
OUT_IMG = "/home/antigravity/pediatrics_video/project/assets/img"
QA_OUT = "/home/antigravity/pediatrics_video/v4_doctor/doctor_visemes_qa.jpg"
os.makedirs(OUT_IMG, exist_ok=True)
os.makedirs(os.path.dirname(QA_OUT), exist_ok=True)

im_rgb = Image.open(SRC).convert("RGB")
arr = np.asarray(im_rgb)  # 1024x1024 RGB


def make_circular_logo():
    """Crop full Dr. Touhami Abir emblem + text cleanly into a sharp circular medallion
    with generous cream margin so 'Dr.' and 'Abir' never touch the border."""
    # Sample exact background cream from top-left corner and place full 1024x1024 centered
    # inside a slightly larger padded square so the circle comfortably wraps all text!
    bg_cream = tuple(int(v) for v in np.median(arr[15:45, 15:45].reshape(-1, 3), axis=0))
    # Content spans roughly x: 162..866 (center 514, w=704), y: 72..800 (center 436, h=728)
    # Build a 960x960 canvas centered on (514, 452) -> circle radius 480 gives plenty of margin everywhere!
    size = 980
    padded = Image.new("RGB", (size, size), bg_cream)
    # Paste source (1024x1024) shifted so (514, 454) lands at (size//2, size//2) = (490, 490)
    padded.paste(im_rgb, (490 - 514, 490 - 454))
    crop = padded.resize((420, 420), Image.Resampling.LANCZOS).convert("RGBA")
    mask = Image.new("L", (420, 420), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((4, 4, 415, 415), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(0.6))
    crop.putalpha(mask)
    # Crisp teal brand border ring inside circle
    bd = ImageDraw.Draw(crop)
    bd.ellipse((4, 4, 415, 415), outline=(53, 128, 120, 240), width=8)
    crop.save(os.path.join(OUT_IMG, "logo_circle.png"), "PNG", optimize=True)
    return crop


def isolate_doctor_only(full_rgb: np.ndarray) -> np.ndarray:
    """Cleanly remove the little boy on the right & outer cream/coral/yellow backdrop,
    returning a crisp RGBA 1024x1024 image containing ONLY the doctor bust."""
    h, w, _ = full_rgb.shape

    # Tight polygon tracing strictly the doctor (head, floral hijab, white coat, stethoscope)
    doc_poly = [
        (324, 540), (326, 460), (344, 386), (370, 345), (376, 305),
        (376, 200), (404, 130), (452, 84),  (512, 72),  (574, 88),
        (612, 138), (626, 212), (616, 286), (588, 332), (608, 376),
        (618, 396), (642, 426), (666, 490), (674, 558), (615, 585),
        (510, 594), (410, 584), (345, 560),
    ]
    poly_im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(poly_im).polygon(doc_poly, fill=255)
    poly_mask = np.asarray(poly_im) > 0

    r = full_rgb[:, :, 0].astype(np.int32)
    g = full_rgb[:, :, 1].astype(np.int32)
    b = full_rgb[:, :, 2].astype(np.int32)

    is_cream_bg = (np.abs(r - 243) < 22) & (np.abs(g - 241) < 22) & (np.abs(b - 231) < 24)
    is_yellow_bg = (r > 195) & (g > 135) & (g < 225) & (b < 140) & ((r - b) > 75)
    is_coral_bg = (r > 175) & ((r - g) > 48) & (g < 160) & (b < 160)

    bg_candidates = is_cream_bg | is_yellow_bg | is_coral_bg
    # Strictly protect doctor's face (cheeks & warm skin) and mouth
    bg_candidates[138:328, 452:606] = False
    # Also protect stethoscope bell (pinkish-gray center around x:612..655, y:475..520)
    bg_candidates[465:535, 595:665] = False

    # Connected-component exterior background removal using scipy.ndimage.label
    labeled, _ = label(bg_candidates)
    seed_points = [
        (310, 80), (660, 80), (310, 350), (650, 260), (615, 345),
        (310, 560), (350, 315), (368, 330), (370, 295), (602, 335),
        (612, 360), (620, 395),
    ]
    outside_labels = {int(labeled[sy, sx]) for sx, sy in seed_points if labeled[sy, sx] > 0}
    outside_bg = np.isin(labeled, list(outside_labels))

    # Also remove any isolated coral/yellow pixels right along doctor exterior (outside face & stethoscope)
    outside_bg = outside_bg | (is_coral_bg & bg_candidates) | (is_yellow_bg & bg_candidates)

    # Slight 1px dilation of outside_bg to eat anti-aliased fringe
    outside_bg_dil = binary_dilation(outside_bg, iterations=1)

    fg = poly_mask & (~outside_bg_dil)
    alpha = gaussian_filter(fg.astype(np.float32) * 255.0, sigma=0.75)
    alpha = np.clip((alpha - 28.0) / 200.0 * 255.0, 0, 255).astype(np.uint8)

    return np.dstack([full_rgb, alpha])


def erase_mouth_region(full_rgb: np.ndarray) -> np.ndarray:
    """Cleanly erase the dark smile line + soft lower-lip shadow inside (524..584, 260..289)
    and replace seamlessly with smooth surrounding flat peach skin tone."""
    out = full_rgb.copy().astype(np.float32)
    x0, y0, x1, y1 = 524, 260, 584, 289
    roi = out[y0:y1, x0:x1]
    lum = 0.299 * roi[:, :, 0] + 0.587 * roi[:, :, 1] + 0.114 * roi[:, :, 2]

    skin_samples = np.vstack([
        out[254:262, 530:576].reshape(-1, 3),
        out[288:296, 534:574].reshape(-1, 3),
    ])
    skin_med = np.median(skin_samples, axis=0)

    mask = lum < 193
    mask = binary_dilation(mask, iterations=2)
    soft_mask = np.clip(gaussian_filter(mask.astype(np.float32), sigma=1.4) * 1.35, 0.0, 1.0)

    for c in range(3):
        roi[:, :, c] = roi[:, :, c] * (1.0 - soft_mask) + skin_med[c] * soft_mask
    out[y0:y1, x0:x1] = roi
    return np.clip(out, 0, 255).astype(np.uint8)


def draw_mouth_viseme(base_rgb: np.ndarray, viseme: str) -> np.ndarray:
    """Draw 4x supersampled anti-aliased cartoon mouth matching the exact illustration art style."""
    if viseme == "m0":
        return base_rgb.copy()

    x0, y0, x1, y1 = 515, 250, 595, 312
    pw, ph = x1 - x0, y1 - y0
    S = 4
    patch = Image.fromarray(base_rgb[y0:y1, x0:x1]).resize((pw * S, ph * S), Image.Resampling.BICUBIC).convert("RGBA")
    overlay = Image.new("RGBA", (pw * S, ph * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    cx, cy = 39 * S, 24 * S
    stroke = (58, 38, 30, 255)
    inner = (176, 66, 68, 255)
    tongue = (234, 128, 124, 255)
    teeth = (253, 249, 244, 255)

    if viseme == "m1":
        rx, ry = 18 * S, 7 * S
        box = (cx - rx, cy - ry, cx + rx, cy + ry + 5 * S)
        d.chord(box, start=0, end=180, fill=inner, outline=stroke, width=3 * S)
        d.line([(cx - rx, cy + 2 * S), (cx + rx, cy + 2 * S)], fill=stroke, width=3 * S)

    elif viseme == "m2":
        rx, ry = 21 * S, 13 * S
        box = (cx - rx, cy - 7 * S, cx + rx, cy + ry + 5 * S)
        d.chord(box, start=0, end=180, fill=inner)
        d.rectangle((cx - rx + 4 * S, cy - 1 * S, cx + rx - 4 * S, cy + 5 * S), fill=teeth)
        m_clip = Image.new("L", (pw * S, ph * S), 0)
        ImageDraw.Draw(m_clip).chord(box, start=0, end=180, fill=255)
        ov2 = Image.new("RGBA", (pw * S, ph * S), (0, 0, 0, 0))
        ov2.paste(overlay, (0, 0), m_clip)
        dc = ImageDraw.Draw(ov2)
        dc.chord(box, start=0, end=180, outline=stroke, width=3 * S)
        dc.line([(cx - rx, cy + 1 * S), (cx + rx, cy + 1 * S)], fill=stroke, width=3 * S)
        overlay = ov2

    elif viseme == "m3":
        rx, ry = 22 * S, 18 * S
        box = (cx - rx, cy - 10 * S, cx + rx, cy + ry + 7 * S)
        d.chord(box, start=0, end=180, fill=inner)
        d.ellipse((cx - 14 * S, cy + 8 * S, cx + 14 * S, cy + ry + 10 * S), fill=tongue)
        d.rectangle((cx - rx + 4 * S, cy - 1 * S, cx + rx - 4 * S, cy + 5 * S), fill=teeth)
        m_clip = Image.new("L", (pw * S, ph * S), 0)
        ImageDraw.Draw(m_clip).chord(box, start=0, end=180, fill=255)
        ov2 = Image.new("RGBA", (pw * S, ph * S), (0, 0, 0, 0))
        ov2.paste(overlay, (0, 0), m_clip)
        dc = ImageDraw.Draw(ov2)
        dc.chord(box, start=0, end=180, outline=stroke, width=3 * S)
        dc.line([(cx - rx, cy + 1 * S), (cx + rx, cy + 1 * S)], fill=stroke, width=3 * S)
        overlay = ov2

    elif viseme == "m4":
        rx, ry = 12 * S, 11 * S
        box = (cx - rx, cy - 4 * S, cx + rx, cy + ry + 7 * S)
        d.ellipse(box, fill=inner)
        d.ellipse((cx - 8 * S, cy + 6 * S, cx + 8 * S, cy + ry + 6 * S), fill=tongue)
        m_clip = Image.new("L", (pw * S, ph * S), 0)
        ImageDraw.Draw(m_clip).ellipse(box, fill=255)
        ov2 = Image.new("RGBA", (pw * S, ph * S), (0, 0, 0, 0))
        ov2.paste(overlay, (0, 0), m_clip)
        ImageDraw.Draw(ov2).ellipse(box, outline=stroke, width=3 * S)
        overlay = ov2

    comp = Image.alpha_composite(patch, overlay).convert("RGB").resize((pw, ph), Image.Resampling.LANCZOS)
    out = base_rgb.copy()
    out[y0:y1, x0:x1] = np.asarray(comp)
    return out


def draw_blink_eyes(base_rgb: np.ndarray) -> np.ndarray:
    """Create natural happy closed-eye blink frame matching exact skin tone & lash stroke."""
    out = base_rgb.copy()
    skin_l = tuple(int(v) for v in np.median(out[188:196, 502:526].reshape(-1, 3), axis=0))
    skin_r = tuple(int(v) for v in np.median(out[190:198, 578:598].reshape(-1, 3), axis=0))
    stroke = (52, 36, 28, 255)

    x0, y0, x1, y1 = 472, 188, 616, 248
    pw, ph = x1 - x0, y1 - y0
    S = 4
    patch = Image.fromarray(out[y0:y1, x0:x1]).resize((pw * S, ph * S), Image.Resampling.BICUBIC).convert("RGBA")
    d = ImageDraw.Draw(patch)

    # Paint skin over left eye (482..538, 195..238) -> local (10..66, 7..50)
    d.ellipse((8 * S, 6 * S, 68 * S, 51 * S), fill=(*skin_l, 255))
    # Paint skin over right eye (569..606, 199..242) -> local (97..134, 11..54)
    d.ellipse((95 * S, 10 * S, 136 * S, 55 * S), fill=(*skin_r, 255))

    # Draw warm natural curved closed eyelids (downward gentle blink arc)
    d.arc((15 * S, 18 * S, 62 * S, 44 * S), start=15, end=165, fill=stroke, width=4 * S)
    d.arc((97 * S, 20 * S, 132 * S, 46 * S), start=15, end=165, fill=stroke, width=4 * S)

    comp = patch.convert("RGB").resize((pw, ph), Image.Resampling.LANCZOS)
    out[y0:y1, x0:x1] = np.asarray(comp)
    return out


def pack_doctor_avatar(rgba_1024: np.ndarray, out_name: str) -> Image.Image:
    """Crop the isolated doctor bust cleanly into a centered 420x420 transparent PNG
    framed nicely for the circular talking-avatar medallion."""
    pil = Image.fromarray(rgba_1024, mode="RGBA")
    # Tight portrait framing focusing nicely on her face, hijab & stethoscope shoulders
    crop = pil.crop((332, 68, 668, 462))  # 336x394
    canvas = Image.new("RGBA", (420, 420), (0, 0, 0, 0))
    crop.thumbnail((396, 408), Image.Resampling.LANCZOS)
    cx = (420 - crop.width) // 2 + 6
    cy = 420 - crop.height + 8
    canvas.alpha_composite(crop, (cx, cy))
    canvas.save(os.path.join(OUT_IMG, out_name), "PNG", optimize=True)
    return canvas


logo_im = make_circular_logo()
clean_mouth_rgb = erase_mouth_region(arr)

frames = []
for code in ["m0", "m1", "m2", "m3", "m4"]:
    base = arr if code == "m0" else clean_mouth_rgb
    vis_rgb = draw_mouth_viseme(base, code)
    rgba = isolate_doctor_only(vis_rgb)
    av = pack_doctor_avatar(rgba, f"doctor_{code}.png")
    frames.append((code, av))

# Blink frame (m1 + closed blink eyes)
blink_rgb = draw_blink_eyes(draw_mouth_viseme(clean_mouth_rgb, "m1"))
blink_rgba = isolate_doctor_only(blink_rgb)
av_blink = pack_doctor_avatar(blink_rgba, "doctor_blink.png")
frames.append(("blink", av_blink))

# Build visual QA strip (logo + 6 doctor expressions on circular studio medallion over dark #1D252D)
strip = Image.new("RGB", (300 * 7, 340), (29, 37, 45))
logo_small = logo_im.resize((240, 240), Image.Resampling.LANCZOS)
strip.paste(logo_small, (30, 50), logo_small)
d_qa = ImageDraw.Draw(strip)
d_qa.text((90, 14), "LOGO", fill=(255, 255, 255))

for idx, (label, av) in enumerate(frames):
    med = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
    md = ImageDraw.Draw(med)
    md.ellipse((4, 4, 235, 235), fill=(244, 239, 228, 255))
    av_s = av.resize((232, 232), Image.Resampling.LANCZOS)
    med.alpha_composite(av_s, (4, 8))
    cmask = Image.new("L", (240, 240), 0)
    ImageDraw.Draw(cmask).ellipse((4, 4, 235, 235), fill=255)
    med.putalpha(cmask)
    ImageDraw.Draw(med).ellipse((4, 4, 235, 235), outline=(244, 122, 31, 255), width=6)
    strip.paste(med, ((idx + 1) * 300 + 30, 50), med)
    d_qa.text(((idx + 1) * 300 + 120, 14), label.upper(), fill=(255, 160, 80))

strip.save(QA_OUT, quality=94)
print("Saved circular logo + 6 lip-sync doctor sprites! QA strip:", QA_OUT)
