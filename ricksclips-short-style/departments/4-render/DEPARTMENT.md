# Department 4 - RENDER and QA

**Mission:** run the three.js stage headless, produce the MP4, verify it, deliver it.
**Reads:** `short.json`, `audio/`. **Writes:** `out.mp4`.

## What it owns
`stage/stage.js` + `index.html` (the three.js stage), `stage/render.mjs` (stills check and render), `stage/package.json` (pinned three 0.187.0, playwright), `tools/render_long.sh` (chunked render + audio mix + upscale). Environment setup lives in `shared/setup.sh`, sandbox facts in `shared/SANDBOX.md`.

## Job
1. `bash shared/setup.sh` at the start of every task (must end `SETUP OK`; file system resets between tasks).
2. Time 1 s at `--scale 1` and `--scale 0.5`; tell the user the choice. Sandbox default: half size, then upscale to 1080x1920.
3. Render with `bash departments/4-render/tools/render_long.sh <project> 0.5 10`. One call = one 10 s chunk (limit is 300 s). Run it again until it prints `DONE`. Chunks are picture-only; audio is mixed once so nothing fades mid-video.
4. Verify: `python3 studio.py gate render <project>` (ffprobe + camera check). Report real numbers: frames, duration, size.
5. Deliver `out.mp4` with `present_files` and one line: length, size, what was adjusted.

## Gate (done = this passes)
1080x1920, 30 fps, about 53-63 s, audio present, no mid-video fade, camera numbers in range.

## Failure triage
| Symptom | Fix |
| --- | --- |
| `could not start a browser` / WebGL blank | Re-run `shared/setup.sh` (rebuilds the fallback Chromium wrapper) |
| Call dies at about 300 s | Use `render_long.sh` (chunks), never one long call |
| Sound fades at every chunk end | Chunks must use `--no-audio`; mix once (`render_long.sh` does) |
| Soft/blurry picture | It was half size upscaled; offer a full-size render if the user will wait |
| npm / playwright errors | `shared/SANDBOX.md` > Troubleshooting |
| Picture is wrong but render works | Not here: Animation (shots, light) or Assets (images) |
| Stage bug (a field is ignored, a prop never draws) | Fix `stage/stage.js` here, then re-run the demo; bump version |

**Upgrade rule:** engine upgrades (new prop types, lighting, outlines) touch `stage/` only and must keep the `short.json` format backward compatible; if it changes, update `departments/3-animation/references/formats.md` in the same change and bump both. Then `python3 studio.py bump render "<note>"`.
