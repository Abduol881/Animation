# Department 3 - ANIMATION

**Mission:** direct the scene: shots, camera, acting, light, layout. The single output is `short.json`.
**Reads:** `script_beats.txt`, `assets.json` + the asset folders, `audio/words.json`. **Writes:** `short.json`.

## Sub-desks
| Desk | Controls | Fields in `short.json` |
| --- | --- | --- |
| **A. Camera** | framing, push-ins, yaw, glides between shots | `shots[].zoom`, `pan`, `yaw`, `headWidth`, `frameX/Y` |
| **B. Acting** | faces, poses, walks, hops, shaking, prop moves | `shots[].actions`, `characters`, `props` |
| **C. Light and look** | day/night moods, shadows, textures, ink | `moods`, `lighting`, `ground`, `ink`, `backdrop` |
| **D. Layout and captions** | where things stand, shot timing, caption style | `characters[].pos`, `props`, `shots[].start`, `captions` |

## What it owns
`references/formats.md` (the `short.json`, `rig.json`, `words.json` formats), `references/style-rules.md` + `rules.json` (measured numbers), `references/direction.md` (how to turn beats into shots), `tools/shortkit.py` (compare, camera check, measure, word timings).

## Job
Read `references/direction.md`, then write `short.json` from `references/formats.md` and `examples/demo/short.json`. One shot per beat, each starting on a spoken phrase (`"start": "say:..."`) so the picture stays locked to the voice.

## Gate (must pass before Render starts)
`python3 studio.py gate animation <project>` runs the stop-frame check (`render.mjs --stills`). Fix every flag. Then look at `sheet.jpg` yourself: flags catch mechanical faults, not dull composition. Zero flags and a sheet you would watch.

## Hand-off contract
`short.json` + the untouched asset folders. Render reads nothing else. Asset paths are relative to the folder holding `short.json`.

## Failure triage
| Flag / symptom | Desk | Fix |
| --- | --- | --- |
| `CAMERA_INSIDE_PROP`, `FLAT_FRAME` | A / D | Change shot `yaw` or `headWidth`, or move the prop |
| `TARGET_HIDDEN_BEHIND_SET` | A / D | Change `yaw`, move prop or character |
| `TARGET_OFF_SCREEN` | A | Lower `pan`; check `frameX/frameY` |
| `TOO_DARK`, `TOO_BRIGHT`, `PURE_BLACK` | C | `sun.intensity`, `fill.intensity`, `exposure`, `fill.ground` (never `#000000`) |
| Characters float | C / D | Raise `contactShadow`; put `pos` y on the ground |
| Picture flat and pale | C | Raise `sun.intensity`, deepen `fill.ground`, use textures not flat colours |
| Camera feels static or jittery | A | `shortkit.py check` on the video; every shot moves, most push in (zoom 3-8) |
| Acting feels dead | B | One clear action per shot (face, pose, walk); idle motion covers the rest |
| Picture and voice out of step | D | Re-take shot starts from `words.json` |
| Face/limb looks wrong | not here | Assets desk C (rig) |
| A line reads badly | not here | Script desk |

**Upgrade rule:** upgrade one desk at a time. Better camera language = edit `direction.md` camera section (and tune `rules.json` if measured). Never edit assets from here. Then `python3 studio.py bump animation "<note>"`.
