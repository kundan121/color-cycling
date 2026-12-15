# Recipes

Each recipe lists the cycle and the layers. Replace the indexes with yours.

## Waterfall

Cycle: six blues that return to the start, `step_frames` 1, `direction` 1.
Palette block: `#1d4f8f`, `#2f74c0`, `#5aa2e0`, `#a8d4f5`, `#5aa2e0`, `#2f74c0`.

```json
{"op": "flow", "rect": [41, 14, 12, 32], "cycle": "fall", "axis": "y", "band": 2, "wobble": 9, "seed": 11}
```

## Pool or river

Cycle: four close blues, `step_frames` 4. Draw the water shape in a still marker color, then flow over the marker.

```json
{"op": "polygon", "points": [[10, 64], [18, 50], [34, 45], [62, 45], [80, 50], [88, 64]], "color": 3},
{"op": "flow", "rect": [0, 44, 96, 20], "cycle": "pool", "axis": "x", "band": 3, "wobble": 7, "seed": 5, "over": 3}
```

## Twinkling stars

Cycle: sky, sky, dim, white, dim, sky. `step_frames` 5.

```json
{"op": "scatter", "rect": [0, 0, 96, 24], "cycle": "stars", "count": 60, "seed": 4}
```

## Fire

Cycle: `#7a1c0a`, `#c2410c`, `#f59e0b`, `#fde68a`, `#f59e0b`, `#c2410c`, `step_frames` 1, `direction` -1 so that it rises.
Draw the flame shape in a still marker color first, then flow over the marker.

```json
{"op": "polygon", "points": [[40, 50], [43, 36], [46, 28], [48, 22], [50, 30], [53, 26], [55, 38], [57, 50]], "color": 7},
{"op": "flow", "rect": [38, 20, 22, 31], "cycle": "fire", "axis": "y", "band": 2, "wobble": 6, "seed": 3, "over": 7}
```

## Embers

Cycle: sky, sky, orange, yellow, sky, sky. `step_frames` 4.

```json
{"op": "scatter", "rect": [34, 4, 30, 24], "cycle": "embers", "count": 34, "seed": 21}
```

## Aurora

Cycle of eight: sky, deep green, green, bright green, pale green, bright green, green, deep green. `step_frames` 3.
Draw the curtain shape in a still marker color, then flow sideways over it.

```json
{"op": "flow", "rect": [0, 0, 96, 32], "cycle": "aurora", "axis": "x", "band": 3, "wobble": 10, "seed": 14, "over": 8}
```

## Rain

Cycle of twelve: ten entries equal to the background color, then a dim and a bright drop color. `step_frames` 1.
Use one cycle per background color. `over` must name the still background color.

```json
{"op": "flow", "rect": [0, 0, 96, 50], "cycle": "rain-sky", "axis": "y", "wobble": 30, "seed": 2, "lanes": 0.3, "over": 0}
```

## Snow

Like rain, with `step_frames` 3 and one white entry instead of two drop colors.

## Blinking sign or window

Cycle: on, on, on, brighter, on, off. `step_frames` 5. Paint the sign with the first index of the block. No flow is needed.

```json
{"op": "rect", "rect": [45, 27, 16, 5], "color": 34}
```

## Glow on the ground

Cycle: four close warm browns, `step_frames` 5. Draw an ellipse in a still marker color and flow over it with `axis` "x" and `band` 4.

## Snow over walls

Same as rain, with `step_frames` 2. One cycle per background color: ten entries of the background, then a dim and a bright flake. Use `over` with the wall color and a second cycle for the sky. See `examples/snow-village.json`.

```json
{"op": "flow", "rect": [0, 24, 96, 24], "cycle": "snow-wall", "axis": "y", "wobble": 30, "seed": 6, "lanes": 0.3, "over": 6}
```

## Chimney smoke

Cycle: four grays, `step_frames` 5, `direction` -1 so that it rises. Draw an ellipse above the chimney in a still marker color that looks like the sky, then flow over the marker.

```json
{"op": "ellipse", "rect": [54, 2, 9, 12], "color": 11},
{"op": "flow", "rect": [14, 0, 52, 22], "cycle": "smoke", "axis": "y", "band": 2, "wobble": 3, "seed": 4, "over": 11}
```

## Lava river

Cycle: the fire ramp, `step_frames` 2. Draw the river in a still marker color, then flow along `x` over it.

```json
{"op": "flow", "rect": [0, 46, 96, 15], "cycle": "lava", "axis": "x", "band": 3, "wobble": 6, "seed": 5, "over": 8}
```

## Sparks

Like embers: background, background, orange, yellow, background, background, `step_frames` 4. The background entries must equal the color behind the scatter rectangle.

## Sea and sun reflection

Sea: six close purples or blues, `step_frames` 4, `axis` "x" over a sea marker. Reflection: four warm yellows, `step_frames` 3, `axis` "x" with `band` 2, over its own still marker drawn as a trapezoid under the sun. See `examples/sunset-sea.json`.

## Lamp blink

A lamp is a blink cycle (on, on, on, brighter, on, off) with `step_frames` 10. Paint the lamp with the first index of the block. See `examples/lighthouse-storm.json`.
