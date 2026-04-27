# LLM Wiki Template — Design Document

> **Purpose:** This document is a complete specification for building a GitHub repository template that bootstraps an agent-neutral, Obsidian-compatible LLM Wiki. Hand this to any coding agent (Claude Code, Codex, GitHub Copilot, or others) and it should be able to produce the full template repository from it.

> **Author context:** The author uses Python, VS Code, and Obsidian on macOS (primary) and Windows via WSL (secondary). They have access to Claude Code, GitHub Copilot, and OpenAI Codex, but the template must not be coupled to any single agent. The author has deep AWS expertise, which may be relevant for future extensions but is not required for the initial template.

---

## 1. What is an LLM Wiki?

An LLM Wiki is a pattern (originated by Andrej Karpathy, April 2026) for building personal or project-scoped knowledge bases where an LLM agent incrementally builds and maintains a persistent wiki from raw source materials. Instead of rediscovering knowledge via RAG on every query, the LLM compiles sources into structured, interlinked markdown pages. The wiki is a compounding artifact: cross-references are pre-built, contradictions are flagged at ingest time, and synthesis reflects everything ingested so far.

The human curates sources, directs analysis, and asks questions. The LLM does all the summarizing, cross-referencing, filing, and bookkeeping.

### 1.1 Three-Layer Architecture

| Layer           | Owner       | Description                                                                                                                                                                                               |
| --------------- | ----------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Raw sources** | Human       | Immutable source documents — articles, papers, notes, transcripts, images. The LLM reads from here but never modifies it.                                                                                 |
| **Wiki**        | LLM         | A directory of LLM-generated markdown files — summaries, entity pages, concept pages, comparisons, syntheses, an index, and a log. The LLM creates, updates, and maintains all of it. The human reads it. |
| **Schema**      | Human + LLM | A configuration document that tells the LLM how the wiki is structured, what conventions to follow, and what workflows to execute. Co-evolved over time.                                                  |

### 1.2 Three Core Operations

| Operation  | Description                                                                                                                                                                                             |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Ingest** | A new source is added to `raw/`. The LLM reads it, writes a summary page, updates relevant entity/concept pages, updates the index, and appends to the log. A single source may touch 10–15 wiki pages. |
| **Query**  | The human asks a question. The LLM reads the index, finds relevant pages, synthesizes an answer with citations. Good answers can be filed back into the wiki as synthesis pages.                        |
| **Lint**   | A health check. The LLM scans for contradictions, stale claims, orphan pages, missing cross-references, broken wikilinks, and content gaps. Suggests improvements.                                      |

---

## 2. Design Goals & Constraints

### 2.1 Must Have

- **Agent-neutral.** The template must work with Claude Code, OpenAI Codex, GitHub Copilot (Copilot Chat in VS Code or Copilot CLI), and any future agent that can read files. No agent-specific features in the core structure — agent config files are thin wrappers around a shared canonical schema.
- **Obsidian-native.** The wiki must render correctly in Obsidian with `[[wikilinks]]`, graph view, and Dataview queries working out of the box.
- **VS Code compatible.** The entire repo must be editable and navigable in VS Code. Markdown preview, terminal access for scripts, and workspace settings should be included.
- **Cross-platform.** Must work on macOS and Windows (via WSL). No shell scripts with bash-specific syntax. Python scripts must use `pathlib` for all path operations. No symlinks in the core structure (WSL can follow them, but native Windows integration can break).
- **Git-native.** The wiki is a git repo. Version history, branching, diffing, and collaboration come for free. The template must include a proper `.gitignore`.
- **Python tooling.** All helper scripts must be Python 3.10+. Minimal dependencies — standard library preferred, with a `pyproject.toml` for any extras.
- **Security-conscious.** No third-party dependencies that could execute arbitrary code at install time. No post-install hooks. No network calls from scripts unless explicitly invoked by the user. The template must be auditable by reading the source.
- **GitHub Template.** The repo is designed to be used via GitHub's "Use this template" feature. It must be self-contained and functional immediately after cloning.

### 2.2 Nice to Have

- A simple Python-based full-text search over wiki pages (using `sqlite3` FTS5) for when the wiki outgrows the index file.
- Obsidian Templater-compatible templates for new pages.
- A GitHub Actions workflow for automated lint checks on push.
- A `Makefile` or `justfile` with common commands (bootstrap, lint, search).

### 2.3 Explicitly Out of Scope

- Embedding-based / vector search. Keep it simple — index.md + optional FTS5 is enough for moderate scale.
- Any web UI, server process, or API layer.
- Integration with specific cloud services (S3, etc.) — that's for the user to add later.
- MCP server implementation. Users can add one if they want, but the base template should have zero server dependencies.

---

## 3. Repository Structure

```
llm-wiki-template/
│
├── raw/                            # Layer 1: Immutable source materials
│   ├── articles/                   # Web articles, blog posts, clippings
│   ├── papers/                     # Academic papers, reports
│   ├── notes/                      # Personal notes, meeting notes, transcripts
│   ├── data/                       # CSVs, JSON files, structured data
│   └── assets/                     # Downloaded images, PDFs, attachments
│       └── .gitkeep
│
├── wiki/                           # Layer 2: LLM-maintained knowledge base
│   ├── sources/                    # One summary page per ingested source
│   ├── entities/                   # People, organizations, tools, products
│   ├── concepts/                   # Ideas, frameworks, patterns, theories
│   ├── synthesis/                  # Cross-cutting analyses, comparisons, themes
│   ├── index.md                    # Master content catalog (see §5.1)
│   ├── log.md                      # Chronological operation record (see §5.2)
│   └── overview.md                 # High-level wiki summary / landing page
│
├── output/                         # Generated artifacts (reports, slide decks, etc.)
│   └── .gitkeep
│
├── _templates/                     # Page templates (Obsidian Templater compatible)
│   ├── source.md                   # Template for source summary pages
│   ├── entity.md                   # Template for entity pages
│   ├── concept.md                  # Template for concept pages
│   └── synthesis.md                # Template for synthesis pages
│
├── scripts/                        # Python helper tools
│   ├── __init__.py
│   ├── bootstrap.py                # Initialize wiki from template (see §7.1)
│   ├── lint.py                     # Deterministic wiki health checks (see §7.2)
│   └── search.py                   # FTS5 search over wiki pages (see §7.3)
│
├── schema/                         # Canonical wiki rules (single source of truth)
│   └── SCHEMA.md                   # The operating manual for any LLM agent (see §4)
│
├── CLAUDE.md                       # Agent wrapper → Claude Code (see §6.1)
├── AGENTS.md                       # Agent wrapper → Codex / OpenCode (see §6.2)
├── COPILOT.md                      # Agent wrapper → GitHub Copilot (see §6.3)
│
├── .obsidian/                      # Minimal Obsidian vault config (see §8)
│   ├── app.json
│   ├── appearance.json
│   └── graph.json
│
├── .vscode/                        # VS Code workspace settings
│   ├── settings.json
│   └── extensions.json             # Recommended extensions
│
├── .github/
│   ├── workflows/
│   │   └── lint.yml                # Optional: CI lint check on push
│   └── ISSUE_TEMPLATE/
│       └── source-request.md       # Template for suggesting new sources
│
├── .gitignore
├── pyproject.toml                  # Python project config + dependencies
├── LICENSE                         # MIT
└── README.md                       # Template documentation + quickstart
```

### 3.1 Directory Conventions

- `raw/` is **append-only from the human's perspective**. The LLM reads from it but never modifies it. Files here are the source of truth. Subdirectories are organizational — the LLM should not depend on specific subdirectory names.
- `wiki/` is **LLM-owned**. The human reads it; the LLM writes and maintains all of it. The human should not manually edit wiki pages unless correcting an error (and should note the correction in `log.md`).
- `output/` is for generated artifacts that don't belong in the wiki itself — slide decks, exported reports, charts, data files produced by queries.
- `_templates/` uses the underscore prefix so Obsidian sorts it to the top and Templater can find it. These are markdown templates with Templater syntax for dynamic fields.
- `schema/` contains the canonical rules. Agent-specific files (`CLAUDE.md`, `AGENTS.md`, `COPILOT.md`) in the repo root are thin wrappers that point here.

### 3.2 Placeholder Files

Every empty directory must contain a `.gitkeep` file so git tracks it. The bootstrap script (§7.1) should generate initial content for `wiki/index.md`, `wiki/log.md`, and `wiki/overview.md`.

---

## 4. Schema Specification (`schema/SCHEMA.md`)

This is the most important file in the template. It tells any LLM agent how to operate the wiki. The schema must be written as a self-contained document that an LLM can read and follow without any other context.

### 4.1 Required Sections

The schema must include all of the following sections. The initial template should provide sensible defaults for each, with clear `<!-- CUSTOMIZE: ... -->` comments where the user is expected to tailor the content for their domain.

#### 4.1.1 Purpose

A short paragraph describing what this wiki is about. This is the primary customization point — it scopes the LLM's behavior to a specific domain.

```markdown
## Purpose

<!-- CUSTOMIZE: Replace this with your wiki's purpose. Be specific about the domain,
     the types of sources you'll be ingesting, and what you want the wiki to help you
     understand. The more specific you are, the better the LLM will be at deciding
     what's relevant and how to organize it. -->

This wiki is a knowledge base about [TOPIC]. It tracks [WHAT], synthesizes
[FROM WHERE], and helps the maintainer understand [GOAL].
```

#### 4.1.2 Page Types

Define the types of pages in the wiki, their purpose, and their expected structure.

```markdown
## Page Types

### Source (`wiki/sources/`)
One page per ingested source. Summarizes the source, extracts key claims, and
links to relevant entity and concept pages.

### Entity (`wiki/entities/`)
A page for each notable person, organization, tool, product, or other named
entity that appears across multiple sources. Updated incrementally as new
sources mention the entity.

### Concept (`wiki/concepts/`)
A page for each important idea, framework, pattern, or theory. Cross-references
related concepts and the sources that discuss them.

### Synthesis (`wiki/synthesis/`)
Cross-cutting analysis pages — comparisons, timelines, theme analyses, or
answers to significant queries that are worth preserving. These are the
highest-value pages in the wiki.
```

#### 4.1.3 Frontmatter Specification

Every wiki page must include YAML frontmatter. Define the required and optional fields per page type.

```markdown
## Frontmatter

All wiki pages must include YAML frontmatter with the following fields:

### Required (all page types)
- `type`: One of `source`, `entity`, `concept`, `synthesis`
- `title`: Human-readable page title
- `created`: ISO 8601 date (YYYY-MM-DD) when the page was first created
- `updated`: ISO 8601 date (YYYY-MM-DD) of the last modification
- `tags`: List of relevant tags (lowercase, hyphenated)

### Required (source pages only)
- `source_file`: Relative path to the raw source in `raw/`
- `source_type`: One of `article`, `paper`, `note`, `transcript`, `data`, `other`
- `source_date`: Date of the original source (if known), otherwise `unknown`
- `source_url`: Original URL (if applicable), otherwise omit

### Optional (all page types)
- `confidence`: One of `high`, `medium`, `low` — the LLM's assessment of
  how well-supported the page content is
- `status`: One of `active`, `stale`, `disputed` — set by lint operations
- `related`: List of `[[wikilinks]]` to strongly related pages
```

#### 4.1.4 Wikilink Conventions

```markdown
## Linking

- Use Obsidian-style `[[wikilinks]]` for all internal references.
- Link text should match the target page's filename without extension.
- When referencing a specific section, use `[[PageName#Section]]`.
- Every entity and concept mentioned on a page should be linked on first
  mention. Do not over-link — once per page is sufficient.
- Do NOT use standard markdown links (`[text](url)`) for internal wiki
  references. Reserve those for external URLs only.
```

#### 4.1.5 Ingest Workflow

```markdown
## Ingest Workflow

When the human adds a new source to `raw/` and asks you to ingest it:

1. **Read** the source completely.
2. **Discuss** key takeaways with the human. Ask if there are specific
   aspects to emphasize or de-emphasize. (Skip this step if the human
   has requested batch/unattended ingestion.)
3. **Create** a source summary page in `wiki/sources/`. Use the source
   template from `_templates/source.md`.
4. **Update or create** entity pages in `wiki/entities/` for every notable
   entity mentioned. Add new information from this source. Note where it
   confirms or contradicts existing content.
5. **Update or create** concept pages in `wiki/concepts/` for every
   important idea discussed. Cross-reference with existing concepts.
6. **Update** `wiki/index.md` — add the new source page and any new
   entity/concept pages to the appropriate sections.
7. **Append** to `wiki/log.md` with a timestamped entry recording what
   was ingested and what pages were created or updated.
8. **Update** `wiki/overview.md` if the new source materially changes
   the high-level picture.

### Ingest Principles
- Prefer updating existing pages over creating new ones. Check the index
  first to see if an entity or concept page already exists.
- When new information contradicts existing wiki content, do NOT silently
  overwrite. Add a "Contradictions" or "Disputed" section and note both
  claims with their source references.
- Include `> [!source]` callouts (Obsidian callout syntax) when attributing
  a specific claim to a specific source.
- Keep source summaries to 300–800 words. Entity and concept pages can
  grow longer as more sources contribute to them.
```

#### 4.1.6 Query Workflow

```markdown
## Query Workflow

When the human asks a question:

1. **Read** `wiki/index.md` to identify relevant pages.
2. **Read** the relevant pages. Follow wikilinks to pull in additional
   context as needed.
3. **Synthesize** an answer. Cite specific wiki pages using `[[wikilinks]]`.
   If the wiki doesn't contain enough information, say so explicitly and
   suggest what sources might fill the gap.
4. **Offer to file** the answer. If the answer represents a meaningful
   synthesis (comparison, analysis, connection between topics), ask the
   human if they'd like to save it as a synthesis page in `wiki/synthesis/`.
5. If filed, **update** `wiki/index.md` and **append** to `wiki/log.md`.
```

#### 4.1.7 Lint Workflow

```markdown
## Lint Workflow

When the human requests a lint pass (or periodically as maintenance):

1. **Broken links**: Find `[[wikilinks]]` that point to nonexistent pages.
   Offer to create stub pages or fix the links.
2. **Orphan pages**: Find wiki pages with no inbound links from other pages.
   Suggest where they could be cross-referenced.
3. **Stale content**: Identify pages whose `updated` date is significantly
   older than related pages that have been updated more recently.
4. **Contradictions**: Look for claims on different pages that conflict.
   Flag them and suggest resolution.
5. **Missing frontmatter**: Check all pages for required frontmatter fields.
   Fix any that are missing.
6. **Missing concepts**: Look for important terms mentioned across multiple
   pages that don't yet have their own concept page.
7. **Index consistency**: Verify that every page in `wiki/` is listed in
   `wiki/index.md` and that there are no index entries pointing to
   deleted pages.
8. **Report** findings as a structured summary. Append a lint entry to
   `wiki/log.md`.
```

#### 4.1.8 Naming Conventions

```markdown
## Naming Conventions

- Filenames: lowercase, hyphenated, no spaces. Example: `attention-mechanism.md`
- Entity pages: use the most common name for the entity.
  Example: `openai.md` not `open-ai-inc.md`
- Concept pages: use the concept name, not a sentence.
  Example: `transformer-architecture.md` not `how-transformers-work.md`
- Source pages: use a descriptive slug derived from the source title.
  Example: `scaling-laws-for-neural-language-models.md`
- Synthesis pages: use a descriptive name for the analysis.
  Example: `comparison-gpt4-vs-claude-opus.md`
```

### 4.2 Extensibility

The schema should include a section at the end:

```markdown
## Custom Extensions

<!-- Add your own conventions, workflows, or page types below.
     The sections above are the core operating rules. Anything you add here
     will also be followed by the LLM agent. -->
```

---

## 5. Index and Log Specifications

### 5.1 `wiki/index.md`

The index is the wiki's table of contents. It is the first file the LLM reads when answering a query. Structure:

```markdown
---
type: meta
title: Wiki Index
updated: 2026-04-27
---

# Wiki Index

## Sources
<!-- One entry per ingested source, sorted by ingest date (newest first) -->
| Page                 | Source Type | Date Ingested | Summary              |
| -------------------- | ----------- | ------------- | -------------------- |
| [[source-page-name]] | article     | 2026-04-27    | One-line description |

## Entities
<!-- Alphabetical -->
- [[entity-name]] — One-line description

## Concepts
<!-- Alphabetical -->
- [[concept-name]] — One-line description

## Synthesis
<!-- Sorted by creation date, newest first -->
- [[synthesis-name]] — One-line description

## Statistics
- Total sources ingested: 0
- Total wiki pages: 3 (index, log, overview)
- Last ingest: N/A
- Last lint: N/A
```

### 5.2 `wiki/log.md`

The log is chronological and append-only. Each entry uses a consistent format parseable by grep/awk:

```markdown
---
type: meta
title: Wiki Log
updated: 2026-04-27
---

# Wiki Log

<!-- Entries are prepended (newest first). Each entry starts with an H2
     using the format: ## [YYYY-MM-DD] operation | description
     This makes the log parseable with: grep "^## \[" log.md | head -5 -->

## [2026-04-27] init | Wiki initialized from template
- Bootstrap completed
- Created: index.md, log.md, overview.md
- Schema: schema/SCHEMA.md
```

---

## 6. Agent Wrapper Files

Each agent wrapper file lives in the repo root (where agents expect to find them) and follows a consistent pattern: a brief orientation, a pointer to the canonical schema, and any agent-specific instructions.

### 6.1 `CLAUDE.md` (Claude Code)

```markdown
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

## Claude Code Specific
- Use `/wiki-ingest`, `/wiki-query`, `/wiki-lint` as slash command conventions.
- When creating or updating pages, write the full file content — do not use
  partial edits that could corrupt frontmatter.
- Prefer `cat` to read files and write full replacements with heredocs or
  Python file writes.
```

### 6.2 `AGENTS.md` (Codex / OpenCode / others)

```markdown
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
```

### 6.3 `COPILOT.md` (GitHub Copilot)

Same structure as AGENTS.md. Copilot Chat in VS Code and Copilot CLI both
read instruction files from the workspace. The content is identical to
AGENTS.md but the separate file ensures discoverability. If GitHub Copilot
adopts a different convention for workspace instructions in the future,
this file can be adapted without affecting the others.

> **Implementation note:** CLAUDE.md, AGENTS.md, and COPILOT.md must all
> contain identical references to `schema/SCHEMA.md`. The agent-specific
> sections should be minimal. If you find yourself duplicating schema
> rules into these files, stop — put it in SCHEMA.md instead.

---

## 7. Python Scripts

All scripts must meet these requirements:

- Python 3.10+ (use modern syntax: `match`, `|` union types, etc.)
- Use `pathlib.Path` for all file operations (cross-platform)
- Zero external dependencies for core functionality (standard library only)
- Include `if __name__ == "__main__":` with `argparse` for CLI usage
- Include module-level docstrings explaining purpose and usage
- Type hints throughout

### 7.1 `scripts/bootstrap.py`

**Purpose:** Initialize a new wiki from the template. Run once after cloning.

**Interface:**

```
python scripts/bootstrap.py "My Wiki Topic" --purpose "A knowledge base about ..."
```

**Behavior:**

1. Accept a required `name` argument (the wiki topic) and an optional `--purpose` string.
2. Update `schema/SCHEMA.md` — replace the placeholder in the Purpose section with the provided purpose string.
3. Generate initial `wiki/index.md` with empty tables and the wiki name in the title.
4. Generate initial `wiki/log.md` with a single bootstrap entry timestamped to now.
5. Generate initial `wiki/overview.md` with the wiki name, purpose, and a note that no sources have been ingested yet.
6. Print a summary of what was created.
7. Do NOT modify any files outside of `wiki/` and `schema/`. Do NOT make network calls. Do NOT install anything.

**Edge cases:**

- If `wiki/index.md` already exists and contains entries beyond the bootstrap state, refuse to overwrite and print a warning. Support a `--force` flag to override.
- If no `--purpose` is provided, leave the placeholder in SCHEMA.md with a comment telling the user to fill it in.

### 7.2 `scripts/lint.py`

**Purpose:** Run deterministic (non-LLM) health checks on the wiki. This catches structural issues that don't require semantic understanding.

**Interface:**

```
python scripts/lint.py [--fix] [--format json|text]
```

**Checks to implement:**

1. **Broken wikilinks:** Scan all `.md` files in `wiki/` for `[[...]]` patterns. Check that each target file exists. Report broken links with file and line number.
2. **Orphan pages:** Find pages in `wiki/` subdirectories that have zero inbound `[[wikilinks]]` from other pages (excluding index.md and log.md).
3. **Missing frontmatter:** Parse YAML frontmatter from every wiki page. Check for required fields per page type (as defined in §4.1.3). Report missing fields.
4. **Index consistency:** Verify that every `.md` file in `wiki/sources/`, `wiki/entities/`, `wiki/concepts/`, `wiki/synthesis/` is listed in `wiki/index.md`. Also verify that every link in the index points to an existing file.
5. **Empty pages:** Flag pages that have frontmatter but no meaningful body content (less than 50 characters of non-frontmatter text).
6. **Filename conventions:** Check that all filenames in `wiki/` match the naming conventions (lowercase, hyphenated, no spaces, `.md` extension).

**Output:** By default, print a human-readable report to stdout. With `--format json`, output structured JSON for CI integration. With `--fix`, automatically fix what can be fixed (e.g., add missing `.gitkeep` files, normalize filenames) and report what was fixed vs. what needs manual attention.

**Return code:** Exit 0 if no issues found, exit 1 if issues found (for CI usage).

### 7.3 `scripts/search.py`

**Purpose:** Full-text search over wiki pages using SQLite FTS5. This is optional tooling for when the wiki outgrows the index file (~100+ pages).

**Interface:**

```
python scripts/search.py "query terms" [--rebuild] [--top N]
```

**Behavior:**

1. On first run or with `--rebuild`, scan all `.md` files in `wiki/`, strip frontmatter, and index the body text into a SQLite FTS5 table stored at `wiki/.search.db`.
2. Query the FTS5 index and return the top N results (default 10) with filename, a snippet of matching text, and a BM25 relevance score.
3. The database file should be listed in `.gitignore` — it's a derived artifact, not source material.

**Dependencies:** None beyond standard library (`sqlite3` supports FTS5 natively in Python 3.10+).

---

## 8. Obsidian Configuration

Include a minimal `.obsidian/` directory that sets up the vault for wiki usage. Do not include plugin data or theme files — keep it to core settings only.

### 8.1 `app.json`

```json
{
  "attachmentFolderPath": "raw/assets",
  "newLinkFormat": "shortest",
  "useMarkdownLinks": false,
  "showFrontmatter": true,
  "defaultViewMode": "preview"
}
```

Key settings:

- `attachmentFolderPath`: Downloaded attachments go to `raw/assets/` — keeps them in the immutable source layer.
- `useMarkdownLinks: false`: Ensures Obsidian creates `[[wikilinks]]`, not markdown links.
- `newLinkFormat: "shortest"`: Uses shortest unique path for wikilinks (avoids full paths like `wiki/concepts/foo`).

### 8.2 `graph.json`

```json
{
  "collapse-filter": true,
  "search": "",
  "showTags": false,
  "showAttachments": false,
  "hideUnresolved": false,
  "showOrphans": true,
  "collapse-color-groups": true,
  "colorGroups": [
    { "query": "path:wiki/sources", "color": { "a": 1, "rgb": 3447003 } },
    { "query": "path:wiki/entities", "color": { "a": 1, "rgb": 8388608 } },
    { "query": "path:wiki/concepts", "color": { "a": 1, "rgb": 32768 } },
    { "query": "path:wiki/synthesis", "color": { "a": 1, "rgb": 16750848 } }
  ],
  "collapse-display": true,
  "showArrow": true,
  "textFadeMultiplier": 0,
  "nodeSizeMultiplier": 1,
  "lineSizeMultiplier": 1,
  "collapse-forces": true,
  "centerStrength": 0.5,
  "repelStrength": 10,
  "linkStrength": 1,
  "linkDistance": 250
}
```

This gives each page type a distinct color in the graph view and sets reasonable defaults for graph layout.

### 8.3 `.vscode/settings.json`

```json
{
  "files.exclude": {
    "**/.obsidian": true,
    "**/wiki/.search.db": true
  },
  "editor.wordWrap": "on",
  "markdown.preview.breaks": true,
  "[markdown]": {
    "editor.defaultFormatter": null,
    "editor.quickSuggestions": {
      "other": true,
      "comments": false,
      "strings": false
    }
  },
  "python.defaultInterpreterPath": "python3"
}
```

### 8.4 `.vscode/extensions.json`

```json
{
  "recommendations": [
    "yzhang.markdown-all-in-one",
    "ms-python.python",
    "ms-python.vscode-pylance"
  ]
}
```

---

## 9. Templates (`_templates/`)

Each template uses Obsidian Templater syntax (`<% ... %>`) for dynamic fields. If the user doesn't use Templater, the templates still serve as structural references for the LLM agent.

### 9.1 `_templates/source.md`

```markdown
---
type: source
title: "<% tp.file.title %>"
created: <% tp.date.now("YYYY-MM-DD") %>
updated: <% tp.date.now("YYYY-MM-DD") %>
source_file: "raw/"
source_type: article
source_date: unknown
source_url: ""
tags: []
confidence: medium
---

# <% tp.file.title %>

## Summary
<!-- 2-4 paragraph summary of the source's main points -->

## Key Claims
<!-- Bulleted list of the most important claims made in this source.
     Each claim should be a single sentence. -->

## Entities Mentioned
<!-- List entities with wikilinks: [[entity-name]] -->

## Concepts Discussed
<!-- List concepts with wikilinks: [[concept-name]] -->

## Quotes & Evidence
<!-- Notable direct quotes or specific data points worth preserving.
     Use blockquotes (>) for direct quotes with page/section references. -->

## Notes
<!-- Any additional context, caveats, or observations about this source. -->
```

### 9.2 `_templates/entity.md`

```markdown
---
type: entity
title: "<% tp.file.title %>"
created: <% tp.date.now("YYYY-MM-DD") %>
updated: <% tp.date.now("YYYY-MM-DD") %>
tags: []
confidence: medium
---

# <% tp.file.title %>

## Overview
<!-- 1-2 paragraph description of this entity and why it's relevant
     to the wiki's domain. -->

## Key Facts
<!-- Bulleted list of the most important facts about this entity.
     Attribute each fact to its source with [[wikilinks]]. -->

## Relationships
<!-- How this entity connects to other entities and concepts in the wiki. -->

## Source References
<!-- List all source pages that mention this entity. -->
- [[source-page]]

## Timeline
<!-- Optional: chronological list of significant events related to this entity. -->
```

### 9.3 `_templates/concept.md`

```markdown
---
type: concept
title: "<% tp.file.title %>"
created: <% tp.date.now("YYYY-MM-DD") %>
updated: <% tp.date.now("YYYY-MM-DD") %>
tags: []
confidence: medium
---

# <% tp.file.title %>

## Definition
<!-- Clear, concise definition of this concept. -->

## Explanation
<!-- Longer explanation with context. How does this concept fit into
     the broader domain? -->

## Related Concepts
<!-- Wikilinks to related concept pages, with a one-line note on
     the relationship. -->

## Sources
<!-- Which sources discuss this concept? -->
- [[source-page]] — brief note on what this source says about the concept

## Open Questions
<!-- What's still unclear or debated about this concept? -->
```

### 9.4 `_templates/synthesis.md`

```markdown
---
type: synthesis
title: "<% tp.file.title %>"
created: <% tp.date.now("YYYY-MM-DD") %>
updated: <% tp.date.now("YYYY-MM-DD") %>
tags: []
confidence: medium
---

# <% tp.file.title %>

## Question / Thesis
<!-- What question does this synthesis answer, or what thesis does it argue? -->

## Analysis
<!-- The core analysis. Reference wiki pages with [[wikilinks]]
     and attribute claims to specific sources. -->

## Evidence
<!-- Key supporting evidence, organized by source or by argument. -->

## Counterarguments / Limitations
<!-- What are the weaknesses of this analysis?
     Where does the evidence conflict? -->

## Conclusion
<!-- Summary of findings. -->

## Pages Referenced
<!-- List all wiki pages cited in this synthesis. -->
```

---

## 10. Git Configuration

### 10.1 `.gitignore`

```gitignore
# Obsidian
.obsidian/workspace.json
.obsidian/plugins/
.obsidian/themes/
.obsidian/hotkeys.json
.obsidian/core-plugins-migration.json

# Search index (derived artifact)
wiki/.search.db

# Python
__pycache__/
*.pyc
*.pyo
.venv/
*.egg-info/
dist/
build/

# OS
.DS_Store
Thumbs.db
Desktop.ini

# IDE
.idea/
*.swp
*.swo
*~

# Environment
.env
.env.local
```

### 10.2 `pyproject.toml`

```toml
[project]
name = "llm-wiki-tools"
version = "0.1.0"
description = "Helper scripts for LLM Wiki template"
requires-python = ">=3.10"
license = { text = "MIT" }

# No dependencies for core functionality.
# All scripts use Python standard library only.
dependencies = []

[project.optional-dependencies]
dev = [
    "ruff",      # Linting
    "mypy",      # Type checking
]
```

---

## 11. README.md

The README should include:

1. **One-paragraph description** of what this template is and what the LLM Wiki pattern is.
2. **Prerequisites**: Python 3.10+, Obsidian (optional but recommended), an LLM coding agent (any).
3. **Quickstart**:
   - Click "Use this template" on GitHub (or `git clone`)
   - `python scripts/bootstrap.py "My Topic" --purpose "A knowledge base about ..."`
   - Open the folder in Obsidian as a vault
   - Open the folder in your preferred LLM agent
   - Drop a source file into `raw/` and tell the agent to ingest it
4. **Agent setup**: Brief instructions for Claude Code, Codex, Copilot, and generic agents. Each says: "The agent will read `CLAUDE.md` / `AGENTS.md` / `COPILOT.md` automatically, which points to the full schema."
5. **Scripts**: Usage for `bootstrap.py`, `lint.py`, `search.py`.
6. **Customization**: How to edit `schema/SCHEMA.md` for your domain.
7. **FAQ**: Common questions (Can I use this without Obsidian? Yes. Can I use this with [agent X]? Yes, if it can read files. How do I add a new page type? Edit SCHEMA.md.)
8. **Credits**: Link to Karpathy's gist. MIT license.

---

## 12. Implementation Sequence

When building this template, follow this order:

1. **Create the directory structure** (§3) with all `.gitkeep` files.
2. **Write `schema/SCHEMA.md`** (§4) — this is the foundation.
3. **Write the agent wrapper files** (§6) — CLAUDE.md, AGENTS.md, COPILOT.md.
4. **Write the templates** (§9) — source.md, entity.md, concept.md, synthesis.md.
5. **Write `scripts/bootstrap.py`** (§7.1) — the first script a user runs.
6. **Write `scripts/lint.py`** (§7.2) — the most immediately useful script.
7. **Write `scripts/search.py`** (§7.3) — can be deferred but include at least a stub.
8. **Create `.obsidian/` config files** (§8).
9. **Create `.vscode/` config files** (§8.3, §8.4).
10. **Create `.gitignore`** (§10.1) and `pyproject.toml` (§10.2).
11. **Create `.github/workflows/lint.yml`** — a simple workflow that runs `python scripts/lint.py --format json` on push.
12. **Write `README.md`** (§11).
13. **Run the bootstrap script** to generate initial wiki files, then verify the structure.
14. **Test in Obsidian** — open as vault, check graph view, verify wikilinks resolve.
15. **Test with at least one agent** — ingest a sample source, run a query, run a lint.
16. **Mark the repo as a GitHub template** in the repository settings.

---

## 13. Testing Criteria

The template is complete when:

- [ ] `python scripts/bootstrap.py "Test Wiki" --purpose "A test"` runs without errors and creates valid index, log, and overview files.
- [ ] `python scripts/lint.py` runs clean on a freshly bootstrapped wiki (exit code 0).
- [ ] `python scripts/lint.py` correctly detects a broken wikilink, an orphan page, and missing frontmatter when those conditions are introduced.
- [ ] `python scripts/search.py "test" --rebuild` creates the search database and returns results when content exists.
- [ ] Opening the repo in Obsidian as a vault shows the correct graph colors, wikilinks resolve, and the attachment folder is set to `raw/assets/`.
- [ ] Opening the repo in VS Code shows recommended extensions and markdown settings.
- [ ] An LLM agent (any) reading CLAUDE.md or AGENTS.md can find and follow SCHEMA.md without additional prompting.
- [ ] All Python scripts pass `ruff check` and `mypy --strict` with zero errors.
- [ ] The `.gitignore` correctly excludes Obsidian workspace files, Python caches, search DB, and OS files.
- [ ] The repo can be used as a GitHub template and produces a functional wiki after cloning + bootstrap.
