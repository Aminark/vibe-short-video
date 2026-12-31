"""Scaffold a ready-to-edit Vibe Short Video project folder."""

import argparse
import json
from copy import deepcopy
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = sorted(
    path.name
    for path in (ROOT / "examples").iterdir()
    if (path / "film.json").is_file() and path.resolve().parent == path.parent
)

SILK_TEMPLATE = {
    "cover_line": "一句话抛出反差悬念",
    "description": "一句话介绍本片讲清的核心问题，以及留给评论区的互动问题。",
    "bpm": 90,
    "style": "silk",
    "motes": "gold",
    "leaves": False,
    "worlds": {
        "open": {"art": "art/01.jpg", "track": "tree", "relief": "canopy"},
        "detail": {
            "art": "art/02.jpg",
            "track": "fungi",
            "relief": "macro",
            "label": "拆解",
            "label_side": "right",
        },
        "climax": {
            "art": "art/03.jpg",
            "track": "city",
            "relief": "panorama",
            "label": "真相",
            "label_side": "left",
        },
        "end": {"art": "art/01.jpg", "track": "crown", "relief": "canopy"},
    },
    "counter": {"dots": 100, "early": "第一步", "final": "关键尺度", "final_key": "尺度"},
    "shots": [
        {
            "say": "这里写第一句开场反差。",
            "text": "这里写第一句开场反差",
            "key": "反差",
            "world": "open",
            "fx": "rev",
        },
        {
            "say": "这里写第二句放大细节。",
            "text": "这里写第二句放大细节",
            "key": "细节",
            "world": "detail",
            "fx": "whoosh",
        },
        {
            "say": "这里写第三句揭示尺度。",
            "text": "这里写第三句揭示尺度",
            "key": "尺度",
            "world": "climax",
            "count": True,
            "fx": "click",
        },
        {
            "say": "这里写最后一句收束余韵。",
            "text": "这里写最后一句收束余韵",
            "key": "余韵",
            "world": "end",
            "fx": "hit",
        },
    ],
}

DRIVE_TEMPLATE = {
    "cover_line": "一句话抛出反差悬念",
    "description": "用本地照片、视频或大字卡配合旁白重音切镜，导出 9:16 竖屏短片。",
    "bpm": 120,
    "shots": [
        {
            "say": "第一句先抛出反直觉的问题。",
            "text": "第一句先抛出反直觉的问题",
            "key": "反直觉",
            "scene": "card",
            "fx": "hit",
        },
        {
            "say": "第二句在关键词响起时切换画面。",
            "text": "第二句在关键词响起时切镜",
            "key": "关键词",
            "scene": "card",
            "headline": "替换 media",
            "fx": "click",
        },
    ],
}


def scaffold(target: Path, title: str, style: str, force: bool):
    data = deepcopy(SILK_TEMPLATE if style == "silk" else DRIVE_TEMPLATE)
    if style == "silk":
        data["finale"] = {
            "world": "end",
            "line": title[:6] if len(title) >= 2 else "收尾题字",
            "source": f"《 {title} 》",
        }
    else:
        data["shots"][0]["headline"] = title
    return write_project(target, {"title": title, **data}, force)


def write_project(target: Path, data: dict, force=False):
    title = data["title"]
    if not title.strip() or title.splitlines() != [title]:
        raise ValueError("标题需要非空的单行文字")
    film = target / "film.json"
    if (film.exists() or film.is_symlink()) and not force:
        raise FileExistsError(f"{film} 已存在，请另选项目目录")
    target.mkdir(parents=True, exist_ok=True)
    (target / "voice").mkdir(exist_ok=True)
    if data.get("style") == "silk":
        (target / "art").mkdir(exist_ok=True)

    content = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if force:
        # Replace only the directory entry, never truncate a linked project or a partial write.
        with TemporaryDirectory(dir=target) as temp:
            staged = Path(temp) / film.name
            staged.write_text(content, encoding="utf-8")
            staged.replace(film)
    else:
        with film.open("x", encoding="utf-8") as stream:
            stream.write(content)
    sources = target / "sources.md"
    if not sources.exists() and not sources.is_symlink():
        with sources.open("x", encoding="utf-8") as stream:
            stream.write(
                f"# {title} · 事实核对与素材来源\n\n- 核心数据与一手出处：\n"
                "- 插画 / 实拍素材来源：\n- 旁白音色与语速：\n"
            )
    return film


def copy_example(target: Path, name: str):
    """Copy only the bundled example's inputs. Never merge files into a user's project."""
    if name not in EXAMPLES:
        raise ValueError(f"未知样片 {name}")
    if target.exists() or target.is_symlink():
        raise FileExistsError(f"{target} 已存在，请为样片选择新目录")
    example = ROOT / "examples" / name
    data = json.loads((example / "film.json").read_text(encoding="utf-8-sig"))
    # The small two-shot tutorial borrows recordings and stills from spring.
    assets = example.with_name("spring") if name == "first" else example
    files = {
        path for path in ("sources.md", "art.py", "art/prompts.md") if (assets / path).is_file()
    }
    if name == "spring":
        # These illustrations are referenced by the renderer's default worlds.
        files.update(f"art/{stem}.png" for stem in ("tree", "city", "fungi", "cicada"))
    for key, world in data.get("worlds", {}).items():
        files.add(world.get("art", f"art/{key}.png"))
    for i, shot in enumerate(data["shots"], 1):
        for field in ("audio", "media", "insert"):
            if field in shot:
                path = (example / shot[field]).resolve().relative_to(assets.resolve())
                shot[field] = path.as_posix()
                files.add(shot[field])
        files.add(shot.get("audio", f"voice/{i:02}.wav"))

    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as temp:
        staged = Path(temp) / "project"
        for file in sorted(files):
            source = (assets / file).resolve()
            dest = staged / source.relative_to(assets.resolve())
            dest.parent.mkdir(parents=True, exist_ok=True)
            copyfile(source, dest)
        copyfile(ROOT / "LICENSE", staged / "LICENSE")
        write_project(staged, data)
        staged.rename(target)
    return target / "film.json"


def main():
    parser = argparse.ArgumentParser(description="创建 Vibe Short Video 分镜模板和素材目录")
    parser.add_argument("directory", type=Path, help="项目目录，例如 work/moon")
    parser.add_argument("--title", help="短片标题")
    parser.add_argument("--from-example", choices=EXAMPLES, help="将样片复制到新目录")
    parser.add_argument(
        "--style",
        choices=("silk", "drive"),
        help="silk 为 3D 插画穿梭风（默认），drive 为 CPU 大字卡/实拍卡点风",
    )
    parser.add_argument("--force", action="store_true", help="仅替换 film.json，保留来源和素材")
    args = parser.parse_args()
    try:
        if args.from_example:
            if args.force or args.style or args.title is not None:
                parser.error("--from-example 请单独使用，复制后再编辑 film.json")
            film = copy_example(args.directory, args.from_example)
        else:
            title = args.title if args.title is not None else "我的新短片"
            film = scaffold(args.directory, title, args.style or "silk", args.force)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"已创建项目：{film}")
    if args.from_example:
        print("已包含样片的旁白和画面素材。换录音后请重新核对 key_at。")
    elif args.style != "drive":
        print(f"下一步：把 9:16 插画放入 {args.directory / 'art'}，配音放入 {args.directory / 'voice'}")
    else:
        print(f"下一步：把配音放入 {args.directory / 'voice'}，或在 film.json 中填写 media / insert")
    print(f'预览命令：python snapcut.py "{film}" --sheet')


if __name__ == "__main__":
    main()
