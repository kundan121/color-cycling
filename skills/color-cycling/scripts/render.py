"""Draw a scene. Usage:
python render.py scene.json [--gif out.gif] [--png out.png] [--sheet sheet.png] [--html out.html]
Needs Pillow for --gif, --png and --sheet.
"""
import argparse
import base64
import json
import pathlib

import cyclelib

PLAYER = pathlib.Path(__file__).resolve().parent.parent / "assets" / "player.html"


def frame_image(scene, grid, frame):
    from PIL import Image

    w, h, scale = scene["width"], scene["height"], scene.get("scale", 6)
    image = Image.frombytes("P", (w, h), bytes(i for row in grid for i in row))
    flat = [v for rgb in cyclelib.frame_palette(scene, frame) for v in rgb]
    image.putpalette(flat + [0] * (768 - len(flat)))
    return image.resize((w * scale, h * scale), Image.NEAREST)


def write_gif(scene, grid, path):
    total = cyclelib.loop_frames(scene["cycles"])
    # Frames are made one at a time, so memory stays low for long loops at a large scale.
    rest = (frame_image(scene, grid, f).convert("RGB") for f in range(1, total))
    frame_image(scene, grid, 0).convert("RGB").save(
        path, save_all=True, append_images=rest, duration=scene.get("frame_ms", 80), loop=0)


def write_sheet(scene, grid, path):
    from PIL import Image

    total = cyclelib.loop_frames(scene["cycles"])
    picks = [((i * total) // 4 + i) % total for i in range(4)]
    tiles = [frame_image(scene, grid, f).convert("RGB") for f in picks]
    tw, th = tiles[0].size
    sheet = Image.new("RGB", (tw * 2 + 8, th * 2 + 8), (255, 255, 255))
    for i, tile in enumerate(tiles):
        sheet.paste(tile, ((i % 2) * (tw + 8), (i // 2) * (th + 8)))
    sheet.save(path)


def write_html(scene, grid, path):
    data = {
        "name": scene["name"], "width": scene["width"], "height": scene["height"],
        "scale": scene.get("scale", 6), "frame_ms": scene.get("frame_ms", 80),
        "palette": scene["palette"], "cycles": scene["cycles"],
        "pixels": base64.b64encode(bytes(i for row in grid for i in row)).decode("ascii"),
    }
    page = PLAYER.read_text(encoding="utf-8").replace("/*SCENE*/null", json.dumps(data))
    pathlib.Path(path).write_text(page, encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="render")
    parser.add_argument("scene")
    parser.add_argument("--gif")
    parser.add_argument("--png")
    parser.add_argument("--sheet")
    parser.add_argument("--html")
    args = parser.parse_args(argv)
    scene = cyclelib.load_scene(args.scene)
    errors = cyclelib.check_structure(scene)
    if errors:
        for line in errors:
            print(f"ERROR: {line}")
        return 1
    grid = cyclelib.rasterize(scene)
    if args.png:
        frame_image(scene, grid, 0).convert("RGB").save(args.png)
    if args.sheet:
        write_sheet(scene, grid, args.sheet)
    if args.gif:
        write_gif(scene, grid, args.gif)
    if args.html:
        write_html(scene, grid, args.html)
    print(f"frames: {cyclelib.loop_frames(scene['cycles'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
