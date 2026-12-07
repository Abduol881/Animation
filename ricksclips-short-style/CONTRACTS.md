# Contracts between departments

Departments talk only through these files. As long as a department keeps writing its files in this shape, it can be rebuilt or upgraded without touching the others.

| File | Written by | Read by | Shape |
| --- | --- | --- | --- |
| `script_beats.txt` | Script | Assets, Animation | 8 lines `beat: text`; order hook, early_days, flip, escalation, contrast, truth, proof, payoff |
| `brief.json` | Script | Assets (`pack.py`) | title, beats, asset needs (format in `pack.py` header) |
| `assets.json` | Assets (`pack.py`) | Assets (`check_assets.py`), Animation | list of assets with path, kind, status |
| `puppets/<id>/rig.json`, layers, `faces/` | Assets | Animation, Render | format in `departments/3-animation/references/formats.md` |
| `textures/ props/ bg/` | Assets | Animation (paths in `short.json`) | PNG/JPG, accepted by `check_assets.py` |
| `audio/voice.mp3`, `music.mp3`, `script.txt` | Assets | Render | mp3; voice fitted to 53-63 s |
| `audio/words.json` | Assets | Animation (shot starts), Render (captions) | one entry per word with `t0`, `t1` |
| `short.json` | Animation | Render | `departments/3-animation/references/formats.md` |
| `out.mp4` | Render | user | 1080x1920, 30 fps |
| `state.json` | whoever finishes a stage | all | `{"stage": "...", "dept_versions": {...}}` so a later message resumes |

## Rules
1. A department edits only its own folder and its own output files.
2. If a downstream department finds a fault upstream, it names the department and the file, and the work goes back to that department. It does not patch upstream files itself.
3. A department's gate must pass before the next one starts (`python3 studio.py gate <dept> <project>`).
4. Changing a contract file's shape is a cross-department change: update both sides and bump both versions.
5. When resuming, re-run only the departments from the faulty one downward. Approved output upstream stays.

## Re-run map (what to redo after a fix)
| Fixed in | Redo |
| --- | --- |
| Script | everything (new words change voice, timings, shots) |
| Assets - one image | Animation gate, then Render |
| Assets - voice | `fit_voice.py`, re-take shot starts, Animation gate, Render |
| Animation | Animation gate, Render |
| Render | Render only |
