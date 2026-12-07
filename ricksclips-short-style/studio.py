#!/usr/bin/env python3
"""studio - one front door for the four departments.

  python3 studio.py status                 departments, versions, what each owns
  python3 studio.py doctor                 check every owned file exists and the contracts are intact
  python3 studio.py gate <dept> <project>  run ONE department's quality gate (script|assets|animation|render)
  python3 studio.py triage "<symptom>"     which department to fix (ranked), from words in the complaint
  python3 studio.py bump <dept> "<note>"   patch-bump one department's version and log it in its CHANGELOG.md

A fault is fixed inside the department that owns it. Nothing outside it changes, so the other
departments keep their version and their approved output.
"""
import json, os, re, subprocess, sys, datetime
ROOT = os.path.dirname(os.path.abspath(__file__))
REG_P = os.path.join(ROOT, "departments.json")
REG = json.load(open(REG_P))
D = REG["departments"]

def die(m): print(m, file=sys.stderr); sys.exit(1)
def dept(n):
    if n not in D: die(f"unknown department '{n}'. One of: {', '.join(D)}")
    return D[n]

def status():
    print(f"{REG['studio']} v{REG['version']}  pipeline: {' -> '.join(REG['pipeline'])}")
    for n in REG["pipeline"]:
        d = D[n]; print(f"\n[{n}] v{d['version']}  {d['dir']}\n  {d['mission']}\n  reads: {', '.join(d['reads']) or '-'}   writes: {', '.join(d['writes'])}")

def doctor():
    bad = 0
    for n, d in D.items():
        base = os.path.join(ROOT, d["dir"])
        for f in ["DEPARTMENT.md", "CHANGELOG.md"] + d["owns"]:
            if not os.path.exists(os.path.join(base, f)): print(f"MISSING  {n}: {d['dir']}/{f}"); bad += 1
    for f in ["SKILL.md", "CONTRACTS.md", "TRIAGE.md", "shared/setup.sh", "examples/demo/short.json"]:
        if not os.path.exists(os.path.join(ROOT, f)): print(f"MISSING  {f}"); bad += 1
    # version in registry must match the department's CHANGELOG head
    for n, d in D.items():
        cl = open(os.path.join(ROOT, d["dir"], "CHANGELOG.md")).read() if os.path.exists(os.path.join(ROOT, d["dir"], "CHANGELOG.md")) else ""
        m = re.search(r"^## v(\d+\.\d+\.\d+)", cl, re.M)
        if not m or m.group(1) != d["version"]: print(f"VERSION  {n}: registry v{d['version']} vs CHANGELOG v{m.group(1) if m else '?'}"); bad += 1
    print("DOCTOR OK" if not bad else f"DOCTOR: {bad} problem(s)"); sys.exit(2 if bad else 0)

def gate(n, project):
    d = dept(n); project = os.path.abspath(project)
    cmd = d["gate"].replace("{project}", project)
    print(f"[{n} gate] {cmd}")
    sys.exit(subprocess.call(cmd, shell=True, cwd=ROOT))

def triage(text):
    t = text.lower(); scores = []
    for n, d in D.items():
        s = sum(2 if " " in k and k in t else 1 for k in d["symptoms"] if k in t)
        scores.append((s, n))
    scores.sort(reverse=True)
    if scores[0][0] == 0: print("No keyword match. Read TRIAGE.md and decide by the artifact that is wrong (script text / an image or sound file / short.json / the MP4)."); return
    for s, n in scores:
        if s: print(f"{n:10s} score {s}  -> read {D[n]['dir']}/DEPARTMENT.md (section: Failure triage)")

def bump(n, note):
    d = dept(n); a, b, c = map(int, d["version"].split(".")); d["version"] = f"{a}.{b}.{c+1}"
    open(REG_P, "w").write(json.dumps(REG, indent=2) + "\n")
    p = os.path.join(ROOT, d["dir"], "CHANGELOG.md"); s = open(p).read()
    head, _, rest = s.partition("\n## ")
    entry = f"\n## v{d['version']} - {datetime.date.today()}\n- {note}\n"
    open(p, "w").write(head + entry + ("\n## " + rest if rest else ""))
    print(f"{n} -> v{d['version']}. Other departments unchanged.")

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    c = a[0]
    if c == "status": status()
    elif c == "doctor": doctor()
    elif c == "gate" and len(a) == 3: gate(a[1], a[2])
    elif c == "triage" and len(a) >= 2: triage(" ".join(a[1:]))
    elif c == "bump" and len(a) >= 3: bump(a[1], " ".join(a[2:]))
    else: print(__doc__)
