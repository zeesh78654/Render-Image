"""
Render Image Generator
Generates a 1024x768 rendered image using Pillow.
"""

from PIL import Image, ImageDraw, ImageFont
import math
import os


def render_image(width=1024, height=768, output_path="render_output.png"):
    """Generate a rendered image with gradient background and geometric scene."""
    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img)

    # --- Sky gradient (top to horizon) ---
    horizon_y = int(height * 0.6)
    for y in range(horizon_y):
        t = y / horizon_y
        r = int(10 + t * (135 - 10))
        g = int(10 + t * (206 - 10))
        b = int(30 + t * (235 - 30))
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # --- Ground gradient (horizon to bottom) ---
    for y in range(horizon_y, height):
        t = (y - horizon_y) / (height - horizon_y)
        r = int(34 + t * (20 - 34))
        g = int(85 + t * (40 - 85))
        b = int(34 + t * (15 - 34))
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # --- Sun ---
    sun_cx, sun_cy = int(width * 0.75), int(height * 0.18)
    sun_r = 60
    # Glow rings
    for glow in range(5, 0, -1):
        alpha = int(30 * glow)
        glow_r = sun_r + glow * 12
        draw.ellipse(
            [sun_cx - glow_r, sun_cy - glow_r, sun_cx + glow_r, sun_cy + glow_r],
            fill=(255, 230, 80),
        )
    draw.ellipse(
        [sun_cx - sun_r, sun_cy - sun_r, sun_cx + sun_r, sun_cy + sun_r],
        fill=(255, 255, 200),
    )

    # --- Mountains ---
    mountains = [
        [(0, horizon_y), (120, horizon_y - 160), (280, horizon_y), ],
        [(150, horizon_y), (320, horizon_y - 220), (500, horizon_y)],
        [(350, horizon_y), (520, horizon_y - 180), (700, horizon_y)],
        [(550, horizon_y), (750, horizon_y - 250), (950, horizon_y)],
        [(750, horizon_y), (900, horizon_y - 140), (width, horizon_y)],
    ]
    mountain_colors = [
        (60, 60, 90),
        (50, 55, 85),
        (55, 60, 88),
        (45, 50, 80),
        (58, 62, 90),
    ]
    for pts, color in zip(mountains, mountain_colors):
        draw.polygon(pts, fill=color)

    # Snow caps
    snow_peaks = [
        [(100, horizon_y - 120), (120, horizon_y - 160), (140, horizon_y - 120)],
        [(295, horizon_y - 175), (320, horizon_y - 220), (345, horizon_y - 175)],
        [(495, horizon_y - 140), (520, horizon_y - 180), (545, horizon_y - 140)],
        [(720, horizon_y - 200), (750, horizon_y - 250), (780, horizon_y - 200)],
        [(875, horizon_y - 105), (900, horizon_y - 140), (925, horizon_y - 105)],
    ]
    for peak in snow_peaks:
        draw.polygon(peak, fill=(230, 240, 255))

    # --- Trees (simple pine silhouettes) ---
    def draw_tree(cx, base_y, tree_height, color=(20, 60, 20)):
        levels = 4
        for i in range(levels):
            level_h = tree_height // levels
            y_top = base_y - tree_height + i * (level_h * 0.7)
            y_bot = base_y - tree_height + (i + 1) * level_h
            spread = int((tree_height * 0.3) * (i + 1) / levels)
            draw.polygon(
                [(cx, y_top), (cx - spread, y_bot), (cx + spread, y_bot)],
                fill=color,
            )
        # Trunk
        trunk_w = max(3, tree_height // 20)
        draw.rectangle(
            [cx - trunk_w, base_y - tree_height // 5, cx + trunk_w, base_y],
            fill=(60, 35, 15),
        )

    tree_positions = [
        (60, height - 30, 120),
        (140, height - 20, 150),
        (210, height - 40, 100),
        (300, height - 25, 130),
        (380, height - 35, 110),
        (820, height - 30, 125),
        (880, height - 20, 145),
        (940, height - 40, 105),
        (990, height - 28, 118),
    ]
    for cx, base_y, h in tree_positions:
        draw_tree(cx, base_y, h)

    # --- Foreground lake reflection ---
    lake_top = horizon_y + 30
    lake_bottom = horizon_y + 80
    for y in range(lake_top, lake_bottom):
        t = (y - lake_top) / (lake_bottom - lake_top)
        r = int(10 + t * 20)
        g = int(60 + t * 30)
        b = int(120 + t * 50)
        draw.line([(int(width * 0.2), y), (int(width * 0.8), y)], fill=(r, g, b))
    # Reflection shimmer lines
    for i in range(6):
        y = lake_top + i * 8 + 4
        x0 = int(width * 0.3 + i * 10)
        x1 = x0 + int(width * 0.15)
        draw.line([(x0, y), (x1, y)], fill=(180, 220, 255), width=1)

    # --- Title watermark ---
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
        small_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    except Exception:
        font = ImageFont.load_default()
        small_font = font

    title = "Render Image — 1024 × 768"
    draw.text((16, height - 40), title, fill=(200, 200, 200, 180), font=small_font)

    img.save(output_path)
    print(f"Render saved to: {os.path.abspath(output_path)}")
    return img


if __name__ == "__main__":
    render_image()
