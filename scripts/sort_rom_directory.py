#!/usr/bin/env python3
"""Sort ROM directory cards during the GitHub Pages build.

Pokémon entries stay in their own group at the top (as requested); every
other ROM entry is sorted alphabetically. Card HTML and download URLs are
kept intact.
"""
from html import unescape
from pathlib import Path
import re
import sys

PAGE = Path("public/calc/directory.html")
LIST_START = '<div class="rom-list" id="rom-list">'
LIST_END = '</div>\n<p class="note"'

ARTICLE_RE = re.compile(
    r'<article\b(?=[^>]*\bclass=["\'][^"\']*\brom-item\b[^"\']*["\'])'
    r'[^>]*>.*?</article>',
    re.IGNORECASE | re.DOTALL,
)
TITLE_RE = re.compile(r"<h3\b[^>]*>(.*?)</h3>", re.IGNORECASE | re.DOTALL)
TAG_RE = re.compile(r"<[^>]+>")
NUMBER_PART_RE = re.compile(r"(\d+)")


def title_of(article: str) -> str:
    match = TITLE_RE.search(article)
    if not match:
        return ""
    return unescape(TAG_RE.sub("", match.group(1))).strip()


def natural_key(article: str):
    title = title_of(article).casefold()
    # Tag each token so Python never compares an integer directly with text.
    return tuple(
        (0, int(part)) if part.isdigit() else (1, part)
        for part in NUMBER_PART_RE.split(title)
    )


def main() -> None:
    if not PAGE.is_file():
        raise SystemExit(f"ROM directory not found: {PAGE}")

    html = PAGE.read_text(encoding="utf-8")
    if html.count(LIST_START) != 1:
        raise SystemExit("Expected exactly one ROM list container; no changes made.")

    start = html.index(LIST_START) + len(LIST_START)
    end = html.find(LIST_END, start)
    if end < 0:
        raise SystemExit("Could not find the end of the ROM list; no changes made.")

    body = html[start:end]
    cards = ARTICLE_RE.findall(body)
    if not cards:
        raise SystemExit("No ROM cards found; no changes made.")

    # Keep Pokémon entries at the top, while sorting both groups consistently.
    pokemon = [card for card in cards if re.search(r"pok[eé]mon", title_of(card), re.I)]
    other = [card for card in cards if not re.search(r"pok[eé]mon", title_of(card), re.I)]
    pokemon.sort(key=natural_key)
    other.sort(key=natural_key)
    ordered = pokemon + other

    # Replace only the ROM article blocks; all surrounding HTML stays untouched.
    iterator = iter(ordered)
    updated_body, replacements = ARTICLE_RE.subn(lambda _match: next(iterator), body)
    if replacements != len(cards):
        raise SystemExit(
            f"Safety check failed: found {len(cards)} cards but replaced {replacements}."
        )

    updated = html[:start] + updated_body + html[end:]
    if updated != html:
        PAGE.write_text(updated, encoding="utf-8")

    print(
        f"Sorted {len(cards)} ROM entries "
        f"({len(pokemon)} Pokémon entries pinned first, {len(other)} others alphabetized)."
    )


if __name__ == "__main__":
    main()
