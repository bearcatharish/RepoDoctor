from __future__ import annotations

import argparse
from pathlib import Path

from .checks import build_checks
from .engine import RepoScanner, render_json, render_markdown


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="repodoctor-ai",
        description="AI-era repository doctor for security, reliability, quality, and compliance",
    )
    parser.add_argument("--path", default=".", help="Target repository path")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Output format")
    parser.add_argument("--output", default="", help="Optional output file path")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = Path(args.path).resolve()

    if not root.exists() or not root.is_dir():
        print(f"Target path does not exist or is not a directory: {root}")
        return 2

    scanner = RepoScanner(build_checks())
    report = scanner.scan(root)

    rendered = render_json(report) if args.format == "json" else render_markdown(report)

    if args.output:
        out = Path(args.output).resolve()
        out.write_text(rendered, encoding="utf-8")
        print(f"Report written to {out}")
    else:
        print(rendered)

    fail_count = sum(1 for f in report.findings if f.status.value == "fail")
    return 1 if fail_count > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
