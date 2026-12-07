# Sandbox facts and troubleshooting (shared by all departments)

> The workflow now lives in `SKILL.md` and the four `departments/*/DEPARTMENT.md` files. This file keeps only the environment, browser, rendering and troubleshooting facts.

Read this whole file before you do anything else, then run the setup script. Everything here was learned by running the project in a real sandbox, so it saves you from rediscovering it. Do the setup yourself, without being asked and without waiting for the user.

## What this project is

A pipeline for vertical 1080x1920, 30 fps Shorts: flat 2D doodle characters standing in a 3D three.js set (real shadows, painted textures, ink outlines, a gliding camera). The scene is described in one `short.json`. A three.js stage running in headless Chromium draws every frame, and `ffmpeg` encodes them with captions, voice and music into an MP4.

`SKILL.md` is the step-by-step workflow (character, textures, script, scene, check, render). This README is what you need to know and install first.

## How a session runs (the default behaviour)

The user hands you this skill and says "run". You do this, in order, without extra questions:

1. Run `bash shared/setup.sh`, then tell the user "Setup OK."
2. Ask them to pick a topic (5 options).
3. Give 5 script ideas for it (idea engine in `departments/1-script/references/script-engine.md`). They pick one.
4. Write the full script as eight beats at 3.6 words a second, check it with `departments/1-script/tools/check_script.py`, show it. They approve it (or ask for changes).
5. Build the project zip with `departments/2-assets/tools/pack.py` (VO script + Flow prompts and settings + manifest) and hand it over.
6. They make the assets in Flow and the voice, and send everything back. Run `departments/2-assets/tools/check_assets.py`: accept, or say which asset is rejected and why, with an upgraded prompt.
7. Run `departments/2-assets/tools/fit_voice.py`: the voice is trimmed and sped up or slowed down to fit the Short.
8. When all assets and the voice are accepted: build `short.json`, run the stop-frame check, render the full MP4, deliver it.

`SKILL.md` has the exact wording and rules for each stage.

## Step 0: set up (always, at the start of every task)

```bash
bash shared/setup.sh
```

It must print `SETUP OK`. The sandbox file system resets between tasks, so run it again each time. It is safe to repeat and takes 15 s to 3 min. It:

1. checks `node`, `npm`, `python3`, `ffmpeg`, `ffprobe` are present;
2. installs the Python packages (`numpy pillow scipy opencv-python-headless`);
3. runs `npm install` in `departments/4-render/stage` (three 0.187.0, playwright 1.65.0);
4. gets a browser the renderer can launch (see "The browser problem" below);
5. renders one second of `examples/demo` as proof.

Do not tell the user the project works until you have seen `SETUP OK`.

## The tools you run

| Script | When | Result |
| --- | --- | --- |
| `shared/setup.sh` | start of every task | `SETUP OK` |
| `departments/1-script/tools/check_script.py script_beats.txt [--seconds 58]` | script drafted | PASS/WARN/FAIL against the reference: length, hook, eight beats, motif number, rhythm. Exit 2 on a FAIL |
| `departments/2-assets/tools/pack.py brief.json OUT` | script approved | `<slug>-project.zip` for the user |
| `departments/2-assets/tools/check_assets.py PROJECT` | user sent files back | ACCEPT / REJECT / MISSING / BLOCKED per asset, reasons, `upgraded_prompt`; writes `assets_report.json`; exit 2 if anything needs work |
| `departments/2-assets/tools/fit_voice.py PROJECT [--min 56 --max 66]` | voice arrived | trimmed and speed-fitted `audio/voice.mp3`, `audio/words.json`; prints a `RESULT` line; exit 2 means ask for a new voice |

The checks are measurements (size, backdrop, whether the puppet tool can cut the character, six heads, tiling, framing, aspect ratio, voice length), tested on the demo assets and on deliberately bad files. They do not judge taste: also look at the images yourself.

## What the sandbox looks like (measured, not assumed)

| Fact | Consequence |
| --- | --- |
| Linux (Ubuntu 24), you are root, Python 3.12, Node 22 | `pip` needs `--break-system-packages` |
| `ffmpeg` and `ffprobe` are already installed | nothing to install |
| No GPU | WebGL runs in software (SwiftShader). It works, but slowly |
| Network is an allowlist: pypi, npm registry, github, ubuntu archives. `cdn.playwright.dev` is NOT on it | `npx playwright install chromium` fails here; the setup script uses a workaround |
| One bash call is stopped after 300 s; background processes die when the call returns | never start a long render with `&`; split it into chunks of under 250 s |
| Software render speed, measured: 0.75 s per frame at 540x960 (`--scale 0.5`) and 2.16 s per frame at 1080x1920 (`--scale 1`) | a 60 s Short (1800 frames) is about 22 min at half size and about 65 min at full size. At half size, chunks of 10 s fit in one bash call; at full size only about 3 s of video fit |
| Files the user uploads may be mislabeled. This skill itself arrived as a `.gz` that was really a zip | run `file <upload>` before extracting |

## The browser problem (read this before debugging a render failure)

`render.mjs` launches Chromium through Playwright. It tries Playwright's own Chromium first, then Chrome installed as the `chrome` channel (on Linux, `/opt/google/chrome/chrome`).

In a restricted sandbox the Playwright download fails (`Failed to download Chrome for Testing`, host `cdn.playwright.dev`). The workaround, which `setup.sh` performs for you:

1. `npm install @sparticuz/chromium` in `.browser/`. The npm registry is allowed, and this package carries a complete Chromium inside it.
2. Unpack it with `await chromium.executablePath()`. It lands in `/tmp/chromium`, with its libraries in `/tmp/al2023/lib` and `/tmp/swiftshader`.
3. Write a wrapper script at `/opt/google/chrome/chrome` that runs `/tmp/chromium` with `--no-sandbox --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader` and the right `LD_LIBRARY_PATH`. Playwright then finds it as the `chrome` channel and `render.mjs` needs no change.

On a normal machine (with a GPU or internet access) none of this applies: `npx playwright install chromium` works, or install Chrome and pass `--chrome`.

## Rendering

All commands run from `departments/4-render/stage`.

```bash
# 1. ALWAYS check the scene first. Fix every flag it raises.
node render.mjs ../../path/to/short.json out.mp4 --stills

# 2. Quick preview: half size, a few seconds
node render.mjs short.json preview.mp4 --scale 0.5 --from 0 --to 8

# 3. Full render (only when it fits in 250 s; see below for long videos)
node render.mjs short.json out.mp4
```

Asset paths inside `short.json` are relative to the folder that holds it.

### Long videos: render in chunks, mix the audio once

A partial render (`--from/--to`) cuts the audio to that range and fades it out at the end of the range. If you render a long video in chunks with audio, every chunk ends with a fade. So render the picture only, join the chunks, and mix the audio once. This recipe was tested on the demo (284 frames, 9.47 s, audio in sync):

```bash
W=/tmp/chunks; mkdir -p $W
# chunks of about 10 s at half size stay under the 300 s limit. Adjust to your measured speed.
node render.mjs short.json $W/c1.mp4 --scale 0.5 --from 0  --to 10 --no-audio
node render.mjs short.json $W/c2.mp4 --scale 0.5 --from 10 --to 20 --no-audio
#   ... one call per chunk; use a --to past the end for the last chunk
printf "file 'c1.mp4'\nfile 'c2.mp4'\n" > $W/list.txt
ffmpeg -y -f concat -safe 0 -i $W/list.txt -c copy $W/video.mp4
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $W/video.mp4)
FADE=$(python3 -c "print(max(0,$DUR-1.5))")
ffmpeg -y -i $W/video.mp4 -i audio/voice.mp3 -i audio/music.mp3 \
  -filter_complex "[2:a]volume=-16dB,afade=t=out:st=$FADE:d=1.5[m];[1:a][m]amix=inputs=2:duration=longest:normalize=0[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -t $DUR out.mp4
```

`-16dB` is the `musicDb` value in `short.json` (default -18 if unset). Keep all chunks at the same `--scale` so they join cleanly.

### Size: full size or half size plus upscale

Full 1080x1920 costs about 65 minutes of rendering for 60 s. The practical route in a sandbox is to render at `--scale 0.5` (540x960, about 22 minutes) and upscale at the end. This was tested (270x480 in, 1080x1920 out, same frame count, audio kept):

```bash
ffmpeg -y -i out.mp4 -vf "scale=1080:1920:flags=lanczos" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy final_1080.mp4
```

The picture is softer than a true full-size render. Tell the user which one they got, and offer the full-size render if they want to wait.

### Check the result

```bash
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of compact out.mp4
python3 departments/3-animation/tools/shortkit.py check out.mp4      # camera speed and zoom against the style's ranges
```

Report the real numbers (frames, duration, size). Deliver the file to `/mnt/user-data/outputs/` and share it with `present_files`. A file that is written but never presented is not reachable by the user.

## Assets: Flow AI, with the user in the loop

Flow AI (Google Flow, labs.google/flow) makes the pictures. **It has no connector and no API: you cannot call it.** The workflow is:

1. Pick the prompt template in `departments/2-assets/references/prompts.md` and fill in the `<angle brackets>`.
2. Give the user the prompt with the settings (model Nano Banana Pro, aspect ratio, reference image to attach).
3. The user runs it in Flow, downloads the image and drops it in the folder named below.
4. Continue from the file. Before you ask for anything, look in the folder: if the file is already there, use it.

| Asset | Made by | Saved as |
| --- | --- | --- |
| Character | Flow, Nano Banana Pro, 2:3 | `puppets/<id>/source.png` (plain backdrop is fine; `puppet.py` keys it out) |
| Emotion sheet | Flow, with the character attached as reference, 3:2 | `puppets/<id>/emotions.png` |
| Textures | Flow, 1:1, one per surface | `textures/<name>.png` |
| Hero props | Flow, 1:1, placed as a `plane` card | `props/<name>.png` |
| Background | Flow, widest aspect offered | `bg/<name>.png` |
| Voice | **Not Flow.** The user's recording or any text-to-speech tool | `audio/voice.mp3` + `audio/script.txt` |
| Music | **Not Flow.** Any music generator or licensed track | `audio/music.mp3` |
| Word timings | `shortkit.py words` | `audio/words.json` |
| Small props (crate, barrel, house, tree, post, wall) | nothing: stage primitives in `short.json` | |

Flow does not make 3D models (GLB). A GLB only comes from the user if they made it elsewhere.

Project folder layout (one folder per channel, reused for every video):

```
my-channel/
  puppets/<character>/   rig.json, layer PNGs, faces/
  textures/  props/  models/  bg/
  audio/                 voice.mp3, music.mp3, script.txt, words.json
  short.json             the scene for this video
```

## Troubleshooting

| Symptom | Cause and fix |
| --- | --- |
| `could not start a browser` | No Chromium. Run `bash shared/setup.sh`. If `/tmp/chromium` is missing, the sandbox was reset: setup unpacks it again |
| `Failed to download Chrome for Testing`, host `cdn.playwright.dev` | Blocked network. Not an error to fight: setup falls back to the npm-bundled Chromium |
| Browser starts but WebGL is missing or the page is blank | The wrapper at `/opt/google/chrome/chrome` is missing or lacks the SwiftShader flags. Re-run setup |
| `cannot create /opt/google/chrome` | Not root. Run as root, or install Chrome yourself and pass `--chrome` |
| The bash call dies at about 300 s with no output | The render was too long. Use `--scale`, `--from/--to` and the chunk recipe |
| Every chunk of a long video ends with the sound fading out | You rendered chunks with audio. Use `--no-audio` and mix once |
| `pip install` says "externally-managed-environment" | Add `--break-system-packages` |
| `gzip: ... has more than one entry` | The file is a zip with a `.gz` name. Use `unzip` |
| A render flag such as `CAMERA_INSIDE_PROP` or `FLAT_FRAME` | See the table in `SKILL.md`, step 9. Fix `short.json`, run `--stills` again |
| The stage renders but looks flat or pale | Raise `sun.intensity`, deepen `fill.ground`, use textures instead of plain colours (`SKILL.md`, step 11) |

## Rules for the agent

- Run `shared/setup.sh` first, silently, as part of the job. Do not wait to be asked and do not ask the user what to install.
- Run `--stills` before every full render and look at `sheet.jpg` yourself. The flags catch mechanical failures only.
- Verify with `ffprobe` before you claim a video is done, and deliver it through `present_files`.
- Ask the user for a file only when it is not already in the project folder.
- Do not promise an asset tool you do not have. Flow is manual, and voice and music are outside Flow.
- Never skip a stage of the session or merge two stages into one message: the user approves the topic, the script, and (by sending files back) the assets, one at a time.
- Keep messages short. The user is usually on a phone.
