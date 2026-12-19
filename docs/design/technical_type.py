"""Semantic typography shared by both diagram renderers.
The curated vocabulary is also read by the Quarto table filter.
Never guess whether an arbitrary uppercase word is a technical identifier.
"""
import json
import re
from pathlib import Path

TERMS = json.loads(Path(__file__).with_name("technical-terms.json").read_text())
PATTERN = re.compile(r"(?<!\w)(?:" + "|".join(re.escape(t) for t in sorted(TERMS, key=len, reverse=True)) + r")(?!\w)")
SCALE = float(json.loads(Path(__file__).with_name("tokens.json").read_text())["css"]["technical-font-scale"])

def runs(value):
    """Yield unchanged text segments paired with their technical-role flag."""
    start = 0
    for m in PATTERN.finditer(str(value)):
        if m.start() > start:
            yield value[start:m.start()], False
        yield m.group(), True
        start = m.end()
    if start < len(value):
        yield value[start:], False
