"""Check a scene file. Usage: python validate.py scene.json"""
import json
import sys

import cyclelib


def main(argv):
    if len(argv) != 2:
        print("usage: python validate.py scene.json")
        return 2
    try:
        scene = cyclelib.load_scene(argv[1])
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read the scene: {exc}")
        return 1
    errors = cyclelib.check_structure(scene)
    warnings, stats = [], {}
    if not errors:
        grid = cyclelib.rasterize(scene)
        errors, warnings, stats = cyclelib.check_picture(scene, grid)
    for line in errors:
        print(f"ERROR: {line}")
    for line in warnings:
        print(f"WARN: {line}")
    if stats:
        print("STATS: " + json.dumps(stats))
    print("RESULT: " + ("fail" if errors else "pass"))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
