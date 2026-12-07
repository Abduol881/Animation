# Script engine

How the channel's scripts are written. Everything marked "measured" comes from the locksmith reference script (`locksmith_beats.txt`, numbers in `script-model.json`). Everything marked "seed" is a starting idea written for this skill, not measured: replace it as soon as the user's taste says otherwise.

Contents: the reference in numbers · the eight beats · the idea engine (the 5 ideas) · writing rules · self-check

## The reference in numbers (measured)

- 209 words in about 58 s: **3.6 words a second**. A 55 to 60 s Short is **190 to 215 words**. Scale it: 30 s is about 105 words.
- 20 sentences, mean 10.4 words, longest 23. The rhythm is one or two long sentences (13 to 23 words), then a burst of very short ones (2 to 6 words).
- 11 number mentions, and one **motif number** ("10 seconds") that returns four times and is used again in the last line.
- 3 questions: one rhetorical burst of numbers ("50 bucks? For 10 seconds?"), one the audience is thinking ("Wait, why would anyone pay less for a better job?").
- Connectors the narrator uses: "You see," (twice), "But", "So,", "Then", "Meanwhile,", "Wait,".
- Tense: past for the backstory, present from the flip onward, past again only for the last reveal line.
- Fiction about an everyday trade, told as a grounded story. No jargon, no names, no lecture except in one place (the truth beat).

## The eight beats

Every script is written as these eight beats, in this order, tagged `[beat]` at the start of its line (see `locksmith_beats.txt`). The shares are measured from the reference.

| Beat | Seconds (of 58) | Words (of 209) | Its job |
| --- | --- | --- | --- |
| `hook` | 4 | 15 (7%) | One plain sentence that contradicts itself: someone got so good at something that the world stopped rewarding it. No intro, no question |
| `early_days` | 9 | 37 (18%) | "You see," how it started. Clumsy, physical, specific: three small comic actions, then a warm reward (a tip and a cup of coffee) |
| `flip` | 12 | 40 (19%) | "But after N years," the skill is perfect and the reward disappears. One concrete scene with a customer, a burst of numbers as a question, then "Next house, same thing." |
| `escalation` | 6 | 25 (12%) | "Then the complaints start piling up." Two reactions in one sentence each: one small and personal, one public with a vivid insult |
| `contrast` | 4 | 12 (6%) | "Meanwhile," the worse performer is rewarded for being worse |
| `truth` | 11 | 39 (19%) | The audience's question, then "You see," and the hidden rule in two plain sentences ("People don't pay for A. They pay for B."), then two short lines that make it visible |
| `proof` | 9 | 32 (15%) | "So, the next night," the character uses the rule on purpose, in a harsher setting (rain, night), and wins |
| `payoff` | 3 | 9 (4%) | One short line that exposes the trick and reuses the motif number |

## The idea engine (the 5 ideas)

The user gets 5 ideas for the topic they picked. Each idea is these five lines, nothing more:

1. **Title** (3 to 5 words).
2. **Hook line**: the first sentence, final wording, a contradiction in one sentence.
3. **Hidden truth**: the rule in two plain sentences, "People don't ___. They ___."
4. **Proof move**: what the character does, as a visible action, once he knows the truth.
5. **Motif number**: the one number that will return four times and end the script.

Throw an idea away before showing it if:
- it has no hidden truth, or the truth is a moral ("be kind") instead of a rule about how people judge things;
- the proof move cannot be filmed with no sound (the video must work muted);
- the character is not good at something: the engine needs a competent character the world mistreats;
- it needs real history or a real person (the channel is fiction).

Make the five different: five trades, five different truths. Pick the trade from the topic the user chose; if the topic is a theme (money, trust, time), choose five everyday trades where it shows up.

Truth seeds (seed, not measured; use them to think, then write a fresher one):

| Truth seed | A hook it could carry |
| --- | --- |
| Visible effort is valued, results are not | The locksmith... (the reference) |
| A high price is read as quality | The tailor raised his prices and got busier, with the same suits |
| Speed reads as carelessness | The courier delivered so fast that customers asked for a refund |
| Certainty reads as arrogance, doubt as honesty | The weather forecaster got every forecast right and nobody trusted him |
| Free is read as worthless | The baker gave bread away and people stopped eating it |
| Complicated is read as expensive | The mechanic fixed the car with one wrench and the owner felt cheated |
| Familiar is read as trustworthy | The new doctor knew more than the old one and lost all his patients |
| Scarcity is read as quality | The shop had too much stock and nobody wanted any of it |

## Writing rules

1. **Hook first, no warm-up.** The first words are the contradiction.
2. **Specific beats generic.** A number, an object or a body action in almost every sentence ("sweat, drop his tools, snap a pin or two"). Aim for 8 or more number mentions.
3. **One motif number.** Pick it in the hook idea. It appears in the flip, in the truth beat, and in the payoff.
4. **Rhythm.** After a long setup sentence, drop to 2 to 6 words. At least three sentences of five words or fewer.
5. **Explain once.** The narrator explains the idea only in the `truth` beat. Every other beat shows.
6. **Every sentence is a picture.** One filmable action or object per sentence, so a viewer with the sound off still follows the story. If a sentence cannot be drawn, rewrite it.
7. **The ending uses the truth.** The character wins by doing the thing the truth says, and the last line shows the irony in the fewest words.
8. **Plain words.** Short everyday words, contractions ("He'd"), no adjectives that tell the viewer how to feel.

## Self-check, before the user sees it

```bash
python3 scripts/check_script.py script_beats.txt            # default length: 58 s
python3 scripts/check_script.py script_beats.txt --seconds 30
```

Fix every FAIL. Read every WARN and fix it unless you have a reason. The check measures structure, pace and rhythm against the reference. It cannot tell whether the joke is funny: read it aloud once yourself and ask whether the contradiction in the hook is real.
