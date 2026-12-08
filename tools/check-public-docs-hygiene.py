#!/usr/bin/env python3
"""Public documentation sanitization gate for fnb-open.

Rejects private LAN IPv4 addresses, concrete developer filesystem paths,
secret/credential patterns, and operational dump/backup filenames in public
documentation. Uses structural rules only so the checker itself never embeds
private personal identifiers.
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class Rule:
    code: str
    description: str
    pattern: re.Pattern[str]


RULES: tuple[Rule, ...] = (
    Rule(
        code="PRIVATE_IPV4",
        description="RFC 1918 private LAN IPv4 address (use 127.0.0.1 or RFC 5737 192.0.2.x / 198.51.100.x / 203.0.113.x)",
        pattern=re.compile(
            r"\b(?:10\.(?:\d{1,3}\.){2}\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3})\b"
        ),
    ),
    Rule(
        code="ABS_USER_PATH_UNIX",
        description="Concrete macOS/Linux user or volume path (use ~, <repo-root>, or /home/<user>)",
        pattern=re.compile(
            r"(?:/Users/(?!<user>\b|user\b|alice\b|bob\b)[A-Za-z0-9._-]+/|/Volumes/[A-Za-z0-9._-]+/|/home/(?!<user>\b|user\b|alice\b|bob\b)[A-Za-z0-9._-]+/)"
        ),
    ),
    Rule(
        code="ABS_USER_PATH_WIN",
        description="Concrete Windows user path (use C:\\Users\\<user>\\...)",
        pattern=re.compile(
            r"C:\\Users\\(?!<user>\b|user\b|alice\b|bob\b)[A-Za-z0-9._-]+\\"
        ),
    ),
    Rule(
        code="PRIVATE_KEY_HEADER",
        description="PEM private key header",
        pattern=re.compile(r"BEGIN (?:RSA |OPENSSH |EC |DSA )?PRIVATE KEY"),
    ),
    Rule(
        code="SECRET_TOKEN_PREFIX",
        description="Possible live API token or cloud credential literal",
        pattern=re.compile(
            r"\b(?:ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|re_[A-Za-z0-9]{16,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})\b"
        ),
    ),
    Rule(
        code="BACKUP_ARTIFACT_NAME",
        description="Operational database dump or timestamped backup filename",
        pattern=re.compile(
            r"\b(?:backup-pre-[A-Za-z0-9._-]+|[A-Za-z0-9._-]+\.(?:dump|bak-\d{8}(?:-\d{6})?))\b"
        ),
    ),
)

DEFAULT_TARGETS = (
    "docs/README.md",
    "docs/guide",
)


def load_blocklist(path: pathlib.Path | None) -> list[re.Pattern[str]]:
    if path is None:
        return []
    patterns: list[re.Pattern[str]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        term = raw.strip()
        if not term or term.startswith("#"):
            continue
        patterns.append(re.compile(re.escape(term), re.IGNORECASE))
    return patterns


def collect_markdown_files(root: pathlib.Path, targets: list[str]) -> list[pathlib.Path]:
    files: list[pathlib.Path] = []
    for raw in targets:
        target = (root / raw).resolve()
        if target.is_file() and target.suffix == ".md":
            files.append(target)
        elif target.is_dir():
            files.extend(sorted(target.rglob("*.md")))
    return sorted(set(files))


def scan_file(
    file_path: pathlib.Path,
    root: pathlib.Path,
    extra_blocklist: list[re.Pattern[str]],
) -> list[str]:
    findings: list[str] = []
    rel = file_path.relative_to(root)
    for lineno, line in enumerate(file_path.read_text(encoding="utf-8").splitlines(), start=1):
        for rule in RULES:
            match = rule.pattern.search(line)
            if match:
                findings.append(
                    f"{rel}:{lineno}: [{rule.code}] matched {match.group(0)!r} — {rule.description}"
                )
        for pattern in extra_blocklist:
            match = pattern.search(line)
            if match:
                findings.append(
                    f"{rel}:{lineno}: [LOCAL_BLOCKLIST] matched {match.group(0)!r}"
                )
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check public FNB docs for private/sensitive material.")
    parser.add_argument(
        "targets",
        nargs="*",
        default=list(DEFAULT_TARGETS),
        help="Markdown files or directories relative to repository root (default: docs/README.md docs/guide)",
    )
    parser.add_argument(
        "--root",
        default=str(pathlib.Path(__file__).resolve().parent.parent),
        help="Repository root path",
    )
    parser.add_argument(
        "--blocklist",
        default=None,
        help="Optional local-only blocklist file (one term per line, # comments ignored)",
    )
    args = parser.parse_args(argv)

    root = pathlib.Path(args.root).resolve()
    extra_blocklist = load_blocklist(pathlib.Path(args.blocklist)) if args.blocklist else []
    files = collect_markdown_files(root, args.targets)
    if not files:
        print("No Markdown files found to check.", file=sys.stderr)
        return 1

    all_findings: list[str] = []
    for path in files:
        all_findings.extend(scan_file(path, root, extra_blocklist))

    if all_findings:
        print("Public documentation sanitization check FAILED:", file=sys.stderr)
        for item in all_findings:
            print(f"  - {item}", file=sys.stderr)
        return 1

    print(f"Public documentation sanitization check passed ({len(files)} files scanned).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
