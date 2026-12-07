#!/usr/bin/env python3
"""pack - build the project zip the user takes to Flow AI.

  python3 departments/2-assets/tools/pack.py brief.json OUT_DIR

brief.json (the agent writes it after the user approves the script):
{
  "title": "The Rat Tail Bounty",
  "slug": "rat-tail-bounty",
  "language": "English (US)",
  "beats": [{"beat": "hook", "text": "..."}, ... the 8 beats of departments/1-script/references/script-engine.md],
  "script": "plain text instead of beats (skips the script check)",
  "target_seconds": [53, 63],                       optional (default: the reference length, 58 s)
  "pace_wps": 3.6,                                  optional (words per second, measured on the reference)
  "characters": [{"id": "official",
                  "who": "a French colonial official: white pith helmet, white suit, curled moustache; default expression smug",
                  "neutral": "smug, one eyebrow slightly raised",
                  "emotions": [["happy","wide open smile"], ... six pairs]}],   emotions optional
  "textures":   [{"name": "cobble", "surface": "rounded warm grey-beige cobblestones ..."}],
  "props":      [{"name": "cart", "object": "a wooden market cart with two big wheels"}],
  "background": {"name": "town", "sky": "warm hazy morning sky", "distant": "a hazy colonial town and hills"}
}

It writes OUT_DIR/<slug>-project.zip containing:
  START_HERE.md       what the user does, in order
  VO_script.txt       the text for the voice-over
  VO_settings.md      language, pace, length and the file name to save
  flow_prompts.md     every Flow asset: settings, reference to attach, prompt, file name
  assets.json         the manifest check_assets.py reads (do not edit)
  state.json          where the project is in the session
  audio/script.txt    the same script, where the stage expects it
  puppets/ textures/ props/ bg/ audio/   empty folders to drop the files into
"""
import json, os, re, shutil, subprocess, sys, tempfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))

MODEL = "Nano Banana Pro"
DEFAULT_EMOTIONS = [("happy", "wide open smile"),
                    ("nervous", "sweat drop, wobbly mouth, worried eyebrows"),
                    ("shocked", "huge round eyes, open mouth"),
                    ("shouting", "wide open mouth, angry eyebrows"),
                    ("confused", "one eyebrow raised, small squiggle mouth")]

# Fixed wording from references/prompts.md. Only the {fields} change from one asset to the next.
T_CHARACTER = ("2D cartoon doodle character: a big round off-white head about as wide as the body, with a soft grey cel-shadow on one side, tiny solid black dot eyes, thick expressive black eyebrows, tiny simple line mouth, no nose, no ears; thick uniform black outline. Body is a soft rounded bean-shaped torso covered by simple flat-colored clothing with one soft shadow tone; arms are thin solid black stick lines ending in small round black dot hands, hanging relaxed at the sides slightly away from the torso; legs are two thin solid black stick lines with no trousers, no feet and no shoes drawn, coming straight out of the bottom of the torso, slightly apart. Clean vector lines, flat colors, no texture. Character asset: ONE character, full body, standing, front view, centered, whole figure visible from the top of the head to the tips of the stick legs, on a solid uniform light warm-grey backdrop; sharp focus everywhere, no environment, no fog, no blur, no gradient, no shadow on the floor. Character: {who}. No text, no labels, no captions, no extra characters, no color swatches.")
T_EMOTIONS = ("Emotion sheet for the exact same character as the reference image: SIX separate heads of this character (head with its hat only, cut off at the neck, no body, no shoulders), arranged in a clean grid of 3 columns and 2 rows with wide empty gaps between the heads so no two heads touch. Exact same art style, same line weight, same colors, same head size and hat in every cell, front view. Expressions, left to right, top row then bottom row: {expr}. Solid uniform light warm-grey backdrop, no shadows on the backdrop, no text, no labels, no numbers, no frames, no grid lines.")
T_TEXTURE = ("Seamless tileable texture, flat straight-on view, hand-painted comic style: {surface}, flat even lighting, no perspective, no cast shadows, no vignette, no objects, the pattern fills the whole frame edge to edge. Dark lines are plum-dark (#271925), not pure black.")
T_PROP = ("One stylized cartoon prop for a 2D animated scene: {object}. Thick uniform plum-black outline, flat colours with one soft shadow tone, three-quarter view from slightly above, the whole object visible and centered with empty space around it, on a plain uniform light grey backdrop. No ground shadow, no people, no text, no other objects.")
T_BACKGROUND = ("Flat 2D painted backdrop for a cartoon, wide panorama: {sky}, and along a low horizon in the bottom quarter {distant}, simple flat shapes, soft muted colours, gentle atmospheric haze, no people, no animals, no text, nothing in the foreground.")


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "project"


def build_assets(brief):
    A = []
    for c in brief.get("characters", []):
        cid = c["id"]
        A.append({"id": f"{cid}-character", "kind": "character", "character": cid,
                  "save_as": f"puppets/{cid}/source.png", "aspect": "2:3", "model": MODEL, "attach": [],
                  "prompt": T_CHARACTER.format(who=c["who"]),
                  "accept_if": ["one character, full body, front view", "round head about as wide as the torso",
                                "thin stick arms and legs, slightly apart from the body", "plain uniform backdrop, no floor shadow, no text"]})
        emo = [tuple(e) for e in c.get("emotions", [])] or DEFAULT_EMOTIONS + [("neutral", c.get("neutral", "the character's default look"))]
        if len(emo) != 6:
            sys.exit("pack: each character needs exactly six emotions (got %d for %s)" % (len(emo), cid))
        expr = "; ".join("%d) %s, %s" % (i + 1, n, d) for i, (n, d) in enumerate(emo))
        A.append({"id": f"{cid}-emotions", "kind": "emotions", "character": cid,
                  "save_as": f"puppets/{cid}/emotions.png", "aspect": "3:2", "model": MODEL,
                  "attach": [f"puppets/{cid}/source.png (the accepted character image)"], "depends_on": f"{cid}-character",
                  "names": [n for n, _ in emo], "prompt": T_EMOTIONS.format(expr=expr),
                  "accept_if": ["exactly six separate heads in 3 columns x 2 rows", "wide gaps, no head touches another",
                                "same head size and style in every cell", "no body, no text, no grid lines"]})
    for t in brief.get("textures", []):
        A.append({"id": f"texture-{t['name']}", "kind": "texture", "save_as": f"textures/{t['name']}.png", "aspect": "1:1", "model": MODEL,
                  "attach": [], "prompt": T_TEXTURE.format(surface=t["surface"]),
                  "accept_if": ["flat edge-to-edge pattern", "no perspective, no objects, no vignette", "left and right edges match, top and bottom edges match"]})
    for p in brief.get("props", []):
        A.append({"id": f"prop-{p['name']}", "kind": "prop", "save_as": f"props/{p['name']}.png", "aspect": "1:1", "model": MODEL,
                  "attach": [], "prompt": T_PROP.format(object=p["object"]),
                  "accept_if": ["the whole object visible and centered", "plain uniform backdrop", "no ground shadow, no people, no text"]})
    b = brief.get("background")
    if b:
        A.append({"id": f"background-{b['name']}", "kind": "background", "save_as": f"bg/{b['name']}.png", "aspect": "21:9", "model": MODEL,
                  "attach": [], "prompt": T_BACKGROUND.format(sky=b["sky"], distant=b["distant"]),
                  "accept_if": ["wide panorama", "horizon low, empty foreground", "no people, no animals, no text"]})
    return A


def words(s):
    return len(re.findall(r"\b[\w'’-]+\b", s))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    brief = json.load(open(sys.argv[1])); out_dir = sys.argv[2]
    title = brief["title"]; slug = brief.get("slug") or slugify(title)
    lo, hi = brief.get("target_seconds", [53, 63]); pace = brief.get("pace_wps", 3.6)
    beats = brief.get("beats")
    if beats:
        order = [b["beat"] for b in beats]
        bf = os.path.join(tempfile.mkdtemp(), "script_beats.txt")
        open(bf, "w").write("\n".join("[%s] %s" % (b["beat"], b["text"].strip()) for b in beats) + "\n")
        r = subprocess.run([sys.executable, os.path.join(HERE, "..", "..", "1-script", "tools", "check_script.py"), bf, "--seconds", str((lo + hi) / 2)], capture_output=True, text=True)
        if r.returncode:
            sys.exit("pack: the script does not pass check_script.py. Fix it first:\n" + r.stdout)
        script = "\n\n".join(b["text"].strip() for b in beats); beats_txt = open(bf).read()
    elif brief.get("script"):
        script = brief["script"].strip(); beats_txt = None
    else:
        sys.exit("pack: the brief needs \"beats\" (or plain \"script\")")
    lang = brief.get("language", "English (US)"); n = words(script)
    assets = build_assets(brief)
    root = os.path.join(tempfile.mkdtemp(), slug); os.makedirs(root)
    for d in ("puppets", "textures", "props", "bg", "audio"):
        os.makedirs(os.path.join(root, d)); open(os.path.join(root, d, ".keep"), "w").close()
    for c in brief.get("characters", []):
        os.makedirs(os.path.join(root, "puppets", c["id"]), exist_ok=True)
        open(os.path.join(root, "puppets", c["id"], ".keep"), "w").close()

    open(os.path.join(root, "VO_script.txt"), "w").write(script + "\n")
    open(os.path.join(root, "audio", "script.txt"), "w").write(script + "\n")
    if beats_txt: open(os.path.join(root, "script_beats.txt"), "w").write(beats_txt)
    est = n / pace
    open(os.path.join(root, "VO_settings.md"), "w").write(f"""# Voice-over settings: {title}

- **Text:** `VO_script.txt` (read it exactly, no added intro or outro)
- **Language / accent:** {lang}
- **Length of the script:** {n} words, about {est:.0f} seconds at the target pace
- **Target pace:** about {pace:g} words per second: a conversational, grounded storyteller, brisk but never rushed, slightly deadpan. Leave a very short beat of silence before the twist lines, none between ordinary sentences
- **Target length of the recording:** {lo} to {hi} seconds. A little over or under is fine: the AI will speed it up or slow it down to fit
- **No music, no sound effects** in the voice file
- **Save as:** `audio/voice.mp3` (mp3, wav or m4a all work; keep the name `voice`)
- **ElevenLabs (Text to Speech):** newest expressive model (v3, else Multilingual v2); Stability 40-50, Similarity 75, Style 10-20, Speaker boost on, Speed 1.0 (use the Speed slider 0.9-1.1 before rewriting). Generate the whole script in one pass. Same voice for every video. Music: instrumental, `audio/music.mp3`.
""")
    lines = [f"# Flow prompts: {title}\n",
             f"Open Flow (labs.google/flow) > Create Image. Model: **{MODEL}**. Do the assets in this order. For each one: set the aspect ratio shown (if the exact ratio is not offered, take the closest), paste the prompt, generate, download, save under the file name shown.\n",
             "Generate 2 to 4 options per asset, keep the best one and save only that one under the file name shown.\n"]
    for i, a in enumerate(assets, 1):
        lines += [f"\n## {i}. {a['id']}\n", f"- **Save as:** `{a['save_as']}`", f"- **Aspect ratio:** {a['aspect']}",
                  f"- **Model:** {a['model']}"]
        if a["attach"]:
            lines.append("- **Attach as reference image:** " + "; ".join(a["attach"]))
        lines += ["- **Accept it if:** " + "; ".join(a["accept_if"]), "", "```", a["prompt"], "```"]
    open(os.path.join(root, "flow_prompts.md"), "w").write("\n".join(lines) + "\n")

    json.dump({"title": title, "slug": slug, "language": lang, "target_seconds": [lo, hi], "pace_wps": pace, "script_words": n, "assets": assets},
              open(os.path.join(root, "assets.json"), "w"), indent=1)
    json.dump({"stage": "awaiting_assets_and_voice", "title": title, "slug": slug}, open(os.path.join(root, "state.json"), "w"), indent=1)
    open(os.path.join(root, "START_HERE.md"), "w").write(f"""# {title}: your part

1. **Assets (Flow).** Open `flow_prompts.md`. Do the {len(assets)} assets in order and save each file with the exact name shown, inside this folder (`puppets/`, `textures/`, `props/`, `bg/`).
2. **Voice-over.** Read `VO_settings.md`, make the recording from `VO_script.txt` (your own voice or any text-to-speech tool) and save it as `audio/voice.mp3`.
3. **Send it back.** Zip this whole folder (or upload the files) and give it to the AI.

The AI checks every file. It tells you which ones are not accepted and why, with a new improved prompt for each. If the voice is a little long or short, the AI adjusts its speed to fit. When everything is accepted, it builds the video and renders the full MP4.
""")

    os.makedirs(out_dir, exist_ok=True)
    zp = os.path.join(out_dir, f"{slug}-project.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for dp, _, fs in os.walk(root):
            for f in fs:
                full = os.path.join(dp, f); z.write(full, os.path.join(slug, os.path.relpath(full, root)))
    print("wrote", zp, "| assets:", len(assets), "| script words:", n, "| about %.0f s" % est)


if __name__ == "__main__":
    main()
