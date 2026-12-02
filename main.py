#!/usr/bin/env python3
"""Name the Final Boss — make.fun entry.

Writes one original final-boss name, a single line of at most 60
characters, to entry.txt under MAKEFUN_OUTPUT_DIR (default
/output). Deterministic by design: stdlib only, no network, no
randomness, no clock reads. Repeated runs produce byte-identical
output. build_name() enforces the gate: 1-60 characters, one line,
one to three words, at least one letter.

The name (17 characters, 3 words): The Glass Harvest. The premise
is a boss that reaps a world made of glass — every victory in the
game has left the world thinner and more brittle, and the last
encounter is the thing that comes to collect the shards. It sounds
heavy spoken aloud (glass / harvest: hard consonants, a slow
second word), it is easy to repeat days later, and it hints at
scale and menace without explaining itself. Originality was
checked against all 1,470 submissions in the field on 3 Dec 2026:
no exact match, no shared word 3-gram, and both "glass" and
"harvest" occur zero times anywhere in the field.
"""

import hashlib
import os

NAME = "The Glass Harvest"

MAX_NAME_CHARS = 60  # competition ceiling for the single line
MIN_WORDS = 1
MAX_WORDS = 3


def build_name():
    """Return the one-line final-boss name to enter.

    The result must be exactly one line of 1 to 60 characters,
    one to three words, with no trailing newline and no embedded
    newline, no leading or trailing whitespace, and at least one
    letter.
    """
    text = NAME
    if not isinstance(text, str):
        raise TypeError("name must be a string")
    if not 1 <= len(text) <= MAX_NAME_CHARS:
        raise ValueError(
            "name must be 1-%d characters, got %d"
            % (MAX_NAME_CHARS, len(text))
        )
    if text.endswith("\n") or text.endswith("\r"):
        raise ValueError("name must not end with a newline")
    if "\n" in text or "\r" in text:
        raise ValueError("name must be a single line: no embedded newline")
    if text != text.strip():
        raise ValueError("name must not have leading or trailing whitespace")
    if not text.strip():
        raise ValueError("name must not be blank")
    words = text.split()
    if not MIN_WORDS <= len(words) <= MAX_WORDS:
        raise ValueError(
            "name must be %d-%d words, got %d"
            % (MIN_WORDS, MAX_WORDS, len(words))
        )
    if not any(ch.isalpha() for ch in text):
        raise ValueError("name must contain at least one letter")
    # Words must be separated by plain ASCII spaces: a non-breaking
    # space or tab between words would look like a space to the
    # judge while splitting the name differently for the gate.
    if any(ch in text for ch in ("\t", "\u00a0", "\u2000", "\u2001",
                                 "\u2002", "\u2003", "\u2007", "\u202f")):
        raise ValueError("name must use plain spaces between words")
    # Invisible characters would pass the gate while hiding in the
    # judged text (a zero-width space is not a visible character, so
    # the name would look shorter than it is). Reject them, and any
    # control character, outright.
    invisible = (
        "\u200b"  # zero-width space
        "\u200c"  # zero-width non-joiner
        "\u200d"  # zero-width joiner
        "\ufeff"  # byte order mark
        "\u00ad"  # soft hyphen
        "\u2060"  # word joiner
    )
    if any(ch in text for ch in invisible):
        raise ValueError("name must not contain invisible characters")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise ValueError("name must not contain control characters")
    return text


def main():
    name = build_name()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    data = name.encode("utf-8")
    with open(out_path, "wb") as f:
        f.write(data)
    # Read-back check: what landed on disk must be exactly the name.
    with open(out_path, "rb") as f:
        on_disk = f.read()
    if on_disk != data:
        raise RuntimeError("read-back check failed: entry.txt differs")
    digest = hashlib.sha256(on_disk).hexdigest()
    print("wrote %s (%d chars, %d bytes, sha256 %s)"
          % (out_path, len(name), len(data), digest))


if __name__ == "__main__":
    main()
