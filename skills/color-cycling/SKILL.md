---
name: color-cycling
description: Paint a pixel-art scene and animate it with palette cycling (color cycling), the classic trick where one still image moves because its colors rotate. Makes flowing water, rain, fire, aurora, neon signs and twinkling stars as a looping GIF and a single-file HTML player. Use when the user asks for a color-cycling or palette-cycling animation, a living pixel scene, or an animated pixel-art background. Not for sprites, character animation or converting photos.
license: MIT
---

# Color cycling

You draw ONE picture as layers of shapes. Some palette ranges rotate over time. Pixels painted with those ranges appear to move. No frame is ever redrawn.

`SKILL_DIR` below is the folder that holds this file. In Claude Code it is `${CLAUDE_SKILL_DIR}`.

## Workflow

1. **Plan before drawing.** Write a short table: what stays still, what moves, and in which direction.
2. **Design the palette.** Still colors first, then one block per cycle. Read `references/palette-rules.md`.
3. **Write `scene.json`.** The format is in `references/scene-format.md`. Ready recipes for water, fire, rain, aurora, stars and signs are in `references/recipes.md`.
4. **Validate.** Run `python SKILL_DIR/scripts/validate.py scene.json`. Fix every `ERROR` line. Read every `WARN` line, then fix it or decide it is intended.
5. **Render a contact sheet.** Run `python SKILL_DIR/scripts/render.py scene.json --sheet sheet.png`. Open `sheet.png` and look at it. It shows four moments of the loop.
6. **Improve.** Go through "Look at the sheet" below. Change the scene, then repeat steps 4 and 5. Stop after three rounds.
7. **Deliver.** Run `python SKILL_DIR/scripts/render.py scene.json --gif NAME.gif --html NAME.html --png NAME.png`. Give the user the GIF, the HTML file and `scene.json`, and say how long the loop is.

## Look at the sheet

- Can you name the subject within two seconds? If not, use fewer and bigger shapes.
- Is most of the picture still? Aim for 10% to 40% moving pixels. The validator prints `moving_share`.
- Does each moving area look different in the four tiles?
- Do the light colors sit where the light comes from?
- Does anything end at the picture edge by mistake?

## Rules that make cycling look good

- A flow needs a ramp that returns to its start: dark, mid, light, mid. Then the loop has no visible seam.
- A twinkle or a raindrop needs a cycle that is mostly background color: background, background, dim, bright, dim, background.
- The marker color for `over` must be a still color. If you paint a large area with a cycle color, the whole area flashes.
- Rain or snow in front of two backgrounds needs two cycles, one per background color.
- Slow things use a larger `step_frames`: waterfalls 1, ripples 3 to 5, stars 4 to 6, signs 5 to 10.
- Keep the loop short. `loop_frames` is the least common multiple of `length * step_frames` over all cycles. The limit is 240, so choose numbers that divide 120 or 240.
- Draw back to front: sky, far shapes, near shapes, moving areas, small details.

## Limits

- The picture is 16 to 320 pixels wide and 16 to 200 high. A good default is 96 by 64 at scale 6.
- At most 64 colors.
- The scripts need Python 3.10 or newer. GIF and PNG output need Pillow (`pip install pillow`). HTML output needs nothing else.
- Scenes are made of simple shapes. This skill does not trace photos and does not draw characters.
