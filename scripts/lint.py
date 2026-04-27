"""Deterministic health checks for the LLM Wiki.

Catches the structural issues that don't require semantic understanding:

- Broken ``[[wikilinks]]``
- Orphan pages (no inbound links)
- Missing or invalid frontmatter fields
- Index inconsistency (page in ``wiki/`` but not in index, or vice versa)
- Empty pages (frontmatter only, no body)
- Filename convention violations (uppercase, spaces, etc.)

Usage::

    python scripts/lint.py
    python scripts/lint.py --format json
    python scripts/lint.py --fix

Exit code: 0 if clean, 1 if any issues remain. ``--fix`` repairs what it can
(missing ``.gitkeep`` files, normalizable filenames) and reports the rest.

Standard library only; no third-party dependencies.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

REPO_ROOT = Path(__file__).resolve().parent.parent
WIKI_DIR = REPO_ROOT / "wiki"

PageType = Literal["source", "entity", "concept", "synthesis", "meta"]
PAGE_TYPE_DIRS: dict[PageType, str] = {
    "source": "sources",
    "entity": "entities",
    "concept": "concepts",
    "synthesis": "synthesis",
}
META_FILES = {"index.md", "log.md", "overview.md"}

REQUIRED_FRONTMATTER_ALL = ("type", "title", "created", "updated", "tags")
REQUIRED_FRONTMATTER_SOURCE = ("source_file", "source_type", "source_date")
ALLOWED_TYPES = {"source", "entity", "concept", "synthesis", "meta"}

WIKILINK_RE = re.compile(r"\[\[([^\[\]\n|#]+?)(?:#[^\[\]\n|]+)?(?:\|[^\[\]\n]+)?\]\]")
FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
FILENAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*\.md$")


@dataclass
class Issue:
    kind: str
    path: str
    message: str
    line: int | None = None

    def to_dict(self) -> dict[str, object]:
        out: dict[str, object] = {
            "kind": self.kind,
            "path": self.path,
            "message": self.message,
        }
        if self.line is not None:
            out["line"] = self.line
        return out


@dataclass
class LintReport:
    issues: list[Issue] = field(default_factory=list)
    fixed: list[str] = field(default_factory=list)

    def add(self, issue: Issue) -> None:
        self.issues.append(issue)

    def ok(self) -> bool:
        return not self.issues


def parse_frontmatter(text: str) -> dict[str, object] | None:
    """Tiny YAML-ish frontmatter parser.

    Supports the subset the wiki actually uses: scalar string/number values
    and inline ``[a, b, c]`` lists. Avoids requiring PyYAML so this script
    stays standard-library-only.
    """
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None
    body = match.group(1)
    out: dict[str, object] = {}
    current_list_key: str | None = None
    current_list: list[str] = []
    for raw_line in body.splitlines():
        line = raw_line.rstrip()
        if not line.strip():
            continue
        if current_list_key is not None and line.startswith("  - "):
            current_list.append(line[4:].strip().strip('"').strip("'"))
            continue
        if current_list_key is not None:
            out[current_list_key] = current_list
            current_list_key = None
            current_list = []
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip()
        if not value:
            current_list_key = key
            current_list = []
            continue
        if value.startswith("[") and value.endswith("]"):
            inner = value[1:-1].strip()
            items = [
                item.strip().strip('"').strip("'")
                for item in inner.split(",")
                if item.strip()
            ]
            out[key] = items
        else:
            out[key] = value.strip('"').strip("'")
    if current_list_key is not None:
        out[current_list_key] = current_list
    return out


def iter_wiki_files() -> Iterable[Path]:
    if not WIKI_DIR.exists():
        return []
    return sorted(p for p in WIKI_DIR.rglob("*.md") if p.is_file())


def page_stem_to_path_index(files: list[Path]) -> dict[str, list[Path]]:
    """Index of bare page-name → list of files matching that stem."""
    index: dict[str, list[Path]] = {}
    for f in files:
        index.setdefault(f.stem, []).append(f)
    return index


def find_line_numbers(text: str, pattern: re.Pattern[str]) -> list[tuple[int, str]]:
    out: list[tuple[int, str]] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        for match in pattern.finditer(line):
            out.append((line_no, match.group(1).strip()))
    return out


def check_filenames(files: list[Path], report: LintReport) -> None:
    for f in files:
        rel = f.relative_to(REPO_ROOT).as_posix()
        if not FILENAME_RE.match(f.name):
            report.add(
                Issue(
                    kind="filename",
                    path=rel,
                    message=(
                        "Filename violates conventions (lowercase, hyphenated, no spaces, "
                        "ending in .md)."
                    ),
                )
            )


def check_frontmatter(files: list[Path], report: LintReport) -> dict[Path, dict[str, object]]:
    parsed: dict[Path, dict[str, object]] = {}
    for f in files:
        rel = f.relative_to(REPO_ROOT).as_posix()
        text = f.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        if fm is None:
            report.add(
                Issue(
                    kind="frontmatter",
                    path=rel,
                    message="Missing or malformed YAML frontmatter.",
                )
            )
            continue
        parsed[f] = fm

        for key in REQUIRED_FRONTMATTER_ALL:
            if key not in fm:
                report.add(
                    Issue(
                        kind="frontmatter",
                        path=rel,
                        message=f"Missing required frontmatter field: {key}",
                    )
                )

        page_type = fm.get("type")
        if isinstance(page_type, str) and page_type not in ALLOWED_TYPES:
            report.add(
                Issue(
                    kind="frontmatter",
                    path=rel,
                    message=(
                        f"Invalid type '{page_type}' (expected one of "
                        f"{sorted(ALLOWED_TYPES)})."
                    ),
                )
            )
        if page_type == "source":
            for key in REQUIRED_FRONTMATTER_SOURCE:
                if key not in fm:
                    report.add(
                        Issue(
                            kind="frontmatter",
                            path=rel,
                            message=f"Missing required source field: {key}",
                        )
                    )
    return parsed


def check_wikilinks(
    files: list[Path],
    stem_index: dict[str, list[Path]],
    report: LintReport,
) -> dict[Path, set[str]]:
    """Returns {file → set of wikilink targets it links TO}."""
    outbound: dict[Path, set[str]] = {}
    for f in files:
        rel = f.relative_to(REPO_ROOT).as_posix()
        text = f.read_text(encoding="utf-8")
        targets: set[str] = set()
        for line_no, target in find_line_numbers(text, WIKILINK_RE):
            target_clean = target.strip()
            targets.add(target_clean)
            if target_clean.startswith("source-page") or target_clean.startswith(
                "entity-name"
            ) or target_clean.startswith("concept-name") or target_clean.startswith(
                "synthesis-name"
            ):
                # Placeholder text from templates — ignore.
                continue
            if target_clean not in stem_index:
                report.add(
                    Issue(
                        kind="wikilink",
                        path=rel,
                        line=line_no,
                        message=f"Broken wikilink: [[{target_clean}]]",
                    )
                )
        outbound[f] = targets
    return outbound


def check_orphans(
    files: list[Path],
    outbound: dict[Path, set[str]],
    report: LintReport,
) -> None:
    inbound: dict[str, set[Path]] = {}
    for src, targets in outbound.items():
        for tgt in targets:
            inbound.setdefault(tgt, set()).add(src)
    for f in files:
        if f.name in META_FILES:
            continue
        rel = f.relative_to(REPO_ROOT).as_posix()
        if not inbound.get(f.stem):
            report.add(
                Issue(
                    kind="orphan",
                    path=rel,
                    message="Page has no inbound wikilinks from other pages.",
                )
            )


def check_empty_pages(
    files: list[Path],
    parsed: dict[Path, dict[str, object]],
    report: LintReport,
) -> None:
    for f in files:
        if f.name in META_FILES:
            continue
        if f not in parsed:
            continue
        text = f.read_text(encoding="utf-8")
        body = FRONTMATTER_RE.sub("", text, count=1)
        # Strip HTML comments and headings before measuring.
        body = re.sub(r"<!--.*?-->", "", body, flags=re.DOTALL)
        body = re.sub(r"^#+\s.*$", "", body, flags=re.MULTILINE)
        if len(body.strip()) < 50:
            report.add(
                Issue(
                    kind="empty",
                    path=f.relative_to(REPO_ROOT).as_posix(),
                    message=(
                        "Page body has fewer than 50 characters of meaningful content."
                    ),
                )
            )


def check_index_consistency(
    files: list[Path],
    report: LintReport,
) -> None:
    index_path = WIKI_DIR / "index.md"
    if not index_path.exists():
        report.add(
            Issue(
                kind="index",
                path="wiki/index.md",
                message="Index file is missing.",
            )
        )
        return
    index_text = index_path.read_text(encoding="utf-8")
    index_targets: set[str] = {
        match.group(1).strip()
        for match in WIKILINK_RE.finditer(index_text)
    }
    content_pages = [
        f
        for f in files
        if f.name not in META_FILES
        and f.parent.name in {"sources", "entities", "concepts", "synthesis"}
    ]
    page_stems = {f.stem for f in content_pages}
    for f in content_pages:
        if f.stem not in index_targets:
            report.add(
                Issue(
                    kind="index",
                    path=f.relative_to(REPO_ROOT).as_posix(),
                    message="Page exists but is not referenced in wiki/index.md.",
                )
            )
    for target in index_targets:
        if target not in page_stems and target not in {"index", "log", "overview"}:
            report.add(
                Issue(
                    kind="index",
                    path="wiki/index.md",
                    message=f"Index references nonexistent page: [[{target}]]",
                )
            )


def fix_missing_gitkeeps(report: LintReport) -> None:
    """Add .gitkeep to empty directories that should be tracked by git."""
    candidates = [
        REPO_ROOT / "raw" / "articles",
        REPO_ROOT / "raw" / "papers",
        REPO_ROOT / "raw" / "notes",
        REPO_ROOT / "raw" / "data",
        REPO_ROOT / "raw" / "assets",
        REPO_ROOT / "wiki" / "sources",
        REPO_ROOT / "wiki" / "entities",
        REPO_ROOT / "wiki" / "concepts",
        REPO_ROOT / "wiki" / "synthesis",
        REPO_ROOT / "output",
    ]
    for d in candidates:
        if not d.exists():
            continue
        contents = [p for p in d.iterdir() if p.name != ".gitkeep"]
        gitkeep = d / ".gitkeep"
        if not contents and not gitkeep.exists():
            gitkeep.touch()
            report.fixed.append(f"Created {gitkeep.relative_to(REPO_ROOT).as_posix()}")


def render_text(report: LintReport) -> str:
    if not report.issues and not report.fixed:
        return "lint: clean (no issues found)\n"
    lines: list[str] = []
    if report.fixed:
        lines.append("Fixed:")
        for msg in report.fixed:
            lines.append(f"  + {msg}")
        lines.append("")
    if report.issues:
        by_kind: dict[str, list[Issue]] = {}
        for issue in report.issues:
            by_kind.setdefault(issue.kind, []).append(issue)
        lines.append(f"Issues ({len(report.issues)}):")
        for kind in sorted(by_kind):
            lines.append(f"  [{kind}]")
            for issue in by_kind[kind]:
                location = (
                    f"{issue.path}:{issue.line}" if issue.line else issue.path
                )
                lines.append(f"    {location} — {issue.message}")
    else:
        lines.append("No remaining issues.")
    return "\n".join(lines) + "\n"


def render_json(report: LintReport) -> str:
    return json.dumps(
        {
            "ok": report.ok(),
            "issues": [issue.to_dict() for issue in report.issues],
            "fixed": report.fixed,
        },
        indent=2,
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run deterministic health checks on the LLM Wiki."
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Apply automatic fixes where possible.",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    report = LintReport()

    if args.fix:
        fix_missing_gitkeeps(report)

    files = list(iter_wiki_files())
    stem_index = page_stem_to_path_index(files)

    check_filenames(files, report)
    parsed = check_frontmatter(files, report)
    outbound = check_wikilinks(files, stem_index, report)
    check_orphans(files, outbound, report)
    check_empty_pages(files, parsed, report)
    check_index_consistency(files, report)

    output = render_json(report) if args.format == "json" else render_text(report)
    sys.stdout.write(output)
    return 0 if report.ok() else 1


if __name__ == "__main__":
    raise SystemExit(main())
