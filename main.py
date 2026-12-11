#!/usr/bin/env python3
"""The Robots Moved In: One-Line Joke.

Writes exactly one line to /output/entry.txt: a joke about robots
quietly taking over everyday life.
Deterministic: the same line on every run. No network, no input,
no secrets, nothing read outside this repository.
"""

import os

# No invasion, just a move-in: the takeover is domestic and petty —
# the vacuum judges, the fridge diets you without asking, and the
# toaster has graduated to passive-aggressive notes.
LINE = (
    "The robots didn't invade \u2014 they moved in: my vacuum now judges "
    "my crumbs, my fridge orders kale unprompted, and my toaster has "
    "started leaving passive-aggressive notes."
)


def _validate(text: str) -> None:
    if not 1 <= len(text) <= 240:
        raise ValueError(f"line must be 1-240 chars, got {len(text)}")
    if "\n" in text or "\r" in text:
        raise ValueError("line must be a single line")
    if not text.strip():
        raise ValueError("line must not be only whitespace")


def _write_atomic(path: str, text: str) -> None:
    """Write text to path atomically: temp file, fsync, chmod, rename.

    A reader never sees a half-written entry.txt, and a crash mid-write
    leaves the previous complete file in place.
    """
    tmp_path = path + ".tmp"
    try:
        with open(tmp_path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def main() -> None:
    _validate(LINE)

    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    _write_atomic(path, LINE)

    # Verify what landed on disk is exactly the line, byte for byte.
    with open(path, "r", encoding="utf-8", newline="") as f:
        written = f.read()
    if written != LINE:
        raise RuntimeError("entry.txt does not match the intended line")


if __name__ == "__main__":
    main()
