# Agent trials

Each trial ran in a fresh subtask that got only the prompt and a copy of the `skills` folder in an empty scratch folder.

| # | Prompt | Agent and model | Validator rounds | Valid in 3 rounds | Subject clear | Minutes | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Make a color-cycling scene of a harbor at dusk with a blinking lighthouse. | general-purpose subtask, claude-sonnet-5-5 (run by a subtask) | 2 | yes | yes (owner) | 0.9 | Run 1 fail (blink cycle too few pixels), run 2 pass; subtask also ran it a 3rd time after setting scale 3 because GIF render hit a Pillow MemoryError at scale 6 (240 frames). Re-run by builder: pass, 1 WARN (unused index 13). |
| 2 | A fireplace seen from inside a cabin, with fire and sparks. Color cycling. | general-purpose subtask, claude-sonnet-5-5 (run by a subtask) | 2 | yes | yes (owner) | 0.8 | Run 1 fail (sparks cover 11 pixels), run 2 pass. Combined GIF+HTML+PNG render hit a Pillow MemoryError; GIF alone worked. Re-run by builder: pass, no WARN. |
| 3 | A neon noodle stall in the rain at night, as a palette-cycling animation. | general-purpose subtask, claude-sonnet-5-5 (run by a subtask) | 1 | yes | yes (owner) | 1.1 | Pass on first run. Re-run by builder: pass, 1 WARN (unused index 1). |
| 4 | A river running through a forest by day, with a small waterfall. | general-purpose subtask, claude-sonnet-5-5 (run by a subtask) | 1 | yes | yes (owner) | 0.5 | Pass on first run. Re-run by builder: pass, no WARN. |
| 5 | The northern lights over a frozen lake with a tent. | general-purpose subtask, claude-sonnet-5-5 (run by a subtask) | 1 | yes | yes (owner) | 0.6 | Pass on first run. Re-run by builder: pass, 1 WARN (unused index 5); moving_share 0.465. |


Minutes are the subtask durations (duration_ms / 60000) as reported by the harness. Validator rounds are from each subtask's report, cross-checked against the final scene files (all five re-validated by the builder: RESULT pass).

Model names were read from the five subtask session logs: every assistant message in each was from `claude-sonnet-5-5`.

"Subject clear" is the owner's judgement, given in chat on 2026-12-16: "All 5 clear".

Result: 5 of 5 trials passed (gate: at least 4). Models used: claude-sonnet-5-5 (general-purpose subtasks). Median validator rounds: 1. Median minutes: 0.8.
