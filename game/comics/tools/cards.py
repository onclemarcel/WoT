"""Prompt text straight from the look cards, so a panel's prompt cannot drift from them.
cards.block("rand", "Far block") -> the text after "- **Far block:**" in characters/rand/look.md (objects/ and
locations/ are searched too); cards.avoid("bela") -> its Avoid list."""
import os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def card(name):
    for d in ("characters", "objects", "locations"):
        p = os.path.join(ROOT, d, name, "look.md")
        if os.path.exists(p): return open(p, encoding="utf-8").read()
    raise FileNotFoundError(name)


def block(name, key):
    m = re.search(r"^- \*\*" + re.escape(key) + r":\*\* (.+)$", card(name), re.M)
    if not m: raise KeyError(f"{name}: no '{key}' line")
    return m.group(1).strip()


def avoid(name, drop=()):
    """The Avoid list, minus notes in brackets and any item in drop (e.g. "tall" in Bela's list would shrink Rand
    when both are in one prompt)."""
    items = [i.strip() for i in block(name, "Avoid").split(",")]
    return ", ".join(i for i in items if "(" not in i and i not in drop)
