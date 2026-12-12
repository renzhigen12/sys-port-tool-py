#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate app icons for the port manager tool.
Draws a modern flat icon: rounded-square blue gradient background,
white ethernet-port glyph (body + pins) and a green activity LED.
Run with the project venv (from the project root):
    .venv\\Scripts\\python scripts/make_icon.py
"""

import os

from PIL import Image, ImageDraw

# 图标统一输出到 assets/，与预览图放在一起
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

S = 1024  # master canvas (supersampled, downscaled for each ico size)
MARGIN = 64
RADIUS = 200

# --- background: vertical gradient inside a rounded square ---------------
top_color = (96, 165, 250)    # light blue
bottom_color = (30, 64, 175)  # deep blue

grad = Image.new("RGBA", (S, S))
gd = ImageDraw.Draw(grad)
for y in range(S):
    t = y / (S - 1)
    c = tuple(round(top_color[i] + (bottom_color[i] - top_color[i]) * t) for i in range(3)) + (255,)
    gd.line([(0, y), (S, y)], fill=c)

mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle(
    [MARGIN, MARGIN, S - MARGIN, S - MARGIN], radius=RADIUS, fill=255
)

img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
img.paste(grad, (0, 0), mask)

d = ImageDraw.Draw(img)
WHITE = (255, 255, 255, 255)

# --- glyph: ethernet port (body with 6 pins on top) ----------------------
# port body
d.rounded_rectangle([292, 570, 732, 800], radius=52, fill=WHITE)

# 6 pins rising from the body
n, x0, x1 = 6, 356, 668
dx = (x1 - x0) / (n - 1)
for i in range(n):
    cx = x0 + i * dx
    d.rounded_rectangle([cx - 24, 420, cx + 24, 590], radius=24, fill=WHITE)

# --- green activity LED inside the port body (bottom-right) ---------------
led_cx, led_cy, led_r = 664, 742, 34
d.ellipse(
    [led_cx - led_r, led_cy - led_r, led_cx + led_r, led_cy + led_r],
    fill=(34, 197, 94, 255),
)
d.ellipse(
    [led_cx - 13, led_cy - 13, led_cx + 13, led_cy + 13],
    fill=(220, 252, 231, 255),
)

# three small link-light dots on the left of the body
for i in range(3):
    cx = 366 + i * 56
    d.ellipse([cx - 12, 730, cx + 12, 754], fill=(96, 165, 250, 255))

# --- export: multi-size .ico + PNG (Linux) + .icns (macOS) ---------------
sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
img.save(os.path.join(ASSETS_DIR, "icon.ico"), sizes=sizes)

# 256px PNG：Linux 窗口图标用
img.resize((256, 256), Image.Resampling.LANCZOS).save(
    os.path.join(ASSETS_DIR, "icon.png")
)

# 256px PNG 预览图（不参与打包）
img.resize((256, 256), Image.Resampling.LANCZOS).save(
    os.path.join(ASSETS_DIR, "icon_preview.png")
)

# macOS .icns 要求多尺寸，PIL 会写入标准 icns 类型
img.save(os.path.join(ASSETS_DIR, "icon.icns"), format="ICNS")

print("assets/icon.ico / icon.png / icon.icns / icon_preview.png generated")
