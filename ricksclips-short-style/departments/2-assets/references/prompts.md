# Generation prompts

Templates for the pictures made in Flow AI (labs.google/flow) with Nano Banana Pro. Flow is a web app with no connector or API: the agent gives the user the filled-in prompt and the settings, the user runs it in Flow (Create Image), downloads the result and drops it into the named folder. Fill the parts in `<angle brackets>`; keep the rest, because the fixed wording is what holds the style together from one asset to the next. Flow's model names and aspect-ratio options change: pick Nano Banana Pro (or the newest image model in its picker) and the closest listed aspect ratio.

Contents: character · emotion sheet · textures · hero objects · background · voice · music

## Character

In Flow: Nano Banana Pro, aspect 2:3, highest resolution offered. One generation per character. If the user has reference frames of the style, attach two or three as reference images and start the prompt with "Exact same art style as the reference images (same character design language, same line weight, same shading)."

```
2D cartoon doodle character: a big round off-white head about as wide as the body, with a soft grey cel-shadow on one side, tiny solid black dot eyes, thick expressive black eyebrows, tiny simple line mouth, no nose, no ears; thick uniform black outline. Body is a soft rounded bean-shaped torso covered by simple flat-colored clothing with one soft shadow tone; arms are thin solid black stick lines ending in small round black dot hands, hanging relaxed at the sides slightly away from the torso; legs are two thin solid black stick lines with no trousers, no feet and no shoes drawn, coming straight out of the bottom of the torso, slightly apart. Clean vector lines, flat colors, no texture. Character asset: ONE character, full body, standing, front view, centered, whole figure visible from the top of the head to the tips of the stick legs, on a solid uniform light warm-grey backdrop; sharp focus everywhere, no environment, no fog, no blur, no gradient, no shadow on the floor. Character: <who they are, costume, hat, props, default expression>. No text, no labels, no captions, no extra characters, no color swatches.
```

Why the details matter:
- "head about as wide as the body" is the 1-to-2 proportion of this style. Realistic anatomy is the most common reason a character looks wrong.
- "arms ... slightly away from the torso" and "legs ... slightly apart" keep the limbs separable, so the puppet tool can cut them out.
- "no shadow on the floor" keeps the cutout clean. The stage adds the shadows.

Download the image and save it as `puppets/<id>/source.png`. Leave the backdrop as it is: `puppet.py slice` keys out a plain uniform backdrop. If the edges look ragged in `preview.png`, remove the background in any editor and save a transparent PNG.

## Emotion sheet

Same model, aspect 3:2, with the character's image attached in Flow as the reference.

```
Emotion sheet for the exact same character as the reference image: SIX separate heads of this character (head with its hat only, cut off at the neck, no body, no shoulders), arranged in a clean grid of 3 columns and 2 rows with wide empty gaps between the heads so no two heads touch. Exact same art style, same line weight, same colors, same head size and hat in every cell, front view. Expressions, left to right, top row then bottom row: 1) happy, wide open smile; 2) nervous, sweat drop, wobbly mouth, worried eyebrows; 3) shocked, huge round eyes, open mouth; 4) shouting, wide open mouth, angry eyebrows; 5) confused, one eyebrow raised, small squiggle mouth; 6) neutral <the character's default look>. Solid uniform light warm-grey backdrop, no shadows on the backdrop, no text, no labels, no numbers, no frames, no grid lines.
```

A request for "six expressions" that lists only five gets the neutral face as the sixth. Other sets work the same way: keep six cells, change the list, and pass the same names in the same order to `puppet.py faces`.

Download it as `puppets/<id>/emotions.png`, then cut the sheet with `puppet.py faces`.

## Textures

Nano Banana Pro, aspect 1:1, one generation per surface. Ask for a flat, evenly lit, edge-to-edge pattern: perspective, shadows or objects in a texture show up as repeating artefacts once it tiles.

```
Seamless tileable texture, flat straight-on view, hand-painted comic style: <surface: e.g. "rounded warm grey-beige cobblestones of slightly different sizes with soft painted highlights, thin dark plum lines between the stones">, flat even lighting, no perspective, no cast shadows, no vignette, no objects, the pattern fills the whole frame edge to edge.
```

Surfaces that carry most sets: wood planks, stone or plaster walls, roof shingles, dirt or cobbled paths. Use plum-dark lines (`#271925`), not pure black.

## Hero objects (props)

For the few big props that need to read clearly: a windmill, a cart, a well. Flow does not make 3D models, so the prop is a picture card (`plane` in `short.json`). Small props stay stage primitives and need no generation.

Prompt (Nano Banana Pro, 1:1):

```
One stylized cartoon prop for a 2D animated scene: <the object, its materials and colours>. Thick uniform plum-black outline, flat colours with one soft shadow tone, three-quarter view from slightly above, the whole object visible and centered with empty space around it, on a plain uniform light grey backdrop. No ground shadow, no people, no text, no other objects.
```

Save it into `props/` (transparent PNG if possible) and place it with `{"type": "plane", "image": "props/windmill.png", "size": [w, h], "rotY": 0}`. If the user brings a GLB from another tool, a `model` prop takes it, with `height` to scale it.

## Background

One flat painting for the far distance. Nano Banana Pro in Flow, the widest aspect ratio offered (21:9 if listed).

```
Flat 2D painted backdrop for a cartoon, wide panorama: <sky and weather>, and along a low horizon in the bottom quarter <the distant scenery: hills, a hazy town, forest>, simple flat shapes, soft muted colours, gentle atmospheric haze, no people, no animals, no text, nothing in the foreground.
```

Keep the horizon low and the foreground empty: the stage wraps the painting around the world, blurs it and fades its top into the sky.

## Voice

Flow has no dedicated voice tool, so the voice track comes from outside it: the user's own recording, or any text-to-speech tool they use. Save it as `audio/voice.mp3` together with the script as `audio/script.txt`. Ask for English (US) unless the script is in another language, and check the result: a wrong language or accent is the first thing to rule out when timings look odd.

Delivery for this style: a conversational, grounded storyteller, brisk but never rushed, slightly deadpan, about 3.6 words a second (measured on the reference script). A very short beat of silence before the twist lines, none between ordinary sentences. If the tool takes a speed setting, adjust it instead of rewriting the script: `fit_voice.py` also corrects small differences afterwards.

## Music

Flow has no dedicated music tool either. Use any music generator or a licensed track, instrumental, a few seconds longer than the voice track, saved as `audio/music.mp3`. A prompt for a generator:

```
Minimal playful cartoon underscore: light pizzicato strings with a soft plucked bass, sneaky and curious, steady medium tempo, builds a little tension, no drums, no vocals, leaves room for a narrator.
```

The stage mixes it 18 dB under the voice and fades it out at the end.
