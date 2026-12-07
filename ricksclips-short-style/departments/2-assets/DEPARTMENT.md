# Department 2 - ASSETS

**Mission:** make and accept every picture and sound the scene needs, and turn them into a puppet rig and word timings the Animation department can use.
**Reads:** `brief.json`. **Writes:** `assets.json`, `puppets/`, `textures/`, `props/`, `bg/`, `audio/` (`voice.mp3`, `music.mp3`, `script.txt`, `words.json`).

## Sub-desks (fix the desk, not the department)
| Desk | Tool | Files | Failures it owns |
| --- | --- | --- | --- |
| **A. Visuals (Flow AI)** | Flow, Nano Banana Pro (manual) | character, emotion sheet, textures, hero props, background | wrong style, garbled text, bad cut-out, tiling seams |
| **B. Audio (ElevenLabs + music)** | ElevenLabs (manual), any music generator | `audio/voice.mp3`, `audio/music.mp3` | wrong language, pace, robotic read |
| **C. Rig and timing** | `tools/puppet.py`, `shortkit.py words` | `rig.json`, layers, faces, `words.json` | limbs detach, head gap, captions out of sync |

Flow and ElevenLabs have no connector here: the agent writes the exact prompt and settings, the user runs it and drops the file in the named folder. Look in the folder before asking.

## What it owns
`references/prompts.md` (Flow templates), `references/elevenlabs.md` (voice and music), `tools/pack.py` (project zip for the user), `tools/check_assets.py` (accept/reject each file), `tools/fit_voice.py` (trim and speed-fit voice, rebuild timings), `tools/puppet.py` (slice and faces).

## Job, in order
1. `python3 departments/2-assets/tools/pack.py brief.json <out>` -> project zip (VO script, Flow prompts with settings, manifest, empty folders). Tell the user their three jobs in three lines.
2. When files return: unzip into the project, `check_assets.py <project>`, then look at every image yourself (the checker does not judge taste).
3. Report one line per asset. Give an `upgraded_prompt` (with settings) only for rejected ones. A new character means a new emotion sheet (BLOCKED until the character is accepted).
4. `fit_voice.py <project>`: trims ends and speeds/slows (pitch unchanged) into the 53-63 s window, rebuilds `words.json`. If too far off, report the exact words to cut/add or the delivery to ask for.
5. Rig: `puppet.py slice` and `puppet.py faces` (in `departments/2-assets/tools/`). Check `preview.png` and `faces_preview.png`.

## Gate (must pass before Animation starts)
- `check_assets.py` reports every asset ACCEPT (no REJECT / MISSING / BLOCKED).
- Voice fitted, `audio/words.json` exists, voice language verified.
- Rig previews checked by eye.
Run: `python3 studio.py gate assets <project>`.

## Hand-off contract
`assets.json` lists every asset with its path. Paths inside `short.json` are relative to the project folder. Animation never regenerates or edits assets; if an asset is wrong it files the fault back here.

## Failure triage
| Symptom | Desk | Fix |
| --- | --- | --- |
| Character looks off-style, head too small | A | Regenerate with the character prompt; protect head = torso width |
| Emotion faces inconsistent | A | New sheet with the character attached as reference |
| Texture shows seams or objects | A | Flat, evenly lit, edge-to-edge prompt; 1:1 |
| Cut-out has ragged edges / missing limb | A or C | Regenerate limbs further from body; do not hand-edit layers |
| Background has text or characters | A | Add "no text, no people" to the prompt; widest aspect |
| Voice robotic, wrong accent or language | B | `references/elevenlabs.md`: voice settings, then regenerate |
| Voice too long/short | B | `fit_voice.py` first; if it refuses, change delivery or words (Script desk if the words are the problem) |
| Captions drift from voice | C | Rebuild `words.json` with `shortkit.py words`; check the language |
| Arm swings from the wrong point | C | Re-slice; check `preview.png` posed panel |

**Upgrade rule:** upgrade one desk at a time. New image model or new TTS tool = edit that desk's reference file and `pack.py` wording only. Then `python3 studio.py bump assets "<note>"`.
