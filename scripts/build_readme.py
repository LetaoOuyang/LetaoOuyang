#!/usr/bin/env python3
"""Build the profile, its reading guide, five lists of work and the contribution line."""

from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "profile.json"
README = ROOT / "README.md"
RAW = "https://raw.githubusercontent.com/LetaoOuyang/LetaoOuyang/main/assets"
LISTS = "https://github.com/stars/LetaoOuyang/lists"
DATA_NOTE = "docs/profile-data.md"
ACTIVITY_MARKER = "<!-- PROFILE_ACTIVITY -->"
ACTIVITY_ALT = "GitHub contributions in the last 30 days, with a daily contribution trace."
DARK = "(prefers-color-scheme: dark)"

# The page is drawn at three widths, chosen by the width GitHub gives the README at each viewport. Each
# layout lists the viewports that show another layout; there its picture resolves to an empty image, so a
# reader sees one drawing of every line. The hero changes to its tall form where the README is narrowest.
LAYOUTS = (
    ("wide", "(max-width: 1099px)"),
    ("medium", "(max-width: 511px), (min-width: 768px) and (max-width: 789px), (min-width: 1100px)"),
    ("narrow", "(min-width: 512px) and (max-width: 767px), (min-width: 790px)"),
)
HERO_TALL = "(max-width: 601px), (min-width: 768px) and (max-width: 889px)"


def target(item: dict) -> str:
    return item.get("url") or f'https://github.com/LetaoOuyang/{item["repository"]}'


def plain(line: str) -> str:
    """A README lead without its *emphasis* marks."""
    return re.sub(r"\*([^*]+)\*", r"\1", line)


def entry(link: str, folder: str, name: str, alt: str) -> str:
    """One line of the page: a link holding its drawing at each width, light and dark."""
    pictures = []
    for index, (layout, elsewhere) in enumerate(LAYOUTS):
        label = escape(alt, quote=True) if index == 0 else ""
        pictures.append(
            f'<picture><source media="{elsewhere}" srcset="{RAW}/ledger/blank.svg">'
            f'<source media="{DARK}" srcset="{RAW}/{folder}/{layout}-dark/{name}.svg">'
            f'<img src="assets/{folder}/{layout}/{name}.svg" alt="{label}" align="top"></picture>')
    return f'<a href="{escape(link, quote=True)}">' + "".join(pictures) + "</a>"


def section(number: int, data: dict) -> str:
    """A section: its head, linked to the list of the same name, then one line for each work."""
    lines = [entry(f'{LISTS}/{data["id"]}', "ledger", data["id"], f'{number:02d} {data["title"]}. {data["blurb"]}')]
    lines.extend(entry(target(item), "ledger", item["id"], f'{item["title"]}. {plain(item["line"])}')
                 for item in data["items"])
    return "\n".join([f'<p><a name="{data["id"]}"></a>', *lines, "</p>"])


ATLAS_URL = "https://theodore-ouyang-research-atlas.jiligualapiqiu.chatgpt.site/"
ATLAS_EXAMPLE = ATLAS_URL + "?study=financial-llm&step=R6#path"


GUIDE_WIDTHS = (25, 31, 15, 16, 13)


def guide_link(target_url: str, graphic: str, label: str, width: int, height: int) -> str:
    """Adjacent links share one row. Their images reflow at their own rendered widths."""
    text = escape(label, quote=True)
    return (
        f'<a href="{escape(target_url, quote=True)}" title="{text}">'
        f'<img src="assets/readme/{graphic}.svg" alt="{text}" '
        f'width="{width}%" height="{height}" align="top"></a>'
    )


def research_atlas() -> str:
    """Let readers follow one decision here or open the collection."""
    lead = guide_link(
        ATLAS_URL, "atlas", "Open the interactive Research Atlas for nine studies", 100, 104
    )
    return "\n".join([
        f'<p><a name="research-atlas"></a>{lead}</p>',
        "",
        "<details>",
        "<summary>What can 75.25% accuracy hide?</summary>",
        "",
        "My first financial language model got 76 of 101 examples right on the development set. "
        "It called every example neutral. I started tracking "
        f'<a href="{escape(ATLAS_EXAMPLE, quote=True)}">macro-F1 and recall by class</a> '
        "to see how often the model recognized bullish and bearish views.",
        "",
        "</details>",
    ])


def guide(sections: list[dict]) -> str:
    """Keep each research example next to its primary evidence and replication script."""
    tabs = (
        guide_link("#" + data["id"], data["id"], data["title"], width, 48)
        for data, width in zip(sections, GUIDE_WIDTHS, strict=True)
    )
    works = {item["id"]: target(item) for data in sections for item in data["items"]}
    execution = works["crowded-execution"] + "/blob/main"
    agents = works["agent-evaluation-methodology"] + "/blob/main"

    def heading(base: str, graphic: str, name: str, action: str, source: str, script: str) -> str:
        diagram = guide_link(f"{base}/README.md#research-map", graphic, f"{name} · Research map", 52, 38)
        evidence = guide_link(f"{base}/{source}", action.lower(), f"{name} · {action}", 19, 38)
        reproduce = guide_link(f"{base}/{script}", "reproduce", f"Reproduce {name}", 29, 38)
        return f"<p>{diagram}{evidence}{reproduce}</p>"

    return "\n\n".join([
        "<p>" + "".join(tabs) + "</p>",
        research_atlas(),
        heading(execution, "execution", "Crowded execution", "Paper",
                "paper/paper.pdf", "computation/code/tables.py"),
        "I proved that a Nash equilibrium exists for every inventory profile in a model of singular price impact. "
        "When six traders each sell one unit under power-law impact (γ = 0.42), competition costs **15.6% more** than coordination.",
        heading(agents, "agents", "Agent evaluation", "Filter",
                "src/icfa/origin.py", "reproduce/archive_census.py"),
        "I traced **1,824 of 24,836** assistant messages in τ²-bench retail to a scripted greeting. "
        "My filter checks who wrote each message before feedback can change the agent’s prompt.",
    ])


def build(config: dict) -> str:
    identity = config["identity"]
    alt = f'{identity["name"]}. {identity["line"]}'
    parts = [
        "<p><picture>",
        f'  <source media="{HERO_TALL}" srcset="{RAW}/hero-mobile.webp">',
        f'  <img src="assets/hero.webp" alt="{escape(alt, quote=True)}" width="100%">',
        "</picture></p>",
        "",
        guide(config["sections"]),
        "",
    ]
    for number, data in enumerate(config["sections"], start=1):
        parts.extend([section(number, data), ""])
    parts.extend([
        ACTIVITY_MARKER,
        "",
        "<p>",
        entry(DATA_NOTE, "generated", "contributions", ACTIVITY_ALT),
        "</p>",
        "",
    ])
    return "\n".join(parts)


def main() -> None:
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    README.write_text(build(config), encoding="utf-8", newline="\n")
    works = sum(len(data["items"]) for data in config["sections"])
    print(f'Built README.md: {len(config["sections"])} sections, {works} works.')


if __name__ == "__main__":
    main()
