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

### 1. Create a new repo from this template

Pick whichever of these you prefer — they all produce the same result:

```sh
# Option A: GitHub CLI (recommended — fastest, no browser)
gh repo create my-wiki \
    --template reidgeyer/llm-wiki-template \
    --private --clone
cd my-wiki

# Option B: GitHub web UI
# Visit https://github.com/reidgeyer/llm-wiki-template
# Click "Use this template" → "Create a new repository"
# Then: git clone <your-new-repo-url> && cd <repo>

# Option C: Plain clone if you don't want a GitHub repo at all
git clone https://github.com/reidgeyer/llm-wiki-template.git my-wiki
cd my-wiki
rm -rf .git && git init   # detach from the template's history
```

Replace `reidgeyer/llm-wiki-template` with whatever GitHub user/org actually
owns the template. `gh repo create --template` requires `gh auth login`
once.

### 2. Bootstrap the wiki

```sh
python scripts/bootstrap.py "My Wiki Topic" \
    --purpose "A knowledge base about X, drawing on Y, to help me understand Z."
```

This writes `wiki/index.md`, `wiki/log.md`, `wiki/overview.md`, and
substitutes your topic+purpose into `schema/SCHEMA.md`. Standard library
only — no `pip install` needed.

### 3. Wire up Obsidian (optional but recommended)

Obsidian treats any folder as a vault, so you don't import or sync
anything — you just open the folder.

1. Install [Obsidian](https://obsidian.md/download) if you don't have it.
2. Launch Obsidian → **Open folder as vault** → pick the repo folder.
   Obsidian will prompt: "Trust author and enable plugins?" — say yes
   only if you want community plugins; the template doesn't require any.
3. The repo ships with `.obsidian/app.json`, `appearance.json`, and
   `graph.json` already configured:
   - Wikilinks use `[[shortest-path]]` format (matches what agents
     produce).
   - Attachments go to `raw/assets/` (keeps them in the immutable layer).
   - Graph view colors each page type — sources blue, entities red,
     concepts green, synthesis orange. Open the graph with `Ctrl/Cmd+G`.
4. Recommended built-in plugins to enable in **Settings → Core plugins**:
   **Backlinks**, **Outgoing links**, **Graph view**, **Tag pane**,
   **Templates** (point it at `_templates/`).
5. Recommended community plugins (optional): **Templater** (the
   templates use its `<% tp.* %>` syntax for date/title fields) and
   **Dataview** (lets you write SQL-ish queries against the wiki's
   frontmatter). Both live in **Settings → Community plugins → Browse**.
6. Per-machine Obsidian state (`workspace.json`, plugin data, hotkeys,
   themes) is git-ignored — your vault config travels with the repo,
   but your local layout doesn't pollute it.

### 4. Wire up your LLM coding agent

Open the same folder in your agent of choice. The agent picks up
instructions automatically:

| Agent                        | File the agent reads first     |
| ---------------------------- | ------------------------------ |
| Claude Code                  | `CLAUDE.md`                    |
| OpenAI Codex / OpenCode      | `AGENTS.md`                    |
| GitHub Copilot (Chat or CLI) | `COPILOT.md`                   |
| Cursor / Windsurf / other    | `AGENTS.md` (most read it)     |
| Anything else                | Point it at `schema/SCHEMA.md` |

All three wrapper files are short and identical apart from agent-specific
notes — they delegate to `schema/SCHEMA.md`, which is the actual operating
manual.

### 5. Ingest your first source

Drop a file into `raw/articles/`, `raw/papers/`, `raw/notes/`, etc., and
ask your agent to ingest it (e.g. "ingest the new article in
`raw/articles/`"). The agent will:

- Read the source.
- Write a summary page to `wiki/sources/`.
- Update or create entity pages in `wiki/entities/` and concept pages in
  `wiki/concepts/`.
- Update `wiki/index.md` and append to `wiki/log.md`.

A single ingest typically touches 5–15 wiki pages.

### 6. Query and lint

Ask the agent any question — it reads `wiki/index.md` first to find
relevant pages. Periodically run `python scripts/lint.py` to catch
broken wikilinks, orphan pages, and missing frontmatter. Or ask the
agent to do a full **lint** pass, which adds semantic checks
(stale content, contradictions, missing concepts) on top.

## Slash Command Convention

If your agent supports slash commands or named operations, three names are
suggested by convention so workflows feel the same across agents:
**wiki-ingest**, **wiki-query**, **wiki-lint**. They map directly to the
three workflows in `schema/SCHEMA.md`.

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

**How do I add a new page type?** Edit `schema/SCHEMA.md` (the _Page Types_
and _Frontmatter_ sections), drop a template in `_templates/`, and update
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

**Do I have to use Templater?** No. The `<% tp.* %>` syntax in
`_templates/*.md` is only interpreted when Obsidian's Templater plugin
expands a new note; if you don't use Templater, the templates still serve
as structural references for the LLM agent, which fills in the dates and
titles itself.

**Can my Obsidian vault live somewhere other than the git repo?** Not
recommended — the wiki _is_ the repo. The vault, the schema, and the
scripts all live together so an agent has one place to look. If you want
to combine this wiki with notes from another project, open both vaults
side-by-side in Obsidian rather than merging them.

**How do I sync between desktop Obsidian and Obsidian on mobile?** Push
the repo to GitHub, then on mobile use [Working Copy](https://workingcopy.app/)
(iOS) or any git client (Android) to clone it into Obsidian's vault
directory. Obsidian Sync (the paid service) also works but isn't necessary.

## Credits

- Pattern: [Andrej Karpathy's LLM Wiki gist](https://gist.github.com/karpathy)
  (April 2026).
- Template: MIT licensed. See [LICENSE](LICENSE).
