# Scene format

A scene is one JSON file.

## Top-level keys

| Key | Required | Meaning |
| --- | --- | --- |
| `name` | yes | Short name, used in the player |
| `width`, `height` | yes | Picture size in pixels. Width 16 to 320, height 16 to 200 |
| `scale` | no | Each pixel is drawn this many screen pixels wide. 1 to 12, default 6 |
| `frame_ms` | no | Time per frame. A multiple of 10 from 30 to 500, default 80 |
| `palette` | yes | List of 2 to 64 colors like `"#1a2b3c"`. A color's position in the list is its index, starting at 0 |
| `cycles` | yes | List of cycles. May be empty for a still picture |
| `layers` | yes | List of drawing steps, applied in order. Later layers cover earlier ones |

## Cycles

```json
{"name": "fall", "start": 11, "length": 6, "step_frames": 1, "direction": 1}
```

- `start` and `length` select a block of the palette. Blocks must not overlap.
- Every `step_frames` frames the colors in the block move one place.
- `direction` 1 moves flow bands down (axis `y`) or right (axis `x`). `direction` -1 moves them up or left.

## Layers

Every layer has an `op`. `rect` is always `[x, y, width, height]` and must lie inside the picture. `x` grows to the right, `y` grows downward.

| `op` | Required keys | What it draws |
| --- | --- | --- |
| `fill` | `color` | The whole picture in one color |
| `rect` | `rect`, `color` | A filled rectangle |
| `ellipse` | `rect`, `color` | A filled ellipse that touches the four sides of `rect` |
| `polygon` | `points`, `color` | A filled shape. `points` is a list of 3 or more `[x, y]` corners |
| `line` | `from`, `to`, `color` | A line one pixel wide |
| `vgradient` | `rect`, `colors` | Bands from top to bottom through the listed color indexes. Add `"dither": false` for hard edges |
| `flow` | `rect`, `cycle` | Repeating bands of the cycle's colors. This is what moves |
| `scatter` | `rect`, `cycle`, `count` | Single pixels at random places, each with a random color of the cycle. This is what twinkles |
| `sprinkle` | `rect`, `color`, `count` | Single still pixels at random places. Use it for texture |

## Optional keys

| Key | Used by | Meaning |
| --- | --- | --- |
| `over` | every op | Paint only pixels that currently have this color index. Use it to fill a shape drawn earlier |
| `axis` | `flow` | `"y"` (default): bands move up or down. `"x"`: bands move left or right |
| `band` | `flow` | Thickness of each band in pixels, 1 to 16, default 1 |
| `wobble` | `flow` | Each column (axis `y`) or row (axis `x`) is shifted by a random 0 to `wobble` pixels. 0 to 32, default 0 |
| `lanes` | `flow` | Share of columns or rows that are painted, above 0 and at most 1, default 1. Use 0.2 to 0.4 for rain |
| `seed` | `flow`, `scatter`, `sprinkle` | Any integer. The same seed always gives the same picture |
