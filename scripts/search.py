"""Full-text search over wiki pages using SQLite FTS5.

This is optional tooling for when the wiki outgrows the index file
(roughly 100+ pages). Up to that point, reading ``wiki/index.md`` is
faster than running a search.

Usage::

    python scripts/search.py "query terms"
    python scripts/search.py "query terms" --top 5
    python scripts/search.py --rebuild

The search database lives at ``wiki/.search.db`` and is git-ignored — it's a
derived artifact. Standard library only; ``sqlite3`` ships with FTS5 enabled
in CPython 3.10+.
"""

from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
WIKI_DIR = REPO_ROOT / "wiki"
DB_PATH = WIKI_DIR / ".search.db"

FRONTMATTER_RE = re.compile(r"^---\s*\n.*?\n---\s*\n", re.DOTALL)


def strip_frontmatter(text: str) -> str:
    return FRONTMATTER_RE.sub("", text, count=1)


def iter_wiki_files() -> list[Path]:
    if not WIKI_DIR.exists():
        return []
    return sorted(p for p in WIKI_DIR.rglob("*.md") if p.is_file())


def open_db() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "CREATE VIRTUAL TABLE IF NOT EXISTS pages USING fts5("
        "path, title, body, tokenize='porter unicode61')"
    )
    return conn


def rebuild_index(conn: sqlite3.Connection) -> int:
    conn.execute("DELETE FROM pages")
    count = 0
    for f in iter_wiki_files():
        text = f.read_text(encoding="utf-8")
        body = strip_frontmatter(text).strip()
        title_match = re.search(r"^#\s+(.+)$", body, flags=re.MULTILINE)
        title = title_match.group(1).strip() if title_match else f.stem
        conn.execute(
            "INSERT INTO pages(path, title, body) VALUES (?, ?, ?)",
            (f.relative_to(REPO_ROOT).as_posix(), title, body),
        )
        count += 1
    conn.commit()
    return count


def search(conn: sqlite3.Connection, query: str, top: int) -> list[tuple[str, str, str, float]]:
    cursor = conn.execute(
        "SELECT path, title, snippet(pages, 2, '[', ']', '...', 12), bm25(pages) "
        "FROM pages WHERE pages MATCH ? ORDER BY bm25(pages) LIMIT ?",
        (query, top),
    )
    return list(cursor.fetchall())


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="FTS5 search over the LLM Wiki."
    )
    parser.add_argument("query", nargs="?", default=None, help="Search terms.")
    parser.add_argument(
        "--rebuild",
        action="store_true",
        help="Rebuild the FTS5 index before searching.",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=10,
        help="Maximum number of results to return (default 10).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if not args.rebuild and not args.query:
        print("error: provide a query or pass --rebuild", file=sys.stderr)
        return 2

    if args.rebuild and not DB_PATH.exists():
        # Fresh database; create_virtual_table is handled in open_db.
        pass

    needs_rebuild = args.rebuild or not DB_PATH.exists()
    conn = open_db()
    try:
        if needs_rebuild:
            n = rebuild_index(conn)
            print(f"Indexed {n} wiki page(s) into {DB_PATH.relative_to(REPO_ROOT)}.")

        if not args.query:
            return 0

        results = search(conn, args.query, args.top)
        if not results:
            print(f"No matches for: {args.query}")
            return 0
        for path, title, snippet, score in results:
            print(f"{score:7.2f}  {path}")
            print(f"         {title}")
            print(f"         {snippet}")
            print()
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
