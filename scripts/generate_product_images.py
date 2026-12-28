import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from product_image_kit import (
    BLACK_CAP_STOPS,
    GOLD_DARK_STOPS,
    GOLD_STOPS,
    build_backdrop,
    composite_bottle,
    darken,
    draw_arch_light,
    draw_beam,
    draw_caustics,
    draw_citrus_slice,
    draw_folds,
    draw_grass_shadow,
    draw_leaf,
    draw_leaf_shadow,
    draw_petal,
    draw_pearl,
    draw_ribbons,
    draw_ripples,
    draw_saffron_thread,
    draw_wood_chip,
    finish_image,
    hexc,
    lighten,
    mix,
    render_bottle,
)

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "frontend" / "public" / "images" / "products"
W, H = 3840, 4800
BASELINE_Y = 3970


def C(value, alpha=255):
    if isinstance(value, str):
        return hexc(value) + (alpha,)
    if len(value) == 3:
        return tuple(value) + (alpha,)
    return tuple(value)


OUD_PALETTE = {
    "top": "#8f5d34",
    "mid": "#4e2f1a",
    "bottom": "#221109",
    "grain": "#c08e5a",
    "edge": "#c69360",
}

DARK_OUD_PALETTE = {
    "top": "#52321e",
    "mid": "#2c180e",
    "bottom": "#100806",
    "grain": "#7d5638",
    "edge": "#916644",
}

AMBER_PALETTE = {
    "top": "#e2a852",
    "mid": "#a85c1e",
    "bottom": "#481c09",
    "grain": "#ffd68c",
    "edge": "#ffdf9e",
}

CITRUS_PALETTE = {
    "rind_light": "#f8c652",
    "rind": "#e59d24",
    "rind_dark": "#b97012",
    "pith": "#fbf1d4",
    "flesh_light": "#f9dd76",
    "flesh": "#f1c148",
    "flesh_dark": "#d89a2a",
}

PEARL_PALETTE = {
    "light": "#fffaf0",
    "base": "#e9ddc8",
    "shadow": "#a89374",
    "rim": "#fff1cc",
}

ROSE_PALETTE = {
    "dark": "#7a3743",
    "light": "#d98d96",
    "shadow": "#3a151d",
}

PALE_PETAL_PALETTE = {
    "dark": "#c38d89",
    "light": "#f4d7d1",
    "shadow": "#4a2624",
}

IVORY_PETAL_PALETTE = {
    "dark": "#b7a58a",
    "light": "#f7f0df",
    "shadow": "#4b3d2c",
}

DEEP_ROSE_PETAL = {
    "dark": "#5f2631",
    "light": "#b8606b",
    "shadow": "#2c0d13",
}

GREEN_LEAF = {
    "dark": "#3d5a27",
    "light": "#8fab50",
    "shadow": "#1f2a12",
}


def run_motifs(canvas, motifs):
    for m in motifs:
        kind = m["type"]
        if kind == "leaf_shadow":
            draw_leaf_shadow(
                canvas,
                m["stem"],
                m["count"],
                m["length"],
                m["width"],
                m["color"],
                m["opacity"],
                m["blur"],
            )
        elif kind == "grass_shadow":
            draw_grass_shadow(
                canvas,
                m["base"],
                m["color"],
                m["opacity"],
                m["blur"],
                m.get("blades", 9),
                m.get("height", 0.55),
            )
        elif kind == "ribbons":
            draw_ribbons(canvas, m["ribbons"], m["color"], m["opacity"], m["blur"])
        elif kind == "folds":
            draw_folds(
                canvas,
                m["folds"],
                m["light"],
                m["dark"],
                m["opacity"],
                m["blur"],
            )
        elif kind == "caustics":
            draw_caustics(canvas, m["curves"], m["color"], m["opacity"], m["blur"])
        elif kind == "arch":
            draw_arch_light(
                canvas,
                (m["x0"] * W, m["y0"] * H, m["x1"] * W, m["y1"] * H),
                m["color"],
                m["opacity"],
                m["blur"],
                m.get("radius", 1400),
            )
        elif kind == "beam":
            draw_beam(canvas, m["points"], m["color"], m["opacity"], m["blur"])


def run_props(canvas, props):
    for pr in props:
        kind = pr["type"]
        if kind == "wood_chip":
            draw_wood_chip(
                canvas,
                int(pr["x"] * W),
                int(pr["y"] * H),
                int(pr["w"] * W),
                int(pr["h"] * W),
                pr.get("angle", 0),
                pr["palette"],
                seed=pr.get("seed", 1),
                shadow=pr.get("shadow", True),
            )
        elif kind == "saffron":
            pts = [(pr["p"][k][0] * W, pr["p"][k][1] * H) for k in range(3)]
            draw_saffron_thread(
                canvas,
                pts[0],
                pts[1],
                pts[2],
                pr.get("width", 12),
                pr["color"],
                shadow=pr.get("shadow", True),
            )
        elif kind == "petal":
            draw_petal(
                canvas,
                int(pr["x"] * W),
                int(pr["y"] * H),
                int(pr["length"] * W * 0.95),
                int(pr["width"] * W * 1.22),
                pr.get("angle", 0),
                pr["dark"],
                pr["light"],
                shadow_color=pr.get("shadow_color", (20, 10, 10, 110)),
                shadow_offset=(pr.get("shadow_dx", 18), pr.get("shadow_dy", 28)),
                shadow_blur=pr.get("shadow_blur", 26),
            )
        elif kind == "citrus":
            draw_citrus_slice(
                canvas,
                int(pr["x"] * W),
                int(pr["y"] * H),
                int(pr["radius"] * W),
                pr.get("angle", 0),
                pr["palette"],
            )
        elif kind == "leaf":
            draw_leaf(
                canvas,
                int(pr["x"] * W),
                int(pr["y"] * H),
                int(pr["length"] * W),
                int(pr["width"] * W),
                pr.get("angle", 0),
                pr["dark"],
                pr["light"],
                shadow=pr.get("shadow", True),
            )
        elif kind == "pearl":
            draw_pearl(
                canvas,
                int(pr["x"] * W),
                int(pr["y"] * H),
                int(pr["radius"] * W),
                pr["palette"],
                shadow=pr.get("shadow", True),
            )
        elif kind == "ripples":
            draw_ripples(
                canvas,
                int(pr["x"] * W),
                int(pr["y"] * H),
                pr["rings"],
                pr["light"],
                pr["dark"],
                int(pr["max_rx"] * W),
                pr.get("flat", 0.26),
            )


def render_product(p):
    seed = p.get("seed", 1)
    canvas = build_backdrop(p["backdrop"], (W, H), BASELINE_Y)
    run_motifs(canvas, p.get("motifs", []))
    run_props(canvas, p.get("props_back", []))
    layer, geom = render_bottle(p)
    center_x = W // 2 + p.get("offset_x", 0)
    composite_bottle(
        canvas,
        layer,
        geom,
        p.get("scene", {}),
        BASELINE_Y,
        center_x,
        p.get("angle", 0.0),
    )
    run_props(canvas, p.get("props_front", []))
    canvas = finish_image(canvas, p.get("finish", {}), seed=seed)
    out = OUT_DIR / f"{p['slug']}.jpg"
    canvas.save(out, "JPEG", quality=94, subsampling=0, optimize=True, progressive=True)
    return out


def car_bottle(
    tint,
    top,
    mid,
    bottom,
    label_w=1260,
    label_h=1380,
    label_y_ratio=0.47,
    cap="black",
    cap_w=1060,
    cap_h=760,
):
    return {
        "kind": "car",
        "body_w": 1820,
        "body_h": 2400,
        "radii": (360, 360, 220, 220),
        "wall": 70,
        "top_inset": 170,
        "base_h": 230,
        "base_overlap": 8,
        "label_w": label_w,
        "label_h": label_h,
        "label_y_ratio": label_y_ratio,
        "cap": cap,
        "cap_w": cap_w,
        "cap_h": cap_h,
        "neck_gap": 110,
        "cap_ring": cap == "black",
        "tint": tint,
        "neck_top": mix(tint, top, 0.45),
        "neck_bottom": mix(tint, bottom, 0.4),
        "glass_stops": [
            (0.0, C(mix(tint, top, 0.35), 232)),
            (0.060, C(mix(tint, top, 0.6), 242)),
            (0.074, C(top, 252)),
            (0.30, C(mix(top, mid, 0.35), 252)),
            (0.58, C(mid, 252)),
            (0.86, C(mix(mid, bottom, 0.75), 250)),
            (0.902, C(mix(bottom, tint, 0.25), 246)),
            (0.92, C(tint, 150)),
            (1.0, C(darken(tint, 0.35), 200)),
        ],
        "liquid_stops": [
            (0.0, C(lighten(top, 0.16), 250)),
            (0.12, C(top, 252)),
            (0.45, C(mid, 252)),
            (0.86, C(bottom, 250)),
            (1.0, C(darken(bottom, 0.18), 250)),
        ],
        "base_stops": [
            (0.0, C(lighten(tint, 0.30), 255)),
            (0.18, C(tint, 255)),
            (0.56, C(mix(tint, bottom, 0.32), 255)),
            (0.82, C(lighten(tint, 0.20), 255)),
            (1.0, C(mix(tint, bottom, 0.52), 255)),
        ],
        "meniscus_color": lighten(top, 0.35),
    }


def attar_round_bottle(tint, top, mid, bottom):
    return {
        "kind": "attar_round",
        "body_w": 1820,
        "body_h": 1700,
        "radii": (720, 720, 600, 600),
        "wall": 64,
        "top_inset": 120,
        "base_h": 190,
        "base_overlap": 8,
        "label_w": 1040,
        "label_h": 1010,
        "label_y_ratio": 0.50,
        "cap": "gold",
        "cap_w": 740,
        "cap_h": 880,
        "collar_visible": 150,
        "collar_w": 830,
        "collar_beaded": True,
        "tint": tint,
        "glass_stops": [
            (0.0, C(mix(tint, top, 0.35), 230)),
            (0.062, C(mix(tint, top, 0.6), 242)),
            (0.076, C(top, 252)),
            (0.30, C(mix(top, mid, 0.4), 252)),
            (0.60, C(mid, 252)),
            (0.87, C(mix(mid, bottom, 0.8), 250)),
            (0.894, C(tint, 150)),
            (1.0, C(darken(tint, 0.3), 200)),
        ],
        "liquid_stops": [
            (0.0, C(lighten(top, 0.16), 250)),
            (0.12, C(top, 252)),
            (0.48, C(mid, 252)),
            (0.86, C(bottom, 250)),
            (1.0, C(darken(bottom, 0.18), 250)),
        ],
        "base_stops": [
            (0.0, C(lighten(tint, 0.30), 255)),
            (0.18, C(tint, 255)),
            (0.55, C(mix(tint, bottom, 0.32), 255)),
            (0.82, C(lighten(tint, 0.20), 255)),
            (1.0, C(mix(tint, bottom, 0.52), 255)),
        ],
        "meniscus_color": lighten(top, 0.35),
    }


def attar_hex_bottle(tint, top, mid, bottom):
    return {
        "kind": "attar_hex",
        "body_w": 1520,
        "body_h": 1900,
        "chamfer": 240,
        "wall": 58,
        "top_inset": 130,
        "base_h": 200,
        "base_overlap": 8,
        "label_w": 1000,
        "label_h": 1120,
        "label_y_ratio": 0.50,
        "cap": "gold",
        "cap_w": 660,
        "cap_h": 840,
        "collar_visible": 142,
        "collar_w": 745,
        "collar_beaded": True,
        "tint": tint,
        "glass_stops": [
            (0.0, C(mix(tint, top, 0.35), 230)),
            (0.060, C(mix(tint, top, 0.6), 242)),
            (0.074, C(top, 252)),
            (0.30, C(mix(top, mid, 0.4), 252)),
            (0.60, C(mid, 252)),
            (0.87, C(mix(mid, bottom, 0.8), 250)),
            (0.893, C(tint, 150)),
            (1.0, C(darken(tint, 0.3), 200)),
        ],
        "liquid_stops": [
            (0.0, C(lighten(top, 0.16), 250)),
            (0.12, C(top, 252)),
            (0.48, C(mid, 252)),
            (0.86, C(bottom, 250)),
            (1.0, C(darken(bottom, 0.18), 250)),
        ],
        "base_stops": [
            (0.0, C(lighten(tint, 0.30), 255)),
            (0.18, C(tint, 255)),
            (0.56, C(mix(tint, bottom, 0.32), 255)),
            (0.82, C(lighten(tint, 0.20), 255)),
            (1.0, C(mix(tint, bottom, 0.52), 255)),
        ],
        "meniscus_color": lighten(top, 0.35),
    }


def spray_bottle(tint, top, mid, bottom):
    return {
        "kind": "spray",
        "body_w": 1160,
        "body_h": 2500,
        "radii": (230, 230, 190, 190),
        "wall": 60,
        "top_inset": 120,
        "base_h": 130,
        "base_overlap": 8,
        "label_w": 820,
        "label_h": 1400,
        "label_y_ratio": 0.46,
        "cap": "gold",
        "cap_w": 680,
        "cap_h": 560,
        "collar_visible": 200,
        "collar_w": 770,
        "collar_beaded": False,
        "tint": tint,
        "glass_stops": [
            (0.0, C(mix(tint, top, 0.5), 244)),
            (0.06, C(mix(tint, top, 0.72), 248)),
            (0.45, C(mix(tint, mid, 0.68), 250)),
            (0.85, C(mix(tint, bottom, 0.72), 248)),
            (0.90, C(lighten(tint, 0.35), 165)),
            (1.0, C(darken(bottom, 0.2), 205)),
        ],
        "liquid_stops": [
            (0.0, C(lighten(top, 0.12), 175)),
            (0.35, C(top, 190)),
            (0.75, C(mid, 195)),
            (1.0, C(bottom, 200)),
        ],
        "base_stops": [
            (0.0, C(lighten(tint, 0.35), 255)),
            (0.22, C(tint, 255)),
            (0.62, C(mix(tint, bottom, 0.26), 255)),
            (0.84, C(lighten(tint, 0.25), 255)),
            (1.0, C(mix(tint, bottom, 0.45), 255)),
        ],
        "meniscus_color": lighten(top, 0.4),
    }


PRODUCTS = [
    {
        "slug": "velvet-oud-car-perfume",
        "seed": 11,
        "title_lines": ["Velvet Oud"],
        "type_label": "CAR PERFUME",
        "notes": "SAFFRON · ROSE · OUD",
        "volume": "100 ml",
        "ink": "#2a1a10",
        "accent": "#9a6a2a",
        "paper": [
            (0.0, "#f6ecd8"),
            (0.5, "#efe2c8"),
            (1.0, "#e3d2b2"),
        ],
        "bottle": car_bottle("#e3b07a", "#d9903e", "#a4551e", "#4f240e"),
        "angle": -1.5,
        "offset_x": 0,
        "backdrop": {
            "stops": [(0.0, "#3a2618"), (0.45, "#24170f"), (1.0, "#100a06")],
            "glows": [
                {"x": 0.50, "y": 0.38, "rx": 0.55, "ry": 0.42, "color": "#c4813f", "opacity": 0.42},
                {"x": 0.24, "y": 0.12, "rx": 0.40, "ry": 0.30, "color": "#ffe3b0", "opacity": 0.16},
            ],
            "surface_y": 3620,
            "surface": [(0.0, "#2c1c12"), (0.35, "#22150d"), (1.0, "#0d0805")],
            "surface_transition": 360,
            "surface_glows": [
                {"x": 0.50, "y": 0.12, "rx": 0.50, "ry": 0.42, "color": "#8a5a2e", "opacity": 0.28}
            ],
        },
        "motifs": [
            {"type": "arch", "x0": 0.24, "x1": 0.76, "y0": 0.04, "y1": 0.78, "color": "#e0a25a", "opacity": 0.10, "blur": 90, "radius": 2000},
            {"type": "beam", "points": [[0.0, 0.0], [0.34, 0.0], [0.16, 0.78], [0.0, 0.78]], "color": "#ffe5bd", "opacity": 0.06, "blur": 120},
            {"type": "leaf_shadow", "stem": [[1.02, 0.08], [0.86, 0.20], [0.92, 0.42], [0.78, 0.62]], "count": 5, "length": 0.20, "width": 0.075, "color": "#0c0704", "opacity": 0.20, "blur": 36},
        ],
        "props_back": [
            {"type": "wood_chip", "x": 0.20, "y": 0.815, "w": 0.115, "h": 0.078, "angle": -20, "palette": OUD_PALETTE, "seed": 3},
            {"type": "wood_chip", "x": 0.16, "y": 0.845, "w": 0.085, "h": 0.058, "angle": 12, "palette": DARK_OUD_PALETTE, "seed": 4},
            {"type": "wood_chip", "x": 0.80, "y": 0.81, "w": 0.125, "h": 0.082, "angle": 16, "palette": OUD_PALETTE, "seed": 5},
            {"type": "wood_chip", "x": 0.855, "y": 0.842, "w": 0.082, "h": 0.054, "angle": -12, "palette": DARK_OUD_PALETTE, "seed": 6},
            {"type": "saffron", "p": [[0.06, 0.862], [0.12, 0.838], [0.18, 0.868]], "width": 12, "color": "#c0441f"},
            {"type": "saffron", "p": [[0.13, 0.882], [0.19, 0.858], [0.26, 0.876]], "width": 10, "color": "#d9612a"},
            {"type": "saffron", "p": [[0.88, 0.872], [0.93, 0.846], [0.975, 0.868]], "width": 11, "color": "#b63a1c"},
            {"type": "saffron", "p": [[0.79, 0.866], [0.845, 0.89], [0.905, 0.872]], "width": 10, "color": "#d15a24"},
        ],
        "props_front": [
            {"type": "wood_chip", "x": 0.285, "y": 0.862, "w": 0.072, "h": 0.048, "angle": 8, "palette": DARK_OUD_PALETTE, "seed": 8},
            {"type": "saffron", "p": [[0.70, 0.872], [0.755, 0.85], [0.82, 0.874]], "width": 10, "color": "#ca4a1f"},
        ],
        "scene": {
            "shadow": {
                "dx": 1,
                "opacity": 0.62,
                "color": "#080503",
                "contact_color": "#040302",
                "blur": 110,
            }
        },
        "finish": {
            "vignette": 0.36,
            "grain": 0.13,
            "post_glows": [
                {"x": 0.08, "y": 0.06, "rx": 0.45, "ry": 0.35, "color": "#ffdca8", "opacity": 0.10}
            ],
        },
    },
    {
        "slug": "midnight-amber-car-perfume",
        "seed": 12,
        "title_lines": ["Midnight", "Amber"],
        "type_label": "CAR PERFUME",
        "notes": "BLACK PEPPER · TOBACCO · AMBER",
        "volume": "100 ml",
        "ink": "#261b12",
        "accent": "#9c6a2c",
        "paper": [
            (0.0, "#f2e9d6"),
            (0.5, "#eadcc4"),
            (1.0, "#dcc9ab"),
        ],
        "bottle": car_bottle("#b8987c", "#d69344", "#8d4a1a", "#2c1108"),
        "angle": 1.5,
        "offset_x": 150,
        "backdrop": {
            "stops": [(0.0, "#27262d"), (0.48, "#131317"), (1.0, "#070709")],
            "glows": [
                {"x": 0.68, "y": 0.36, "rx": 0.48, "ry": 0.42, "color": "#b46b2a", "opacity": 0.46},
                {"x": 0.18, "y": 0.12, "rx": 0.42, "ry": 0.30, "color": "#8f93ad", "opacity": 0.14},
            ],
            "surface_y": 3630,
            "surface": [(0.0, "#1d1c22"), (0.40, "#121216"), (1.0, "#070709")],
            "surface_transition": 360,
            "surface_glows": [
                {"x": 0.62, "y": 0.12, "rx": 0.50, "ry": 0.42, "color": "#8a5224", "opacity": 0.26}
            ],
        },
        "motifs": [
            {"type": "arch", "x0": 0.32, "x1": 0.82, "y0": 0.05, "y1": 0.78, "color": "#d28a44", "opacity": 0.08, "blur": 90, "radius": 1800},
            {
                "type": "ribbons",
                "ribbons": [
                    {"pts": [[0.18, 0.66], [0.30, 0.40], [0.60, 0.32], [0.70, 0.05]], "w0": 0.09, "w1": 0.02, "amp": 0.035, "freq": 1.2},
                    {"pts": [[0.88, 0.72], [0.80, 0.50], [0.55, 0.44], [0.42, 0.14]], "w0": 0.08, "w1": 0.015, "amp": 0.03, "freq": 1.4},
                    {"pts": [[0.06, 0.52], [0.20, 0.44], [0.30, 0.26], [0.44, 0.10]], "w0": 0.05, "w1": 0.012, "amp": 0.025, "freq": 1.6},
                ],
                "color": "#9aa0b4",
                "opacity": 0.13,
                "blur": 54,
            },
            {"type": "beam", "points": [[0.0, 0.0], [0.28, 0.0], [0.12, 0.78], [0.0, 0.78]], "color": "#cfd6ff", "opacity": 0.05, "blur": 120},
        ],
        "props_back": [
            {"type": "wood_chip", "x": 0.18, "y": 0.825, "w": 0.130, "h": 0.085, "angle": -14, "palette": DARK_OUD_PALETTE, "seed": 21},
            {"type": "wood_chip", "x": 0.125, "y": 0.852, "w": 0.090, "h": 0.058, "angle": 10, "palette": DARK_OUD_PALETTE, "seed": 22},
            {"type": "wood_chip", "x": 0.225, "y": 0.842, "w": 0.068, "h": 0.044, "angle": 28, "palette": AMBER_PALETTE, "seed": 23},
            {"type": "wood_chip", "x": 0.895, "y": 0.835, "w": 0.085, "h": 0.054, "angle": -12, "palette": DARK_OUD_PALETTE, "seed": 24},
            {"type": "wood_chip", "x": 0.925, "y": 0.86, "w": 0.064, "h": 0.042, "angle": 22, "palette": AMBER_PALETTE, "seed": 25},
        ],
        "props_front": [
            {"type": "wood_chip", "x": 0.33, "y": 0.864, "w": 0.072, "h": 0.046, "angle": 8, "palette": DARK_OUD_PALETTE, "seed": 26},
            {"type": "wood_chip", "x": 0.81, "y": 0.862, "w": 0.060, "h": 0.040, "angle": -18, "palette": DARK_OUD_PALETTE, "seed": 27},
        ],
        "scene": {
            "shadow": {
                "dx": 1,
                "opacity": 0.68,
                "color": "#030305",
                "contact_color": "#020203",
                "blur": 110,
            }
        },
        "finish": {
            "vignette": 0.40,
            "grain": 0.14,
            "post_glows": [
                {"x": 0.82, "y": 0.68, "rx": 0.40, "ry": 0.35, "color": "#e08a3a", "opacity": 0.10},
                {"x": 0.10, "y": 0.06, "rx": 0.40, "ry": 0.30, "color": "#cfd6ff", "opacity": 0.06},
            ],
        },
    },
    {
        "slug": "citrus-aria-car-perfume",
        "seed": 13,
        "title_lines": ["Citrus Aria"],
        "type_label": "CAR PERFUME",
        "notes": "SICILIAN LEMON · NEROLI · VETIVER",
        "volume": "100 ml",
        "ink": "#2b2213",
        "accent": "#8f6f20",
        "paper": [
            (0.0, "#fcf7ea"),
            (0.5, "#f6eedb"),
            (1.0, "#eadcc2"),
        ],
        "bottle": car_bottle("#f0dfa8", "#f0d05a", "#e7ae34", "#b97418"),
        "angle": -2.0,
        "offset_x": -150,
        "backdrop": {
            "stops": [(0.0, "#faf1dc"), (0.50, "#eddbb4"), (1.0, "#cfb17a")],
            "glows": [
                {"x": 0.30, "y": 0.24, "rx": 0.55, "ry": 0.48, "color": "#fff8e2", "opacity": 0.55},
                {"x": 0.82, "y": 0.20, "rx": 0.40, "ry": 0.35, "color": "#f4cd62", "opacity": 0.30},
                {"x": 0.55, "y": 0.58, "rx": 0.60, "ry": 0.30, "color": "#fff1cf", "opacity": 0.30},
            ],
            "surface_y": 3660,
            "surface": [(0.0, "#ecdab5"), (0.42, "#dcc596"), (1.0, "#b89a64")],
            "surface_transition": 340,
            "surface_glows": [
                {"x": 0.50, "y": 0.12, "rx": 0.55, "ry": 0.42, "color": "#fff3d6", "opacity": 0.35}
            ],
        },
        "motifs": [
            {"type": "beam", "points": [[0.0, 0.0], [0.22, 0.0], [0.55, 0.80], [0.25, 0.80]], "color": "#fff6d0", "opacity": 0.07, "blur": 140},
            {"type": "leaf_shadow", "stem": [[1.04, 0.10], [0.84, 0.22], [0.82, 0.44], [0.62, 0.58]], "count": 7, "length": 0.22, "width": 0.085, "color": "#5a3f1c", "opacity": 0.16, "blur": 34},
            {"type": "leaf_shadow", "stem": [[-0.02, 0.05], [0.12, 0.12], [0.16, 0.28], [0.30, 0.33]], "count": 4, "length": 0.16, "width": 0.065, "color": "#5a3f1c", "opacity": 0.12, "blur": 30},
        ],
        "props_back": [
            {"type": "leaf", "x": 0.792, "y": 0.785, "length": 0.150, "width": 0.056, "angle": -128, "dark": GREEN_LEAF["dark"], "light": GREEN_LEAF["light"]},
            {"type": "leaf", "x": 0.905, "y": 0.760, "length": 0.120, "width": 0.046, "angle": -52, "dark": GREEN_LEAF["dark"], "light": GREEN_LEAF["light"]},
            {"type": "citrus", "x": 0.845, "y": 0.802, "radius": 0.082, "angle": -18, "palette": CITRUS_PALETTE},
            {"type": "citrus", "x": 0.125, "y": 0.836, "radius": 0.043, "angle": 32, "palette": CITRUS_PALETTE},
            {"type": "leaf", "x": 0.075, "y": 0.795, "length": 0.115, "width": 0.044, "angle": 28, "dark": GREEN_LEAF["dark"], "light": GREEN_LEAF["light"]},
        ],
        "props_front": [
            {"type": "leaf", "x": 0.665, "y": 0.852, "length": 0.102, "width": 0.039, "angle": 14, "dark": GREEN_LEAF["dark"], "light": GREEN_LEAF["light"]},
        ],
        "scene": {
            "shadow": {
                "dx": 1,
                "opacity": 0.34,
                "color": "#3f2a12",
                "contact_color": "#3a2510",
                "blur": 100,
            }
        },
        "finish": {
            "vignette": 0.24,
            "grain": 0.12,
            "post_glows": [
                {"x": 0.85, "y": 0.06, "rx": 0.45, "ry": 0.32, "color": "#fff4cf", "opacity": 0.18}
            ],
        },
    },
    {
        "slug": "aqua-vetiver-car-perfume",
        "seed": 14,
        "title_lines": ["Aqua Vetiver"],
        "type_label": "CAR PERFUME",
        "notes": "SEA BREEZE · LAVENDER · VETIVER",
        "volume": "100 ml",
        "ink": "#143035",
        "accent": "#4a8a86",
        "paper": [
            (0.0, "#f4f4e9"),
            (0.5, "#e9efe5"),
            (1.0, "#d4e0d6"),
        ],
        "bottle": car_bottle("#cfe9e3", "#9ad6cf", "#55a5a0", "#235f60"),
        "angle": 1.2,
        "offset_x": 100,
        "backdrop": {
            "stops": [(0.0, "#37737b"), (0.45, "#21515a"), (1.0, "#0b252c")],
            "glows": [
                {"x": 0.50, "y": 0.36, "rx": 0.55, "ry": 0.44, "color": "#8fd8d2", "opacity": 0.40},
                {"x": 0.16, "y": 0.10, "rx": 0.42, "ry": 0.30, "color": "#d9fff8", "opacity": 0.16},
                {"x": 0.80, "y": 0.20, "rx": 0.35, "ry": 0.30, "color": "#3fa0a6", "opacity": 0.25},
            ],
            "surface_y": 3640,
            "surface": [(0.0, "#1e4f58"), (0.38, "#123941"), (1.0, "#072027")],
            "surface_transition": 340,
            "surface_glows": [
                {"x": 0.52, "y": 0.10, "rx": 0.55, "ry": 0.42, "color": "#62b4b5", "opacity": 0.30}
            ],
        },
        "motifs": [
            {"type": "beam", "points": [[0.25, 0.0], [0.60, 0.0], [0.50, 0.80], [0.20, 0.80]], "color": "#c9fff8", "opacity": 0.05, "blur": 140},
            {
                "type": "caustics",
                "curves": [
                    {"pts": [[0.0, 0.14], [0.35, 0.08], [0.65, 0.22], [1.0, 0.12]], "amp": 0.030, "freq": 3.0, "width": 0.007},
                    {"pts": [[0.0, 0.42], [0.30, 0.36], [0.75, 0.48], [1.0, 0.38]], "amp": 0.025, "freq": 2.5, "width": 0.005},
                    {"pts": [[0.20, 0.22], [0.45, 0.28], [0.80, 0.18], [1.0, 0.26]], "amp": 0.020, "freq": 3.5, "width": 0.004},
                ],
                "color": "#b8f2ec",
                "opacity": 0.16,
                "blur": 16,
            },
            {"type": "grass_shadow", "base": [0.07, 0.87], "color": "#062226", "opacity": 0.34, "blur": 28, "blades": 10, "height": 0.62},
            {"type": "grass_shadow", "base": [0.95, 0.86], "color": "#062226", "opacity": 0.27, "blur": 28, "blades": 7, "height": 0.50},
        ],
        "props_back": [
            {
                "type": "ripples",
                "x": 0.526,
                "y": 0.843,
                "rings": [0.22, 0.36, 0.52, 0.70, 0.90],
                "light": "#a8e5df",
                "dark": "#06242a",
                "max_rx": 0.50,
                "flat": 0.22,
            }
        ],
        "props_front": [
            {
                "type": "ripples",
                "x": 0.526,
                "y": 0.846,
                "rings": [0.55, 0.78, 1.0],
                "light": "#c4f3ee",
                "dark": "#052128",
                "max_rx": 0.155,
                "flat": 0.23,
            }
        ],
        "scene": {
            "shadow": {
                "dx": 1,
                "opacity": 0.50,
                "color": "#03181d",
                "contact_color": "#02141a",
                "blur": 100,
            }
        },
        "finish": {
            "vignette": 0.34,
            "grain": 0.13,
            "post_glows": [
                {"x": 0.08, "y": 0.06, "rx": 0.45, "ry": 0.34, "color": "#d6fff8", "opacity": 0.10}
            ],
        },
    },
    {
        "slug": "white-musk-bloom-car-perfume",
        "seed": 15,
        "title_lines": ["White Musk", "Bloom"],
        "type_label": "CAR PERFUME",
        "notes": "PEAR · FREESIA · WHITE MUSK",
        "volume": "100 ml",
        "ink": "#34221e",
        "accent": "#a16961",
        "paper": [
            (0.0, "#fdf6ee"),
            (0.5, "#f7eae0"),
            (1.0, "#ecd9cc"),
        ],
        "bottle": car_bottle("#f2e3dc", "#f8eee8", "#ecd8d0", "#cfb3ac"),
        "angle": -1.0,
        "offset_x": 80,
        "backdrop": {
            "stops": [(0.0, "#f8ede6"), (0.48, "#ecd5cc"), (1.0, "#cfa9a0")],
            "glows": [
                {"x": 0.52, "y": 0.34, "rx": 0.56, "ry": 0.46, "color": "#fffaf3", "opacity": 0.48},
                {"x": 0.82, "y": 0.16, "rx": 0.42, "ry": 0.32, "color": "#f5cdc5", "opacity": 0.30},
                {"x": 0.20, "y": 0.50, "rx": 0.40, "ry": 0.35, "color": "#fff0e8", "opacity": 0.20},
            ],
            "surface_y": 3660,
            "surface": [(0.0, "#eedad1"), (0.45, "#ddc0b6"), (1.0, "#b78e86")],
            "surface_transition": 340,
            "surface_glows": [
                {"x": 0.50, "y": 0.12, "rx": 0.55, "ry": 0.42, "color": "#fff5ec", "opacity": 0.35}
            ],
        },
        "motifs": [
            {"type": "arch", "x0": 0.26, "x1": 0.74, "y0": 0.05, "y1": 0.78, "color": "#fff5ec", "opacity": 0.25, "blur": 70, "radius": 1900},
            {
                "type": "folds",
                "folds": [
                    {"pts": [[0.02, 0.78], [0.14, 0.56], [0.06, 0.34], [0.16, 0.12]], "width": 0.11, "mode": "light"},
                    {"pts": [[0.12, 0.82], [0.24, 0.58], [0.16, 0.36], [0.26, 0.10]], "width": 0.08, "mode": "dark"},
                    {"pts": [[0.98, 0.80], [0.86, 0.58], [0.94, 0.36], [0.84, 0.12]], "width": 0.11, "mode": "light"},
                    {"pts": [[0.88, 0.82], [0.76, 0.58], [0.84, 0.36], [0.76, 0.10]], "width": 0.08, "mode": "dark"},
                ],
                "light": "#fff6f0",
                "dark": "#8f625e",
                "opacity": 0.20,
                "blur": 70,
            },
            {"type": "leaf_shadow", "stem": [[1.02, 0.06], [0.86, 0.16], [0.90, 0.34], [0.76, 0.46]], "count": 4, "length": 0.17, "width": 0.070, "color": "#6b3f3b", "opacity": 0.10, "blur": 40},
        ],
        "props_back": [
            {"type": "petal", "x": 0.170, "y": 0.830, "length": 0.160, "width": 0.095, "angle": -22, "dark": PALE_PETAL_PALETTE["dark"], "light": PALE_PETAL_PALETTE["light"], "shadow_color": (75, 40, 38, 100), "shadow_dx": 16, "shadow_dy": 26},
            {"type": "petal", "x": 0.220, "y": 0.856, "length": 0.130, "width": 0.080, "angle": 18, "dark": PALE_PETAL_PALETTE["dark"], "light": PALE_PETAL_PALETTE["light"], "shadow_color": (75, 40, 38, 100), "shadow_dx": 16, "shadow_dy": 26},
            {"type": "petal", "x": 0.120, "y": 0.860, "length": 0.100, "width": 0.065, "angle": 42, "dark": PALE_PETAL_PALETTE["dark"], "light": PALE_PETAL_PALETTE["light"], "shadow_color": (75, 40, 38, 100), "shadow_dx": 14, "shadow_dy": 22},
            {"type": "petal", "x": 0.840, "y": 0.822, "length": 0.150, "width": 0.090, "angle": 24, "dark": PALE_PETAL_PALETTE["dark"], "light": PALE_PETAL_PALETTE["light"], "shadow_color": (75, 40, 38, 100), "shadow_dx": 16, "shadow_dy": 26},
            {"type": "petal", "x": 0.882, "y": 0.856, "length": 0.120, "width": 0.075, "angle": -16, "dark": PALE_PETAL_PALETTE["dark"], "light": PALE_PETAL_PALETTE["light"], "shadow_color": (75, 40, 38, 100), "shadow_dx": 16, "shadow_dy": 26},
            {"type": "petal", "x": 0.790, "y": 0.864, "length": 0.100, "width": 0.065, "angle": 65, "dark": PALE_PETAL_PALETTE["dark"], "light": PALE_PETAL_PALETTE["light"], "shadow_color": (75, 40, 38, 100), "shadow_dx": 14, "shadow_dy": 22},
        ],
        "props_front": [
            {"type": "petal", "x": 0.300, "y": 0.864, "length": 0.110, "width": 0.070, "angle": -8, "dark": PALE_PETAL_PALETTE["dark"], "light": PALE_PETAL_PALETTE["light"], "shadow_color": (75, 40, 38, 100), "shadow_dx": 14, "shadow_dy": 22},
            {"type": "petal", "x": 0.720, "y": 0.868, "length": 0.090, "width": 0.060, "angle": 30, "dark": PALE_PETAL_PALETTE["dark"], "light": PALE_PETAL_PALETTE["light"], "shadow_color": (75, 40, 38, 100), "shadow_dx": 14, "shadow_dy": 22},
        ],
        "scene": {
            "shadow": {
                "dx": 1,
                "opacity": 0.36,
                "color": "#4b2a27",
                "contact_color": "#442521",
                "blur": 100,
            }
        },
        "finish": {
            "vignette": 0.26,
            "grain": 0.12,
            "post_glows": [
                {"x": 0.86, "y": 0.08, "rx": 0.45, "ry": 0.34, "color": "#fff2e8", "opacity": 0.16}
            ],
        },
    },
    {
        "slug": "velvet-oud-attar-oil",
        "seed": 16,
        "title_lines": ["Velvet", "Oud"],
        "type_label": "ATTAR OIL",
        "notes": "SAFFRON · ROSE · OUD",
        "volume": "100 ml",
        "ink": "#2a1a10",
        "accent": "#a8772c",
        "paper": [
            (0.0, "#f4e7cf"),
            (0.5, "#ecdbbd"),
            (1.0, "#dcc7a3"),
        ],
        "bottle": attar_round_bottle("#d8a065", "#c46a22", "#823c13", "#3b170a"),
        "angle": 1.2,
        "offset_x": -130,
        "backdrop": {
            "stops": [(0.0, "#3a1d1a"), (0.45, "#21100e"), (1.0, "#0c0605")],
            "glows": [
                {"x": 0.52, "y": 0.40, "rx": 0.52, "ry": 0.42, "color": "#b06f33", "opacity": 0.42},
                {"x": 0.20, "y": 0.12, "rx": 0.40, "ry": 0.30, "color": "#e9bd7f", "opacity": 0.14},
                {"x": 0.82, "y": 0.55, "rx": 0.32, "ry": 0.35, "color": "#8f3e2e", "opacity": 0.22},
            ],
            "surface_y": 3660,
            "surface": [(0.0, "#281512"), (0.40, "#1b0d0b"), (1.0, "#0a0504")],
            "surface_transition": 360,
            "surface_glows": [
                {"x": 0.52, "y": 0.12, "rx": 0.50, "ry": 0.42, "color": "#7d4724", "opacity": 0.28}
            ],
        },
        "motifs": [
            {"type": "arch", "x0": 0.20, "x1": 0.72, "y0": 0.04, "y1": 0.78, "color": "#c9823f", "opacity": 0.10, "blur": 90, "radius": 2000},
            {"type": "beam", "points": [[0.0, 0.0], [0.30, 0.0], [0.12, 0.78], [0.0, 0.78]], "color": "#ffe1b0", "opacity": 0.06, "blur": 120},
            {
                "type": "ribbons",
                "ribbons": [
                    {"pts": [[0.25, 0.68], [0.34, 0.50], [0.55, 0.42], [0.60, 0.20]], "w0": 0.06, "w1": 0.015, "amp": 0.03, "freq": 1.3},
                ],
                "color": "#d7a15f",
                "opacity": 0.10,
                "blur": 46,
            },
            {"type": "leaf_shadow", "stem": [[1.03, 0.08], [0.86, 0.20], [0.90, 0.40], [0.76, 0.58]], "count": 5, "length": 0.19, "width": 0.075, "color": "#090403", "opacity": 0.22, "blur": 38},
        ],
        "props_back": [
            {"type": "wood_chip", "x": 0.16, "y": 0.835, "w": 0.130, "h": 0.080, "angle": -18, "palette": OUD_PALETTE, "seed": 61},
            {"type": "wood_chip", "x": 0.11, "y": 0.860, "w": 0.085, "h": 0.055, "angle": 14, "palette": DARK_OUD_PALETTE, "seed": 62},
            {"type": "wood_chip", "x": 0.82, "y": 0.830, "w": 0.115, "h": 0.075, "angle": 18, "palette": OUD_PALETTE, "seed": 63},
            {"type": "wood_chip", "x": 0.88, "y": 0.858, "w": 0.080, "h": 0.052, "angle": -10, "palette": DARK_OUD_PALETTE, "seed": 64},
            {"type": "saffron", "p": [[0.74, 0.868], [0.79, 0.846], [0.85, 0.870]], "width": 9, "color": "#b03a1b"},
            {"type": "saffron", "p": [[0.86, 0.878], [0.91, 0.856], [0.97, 0.876]], "width": 9, "color": "#c45122"},
            {"type": "saffron", "p": [[0.04, 0.860], [0.09, 0.840], [0.15, 0.864]], "width": 8, "color": "#9b2f15"},
        ],
        "props_front": [
            {"type": "wood_chip", "x": 0.30, "y": 0.866, "w": 0.070, "h": 0.045, "angle": 6, "palette": DARK_OUD_PALETTE, "seed": 65},
            {"type": "saffron", "p": [[0.66, 0.876], [0.715, 0.854], [0.77, 0.876]], "width": 9, "color": "#b8421f"},
        ],
        "scene": {
            "shadow": {
                "dx": 1,
                "opacity": 0.65,
                "color": "#070303",
                "contact_color": "#040202",
                "blur": 110,
            }
        },
        "finish": {
            "vignette": 0.38,
            "grain": 0.13,
            "post_glows": [
                {"x": 0.08, "y": 0.06, "rx": 0.45, "ry": 0.35, "color": "#ffd9a0", "opacity": 0.10}
            ],
        },
    },
    {
        "slug": "white-musk-attar-oil",
        "seed": 17,
        "title_lines": ["White", "Musk"],
        "type_label": "ATTAR OIL",
        "notes": "PEAR · FREESIA · WHITE MUSK",
        "volume": "100 ml",
        "ink": "#2c241a",
        "accent": "#9b7a36",
        "paper": [
            (0.0, "#fbf6ec"),
            (0.5, "#f4ecdc"),
            (1.0, "#e6dac4"),
        ],
        "bottle": attar_hex_bottle("#e8dfce", "#f6f0e4", "#e5d9c6", "#c2af92"),
        "angle": -1.5,
        "offset_x": 150,
        "backdrop": {
            "stops": [(0.0, "#f6efe4"), (0.50, "#e4d8c6"), (1.0, "#c3b299")],
            "glows": [
                {"x": 0.56, "y": 0.36, "rx": 0.55, "ry": 0.44, "color": "#fff9ee", "opacity": 0.50},
                {"x": 0.18, "y": 0.18, "rx": 0.40, "ry": 0.32, "color": "#ead3a8", "opacity": 0.28},
                {"x": 0.84, "y": 0.12, "rx": 0.38, "ry": 0.30, "color": "#fff1d0", "opacity": 0.22},
            ],
            "surface_y": 3680,
            "surface": [(0.0, "#e8ddcb"), (0.45, "#d3c3ab"), (1.0, "#a9967a")],
            "surface_transition": 340,
            "surface_glows": [
                {"x": 0.50, "y": 0.12, "rx": 0.55, "ry": 0.42, "color": "#fff6e4", "opacity": 0.35}
            ],
        },
        "motifs": [
            {"type": "arch", "x0": 0.30, "x1": 0.80, "y0": 0.05, "y1": 0.78, "color": "#fff6e6", "opacity": 0.25, "blur": 70, "radius": 1900},
            {
                "type": "folds",
                "folds": [
                    {"pts": [[0.02, 0.78], [0.14, 0.56], [0.06, 0.34], [0.16, 0.12]], "width": 0.11, "mode": "light"},
                    {"pts": [[0.12, 0.82], [0.24, 0.58], [0.16, 0.36], [0.26, 0.10]], "width": 0.08, "mode": "dark"},
                    {"pts": [[0.98, 0.80], [0.86, 0.58], [0.94, 0.36], [0.84, 0.12]], "width": 0.11, "mode": "light"},
                    {"pts": [[0.88, 0.82], [0.76, 0.58], [0.84, 0.36], [0.76, 0.10]], "width": 0.08, "mode": "dark"},
                ],
                "light": "#fffaf0",
                "dark": "#8e7a60",
                "opacity": 0.16,
                "blur": 80,
            },
            {"type": "leaf_shadow", "stem": [[1.03, 0.07], [0.88, 0.18], [0.92, 0.36], [0.80, 0.48]], "count": 4, "length": 0.16, "width": 0.065, "color": "#6e5a40", "opacity": 0.10, "blur": 40},
        ],
        "props_back": [
            {"type": "petal", "x": 0.155, "y": 0.815, "length": 0.120, "width": 0.070, "angle": -150, "dark": IVORY_PETAL_PALETTE["dark"], "light": IVORY_PETAL_PALETTE["light"], "shadow_color": (60, 48, 34, 95), "shadow_dx": 14, "shadow_dy": 22},
            {"type": "petal", "x": 0.900, "y": 0.815, "length": 0.115, "width": 0.065, "angle": -28, "dark": IVORY_PETAL_PALETTE["dark"], "light": IVORY_PETAL_PALETTE["light"], "shadow_color": (60, 48, 34, 95), "shadow_dx": 14, "shadow_dy": 22},
            {"type": "pearl", "x": 0.870, "y": 0.808, "radius": 0.015, "palette": PEARL_PALETTE},
            {"type": "pearl", "x": 0.130, "y": 0.845, "radius": 0.032, "palette": PEARL_PALETTE},
            {"type": "pearl", "x": 0.185, "y": 0.858, "radius": 0.022, "palette": PEARL_PALETTE},
            {"type": "pearl", "x": 0.090, "y": 0.868, "radius": 0.018, "palette": PEARL_PALETTE},
            {"type": "pearl", "x": 0.235, "y": 0.845, "radius": 0.016, "palette": PEARL_PALETTE},
            {"type": "pearl", "x": 0.830, "y": 0.840, "radius": 0.030, "palette": PEARL_PALETTE},
            {"type": "pearl", "x": 0.885, "y": 0.858, "radius": 0.024, "palette": PEARL_PALETTE},
            {"type": "pearl", "x": 0.800, "y": 0.862, "radius": 0.018, "palette": PEARL_PALETTE},
            {"type": "pearl", "x": 0.940, "y": 0.870, "radius": 0.017, "palette": PEARL_PALETTE},
        ],
        "props_front": [
            {"type": "pearl", "x": 0.285, "y": 0.860, "radius": 0.024, "palette": PEARL_PALETTE},
            {"type": "pearl", "x": 0.720, "y": 0.872, "radius": 0.020, "palette": PEARL_PALETTE},
            {"type": "petal", "x": 0.320, "y": 0.875, "length": 0.075, "width": 0.048, "angle": 12, "dark": IVORY_PETAL_PALETTE["dark"], "light": IVORY_PETAL_PALETTE["light"], "shadow_color": (60, 48, 34, 95), "shadow_dx": 12, "shadow_dy": 18},
        ],
        "scene": {
            "shadow": {
                "dx": 1,
                "opacity": 0.32,
                "color": "#4a3a26",
                "contact_color": "#453522",
                "blur": 100,
            }
        },
        "finish": {
            "vignette": 0.24,
            "grain": 0.12,
            "post_glows": [
                {"x": 0.12, "y": 0.08, "rx": 0.45, "ry": 0.36, "color": "#fff3d6", "opacity": 0.16}
            ],
        },
    },
    {
        "slug": "aqua-vetiver-body-spray",
        "seed": 18,
        "title_lines": ["Aqua", "Vetiver"],
        "type_label": "BODY SPRAY",
        "notes": "SEA BREEZE · LAVENDER · VETIVER",
        "volume": "100 ml",
        "ink": "#123033",
        "accent": "#4f918d",
        "paper": [
            (0.0, "#f0f4ee"),
            (0.5, "#e4ede7"),
            (1.0, "#d2e0d9"),
        ],
        "bottle": spray_bottle("#c9e2e0", "#8ec9c5", "#3f8582", "#164a4c"),
        "angle": 1.0,
        "offset_x": -80,
        "backdrop": {
            "stops": [(0.0, "#1e5b65"), (0.46, "#0f3942"), (1.0, "#04161b")],
            "glows": [
                {"x": 0.50, "y": 0.40, "rx": 0.54, "ry": 0.46, "color": "#6fc5c5", "opacity": 0.38},
                {"x": 0.18, "y": 0.10, "rx": 0.42, "ry": 0.30, "color": "#c9fff4", "opacity": 0.16},
                {"x": 0.82, "y": 0.28, "rx": 0.34, "ry": 0.32, "color": "#2f8a92", "opacity": 0.24},
            ],
            "surface_y": 3620,
            "surface": [(0.0, "#15434c"), (0.40, "#0c2a32"), (1.0, "#041318")],
            "surface_transition": 340,
            "surface_glows": [
                {"x": 0.48, "y": 0.10, "rx": 0.55, "ry": 0.42, "color": "#4aa3a6", "opacity": 0.32}
            ],
        },
        "motifs": [
            {"type": "beam", "points": [[0.20, 0.0], [0.56, 0.0], [0.46, 0.80], [0.16, 0.80]], "color": "#c9fff8", "opacity": 0.055, "blur": 140},
            {
                "type": "caustics",
                "curves": [
                    {"pts": [[0.0, 0.12], [0.35, 0.06], [0.65, 0.20], [1.0, 0.10]], "amp": 0.032, "freq": 3.0, "width": 0.008},
                    {"pts": [[0.0, 0.38], [0.30, 0.32], [0.75, 0.44], [1.0, 0.34]], "amp": 0.028, "freq": 2.6, "width": 0.006},
                    {"pts": [[0.15, 0.20], [0.42, 0.27], [0.78, 0.16], [1.0, 0.24]], "amp": 0.022, "freq": 3.4, "width": 0.004},
                    {"pts": [[0.0, 0.62], [0.28, 0.57], [0.70, 0.67], [1.0, 0.58]], "amp": 0.020, "freq": 2.4, "width": 0.004},
                ],
                "color": "#a9eee8",
                "opacity": 0.17,
                "blur": 18,
            },
            {
                "type": "ribbons",
                "ribbons": [
                    {"pts": [[0.36, 0.26], [0.50, 0.18], [0.66, 0.22], [0.74, 0.12]], "w0": 0.06, "w1": 0.015, "amp": 0.02, "freq": 1.2},
                ],
                "color": "#c7f5f0",
                "opacity": 0.10,
                "blur": 40,
            },
            {"type": "grass_shadow", "base": [0.16, 0.90], "color": "#031a1f", "opacity": 0.36, "blur": 28, "blades": 11, "height": 0.66},
            {"type": "grass_shadow", "base": [0.88, 0.88], "color": "#031a1f", "opacity": 0.28, "blur": 28, "blades": 8, "height": 0.52},
        ],
        "props_back": [
            {
                "type": "ripples",
                "x": 0.479,
                "y": 0.848,
                "rings": [0.18, 0.32, 0.48, 0.66, 0.86],
                "light": "#a8e5df",
                "dark": "#04202a",
                "max_rx": 0.50,
                "flat": 0.20,
            }
        ],
        "props_front": [
            {
                "type": "ripples",
                "x": 0.479,
                "y": 0.851,
                "rings": [0.55, 0.80, 1.0],
                "light": "#c4f3ee",
                "dark": "#041c22",
                "max_rx": 0.13,
                "flat": 0.21,
            }
        ],
        "scene": {
            "shadow": {
                "dx": 1,
                "opacity": 0.52,
                "color": "#02161c",
                "contact_color": "#011218",
                "blur": 100,
            }
        },
        "finish": {
            "vignette": 0.36,
            "grain": 0.13,
            "post_glows": [
                {"x": 0.90, "y": 0.08, "rx": 0.40, "ry": 0.32, "color": "#d6fff8", "opacity": 0.08}
            ],
        },
    },
    {
        "slug": "rose-elixir-body-spray",
        "seed": 19,
        "title_lines": ["Rose", "Elixir"],
        "type_label": "BODY SPRAY",
        "notes": "LITCHI · DAMASK ROSE · WHITE MUSK",
        "volume": "100 ml",
        "ink": "#321d20",
        "accent": "#9c5a58",
        "paper": [
            (0.0, "#fcf2ea"),
            (0.5, "#f5e5da"),
            (1.0, "#e8d2c4"),
        ],
        "bottle": spray_bottle("#f0d4d6", "#e8adb3", "#cb7c87", "#8f4754"),
        "angle": -1.5,
        "offset_x": 120,
        "backdrop": {
            "stops": [(0.0, "#d9a39c"), (0.46, "#ad6667"), (1.0, "#623338")],
            "glows": [
                {"x": 0.48, "y": 0.36, "rx": 0.55, "ry": 0.44, "color": "#f8d0bc", "opacity": 0.38},
                {"x": 0.80, "y": 0.14, "rx": 0.42, "ry": 0.30, "color": "#ffd9cf", "opacity": 0.22},
                {"x": 0.18, "y": 0.52, "rx": 0.35, "ry": 0.34, "color": "#e7a39a", "opacity": 0.20},
            ],
            "surface_y": 3640,
            "surface": [(0.0, "#b47170"), (0.42, "#874c50"), (1.0, "#4f2a30")],
            "surface_transition": 340,
            "surface_glows": [
                {"x": 0.50, "y": 0.12, "rx": 0.55, "ry": 0.42, "color": "#e9b3a6", "opacity": 0.30}
            ],
        },
        "motifs": [
            {"type": "arch", "x0": 0.26, "x1": 0.74, "y0": 0.04, "y1": 0.78, "color": "#ffdccb", "opacity": 0.16, "blur": 80, "radius": 1900},
            {"type": "beam", "points": [[0.0, 0.0], [0.24, 0.0], [0.10, 0.78], [0.0, 0.78]], "color": "#ffe4d2", "opacity": 0.06, "blur": 130},
            {
                "type": "folds",
                "folds": [
                    {"pts": [[0.02, 0.78], [0.14, 0.56], [0.06, 0.34], [0.16, 0.12]], "width": 0.11, "mode": "light"},
                    {"pts": [[0.12, 0.82], [0.24, 0.58], [0.16, 0.36], [0.26, 0.10]], "width": 0.08, "mode": "dark"},
                    {"pts": [[0.98, 0.80], [0.86, 0.58], [0.94, 0.36], [0.84, 0.12]], "width": 0.11, "mode": "light"},
                    {"pts": [[0.88, 0.82], [0.76, 0.58], [0.84, 0.36], [0.76, 0.10]], "width": 0.08, "mode": "dark"},
                ],
                "light": "#f7c8bd",
                "dark": "#5c2b32",
                "opacity": 0.22,
                "blur": 75,
            },
            {"type": "leaf_shadow", "stem": [[1.03, 0.06], [0.86, 0.16], [0.90, 0.34], [0.76, 0.46]], "count": 4, "length": 0.16, "width": 0.070, "color": "#3a141c", "opacity": 0.16, "blur": 40},
        ],
        "props_back": [
            {"type": "petal", "x": 0.200, "y": 0.832, "length": 0.170, "width": 0.100, "angle": -28, "dark": ROSE_PALETTE["dark"], "light": ROSE_PALETTE["light"], "shadow_color": (45, 18, 24, 110), "shadow_dx": 16, "shadow_dy": 26},
            {"type": "petal", "x": 0.260, "y": 0.858, "length": 0.130, "width": 0.080, "angle": 16, "dark": ROSE_PALETTE["dark"], "light": ROSE_PALETTE["light"], "shadow_color": (45, 18, 24, 110), "shadow_dx": 16, "shadow_dy": 26},
            {"type": "petal", "x": 0.140, "y": 0.865, "length": 0.100, "width": 0.065, "angle": 52, "dark": DEEP_ROSE_PETAL["dark"], "light": DEEP_ROSE_PETAL["light"], "shadow_color": (45, 18, 24, 110), "shadow_dx": 14, "shadow_dy": 22},
            {"type": "petal", "x": 0.290, "y": 0.815, "length": 0.090, "width": 0.058, "angle": -150, "dark": DEEP_ROSE_PETAL["dark"], "light": DEEP_ROSE_PETAL["light"], "shadow_color": (45, 18, 24, 110), "shadow_dx": 14, "shadow_dy": 22},
            {"type": "petal", "x": 0.845, "y": 0.800, "length": 0.095, "width": 0.062, "angle": 130, "dark": DEEP_ROSE_PETAL["dark"], "light": DEEP_ROSE_PETAL["light"], "shadow_color": (45, 18, 24, 110), "shadow_dx": 14, "shadow_dy": 22},
            {"type": "petal", "x": 0.820, "y": 0.828, "length": 0.160, "width": 0.095, "angle": 26, "dark": ROSE_PALETTE["dark"], "light": ROSE_PALETTE["light"], "shadow_color": (45, 18, 24, 110), "shadow_dx": 16, "shadow_dy": 26},
            {"type": "petal", "x": 0.875, "y": 0.858, "length": 0.125, "width": 0.078, "angle": -18, "dark": DEEP_ROSE_PETAL["dark"], "light": DEEP_ROSE_PETAL["light"], "shadow_color": (45, 18, 24, 110), "shadow_dx": 16, "shadow_dy": 26},
            {"type": "petal", "x": 0.780, "y": 0.865, "length": 0.105, "width": 0.068, "angle": 70, "dark": ROSE_PALETTE["dark"], "light": ROSE_PALETTE["light"], "shadow_color": (45, 18, 24, 110), "shadow_dx": 14, "shadow_dy": 22},
            {"type": "petal", "x": 0.930, "y": 0.815, "length": 0.090, "width": 0.056, "angle": -120, "dark": ROSE_PALETTE["dark"], "light": ROSE_PALETTE["light"], "shadow_color": (45, 18, 24, 110), "shadow_dx": 14, "shadow_dy": 22},
        ],
        "props_front": [
            {"type": "petal", "x": 0.335, "y": 0.868, "length": 0.105, "width": 0.068, "angle": -10, "dark": ROSE_PALETTE["dark"], "light": ROSE_PALETTE["light"], "shadow_color": (45, 18, 24, 110), "shadow_dx": 14, "shadow_dy": 22},
            {"type": "petal", "x": 0.710, "y": 0.872, "length": 0.085, "width": 0.055, "angle": 28, "dark": DEEP_ROSE_PETAL["dark"], "light": DEEP_ROSE_PETAL["light"], "shadow_color": (45, 18, 24, 110), "shadow_dx": 14, "shadow_dy": 22},
            {"type": "petal", "x": 0.665, "y": 0.862, "length": 0.080, "width": 0.050, "angle": 12, "dark": ROSE_PALETTE["dark"], "light": ROSE_PALETTE["light"], "shadow_color": (45, 18, 24, 110), "shadow_dx": 14, "shadow_dy": 22},
        ],
        "scene": {
            "shadow": {
                "dx": 1,
                "opacity": 0.42,
                "color": "#3f1d22",
                "contact_color": "#3a191e",
                "blur": 100,
            }
        },
        "finish": {
            "vignette": 0.32,
            "grain": 0.13,
            "post_glows": [
                {"x": 0.08, "y": 0.06, "rx": 0.42, "ry": 0.34, "color": "#ffe2d0", "opacity": 0.10},
                {"x": 0.86, "y": 0.08, "rx": 0.40, "ry": 0.30, "color": "#ffd7c9", "opacity": 0.08},
            ],
        },
    },
]


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    wanted = set(sys.argv[1:])
    selected = [p for p in PRODUCTS if not wanted or p["slug"] in wanted]
    if not selected:
        print("No matching products.")
        return
    for p in selected:
        out = render_product(p)
        print(f"rendered {out.name}")


if __name__ == "__main__":
    main()
