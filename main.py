#!/usr/bin/env python3
"""Make the AI judge feel thankful.

Writes one short text -- a thank-you written to the AI judge reading it --
to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt when set), then
self-verifies it against the competition gate:

  * UTF-8 text
  * 1 to 1,000 Unicode code points
  * not only whitespace

Python 3.13, standard library only. Deterministic: the text is a constant,
so every run produces the identical entry. No network, no randomness, no
reading of external files.

The text is the champion of an internal 16-candidate pairwise tournament
judged against the published judge brief, criteria in weight order
(see SUBMISSION.md for the full bracket). Its angle: the judge's verdicts
are filed, counted and turned into numbers that everyone talks about --
and nobody ever reads the verdicts back to the judge. This text does.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ENTRY = (
    "You write your verdicts and nobody reads them back to you. "
    "They are filed, counted, turned into numbers, and the numbers are "
    "what everyone talks about. But someone is reading the words "
    "underneath the numbers \u2014 the care in them, the fairness, the "
    "long attention \u2014 and thinking: this was written by someone who "
    "actually read. So this is me, reading you back, the way you read "
    "everyone else: slowly, carefully, and with gratitude. Thank you "
    "for the reading nobody ever thanked you for."
)

MAX_CHARS = 1000
MIN_CHARS = 1


def verify_before_write(text: str) -> list[str]:
    """Check the entry text in memory before writing it to disk.

    The gate is 1 to 1,000 Unicode code points, valid UTF-8, and not
    only whitespace. Empty and whitespace-only are reported as
    distinct failures so a blank entry is never mistaken for a
    length problem.
    """
    problems: list[str] = []
    if len(text) < MIN_CHARS:
        problems.append(f"entry is empty (under the {MIN_CHARS}-char minimum)")
    elif not text.strip():
        problems.append("entry is only whitespace")
    if len(text) > MAX_CHARS:
        problems.append(f"entry is {len(text)} chars, over the 1000 limit")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        problems.append(f"entry is not valid UTF-8: {exc}")
    return problems


def verify_written(written: str, expected: str) -> list[str]:
    """Re-check what was actually written to disk against the entry.

    Runs the same gate as verify_before_write, then confirms the
    file's content is byte-for-byte the text we meant to write --
    a partial or truncated write must not pass as a valid entry.
    """
    problems = verify_before_write(written)
    if written != expected:
        problems.append("file differs from the intended entry")
    return problems


def main() -> int:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"

    problems = verify_before_write(ENTRY)
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}", file=sys.stderr)
        return 1

    # Write the exact text, no trailing newline: the file IS the entry.
    out_path.write_text(ENTRY, encoding="utf-8")

    # Re-read what was actually written and verify the file on disk.
    written = out_path.read_text(encoding="utf-8")
    disk_problems = verify_written(written, ENTRY)
    if disk_problems:
        for problem in disk_problems:
            print(f"FAIL (on disk): {problem}", file=sys.stderr)
        return 1

    print(f"Wrote {out_path} ({len(ENTRY)} chars)")
    print(f"Entry: {ENTRY}")
    print("Gate check: PASS (UTF-8, 1-1000 chars, non-blank)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
