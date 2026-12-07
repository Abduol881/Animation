#!/usr/bin/env python3
"""check_assets - decide whether each Flow image can be used, and say exactly why not.

  python3 departments/2-assets/tools/check_assets.py PROJECT_DIR [--json]

PROJECT_DIR holds assets.json (made by pack.py) and the files the user generated.
For every asset it prints ACCEPT, ACCEPT (with notes), REJECT, MISSING or BLOCKED, the reasons in plain words,
and for a REJECT an `upgraded_prompt` = the original prompt plus the corrections. Everything is also written to
PROJECT_DIR/assets_report.json. Exit code 0 when every asset is accepted, 2 otherwise.

The checks are measurements, not taste: size, aspect ratio, plain backdrop, whether the puppet tool can cut the
character into head/body/arms/legs, whether the emotion sheet has six separate heads, texture tiling and lighting,
prop framing, panorama width. They catch the mechanical failures. Look at the pictures yourself as well.
"""
import json, os, re, shutil, subprocess, sys, tempfile
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
PUPPET = os.path.join(HERE, "puppet.py")
SIX = ["legL", "legR", "armL", "armR", "body", "head"]


class Result:
    def __init__(self): self.rejects = []; self.notes = []
    def reject(self, code, msg, fix): self.rejects.append({"code": code, "problem": msg, "fix": fix})
    def note(self, msg): self.notes.append(msg)


def small(path, side=512):
    im = Image.open(path).convert("RGBA"); im.thumbnail((side, side)); return np.asarray(im)


def border_info(a):
    h, w = a.shape[:2]; b = max(2, int(0.02 * min(h, w)))
    bd = np.concatenate([a[:b].reshape(-1, 4), a[-b:].reshape(-1, 4), a[:, :b].reshape(-1, 4), a[:, -b:].reshape(-1, 4)])
    return (bd[:, 3] < 20).mean(), float(bd[:, :3].astype(float).std(axis=0).mean()), bd[:, :3].astype(float).mean(axis=0)


def object_bbox(a):
    transp, _, mean = border_info(a)
    mask = a[..., 3] > 128 if transp > 0.9 else (np.abs(a[..., :3].astype(float) - mean).sum(axis=2) > 60)
    mask = ndi.binary_opening(mask, iterations=2)
    ys, xs = np.where(mask)
    if len(xs) == 0: return None
    return xs.min(), ys.min(), xs.max(), ys.max(), mask.mean()


def common(path, res, min_side, aspect):
    im = Image.open(path); w, h = im.size
    if min(w, h) < min_side:
        res.reject("too_small", "%dx%d px is too small" % (w, h), "generate at the highest resolution Flow offers (2K), not a preview")
    if aspect:
        a, b = [float(x) for x in aspect.split(":")]; tgt = a / b
        if abs((w / h) / tgt - 1) > 0.18:
            res.reject("wrong_aspect", "aspect %.2f, asked for %s" % (w / h, aspect), "set the aspect ratio to %s (or the closest Flow offers) before generating" % aspect)
    return w, h


def plain_backdrop(a, res, what):
    transp, std, _ = border_info(a)
    if transp <= 0.9 and std > 16:
        res.reject("busy_backdrop", "the backdrop behind the %s is not one plain colour" % what,
                   "ask for a solid uniform light warm-grey backdrop, no environment, no gradient, no floor shadow")
        return False
    return True


def run_puppet(args):
    r = subprocess.run([sys.executable, PUPPET] + args, capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    return r.returncode, (out.splitlines()[-1] if out else "")


def check_character(path, entry, project, res):
    common(path, res, 800, entry["aspect"])
    a = small(path)
    if not plain_backdrop(a, res, "character"): return
    tmp = tempfile.mkdtemp(); rig = os.path.join(tmp, "rig")
    try:
        code, msg = run_puppet(["slice", path, rig])
        if code:
            if "no figure" in msg: res.reject("no_figure", "no figure found", "ONE full-body character, centered, on a plain uniform backdrop")
            elif "thick parts" in msg: res.reject("no_body", "no big head or torso found", "a big round head and a rounded bean-shaped torso with a thick even outline")
            elif "separate head and torso" in msg: res.reject("head_torso", "head and torso run together", "make the head a clearly separate round shape above a bean-shaped torso, with a visible narrow neck")
            else: res.reject("slice_failed", msg, "follow the character template exactly: one full-body figure, plain backdrop, thin stick limbs")
            return
        r = json.load(open(os.path.join(rig, "rig.json")))
        missing = [k for k in SIX if k not in r["order"]]
        if missing:
            res.reject("limbs_missing", "the puppet tool could not find: " + ", ".join(missing),
                       "arms and legs are thin solid black stick lines hanging slightly away from the torso, never touching it or each other; legs slightly apart")
        ratio = r["head"]["diameter"] / max(1, r["layers"]["body"]["box"][2])
        if ratio < 0.85:
            res.reject("head_small", "head is only %.2fx the torso width" % ratio, "a huge round head as wide as the whole torso or wider, on a small bean body (1 to 2 proportion)")
        elif ratio > 1.7:
            res.note("head is %.2fx the torso width: very large, check it looks right" % ratio)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def check_emotions(path, entry, project, res):
    common(path, res, 900, entry["aspect"])
    a = small(path)
    if not plain_backdrop(a, res, "heads"): return
    cid = entry["character"]; src = os.path.join(project, "puppets", cid, "source.png")
    tmp = tempfile.mkdtemp(); rig = os.path.join(tmp, "rig")
    try:
        code, msg = run_puppet(["slice", src, rig])
        if code: res.reject("needs_character", "the character image could not be cut: " + msg, "fix the character first"); return
        code, msg = run_puppet(["faces", path, rig, "--names", ",".join(entry["names"])])
        if code:
            m = re.search(r"found (\d+) heads", msg)
            if m: res.reject("heads_count", "found %s heads, expected 6" % m.group(1),
                             "exactly SIX separate heads in 3 columns x 2 rows with wide empty gaps, nothing touching, no body, no text, no numbers")
            else: res.reject("faces_failed", msg, "six separate heads on a plain backdrop, same size, wide gaps")
            return
        r = json.load(open(os.path.join(rig, "rig.json")))
        d = [f["diameter"] for f in r.get("faces", {}).values()]
        if d and max(d) / max(1, min(d)) > 1.25:
            res.reject("faces_inconsistent", "head sizes differ by %.0f%% between cells" % (100 * (max(d) / min(d) - 1)), "the same head size, hat and line weight in every cell")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def check_texture(path, entry, project, res):
    common(path, res, 512, entry["aspect"])
    im = Image.open(path).convert("L"); im.thumbnail((512, 512)); g = np.asarray(im).astype(float); h, w = g.shape
    if g.std() < 2.5:
        res.reject("too_flat", "the picture is almost one flat colour", "a visible hand-painted pattern across the whole frame"); return
    sh = np.abs(g[:, 0] - g[:, -1]).mean(); ih = max(1e-6, np.abs(g[:, 1:] - g[:, :-1]).mean())
    sv = np.abs(g[0] - g[-1]).mean(); iv = max(1e-6, np.abs(g[1:] - g[:-1]).mean())
    if (sh / ih > 3 and sh > 8) or (sv / iv > 3 and sv > 8):
        res.reject("not_tileable", "the left/right or top/bottom edges do not match, so it will show seams", "a seamless tileable texture: the pattern continues across all four edges, nothing cut off at the border")
    blocks = np.array([[g[i * h // 3:(i + 1) * h // 3, j * w // 3:(j + 1) * w // 3].mean() for j in range(3)] for i in range(3)])
    spread = (blocks.max() - blocks.min()) / max(1, blocks.mean())
    cc = abs(blocks[1, 1] - np.mean([blocks[0, 0], blocks[0, 2], blocks[2, 0], blocks[2, 2]])) / max(1, blocks[1, 1])
    if spread > 0.35 or cc > 0.25:
        res.reject("uneven_light", "one area is lighter or darker than another (vignette or gradient)", "flat even lighting over the whole image, no vignette, no gradient, no cast shadows")


def check_prop(path, entry, project, res):
    common(path, res, 512, entry["aspect"])
    a = small(path)
    transp, std, _ = border_info(a)
    if transp <= 0.9 and std > 16:
        res.reject("no_margin", "no plain backdrop around the object: the backdrop is busy, or the object runs to the frame edge",
                   "the whole object visible with empty space around it on every side, on a plain uniform light grey backdrop")
        return
    bb = object_bbox(a)
    if bb is None: res.reject("empty", "no object found", "show the whole object, large and centered"); return
    x0, y0, x1, y1, _ = bb; h, w = a.shape[:2]
    if x0 <= 0.01 * w or y0 <= 0.01 * h or x1 >= 0.99 * w or y1 >= 0.99 * h:
        res.reject("cropped", "the object touches the frame edge, so part of it may be cut off", "the whole object visible with empty space around it on every side")
    frac = max((x1 - x0) / w, (y1 - y0) / h)
    if frac < 0.35: res.reject("too_small_in_frame", "the object fills only %.0f%% of the frame" % (100 * frac), "make the object large: it should fill about two thirds of the frame")
    cx, cy = (x0 + x1) / 2 / w, (y0 + y1) / 2 / h
    if abs(cx - 0.5) > 0.15 or abs(cy - 0.5) > 0.15: res.note("the object is off-centre")


def check_background(path, entry, project, res):
    w, h = common(path, res, 600, None)
    if w / h < 1.7:
        res.reject("not_wide", "aspect %.2f is not a wide panorama" % (w / h), "choose the widest aspect ratio Flow offers (21:9 if listed) and ask for a wide panorama")
    elif w / h < 2.0:
        res.note("16:9 works, but 21:9 wraps around the set better")
    g = np.asarray(Image.open(path).convert("L").resize((256, 128))).astype(float)
    if g.std() < 6: res.reject("too_flat", "almost one flat colour", "a painted sky with a low horizon and simple distant scenery")


CHECKS = {"character": check_character, "emotions": check_emotions, "texture": check_texture, "prop": check_prop, "background": check_background}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args: sys.exit(__doc__)
    project = args[0]; mf = os.path.join(project, "assets.json")
    if not os.path.isfile(mf): sys.exit("check_assets: no assets.json in " + project)
    man = json.load(open(mf)); status = {}; report = []
    for e in man["assets"]:
        path = os.path.join(project, e["save_as"]); item = {"id": e["id"], "kind": e["kind"], "file": e["save_as"]}
        dep = e.get("depends_on")
        if not os.path.isfile(path):
            item["status"] = "MISSING"; item["message"] = "file not found: " + e["save_as"]
        elif dep and status.get(dep) not in ("ACCEPT", "ACCEPT_NOTES"):
            item["status"] = "BLOCKED"; item["message"] = "fix %s first: this sheet has to match the accepted character" % dep
        else:
            res = Result()
            try: CHECKS[e["kind"]](path, e, project, res)
            except Exception as ex: res.reject("unreadable", "could not read the image: %s" % ex, "save it again as a normal PNG or JPG")
            if res.rejects:
                item["status"] = "REJECT"; item["reasons"] = res.rejects
                item["upgraded_prompt"] = e["prompt"] + "\n\nCORRECTIONS FROM THE LAST ATTEMPT (follow strictly): " + " ".join(r["fix"][0].upper() + r["fix"][1:] + "." for r in res.rejects)
                item["settings"] = {"model": e["model"], "aspect": e["aspect"], "attach": e.get("attach", [])}
            else:
                item["status"] = "ACCEPT_NOTES" if res.notes else "ACCEPT"
            if res.notes: item["notes"] = res.notes
        status[e["id"]] = item["status"]; report.append(item)
    json.dump({"all_accepted": all(s in ("ACCEPT", "ACCEPT_NOTES") for s in status.values()), "assets": report},
              open(os.path.join(project, "assets_report.json"), "w"), indent=1)
    if "--json" in sys.argv: print(json.dumps(report, indent=1))
    else:
        for it in report:
            line = "%-26s %s" % (it["id"], it["status"].replace("_NOTES", " (with notes)"))
            if it.get("message"): line += " - " + it["message"]
            print(line)
            for r in it.get("reasons", []): print("    problem: %s\n    fix: %s" % (r["problem"], r["fix"]))
            for n in it.get("notes", []): print("    note: " + n)
    bad = [i for i in report if i["status"] not in ("ACCEPT", "ACCEPT_NOTES")]
    print("ALL ASSETS ACCEPTED" if not bad else "%d of %d assets need work" % (len(bad), len(report)))
    sys.exit(0 if not bad else 2)


if __name__ == "__main__":
    main()
