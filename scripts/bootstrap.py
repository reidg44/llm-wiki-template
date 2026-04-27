"""Bootstrap a new LLM Wiki from this template.

Run this once after cloning the template. It writes initial ``index.md``,
``log.md``, and ``overview.md`` into ``wiki/`` and substitutes the wiki name
and purpose into ``schema/SCHEMA.md``.

Usage::

    python scripts/bootstrap.py "My Wiki Topic" --purpose "A knowledge base about ..."

Constraints:
- Standard library only.
- Modifies only files under ``wiki/`` and ``schema/``.
- Makes no network calls and installs nothing.
- Refuses to overwrite a wiki that already has content unless ``--force``.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
WIKI_DIR = REPO_ROOT / "wiki"
SCHEMA_PATH = REPO_ROOT / "schema" / "SCHEMA.md"

INDEX_PATH = WIKI_DIR / "index.md"
LOG_PATH = WIKI_DIR / "log.md"
OVERVIEW_PATH = WIKI_DIR / "overview.md"


def render_index(name: str, today: str) -> str:
    return f"""---
type: meta
title: "{name} — Wiki Index"
created: {today}
updated: {today}
tags: [meta, index]
---

# {name} — Wiki Index

## Sources
<!-- One entry per ingested source, sorted by ingest date (newest first) -->

| Page | Source Type | Date Ingested | Summary |
| ---- | ----------- | ------------- | ------- |

## Entities
<!-- Alphabetical -->

## Concepts
<!-- Alphabetical -->

## Synthesis
<!-- Sorted by creation date, newest first -->

## Statistics
- Total sources ingested: 0
- Total wiki pages: 3 (index, log, overview)
- Last ingest: N/A
- Last lint: N/A
"""


def render_log(today: str) -> str:
    return f"""---
type: meta
title: Wiki Log
created: {today}
updated: {today}
tags: [meta, log]
---

# Wiki Log

<!-- Entries are prepended (newest first). Each entry starts with an H2
     using the format: ## [YYYY-MM-DD] operation | description
     This makes the log parseable with: grep "^## \\[" log.md | head -5 -->

## [{today}] init | Wiki initialized from template
- Bootstrap completed
- Created: index.md, log.md, overview.md
- Schema: schema/SCHEMA.md
"""


def render_overview(name: str, purpose: str | None, today: str) -> str:
    purpose_block = (
        purpose
        if purpose
        else "_No purpose set yet. Edit `schema/SCHEMA.md` to describe what this wiki is for._"
    )
    return f"""---
type: meta
title: "{name} — Overview"
created: {today}
updated: {today}
tags: [meta, overview]
---

# {name}

## Purpose

{purpose_block}

## Status

No sources have been ingested yet. Drop a source file into `raw/` and ask your
LLM agent to ingest it. The agent will create a source summary in
`wiki/sources/`, update or create related entity and concept pages, and add
entries to `wiki/index.md` and `wiki/log.md`.

## How to Read This Wiki

- Start with [[index]] for the full table of contents.
- [[log]] records every operation in chronological order.
- Pages in `wiki/sources/` summarize individual ingested sources.
- Pages in `wiki/entities/` and `wiki/concepts/` accumulate information across
  sources.
- Pages in `wiki/synthesis/` are cross-cutting analyses produced by queries.
"""


def update_schema_purpose(schema_text: str, name: str, purpose: str) -> str:
    """Replace the Purpose section's placeholder paragraph with a real one.

    Conservative: rewrites only the example sentence that follows the
    `<!-- CUSTOMIZE: ... -->` block. Leaves the comment in place so users can
    see the customization guidance.
    """
    placeholder_pattern = re.compile(
        r"This wiki is a knowledge base about \[TOPIC\]\..*?understand \[GOAL\]\.",
        re.DOTALL,
    )
    replacement = (
        f"This wiki is a knowledge base about {name}. {purpose}"
        if purpose
        else None
    )
    if replacement is None:
        return schema_text
    new_text, count = placeholder_pattern.subn(replacement, schema_text, count=1)
    if count == 0:
        # Placeholder was already replaced or rewritten — leave the file alone.
        return schema_text
    return new_text


def wiki_has_content(path: Path) -> bool:
    """Detect whether an existing wiki file goes beyond the freshly-bootstrapped state.

    The bootstrapped index has no source rows. Anything additional is treated
    as user content we should not overwrite without ``--force``.
    """
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    if path.name == "index.md":
        return "Total sources ingested: 0" not in text
    if path.name == "log.md":
        # More than one H2 entry → has post-bootstrap activity.
        h2_entries = re.findall(r"^## \[", text, flags=re.MULTILINE)
        return len(h2_entries) > 1
    return False


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Initialize a new LLM Wiki from this template."
    )
    parser.add_argument("name", help="The wiki topic (used in titles).")
    parser.add_argument(
        "--purpose",
        default=None,
        help="One-line description of what this wiki is for.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing wiki files even if they contain content.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    today = date.today().isoformat()

    if not args.force:
        for path in (INDEX_PATH, LOG_PATH):
            if wiki_has_content(path):
                print(
                    f"Refusing to overwrite {path.relative_to(REPO_ROOT)} — it appears to "
                    "contain post-bootstrap content. Re-run with --force to overwrite.",
                    file=sys.stderr,
                )
                return 1

    write(INDEX_PATH, render_index(args.name, today))
    write(LOG_PATH, render_log(today))
    write(OVERVIEW_PATH, render_overview(args.name, args.purpose, today))

    schema_updated = False
    if args.purpose and SCHEMA_PATH.exists():
        original = SCHEMA_PATH.read_text(encoding="utf-8")
        updated = update_schema_purpose(original, args.name, args.purpose)
        if updated != original:
            SCHEMA_PATH.write_text(updated, encoding="utf-8")
            schema_updated = True

    print(f"Bootstrapped wiki '{args.name}' on {today}.")
    print(f"  Wrote: {INDEX_PATH.relative_to(REPO_ROOT)}")
    print(f"  Wrote: {LOG_PATH.relative_to(REPO_ROOT)}")
    print(f"  Wrote: {OVERVIEW_PATH.relative_to(REPO_ROOT)}")
    if schema_updated:
        print(f"  Updated Purpose in: {SCHEMA_PATH.relative_to(REPO_ROOT)}")
    elif not args.purpose:
        print(
            "  Note: no --purpose given; edit schema/SCHEMA.md to set the wiki's "
            "purpose."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
