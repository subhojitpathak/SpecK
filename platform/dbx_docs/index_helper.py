"""Team Standard: helper for parsing and searching a local llms.txt-style index.

This module provides parse_index(path) and search(entries, query), plus an
IndexHelper convenience class. It intentionally performs no network calls so
that unit tests remain hermetic.
"""
from typing import List, Dict
import re


def parse_index(path: str) -> List[Dict[str, str]]:
    """Parse a local llms.txt-style markdown file and return list of entries.

    Each entry is a dict: {"title": str, "url": str}.

    Supported line formats (minimal subset):
    - "- Title — /path" or "- Title - https://..." (accepts em-dash or hyphen)
    - "- [Title](https://...)"

    Lines that cannot be parsed are skipped.
    Raises FileNotFoundError if the path does not exist.
    """
    entries: List[Dict[str, str]] = []
    # Patterns
    # Markdown link: - [Title](url)
    md_link_re = re.compile(r"^\s*-\s*\[(?P<title>[^\]]+)\]\((?P<url>[^)]+)\)\s*$")
    # Dash + separator: - Title — url  (accept em-dash or hyphen as separator)
    dash_re = re.compile(r"^\s*-\s*(?P<title>[^\u2014\-]+?)\s*[\u2014\-]+\s*(?P<url>\S.*)$")

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or not line.startswith("-"):
                continue
            m = md_link_re.match(line)
            if m:
                entries.append({"title": m.group("title").strip(), "url": m.group("url").strip()})
                continue
            m2 = dash_re.match(line)
            if m2:
                title = m2.group("title").strip()
                url = m2.group("url").strip()
                entries.append({"title": title, "url": url})
                continue
            # If we reach here, line not parsed; skip
            continue
    return entries


def search(entries: List[Dict[str, str]], query: str) -> List[Dict[str, str]]:
    """Search entries for the given query (case-insensitive substring match).

    Matches against both title and url. Empty or whitespace-only query returns [].
    Returns matching entries in the same order as provided.
    """
    if not query or not isinstance(query, str):
        return []
    q = query.strip()
    if q == "":
        return []
    q_low = q.lower()
    results: List[Dict[str, str]] = []
    for e in entries:
        title = e.get("title", "")
        url = e.get("url", "")
        if q_low in title.lower() or q_low in url.lower():
            results.append(e)
    return results


class IndexHelper:
    """Convenience class encapsulating entries and search.

    Usage:
        helper = IndexHelper.from_file(path)
        helper.search("unity")
    """

    def __init__(self, entries: List[Dict[str, str]]):
        self.entries = entries

    @classmethod
    def from_file(cls, path: str) -> "IndexHelper":
        entries = parse_index(path)
        return cls(entries)

    def search(self, query: str) -> List[Dict[str, str]]:
        return search(self.entries, query)
