# Audio desk: ElevenLabs voice and music

No connector here: write the settings for the user, they generate in ElevenLabs and save the file.

## Voice (ElevenLabs, Text to Speech)
- Input text: `audio/script.txt` exactly (the VO script from `pack.py`). No stage directions, no beat tags.
- Model: the newest multilingual/expressive model offered (v3 if listed; otherwise Multilingual v2).
- Voice: conversational, grounded male or female storyteller, slightly deadpan. Pick one voice and reuse it for the whole channel.
- Settings starting point: Stability 40-50 (lower = more expressive), Similarity 75, Style 10-20, Speaker boost on, Speed 1.0. Use the Speed slider (0.9-1.1) before rewriting the script.
- Pace target: about 3.6 words/s. A very short pause before the twist line only.
- Language: English (US) unless the script is another language. Check the result by ear before sending.
- Output: mp3, 44.1 kHz. Save as `audio/voice.mp3`.
- Credits: generate once, whole script in one pass. If one sentence is bad, regenerate only that sentence, then join with ffmpeg. `fit_voice.py` fixes small length gaps for free, so do not spend credits re-generating for a few seconds.

## Music (ElevenLabs Music, or any generator)
- Instrumental, no vocals, a few seconds longer than the voice. Save as `audio/music.mp3`.
- Prompt: "Minimal playful cartoon underscore: light pizzicato strings with a soft plucked bass, sneaky and curious, steady medium tempo, builds a little tension, no drums, no vocals, leaves room for a narrator."
- The stage mixes it 18 dB under the voice and fades at the end.

## Sound effects (optional)
Only if the user asks. One short effect per proof move; save in `audio/sfx/` and tell Animation the file names.

## Checks (by `fit_voice.py` and by ear)
Length in the 53-63 s window; no long dead air at the ends; right language; no music or effects baked into the voice file.
