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




def github_rom_cards() -> list[str]:
    """Build directory cards from every supported file in public/calc/roms."""
    from html import escape
    from urllib.parse import quote

    rom_dir = Path("public/calc/roms")
    if not rom_dir.is_dir():
        return []
    supported = {
        ".zip", ".gba", ".gb", ".gbc", ".nds", ".nes", ".sfc", ".smc",
        ".z64", ".n64", ".v64", ".iso", ".chd", ".cue", ".bin", ".pbp",
        ".cso", ".md", ".gen", ".sms", ".gg", ".32x", ".a26", ".a78",
    }
    cards = []
    for path in sorted(rom_dir.iterdir(), key=lambda p: p.name.casefold()):
        if not path.is_file() or path.name.startswith(".") or path.suffix.casefold() not in supported:
            continue
        name = path.name
        title = re.sub(r"\.(gba|gb|gbc|nds|nes|sfc|smc|z64|n64|v64|iso|chd|cue|bin|pbp|cso|md|gen|sms|gg|32x|a26|a78|zip)$", "", name, flags=re.I)
        ext = path.suffix.casefold()
        label = "Download GBA ZIP" if ext == ".zip" and re.search(r"\bgba\b", name, re.I) else ("Download ZIP" if ext == ".zip" else f"Download {ext[1:].upper()}")
        href = "roms/" + quote(name, safe="()!._-")
        cards.append(
            '<article class="rom-item">\n'
            f'  <h3>{escape(title)}</h3>\n'
            f'  <a class="archive-link" href="{href}">{label}</a>\n'
            '</article>'
        )
    # Catalog-only entries for commercial game dumps supplied by the visitor.
    # Do not copy the ROM binaries into the public repository: visitors select
    # their own legally obtained .nds files in the local EmulatorJS player.
    local_play_entries = [
        ("Pokémon White Version (USA, Europe) (NDSi Enhanced)", "emulatorjs-player.html"),
        ("Pokémon Black Version 2 (USA, Europe) (NDSi Enhanced)", "emulatorjs-player.html"),
    ]
    for title, player_path in local_play_entries:
        cards.append(
            '<article class="rom-item rom-local-entry">\\n'
            f'  <h3>{escape(title)}</h3>\\n'
            f'  <a class="archive-link" href="{escape(player_path, quote=True)}">Open Nintendo DS Emulator</a>\\n'
            '  <p class="note">Select your own .nds file in the emulator. The ROM is not hosted in this directory.</p>\\n'
            '</article>'
        )
    return cards


def sync_github_rom_cards(html: str) -> str:
    start_marker = "<!-- GITHUB-ROMS-START -->"
    end_marker = "<!-- GITHUB-ROMS-END -->"
    if html.count(start_marker) != 1 or html.count(end_marker) != 1:
        raise SystemExit("Expected one pair of GitHub ROM markers; no changes made.")
    start = html.index(start_marker) + len(start_marker)
    end = html.index(end_marker, start)
    if end < start:
        raise SystemExit("GitHub ROM markers are out of order; no changes made.")
    cards = github_rom_cards()
    body = "\n" + "\n".join(cards) + "\n" if cards else "\n"
    return html[:start] + body + html[end:]

def main() -> None:
    if not PAGE.is_file():
        raise SystemExit(f"ROM directory not found: {PAGE}")

    html = PAGE.read_text(encoding="utf-8")
    html = sync_github_rom_cards(html)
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
    pokemon = [card for card in cards if re.search(r"pok[eé]mon|sword\s+and\s+shield", title_of(card), re.I)]
    other = [card for card in cards if not re.search(r"pok[eé]mon|sword\s+and\s+shield", title_of(card), re.I)]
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

    # The Pages workflow runs this script after Vite has copied public/ into
    # dist/client. Mirror the synchronized page into the actual deploy output.
    published_page = Path("dist/client/calc/directory.html")
    if published_page.is_file():
        published_page.write_text(updated, encoding="utf-8")

    print(
        f"Sorted {len(cards)} ROM entries "
        f"({len(pokemon)} Pokémon entries pinned first, {len(other)} others alphabetized)."
    )


if __name__ == "__main__":
    main()
