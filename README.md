# LLM Wiki Template

A GitHub repository template that bootstraps an agent-neutral, Obsidian-compatible
**LLM Wiki** — a personal or project-scoped knowledge base that an LLM agent
incrementally builds and maintains from raw source material. Instead of
re-running RAG against the same corpus every query, an LLM compiles your
sources into a structured, interlinked markdown graph: cross-references are
pre-built, contradictions are flagged at ingest, and synthesis reflects
everything ingested so far. (Pattern originated by
[Andrej Karpathy, April 2026](https://gist.github.com/karpathy).)

## What's Inside

```
raw/         Immutable source materials (you add files here)
wiki/        LLM-maintained knowledge base (the agent writes here)
_templates/  Page templates for new source/entity/concept/synthesis pages
schema/      SCHEMA.md — canonical operating manual for any LLM agent
scripts/     bootstrap.py, lint.py, search.py (Python 3.10+, stdlib only)
```

## Prerequisites

- **Python 3.10+** for the helper scripts (`pathlib`, modern type hints, `match`)
- **An LLM coding agent** that can read files (Claude Code, OpenAI Codex,
  GitHub Copilot, Cursor, or any future agent — the template is
  agent-neutral)
- **Obsidian** (optional but recommended) for graph view, wikilink
  navigation, and Dataview queries

## Quickstart

1. Click **Use this template** on GitHub (or `git clone` the repo).
2. Bootstrap the wiki with your topic and purpose:

   ```sh
   python scripts/bootstrap.py "My Wiki Topic" \
       --purpose "A knowledge base about X, drawing on Y, to help me understand Z."
   ```

3. Open the folder in Obsidian as a vault (graph colors are pre-configured).
4. Open the same folder in your preferred LLM coding agent. The agent will
   read `CLAUDE.md`, `AGENTS.md`, or `COPILOT.md` automatically — each points
   to the canonical `schema/SCHEMA.md`.
5. Drop a source file into `raw/articles/`, `raw/papers/`, or `raw/notes/`,
   and tell the agent to **ingest** it. The agent will summarize it,
   cross-link to entity and concept pages, update the index, and append to
   the log.
6. Ask questions with **query**, run a periodic **lint** to catch broken
   links and stale content. See `schema/SCHEMA.md` for the workflow details.

## Agent Setup

The repo ships with three identical agent-instruction files in the root
(`CLAUDE.md`, `AGENTS.md`, `COPILOT.md`). Each is a thin wrapper that points
the agent at `schema/SCHEMA.md`. You don't need to configure anything — most
agents pick these up automatically.

| Agent                        | File the agent reads first |
| ---------------------------- | -------------------------- |
| Claude Code                  | `CLAUDE.md`                |
| OpenAI Codex / OpenCode      | `AGENTS.md`                |
| GitHub Copilot (Chat or CLI) | `COPILOT.md`               |
| Other / custom agent         | `schema/SCHEMA.md` directly |

If an agent supports slash commands or named operations, three are
recommended by convention: **wiki-ingest**, **wiki-query**, **wiki-lint**.

## Scripts

All scripts use the Python standard library only — no dependencies to
install for core functionality.

### `scripts/bootstrap.py`

Initialize the wiki. Run once after cloning.

```sh
python scripts/bootstrap.py "Climate Modeling" \
    --purpose "Tracks IPCC reports, climate-model papers, and their critiques."
```

Writes `wiki/index.md`, `wiki/log.md`, `wiki/overview.md`, and substitutes
your purpose into `schema/SCHEMA.md`. Refuses to overwrite a populated
wiki unless you pass `--force`.

### `scripts/lint.py`

Deterministic structural checks — broken wikilinks, orphan pages, missing
frontmatter, index inconsistencies, empty pages, filename conventions.

```sh
python scripts/lint.py                 # human-readable report
python scripts/lint.py --format json   # for CI
python scripts/lint.py --fix           # apply automatic repairs
```

Exit code is `0` if clean, `1` if any issues remain. The included GitHub
Actions workflow (`.github/workflows/lint.yml`) runs this on push.

### `scripts/search.py`

Optional FTS5 full-text search for when the wiki outgrows the index file.

```sh
python scripts/search.py "transformer attention" --top 5
python scripts/search.py --rebuild     # force re-index
```

The search database (`wiki/.search.db`) is git-ignored — it's a derived
artifact.

## Customization

The single most important customization is the **Purpose** section of
`schema/SCHEMA.md`. The bootstrap script writes a starting paragraph; refine
it as you learn what the wiki should be about. The schema also has a
`## Custom Extensions` section at the bottom for project-specific
conventions, additional page types, or extra workflows — anything you
add there will be followed by the LLM agent.

To add new page types: edit `schema/SCHEMA.md` and add a matching template
in `_templates/`. The lint script will pick up the new type via its
frontmatter `type:` field.

## FAQ

**Can I use this without Obsidian?** Yes. The wiki is plain markdown with
YAML frontmatter and `[[wikilinks]]`. Obsidian gives you a nice graph view
and resolves links automatically, but every other tool (VS Code, plain
text editors, GitHub's web UI) renders the wiki fine.

**Can I use this with [agent X]?** Yes, if it can read files. The schema
is in plain markdown and the three agent wrapper files are interchangeable.
For agents not in the table above, point them at `schema/SCHEMA.md`
directly.

**How do I add a new page type?** Edit `schema/SCHEMA.md` (the *Page Types*
and *Frontmatter* sections), drop a template in `_templates/`, and update
`scripts/lint.py`'s `ALLOWED_TYPES` constant if you want lint to recognize
it.

**Why no embedding-based search?** Out of scope for this template. The
wiki's whole point is that the LLM pre-builds the cross-references at
ingest, so the index plus optional FTS5 covers retrieval up to a few
hundred pages. Add embeddings later if you actually outgrow that.

**Can I use the wiki across multiple machines?** Yes — it's a git repo.
Push, pull, branch, and merge as usual. The `.gitignore` excludes
machine-specific Obsidian state (`workspace.json`, plugin data) and the
derived search database.

## Credits

- Pattern: [Andrej Karpathy's LLM Wiki gist](https://gist.github.com/karpathy)
  (April 2026).
- Template: MIT licensed. See [LICENSE](LICENSE).
