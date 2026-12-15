#!/usr/bin/env python3
"""Regenerate Rust topic pages and synchronize shared references in this checkout.

Run without arguments to update generated/mirrored files, or with --check to
report drift without writing. The rust-backend-engineering skill owns the
canonical guide and rust-backend-style*.md references; the pr-review skill keeps
mirrored copies. Unrelated files are never removed.
"""

import argparse
from pathlib import Path
import posixpath
import re
import sys


TOPICS = (
    ("design", "Design and abstraction", "design-and-abstraction"),
    ("types", "Types, ownership, and interfaces", "types-ownership-and-interfaces"),
    ("rust", "Readable Rust and module boundaries", "readable-rust-and-module-boundaries"),
    ("errors", "Errors and validation", "errors-and-validation"),
    ("http", "HTTP contracts and authorization", "http-contracts-and-authorization"),
    ("persistence", "Persistence and migrations", "persistence-and-migrations"),
    ("events", "Events, retries, and external effects", "events-retries-and-external-effects"),
    ("numerics", "Numeric conversions and units", "numeric-conversions-and-units"),
    ("concurrency", "Concurrency and process lifecycle", "concurrency-and-process-lifecycle"),
    ("secrets", "Secrets and observability", "secrets-and-observability"),
    ("tests", "Tests that demonstrate behavior", "tests-that-demonstrate-behavior"),
    ("maintenance", "Dependencies, documentation, and performance", "dependencies-documentation-and-performance"),
    ("validation", "Repository validation", "repository-validation"),
    ("review", "Before requesting human review", "before-requesting-human-review"),
)
GUIDE = "rust-backend-style.md"
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
LINK = re.compile(
    r"(?P<code>(?P<ticks>`+).*?(?P=ticks)(?!`))"
    r"|(?P<open>!?\[[^\]\n]*\]\()(?P<target><[^>\n]+>|[^\s)]+)"
)
REFERENCE = re.compile(r"^( {0,3}\[[^\]\n]+\]:\s*)(<[^>\n]+>|\S+)")


def markdown_lines(text):
    """Yield lines and whether they are prose, leaving fenced code untouched."""
    fence = None
    for line in text.splitlines(keepends=True):
        match = FENCE.match(line)
        if match:
            marker, tail = match.groups()
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence) and not tail.strip():
                fence = None
            yield line, False
        else:
            yield line, fence is None
    if fence is not None:
        raise ValueError("The canonical guide has an unclosed Markdown fence.")


def sections(text):
    found = []
    offset = 0
    for line, prose in markdown_lines(text):
        if prose and line.startswith("## "):
            found.append((line[3:].strip(), offset))
        offset += len(line)
    expected = ["How to apply the guide"] + [title for _, title, _ in TOPICS]
    actual = [title for title, _ in found]
    if actual != expected:
        raise ValueError(
            "Canonical section headings changed, are missing, or are duplicated. "
            "Update TOPICS before regenerating.\n"
            f"Expected: {expected}\nFound: {actual}"
        )
    return {
        title: text[start : found[i + 1][1] if i + 1 < len(found) else len(text)]
        for i, (title, start) in enumerate(found)
    }


def rebase_target(target):
    brackets = target.startswith("<") and target.endswith(">")
    url = target[1:-1] if brackets else target
    if url.startswith("/") or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", url):
        return target
    if url.startswith("#"):
        url = "../" + GUIDE + url
    else:
        path, *suffix = re.split(r"(?=[?#])", url, maxsplit=1)
        url = posixpath.normpath("../" + path) + "".join(suffix)
    return "<" + url + ">" if brackets else url


def rebase_links(text):
    def inline(match):
        if match.group("code") is not None:
            return match.group(0)
        return match.group("open") + rebase_target(match.group("target"))

    result = []
    for line, prose in markdown_lines(text):
        if prose:
            line = LINK.sub(inline, line)
            line = REFERENCE.sub(lambda m: m[1] + rebase_target(m[2]), line)
        result.append(line)
    return "".join(result)


def outputs(root):
    backend = root / "skills/rust-backend-engineering/references"
    review = root / "skills/pr-review/references"
    if not (root / ".git").exists() or not backend.is_dir() or not review.is_dir():
        raise ValueError(
            "Run this script from its skills repository checkout; "
            "installed skill copies do not contain the complete source/mirror layout."
        )
    required = (GUIDE, "rust-backend-style-checklist.md")
    missing = [name for name in required if not (backend / name).is_file()]
    if missing:
        raise ValueError("Missing canonical references: " + ", ".join(missing))

    canonical = sections((backend / GUIDE).read_bytes().decode("utf-8"))
    planned = {
        review / path.name: path.read_bytes()
        for path in sorted(backend.glob("rust-backend-style*.md"))
    }
    # Preserve and mirror any additional topic references without pruning files.
    topics = {
        path.name: path.read_bytes()
        for path in sorted((backend / "rust-topics").glob("*.md"))
    }
    for name, title, anchor in TOPICS:
        heading, body = canonical[title].split("\n", 1)
        provenance = (
            f"Generated from the [canonical section](../{GUIDE}#{anchor}); "
            "edit that source and regenerate."
        )
        topics[name + ".md"] = (
            (heading + "\n\n" + provenance + "\n" + rebase_links(body)).rstrip("\n") + "\n"
        ).encode("utf-8")
    for name, content in topics.items():
        planned[backend / "rust-topics" / name] = content
        planned[review / "rust-topics" / name] = content
    return planned


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report drift without writing")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[3]
    try:
        # Validate and render every source before making any changes.
        planned = outputs(root)
        changed = [
            path for path, content in planned.items()
            if not path.is_file() or path.read_bytes() != content
        ]
        if args.check:
            for path in changed:
                print(f"Drift: {path.relative_to(root)}")
            if changed:
                print("Run this script without --check to regenerate and synchronize.")
                return 1
            print(f"Rust style references are current ({len(planned)} files checked).")
            return 0
        for path in changed:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(planned[path])
            print(f"Updated: {path.relative_to(root)}")
        print(f"Rust style references synchronized ({len(changed)} files updated).")
        return 0
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Rust style synchronization failed: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
