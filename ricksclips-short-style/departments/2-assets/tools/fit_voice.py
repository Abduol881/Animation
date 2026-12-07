#!/usr/bin/env python3
"""fit_voice - make the voice-over fit the Short.

  python3 departments/2-assets/tools/fit_voice.py PROJECT_DIR [--min 53] [--max 63]

Reads PROJECT_DIR/audio/voice.(mp3|wav|m4a) and audio/script.txt. The video is as long as the voice track, so the
voice has to land inside the Short's window (default: the target_seconds in the project's assets.json, 53 to 63 s).

  - inside the window            -> keep it as it is
  - a bit too long or too short  -> change the speed with ffmpeg atempo (pitch stays the same), up to x0.85 to x1.25
  - too far off for a speed fix  -> REJECT, with the number of words to cut or add, or the delivery to ask for
  - leading or trailing silence  -> trimmed; pauses longer than 0.7 s inside are reported

The original is kept as audio/voice_original.<ext>; the fitted file is audio/voice.mp3, so short.json does not change.
Then it rebuilds audio/words.json (word timings) with shortkit.py. Prints one JSON line starting with RESULT.
Exit code 0 = usable, 2 = regenerate the voice.
"""
import json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LO_F, HI_F = 0.85, 1.25          # the speed range that still sounds natural
WPS_TARGET = 3.6                  # the reference pace; the project manifest can override it


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def duration(p):
    r = sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p])
    return float(r.stdout.strip())


def md5(p):
    import hashlib
    return hashlib.md5(open(p, 'rb').read()).hexdigest()


def arg(name, default):
    return float(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def done(ok, **kw):
    print("RESULT " + json.dumps(dict(ok=ok, **kw))); sys.exit(0 if ok else 2)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--") and not re.fullmatch(r"[\d.]+", a)]
    if not args: sys.exit(__doc__)
    project = args[0]
    mf = os.path.join(project, "assets.json"); man = json.load(open(mf)) if os.path.isfile(mf) else {}
    lo, hi = man.get("target_seconds", [53, 63]); lo = arg("--min", lo); hi = arg("--max", hi)
    pace = man.get("pace_wps", WPS_TARGET)
    ad = os.path.join(project, "audio")
    src = next((os.path.join(ad, "voice" + e) for e in (".mp3", ".wav", ".m4a") if os.path.isfile(os.path.join(ad, "voice" + e))), None)
    if not src: done(False, status="MISSING", message="no audio/voice.mp3 (or .wav / .m4a) in the project")
    script_p = os.path.join(ad, "script.txt")
    n = len(re.findall(r"\b[\w'’-]+\b", open(script_p).read())) if os.path.isfile(script_p) else 0
    ext = os.path.splitext(src)[1]
    orig = os.path.join(ad, "voice_original" + ext)
    stamp = os.path.join(ad, ".voice_fit.json")
    ours = False                                               # is voice.mp3 the file this tool wrote last time?
    if os.path.isfile(stamp) and os.path.isfile(src):
        ours = json.load(open(stamp)).get("md5") == md5(src)
    if not ours or not os.path.isfile(orig):
        for old in [f for f in os.listdir(ad) if f.startswith("voice_original")]: os.remove(os.path.join(ad, old))
        shutil.copy(src, orig)                                 # a new upload: keep it untouched as the original
    work = orig                                                # every run starts from the original

    d0 = duration(work); notes = []
    # 1. trim silence at both ends (keeps pauses inside)
    trimmed = os.path.join(ad, "_trim.wav")
    # trim the start, then reverse and trim the start again (= the end), then reverse back. Pauses inside stay untouched.
    af = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.12:detection=peak,areverse,"
          "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.35:detection=peak,areverse")
    r = sh(["ffmpeg", "-v", "error", "-y", "-i", work, "-af", af, trimmed])
    work_trim, d1 = work, d0
    if r.returncode == 0 and os.path.isfile(trimmed):
        dt = duration(trimmed)
        if dt >= 0.8 * d0:                                     # sanity: never accept a trim that removes a big part of the voice
            work_trim, d1 = trimmed, dt
            if d0 - d1 > 0.3: notes.append("trimmed %.1f s of silence from the ends" % (d0 - d1))
        else:
            notes.append("silence trim would remove %.0f%% of the voice, so it was skipped" % (100 * (1 - dt / d0)))
    # 2. long pauses inside
    sd = sh(["ffmpeg", "-i", work_trim, "-af", "silencedetect=noise=-38dB:d=0.7", "-f", "null", "-"]).stderr
    pauses = [float(x) for x in re.findall(r"silence_duration: ([\d.]+)", sd)]
    pauses = [p for p in pauses if p < d1 - 0.5]               # ignore the trailing tail
    if pauses: notes.append("%d pause(s) longer than 0.7 s inside the voice (longest %.1f s): the style wants no dead air" % (len(pauses), max(pauses)))

    wps = n / d1 if n else 0
    info = dict(original_seconds=round(d0, 2), trimmed_seconds=round(d1, 2), script_words=n, words_per_second=round(wps, 2), window=[lo, hi])

    # 3a. a recording that cannot be this script (wrong file, cut short, other script) is not a speed problem
    if n and (wps > 7.0 or wps < 1.6):
        os.path.exists(trimmed) and os.remove(trimmed)
        done(False, status="REJECT", message="The recording is %.0f s but the script has %d words, which is %.1f words a second (a person speaks at about %.1f). It is probably the wrong file, a partial recording, or a different script. Send the full recording of this script." % (d1, n, wps, pace), **info)

    # 3b. decide the speed
    if lo <= d1 <= hi: factor = 1.0
    else:
        target = hi - 1 if d1 > hi else lo + 1                 # land one second inside the window
        factor = d1 / target
    if factor < LO_F or factor > HI_F:
        tgt_mid = (lo + hi) / 2
        change = round((tgt_mid - d1) * (wps or pace))
        if d1 > hi:
            msg = "The voice is %.0f s, the Short must be %g to %g s. That needs x%.2f speed, which sounds unnatural. Either cut about %d words from the script, or generate it again at a faster, punchier pace." % (d1, lo, hi, factor, abs(change))
        else:
            msg = "The voice is %.0f s, the Short must be %g to %g s. That needs x%.2f speed, which sounds unnatural. Either add about %d words to the script, or generate it again at a slower pace without dead air." % (d1, lo, hi, factor, abs(change))
        os.path.exists(trimmed) and os.remove(trimmed)
        done(False, status="REJECT", message=msg, speed_needed=round(factor, 3), **info)

    out = os.path.join(ad, "voice.mp3")
    filt = "atempo=%.4f" % factor if abs(factor - 1) > 0.005 else "anull"
    r = sh(["ffmpeg", "-v", "error", "-y", "-i", work_trim, "-filter:a", filt, "-c:a", "libmp3lame", "-q:a", "2", out])
    os.path.exists(trimmed) and os.remove(trimmed)
    if r.returncode: done(False, status="ERROR", message="ffmpeg failed: " + r.stderr[-300:], **info)
    if os.path.abspath(src) != os.path.abspath(out) and os.path.isfile(src) and src != orig: os.remove(src)
    dn = duration(out)
    json.dump({"md5": md5(out)}, open(stamp, "w"))
    if abs(factor - 1) > 0.005:
        notes.append("changed the speed to x%.2f (%s) to fit: %.1f s -> %.1f s" % (factor, "faster" if factor > 1 else "slower", d1, dn))

    # 4. word timings
    wj = os.path.join(ad, "words.json"); words_ok = False
    if os.path.isfile(script_p):
        r = sh([sys.executable, os.path.join(HERE, "..", "..", "3-animation", "tools", "shortkit.py"), "words", out, script_p, "-o", wj])
        words_ok = r.returncode == 0 and os.path.isfile(wj)
        if not words_ok: notes.append("word timings failed: " + (r.stderr or r.stdout)[-200:])
    else:
        notes.append("no audio/script.txt, so no word timings (captions need it)")
    info.update(final_seconds=round(dn, 2), speed_factor=round(factor, 3), words_json=words_ok)
    done(True, status="ACCEPT", notes=notes, **info)


if __name__ == "__main__":
    main()
