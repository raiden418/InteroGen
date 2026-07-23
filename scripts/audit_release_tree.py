from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

MAX_RELEASE_FILE_BYTES = 1_000_000
EXCLUDED_NAMES = {
    ".coverage",
    ".DS_Store",
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "AGENTS.md",
    "OPEN_ALTERNATIVE30_TESTBENCH.html",
    "__pycache__",
    "build",
    "dist",
    "htmlcov",
    "models",
    "sources",
}
EXCLUDED_PREFIXES = {
    Path("data/private"),
    Path("data/raw"),
    Path("evaluation/manual/raw"),
    Path("participant-data"),
    Path("submissions"),
}
TEXT_SUFFIXES = {
    "",
    ".cfg",
    ".css",
    ".html",
    ".ini",
    ".js",
    ".json",
    ".jsonl",
    ".md",
    ".ps1",
    ".py",
    ".sh",
    ".toml",
    ".txt",
    ".yaml",
    ".yml",
}


@dataclass(frozen=True)
class Finding:
    path: str
    rule: str
    line: int | None
    detail: str


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", nargs="?", type=Path, default=Path.cwd())
    parser.add_argument("--json-output", type=Path)
    arguments = parser.parse_args()

    files, findings = audit_release_tree(arguments.root.resolve())
    report = {
        "candidate_file_count": len(files),
        "finding_count": len(findings),
        "findings": [asdict(finding) for finding in findings],
        "limitations": [
            "This scans the pre-Git release candidate tree, not a staged Git index.",
            "Synthetic example.com identifiers are permitted test fixtures.",
            "Dependency vulnerabilities require the separate package and Dependabot checks.",
        ],
    }
    if arguments.json_output:
        arguments.json_output.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    print(json.dumps(report, ensure_ascii=False))
    raise SystemExit(1 if findings else 0)


def audit_release_tree(root: Path) -> tuple[list[Path], list[Finding]]:
    files = sorted(path for path in root.rglob("*") if is_candidate(path, root))
    findings: list[Finding] = []
    for path in files:
        relative = path.relative_to(root)
        if path.is_symlink():
            findings.append(
                Finding(str(relative), "symlink", None, "release symlinks are not allowed")
            )
            continue
        size = path.stat().st_size
        if size > MAX_RELEASE_FILE_BYTES:
            findings.append(
                Finding(
                    str(relative),
                    "large_file",
                    None,
                    f"{size} bytes exceeds {MAX_RELEASE_FILE_BYTES}",
                )
            )
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            findings.append(
                Finding(str(relative), "binary_file", None, "unexpected non-UTF-8 file")
            )
            continue
        findings.extend(scan_text(relative, text))
    return files, findings


def is_candidate(path: Path, root: Path) -> bool:
    relative = path.relative_to(root)
    if any(part in EXCLUDED_NAMES for part in relative.parts):
        return False
    if any(relative == prefix or prefix in relative.parents for prefix in EXCLUDED_PREFIXES):
        return False
    return path.is_file() or path.is_symlink()


def scan_text(path: Path, text: str) -> list[Finding]:
    rules = {
        "private_key": re.compile("-----BEGIN " + "(?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
        "aws_access_key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
        "github_token": re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b"),
        "openai_token": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
        "assigned_secret": re.compile(
            r"(?i)\b(?:api[_-]?key|password|secret|token)\s*[:=]\s*['\"][^'\"]{8,}['\"]"
        ),
        "mac_user_path": re.compile(r"/Users/(?!\$|\{|<)[A-Za-z0-9._-]+/"),
        "windows_user_path": re.compile(
            r"[A-Za-z]:[\\/]Users[\\/](?!\$|\{|<)[A-Za-z0-9._-]+[\\/]"
        ),
        "private_lan_ip": re.compile(
            r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|"
            r"172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b"
        ),
        "credential_url": re.compile(r"https?://[^\s/:]+:[^\s/@]+@"),
    }
    findings: list[Finding] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        for rule, pattern in rules.items():
            if match := pattern.search(line):
                findings.append(
                    Finding(str(path), rule, line_number, redact(match.group(0)))
                )
        for email in re.findall(r"\b[A-Z0-9._%+-]+@([A-Z0-9.-]+\.[A-Z]{2,})\b", line, re.I):
            if email.casefold() not in {"example.com", "example.org"}:
                findings.append(
                    Finding(str(path), "email_address", line_number, f"address at {email}")
                )
    return findings


def redact(value: str) -> str:
    if len(value) <= 12:
        return "[redacted]"
    return f"{value[:6]}…{value[-4:]}"


if __name__ == "__main__":
    main()
