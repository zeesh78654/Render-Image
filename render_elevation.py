"""
Architectural Exterior Colour Render
Building: Residential G+2 Elevation
Paint: Asian Paints Apex Shyne
Colours:
  - Iced Silver   8236  → main wall body
  - Pilgrim       6129  → columns, vertical accents, window surrounds
  - Moon Crater   8248  → parapets, horizontal bands, plinth cap
"""

from PIL import Image, ImageDraw, ImageFont
import os

# ── Asian Paints colour definitions ──────────────────────────────────────────
ICED_SILVER   = (209, 212, 215)   # 8236  – light cool silver-grey (main walls)
PILGRIM       = (108, 116,  88)   # 6129  – muted olive-green      (columns/accents)
MOON_CRATER   = (158, 155, 150)   # 8248  – medium warm grey       (bands/parapets)

# Supporting neutrals
SKY_TOP       = ( 93, 157, 210)
SKY_BOT       = (181, 213, 235)
RAILING       = ( 45,  48,  52)
WINDOW_FRAME  = ( 85,  90,  85)
WINDOW_GLASS  = (120, 155, 175)
WINDOW_SHADE  = ( 80, 110, 130)
BRICK_DARK    = (140,  72,  48)
BRICK_LIGHT   = (175,  95,  62)
MORTAR        = (190, 180, 168)
GROUND        = ( 80,  85,  65)
DOOR_COLOR    = ( 55,  58,  52)

W, H = 1280, 768


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw_sky(draw, w, h_sky):
    for y in range(h_sky):
        t = y / h_sky
        draw.line([(0, y), (W, y)], fill=lerp(SKY_TOP, SKY_BOT, t))


def draw_brick_wall(draw, x0, y0, x1, y1):
    """Draw a realistic brick-bond pattern."""
    bh, bw = 22, 60
    for row in range((y1 - y0) // bh + 1):
        y = y0 + row * bh
        offset = (bw // 2) if row % 2 else 0
        for col in range(-1, (x1 - x0) // bw + 2):
            bx = x0 + col * bw + offset
            shade = BRICK_DARK if (row + col) % 3 != 0 else BRICK_LIGHT
            rx0 = max(bx + 1, x0)
            rx1 = min(bx + bw - 1, x1)
            ry0 = y + 1
            ry1 = min(y + bh - 1, y1)
            if rx1 > rx0 and ry1 > ry0:
                draw.rectangle([rx0, ry0, rx1, ry1], fill=shade)
        # mortar joint
        draw.line([(x0, y), (x1, y)], fill=MORTAR)


def draw_window(draw, x, y, w, h, style="std"):
    """Draw a window with frame and glass."""
    # Pilgrim surround
    surround = 6
    draw.rectangle([x - surround, y - surround, x + w + surround, y + h + surround],
                   fill=PILGRIM)
    # Frame
    draw.rectangle([x, y, x + w, y + h], fill=WINDOW_FRAME)
    # Glass panes (2×2 grid)
    gap = 4
    hw, hh = (w - gap * 3) // 2, (h - gap * 3) // 2
    for r in range(2):
        for c in range(2):
            px = x + gap + c * (hw + gap)
            py = y + gap + r * (hh + gap)
            draw.rectangle([px, py, px + hw, py + hh], fill=WINDOW_GLASS)
            # Reflection highlight
            draw.line([(px + 4, py + 4), (px + hw - 6, py + 4)],
                      fill=(200, 220, 235), width=2)


def draw_railing(draw, x0, y, width, height=55):
    """Draw a simple modern metal railing."""
    # Top & bottom rails
    draw.rectangle([x0, y, x0 + width, y + 5], fill=RAILING)
    draw.rectangle([x0, y + height - 5, x0 + width, y + height], fill=RAILING)
    # Balusters
    spacing = 18
    for bx in range(x0, x0 + width, spacing):
        draw.rectangle([bx, y + 5, bx + 5, y + height - 5], fill=RAILING)


def draw_band(draw, x0, y0, x1, y1, color=None):
    color = color or MOON_CRATER
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_column(draw, x, y_top, y_bot, width=22):
    draw.rectangle([x - width // 2, y_top, x + width // 2, y_bot], fill=PILGRIM)
    # Shadow edge
    draw.line([(x - width // 2, y_top), (x - width // 2, y_bot)],
              fill=lerp(PILGRIM, (0, 0, 0), 0.25), width=2)


def draw_door(draw, x, y, w, h):
    draw.rectangle([x - 6, y - 6, x + w + 6, y + h + 6], fill=PILGRIM)
    draw.rectangle([x, y, x + w, y + h], fill=DOOR_COLOR)
    # Door panels
    pw, ph = (w - 12) // 2, (h - 16) // 2
    for r in range(2):
        for c in range(2):
            draw.rectangle([x + 4 + c * (pw + 4), y + 4 + r * (ph + 4),
                            x + 4 + c * (pw + 4) + pw, y + 4 + r * (ph + 4) + ph],
                           outline=(80, 85, 80), width=1)
    # Handle
    draw.ellipse([x + w - 14, y + h // 2 - 4, x + w - 6, y + h // 2 + 4],
                 fill=(160, 130, 60))


def draw_ground(draw):
    for y in range(H - 60, H):
        t = (y - (H - 60)) / 60
        draw.line([(0, y), (W, y)], fill=lerp(GROUND, (30, 35, 20), t))


def draw_legend(draw, font_sm, font_lg):
    """Colour palette legend in bottom-right corner."""
    lx, ly = W - 310, H - 160
    # Background
    draw.rectangle([lx - 10, ly - 35, W - 10, H - 10],
                   fill=(245, 245, 240), outline=(180, 175, 170), width=1)
    draw.text((lx, ly - 28), "Asian Paints Apex Shyne", fill=(60, 60, 60), font=font_sm)

    colours = [
        (ICED_SILVER,  "Iced Silver   8236",  "Main Walls"),
        (PILGRIM,      "Pilgrim       6129",   "Columns & Accents"),
        (MOON_CRATER,  "Moon Crater   8248",   "Bands & Parapets"),
    ]
    for i, (clr, name, role) in enumerate(colours):
        cy = ly + i * 38
        draw.rectangle([lx, cy, lx + 32, cy + 26], fill=clr,
                       outline=(120, 120, 115), width=1)
        draw.text((lx + 40, cy + 2),  name, fill=(40, 40, 40), font=font_sm)
        draw.text((lx + 40, cy + 16), role, fill=(100, 100, 95), font=font_sm)


# ─────────────────────────────────────────────────────────────────────────────

def render(output="render_output.png"):
    img = Image.new("RGB", (W, H), SKY_BOT)
    draw = ImageDraw.Draw(img)

    # ── Layout constants ──────────────────────────────────────────────────────
    SKY_H         = 170   # sky fills top 170px
    PARAPET_TOP   = SKY_H
    PARAPET_BOT   = SKY_H + 38
    FL1_TOP       = PARAPET_BOT
    FL1_BOT       = FL1_TOP + 185
    BAND_H        = 22
    BAND_TOP      = FL1_BOT
    BAND_BOT      = BAND_TOP + BAND_H
    FL0_TOP       = BAND_BOT
    FL0_BOT       = FL0_TOP + 190
    PLINTH_TOP    = FL0_BOT
    PLINTH_BOT    = PLINTH_TOP + 20
    COMPOUND_TOP  = PLINTH_BOT
    COMPOUND_BOT  = COMPOUND_TOP + 90
    GROUND_TOP    = COMPOUND_BOT

    # X extents
    BLD_L  = 80
    BLD_R  = W - 80
    BLD_W  = BLD_R - BLD_L

    # Column x positions
    # Left wing ends around 30% width; right wing 30–100%
    COL_XS = [BLD_L, BLD_L + 300, BLD_L + 600, BLD_L + 920, BLD_R]

    # ── Sky ──────────────────────────────────────────────────────────────────
    draw_sky(draw, W, SKY_H + 50)

    # Soft cloud hints
    for cx, cy, cr in [(250, 60, 55), (420, 40, 40), (700, 80, 65), (950, 50, 50)]:
        for r in range(cr, 0, -5):
            alpha = int(220 * (r / cr))
            draw.ellipse([cx - r, cy - r // 2, cx + r, cy + r // 2],
                         fill=(230, 237, 245))

    # ── Ground ───────────────────────────────────────────────────────────────
    draw_ground(draw)

    # ── Main building body – two floors ──────────────────────────────────────
    # Ground floor
    draw.rectangle([BLD_L, FL0_TOP, BLD_R, FL0_BOT], fill=ICED_SILVER)
    # First floor
    draw.rectangle([BLD_L, FL1_TOP, BLD_R, FL1_BOT], fill=ICED_SILVER)

    # ── Parapet band (top) ────────────────────────────────────────────────────
    draw_band(draw, BLD_L, PARAPET_TOP, BLD_R, PARAPET_BOT)
    # Parapet cap highlight
    draw_band(draw, BLD_L, PARAPET_TOP, BLD_R, PARAPET_TOP + 6, lerp(MOON_CRATER, (255,255,255), 0.3))

    # Left wing extra level (matches photo – left block is taller / under construction)
    WING_L   = BLD_L
    WING_R   = BLD_L + 300
    WING_TOP = PARAPET_TOP - 115
    draw.rectangle([WING_L, WING_TOP, WING_R, PARAPET_TOP], fill=ICED_SILVER)
    # Exposed concrete texture on top of left wing
    draw_band(draw, WING_L, WING_TOP - 15, WING_R, WING_TOP + 5, (175, 170, 160))
    # Parapet vertical fins (as seen in photo)
    fin_w, fin_gap = 18, 34
    for fx in range(WING_L + 30, WING_R - 20, fin_gap + fin_w):
        draw.rectangle([fx, WING_TOP - 12, fx + fin_w, WING_TOP + 45],
                       fill=MOON_CRATER)

    # ── Floor divider band ────────────────────────────────────────────────────
    draw_band(draw, BLD_L, BAND_TOP, BLD_R, BAND_BOT)

    # ── Plinth cap ────────────────────────────────────────────────────────────
    draw_band(draw, BLD_L, PLINTH_TOP, BLD_R, PLINTH_BOT)

    # ── Vertical columns / pilasters ─────────────────────────────────────────
    for cx in COL_XS:
        draw_column(draw, cx, PARAPET_TOP, PLINTH_BOT, width=24)
    # Mid columns for each bay
    mid_cols = [
        BLD_L + 150, BLD_L + 450, BLD_L + 760
    ]
    for cx in mid_cols:
        draw_column(draw, cx, FL1_TOP, PLINTH_BOT, width=16)

    # ── Balcony slabs – first floor ───────────────────────────────────────────
    # Left bay balcony
    BAL_L1_X0, BAL_L1_X1 = BLD_L + 20, BLD_L + 290
    BAL_FL1_Y = FL1_BOT - 55
    draw_band(draw, BAL_L1_X0, BAL_FL1_Y - 14, BAL_L1_X1, BAL_FL1_Y, MOON_CRATER)
    draw_railing(draw, BAL_L1_X0, BAL_FL1_Y, BAL_L1_X1 - BAL_L1_X0)

    # Right bay balcony
    BAL_R1_X0, BAL_R1_X1 = BLD_L + 610, BLD_R - 20
    draw_band(draw, BAL_R1_X0, BAL_FL1_Y - 14, BAL_R1_X1, BAL_FL1_Y, MOON_CRATER)
    draw_railing(draw, BAL_R1_X0, BAL_FL1_Y, BAL_R1_X1 - BAL_R1_X0)

    # ── Balcony slabs – ground floor ──────────────────────────────────────────
    BAL_FL0_Y = FL0_BOT - 55
    draw_band(draw, BAL_L1_X0, BAL_FL0_Y - 14, BAL_L1_X1, BAL_FL0_Y, MOON_CRATER)
    draw_railing(draw, BAL_L1_X0, BAL_FL0_Y, BAL_L1_X1 - BAL_L1_X0)
    draw_band(draw, BAL_R1_X0, BAL_FL0_Y - 14, BAL_R1_X1, BAL_FL0_Y, MOON_CRATER)
    draw_railing(draw, BAL_R1_X0, BAL_FL0_Y, BAL_R1_X1 - BAL_R1_X0)

    # ── Windows – first floor ─────────────────────────────────────────────────
    win1_y = FL1_TOP + 40
    win1_h, win1_w = 80, 90
    # Left bay
    draw_window(draw, BLD_L + 45,  win1_y, win1_w, win1_h)
    draw_window(draw, BLD_L + 165, win1_y, win1_w, win1_h)
    # Centre bay
    draw_window(draw, BLD_L + 440, win1_y, win1_w, win1_h)
    draw_window(draw, BLD_L + 555, win1_y, win1_w, win1_h)
    # Right bay
    draw_window(draw, BLD_L + 680, win1_y, win1_w, win1_h)
    draw_window(draw, BLD_L + 800, win1_y, win1_w, win1_h)

    # ── Windows – ground floor ────────────────────────────────────────────────
    win0_y = FL0_TOP + 35
    win0_h, win0_w = 100, 105
    # Left bay large window
    draw_window(draw, BLD_L + 35,  win0_y, win0_w + 30, win0_h)
    draw_window(draw, BLD_L + 180, win0_y, win0_w, win0_h)
    # Centre – main entrance door
    draw_door(draw, BLD_L + 545, win0_y - 10, 80, win0_h + 20)
    # Right bay windows
    draw_window(draw, BLD_L + 670, win0_y, win0_w, win0_h)
    draw_window(draw, BLD_L + 815, win0_y, win0_w + 30, win0_h)

    # ── Centre vertical feature strip ─────────────────────────────────────────
    # Vertical accent above door (mimics the photo)
    for sx in [BLD_L + 580, BLD_L + 600]:
        draw.rectangle([sx, PARAPET_BOT, sx + 8, FL0_TOP], fill=PILGRIM)

    # ── Compound / boundary wall ──────────────────────────────────────────────
    draw_brick_wall(draw, BLD_L, COMPOUND_TOP, BLD_R, COMPOUND_BOT)
    # Plinth top cap over brick
    draw_band(draw, BLD_L, COMPOUND_TOP, BLD_R, COMPOUND_TOP + 10, MOON_CRATER)

    # ── Grass strip ───────────────────────────────────────────────────────────
    for y in range(GROUND_TOP, GROUND_TOP + 30):
        t = (y - GROUND_TOP) / 30
        draw.line([(0, y), (W, y)], fill=lerp((95, 110, 55), (55, 75, 30), t))

    # ── Shadow / depth on building edges ─────────────────────────────────────
    for i in range(12):
        alpha = int(50 * (1 - i / 12))
        draw.line([(BLD_L + i, PARAPET_TOP), (BLD_L + i, PLINTH_BOT)],
                  fill=lerp(ICED_SILVER, (0, 0, 0), 0.04 * (12 - i)))
        draw.line([(BLD_R - i, PARAPET_TOP), (BLD_R - i, PLINTH_BOT)],
                  fill=lerp(ICED_SILVER, (0, 0, 0), 0.04 * (12 - i)))

    # ── Fonts ─────────────────────────────────────────────────────────────────
    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    font_sm_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    font_lg = font_sm = None
    for fp in font_paths:
        try:
            font_lg = ImageFont.truetype(fp, 18)
            break
        except Exception:
            pass
    for fp in font_sm_paths:
        try:
            font_sm = ImageFont.truetype(fp, 12)
            break
        except Exception:
            pass
    if font_lg is None:
        font_lg = ImageFont.load_default()
    if font_sm is None:
        font_sm = ImageFont.load_default()

    # ── Title block ───────────────────────────────────────────────────────────
    draw.rectangle([10, 10, 490, 60], fill=(255, 255, 255, 200), outline=(200, 195, 190))
    draw.text((18, 14), "EXTERIOR COLOUR RENDER  —  FRONT ELEVATION", fill=(40, 40, 40), font=font_lg)
    draw.text((18, 36), "Paint: Asian Paints Apex Shyne  |  Scale: NTS", fill=(90, 90, 85), font=font_sm)

    # ── Colour legend ─────────────────────────────────────────────────────────
    draw_legend(draw, font_sm, font_lg)

    img.save(output, quality=95)
    print(f"✓ Render saved → {os.path.abspath(output)}")
    return img


if __name__ == "__main__":
    render("render_output.png")
