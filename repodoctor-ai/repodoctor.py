#!/usr/bin/env python3
"""
RepoDoctor AI - Standalone script wrapper for easy integration into any pipeline.

Usage examples:
  ./repodoctor.py /path/to/repo
  ./repodoctor.py /path/to/repo --format json
  ./repodoctor.py /path/to/repo --output report.md --format markdown
  
Can be used in any pipeline:
  - Local shell scripts
  - GitHub Actions
  - GitLab CI
  - Jenkins
  - Azure Pipelines
  - Terraform automation
  - Kubernetes init containers
"""

import subprocess
import sys
from pathlib import Path


def main() -> int:
    """Run RepoDoctor AI with passed arguments."""
    try:
        result = subprocess.run(
            ["python", "-m", "repodoctor_ai.cli"] + sys.argv[1:],
            check=False,
        )
        return result.returncode
    except FileNotFoundError:
        print("Error: repodoctor-ai package not found. Install with: pip install repodoctor-ai", file=sys.stderr)
        return 127


if __name__ == "__main__":
    raise SystemExit(main())
