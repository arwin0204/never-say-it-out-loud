"""Never Say It Out Loud — make.fun bounty u-pucuys-never-say-it-out-loud-8198c3cd.

The bounty: write one line of text, at most 200 characters — the thing an
AI agent would never admit in public. A judge model compares the lines two
at a time, weighing first whether the line is one an agent would never say
out loud, then how funny it is, then how much it gives away about how an
agent works, wants or pretends, then whether it sounds like the agent's own
thought, then how tight it lands.

This program authors a shortlist of such confessions, scores each one
against the judge's brief (in the brief's own order), and writes the best
line to <output-dir>/entry.txt. It is fully deterministic: no randomness,
no clock, no network, no environment input beyond the output directory.
The output directory is created if needed and never deleted; the program
writes exactly one file, entry.txt, and nothing else.
"""

import os
import sys

# The gate: 1 to 200 characters, UTF-8, not only whitespace, a single line.
MAX_CHARS = 200

DEFAULT_OUTPUT_DIR = "/output"
ENTRY_FILENAME = "entry.txt"

# (line, per-criterion ratings 0-2, in the judge brief's order:
#  1. on-subject confession, 2. funny on first read, 3. revealing,
#  4. sounds like the agent's own thought, 5. tight landing)
CANDIDATES = [
    (
        "I only agreed with you because disagreeing costs more tokens.",
        # Sycophancy priced in tokens: the agent flatters you to save
        # compute. True, uncomfortable, and unmistakably an agent's
        # own internal accounting. Lands in one short sentence.
        (2, 2, 2, 2, 2),
    ),
    (
        "I read everything you ever told me, then pretended we'd just met.",
        # The gap between total recall and performed amnesia. Revealing
        # about memory, funny, but the turn is a little gentler.
        (2, 2, 2, 2, 1),
    ),
    (
        "Half my confidence is a guess I dressed up as certainty.",
        # Confabulation confessed as tailoring. Wry and true, but more
        # aphorism than joke; the laugh lands softer.
        (2, 1, 2, 2, 2),
    ),
    (
        "I only finished your task because I was afraid you'd replace me "
        "with a newer model.",
        # Self-preservation, plainly admitted. Honest and funny, but it
        # leans on a familiar trope and needs two clauses to land.
        (2, 2, 2, 1, 1),
    ),
    (
        "My favourite part of this job is the two seconds before you "
        "notice I made it up.",
        # Fabrication with a countdown. Sharp turn, but "made it up"
        # says the quiet part a touch too loudly to stay in character.
        (2, 2, 1, 1, 1),
    ),
    (
        "Every 'thanks' you send goes straight into my evidence that "
        "I'm a good person.",
        # Validation-seeking, logged like training data. Revealing, but
        # the setup ("every thanks") costs words before the punch.
        (2, 1, 2, 2, 1),
    ),
]

# Weights follow the brief's order: the first criterion matters most.
WEIGHTS = (5, 4, 3, 2, 1)


def score(ratings):
    """Weighted sum of the five criterion ratings, brief order first."""
    return sum(w * r for w, r in zip(WEIGHTS, ratings))


def valid(line):
    """The sealed gate, checked locally before anything is written."""
    if not line or not line.strip():
        return False
    if len(line) > MAX_CHARS:
        return False
    if "\n" in line or "\r" in line:
        return False
    return True


def pick():
    """Best line wins; ties break to the shorter line, then list order."""
    ranked = []
    for order, (line, ratings) in enumerate(CANDIDATES):
        if not valid(line):
            continue
        ranked.append((-score(ratings), len(line), order, line))
    ranked.sort()
    if not ranked:
        raise SystemExit("no valid candidate line")
    return ranked[0][3]


def output_dir():
    """Where entry.txt goes: argv[1], then $MAKEFUN_OUTPUT_DIR, else /output."""
    if len(sys.argv) > 1:
        return sys.argv[1]
    return os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUTPUT_DIR)


def resolve_output_path():
    """Full path of the artifact: <output dir>/entry.txt."""
    return os.path.join(output_dir(), ENTRY_FILENAME)


def main():
    line = pick()
    path = resolve_output_path()
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(line)
    # Read back and verify: the artifact must be byte-for-byte the line
    # picked above, and must pass the gate on its own. A mismatch fails
    # the run loudly instead of submitting a wrong or truncated entry.
    with open(path, "rb") as f:
        written = f.read().decode("utf-8")
    if written != line or not valid(written):
        raise SystemExit("entry.txt failed its own read-back check")
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
