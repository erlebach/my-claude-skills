#!/usr/bin/env python3
"""List the variables that are typed as plain text, not as math, in course notes.

python3 plain_symbols.py <notes.md> ...

Prints "line: symbol: text around it" for each candidate, and a count per file. A candidate is a single
lowercase or Greek letter outside math, code, links and shortcodes, or a capital letter followed by "=",
"<" or ">", or "K clusters" and the like. The list is for a person or a reviewer to judge: a class named
"o" or a list label is not a variable. A capital letter alone (a point named A, the key N) is not listed.
The script changes nothing, and its exit code is always 0."""
import re, sys
from pathlib import Path

SKIP = [r"\A---.*?\n---", r"```.*?```", r"\$\$.*?\$\$", r"\\\[.*?\\\]", r"\\\(.*?\\\)", r"\{\{[<%].*?[>%]\}\}",
        r"`[^`\n]*`", r"\]\([^)\n]*\)", r"<[a-zA-Z/!][^>]*>", r"https?://\S+", r"\{#[^}\n]*\}",
        r"\([a-z]\)", r"\b(?:e\.g|i\.e)\."]
VAR = re.compile(r"(?<![\w'’.$-])(?:[b-zα-ωΔΣ](?![\w'’]|\.\w|-\w)|[A-Z](?=\s*[=<>≤≥])|K(?= (?:clusters|centroids|is\b|and\b)))")


def candidates(text):
    for pattern in SKIP:
        text = re.sub(pattern, lambda m: re.sub(r"[^\n]", "\0", m.group()), text, flags=re.S)
    for n, line in enumerate(text.split("\n"), 1):
        for m in VAR.finditer(line):
            yield n, m.group(), line[max(0, m.start() - 30):m.end() + 30].replace("\0", "·").strip()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for name in sys.argv[1:]:
        found = list(candidates(Path(name).read_text()))
        print(f"== {name}: {len(found)} candidates")
        for n, symbol, around in found:
            print(f"  {n}: {symbol}: {around}")
