import copy
import json
import pathlib
import subprocess
import sys

import pytest

import cyclelib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "color-cycling" / "scripts"
EXAMPLE = ROOT / "examples" / "waterfall-night.json"

BASE = {
    "name": "t", "width": 16, "height": 16,
    "palette": ["#000000", "#111111", "#222222", "#333333", "#444444", "#555555"],
    "cycles": [{"name": "c", "start": 2, "length": 4, "step_frames": 2, "direction": 1}],
    "layers": [{"op": "fill", "color": 0}],
}


def scene_with(layers, **changes):
    scene = copy.deepcopy(BASE)
    scene["layers"] = layers
    scene.update(changes)
    return scene


def draw(layers):
    scene = scene_with(layers)
    assert cyclelib.check_structure(scene) == []
    return cyclelib.rasterize(scene)


def count(grid, value):
    return sum(row.count(value) for row in grid)


def test_loop_frames():
    cycles = [{"length": 6, "step_frames": 1}, {"length": 4, "step_frames": 4}, {"length": 6, "step_frames": 5}]
    assert cyclelib.loop_frames(cycles) == 240


def test_example_is_valid():
    scene = cyclelib.load_scene(EXAMPLE)
    assert cyclelib.check_structure(scene) == []
    errors, _, stats = cyclelib.check_picture(scene, cyclelib.rasterize(scene))
    assert errors == []
    assert stats["loop_frames"] == 240


@pytest.mark.parametrize("change, word", [
    ({"palette": ["#000000", "red"]}, "palette[1]"),
    ({"cycles": [{"name": "c", "start": 4, "length": 4, "step_frames": 2}]}, "inside the palette"),
    ({"cycles": [{"name": "a", "start": 0, "length": 3, "step_frames": 1},
                 {"name": "b", "start": 2, "length": 3, "step_frames": 1}]}, "overlaps"),
    ({"layers": [{"op": "blur"}]}, "unknown op"),
    ({"layers": [{"op": "rect", "rect": [10, 10, 10, 10], "color": 1}]}, "inside the picture"),
    ({"layers": [{"op": "rect", "rect": [0, 0, 4, 4], "color": 9}]}, "palette index"),
    ({"layers": [{"op": "flow", "rect": [0, 0, 4, 4], "cycle": "nope"}]}, "no cycle named"),
    ({"width": 8}, "width"),
    ({"frame_ms": 45}, "frame_ms"),
])
def test_structure_errors(change, word):
    scene = copy.deepcopy(BASE)
    scene.update(change)
    errors = cyclelib.check_structure(scene)
    assert any(word in line for line in errors), errors


def test_loop_too_long():
    palette = ["#000000"] * 40
    cycles = [{"name": "a", "start": 0, "length": 7, "step_frames": 1},
              {"name": "b", "start": 7, "length": 11, "step_frames": 1},
              {"name": "c", "start": 18, "length": 13, "step_frames": 1}]
    errors = cyclelib.check_structure(scene_with([{"op": "fill", "color": 0}], palette=palette, cycles=cycles))
    assert any("1001 frames" in line for line in errors)


def test_missing_key():
    scene = copy.deepcopy(BASE)
    del scene["palette"]
    assert cyclelib.check_structure(scene) == ["missing key: palette"]


def test_rect_with_over():
    grid = draw([{"op": "fill", "color": 0}, {"op": "rect", "rect": [2, 2, 4, 4], "color": 1},
                 {"op": "rect", "rect": [0, 0, 16, 16], "color": 5, "over": 1}])
    assert (count(grid, 5), count(grid, 1), count(grid, 0)) == (16, 0, 240)


def test_ellipse():
    grid = draw([{"op": "fill", "color": 0}, {"op": "ellipse", "rect": [0, 0, 8, 8], "color": 1}])
    assert count(grid, 1) == 52


def test_polygon_triangle():
    grid = draw([{"op": "fill", "color": 0}, {"op": "polygon", "points": [[0, 0], [8, 0], [0, 8]], "color": 1}])
    assert [row.count(1) for row in grid[:9]] == [8, 7, 6, 5, 4, 3, 2, 1, 0]


def test_line():
    grid = draw([{"op": "fill", "color": 0}, {"op": "line", "from": [0, 0], "to": [7, 7], "color": 1}])
    assert count(grid, 1) == 8
    assert all(grid[i][i] == 1 for i in range(8))


def test_vgradient_without_dither():
    grid = draw([{"op": "vgradient", "rect": [0, 0, 16, 16], "colors": [0, 1], "dither": False}])
    assert [row[0] for row in grid] == [0] * 8 + [1] * 8


def test_flow_bands():
    grid = draw([{"op": "flow", "rect": [0, 0, 16, 16], "cycle": "c"}])
    assert [row[0] for row in grid][:8] == [2, 3, 4, 5, 2, 3, 4, 5]


def test_direction_one_moves_down():
    scene = scene_with([{"op": "flow", "rect": [0, 0, 16, 16], "cycle": "c"}])
    grid = cyclelib.rasterize(scene)
    before, after = cyclelib.frame_palette(scene, 0), cyclelib.frame_palette(scene, 2)
    assert all(after[grid[y][0]] == before[grid[y - 1][0]] for y in range(1, 16))


def test_scatter_is_repeatable():
    def stars(seed):
        return draw([{"op": "fill", "color": 0},
                     {"op": "scatter", "rect": [0, 0, 16, 16], "cycle": "c", "count": 20, "seed": seed}])
    assert stars(1) == stars(1)
    assert stars(1) != stars(2)
    assert 256 - count(stars(1), 0) == 20


def test_invisible_cycle_is_an_error():
    scene = scene_with([{"op": "fill", "color": 0}])
    errors, _, _ = cyclelib.check_picture(scene, cyclelib.rasterize(scene))
    assert any("cycle c" in line for line in errors)


def test_warnings():
    scene = scene_with([{"op": "flow", "rect": [0, 0, 16, 16], "cycle": "c"}],
                       palette=["#000000", "#111111", "#000000", "#555555", "#aaaaaa", "#ffffff"])
    errors, warnings, _ = cyclelib.check_picture(scene, cyclelib.rasterize(scene))
    text = " ".join(warnings)
    assert errors == []
    assert "of the picture moves" in text
    assert "unused palette indexes: [0, 1]" in text
    assert "color jump" in text


def test_flash_warning():
    scene = scene_with([{"op": "rect", "rect": [0, 0, 16, 16], "color": 2},
                        {"op": "flow", "rect": [0, 0, 4, 4], "cycle": "c"}])
    _, warnings, _ = cyclelib.check_picture(scene, cyclelib.rasterize(scene))
    assert any("changes color at once" in line for line in warnings)


def test_lanes():
    def painted_columns(lanes):
        grid = draw([{"op": "fill", "color": 0},
                     {"op": "flow", "rect": [0, 0, 16, 16], "cycle": "c", "lanes": lanes, "seed": 3}])
        return [x for x in range(16) if grid[0][x] != 0]
    assert len(painted_columns(1)) == 16
    assert 0 < len(painted_columns(0.5)) < 16
    assert painted_columns(0.5) == painted_columns(0.5)
    for bad in (0, 1.5, True):
        scene = scene_with([{"op": "flow", "rect": [0, 0, 16, 16], "cycle": "c", "lanes": bad}])
        assert any("lanes" in line for line in cyclelib.check_structure(scene))


def test_gif_matches_computed_frames(tmp_path):
    pytest.importorskip("PIL")
    from PIL import Image
    import render

    scene = cyclelib.load_scene(EXAMPLE)
    grid = cyclelib.rasterize(scene)
    out = tmp_path / "out.gif"
    render.write_gif(scene, grid, out)
    gif = Image.open(out)
    assert gif.n_frames == 240
    for frame in (0, 1, 7, 239):
        gif.seek(frame)
        assert gif.convert("RGB").tobytes() == render.frame_image(scene, grid, frame).convert("RGB").tobytes()


def test_html_embeds_the_scene(tmp_path):
    import render

    scene = cyclelib.load_scene(EXAMPLE)
    out = tmp_path / "out.html"
    render.write_html(scene, cyclelib.rasterize(scene), out)
    page = out.read_text(encoding="utf-8")
    assert "/*SCENE*/null" not in page
    assert '"name": "waterfall-night"' in page


def test_validate_command(tmp_path):
    good = subprocess.run([sys.executable, str(SCRIPTS / "validate.py"), str(EXAMPLE)], capture_output=True, text=True)
    assert good.returncode == 0
    assert "RESULT: pass" in good.stdout
    bad_file = tmp_path / "bad.json"
    bad_file.write_text(json.dumps({"name": "x"}), encoding="utf-8")
    bad = subprocess.run([sys.executable, str(SCRIPTS / "validate.py"), str(bad_file)], capture_output=True, text=True)
    assert bad.returncode == 1
    assert "RESULT: fail" in bad.stdout
