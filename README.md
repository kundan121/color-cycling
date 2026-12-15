# color-cycling

One picture, no extra frames: your coding agent paints a pixel scene and makes it move by cycling its palette.

| | |
| --- | --- |
| ![waterfall-night](gallery/waterfall-night.gif) | ![campfire](gallery/campfire.gif) |
| ![neon-rain](gallery/neon-rain.gif) | ![aurora](gallery/aurora.gif) |

## Install

```text
npx skills add OWNER/color-cycling

# or, as a Claude Code plugin from a local clone:
git clone https://github.com/OWNER/color-cycling
claude --plugin-dir color-cycling
```

Needs Python 3.10 or newer and Pillow (`python -m pip install pillow`).

## Try it

Ask your agent:

- "Make a color-cycling scene of a harbor at dusk with a blinking lighthouse."
- "A neon noodle stall in the rain at night, as a palette-cycling animation."
- "The northern lights over a frozen lake with a tent."

## How it works

The agent draws one picture from layers of simple shapes, and every pixel holds a palette index, not a color. Some blocks of the palette rotate over time, so the pixels painted with those colors seem to flow, fall, flicker or twinkle. A validator (`validate.py`) checks the scene file and prints plain-language errors and warnings, so the agent can fix its own mistakes. A renderer (`render.py`) turns the scene into a looping GIF, a single-file HTML player and a contact sheet.

The scene format has nine layer operations: `fill`, `polygon`, `line`, `rect`, `ellipse`, `vgradient`, `flow`, `scatter` and `sprinkle`.

## Trial results

Five fresh agent runs, each given only a one-line prompt and the `skills` folder (see `docs/trials.md`). All five scenes passed the validator within three rounds (rounds used: 2, 2, 1, 1, 1). Whether each subject is recognisable within two seconds is a visual judgement that is still pending, so no picture-quality score is claimed yet. The runs were made by general-purpose subtasks of one coding agent; the model name was not reported.

## The full gallery

Each scene is a small JSON file you can read, edit and render again.

| Scene | GIF | Scene file | Loop |
| --- | --- | --- | --- |
| waterfall-night | [GIF](gallery/waterfall-night.gif) | [examples/waterfall-night.json](examples/waterfall-night.json) | 19.2 s |
| campfire | [GIF](gallery/campfire.gif) | [examples/campfire.json](examples/campfire.json) | 9.6 s |
| neon-rain | [GIF](gallery/neon-rain.gif) | [examples/neon-rain.json](examples/neon-rain.json) | 14.4 s |
| aurora | [GIF](gallery/aurora.gif) | [examples/aurora.json](examples/aurora.json) | 2.4 s |
| lighthouse-storm | [GIF](gallery/lighthouse-storm.gif) | [examples/lighthouse-storm.json](examples/lighthouse-storm.json) | 4.8 s |
| lava-cave | [GIF](gallery/lava-cave.gif) | [examples/lava-cave.json](examples/lava-cave.json) | 1.92 s |
| sunset-sea | [GIF](gallery/sunset-sea.gif) | [examples/sunset-sea.json](examples/sunset-sea.json) | 1.92 s |
| snow-village | [GIF](gallery/snow-village.gif) | [examples/snow-village.json](examples/snow-village.json) | 9.6 s |

Render one yourself:

```text
python skills/color-cycling/scripts/validate.py examples/campfire.json
python skills/color-cycling/scripts/render.py examples/campfire.json --gif campfire.gif --html campfire.html
```

## Limits

Simple shapes only. No characters. At most 64 colors. Loops up to 240 frames.

If a GIF will not render because Python runs out of memory (a `MemoryError` from Pillow), lower `scale` in the scene file, for example from 6 to 3. The renderer builds frames one at a time, which keeps memory low, but a long loop at a large scale still makes a big file.

## Credits

Palette cycling is a classic technique from 1980s and 1990s game art. This project implements the technique and copies no existing artwork.

## Licence

MIT
