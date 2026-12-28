import math
import os
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

FONT_DIR = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
SERIF_TITLE = "BOD_R.TTF"
SERIF_ITALIC = "BOD_I.TTF"
SANS = "GIL_____.TTF"
SANS_BOLD = "GILB____.TTF"

GOLD_STOPS = [
    (0.0, "#3a260e"),
    (0.09, "#8a6127"),
    (0.22, "#e6c575"),
    (0.31, "#fff1bd"),
    (0.42, "#c99b45"),
    (0.62, "#886024"),
    (0.78, "#c3943c"),
    (0.90, "#f3da93"),
    (1.0, "#483011"),
]

GOLD_DARK_STOPS = [
    (0.0, "#2a1a08"),
    (0.10, "#6d4a1c"),
    (0.24, "#c49a4e"),
    (0.33, "#efd692"),
    (0.44, "#a87c34"),
    (0.64, "#6b481a"),
    (0.80, "#a67b34"),
    (0.92, "#d9b86e"),
    (1.0, "#34200c"),
]

BLACK_CAP_STOPS = [
    (0.0, "#040404"),
    (0.12, "#141414"),
    (0.30, "#3c3c3c"),
    (0.37, "#1b1b1b"),
    (0.70, "#070707"),
    (0.88, "#242424"),
    (1.0, "#050505"),
]


def hexc(value):
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def parse_color(value):
    if isinstance(value, str):
        return hexc(value)
    return tuple(value[:3])


def parse_rgba(value):
    if isinstance(value, str):
        return hexc(value) + (255,)
    if len(value) == 3:
        return tuple(value) + (255,)
    return tuple(value[:4])


def mix(c1, c2, t):
    c1 = parse_color(c1)
    c2 = parse_color(c2)
    return tuple(int(round(c1[i] + (c2[i] - c1[i]) * t)) for i in range(3))


def lighten(c, t):
    return mix(c, (255, 255, 255), t)


def darken(c, t):
    return mix(c, (0, 0, 0), t)


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), int(size))


def _interp(stops, t, channels):
    parsed = []
    for pos, col in stops:
        if channels == 3:
            parsed.append((pos, parse_color(col)))
        else:
            parsed.append((pos, parse_rgba(col)))
    if t <= parsed[0][0]:
        return parsed[0][1]
    for i in range(len(parsed) - 1):
        p0, c0 = parsed[i]
        p1, c1 = parsed[i + 1]
        if p0 <= t <= p1:
            span = p1 - p0
            f = 0.0 if span == 0 else (t - p0) / span
            return tuple(
                int(round(c0[j] + (c1[j] - c0[j]) * f)) for j in range(channels)
            )
    return parsed[-1][1]


def gradient_rgb(size, stops, vertical=True):
    w, h = size
    strip = Image.new("RGB", (1, 512) if vertical else (512, 1))
    px = strip.load()
    for i in range(512):
        c = _interp(stops, i / 511, 3)
        if vertical:
            px[0, i] = c
        else:
            px[i, 0] = c
    return strip.resize((max(1, w), max(1, h)), Image.BICUBIC)


def gradient_rgba(size, stops, vertical=True):
    w, h = size
    strip = Image.new("RGBA", (1, 512) if vertical else (512, 1))
    px = strip.load()
    for i in range(512):
        c = _interp(stops, i / 511, 4)
        if vertical:
            px[0, i] = c
        else:
            px[i, 0] = c
    return strip.resize((max(1, w), max(1, h)), Image.BICUBIC)


def rounded_mask(size, radii):
    w, h = size
    if isinstance(radii, (int, float)):
        radii = (int(radii),) * 4
    tl, tr, br, bl = [
        int(max(0, min(r, w // 2, h // 2))) for r in radii
    ]
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    if tl:
        d.ellipse((0, 0, 2 * tl - 1, 2 * tl - 1), fill=255)
    if tr:
        d.ellipse((w - 2 * tr, 0, w - 1, 2 * tr - 1), fill=255)
    if br:
        d.ellipse((w - 2 * br, h - 2 * br, w - 1, h - 1), fill=255)
    if bl:
        d.ellipse((0, h - 2 * bl, 2 * bl - 1, h - 1), fill=255)
    mid_top = min(tl, h - 1)
    mid_bottom = h - 1 - bl
    if mid_top <= mid_bottom:
        d.rectangle((0, mid_top, w - 1, mid_bottom), fill=255)
    if tl <= w - 1 - tr:
        top_end = max(1, min(h, max(tl, tr)))
        d.rectangle((tl, 0, w - 1 - tr, top_end), fill=255)
    if bl <= w - 1 - br:
        bottom_start = max(0, h - 1 - max(bl, br))
        d.rectangle((bl, bottom_start, w - 1 - br, h - 1), fill=255)
    return m


def ellipse_mask(size):
    w, h = size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).ellipse((0, 0, w - 1, h - 1), fill=255)
    return m


def poly_mask(size, points):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon(points, fill=255)
    return m


def hex_points(w, h, cut):
    return [
        (cut, 0),
        (w - cut, 0),
        (w, cut * 1.25),
        (w, h - cut),
        (w - cut, h),
        (cut, h),
        (0, h - cut),
        (0, cut * 1.25),
    ]


def composite_tile(base, tile, xy):
    x, y = xy
    tw, th = tile.size
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(base.width, x + tw)
    y1 = min(base.height, y + th)
    if x0 >= x1 or y0 >= y1:
        return
    crop = tile.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    region = base.crop((x0, y0, x1, y1))
    if region.mode == "RGB":
        out = Image.alpha_composite(region.convert("RGBA"), crop).convert("RGB")
    else:
        out = Image.alpha_composite(region, crop)
    base.paste(out, (x0, y0))


def paint(
    layer,
    box,
    mask,
    stops=None,
    rgba_stops=None,
    color=None,
    vertical=True,
    opacity=1.0,
    blur=0.0,
):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if w <= 0 or h <= 0:
        return
    if mask.size != (w, h):
        mask = mask.resize((w, h), Image.LANCZOS)
    if blur:
        mask = mask.filter(ImageFilter.GaussianBlur(blur))
    if opacity != 1.0:
        mask = mask.point(lambda v: int(v * opacity))
    if rgba_stops is not None:
        tile = gradient_rgba((w, h), rgba_stops, vertical)
    elif stops is not None:
        tile = gradient_rgb((w, h), stops, vertical).convert("RGBA")
    else:
        tile = Image.new("RGBA", (w, h), parse_rgba(color or (255, 255, 255, 255)))
    tile.putalpha(ImageChops.multiply(tile.getchannel("A"), mask))
    composite_tile(layer, tile, (x0, y0))


def paint_glow(canvas, cx, cy, rx, ry, color, opacity, power=2.0):
    if rx <= 0 or ry <= 0:
        return
    mw = mh = 192
    mask = Image.new("L", (mw, mh))
    px = mask.load()
    for j in range(mh):
        ny = (j + 0.5) / mh * 2 - 1
        for i in range(mw):
            nx = (i + 0.5) / mw * 2 - 1
            d = math.sqrt(nx * nx + ny * ny)
            v = 0.0 if d >= 1 else (1 - d) ** power
            px[i, j] = int(max(0, min(255, v * 255)))
    mask = mask.resize((2 * rx, 2 * ry), Image.BICUBIC)
    mask = mask.point(lambda v: int(v * opacity))
    tile = Image.new("RGBA", (2 * rx, 2 * ry), parse_color(color) + (255,))
    tile.putalpha(mask)
    composite_tile(canvas, tile, (cx - rx, cy - ry))


def radial_tile(size, color, opacity=1.0, power=2.0):
    w, h = size
    mw = mh = 192
    mask = Image.new("L", (mw, mh))
    px = mask.load()
    for j in range(mh):
        ny = (j + 0.5) / mh * 2 - 1
        for i in range(mw):
            nx = (i + 0.5) / mw * 2 - 1
            d = math.sqrt(nx * nx + ny * ny)
            v = 0.0 if d >= 1 else (1 - d) ** power
            px[i, j] = int(max(0, min(255, v * 255 * opacity)))
    mask = mask.resize((w, h), Image.BICUBIC)
    tile = Image.new("RGBA", (w, h), parse_color(color) + (255,))
    tile.putalpha(mask)
    return tile


def full_mask(size, box, radius=None, shape="round", blur=0.0, opacity=1.0):
    m = Image.new("L", size, 0)
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    x1 = max(x0 + 1, x1)
    y1 = max(y0 + 1, y1)
    d = ImageDraw.Draw(m)
    if shape == "ellipse":
        d.ellipse((x0, y0, x1, y1), fill=255)
    elif shape == "polygon":
        d.polygon(box, fill=255)
    else:
        r = int(radius or 0)
        if r > 0:
            d.rounded_rectangle((x0, y0, x1, y1), radius=r, fill=255)
        else:
            d.rectangle((x0, y0, x1, y1), fill=255)
    if blur:
        m = m.filter(ImageFilter.GaussianBlur(blur))
    if opacity != 1.0:
        m = m.point(lambda v: int(v * opacity))
    return m


def clip_to(mask, clip):
    return ImageChops.multiply(mask, clip)


def bezier(*args):
    if len(args) >= 2 and isinstance(args[-1], (int, float)):
        n = int(args[-1])
        ctrl = args[:-1]
    else:
        n = 80
        ctrl = args
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        if len(ctrl) == 3:
            p0, p1, p2 = ctrl
            x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        else:
            p0, p1, p2, p3 = ctrl
            x = (
                mt**3 * p0[0]
                + 3 * mt**2 * t * p1[0]
                + 3 * mt * t**2 * p2[0]
                + t**3 * p3[0]
            )
            y = (
                mt**3 * p0[1]
                + 3 * mt**2 * t * p1[1]
                + 3 * mt * t**2 * p2[1]
                + t**3 * p3[1]
            )
        pts.append((x, y))
    return pts


def rotated_leaf_points(cx, cy, length, width, angle_deg):
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    pts = []
    n = 36
    for i in range(n + 1):
        t = i / n
        x = (t - 0.5) * length
        w = math.sin(math.pi * t) ** 0.8 * width * 0.5
        pts.append((x, -w))
    for i in range(n, -1, -1):
        t = i / n
        x = (t - 0.5) * length
        w = math.sin(math.pi * t) ** 0.8 * width * 0.5
        pts.append((x, w))
    return [
        (cx + px * ca - py * sa, cy + px * sa + py * ca) for px, py in pts
    ]


def _tapered_path(draw, pts, w0, w1, fill=255):
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        t = i / max(1, n - 1)
        r = (w0 + (w1 - w0) * t) * 0.5
        draw.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def _apply_half_mask(canvas, half_mask, color, opacity, expand=False):
    mask = half_mask.filter(ImageFilter.GaussianBlur(4)).resize(
        canvas.size, Image.BICUBIC
    )
    mask = mask.point(lambda v: int(v * opacity))
    tile = Image.new("RGBA", canvas.size, parse_color(color) + (255,))
    tile.putalpha(mask)
    composite_tile(canvas, tile, (0, 0))


def build_backdrop(cfg, canvas_size, baseline_y):
    w, h = canvas_size
    canvas = gradient_rgb((w, h), cfg["stops"], vertical=True)
    for glow in cfg.get("glows", []):
        gx = int(w * glow["x"])
        gy = int(h * glow["y"])
        paint_glow(
            canvas,
            gx,
            gy,
            int(w * glow["rx"]),
            int(h * glow["ry"]),
            glow["color"],
            glow.get("opacity", 0.5),
            glow.get("power", 2.2),
        )
    sy = cfg["surface_y"]
    sh = h - sy
    surface = gradient_rgb((w, sh), cfg["surface"], vertical=True).convert("RGBA")
    transition = cfg.get("surface_transition", 320)
    alpha = Image.new("L", (1, sh))
    apx = alpha.load()
    for y in range(sh):
        apx[0, y] = int(255 * smoothstep(y / max(1, transition)))
    alpha = alpha.resize((w, sh), Image.BICUBIC)
    surface.putalpha(alpha)
    composite_tile(canvas, surface, (0, sy))
    for glow in cfg.get("surface_glows", []):
        paint_glow(
            canvas,
            int(w * glow["x"]),
            int(sy + sh * glow.get("y", 0.0)),
            int(w * glow["rx"]),
            int(h * glow["ry"]),
            glow["color"],
            glow.get("opacity", 0.4),
            glow.get("power", 1.8),
        )
    return canvas


def draw_arch_light(canvas, box, color, opacity, blur, radius):
    hw, hh = canvas.width // 2, canvas.height // 2
    x0, y0, x1, y1 = [int(v) for v in box]
    x0 //= 2
    x1 //= 2
    y0 //= 2
    y1 //= 2
    bw, bh = max(1, x1 - x0), max(1, y1 - y0)
    arch = rounded_mask((bw, bh), (min(bw // 2, radius // 2),) * 2 + (8, 8))
    layer = Image.new("L", (hw, hh), 0)
    layer.paste(arch, (x0, y0))
    layer = layer.filter(ImageFilter.GaussianBlur(max(1, blur // 2)))
    layer = layer.resize(canvas.size, Image.BICUBIC)
    layer = layer.point(lambda v: int(v * opacity))
    tile = Image.new("RGBA", canvas.size, parse_color(color) + (255,))
    tile.putalpha(layer)
    composite_tile(canvas, tile, (0, 0))


def draw_leaf_shadow(canvas, stem, count, length, width, color, opacity, blur):
    hw, hh = canvas.width // 2, canvas.height // 2
    sx = lambda v: v * hw
    sy = lambda v: v * hh
    p0, p1, p2, p3 = [(sx(x), sy(y)) for x, y in stem]
    pts = bezier(p0, p1, p2, p3, 140)
    layer = Image.new("L", (hw, hh), 0)
    draw = ImageDraw.Draw(layer)
    draw.line(pts, fill=255, width=max(6, int(length * hw * 0.018)), joint="curve")
    for i in range(count):
        t = 0.14 + 0.74 * (i / max(1, count - 1))
        idx = int(t * (len(pts) - 1))
        x, y = pts[idx]
        x2, y2 = pts[min(len(pts) - 1, idx + 4)]
        tangent = math.degrees(math.atan2(y2 - y, x2 - x))
        side = 1 if i % 2 == 0 else -1
        angle = tangent + side * (52 + 8 * math.sin(i * 1.7))
        scale = 0.78 + 0.35 * math.sin(i * 1.3 + 0.4) ** 2
        pts_leaf = rotated_leaf_points(
            x,
            y,
            length * hw * scale,
            width * hw * scale,
            angle,
        )
        draw.polygon(pts_leaf, fill=255)
    layer = layer.filter(ImageFilter.GaussianBlur(max(1, blur // 2)))
    layer = layer.resize(canvas.size, Image.BICUBIC)
    layer = layer.point(lambda v: int(v * opacity))
    tile = Image.new("RGBA", canvas.size, parse_color(color) + (255,))
    tile.putalpha(layer)
    composite_tile(canvas, tile, (0, 0))


def draw_grass_shadow(canvas, base, color, opacity, blur, blades=9, height=0.55):
    hw, hh = canvas.width // 2, canvas.height // 2
    bx, by = base[0] * hw, base[1] * hh
    layer = Image.new("L", (hw, hh), 0)
    draw = ImageDraw.Draw(layer)
    rng = random.Random(int(bx * 13 + by * 7))
    for i in range(blades):
        spread = (i / max(1, blades - 1) - 0.5) * 2
        lean = spread * 0.28 + rng.uniform(-0.05, 0.05)
        topx = bx + lean * hw
        topy = by - height * hh * rng.uniform(0.75, 1.08)
        ctrl1 = (bx + spread * 0.05 * hw, by - height * hh * 0.35)
        ctrl2 = (topx - lean * 0.45 * hw, by - height * hh * 0.72)
        pts = bezier((bx + spread * 0.03 * hw, by), ctrl1, ctrl2, (topx, topy), 60)
        _tapered_path(draw, pts, 22, 3)
    layer = layer.filter(ImageFilter.GaussianBlur(max(1, blur // 2)))
    layer = layer.resize(canvas.size, Image.BICUBIC)
    layer = layer.point(lambda v: int(v * opacity))
    tile = Image.new("RGBA", canvas.size, parse_color(color) + (255,))
    tile.putalpha(layer)
    composite_tile(canvas, tile, (0, 0))


def draw_ribbons(canvas, ribbons, color, opacity, blur):
    hw, hh = canvas.width // 2, canvas.height // 2
    layer = Image.new("L", (hw, hh), 0)
    draw = ImageDraw.Draw(layer)
    for rb in ribbons:
        p0, p1, p2, p3 = [
            (rb["pts"][k][0] * hw, rb["pts"][k][1] * hh) for k in range(4)
        ]
        pts = bezier(p0, p1, p2, p3, 120)
        amp = rb.get("amp", 0.0) * hw
        freq = rb.get("freq", 1.5)
        wobbled = []
        n = len(pts)
        for i, (x, y) in enumerate(pts):
            t = i / max(1, n - 1)
            wobbled.append((x + math.sin(t * math.pi * 2 * freq) * amp, y))
        _tapered_path(
            draw,
            wobbled,
            rb["w0"] * hw,
            rb["w1"] * hw,
        )
    layer = layer.filter(ImageFilter.GaussianBlur(max(1, blur // 2)))
    layer = layer.resize(canvas.size, Image.BICUBIC)
    layer = layer.point(lambda v: int(v * opacity))
    tile = Image.new("RGBA", canvas.size, parse_color(color) + (255,))
    tile.putalpha(layer)
    composite_tile(canvas, tile, (0, 0))


def draw_folds(canvas, folds, light_color, dark_color, opacity, blur):
    hw, hh = canvas.width // 2, canvas.height // 2
    for mode in ("light", "dark"):
        layer = Image.new("L", (hw, hh), 0)
        draw = ImageDraw.Draw(layer)
        for fd in folds:
            if fd.get("mode", "light") != mode:
                continue
            p0, p1, p2, p3 = [
                (fd["pts"][k][0] * hw, fd["pts"][k][1] * hh) for k in range(4)
            ]
            pts = bezier(p0, p1, p2, p3, 100)
            w = fd["width"] * hw
            _tapered_path(draw, pts, w * 0.35, w)
        layer = layer.filter(ImageFilter.GaussianBlur(max(1, blur // 2)))
        layer = layer.resize(canvas.size, Image.BICUBIC)
        layer = layer.point(lambda v: int(v * opacity * (1.0 if mode == "light" else 0.8)))
        color = light_color if mode == "light" else dark_color
        tile = Image.new("RGBA", canvas.size, parse_color(color) + (255,))
        tile.putalpha(layer)
        composite_tile(canvas, tile, (0, 0))


def draw_caustics(canvas, curves, color, opacity, blur):
    hw, hh = canvas.width // 2, canvas.height // 2
    layer = Image.new("L", (hw, hh), 0)
    draw = ImageDraw.Draw(layer)
    for cv in curves:
        p0, p1, p2, p3 = [
            (cv["pts"][k][0] * hw, cv["pts"][k][1] * hh) for k in range(4)
        ]
        pts = bezier(p0, p1, p2, p3, 120)
        amp = cv.get("amp", 0.02) * hw
        freq = cv.get("freq", 3.0)
        wavy = []
        n = len(pts)
        for i, (x, y) in enumerate(pts):
            t = i / max(1, n - 1)
            wavy.append((x, y + math.sin(t * math.pi * 2 * freq) * amp))
        draw.line(
            wavy,
            fill=255,
            width=max(2, int(cv.get("width", 0.006) * hw)),
            joint="curve",
        )
    layer = layer.filter(ImageFilter.GaussianBlur(max(1, blur // 2)))
    layer = layer.resize(canvas.size, Image.BICUBIC)
    layer = layer.point(lambda v: int(v * opacity))
    tile = Image.new("RGBA", canvas.size, parse_color(color) + (255,))
    tile.putalpha(layer)
    composite_tile(canvas, tile, (0, 0))


def draw_beam(canvas, points_norm, color, opacity, blur):
    w, h = canvas.size
    pts = [(x * w, y * h) for x, y in points_norm]
    m = poly_mask((w, h), pts).filter(ImageFilter.GaussianBlur(blur))
    m = m.point(lambda v: int(v * opacity))
    tile = Image.new("RGBA", (w, h), parse_color(color) + (255,))
    tile.putalpha(m)
    composite_tile(canvas, tile, (0, 0))


def draw_shadow(canvas, box, color, opacity, blur):
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = max(2, x1 - x0), max(2, y1 - y0)
    pad = int(blur * 3) + 4
    mask = ellipse_mask((w, h))
    big = Image.new("L", (w + 2 * pad, h + 2 * pad), 0)
    big.paste(mask, (pad, pad))
    big = big.filter(ImageFilter.GaussianBlur(blur))
    big = big.point(lambda v: int(v * opacity))
    tile = Image.new("RGBA", big.size, parse_color(color) + (255,))
    tile.putalpha(big)
    composite_tile(canvas, tile, (x0 - pad, y0 - pad))


def petal_mask(size):
    w, h = size
    m = Image.new("L", size, 0)
    pts = []
    n = 56
    for i in range(n + 1):
        t = i / n
        x = t * w
        prof = math.sin(math.pi * (t**0.78)) ** 0.45 * (0.58 + 0.52 * t)
        y = prof * h * 0.5
        pts.append((x, h * 0.5 - y))
    for i in range(n, -1, -1):
        t = i / n
        x = t * w
        prof = math.sin(math.pi * (t**0.78)) ** 0.45 * (0.58 + 0.52 * t)
        y = prof * h * 0.5
        pts.append((x, h * 0.5 + y * 0.94))
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


def leaf_mask(size):
    w, h = size
    m = Image.new("L", size, 0)
    pts = []
    n = 48
    for i in range(n + 1):
        t = i / n
        x = t * w
        prof = math.sin(math.pi * t) ** 0.8 * (0.78 + 0.28 * t)
        y = prof * h * 0.5
        pts.append((x, h * 0.5 - y))
    for i in range(n, -1, -1):
        t = i / n
        x = t * w
        prof = math.sin(math.pi * t) ** 0.8 * (0.78 + 0.28 * t)
        y = prof * h * 0.5
        pts.append((x, h * 0.5 + y))
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


def draw_petal(
    canvas,
    cx,
    cy,
    length,
    width,
    angle,
    dark,
    light,
    shadow_color=(20, 10, 10, 110),
    shadow_offset=(16, 24),
    shadow_blur=22,
):
    lw, lh = max(8, int(length)), max(8, int(width))
    mask = petal_mask((lw, lh))
    edge = mix(dark, light, 0.55)
    mid = mix(dark, light, 0.82)
    tile = gradient_rgb(
        (lw, lh),
        [(0.0, edge), (0.24, mid), (0.5, light), (0.76, mid), (1.0, edge)],
        vertical=True,
    ).convert("RGBA")
    tile.putalpha(mask)
    dark_rgb = parse_color(darken(dark, 0.12))
    light_rgb = parse_color(lighten(light, 0.35))
    base_shade = gradient_rgba(
        (lw, lh),
        [
            (0.0, dark_rgb + (105,)),
            (0.26, dark_rgb + (34,)),
            (0.55, light_rgb + (0,)),
            (0.86, light_rgb + (20,)),
            (1.0, light_rgb + (34,)),
        ],
        vertical=False,
    )
    base_shade.putalpha(ImageChops.multiply(base_shade.getchannel("A"), mask))
    tile = Image.alpha_composite(tile, base_shade)
    overlay = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    crease = bezier(
        (lw * 0.10, lh * 0.50),
        (lw * 0.38, lh * 0.40),
        (lw * 0.70, lh * 0.42),
        (lw * 0.94, lh * 0.50),
        40,
    )
    od.line(crease, fill=dark_rgb + (55,), width=max(2, int(lh * 0.014)), joint="curve")
    for k, off in enumerate((-0.22, 0.22)):
        side = bezier(
            (lw * 0.16, lh * (0.5 + 0.12 * off)),
            (lw * 0.42, lh * (0.5 + 0.55 * off)),
            (lw * 0.70, lh * (0.5 + 0.50 * off)),
            (lw * 0.88, lh * (0.5 + 0.28 * off)),
            36,
        )
        od.line(side, fill=dark_rgb + (32,), width=max(1, int(lh * 0.009)), joint="curve")
    overlay.putalpha(ImageChops.multiply(overlay.getchannel("A"), mask))
    tile = Image.alpha_composite(tile, overlay)
    highlight = radial_tile((int(lw * 0.7), int(lh * 0.7)), lighten(light, 0.65), opacity=0.26, power=1.8)
    ht = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    ht.alpha_composite(highlight, (int(lw * 0.2), int(lh * 0.14)))
    ht.putalpha(ImageChops.multiply(ht.getchannel("A"), mask))
    tile = Image.alpha_composite(tile, ht)
    tile = tile.rotate(angle, resample=Image.BICUBIC, expand=True)
    tw, th = tile.size
    if shadow_blur > 0:
        sh = Image.new("RGBA", (tw, th), parse_rgba(shadow_color)[:3] + (255,))
        sh.putalpha(tile.getchannel("A").point(lambda v: int(v * (parse_rgba(shadow_color)[3] / 255))))
        sh = sh.filter(ImageFilter.GaussianBlur(shadow_blur))
        composite_tile(canvas, sh, (int(cx - tw / 2 + shadow_offset[0]), int(cy - th / 2 + shadow_offset[1])))
    composite_tile(canvas, tile, (int(cx - tw / 2), int(cy - th / 2)))


def draw_wood_chip(
    canvas,
    cx,
    cy,
    w,
    h,
    angle,
    palette,
    seed=1,
    shadow=True,
):
    rng = random.Random(seed)
    tw_, th_ = int(w), int(h)
    base = [
        (0.06, 0.45),
        (0.18, 0.16),
        (0.52, 0.05),
        (0.90, 0.26),
        (0.98, 0.62),
        (0.76, 0.94),
        (0.34, 0.86),
        (0.10, 0.70),
    ]
    pts = [
        (
            (x + rng.uniform(-0.035, 0.035)) * tw_,
            (y + rng.uniform(-0.035, 0.035)) * th_,
        )
        for x, y in base
    ]
    mask = poly_mask((tw_, th_), pts)
    tile = gradient_rgb(
        (tw_, th_),
        [(0.0, palette["top"]), (0.45, palette["mid"]), (1.0, palette["bottom"])],
        vertical=True,
    ).convert("RGBA")
    tile.putalpha(mask)
    overlay = Image.new("RGBA", (tw_, th_), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for i in range(4):
        y = th_ * (0.26 + i * 0.15) + rng.uniform(-6, 6)
        line = [
            (tw_ * 0.12, y + rng.uniform(-4, 4)),
            (tw_ * 0.42, y - th_ * 0.05 + rng.uniform(-4, 4)),
            (tw_ * 0.76, y + th_ * 0.04 + rng.uniform(-4, 4)),
            (tw_ * 0.92, y + rng.uniform(-4, 4)),
        ]
        col = parse_color(palette["grain"]) + (62,)
        od.line(line, fill=col, width=max(2, int(th_ * 0.014)), joint="curve")
    edge = pts + [pts[0]]
    od.line(edge, fill=parse_color(palette["edge"]) + (95,), width=max(2, int(th_ * 0.014)), joint="curve")
    overlay.putalpha(ImageChops.multiply(overlay.getchannel("A"), mask))
    tile = Image.alpha_composite(tile, overlay)
    tile = tile.rotate(angle, resample=Image.BICUBIC, expand=True)
    tw, th = tile.size
    if shadow:
        sh = Image.new("RGBA", (tw, th), (10, 6, 4, 255))
        sh.putalpha(tile.getchannel("A").point(lambda v: int(v * 0.55)))
        sh = sh.filter(ImageFilter.GaussianBlur(18))
        composite_tile(canvas, sh, (int(cx - tw / 2 + 14), int(cy - th / 2 + 22)))
    composite_tile(canvas, tile, (int(cx - tw / 2), int(cy - th / 2)))


def draw_saffron_thread(canvas, p0, p1, p2, width, color, shadow=True):
    pts = bezier(p0, p1, p2, 70)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    pad = int(width * 3 + 30)
    x0, y0 = int(min(xs)) - pad, int(min(ys)) - pad
    x1, y1 = int(max(xs)) + pad, int(max(ys)) + pad
    tw, th = x1 - x0, y1 - y0
    local = [(x - x0, y - y0) for x, y in pts]
    mask = Image.new("L", (tw, th), 0)
    d = ImageDraw.Draw(mask)
    d.line(local, fill=255, width=max(4, int(width)), joint="curve")
    for x, y in (local[0], local[-1]):
        r = width * 0.45
        d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    if shadow:
        sh = Image.new("RGBA", (tw, th), (10, 5, 2, 255))
        sh.putalpha(mask.point(lambda v: int(v * 0.45)))
        sh = sh.filter(ImageFilter.GaussianBlur(7))
        composite_tile(canvas, sh, (x0 + 8, y0 + 12))
    tile = gradient_rgb(
        (tw, th),
        [(0.0, lighten(color, 0.22)), (0.5, color), (1.0, darken(color, 0.22))],
        vertical=True,
    ).convert("RGBA")
    tile.putalpha(mask)
    composite_tile(canvas, tile, (x0, y0))


def draw_leaf(canvas, cx, cy, length, width, angle, dark, light, shadow=True):
    lw, lh = int(length), int(width)
    mask = leaf_mask((lw, lh))
    tile = gradient_rgb(
        (lw, lh),
        [(0.0, dark), (0.38, mix(dark, light, 0.5)), (0.5, light), (0.62, mix(dark, light, 0.5)), (1.0, dark)],
        vertical=True,
    ).convert("RGBA")
    tile.putalpha(mask)
    overlay = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    vein = [(lw * 0.03, lh * 0.5), (lw * 0.5, lh * 0.48), (lw * 0.97, lh * 0.5)]
    od.line(vein, fill=parse_color(lighten(light, 0.35)) + (150,), width=max(2, int(lh * 0.02)), joint="curve")
    for i in range(1, 5):
        t = i / 5
        x = lw * t
        od.line(
            [(x, lh * 0.49), (x + lw * 0.08, lh * 0.20)],
            fill=parse_color(lighten(light, 0.25)) + (70,),
            width=max(2, int(lh * 0.01)),
        )
        od.line(
            [(x, lh * 0.51), (x + lw * 0.08, lh * 0.80)],
            fill=parse_color(lighten(light, 0.25)) + (70,),
            width=max(2, int(lh * 0.01)),
        )
    overlay.putalpha(ImageChops.multiply(overlay.getchannel("A"), mask))
    tile = Image.alpha_composite(tile, overlay)
    tile = tile.rotate(angle, resample=Image.BICUBIC, expand=True)
    tw, th = tile.size
    if shadow:
        sh = Image.new("RGBA", (tw, th), (15, 20, 8, 255))
        sh.putalpha(tile.getchannel("A").point(lambda v: int(v * 0.45)))
        sh = sh.filter(ImageFilter.GaussianBlur(16))
        composite_tile(canvas, sh, (int(cx - tw / 2 + 16), int(cy - th / 2 + 22)))
    composite_tile(canvas, tile, (int(cx - tw / 2), int(cy - th / 2)))


def draw_citrus_slice(canvas, cx, cy, radius, angle, palette):
    r = int(radius)
    size = r * 2 + 40
    c = size // 2
    tile = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mask = ellipse_mask((2 * r, 2 * r))
    rind = gradient_rgb(
        (2 * r, 2 * r),
        [(0.0, palette["rind_light"]), (0.5, palette["rind"]), (1.0, palette["rind_dark"])],
        vertical=True,
    ).convert("RGBA")
    rind.putalpha(mask)
    tile.alpha_composite(rind, (c - r, c - r))
    pith_r = int(r * 0.89)
    pith = Image.new("RGBA", (2 * pith_r, 2 * pith_r), parse_color(palette["pith"]) + (255,))
    pith.putalpha(ellipse_mask((2 * pith_r, 2 * pith_r)))
    tile.alpha_composite(pith, (c - pith_r, c - pith_r))
    flesh_r = int(r * 0.83)
    flesh = gradient_rgb(
        (2 * flesh_r, 2 * flesh_r),
        [(0.0, palette["flesh_light"]), (0.55, palette["flesh"]), (1.0, palette["flesh_dark"])],
        vertical=True,
    ).convert("RGBA")
    flesh.putalpha(ellipse_mask((2 * flesh_r, 2 * flesh_r)))
    tile.alpha_composite(flesh, (c - flesh_r, c - flesh_r))
    overlay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    segments = 10
    pith_col = parse_color(palette["pith"]) + (235,)
    for i in range(segments):
        a = (i / segments) * math.pi * 2 + 0.12
        x = c + math.cos(a) * flesh_r * 0.97
        y = c + math.sin(a) * flesh_r * 0.97
        od.line([(c, c), (x, y)], fill=pith_col, width=max(4, int(r * 0.035)))
        a2 = a + math.pi / segments
        x2 = c + math.cos(a2) * flesh_r * 0.92
        y2 = c + math.sin(a2) * flesh_r * 0.92
        od.line(
            [(c + math.cos(a2) * flesh_r * 0.25, c + math.sin(a2) * flesh_r * 0.25), (x2, y2)],
            fill=parse_color(palette["flesh_light"]) + (90,),
            width=max(2, int(r * 0.015)),
        )
    od.ellipse((c - r * 0.09, c - r * 0.09, c + r * 0.09, c + r * 0.09), fill=pith_col)
    rim = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rim)
    rd.arc((c - r + 6, c - r + 6, c + r - 6, c + r - 6), 185, 300, fill=(255, 255, 255, 125), width=max(4, int(r * 0.035)))
    rd.arc((c - r + 4, c - r + 4, c + r - 4, c + r - 4), 20, 130, fill=(80, 35, 0, 95), width=max(4, int(r * 0.03)))
    tile = Image.alpha_composite(tile, overlay)
    tile = Image.alpha_composite(tile, rim)
    tile.putalpha(ImageChops.multiply(tile.getchannel("A"), ellipse_mask((size, size)).point(lambda v: 255)))
    tile = tile.rotate(angle, resample=Image.BICUBIC, expand=True)
    tw, th = tile.size
    sh = Image.new("RGBA", (tw, th), (45, 22, 4, 255))
    sh.putalpha(tile.getchannel("A").point(lambda v: int(v * 0.5)))
    sh = sh.filter(ImageFilter.GaussianBlur(max(10, int(r * 0.11))))
    composite_tile(canvas, sh, (int(cx - tw / 2 + r * 0.08), int(cy - th / 2 + r * 0.16)))
    composite_tile(canvas, tile, (int(cx - tw / 2), int(cy - th / 2)))


def draw_pearl(canvas, cx, cy, radius, palette, shadow=True):
    r = int(radius)
    size = 2 * r + 8
    pad = 8
    tile = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    grad = gradient_rgb(
        (2 * r, 2 * r),
        [(0.0, palette["light"]), (0.45, palette["base"]), (1.0, palette["shadow"])],
        vertical=True,
    ).convert("RGBA")
    grad.putalpha(ellipse_mask((2 * r, 2 * r)))
    tile.alpha_composite(grad, (4, 4))
    speck = radial_tile((int(2 * r * 0.62), int(2 * r * 0.62)), lighten(palette["light"], 0.65), opacity=0.58, power=1.5)
    tile.alpha_composite(speck, (int(4 + r * 0.28), int(4 + r * 0.20)))
    dot_r = max(2, int(r * 0.13))
    dot = Image.new("RGBA", (2 * dot_r, 2 * dot_r), (255, 255, 255, 240))
    dot.putalpha(ellipse_mask((2 * dot_r, 2 * dot_r)))
    tile.alpha_composite(dot, (int(4 + r * 0.38), int(4 + r * 0.30)))
    arc = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ad = ImageDraw.Draw(arc)
    ad.arc((4 + r * 0.25, 4 + r * 0.25, 4 + r * 1.75, 4 + r * 1.75), 30, 105, fill=parse_color(palette["rim"]) + (120,), width=max(2, int(r * 0.075)))
    tile = Image.alpha_composite(tile, arc)
    if shadow:
        sh = Image.new("RGBA", (size, size), parse_color(palette["shadow"]) + (255,))
        sh.putalpha(tile.getchannel("A").point(lambda v: int(v * 0.5)))
        sh = sh.filter(ImageFilter.GaussianBlur(max(6, int(r * 0.16))))
        composite_tile(canvas, sh, (int(cx - size / 2 + r * 0.14), int(cy - size / 2 + r * 0.22)))
    composite_tile(canvas, tile, (int(cx - size / 2), int(cy - size / 2)))


def draw_ripples(canvas, cx, cy, rings, light_color, dark_color, max_rx, flat=0.26):
    for i, ring in enumerate(rings):
        rx = int(max_rx * ring)
        ry = max(8, int(rx * flat))
        pad = 24
        tw, th = 2 * rx + 2 * pad, 2 * ry + 2 * pad
        m = Image.new("L", (tw, th), 0)
        d = ImageDraw.Draw(m)
        lw = max(4, int(6 + rx * 0.008))
        d.ellipse((pad, pad, tw - pad - 1, th - pad - 1), outline=255, width=lw)
        blur = 3 + i * 2.2
        light_m = m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * (0.55 - i * 0.05)))
        dark_m = m.filter(ImageFilter.GaussianBlur(blur + 2)).point(lambda v: int(v * (0.38 - i * 0.03)))
        lt = Image.new("RGBA", (tw, th), parse_color(light_color) + (255,))
        lt.putalpha(light_m)
        composite_tile(canvas, lt, (cx - tw // 2, cy - th // 2))
        dk = Image.new("RGBA", (tw, th), parse_color(dark_color) + (255,))
        dk.putalpha(dark_m)
        composite_tile(canvas, dk, (cx - tw // 2, cy - th // 2 + max(4, int(lw * 1.2))))


def tracked_width(text, fnt, tracking):
    return sum(fnt.getlength(ch) for ch in text) + tracking * max(0, len(text) - 1)


def draw_tracked(draw, cx, cy, text, fnt, fill, tracking):
    total = tracked_width(text, fnt, tracking)
    x = cx - total / 2
    for ch in text:
        draw.text((x, cy), ch, font=fnt, fill=fill, anchor="lm")
        x += fnt.getlength(ch) + tracking


def fit_tracked(text, max_w, start_size, tracking_ratio, font_name=SANS, min_size=16):
    size = int(start_size)
    while size > min_size:
        fnt = font(font_name, size)
        tr = int(round(size * tracking_ratio))
        if tracked_width(text, fnt, tr) <= max_w:
            return fnt, tr
        size -= 1
    return font(font_name, min_size), int(round(min_size * tracking_ratio))


def fit_title(lines, max_w, base_size, min_size):
    size = int(base_size)
    while size > min_size:
        fnt = font(SERIF_TITLE, size)
        if max(fnt.getlength(line) for line in lines) <= max_w:
            return fnt
        size -= 4
    return font(SERIF_TITLE, int(min_size))


def draw_ornament(draw, cx, cy, half, color, line_w):
    pts = [
        (cx, cy - half),
        (cx + half * 0.62, cy),
        (cx, cy + half),
        (cx - half * 0.62, cy),
        (cx, cy - half),
    ]
    draw.line(pts, fill=color, width=line_w, joint="curve")
    wing = half * 4.4
    gap = half * 1.35
    draw.line([(cx - gap - wing, cy), (cx - gap, cy)], fill=color, width=line_w)
    draw.line([(cx + gap, cy), (cx + gap + wing, cy)], fill=color, width=line_w)
    r = max(2, int(half * 0.15))
    for px in (cx - gap - wing, cx + gap + wing):
        draw.ellipse((px - r, cy - r, px + r, cy + r), fill=color)


def render_label(p, lw, lh):
    paper_cfg = p["paper"]
    ink = parse_color(p["ink"])
    accent = parse_color(p["accent"])
    paper_mask = rounded_mask((lw, lh), max(6, int(lw * 0.012)))
    tile = gradient_rgb((lw, lh), paper_cfg, vertical=True).convert("RGBA")
    tile.putalpha(paper_mask)
    shade = gradient_rgba(
        (lw, lh),
        [
            (0.0, (0, 0, 0, 34)),
            (0.10, (255, 255, 255, 26)),
            (0.42, (255, 255, 255, 0)),
            (0.80, (0, 0, 0, 0)),
            (1.0, (0, 0, 0, 56)),
        ],
        vertical=False,
    )
    shade.putalpha(ImageChops.multiply(shade.getchannel("A"), paper_mask))
    tile = Image.alpha_composite(tile, shade)
    inset = int(round(lw * 0.038))
    inner = inset + int(round(lw * 0.016))
    line_outer = max(2, int(round(lw * 0.004)))
    line_inner = max(1, int(round(lw * 0.0018)))
    d = ImageDraw.Draw(tile)
    d.rounded_rectangle(
        (inset, inset, lw - 1 - inset, lh - 1 - inset),
        radius=max(4, int(lw * 0.008)),
        outline=accent,
        width=line_outer,
    )
    soft_accent = mix(accent, mix(paper_cfg[-1][1], "#ffffff", 0.25), 0.55)
    d.rounded_rectangle(
        (inner, inner, lw - 1 - inner, lh - 1 - inner),
        radius=max(3, int(lw * 0.006)),
        outline=soft_accent,
        width=line_inner,
    )
    pad = inset + int(round(lw * 0.030))
    content_w = lw - 2 * pad
    cx = lw // 2
    orn_h = int(round(lw * 0.030))
    brand_size = int(round(lw * 0.054))
    type_size = int(round(lw * 0.050))
    notes_size = int(round(lw * 0.030))
    vol_size = int(round(lw * 0.046))
    rule_h = max(2, int(round(lw * 0.0024)))
    title_lines = p["title_lines"]
    title_base = int(round(lw * 0.215))
    title_min = int(round(lw * 0.085))
    gaps_base = [
        int(round(lw * 0.028)),
        int(round(lw * 0.032)),
        int(round(lw * 0.042)),
        int(round(lw * 0.034)),
        int(round(lw * 0.022)),
        int(round(lw * 0.030)),
        int(round(lw * 0.026)),
    ]
    avail = lh - 2 * pad
    title_font = fit_title(title_lines, content_w, title_base, title_min)
    gaps = list(gaps_base)
    while True:
        line_h = int(round(title_font.size * 1.04))
        title_h = line_h * len(title_lines)
        blocks = [
            orn_h,
            brand_size,
            rule_h,
            title_h,
            type_size,
            notes_size,
            rule_h,
            vol_size,
        ]
        total = sum(blocks) + sum(gaps)
        if total <= avail or title_font.size <= title_min + 2:
            break
        title_font = font(SERIF_TITLE, title_font.size - 3)
    if total > avail:
        gap_total = sum(gaps)
        blocks_total = sum(blocks)
        factor = max(0.25, (avail - blocks_total) / max(1, gap_total))
        gaps = [int(g * factor) for g in gaps]
        total = sum(blocks) + sum(gaps)
    y = (lh - total) // 2
    orn_cy = y + orn_h // 2
    draw_ornament(d, cx, orn_cy, int(lw * 0.012), accent, max(2, int(lw * 0.0028)))
    y += orn_h + gaps[0]
    brand_font, brand_tr = fit_tracked("AURA ROYALE", content_w, brand_size, 0.32, SANS_BOLD)
    draw_tracked(d, cx, y + brand_size // 2, "AURA ROYALE", brand_font, ink, brand_tr)
    y += brand_size + gaps[1]
    line_w = int(content_w * 0.20)
    d.line([(cx - line_w, y + rule_h // 2), (cx + line_w, y + rule_h // 2)], fill=soft_accent, width=rule_h)
    y += rule_h + gaps[2]
    line_h = int(round(title_font.size * 1.04))
    for i, line in enumerate(title_lines):
        d.text((cx, y + line_h * i + line_h // 2), line, font=title_font, fill=ink, anchor="mm")
    y += line_h * len(title_lines) + gaps[3]
    type_font, type_tr = fit_tracked(p["type_label"], content_w, type_size, 0.34, SANS)
    draw_tracked(d, cx, y + type_size // 2, p["type_label"], type_font, accent, type_tr)
    y += type_size + gaps[4]
    notes_font, notes_tr = fit_tracked(p["notes"], content_w, notes_size, 0.17, SANS)
    notes_color = mix(ink, accent, 0.35)
    draw_tracked(d, cx, y + notes_size // 2, p["notes"], notes_font, notes_color, notes_tr)
    y += notes_size + gaps[5]
    line_w2 = int(content_w * 0.10)
    d.line([(cx - line_w2, y + rule_h // 2), (cx + line_w2, y + rule_h // 2)], fill=soft_accent, width=rule_h)
    y += rule_h + gaps[6]
    vol_font = font(SERIF_ITALIC, vol_size)
    d.text((cx, y + vol_size // 2), p.get("volume", "100 ml"), font=vol_font, fill=ink, anchor="mm")
    sheen = gradient_rgba(
        (lw, lh),
        [
            (0.0, (255, 255, 255, 0)),
            (0.18, (255, 255, 255, 34)),
            (0.36, (255, 255, 255, 0)),
            (1.0, (255, 255, 255, 0)),
        ],
        vertical=True,
    )
    sheen.putalpha(ImageChops.multiply(sheen.getchannel("A"), paper_mask))
    tile = Image.alpha_composite(tile, sheen)
    edge = Image.new("L", (lw, lh), 0)
    ImageDraw.Draw(edge).rounded_rectangle(
        (1, 1, lw - 2, lh - 2), radius=max(6, int(lw * 0.012)), outline=255, width=max(2, int(lw * 0.003))
    )
    edge_tile = Image.new("RGBA", (lw, lh), (255, 255, 255, 60))
    edge_tile.putalpha(ImageChops.multiply(edge_tile.getchannel("A"), edge))
    tile = Image.alpha_composite(tile, edge_tile)
    return tile


def render_cap(cw, ch, style):
    tile = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    mask = rounded_mask(
        (cw, ch),
        (int(cw * 0.085), int(cw * 0.085), int(cw * 0.04), int(cw * 0.04)),
    )
    stops = BLACK_CAP_STOPS if style == "black" else GOLD_STOPS
    paint(tile, (0, 0, cw, ch), mask, stops=stops, vertical=False)
    paint(
        tile,
        (0, 0, cw, ch),
        mask,
        rgba_stops=[
            (0.0, (255, 255, 255, 58)),
            (0.14, (255, 255, 255, 0)),
            (0.55, (0, 0, 0, 0)),
            (0.88, (0, 0, 0, 38)),
            (1.0, (0, 0, 0, 86)),
        ],
        vertical=True,
    )
    top_h = int(cw * 0.16)
    top_w = int(cw * 0.92)
    tx = (cw - top_w) // 2
    ty = max(2, int(cw * 0.018))
    tm = clip_to(
        full_mask((cw, ch), (tx, ty, tx + top_w, ty + top_h), shape="ellipse"), mask
    )
    if style == "black":
        top_stops = [(0, "#4d4d4d"), (0.42, "#242424"), (1, "#111111")]
    else:
        top_stops = [(0, "#fff3c4"), (0.45, "#e8c774"), (1, "#ad7e32")]
    paint(tile, (0, 0, cw, ch), tm, stops=top_stops, vertical=True, opacity=0.85, blur=1)
    rim = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(rim).arc(
        (tx, ty, tx + top_w, ty + top_h),
        18,
        162,
        fill=255,
        width=max(2, int(cw * 0.004)),
    )
    rim = clip_to(rim.filter(ImageFilter.GaussianBlur(1)), mask)
    paint(
        tile,
        (0, 0, cw, ch),
        rim,
        color=(255, 255, 255, 48) if style == "black" else (255, 247, 210, 95),
    )
    if style == "gold":
        ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        step = max(22, cw // 17)
        for x in range(step // 2, cw, step):
            od.line(
                [(x, int(ch * 0.03)), (x, int(ch * 0.90))],
                fill=(58, 38, 10, 60),
                width=max(4, cw // 150),
            )
            od.line(
                [(x + step * 0.34, int(ch * 0.03)), (x + step * 0.34, int(ch * 0.90))],
                fill=(255, 242, 196, 42),
                width=max(3, cw // 190),
            )
        ov = ov.filter(ImageFilter.GaussianBlur(1.4))
        ov.putalpha(ImageChops.multiply(ov.getchannel("A"), mask))
        tile = Image.alpha_composite(tile, ov)
    hw = int(cw * 0.085)
    hx = int(cw * 0.245)
    hy = int(ch * 0.10)
    hh = int(ch * 0.72)
    hm = clip_to(
        full_mask((cw, ch), (hx, hy, hx + hw, hy + hh), radius=hw // 2), mask
    )
    paint(
        tile,
        (0, 0, cw, ch),
        hm,
        color=(255, 255, 255, 95 if style == "black" else 130),
        blur=max(4, int(cw * 0.02)),
    )
    sw = max(6, int(cw * 0.018))
    sx = int(cw * 0.345)
    sm = clip_to(
        full_mask((cw, ch), (sx, hy + int(hh * 0.08), sx + sw, hy + int(hh * 0.86)), radius=sw // 2),
        mask,
    )
    paint(
        tile,
        (0, 0, cw, ch),
        sm,
        color=(255, 255, 255, 165 if style == "black" else 195),
        blur=2,
    )
    rw = int(cw * 0.03)
    rx = int(cw * 0.865)
    rm = clip_to(
        full_mask((cw, ch), (rx, hy, rx + rw, hy + hh), radius=rw // 2), mask
    )
    paint(
        tile,
        (0, 0, cw, ch),
        rm,
        color=(255, 255, 255, 80 if style == "black" else 115),
        blur=max(3, int(cw * 0.012)),
    )
    bev_h = int(ch * 0.055)
    bm = clip_to(
        full_mask((cw, ch), (0, ch - bev_h, cw, ch), radius=0), mask
    )
    paint(
        tile,
        (0, 0, cw, ch),
        bm,
        rgba_stops=[
            (0.0, (255, 255, 255, 0)),
            (0.90, (255, 255, 255, 0)),
            (0.95, (255, 255, 255, 38)),
            (1.0, (0, 0, 0, 88)),
        ],
        vertical=True,
    )
    return tile


def render_ring(width, height):
    tile = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    mask = rounded_mask(
        (width, height),
        (int(height * 0.35), int(height * 0.35), int(height * 0.35), int(height * 0.35)),
    )
    paint(tile, (0, 0, width, height), mask, stops=GOLD_STOPS, vertical=False)
    paint(
        tile,
        (0, 0, width, height),
        mask,
        rgba_stops=[
            (0.0, (255, 255, 255, 85)),
            (0.35, (255, 255, 255, 0)),
            (0.7, (0, 0, 0, 10)),
            (1.0, (0, 0, 0, 95)),
        ],
        vertical=True,
    )
    hx = int(width * 0.29)
    hw = int(width * 0.09)
    hm = clip_to(
        full_mask((width, height), (hx, 0, hx + hw, height), radius=hw // 2), mask
    )
    paint(tile, (0, 0, width, height), hm, color=(255, 255, 255, 150), blur=2)
    return tile


def render_collar(width, height, beaded=False):
    tile = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    mask = rounded_mask(
        (width, height),
        (int(height * 0.18), int(height * 0.18), int(height * 0.05), int(height * 0.05)),
    )
    paint(tile, (0, 0, width, height), mask, stops=GOLD_DARK_STOPS, vertical=False)
    paint(
        tile,
        (0, 0, width, height),
        mask,
        rgba_stops=[
            (0.0, (255, 248, 214, 92)),
            (0.12, (255, 255, 255, 0)),
            (0.55, (0, 0, 0, 0)),
            (0.85, (0, 0, 0, 42)),
            (1.0, (0, 0, 0, 105)),
        ],
        vertical=True,
    )
    ov = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for frac, col, wd in [
        (0.14, (255, 244, 200, 120), 0.035),
        (0.30, (52, 33, 8, 110), 0.035),
        (0.36, (255, 240, 190, 70), 0.018),
        (0.62, (52, 33, 8, 115), 0.042),
        (0.68, (255, 240, 190, 70), 0.018),
        (0.86, (52, 33, 8, 105), 0.032),
    ]:
        y = int(height * frac)
        h = max(2, int(height * wd))
        od.rounded_rectangle((0, y, width, y + h), radius=h // 2, fill=col)
    if beaded:
        r = max(4, int(height * 0.075))
        step = max(16, int(width / 26))
        for i, x in enumerate(range(step // 2, width, step)):
            cy = int(height * 0.49) + int(math.sin(i * 1.9) * 1.5)
            od.ellipse((x - r, cy - r, x + r, cy + r), fill=(255, 238, 184, 115))
            od.ellipse((x - r * 0.45, cy - r * 0.5, x + r * 0.15, cy), fill=(255, 252, 232, 150))
    ov = ov.filter(ImageFilter.GaussianBlur(max(1, height * 0.008)))
    ov.putalpha(ImageChops.multiply(ov.getchannel("A"), mask))
    tile = Image.alpha_composite(tile, ov)
    hw = max(8, int(width * 0.07))
    hx = int(width * 0.255)
    hm = clip_to(
        full_mask((width, height), (hx, int(height * 0.04), hx + hw, int(height * 0.96)), radius=hw // 2),
        mask,
    )
    paint(tile, (0, 0, width, height), hm, color=(255, 255, 255, 135), blur=max(3, int(width * 0.012)))
    sw = max(4, int(width * 0.012))
    sx = int(width * 0.35)
    sm = clip_to(
        full_mask((width, height), (sx, int(height * 0.06), sx + sw, int(height * 0.94)), radius=sw // 2),
        mask,
    )
    paint(tile, (0, 0, width, height), sm, color=(255, 255, 255, 175), blur=1)
    return tile


def render_neck(width, height, top_color, bottom_color, tint):
    tile = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    mask = rounded_mask((width, height), (int(width * 0.05),) * 4)
    paint(
        tile,
        (0, 0, width, height),
        mask,
        rgba_stops=[
            (0.0, parse_rgba(top_color)[:3] + (225,)),
            (0.5, parse_rgba(top_color)[:3] + (245,)),
            (1.0, parse_rgba(bottom_color)[:3] + (248,)),
        ],
        vertical=True,
    )
    paint(
        tile,
        (0, 0, width, height),
        mask,
        rgba_stops=[
            (0.0, (0, 0, 0, 135)),
            (0.10, (0, 0, 0, 40)),
            (0.35, (255, 255, 255, 25)),
            (0.65, (0, 0, 0, 0)),
            (0.92, (0, 0, 0, 80)),
            (1.0, (0, 0, 0, 155)),
        ],
        vertical=False,
    )
    hw = max(8, int(width * 0.07))
    hx = int(width * 0.28)
    hm = clip_to(
        full_mask((width, height), (hx, int(height * 0.10), hx + hw, int(height * 0.92)), radius=hw // 2),
        mask,
    )
    paint(tile, (0, 0, width, height), hm, color=parse_rgba(lighten(tint, 0.45))[:3] + (120,), blur=max(3, int(width * 0.015)))
    return tile


def render_body(p):
    s = p["bottle"]
    kind = s["kind"]
    bw, bh = s["body_w"], s["body_h"]
    body = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    pts = None
    if kind == "attar_hex":
        pts = hex_points(bw, bh, s["chamfer"])
        body_mask = poly_mask((bw, bh), pts)
    else:
        body_mask = rounded_mask((bw, bh), s["radii"])
    paint(body, (0, 0, bw, bh), body_mask, rgba_stops=s["glass_stops"], vertical=True)

    wall = s["wall"]
    top_inset = s["top_inset"]
    base_h = s["base_h"]
    lx, ly = wall, top_inset
    lw_, lh_ = bw - 2 * wall, bh - top_inset - base_h + int(s.get("base_overlap", 34))
    if kind == "attar_hex":
        lpts = [
            (
                (x - bw / 2) * (lw_ / bw) + bw / 2,
                (y - bh / 2) * (lh_ / bh) + (ly + lh_ / 2),
            )
            for x, y in pts
        ]
        liquid = poly_mask((bw, bh), lpts)
    else:
        lr = s["radii"]
        if isinstance(lr, (int, float)):
            lradii = max(24, int(lr - wall * 0.55))
        else:
            lradii = tuple(max(24, int(r - wall * 0.55)) for r in lr)
        lm = rounded_mask((lw_, lh_), lradii)
        liquid = Image.new("L", (bw, bh), 0)
        liquid.paste(lm, (lx, ly))
        liquid = clip_to(liquid, body_mask)
    paint(body, (0, 0, bw, bh), liquid, rgba_stops=s["liquid_stops"], vertical=True)
    paint(
        body,
        (0, 0, bw, bh),
        liquid,
        rgba_stops=[
            (0.0, (255, 255, 255, 26)),
            (0.16, (255, 255, 255, 0)),
            (0.78, (0, 0, 0, 0)),
            (1.0, (0, 0, 0, 34)),
        ],
        vertical=True,
    )
    men_color = s.get("meniscus_color")
    if men_color:
        men = full_mask(
            (bw, bh),
            (
                lx + int(lw_ * 0.07),
                ly + int(lh_ * 0.004),
                lx + lw_ - int(lw_ * 0.07),
                ly + int(lh_ * 0.014) + 12,
            ),
            radius=16,
        )
        men = clip_to(men.filter(ImageFilter.GaussianBlur(3)), liquid)
        paint(body, (0, 0, bw, bh), men, color=parse_rgba(men_color)[:3] + (145,))
    shade = gradient_rgba(
        (bw, bh),
        [
            (0.0, (0, 0, 0, 170)),
            (0.06, (0, 0, 0, 98)),
            (0.16, (0, 0, 0, 12)),
            (0.30, (255, 255, 255, 24)),
            (0.48, (255, 255, 255, 0)),
            (0.76, (0, 0, 0, 0)),
            (0.92, (0, 0, 0, 70)),
            (1.0, (0, 0, 0, 182)),
        ],
        vertical=False,
    )
    shade.putalpha(ImageChops.multiply(shade.getchannel("A"), body_mask))
    body = Image.alpha_composite(body, shade)

    by_base = bh - base_h
    base_mask = body_mask.crop((0, by_base, bw, bh))
    paint(body, (0, by_base, bw, bh), base_mask, rgba_stops=s["base_stops"], vertical=True)
    base_region = full_mask((bw, bh), (0, by_base, bw, bh), radius=0)
    clip_base = clip_to(base_region, body_mask)
    seam = full_mask(
        (bw, bh),
        (int(bw * 0.07), by_base - 6, int(bw * 0.93), by_base + 10),
        radius=6,
    )
    paint(
        body,
        (0, 0, bw, bh),
        clip_to(seam.filter(ImageFilter.GaussianBlur(4)), clip_base),
        color=(0, 0, 0, 72),
    )
    top_band = full_mask(
        (bw, bh),
        (int(bw * 0.05), by_base + int(base_h * 0.05), int(bw * 0.95), by_base + int(base_h * 0.12) + 12),
        radius=20,
    )
    paint(
        body,
        (0, 0, bw, bh),
        clip_to(top_band.filter(ImageFilter.GaussianBlur(5)), clip_base),
        color=parse_rgba(lighten(s["tint"], 0.55))[:3] + (120,),
    )
    bottom_glow = full_mask(
        (bw, bh),
        (int(bw * 0.10), bh - int(base_h * 0.34), int(bw * 0.90), bh - int(base_h * 0.05)),
        shape="ellipse",
    )
    paint(
        body,
        (0, 0, bw, bh),
        clip_to(bottom_glow.filter(ImageFilter.GaussianBlur(max(6, int(base_h * 0.035)))), clip_base),
        color=parse_rgba(lighten(s["tint"], 0.6))[:3] + (92,),
    )
    crisp_top = full_mask(
        (bw, bh),
        (int(bw * 0.03), by_base + int(base_h * 0.075), int(bw * 0.97), by_base + int(base_h * 0.075) + 10),
        radius=5,
    )
    paint(
        body,
        (0, 0, bw, bh),
        clip_to(crisp_top.filter(ImageFilter.GaussianBlur(2)), clip_base),
        color=(255, 255, 255, 115),
    )
    for x0f, wf, hf, alpha in [(0.10, 0.042, 0.68, 82), (0.855, 0.030, 0.55, 58)]:
        m = full_mask(
            (bw, bh),
            (
                int(bw * x0f),
                by_base + int(base_h * 0.12),
                int(bw * (x0f + wf)),
                by_base + int(base_h * (0.12 + hf)),
            ),
            radius=int(bw * wf * 0.5),
        )
        m = clip_to(m.filter(ImageFilter.GaussianBlur(max(4, int(bw * 0.006)))), clip_base)
        paint(body, (0, 0, bw, bh), m, color=(255, 255, 255, alpha))

    arc = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(arc).arc(
        (int(bw * 0.05), int(bh * 0.008), int(bw * 0.60), int(bh * 0.26)),
        182,
        279,
        fill=255,
        width=max(10, int(bw * 0.013)),
    )
    arc = clip_to(arc.filter(ImageFilter.GaussianBlur(max(6, int(bw * 0.006)))), body_mask)
    paint(body, (0, 0, bw, bh), arc, color=(255, 255, 255, 112))

    hw = int(bw * 0.088)
    hx = int(bw * 0.085)
    hy = int(bh * 0.18)
    hh = int(bh * 0.52)
    soft = full_mask((bw, bh), (hx, hy, hx + hw, hy + hh), radius=hw // 2)
    paint(
        body,
        (0, 0, bw, bh),
        clip_to(soft.filter(ImageFilter.GaussianBlur(max(8, int(bw * 0.012)))), body_mask),
        color=(255, 255, 255, 86),
    )
    sw = max(8, int(bw * 0.010))
    sx = int(bw * 0.097)
    sy = int(bh * 0.22)
    sh_ = int(bh * 0.42)
    sharp = full_mask((bw, bh), (sx, sy, sx + sw, sy + sh_), radius=sw // 2)
    paint(
        body,
        (0, 0, bw, bh),
        clip_to(sharp.filter(ImageFilter.GaussianBlur(2)), body_mask),
        color=(255, 255, 255, 162),
    )
    sw2 = max(5, int(bw * 0.0048))
    s2x = int(bw * 0.142)
    s2y = int(bh * 0.26)
    sh2 = int(bh * 0.27)
    sharp2 = full_mask((bw, bh), (s2x, s2y, s2x + sw2, s2y + sh2), radius=sw2 // 2)
    paint(
        body,
        (0, 0, bw, bh),
        clip_to(sharp2.filter(ImageFilter.GaussianBlur(1)), body_mask),
        color=(255, 255, 255, 112),
    )
    rw = int(bw * 0.028)
    rx = int(bw * 0.887)
    ry = int(bh * 0.20)
    rh = int(bh * 0.56)
    rim = full_mask((bw, bh), (rx, ry, rx + rw, ry + rh), radius=rw // 2)
    paint(
        body,
        (0, 0, bw, bh),
        clip_to(rim.filter(ImageFilter.GaussianBlur(max(4, int(bw * 0.006)))), body_mask),
        color=parse_rgba(lighten(s["tint"], 0.55))[:3] + (98,),
    )
    rsw = max(5, int(bw * 0.0055))
    rsx = int(bw * 0.915)
    rsy = int(bh * 0.28)
    rsh = int(bh * 0.34)
    rim2 = full_mask((bw, bh), (rsx, rsy, rsx + rsw, rsy + rsh), radius=rsw // 2)
    paint(
        body,
        (0, 0, bw, bh),
        clip_to(rim2.filter(ImageFilter.GaussianBlur(1)), body_mask),
        color=(255, 255, 255, 118),
    )

    label_w = s["label_w"]
    label_h = s["label_h"]
    lx = (bw - label_w) // 2
    ly = int(bh * s["label_y_ratio"]) - label_h // 2
    max_bottom = bh - base_h - int(base_h * 0.10)
    if ly + label_h > max_bottom:
        ly = max_bottom - label_h
    ly = max(ly, top_inset + int(bh * 0.02))
    shadow = full_mask(
        (bw, bh),
        (lx + int(bw * 0.008), ly + int(bw * 0.014), lx + label_w + int(bw * 0.014), ly + label_h + int(bw * 0.022)),
        radius=max(8, int(label_w * 0.02)),
    )
    shadow = clip_to(shadow.filter(ImageFilter.GaussianBlur(max(10, int(bw * 0.011)))), body_mask)
    paint(body, (0, 0, bw, bh), shadow, color=(0, 0, 0, 108))
    label_tile = render_label(p, label_w, label_h)
    body.alpha_composite(label_tile, (lx, ly))

    if kind == "attar_hex":
        stroke = Image.new("L", (bw, bh), 0)
        sd = ImageDraw.Draw(stroke)
        sd.line(pts + [pts[0]], fill=255, width=max(4, int(bw * 0.004)), joint="curve")
        paint(body, (0, 0, bw, bh), clip_to(stroke, body_mask), color=(255, 255, 255, 58))
    return body


def render_bottle(p):
    s = p["bottle"]
    kind = s["kind"]
    pad = s.get("pad", 70)
    bw, bh = s["body_w"], s["body_h"]
    lw = max(bw, s["cap_w"], s.get("collar_w", 0)) + 2 * pad
    cap_y = pad
    cap_x = (lw - s["cap_w"]) // 2
    if kind == "car":
        neck_gap = s.get("neck_gap", 110)
        body_top = cap_y + s["cap_h"] + neck_gap
        neck_w = int(s["cap_w"] * 0.90)
        neck = render_neck(neck_w, neck_gap + 70, s["neck_top"], s["neck_bottom"], s["tint"])
        lh = body_top + bh + pad
        layer = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
        layer.alpha_composite(neck, ((lw - neck_w) // 2, cap_y + s["cap_h"] - 14))
        body = render_body(p)
        bx = (lw - bw) // 2
        layer.alpha_composite(body, (bx, body_top))
        cap = render_cap(s["cap_w"], s["cap_h"], s["cap"])
        layer.alpha_composite(cap, (cap_x, cap_y))
        if s.get("cap_ring"):
            rh = int(s["cap_w"] * 0.030)
            rw = int(s["cap_w"] + 18)
            ring = render_ring(rw, rh)
            layer.alpha_composite(ring, ((lw - rw) // 2, cap_y + s["cap_h"] - rh))
    else:
        vc = s.get("collar_visible", 110)
        body_top = cap_y + s["cap_h"] + vc
        collar_w = s.get("collar_w", int(s["cap_w"] * 1.06))
        collar_h = vc + int(vc * 0.9) + 60
        collar = render_collar(collar_w, collar_h, beaded=s.get("collar_beaded", False))
        lh = body_top + bh + pad
        layer = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
        layer.alpha_composite(collar, ((lw - collar_w) // 2, cap_y + s["cap_h"] - int(vc * 0.16)))
        body = render_body(p)
        bx = (lw - bw) // 2
        layer.alpha_composite(body, (bx, body_top))
        cap = render_cap(s["cap_w"], s["cap_h"], s["cap"])
        layer.alpha_composite(cap, (cap_x, cap_y))
    geom = {
        "body_w": bw,
        "body_h": bh,
        "body_top": body_top,
        "bx": (lw - bw) // 2,
        "cap_top": cap_y,
        "lw": lw,
        "lh": lh,
    }
    return layer, geom


def composite_bottle(canvas, layer, geom, cfg, baseline_y, center_x, angle):
    rotated = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    bbox = rotated.getbbox()
    if bbox is None:
        return rotated, 0, 0, (0, 0, 0, 0)
    bx0, by0, bx1, by1 = bbox
    px = int(center_x - (bx0 + bx1) / 2)
    py = int(baseline_y - by1)
    body_w = geom["body_w"]
    sh = cfg.get("shadow", {})
    dx = sh.get("dx", 1)
    color = sh.get("color", "#0a0604")
    opacity = sh.get("opacity", 0.55)
    draw_shadow(
        canvas,
        (
            cx := int(center_x - body_w * 0.68 + dx * 150),
            baseline_y - int(body_w * 0.06),
            int(center_x + body_w * 0.76 + dx * 150),
            baseline_y + int(body_w * 0.105),
        ),
        color,
        opacity,
        sh.get("blur", max(40, int(body_w * 0.045))),
    )
    bbox_w = bx1 - bx0
    bbox_h = by1 - by0
    refl_h = min(bbox_h, int(bbox_w * 0.6), 640)
    crop = rotated.crop(bbox)
    refl = crop.crop((0, 0, bbox_w, refl_h)).transpose(Image.FLIP_TOP_BOTTOM)
    fade = Image.new("L", (1, refl_h))
    fp = fade.load()
    for y in range(refl_h):
        t = y / max(1, refl_h - 1)
        fp[0, y] = int(255 * 0.24 * (1 - t) ** 1.6)
    fade = fade.resize((bbox_w, refl_h), Image.BICUBIC)
    refl.putalpha(ImageChops.multiply(refl.getchannel("A"), fade))
    refl = refl.filter(ImageFilter.GaussianBlur(6))
    composite_tile(canvas, refl, (px + bx0, baseline_y - 14))
    draw_shadow(
        canvas,
        (
            int(center_x - body_w * 0.46),
            baseline_y - int(body_w * 0.032),
            int(center_x + body_w * 0.46),
            baseline_y + int(body_w * 0.06),
        ),
        sh.get("contact_color", "#050302"),
        min(0.92, opacity + 0.28),
        max(14, int(body_w * 0.02)),
    )
    composite_tile(canvas, rotated, (px, py))
    return rotated, px, py, bbox


def finish_image(canvas, cfg, seed=7):
    w, h = canvas.size
    canvas = canvas.filter(ImageFilter.UnsharpMask(radius=2.4, percent=56, threshold=3))
    for glow in cfg.get("post_glows", []):
        paint_glow(
            canvas,
            int(w * glow["x"]),
            int(h * glow["y"]),
            int(w * glow["rx"]),
            int(h * glow["ry"]),
            glow["color"],
            glow.get("opacity", 0.2),
            glow.get("power", 2.0),
        )
    strength = cfg.get("vignette", 0.32)
    mw = mh = 192
    mask = Image.new("L", (mw, mh))
    mp = mask.load()
    for j in range(mh):
        ny = (j + 0.5) / mh * 2 - 1
        for i in range(mw):
            nx = (i + 0.5) / mw * 2 - 1
            d = min(1.0, math.sqrt(nx * nx * 0.92 + ny * ny * 0.92))
            v = 1.0 - strength * (d ** 1.8)
            mp[i, j] = int(max(0, min(255, v * 255)))
    vig = mask.resize((w, h), Image.BICUBIC).convert("RGB")
    canvas = ImageChops.multiply(canvas, vig)
    grain = cfg.get("grain", 0.14)
    if grain > 0:
        noise = Image.effect_noise((w // 2, h // 2), 22).resize((w, h), Image.BILINEAR).convert("RGB")
        noisy = ImageChops.overlay(canvas, noise)
        canvas = Image.blend(canvas, noisy, grain)
    return canvas
