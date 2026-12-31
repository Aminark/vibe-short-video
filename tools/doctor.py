"""Check the local rendering environment or a storyboard without rendering."""

import argparse
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from engine.preflight import environment, inspect_film


def main(argv=None):
    parser = argparse.ArgumentParser(description="检查渲染环境或分镜文件")
    parser.add_argument("film", nargs="?", type=Path, help="检查指定 film.json，省略时检查环境")
    parser.add_argument("--silk", action="store_true", help="加测 ModernGL 和 OpenGL 上下文")
    args = parser.parse_args(argv)
    findings = list(environment(args.silk)) if not args.film or args.silk else []
    if args.film:
        findings.extend(inspect_film(args.film))
    for issue in findings:
        where = f"第 {issue.shot} 镜 " if issue.shot else ""
        print(f"[{issue.level}] {where}{issue.field}  {issue.message}")
    if not findings:
        print(f"[ok] {args.film}")
    return int(any(issue.level == "error" for issue in findings))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
