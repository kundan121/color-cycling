# Changelog

## 0.1.0

- Nine layer operations in the scene format: `fill`, `polygon`, `line`, `rect`, `ellipse`, `vgradient`, `flow`, `scatter`, `sprinkle`.
- A validator (`validate.py`) that checks a scene and prints errors, warnings and a `STATS` line.
- Three outputs from the renderer (`render.py`): a looping GIF, a single-file HTML player, and a PNG or contact sheet.
- Eight gallery scenes: waterfall-night, campfire, neon-rain, aurora, lighthouse-storm, lava-cave, sunset-sea, snow-village.
- The GIF writer builds frames one at a time to keep memory low.
