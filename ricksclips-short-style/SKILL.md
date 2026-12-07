---
name: ricksclips-short-style
description: The channel skill for @ricksclips3000-style animated Shorts - flat 2D doodle characters in a sunlit 3D world, built in code - organised as four departments (Script, Assets, Animation, Render) so a fault is fixed in one department without rebuilding the project. Use it whenever the user hands over this skill and says "run" or "start", or wants to make, plan, render or check a vertical Short in this style, mentions "the channel skill", asks for any step (script ideas, character, emotion sheet, rig, textures, props, background, ElevenLabs voice, music, shots, camera, stop-frame check, render), pastes a script and asks for the video, or says something in a Short is wrong and needs upgrading. Read README.md first.
---

# @ricksclips3000 Short style - one studio, four departments

One project, four departments. Each owns its files, its tools, its gate and its failure table. When something is wrong, find the department (`TRIAGE.md` or `python3 studio.py triage "..."`), fix only there, rerun from there down.

```
 1 SCRIPT  --script_beats.txt-->  2 ASSETS  --assets, words.json-->  3 ANIMATION  --short.json-->  4 RENDER --> out.mp4
 words        (Flow, ElevenLabs,       pictures, sound,                 shots, camera, acting,         stage, MP4,
 and ideas     rig, timings)            rig, timings                     light, layout                  verify
```

| # | Department | Read this first | Gate |
| --- | --- | --- | --- |
| 1 | Script | `departments/1-script/DEPARTMENT.md` | `studio.py gate script <project>` |
| 2 | Assets (Visuals / Audio / Rig+timing) | `departments/2-assets/DEPARTMENT.md` | `studio.py gate assets <project>` |
| 3 | Animation (Camera / Acting / Light / Layout) | `departments/3-animation/DEPARTMENT.md` | `studio.py gate animation <project>` |
| 4 | Render and QA | `departments/4-render/DEPARTMENT.md` | `studio.py gate render <project>` |

Shared: `CONTRACTS.md` (the files departments pass to each other and the re-run map), `TRIAGE.md` (symptom -> department), `shared/setup.sh` and `shared/SANDBOX.md` (environment), `departments.json` (registry and versions), `studio.py` (status, doctor, gate, triage, bump), `examples/demo/` (a finished project).

## The session: from "run" to the MP4
When the user hands over this skill and says "run" (or "start", "go"), begin at once, no question first. Keep messages short: the user is usually on a phone. Keep progress in `state.json` in the project folder so a later message resumes.

0. **Setup.** `bash shared/setup.sh`. Reply "Setup OK." (if it fails, say what failed and what you did). Also `python3 studio.py doctor`.
1. **Script department.** Topic (5 options) -> 5 ideas -> full script -> check -> user approves. Stop for each pick. Then write `brief.json`.
2. **Assets department.** `pack.py` builds the project zip (VO script, Flow prompts and settings, ElevenLabs settings, manifest). Tell the user their three jobs in three lines: make the pictures in Flow, make the voice (ElevenLabs), send the folder back as a zip. Stop. When files return: check, accept/reject with reasons and upgraded prompts (only for rejected files), fit the voice, rig the puppet. Gate: `studio.py gate assets`.
3. **Animation department.** Write `short.json` with shot starts from `words.json`; run the stop-frame gate; fix every flag; look at `sheet.jpg`.
4. **Render department.** Choose size (time 1 s at scale 1 and 0.5, tell the user), render in chunks with `render_long.sh`, verify with ffprobe, deliver with `present_files`.

Never merge two departments into one message. The user approves the topic, the script, and (by sending files back) the assets, one at a time. Rendering alone needs no Flow.

## Single-step requests
Do the one step in its department, show the result, name the next step.

| User says | Department and tool |
| --- | --- |
| "script ideas", "write the script", "check my script" | 1 Script |
| "generate our main character / emotion sheet / texture / prop / background" | 2 Assets, Visuals: `references/prompts.md` |
| "make the voice", "ElevenLabs", "music" | 2 Assets, Audio: `references/elevenlabs.md` |
| "slice / rig the puppet", "faces", "fix the timing" | 2 Assets, Rig and timing: `puppet.py`, `fit_voice.py` |
| "build the scene", "camera is wrong", "lighting is flat", "fix this shot" | 3 Animation |
| "stop-frame check" | 3 Animation gate (`render.mjs --stills`) |
| "compare with the original" | 3 Animation: `shortkit.py compare` / `check` |
| "render", "it won't render", "no sound" | 4 Render |
| "something is bad / upgrade it" | `TRIAGE.md`, then that department only |
| Pasted script, nothing else | Script check, then Assets (existing library) -> Animation -> Render, asking nothing first |

## Upgrading the project
1. `python3 studio.py triage "<what is wrong>"` or read `TRIAGE.md`.
2. Open that department's `DEPARTMENT.md`, use its Failure triage table and its Upgrade rule.
3. Change only that department's folder. Do not edit another department's files (`CONTRACTS.md` rule 1).
4. `python3 studio.py bump <dept> "<what changed>"`; `python3 studio.py doctor`.
5. Redo only what the Re-run map in `CONTRACTS.md` lists.

## Project folder (one per channel, reused for every video)
```
my-channel/
  puppets/<character>/   rig.json, layer PNGs, faces/
  textures/  props/  models/  bg/
  audio/                 voice.mp3, music.mp3, script.txt, words.json
  script_beats.txt  brief.json  assets.json  short.json  state.json
```
Puppets, textures, props and backgrounds are a library built once. A new video = new script, new `audio/`, new `short.json`.

## The four style rules (measured from 20 Shorts; full numbers in `departments/3-animation/references/style-rules.md`)
1. **Characters**: flat 2D cutouts with big round heads (about a fifth of the frame wide in a close-up) standing in real 3D space with real shadows.
2. **Lines**: thick, even, plum-black `#271925`, never pure black.
3. **Colour**: warm sunlight against cool, lifted, tinted shadows.
4. **Camera**: moves in every shot, mostly pushes in, glides between shots. Hard cuts under 1%.

Format: 1080x1920, 30 fps, about 60 s, captions of one or two words at 70% of the height.

## Limits
- Cutout rig: limbs rotate at shoulder and hip; no elbows, knees or lip sync. More acting = more faces in the emotion sheet.
- Flow and ElevenLabs have no connector here: the user runs the prompt and drops the file in.
- `shortkit.py words` uses Whisper if installed, else loudness estimates (about 0.15 s).
- No lens depth of field; the far background is blurred.
- With several sub-agents, give each one a department; two agents writing the same file overwrite each other.
