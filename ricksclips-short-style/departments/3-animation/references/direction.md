# Direction: from beats to short.json

## Shots
- One shot per beat of the script, each starting on a spoken phrase: `"start": "say:..."`. Shot starts come from `audio/words.json`.
- Most shots last 1-4 s. Every shot moves; most push in (`zoom` 3-8). Hard cuts are under 1%: the camera glides to the next shot.

## Camera desk
- `headWidth` 0.2 = house close-up; 0.08-0.12 = wide shot.
- Vary `yaw` between shots so the glide reads as a camera move.
- Hook and truth beats: closest. Escalation: widen then push. Payoff: hold a beat longer.

## Acting desk
- One clear action per shot: a face, a pose, a walk. Idle breathing, shoulder bob, head tilt and blinking come free.
- The proof beat must show the proof move as a visible action (it is filmed muted).
- Faces come from the emotion sheet (names in `rig.json`/`faces/`).

## Light and look desk
- Define a warm `day` mood and a cool `night` mood; switch on the story pivot: `{"t": "say:You see", "mood": "night"}`.
- Shadows tinted red-brown/blue/violet, never black. Lines plum-black `#271925`.
- Textures instead of flat colours.

## Layout and captions desk
- Camera looks from +z toward -z. Set behind the characters (negative z), open ground in front. Separate locations 60+ units apart.
- Hero props are `plane` cards; small props are primitives.
- Captions: one or two words, centred at 70% of height.

## Compare with a reference
`python3 departments/3-animation/tools/shortkit.py compare out_stills/shot02_b.jpg reference_frame.png` prints the gaps and names the `short.json` fields to change. `shortkit.py check out.mp4` checks camera speed and zoom.
