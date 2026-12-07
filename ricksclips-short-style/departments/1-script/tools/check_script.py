#!/usr/bin/env python3
"""check_script - measure a script against the locksmith reference before the user sees it.

  python3 departments/1-script/tools/check_script.py script_beats.txt [--seconds 58]
  python3 departments/1-script/tools/check_script.py brief.json       [--seconds 58]     (uses its "beats" list)

The script is eight tagged beats, one per line, in this order (see departments/1-script/references/script-engine.md):
  [hook] [early_days] [flip] [escalation] [contrast] [truth] [proof] [payoff]

FAIL = fix it before showing the script. WARN = read it, fix it unless you have a reason. Exit code 2 on any FAIL.
The numbers come from departments/1-script/references/script-model.json (measured on the reference). The checker measures structure,
pace and rhythm. It cannot tell whether the joke is funny.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = json.load(open(os.path.join(HERE, "..", "references", "script-model.json")))
ORDER = ["hook", "early_days", "flip", "escalation", "contrast", "truth", "proof", "payoff"]
WPS = MODEL["wps"]; REF_SECONDS = MODEL["duration_s"]
SPEECH = r"\b(tells?|told|calls?|called|says?|said|asks?|asked|writes?|wrote|complains?|complained|shouts?|shouted|yells?|yelled|posts?|posted|mutters?|muttered|comments?)\b"
NUMBER = r"\b\d+(?:[.,]\d+)?\b|\bhalf an? (?:hour|minute|second|day|year)\b|\b(?:twice|double|triple|dozen|hundred|thousand|million)\b"


def W(s): return len(re.findall(r"[\w'’]+(?:-[\w'’]+)*", s))
def sentences(t): return [s for s in re.split(r"(?<=[.?!])\s+", t.strip()) if s]


def load(path):
    if path.endswith(".json"):
        b = json.load(open(path))["beats"]
        return [(x["beat"], x["text"].strip()) for x in b]
    beats = []
    for line in open(path, encoding="utf-8"):
        m = re.match(r"\s*\[(\w+)\]\s*(.*\S)\s*$", line)
        if m: beats.append((m.group(1).lower(), m.group(2)))
    return beats


class Report:
    def __init__(self): self.rows = []
    def add(self, level, name, msg): self.rows.append((level, name, msg))
    def ok(self, name, msg): self.add("PASS", name, msg)
    def warn(self, name, msg): self.add("WARN", name, msg)
    def fail(self, name, msg): self.add("FAIL", name, msg)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--") and not re.fullmatch(r"[\d.]+", a)]
    if not args: sys.exit(__doc__)
    seconds = float(sys.argv[sys.argv.index("--seconds") + 1]) if "--seconds" in sys.argv else REF_SECONDS
    beats = load(args[0]); R = Report(); names = [n for n, _ in beats]; T = dict(beats)
    scale = seconds / REF_SECONDS

    # 1. beats present, in order
    if names != ORDER:
        missing = [b for b in ORDER if b not in names]; extra = [b for b in names if b not in ORDER]
        R.fail("beats", "need exactly these beats in this order: %s. Missing: %s. Unknown: %s. Got: %s" % (", ".join(ORDER), missing or "none", extra or "none", names))
        report(R); return
    R.ok("beats", "all 8 beats, in order")
    full = " ".join(T[n] for n in ORDER); sents = [s for n in ORDER for s in sentences(T[n])]
    total = W(full)

    # 2. length / pace
    lo, hi = seconds * WPS * 0.88, seconds * WPS * 1.12
    msg = "%d words = about %.0f s at the reference pace of %.1f words/s (target %d to %d for %g s)" % (total, total / WPS, WPS, lo, hi, seconds)
    (R.ok if lo <= total <= hi else R.fail)("length", msg + ("" if lo <= total <= hi else (": cut %d words" % (total - hi) if total > hi else ": add %d words" % (lo - total))))

    # 3. beat shares against the reference
    for n in ORDER:
        share = W(T[n]) / total; ref = MODEL["beats"][n]["word_share"]; ratio = share / ref
        if ratio > 2.2 or ratio < 0.4: R.fail("share:" + n, "%s is %.0f%% of the script, the reference gives it %.0f%%" % (n, 100 * share, 100 * ref))
        elif ratio > 1.6 or ratio < 0.6: R.warn("share:" + n, "%s is %.0f%% of the script, the reference gives it %.0f%%" % (n, 100 * share, 100 * ref))
    if not any(r[1].startswith("share:") for r in R.rows): R.ok("shares", "every beat is close to the reference proportions")

    # 4. hook
    hs = sentences(T["hook"])
    if len(hs) != 1 or hs[0].endswith("?") or W(hs[0]) > 18:
        R.fail("hook", "the hook must be ONE statement of 18 words or fewer, not a question (it is %d sentence(s), %d words)" % (len(hs), W(T["hook"])))
    elif not re.search(r"\bso\b.*\bthat\b|\bstopped\b|\bnever\b|\bno ?one\b|\bnobody\b|\btoo\b|\bbut\b|\byet\b|\bmore\b.*\bless\b|\beven though\b|\bwhy\b", T["hook"], re.I):
        R.warn("hook", "%d words, but is it a contradiction? The reference: someone got so good that people stopped paying" % W(T["hook"]))
    else: R.ok("hook", "%d words, one statement, contains a contradiction" % W(T["hook"]))

    # 5. narrator markers
    ys = full.count("You see,")
    if ys == 0 or "You see," not in T["truth"]: R.fail("you-see", 'the truth beat must open the rule with "You see," (found %d in the script, reference has 2)' % ys)
    elif ys > 3: R.warn("you-see", '"You see," appears %d times, the reference has 2' % ys)
    else: R.ok("you-see", '"You see," x%d, including the truth beat' % ys)
    (R.ok if "Meanwhile," in T["contrast"] else R.fail)("meanwhile", 'the contrast beat starts with "Meanwhile," and rewards the worse performer' if "Meanwhile," in T["contrast"] else 'the contrast beat needs "Meanwhile," and a worse performer who is rewarded')
    (R.ok if re.match(r"(But|Until|Then|Years later|After)\b", T["flip"]) else R.warn)("flip", "the flip opens with a turn" if re.match(r"(But|Until|Then|Years later|After)\b", T["flip"]) else 'open the flip with a turn: "But after N years,"')

    # 6. numbers and the motif
    nums = re.findall(NUMBER, full, re.I); need = max(4, round(0.12 * seconds))
    (R.ok if len(nums) >= need else R.fail)("numbers", "%d number mentions (reference has %d, need at least %d for %g s)" % (len(nums), MODEL["numbers"], need, seconds))
    toks = [t.lower() for t in nums]; motif = max(set(toks), key=toks.count) if toks else None
    if not motif or toks.count(motif) < 3: R.fail("motif", "no motif number: one number should return at least 3 times (the reference repeats 10 seconds 4 times)")
    elif not re.search(re.escape(motif), T["payoff"], re.I): R.warn("motif", 'the motif "%s" appears %d times but not in the payoff line' % (motif, toks.count(motif)))
    else: R.ok("motif", 'motif "%s" appears %d times and ends the script' % (motif, toks.count(motif)))

    # 7. questions
    q = sum(s.endswith("?") for s in sents)
    if "?" not in T["truth"]: R.fail("question", 'the truth beat must start with the audience\'s question ("Wait, why would anyone ...?")')
    elif q < 2: R.fail("question", "%d question(s); the reference has 3 (a numeric burst in the flip, the audience question in the truth beat)" % q)
    else: R.ok("question", "%d questions, one in the truth beat" % q)

    # 8. truth beat
    ts = sentences(T["truth"]); short = sum(W(s) <= 10 for s in ts)
    rule = re.search(r"\b(don[’']t|doesn[’']t|never|aren[’']t|isn[’']t)\b[^.?!]*[.?!]\s+(They|It|We|People)\b", T["truth"])
    if short < 3: R.fail("truth", "the truth beat needs at least 3 short sentences (10 words or fewer); it has %d" % short)
    elif not rule: R.warn("truth", 'state the rule as two plain sentences: "People don\'t ___. They ___."')
    else: R.ok("truth", "question, then the rule in plain short sentences")

    # 9. escalation: two reactions
    sp = sum(bool(re.search(SPEECH, s, re.I)) for s in sentences(T["escalation"]))
    (R.ok if sp >= 2 else R.fail)("escalation", "%d reaction sentences" % sp + ("" if sp >= 2 else " : the escalation needs two reactions, one personal and one public, one sentence each"))

    # 10. sentence rhythm
    sl = [W(s) for s in sents]; mean = sum(sl) / len(sl); sh = sum(x <= 5 for x in sl)
    if max(sl) > 26: R.fail("rhythm", "a sentence has %d words; the longest in the reference has %d. Split it" % (max(sl), MODEL["sentence_max"]))
    elif sh < max(2, round(3 * scale)): R.fail("rhythm", "only %d sentences of 5 words or fewer; the reference has 3 in a burst after a long sentence" % sh)
    elif not 7.5 <= mean <= 13.5: R.warn("rhythm", "mean sentence length %.1f words (reference %.1f)" % (mean, MODEL["sentence_mean"]))
    else: R.ok("rhythm", "mean %.1f words, longest %d, %d short sentences" % (mean, max(sl), sh))

    # 11. payoff
    pw = W(T["payoff"])
    (R.ok if pw <= 14 else R.fail)("payoff", "%d words" % pw + ("" if pw <= 14 else ": the last line is one short sentence (reference: 9 words)"))
    report(R)


def report(R):
    for level, name, msg in R.rows: print("%-4s  %-12s %s" % (level, name, msg))
    f = sum(r[0] == "FAIL" for r in R.rows); w = sum(r[0] == "WARN" for r in R.rows)
    print("SCRIPT OK" + (" (%d warning(s))" % w if w else "") if not f else "%d FAIL(s), %d WARN(s): fix the FAILs and run it again" % (f, w))
    sys.exit(0 if not f else 2)


if __name__ == "__main__":
    main()
