# Triage: something is wrong, which department fixes it?

Quick command: `python3 studio.py triage "the hook is boring and the face looks wrong"`

Decide by the artifact that is wrong:

| What looks wrong | Department |
| --- | --- |
| The words: hook, story, length, payoff, truth | **1 Script** |
| A picture file: character, face, texture, prop, background | **2 Assets - Visuals** |
| The voice or music file: pace, accent, language, quality | **2 Assets - Audio** |
| Limbs/head cut wrong, captions out of sync with voice | **2 Assets - Rig and timing** |
| Camera: framing, speed, zoom, view blocked | **3 Animation - Camera** |
| Characters' action, face choice, walking, props moving | **3 Animation - Acting** |
| Too dark/bright/flat/pale, shadows, floating feet | **3 Animation - Light and look** |
| Where things stand, shot timing, caption style | **3 Animation - Layout and captions** |
| Render fails, blank video, slow, no audio, wrong size, fades | **4 Render** |

If two seem to fit, go upstream first: a flat picture caused by a bad texture is Assets, not Animation lighting.

After the fix: `python3 studio.py bump <dept> "<what changed>"` and redo only what `CONTRACTS.md` > Re-run map says.
