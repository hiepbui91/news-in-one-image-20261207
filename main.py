"""The World Today - Monday 7 December 2026.

A one-page newspaper front page drawn with pure Python stdlib.
No network, no third-party libraries, no external images or fonts:
text is rendered with a small 5x7 bitmap font defined below, and every
illustration is drawn from rectangles, lines and circles.

Output: $MAKEFUN_OUTPUT_DIR/entry.png (1024x1024, under 1 MiB).
Deterministic: the same input always produces the same bytes.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (248, 244, 233)
INK = (20, 20, 20)
RED = (172, 30, 30)
NAVY = (18, 38, 74)
GREY = (110, 105, 94)
WHITE = (255, 255, 255)
GOLD = (206, 164, 52)
SAND = (216, 192, 152)
BROWN = (120, 82, 50)
SKY = (172, 208, 230)
SEA = (36, 82, 122)
DUSK = (235, 150, 84)
BLUE = (34, 82, 158)
YELLOW = (233, 197, 66)
GREEN = (44, 108, 60)
STEEL = (118, 126, 136)
DARK = (52, 52, 52)
ORANGE = (214, 110, 40)

# ------------------------------------------------------------------ font
# 5x7 bitmap font. Each glyph is 7 strings of 5 characters ('#' = on).
# Text is upper-cased before rendering, so only one case is needed.

FONT = {
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    "C": (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    "D": ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "F": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    "G": (" ####", "#    ", "#    ", "#  ##", "#   #", "#   #", " ### "),
    "H": ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "I": (" ### ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "J": ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    "K": ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    "L": ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    "N": ("#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "P": ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    "Q": (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    "R": ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "U": ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "V": ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "X": ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    "Y": ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "Z": ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    "0": (" ### ", "#   #", "#  ##", "# # #", "##  #", "#   #", " ### "),
    "1": ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "2": (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    "3": ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    "4": ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    "5": ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    "6": (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "8": (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    "9": (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    ".": ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ",": ("     ", "     ", "     ", "     ", "     ", " ##  ", " #   "),
    ":": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    ";": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", " #   "),
    "!": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    "?": (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    "'": ("  #  ", "  #  ", " #   ", "     ", "     ", "     ", "     "),
    '"': (" # # ", " # # ", "     ", "     ", "     ", "     ", "     "),
    "-": ("     ", "     ", "     ", "#####", "     ", "     ", "     "),
    "(": ("   # ", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   # "),
    ")": (" #   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", " #   "),
    "/": ("    #", "    #", "   # ", "  #  ", " #   ", "#    ", "#    "),
    "&": (" ##  ", "#  # ", "# #  ", " #   ", "# # #", "#  # ", " ## #"),
    "%": ("#   #", "#  # ", "   # ", "  #  ", " #   ", "#  # ", "#   #"),
    "$": ("  #  ", " ####", "# # #", " ### ", "  # #", "#### ", "  #  "),
    "#": (" # # ", " # # ", "#####", " # # ", "#####", " # # ", " # # "),
    "@": (" ### ", "#   #", "# ###", "# # #", "# ###", "#    ", " ### "),
    "+": ("     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "),
    "=": ("     ", "     ", "#####", "     ", "#####", "     ", "     "),
    "*": ("     ", " # # ", "  #  ", "#####", "  #  ", " # # ", "     "),
    "_": ("     ", "     ", "     ", "     ", "     ", "     ", "#####"),
    "<": ("   # ", "  #  ", " #   ", "#    ", " #   ", "  #  ", "   # "),
    ">": (" #   ", "  #  ", "   # ", "    #", "   # ", "  #  ", " #   "),
    "•": ("     ", "     ", " ### ", " ### ", " ### ", "     ", "     "),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns lines that fit inside max_width."""
    char_w = 6 * scale
    max_chars = max(1, (max_width + scale) // char_w)
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if len(trial) <= max_chars:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                while len(word) > max_chars:
                    lines.append(word[:max_chars])
                    word = word[max_chars:]
                cur = word
        if cur:
            lines.append(cur)
    return lines


# ------------------------------------------------------------------ canvas

class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.pix = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.pix[i:i + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.pix[base:base + (x1 - x0) * 3] = bytes(color) * (x1 - x0)

    def hline(self, x, y, length, color, thick=1):
        self.fill_rect(x, y, length, thick, color)

    def vline(self, x, y, length, color, thick=1):
        self.fill_rect(x, y, thick, length, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(thick):
                for b in range(thick):
                    self.set(x0 + a, y0 + b, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, fill=True):
        if fill:
            for yy in range(cy - r, cy + r + 1):
                half = int((r * r - (yy - cy) ** 2) ** 0.5) if r * r >= (yy - cy) ** 2 else 0
                self.hline(cx - half, yy, half * 2 + 1, color)
        else:
            import math
            for deg in range(0, 360, 2):
                a = math.radians(deg)
                self.set(cx + int(r * math.cos(a)), cy + int(r * math.sin(a)), color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        ys = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = ys
        for y in range(ay, cy + 1):
            if y < by:
                t1 = (y - ay) / max(1, by - ay)
                xa = ax + (bx - ax) * t1
            else:
                xa = bx
            t2 = (y - ay) / max(1, cy - ay)
            xb = ax + (cx - ax) * t2
            if xa > xb:
                xa, xb = xb, xa
            self.hline(int(xa), y, int(xb) - int(xa) + 1, color)

    def draw_text(self, x, y, text, scale, color):
        text = text.upper()
        cx = x
        for ch in text:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx

    def draw_text_centered(self, x, y, width, text, scale, color):
        tw = text_width(text, scale)
        return self.draw_text(x + max(0, (width - tw) // 2), y, text, scale, color)

    def draw_lines(self, x, y, lines, scale, color, leading=None):
        if leading is None:
            leading = 9 * scale
        for line in lines:
            self.draw_text(x, y, line, scale, color)
            y += leading
        return y


# ------------------------------------------------------------------ png

def write_png(canvas, path):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.pix[y * canvas.w * 3:(y + 1) * canvas.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# ------------------------------------------------------------------ art

def art_gaza(c, x, y, w, h):
    """Dawn skyline of Gaza City with smoke rising from one building."""
    c.fill_rect(x, y, w, h, SKY)
    c.fill_rect(x, y + h - 46, w, 46, SAND)
    # sun low on the horizon
    c.circle(x + w - 70, y + 42, 22, GOLD)
    c.circle(x + w - 70, y + 42, 16, YELLOW)
    # skyline, left to right
    heights = [58, 92, 70, 110, 64, 96, 78, 120, 66]
    bx = x + 6
    step = (w - 12) // len(heights)
    for i, hh in enumerate(heights):
        bw = step - 8
        by = y + h - 46 - hh
        c.fill_rect(bx, by, bw, hh + 46, BROWN if i % 2 else DARK)
        for wy in range(by + 10, y + h - 52, 16):
            for wx in range(bx + 5, bx + bw - 5, 12):
                c.fill_rect(wx, wy, 5, 6, YELLOW)
        bx += step
    # damaged building: broken top + smoke
    tx = x + w // 2 - 20
    c.triangle(tx, y + h - 46 - 120, tx + 34, y + h - 46 - 120,
               tx + 17, y + h - 46 - 96, DARK)
    c.circle(x + w // 2, y + 52, 14, GREY)
    c.circle(x + w // 2 - 12, y + 34, 18, GREY)
    c.circle(x + w // 2 + 10, y + 22, 12, GREY)
    c.fill_rect(x, y + h - 8, w, 8, DARK)


def art_mine(c, x, y, w, h):
    """Desert mine camp: headframe tower, tents and mountains."""
    c.fill_rect(x, y, w, h, SKY)
    c.circle(x + w - 34, y + 26, 16, GOLD)
    # mountains
    c.triangle(x, y + h - 60, x + w // 2, y + 18, x + w, y + h - 60, BROWN)
    c.triangle(x + w // 3, y + h - 60, x + w, y + 34, x + w + 40, y + h - 60, SAND)
    c.fill_rect(x, y + h - 60, w, 60, SAND)
    # headframe tower
    tx = x + 34
    c.fill_rect(tx, y + 12, 44, 6, DARK)
    c.line(tx + 4, y + h - 60, tx + 14, y + 18, DARK, 4)
    c.line(tx + 40, y + h - 60, tx + 30, y + 18, DARK, 4)
    c.line(tx + 6, y + h - 40, tx + 38, y + h - 40, DARK, 3)
    c.line(tx + 10, y + h - 60, tx + 34, y + h - 40, DARK, 3)
    c.line(tx + 34, y + h - 60, tx + 10, y + h - 40, DARK, 3)
    c.fill_rect(tx + 12, y + 18, 20, 10, RED)
    # tents
    for i, txx in enumerate((x + w - 120, x + w - 70)):
        c.triangle(txx, y + h - 60, txx + 20, y + h - 88, txx + 40, y + h - 60,
                   WHITE if i == 0 else RED)
    # small figures
    for fx in (x + 120, x + 150, x + 180):
        c.circle(fx, y + h - 74, 4, INK)
        c.fill_rect(fx - 3, y + h - 70, 6, 14, INK)


def art_port(c, x, y, w, h):
    """Red Sea port: pier, ship, sea and a missile streak in the sky."""
    c.fill_rect(x, y, w, h, SKY)
    c.circle(x + 40, y + 24, 15, GOLD)
    # missile streak
    c.line(x + w - 30, y + 8, x + w - 120, y + 52, RED, 3)
    c.circle(x + w - 118, y + 52, 6, ORANGE)
    c.circle(x + w - 108, y + 56, 4, YELLOW)
    # sea
    c.fill_rect(x, y + h // 2 + 10, w, h // 2 - 10, SEA)
    for wy in range(y + h // 2 + 22, y + h - 6, 14):
        for wx in range(x + 8, x + w - 20, 46):
            c.line(wx, wy, wx + 22, wy, WHITE, 2)
    # ship
    sx, sy = x + 26, y + h // 2 - 6
    c.fill_rect(sx, sy, 96, 20, DARK)
    c.fill_rect(sx + 14, sy - 22, 56, 22, STEEL)
    c.fill_rect(sx + 30, sy - 34, 8, 12, DARK)
    # pier
    c.fill_rect(x + w - 90, y + h // 2 + 10, 74, 16, BROWN)
    for px in range(x + w - 86, x + w - 14, 18):
        c.fill_rect(px, y + h // 2 + 26, 5, h // 2 - 26, BROWN)


def art_whitehouse(c, x, y, w, h):
    """White House portico with flags and a podium."""
    c.fill_rect(x, y, w, h, SKY)
    c.fill_rect(x, y + h - 30, w, 30, GREEN)
    # main block
    c.fill_rect(x + 30, y + 44, w - 60, h - 74, WHITE)
    c.fill_rect(x + 30, y + 44, w - 60, 6, GREY)
    # columns
    for cx in range(x + 52, x + w - 52, 34):
        c.fill_rect(cx, y + 56, 10, h - 86, STEEL)
    # windows between the columns
    for wx in range(x + 68, x + w - 68, 34):
        c.fill_rect(wx, y + 66, 12, 16, NAVY)
    # pediment, narrower than the block
    c.triangle(x + w // 2 - 88, y + 44, x + w // 2, y + 12,
               x + w // 2 + 88, y + 44, WHITE)
    c.circle(x + w // 2, y + 34, 7, GOLD)
    # door
    c.fill_rect(x + w // 2 - 12, y + h - 62, 24, 32, NAVY)
    # flags
    for fx, fc in ((x + 44, RED), (x + w - 52, BLUE)):
        c.line(fx + 3, y + 18, fx + 3, y + 52, INK, 2)
        c.fill_rect(fx + 5, y + 18, 20, 12, fc)
    # podium
    c.fill_rect(x + w // 2 - 26, y + h - 52, 52, 22, BROWN)
    c.circle(x + w // 2, y + h - 62, 6, INK)


def art_ai(c, x, y, w, h):
    """Circuit board: chip in the middle, traces and glowing nodes."""
    c.fill_rect(x, y, w, h, NAVY)
    # traces
    for ty in (y + 22, y + h - 22):
        c.hline(x + 12, ty, w - 24, STEEL, 2)
    for tx in (x + 22, x + w - 22):
        c.vline(tx, y + 12, h - 24, STEEL, 2)
    c.line(x + 22, y + 22, x + w // 2 - 30, y + h // 2, STEEL, 2)
    c.line(x + w - 22, y + 22, x + w // 2 + 30, y + h // 2, STEEL, 2)
    c.line(x + 22, y + h - 22, x + w // 2 - 30, y + h // 2, STEEL, 2)
    c.line(x + w - 22, y + h - 22, x + w // 2 + 30, y + h // 2, STEEL, 2)
    # chip
    cx, cy = x + w // 2, y + h // 2
    c.fill_rect(cx - 34, cy - 26, 68, 52, INK)
    c.fill_rect(cx - 26, cy - 18, 52, 36, GOLD)
    c.fill_rect(cx - 14, cy - 8, 28, 16, NAVY)
    for i in range(5):
        c.fill_rect(cx - 34 + i * 14, cy - 34, 5, 8, GOLD)
        c.fill_rect(cx - 34 + i * 14, cy + 26, 5, 8, GOLD)
    # nodes
    for nx, ny, nr in ((x + 22, y + 22, 6), (x + w - 22, y + 22, 6),
                       (x + 22, y + h - 22, 6), (x + w - 22, y + h - 22, 6)):
        c.circle(nx, ny, nr, RED)
        c.circle(nx, ny, 3, YELLOW)


def art_rome(c, x, y, w, h):
    """Rome: Colosseum arches under a blue sky, with two flags."""
    c.fill_rect(x, y, w, h, SKY)
    c.circle(x + w - 36, y + 24, 15, GOLD)
    c.fill_rect(x, y + h - 34, w, 34, SAND)
    # colosseum body
    bx, by, bw, bh = x + 20, y + h - 96, w - 40, 62
    c.fill_rect(bx, by, bw, bh, SAND)
    c.fill_rect(bx, by, bw, 8, BROWN)
    # arches row
    for ax in range(bx + 12, bx + bw - 20, 34):
        c.fill_rect(ax, by + 20, 18, 34, NAVY)
        c.circle(ax + 9, by + 20, 9, NAVY)
    # top tier windows
    for ax in range(bx + 16, bx + bw - 12, 34):
        c.fill_rect(ax, by + 10, 10, 8, BROWN)
    # flags: France and Italy colours as simple stripes
    for i, fx in enumerate((x + 40, x + w - 66)):
        c.line(fx + 3, y + 14, fx + 3, y + 48, INK, 2)
        cols = (BLUE, WHITE, RED) if i == 0 else (GREEN, WHITE, RED)
        for j, cc in enumerate(cols):
            c.fill_rect(fx + 5 + j * 8, y + 14, 8, 12, cc)


# ------------------------------------------------------------------ page

def rule(c, y, thick=2):
    c.hline(28, y, 968, INK, thick)


def story_block(c, x, y, w, kicker, headline, body, source, art, art_h,
                head_scale=2, body_scale=2, body_lines=3):
    """One story: kicker, headline, art, body, source line. Returns bottom y."""
    c.draw_text(x, y, kicker, 1, RED)
    y += 16
    lines = wrap_text(headline, w, head_scale)
    y = c.draw_lines(x, y, lines, head_scale, INK, leading=9 * head_scale + 2)
    y += 4
    if art is not None:
        art(c, x, y, w, art_h)
        y += art_h + 8
    blines = wrap_text(body, w, body_scale)[:body_lines]
    y = c.draw_lines(x, y, blines, body_scale, INK,
                     leading=9 * body_scale + 2)
    y += 2
    c.draw_text(x, y, source, 1, GREY)
    return y + 12


def build():
    c = Canvas(W, H, PAPER)

    # ---- masthead
    c.draw_text_centered(28, 18, 968, "THE WORLD TODAY", 7, INK)
    rule(c, 76, 2)
    c.draw_text_centered(28, 86, 968,
                         "MONDAY 7 DECEMBER 2026  -  ONE PAGE, THE WHOLE WORLD",
                         2, NAVY)
    rule(c, 110, 4)

    # ---- lead story: Gaza
    y = 126
    c.draw_text(28, y, "LEAD STORY - GAZA CITY", 2, RED)
    y += 26
    lead_head = wrap_text("HAMAS MILITARY CHIEF KILLED IN GAZA STRIKE", 968, 4)
    y = c.draw_lines(28, y, lead_head, 4, INK, leading=40)
    y += 8
    art_gaza(c, 28, y, 470, 190)
    bx = 518
    lead_body = ("Israel said it killed Nafez Sabih, the head of "
                 "Hamas's military wing, in an overnight strike on "
                 "an apartment building in Gaza City. Gaza medics "
                 "said six people were killed and others wounded. "
                 "Hamas later confirmed Sabih's death.")
    blines = wrap_text(lead_body, 478, 2)
    by = c.draw_lines(bx, y + 2, blines, 2, INK, leading=20)
    c.draw_text(bx, by + 8, "SOURCE: AP - 7 DEC 2026", 1, GREY)
    y = y + 190 + 14
    rule(c, y, 2)

    # ---- middle row: three stories
    y += 14
    top = y
    cols = [
        (28, "PAKISTAN - BALOCHISTAN",
         "16 DEAD IN ATTACK ON PAKISTAN MINE CAMP",
         "Gunmen stormed the Reko Diq mine. Sixteen died, "
         "including hostages.",
         "SOURCE: AP - 7 DEC 2026", art_mine),
        (356, "RED SEA - FARASAN",
         "HOUTHI MISSILE HITS SAUDI RED SEA PORT",
         "Houthi missile hit a pier at Farasan port. Limited "
         "damage, no deaths.",
         "SOURCE: AFP - 7 DEC 2026", art_port),
        (684, "WASHINGTON",
         "TRUMP NAMES WALTZ PRESS SECRETARY",
         "Trump named UN envoy Mike Waltz press secretary. He "
         "starts on 1 January 2027.",
         "SOURCE: AP - 7 DEC 2026", art_whitehouse),
    ]
    bottom = top
    for (cx, kick, head, body, src, art) in cols:
        b = story_block(c, cx, top, 312, kick, head, body, src, art, 96)
        bottom = max(bottom, b)
    y = bottom + 6
    rule(c, y, 2)

    # ---- bottom row: two stories
    y += 14
    top = y
    cols2 = [
        (28, "LONDON - DOHA FORUM",
         "MI6 CHIEF WARNS OF AI 'CATASTROPHIC RISKS'",
         "MI6 chief Blaise Metreweli warned of AI's catastrophic "
         "risks and broad, complex cyber disruption ahead.",
         "SOURCE: AP - 7 DEC 2026", art_ai),
        (520, "ROME - ATREJU FESTIVAL",
         "LE PEN MEETS MELONI IN ROME",
         "France's Marine Le Pen met Italian PM Giorgia Meloni in Rome, "
         "their first meeting in a decade, seeking common ground on "
         "immigration and the EU budget ahead of elections next year.",
         "SOURCE: REUTERS - 7 DEC 2026", art_rome),
    ]
    bottom = top
    for (cx, kick, head, body, src, art) in cols2:
        b = story_block(c, cx, top, 476, kick, head, body, src, art, 88,
                        body_lines=3)
        bottom = max(bottom, b)
    y = bottom + 4
    rule(c, y, 2)

    # ---- footer strip
    y += 10
    c.draw_text(28, y, "ALSO TODAY -", 2, RED)
    strip = ("SRI LANKA: POLICE ARRESTED 120 FOREIGNERS IN A RAID ON A "
             "SUSPECTED CYBER-SCAM CENTRE IN COLOMBO. - THE HINDU, 7 DEC 2026")
    slines = wrap_text(strip, 968 - text_width("ALSO TODAY - ", 2) - 8, 2)
    c.draw_lines(28 + text_width("ALSO TODAY - ", 2) + 8, y, slines, 2, INK,
                 leading=20)
    y += 44
    c.draw_text_centered(28, y, 968,
                         "ALL STORIES SOURCED AND DATED ON THIS PAGE  -  "
                         "THE WORLD TODAY, MONDAY 7 DECEMBER 2026",
                         1, GREY)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "./output"
    os.makedirs(out_dir, exist_ok=True)
    canvas = build()
    write_png(canvas, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
