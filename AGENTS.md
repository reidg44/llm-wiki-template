# LLM Wiki — Agent Instructions

You are maintaining an LLM Wiki. Read `schema/SCHEMA.md` for the complete
operating rules — page types, frontmatter conventions, ingest/query/lint
workflows, and naming conventions. Follow them precisely.

## Quick Orientation
- `raw/` — immutable source materials. Read, never modify.
- `wiki/` — your workspace. You create and maintain everything here.
- `wiki/index.md` — read this first when answering queries.
- `wiki/log.md` — append here after every operation.
- `_templates/` — use these when creating new pages.
- `scripts/` — Python helpers. Run `python scripts/lint.py` for deterministic checks.
