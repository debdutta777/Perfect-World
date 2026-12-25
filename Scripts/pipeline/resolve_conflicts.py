"""Resolve git conflict blocks in one file: --both keeps ours then theirs, --theirs keeps theirs, --ours keeps ours."""
import re
import sys

path, mode = sys.argv[1], sys.argv[2]
text = open(path, encoding="utf-8", newline="").read()
pattern = re.compile(r"^<<<<<<< [^\n]*\n(.*?)^=======\n(.*?)^>>>>>>> [^\n]*\n", re.S | re.M)


def pick(m):
    ours, theirs = m.group(1), m.group(2)
    if mode == "--both":
        return ours + theirs
    return theirs if mode == "--theirs" else ours


new, n = pattern.subn(pick, text)
open(path, "w", encoding="utf-8", newline="").write(new)
print(f"{path}: {n} block(s) resolved with {mode}")
