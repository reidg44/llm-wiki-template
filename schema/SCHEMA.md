# LLM Wiki — Schema

> This is the canonical operating manual for any LLM agent working in this
> repository. It defines page types, frontmatter conventions, naming rules,
> and the three core workflows (ingest, query, lint). Agent-specific files
> in the repo root (`CLAUDE.md`, `AGENTS.md`, `COPILOT.md`) are thin wrappers
> that point here. Read this document fully before performing any operation
> on the wiki.

## Purpose

<!-- CUSTOMIZE: Replace this with your wiki's purpose. Be specific about the domain,
     the types of sources you'll be ingesting, and what you want the wiki to help you
     understand. The more specific you are, the better the LLM will be at deciding
     what's relevant and how to organize it. -->

This wiki is a knowledge base about [TOPIC]. It tracks [WHAT], synthesizes
[FROM WHERE], and helps the maintainer understand [GOAL].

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

## Linking

- Use Obsidian-style `[[wikilinks]]` for all internal references.
- Link text should match the target page's filename without extension.
- When referencing a specific section, use `[[PageName#Section]]`.
- Every entity and concept mentioned on a page should be linked on first
  mention. Do not over-link — once per page is sufficient.
- Do NOT use standard markdown links (`[text](url)`) for internal wiki
  references. Reserve those for external URLs only.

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

For deterministic structural checks (broken wikilinks, missing frontmatter,
filename conventions, index consistency) prefer running
`python scripts/lint.py` first — it covers the mechanical issues and frees
you to focus on the semantic ones (stale content, contradictions, missing
concepts).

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

## Custom Extensions

<!-- Add your own conventions, workflows, or page types below.
     The sections above are the core operating rules. Anything you add here
     will also be followed by the LLM agent. -->
