"""Check the local rendering environment before starting a film."""

import argparse
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from engine.preflight import environment


def main(argv=None):
    parser = argparse.ArgumentParser(description="检查短片渲染环境")
    parser.add_argument("--silk", action="store_true", help="加测 ModernGL 和 OpenGL 上下文")
    args = parser.parse_args(argv)
    findings = list(environment(args.silk))
    for issue in findings:
        print(f"[{issue.level}] {issue.field}  {issue.message}")
    return int(any(issue.level == "error" for issue in findings))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
