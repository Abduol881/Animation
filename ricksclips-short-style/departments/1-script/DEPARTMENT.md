# Department 1 - SCRIPT

**Mission:** turn a topic into an approved eight-beat script that works on mute (every idea has a hidden truth and a filmable proof move).
**Reads:** nothing (starts from the user's topic). **Writes:** `script_beats.txt`, `brief.json` (approved beats).
**Version:** see `CHANGELOG.md` and `departments.json`.

## What it owns
| File | Role |
| --- | --- |
| `references/script-engine.md` | Idea engine, eight beats, writing rules, self-check |
| `references/locksmith_beats.txt` | The reference script. Read before writing |
| `references/script-model.json` | Measured numbers (words per beat, pace) the checker uses |
| `tools/check_script.py` | PASS/WARN/FAIL: length, hook, beats, motif, rhythm. Exit 2 on FAIL |

## Job, in order
1. Offer 5 topics. Wait for the pick.
2. Give 5 ideas (title, hook line, hidden truth in 2 sentences, proof move, motif number). Five trades, five truths. Drop any idea with no hidden truth or a proof move that cannot be filmed muted. Wait.
3. Write the eight tagged beats, 190-215 words for 58 s (3.6 words/s).
4. `python3 departments/1-script/tools/check_script.py script_beats.txt` - fix every FAIL, read every WARN.
5. Show clean text + word count + run time. Ask "approve, or what to change?". Do not move on without approval.
6. On approval write `brief.json` (format: header of `departments/2-assets/tools/pack.py`).

## Gate (must pass before Assets starts)
- `check_script.py` has no FAIL.
- The user said approve.
- Any real fact (place, law, number) was checked.

## Hand-off contract
`script_beats.txt` = eight lines, `beat: text`, in the order hook, early_days, flip, escalation, contrast, truth, proof, payoff. `brief.json` carries the same beats plus title and the asset needs. Assets and Animation only read these two files. They never edit them.

## Failure triage
| Symptom | Cause | Fix inside this department |
| --- | --- | --- |
| Hook is weak or generic | No tension in the first line | Rewrite the hook against the engine's hook rules; try another motif number |
| Story is flat, no payoff | Hidden truth missing or stated too early | Re-run idea step; move the truth to the `truth` beat |
| Too long / too short for 58 s | Word count off the 3.6 w/s pace | Cut or add inside the beats the checker flags |
| Proof cannot be shown | Proof move is a thought, not an action | Replace with a visible action |
| Voice reads awkwardly | Written for the page, not the ear | Short sentences; read aloud; remove clauses |
| Checker FAIL on beats | A beat tag is missing or out of order | Fix the tags |

**Upgrade rule:** to improve scripts, edit only this folder (new reference scripts, tuned rules, new idea motifs). Re-measure `script-model.json` if you add a reference. Then `python3 studio.py bump script "<note>"`.
