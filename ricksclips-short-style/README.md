# ricksclips-short-style v2 (four departments)

Read `SKILL.md`, then run `bash shared/setup.sh` (must end `SETUP OK`) and `python3 studio.py doctor`.

```
departments/
  1-script/     script-engine, reference script, checker          -> script_beats.txt
  2-assets/     Flow prompts, ElevenLabs guide, pack/check/fit/rig -> assets, words.json
  3-animation/  formats, style rules, direction, shortkit          -> short.json
  4-render/     three.js stage, renderer, chunked render           -> out.mp4
shared/         setup.sh, SANDBOX.md (sandbox facts and troubleshooting)
CONTRACTS.md    files passed between departments + re-run map
TRIAGE.md       symptom -> department
departments.json  registry + versions     studio.py  status | doctor | gate | triage | bump
examples/demo/  a finished project
```

Something wrong? `python3 studio.py triage "<what is wrong>"`, fix in that department only, `python3 studio.py bump <dept> "<note>"`.

Environment, browser workaround and render timings: `shared/SANDBOX.md`. Run all commands from this folder.
