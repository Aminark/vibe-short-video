"""Scaffold a ready-to-edit Vibe Short Video project folder."""

import argparse
import json
from pathlib import Path

SILK_TEMPLATE = {
    "title": "{title}",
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
    "finale": {"world": "end", "line": "{finale}", "source": "《 {title} 》"},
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
    "title": "{title}",
    "cover_line": "一句话抛出反差悬念",
    "description": "用本地照片、视频或大字卡配合旁白重音切镜，导出 9:16 竖屏短片。",
    "bpm": 120,
    "shots": [
        {
            "say": "第一句先抛出反直觉的问题。",
            "text": "第一句先抛出反直觉的问题",
            "key": "反直觉",
            "scene": "card",
            "headline": "{title}",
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
    film = target / "film.json"
    if film.exists() and not force:
        raise FileExistsError(f"{film} 已存在，追加 --force 可覆盖")
    target.mkdir(parents=True, exist_ok=True)
    (target / "voice").mkdir(exist_ok=True)
    if style == "silk":
        (target / "art").mkdir(exist_ok=True)
        raw = json.dumps(SILK_TEMPLATE, ensure_ascii=False)
        finale = title[:6] if len(title) >= 2 else "收尾题字"
        data = json.loads(raw.replace("{title}", title).replace("{finale}", finale))
    else:
        raw = json.dumps(DRIVE_TEMPLATE, ensure_ascii=False)
        data = json.loads(raw.replace("{title}", title))

    film.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sources = target / "sources.md"
    if force or not sources.exists():
        sources.write_text(
            f"# {title} · 事实核对与素材来源\n\n- 核心数据与一手出处：\n- 插画 / 实拍素材来源：\n- 旁白音色与语速：\n",
            encoding="utf-8",
        )
    return film


def main():
    parser = argparse.ArgumentParser(description="创建可运行的 Vibe Short Video 新项目目录")
    parser.add_argument("directory", type=Path, help="项目目录，例如 work/moon")
    parser.add_argument("--title", default="我的新短片", help="短片标题")
    parser.add_argument(
        "--style",
        choices=("silk", "drive"),
        default="silk",
        help="silk 为 3D 插画穿梭风，drive 为 CPU 大字卡/实拍卡点风",
    )
    parser.add_argument("--force", action="store_true", help="覆盖已有 film.json")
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
    print(f"预览命令：python snapcut.py {film} --sheet")


if __name__ == "__main__":
    main()
