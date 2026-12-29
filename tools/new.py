"""Scaffold a ready-to-edit Vibe Short Video project folder."""

import argparse
import json
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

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


def main():
    parser = argparse.ArgumentParser(description="创建 Vibe Short Video 分镜模板和素材目录")
    parser.add_argument("directory", type=Path, help="项目目录，例如 work/moon")
    parser.add_argument("--title", default="我的新短片", help="短片标题")
    parser.add_argument(
        "--style",
        choices=("silk", "drive"),
        default="silk",
        help="silk 为 3D 插画穿梭风，drive 为 CPU 大字卡/实拍卡点风",
    )
    parser.add_argument("--force", action="store_true", help="仅替换 film.json，保留来源和素材")
    args = parser.parse_args()
    try:
        film = scaffold(args.directory, args.title, args.style, args.force)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"已创建项目：{film}")
    if args.style == "silk":
        print(f"下一步：把 9:16 插画放入 {args.directory / 'art'}，配音放入 {args.directory / 'voice'}")
    else:
        print(f"下一步：把配音放入 {args.directory / 'voice'}，或在 film.json 中填写 media / insert")
    print(f'预览命令：python snapcut.py "{film}" --sheet')


if __name__ == "__main__":
    main()
