#!/usr/bin/env python3
"""Santa's excuse for the wrong gift, written to entry.txt.

The whole entry is one line: a gift tag for Tim, 7, who wants a pony,
gets snowmelt on it, the i melts into an o and a drip adds a 1, so
Tom, 71, receives the pony instead -- and the child inherits the
other half of the swap. This program validates that line against the
competition gate (UTF-8 text, 1 to 200 characters, one line, not only
whitespace) and writes it, deterministically, to the output folder.
"""

import os
import sys

LINE = (
    "Ho ho\u2014hold on: your tag said 'Tim, 7, wants a pony,' but snowmelt "
    "turned the i into an o and added a 1, so Tom, 71, got the pony "
    "\u2014 he's thrilled; you're getting his denture glue."
)

MAX_CHARS = 200


def validate(line):
    """Raise ValueError unless the line passes the entry gate."""
    if not line.strip():
        raise ValueError("entry is blank")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"entry is {len(line)} chars, gate allows {MAX_CHARS}")
    if "  " in line or line != line.strip():
        raise ValueError("entry has stray spacing")
    if not line.startswith("Ho ho"):
        raise ValueError("entry must open in Santa's own voice")
    if not line.endswith("."):
        raise ValueError("entry must end with a full stop")
    for beat in ("Tim, 7", "Tom, 71", "pony", "denture glue"):
        if beat not in line:
            raise ValueError(f"entry lost its {beat!r} beat")
    line.encode("utf-8")  # must be encodable as UTF-8
    return line


def pick_output_dir(argv):
    """Choose where entry.txt goes: explicit arg, else /output, else ./output."""
    if len(argv) > 1:
        return argv[1]
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        return "/output"
    return os.path.join(os.getcwd(), "output")


def clear_contents(folder):
    """Empty a folder without removing the folder itself.

    The grader mounts its output directory, so deleting the directory
    would fail; only its contents are cleared.
    """
    os.makedirs(folder, exist_ok=True)
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if os.path.isdir(path) and not os.path.islink(path):
            clear_contents(path)  # empty nested folders first
            os.rmdir(path)
        else:
            os.remove(path)


def main(argv):
    line = validate(LINE)
    folder = pick_output_dir(argv)
    clear_contents(folder)
    target = os.path.join(folder, "entry.txt")
    with open(target, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")
    os.chmod(target, 0o644)
    with open(target, "rb") as handle:
        written = handle.read()
    expected = (line + "\n").encode("utf-8")
    if written != expected:
        raise RuntimeError("read-back does not match the validated line")
    print(f"wrote {target} ({len(line)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
