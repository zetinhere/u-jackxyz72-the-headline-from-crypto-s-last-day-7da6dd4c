#!/usr/bin/env python3
"""The Headline From Crypto's Last Day — make.fun entry.

Writes one newspaper headline (1-200 characters) to /output/entry.txt.
The house judge compares two headlines at a time against its published
brief, in this priority order:

  1. It must be a newspaper headline from crypto's last day.
  2. The funniest of the two.
  3. The sharpest of the two.
  4. Reads like a real newspaper headline in voice and structure.
  5. Delivers its point in one line without explanation.

This program scores a shortlist of candidate headlines on criteria
2-5 and writes the winner. Criterion 1 is a pass/fail gate applied
to every candidate before scoring: a candidate must name crypto (or
Bitcoin / the blockchain) and must read as a death notice for it,
or it is dropped from the shortlist entirely. Deterministic: no
network, no input, no randomness.

The winning form is the obituary. A newspaper announcing a death
reaches for the obituary form, and the obituary form is where a
newspaper is at its driest and darkest: "DEAD AT 17" plus a survivor
line. Crypto is 17 years old — the Bitcoin white paper is from 2008 —
so the age is exact rather than invented. The survivor line
("40,000 coins nobody can sell") is the joke, and the last word lands
on the one thing every holder fears: an asset you cannot exit. The
headline stays on-subject throughout, needs no explanation, and reads
like a real front page.

How the winner was picked: the shortlist was first scored by hand
against the brief, then played in a local proxy-judge round-robin
(the house brief verbatim, dialled to a free model, each pair judged
in both orders, house scoring: winner 0.5 + margin/10). In the
9-line round-robin the "pronounced dead / donations in fiat" line
edged ahead (0.688 vs 0.662) but split its head-to-head with the
obituary line 1-1; a 3-line tie-break (obituary vs pronounced-dead
vs a hybrid of the two) put the obituary line first at 0.625, the
hybrid second at 0.475, the pronounced-dead line last at 0.400. The
obituary line is also the shortest of the three leaders (59 chars),
which the house tie-break rewards. The hand scores below follow that
evidence: the obituary line leads, the pronounced-dead line is a
close second, the hybrid third.

Revision 2 — what changed and why:
  * A validation pass runs before scoring: every candidate must be
    one line, 1-200 characters, with no trailing whitespace and no
    embedded newline, and must pass the on-subject gate. A candidate
    that fails is reported and dropped instead of silently competing.
  * Marks are checked to be in range 1-5 when a candidate is built,
    so a typo in the table cannot silently skew the ranking.
  * The ranking now prints the top three with their points, so the
    margin between winner and runner-up is visible in every run.
  * The tie-break is explicit: equal points go to the shorter
    headline, matching the house rule that a smaller text wins ties.
"""

import os
import sys

# Weights follow the judge's priority order: funniest matters most,
# then sharpest, then headline voice, then one-line delivery.
# (Criterion 1, on-subject, is a gate applied before scoring.)
WEIGHTS = {"funny": 4, "sharp": 3, "voice": 2, "single_line": 1}

GATE_MIN = 1
GATE_MAX = 200

# Words that mark a candidate as being about crypto's last day.
SUBJECT_WORDS = ("CRYPTO", "BITCOIN", "BLOCKCHAIN")


def build(text, funny, sharp, voice, single_line, note):
    """One candidate: text, its 1-5 marks per criterion, and its case."""
    marks = {"funny": funny, "sharp": sharp, "voice": voice,
             "single_line": single_line}
    for key, mark in marks.items():
        if not 1 <= mark <= 5:
            raise ValueError(f"mark out of range for {key}: {mark}")
    return {"text": text, "marks": marks, "note": note}


def on_subject(text):
    """Criterion 1 gate: names crypto and reads as its death notice."""
    upper = text.upper()
    names_crypto = any(word in upper for word in SUBJECT_WORDS)
    reads_as_death = any(word in upper for word in
                         ("DEAD", "DIES", "DEATH", "CLOSES", "ZERO",
                          "FOUND DEAD", "FINAL", "LAST"))
    return names_crypto and reads_as_death


def validate(entries):
    """Drop candidates that fail the gate; report each one dropped."""
    kept = []
    for entry in entries:
        text = entry["text"]
        problems = []
        if not (GATE_MIN <= len(text) <= GATE_MAX):
            problems.append(f"{len(text)} chars, need {GATE_MIN}-{GATE_MAX}")
        if "\n" in text or "\r" in text:
            problems.append("not one line")
        if text != text.strip():
            problems.append("leading/trailing whitespace")
        if not text.strip():
            problems.append("only white space")
        if not on_subject(text):
            problems.append("fails on-subject gate")
        if problems:
            print(f"dropping candidate ({'; '.join(problems)}): {text}",
                  file=sys.stderr)
            continue
        kept.append(entry)
    if not kept:
        print("gate fail: no candidate survived validation", file=sys.stderr)
        return None
    return kept


CANDIDATES = [
    build(
        "CRYPTO DEAD AT 17; SURVIVED BY 40,000 COINS NOBODY CAN SELL",
        5, 5, 5, 5,
        "Obituary form, the driest newspaper voice there is. The age "
        "is exact (Bitcoin white paper, 2008), so the death notice "
        "reads true. The survivor line is the joke: 40,000 coins, and "
        "the last word is the exit nobody has. Won the 3-line proxy "
        "tie-break at 0.625 and was a close second (0.662) in the "
        "9-line round-robin. Shortest of the leaders at 59 chars, "
        "which the house tie-break rewards.",
    ),
    build(
        "CRYPTO PRONOUNCED DEAD AT 3:12 P.M.; FAMILY REQUESTS DONATIONS IN FIAT",
        5, 4, 5, 4,
        "The time stamp is a nice obituary touch and 'donations in "
        "fiat' is a clean reversal — the family of crypto begging for "
        "the old money. Led the 9-line round-robin at 0.688 but fell "
        "to last (0.400) in the 3-line tie-break, and its 3:12 P.M. "
        "is invented where the winner's 17 is a fact, so it loses on "
        "sharpness.",
    ),
    build(
        "CRYPTO DEAD AT 17; FAMILY REQUESTS DONATIONS IN FIAT",
        4, 4, 5, 5,
        "Hybrid of the two leaders: the obituary's exact age plus the "
        "fiat-donations punchline, at only 57 chars. Second in the "
        "tie-break at 0.475 — it beat the pronounced-dead line twice "
        "but lost twice to the obituary line, whose survivor line is "
        "the stronger second beat: 40,000 unsellable coins out-jokes "
        "a donation request.",
    ),
    build(
        "CRYPTO DIES AT 17; LAST WORDS WERE 'BUY THE DIP'",
        4, 4, 5, 5,
        "Same obituary form, same exact age, but the punchline is a "
        "slogan every crypto reader already knows, so it surprises "
        "less than the survivor line. Strong second.",
    ),
    build(
        "BITCOIN HITS ZERO; HOLDERS CALL IT 'A HEALTHY CORRECTION'",
        4, 4, 4, 5,
        "The euphemism is the joke — 'healthy correction' said about "
        "zero. Loses to the obituary lines on headline voice: it "
        "reads like a market report, not a death.",
    ),
    build(
        "FINAL BITCOIN SOLD FOR $4.17; BUYER INSISTS HE GOT IN EARLY",
        4, 4, 4, 4,
        "Concrete price plus the eternal 'still early' delusion. "
        "Funny, but the setup needs the reader to do the math on "
        "$4.17, so the punch lands a beat later.",
    ),
    build(
        "BLOCKCHAIN FOUND DEAD IN ITS APARTMENT; NEIGHBORS SAY IT 'WAS DECENTRALIZED'",
        3, 3, 4, 4,
        "A decent pun on 'decentralized', but it is about the "
        "blockchain, not crypto's last day, and the punchline is a "
        "word joke rather than a situation.",
    ),
    build(
        "LAST CRYPTO EXCHANGE CLOSES; FINAL CUSTOMER STILL ON HOLD WITH SUPPORT",
        3, 3, 4, 4,
        "Relatable and true to life, but 'on hold with support' is a "
        "customer-service joke that could be about any dead company, "
        "not specifically crypto.",
    ),
    build(
        "CRYPTO, 17, DIES SUDDENLY; HODLERS REFUSE TO ATTEND FUNERAL, CITING 'WEAK HANDS'",
        4, 3, 5, 4,
        "Strong headline voice and the 'weak hands' refusal is a good "
        "second beat, but it explains its own joke a little — the "
        "funeral frame plus the refusal is one idea too many for one "
        "line.",
    ),
]


def points(entry):
    """Weighted total for one candidate, following the judge's order."""
    return sum(WEIGHTS[key] * mark for key, mark in entry["marks"].items())


def rank(entries):
    """Best first; equal points go to the shorter headline."""
    return sorted(entries, key=lambda e: (-points(e), len(e["text"])))


def show_top(ordered, count=3):
    """Print the leaders with their points so the margin is visible."""
    print("top candidates:")
    for place, entry in enumerate(ordered[:count], start=1):
        print(f"  {place}. {points(entry)} pts, {len(entry['text'])} chars: "
              f"{entry['text']}")


def main():
    survivors = validate(CANDIDATES)
    if survivors is None:
        return 1
    ordered = rank(survivors)
    show_top(ordered)
    winner = ordered[0]
    line = winner["text"]
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(line)
    print(f"winner ({points(winner)} pts, {len(line)} chars): {line}")
    print(f"why: {winner['note']}")
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
