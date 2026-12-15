Title: Your coding agent can now paint moving pixel art, with no image model

Post for a community of people who use coding agents (draft; owner posts it, with a GIF attached: [PLACEHOLDER: owner picks the GIF]).

I built color-cycling, a skill for coding agents. You ask for a scene, for example a harbor at dusk with a blinking lighthouse, and the agent writes a small scene file. Scripts check it and render a looping GIF and a web page.

Palette cycling in one sentence: the picture stays still and only its palette rotates, so pixels painted with a cycling block of colors seem to flow, fall or flicker. It is the trick old games used for waterfalls and fire.

There is no image model in the loop. The agent draws layers of simple shapes and every pixel comes from code. A validator reads the scene and tells the agent, in plain words, what to fix, so the agent can repair its own mistakes.

How it went when I tested it: I gave five fresh agent runs only a one-line prompt and the skill folder. All five scenes passed the validator within three rounds (2, 2, 1, 1, 1 rounds). Model names: [PLACEHOLDER: not reported by the trial runs; owner fills in]. Whether each result is clearly recognisable after two seconds is [PLACEHOLDER: owner's judgement, pending].

A limit: the format is for small pictures and only moves by cycling palette blocks. It cannot animate a walking character.

Install: npx skills add OWNER/color-cycling  [PLACEHOLDER: owner's user name]

If you make a scene, I would like to see it.
