"""cyclelib: load, check and draw palette-cycling pixel scenes. Standard library only."""
import json
import math
import random
import re

MAX_COLORS = 64
MAX_LOOP_FRAMES = 240
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
OPS = {
    "fill": {"color"},
    "rect": {"rect", "color"},
    "ellipse": {"rect", "color"},
    "polygon": {"points", "color"},
    "line": {"from", "to", "color"},
    "vgradient": {"rect", "colors"},
    "flow": {"rect", "cycle"},
    "scatter": {"rect", "cycle", "count"},
    "sprinkle": {"rect", "color", "count"},
}
OPTIONAL = {"over", "dither", "axis", "band", "wobble", "seed", "lanes"}


class SceneError(Exception):
    pass


def load_scene(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def hex_to_rgb(text):
    return int(text[1:3], 16), int(text[3:5], 16), int(text[5:7], 16)


def loop_frames(cycles):
    total = 1
    for c in cycles:
        total = math.lcm(total, c["length"] * c["step_frames"])
    return total


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def check_structure(scene):
    """Return a list of error strings about the scene file itself. Empty means valid."""
    errors = []
    for key in ("name", "width", "height", "palette", "cycles", "layers"):
        if key not in scene:
            errors.append(f"missing key: {key}")
    if errors:
        return errors
    w, h = scene["width"], scene["height"]
    if not (_is_int(w) and 16 <= w <= 320):
        errors.append("width must be an integer from 16 to 320")
    if not (_is_int(h) and 16 <= h <= 200):
        errors.append("height must be an integer from 16 to 200")
    if not (_is_int(scene.get("scale", 6)) and 1 <= scene.get("scale", 6) <= 12):
        errors.append("scale must be an integer from 1 to 12")
    ms = scene.get("frame_ms", 80)
    if not (_is_int(ms) and 30 <= ms <= 500 and ms % 10 == 0):
        errors.append("frame_ms must be a multiple of 10 from 30 to 500")
    palette = scene["palette"]
    if not (isinstance(palette, list) and 2 <= len(palette) <= MAX_COLORS):
        errors.append(f"palette must list 2 to {MAX_COLORS} colors")
        return errors
    for i, color in enumerate(palette):
        if not (isinstance(color, str) and HEX.match(color)):
            errors.append(f"palette[{i}] must look like #1a2b3c")
    n = len(palette)
    names, taken = set(), set()
    for c in scene["cycles"]:
        name = c.get("name")
        if not isinstance(name, str) or not name:
            errors.append("every cycle needs a name")
            continue
        if name in names:
            errors.append(f"cycle name used twice: {name}")
        names.add(name)
        start, length = c.get("start"), c.get("length")
        if not (_is_int(start) and _is_int(length) and start >= 0 and length >= 2 and start + length <= n):
            errors.append(f"cycle {name}: start and length must stay inside the palette, length 2 or more")
            continue
        if not (_is_int(c.get("step_frames")) and 1 <= c["step_frames"] <= 60):
            errors.append(f"cycle {name}: step_frames must be an integer from 1 to 60")
        if c.get("direction", 1) not in (1, -1):
            errors.append(f"cycle {name}: direction must be 1 or -1")
        span = set(range(start, start + length))
        if span & taken:
            errors.append(f"cycle {name}: overlaps another cycle")
        taken |= span
    if not errors and loop_frames(scene["cycles"]) > MAX_LOOP_FRAMES:
        errors.append(f"the loop needs {loop_frames(scene['cycles'])} frames; the limit is {MAX_LOOP_FRAMES}")
    if not isinstance(scene["layers"], list) or not scene["layers"]:
        errors.append("layers must be a list with at least one entry")
        return errors
    for i, layer in enumerate(scene["layers"]):
        where = f"layers[{i}]"
        op = layer.get("op")
        if op not in OPS:
            errors.append(f"{where}: unknown op {op!r}")
            continue
        missing = OPS[op] - set(layer)
        if missing:
            errors.append(f"{where} ({op}): missing {sorted(missing)}")
            continue
        unknown = set(layer) - OPS[op] - OPTIONAL - {"op"}
        if unknown:
            errors.append(f"{where} ({op}): unknown keys {sorted(unknown)}")
        if "rect" in layer:
            r = layer["rect"]
            ok = isinstance(r, list) and len(r) == 4 and all(_is_int(v) for v in r)
            if not ok or r[2] < 1 or r[3] < 1 or r[0] < 0 or r[1] < 0 or r[0] + r[2] > w or r[1] + r[3] > h:
                errors.append(f"{where} ({op}): rect must be [x, y, width, height] inside the picture")
        for key in ("color", "over"):
            if key in layer and not (_is_int(layer[key]) and 0 <= layer[key] < n):
                errors.append(f"{where} ({op}): {key} must be a palette index from 0 to {n - 1}")
        if "colors" in layer:
            cs = layer["colors"]
            if not (isinstance(cs, list) and len(cs) >= 2 and all(_is_int(v) and 0 <= v < n for v in cs)):
                errors.append(f"{where} ({op}): colors must list 2 or more palette indexes")
        if "cycle" in layer and layer["cycle"] not in names:
            errors.append(f"{where} ({op}): no cycle named {layer['cycle']!r}")
        if "count" in layer and not (_is_int(layer["count"]) and 1 <= layer["count"] <= 5000):
            errors.append(f"{where} ({op}): count must be an integer from 1 to 5000")
        if "points" in layer:
            pts = layer["points"]
            ok = isinstance(pts, list) and len(pts) >= 3 and all(
                isinstance(p, list) and len(p) == 2 and all(_is_int(v) for v in p) for p in pts)
            if not ok:
                errors.append(f"{where} ({op}): points must list 3 or more [x, y] pairs")
        for key in ("from", "to"):
            if key in layer:
                p = layer[key]
                if not (isinstance(p, list) and len(p) == 2 and all(_is_int(v) for v in p)):
                    errors.append(f"{where} ({op}): {key} must be [x, y]")
        if layer.get("axis", "y") not in ("x", "y"):
            errors.append(f"{where} ({op}): axis must be \"x\" or \"y\"")
        if not (_is_int(layer.get("band", 1)) and 1 <= layer.get("band", 1) <= 16):
            errors.append(f"{where} ({op}): band must be an integer from 1 to 16")
        if not (_is_int(layer.get("wobble", 0)) and 0 <= layer.get("wobble", 0) <= 32):
            errors.append(f"{where} ({op}): wobble must be an integer from 0 to 32")
        lanes = layer.get("lanes", 1)
        if isinstance(lanes, bool) or not isinstance(lanes, (int, float)) or not 0 < lanes <= 1:
            errors.append(f"{where} ({op}): lanes must be a number above 0 and at most 1")
    return errors


def _rand_int(rng, n):
    return int(rng.random() * n)


def rasterize(scene):
    """Draw every layer in order. Return a list of rows; each row is a list of palette indexes."""
    w, h = scene["width"], scene["height"]
    grid = [[0] * w for _ in range(h)]
    cycles = {c["name"]: c for c in scene["cycles"]}

    def put(x, y, color, over):
        if 0 <= x < w and 0 <= y < h and (over is None or grid[y][x] == over):
            grid[y][x] = color

    for layer in scene["layers"]:
        op = layer["op"]
        over = layer.get("over")
        rng = random.Random(layer.get("seed", 0))
        if op == "fill":
            for y in range(h):
                for x in range(w):
                    put(x, y, layer["color"], over)
            continue
        if op == "polygon":
            pts = layer["points"]
            for y in range(h):
                cy = y + 0.5
                xs = []
                for i in range(len(pts)):
                    (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % len(pts)]
                    if (y1 <= cy < y2) or (y2 <= cy < y1):
                        xs.append(x1 + (cy - y1) * (x2 - x1) / (y2 - y1))
                xs.sort()
                for a, b in zip(xs[0::2], xs[1::2]):
                    for x in range(math.ceil(a - 0.5), math.floor(b - 0.5) + 1):
                        put(x, y, layer["color"], over)
            continue
        if op == "line":
            (x1, y1), (x2, y2) = layer["from"], layer["to"]
            dx, dy = abs(x2 - x1), -abs(y2 - y1)
            sx, sy = (1 if x1 < x2 else -1), (1 if y1 < y2 else -1)
            err = dx + dy
            while True:
                put(x1, y1, layer["color"], over)
                if x1 == x2 and y1 == y2:
                    break
                e2 = 2 * err
                if e2 >= dy:
                    err += dy
                    x1 += sx
                if e2 <= dx:
                    err += dx
                    y1 += sy
            continue
        rx, ry, rw, rh = layer["rect"]
        if op == "rect":
            for y in range(ry, ry + rh):
                for x in range(rx, rx + rw):
                    put(x, y, layer["color"], over)
        elif op == "ellipse":
            cx, cy, a, b = rx + rw / 2, ry + rh / 2, rw / 2, rh / 2
            for y in range(ry, ry + rh):
                for x in range(rx, rx + rw):
                    if ((x + 0.5 - cx) / a) ** 2 + ((y + 0.5 - cy) / b) ** 2 <= 1.0:
                        put(x, y, layer["color"], over)
        elif op == "vgradient":
            colors = layer["colors"]
            steps = len(colors) - 1
            for y in range(ry, ry + rh):
                pos = (y - ry) / max(rh - 1, 1) * steps
                low = min(int(pos), steps - 1)
                frac = pos - low
                for x in range(rx, rx + rw):
                    threshold = (BAYER4[y % 4][x % 4] + 0.5) / 16 if layer.get("dither", True) else 0.5
                    put(x, y, colors[low + 1] if frac > threshold else colors[low], over)
        elif op == "flow":
            c = cycles[layer["cycle"]]
            band, wobble = layer.get("band", 1), layer.get("wobble", 0)
            along_y = layer.get("axis", "y") == "y"
            lanes = rw if along_y else rh
            offsets = [_rand_int(rng, wobble + 1) for _ in range(lanes)]
            share = layer.get("lanes", 1)
            active = [rng.random() < share for _ in range(lanes)]
            for y in range(ry, ry + rh):
                for x in range(rx, rx + rw):
                    lane = x - rx if along_y else y - ry
                    if active[lane]:
                        pos = (y - ry if along_y else x - rx) + offsets[lane]
                        put(x, y, c["start"] + (pos // band) % c["length"], over)
        elif op == "scatter":
            c = cycles[layer["cycle"]]
            for _ in range(layer["count"]):
                x, y = rx + _rand_int(rng, rw), ry + _rand_int(rng, rh)
                put(x, y, c["start"] + _rand_int(rng, c["length"]), over)
        elif op == "sprinkle":
            for _ in range(layer["count"]):
                put(rx + _rand_int(rng, rw), ry + _rand_int(rng, rh), layer["color"], over)
    return grid


def frame_palette(scene, frame):
    """Return the list of (r, g, b) colors shown at this frame number."""
    base = [hex_to_rgb(c) for c in scene["palette"]]
    shown = list(base)
    for c in scene["cycles"]:
        shift = (frame // c["step_frames"]) * c.get("direction", 1)
        for j in range(c["length"]):
            shown[c["start"] + j] = base[c["start"] + (j - shift) % c["length"]]
    return shown


def check_picture(scene, grid):
    """Return (errors, warnings, stats) about the drawn picture."""
    errors, warnings = [], []
    total = scene["width"] * scene["height"]
    counts = [0] * len(scene["palette"])
    for row in grid:
        for index in row:
            counts[index] += 1
    moving = 0
    for c in scene["cycles"]:
        used = sum(counts[c["start"]:c["start"] + c["length"]])
        moving += used
        if used < max(12, total * 0.002):
            errors.append(f"cycle {c['name']}: its colors cover only {used} pixels, so nothing visible moves")
        for j in range(c["length"]):
            if counts[c["start"] + j] > total * 0.08:
                warnings.append(f"palette index {c['start'] + j} (cycle {c['name']}) covers "
                                f"{counts[c['start'] + j] / total:.0%} of the picture, so that whole area changes "
                                "color at once; use a still color as the marker for `over`")
        base = [hex_to_rgb(x) for x in scene["palette"][c["start"]:c["start"] + c["length"]]]
        flows = any(l["op"] == "flow" and l["cycle"] == c["name"] for l in scene["layers"])
        dashes = max(base.count(color) for color in base) * 2 >= len(base)
        if flows and not dashes:
            worst = max(math.dist(base[i], base[(i + 1) % len(base)]) for i in range(len(base)))
            if worst > 160:
                warnings.append(f"cycle {c['name']}: a color jump of {worst:.0f} makes the flow flicker; "
                                "use a ramp that returns to its first color")
    share = moving / total
    if share > 0.6:
        warnings.append(f"{share:.0%} of the picture moves; keep most of a scene still")
    named = {c["start"] + j for c in scene["cycles"] for j in range(c["length"])}
    for layer in scene["layers"]:
        named.update(layer.get("colors", []))
        named.update(layer[key] for key in ("color", "over") if key in layer)
    unused = [i for i in range(len(counts)) if i not in named]
    if unused:
        warnings.append(f"unused palette indexes: {unused}")
    frames = loop_frames(scene["cycles"])
    stats = {
        "size": f"{scene['width']}x{scene['height']}",
        "colors_used": sum(1 for n in counts if n),
        "loop_frames": frames,
        "loop_seconds": round(frames * scene.get("frame_ms", 80) / 1000, 2),
        "moving_share": round(share, 3),
    }
    return errors, warnings, stats
