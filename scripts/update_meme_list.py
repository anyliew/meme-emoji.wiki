import os
import sys
from datetime import datetime, timedelta, timezone
from io import BytesIO
from pathlib import Path
from typing import Any, Union

import filetype
from meme_generator import (
    BooleanOption,
    FloatOption,
    IntegerOption,
    Meme,
    StringOption,
    get_memes,
)
from PIL import Image
from PIL.Image import Resampling

memes = sorted(get_memes(), key=lambda meme: meme.key)

# 脚本位于 scripts/ 子目录，仓库根为上一级
current_path = Path(__file__).resolve().parent.parent
image_path = current_path / "images"
thumb_path = current_path / "thumbs"
md_path = current_path / "表情列表.md"

image_path.mkdir(exist_ok=True, parents=True)
thumb_path.mkdir(exist_ok=True, parents=True)

# 是否强制重建已有预览图（本地排查时可用 python scripts/update_meme_list.py --force）
FORCE = "--force" in sys.argv

# stem -> 路径 索引，避免每次查找都全目录扫描（O(n^2) -> O(1) 查询）
image_index: dict[str, Path] = {}
thumb_index: dict[str, Path] = {}


def build_image_index():
    for base, index in ((image_path, image_index), (thumb_path, thumb_index)):
        for path in base.iterdir():
            if path.is_file():
                index[path.stem] = path


def update_time() -> str:
    """文档更新时间，优先取 CI 传入的 SGT 时间，本地运行则按 UTC+8 生成"""
    env = os.environ.get("UPDATE_TIME")
    if env:
        return env
    return datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M:%S")


def generate_image(meme: Meme, options: dict[str, Any] = {}):
    name = meme_image_name(meme, options)
    if name in image_index and not FORCE:
        return

    result = meme.generate_preview()
    if not isinstance(result, bytes):
        raise RuntimeError(f"Failed to generate image for {meme.key}: {result}")
    ext = filetype.guess_extension(result)
    filename = f"{name}.{ext}"
    target = image_path / filename
    with open(target, "wb") as f:
        f.write(result)
    # 扩展名可能变化（gif <-> png），清掉同名的旧文件，避免残留
    for old in image_path.glob(f"{name}.*"):
        if old != target:
            old.unlink()
    image_index[name] = target

    img = Image.open(BytesIO(result))
    thumb_max_width = 150
    if img.width > thumb_max_width:
        img = img.convert("RGB").resize(
            (thumb_max_width, int(img.height * thumb_max_width / img.width)),
            Resampling.LANCZOS,
        )
    result_resized = BytesIO()
    img.convert("RGB").save(result_resized, "jpeg")
    content_resized = result_resized.getvalue()
    filename_resized = f"{name}.jpg"
    with open(thumb_path / filename_resized, "wb") as f:
        f.write(content_resized)
    thumb_index[name] = thumb_path / filename_resized


def meme_image_name(meme: Meme, options: dict[str, Any] = {}) -> str:
    name = f"{meme.key}_{meme.info.date_modified.strftime('%y%m%d')}"
    if options:
        name += "_" + "_".join(f"{key}_{value}" for key, value in options.items())
    return name


def generate_preview_images():
    for meme in memes:
        generate_image(meme)

        for option in meme.info.params.options:
            if isinstance(option, BooleanOption):
                generate_image(meme, {option.name: True})
            elif isinstance(option, StringOption):
                if option.choices:
                    for value in option.choices:
                        generate_image(meme, {option.name: value})


def referenced_names() -> set[str]:
    """本次文档实际会引用到的预览图文件名（不含扩展名）"""
    names = set()
    for meme in memes:
        names.add(meme_image_name(meme))
        for option in meme.info.params.options:
            if isinstance(option, BooleanOption):
                names.add(meme_image_name(meme, {option.name: True}))
            elif isinstance(option, StringOption):
                if option.choices:
                    for value in option.choices:
                        names.add(meme_image_name(meme, {option.name: value}))
    return names


def clean_stale_images(names: set[str]):
    """清理不再被文档引用的旧预览图（表情删除或 date_modified 变化后残留）"""
    removed = 0
    for base in (image_path, thumb_path):
        for path in list(base.iterdir()):
            if path.is_file() and path.stem not in names:
                path.unlink()
                removed += 1
    if removed:
        print(f"已清理 {removed} 个失效预览图")


def meme_doc(meme: Meme) -> str:
    info = meme.info
    keywords = "、".join([f"`{keyword}`" for keyword in info.keywords])
    shortcuts = "、".join(
        [f'"{shortcut.humanized or shortcut.pattern}"' for shortcut in info.shortcuts]
    )
    tags = "、".join([f'"{tag}"' for tag in sorted(info.tags)])

    params = info.params
    image_num = f"`{params.min_images}`"
    if info.params.max_images > params.min_images:
        image_num += f" ~ `{params.max_images}`"
    text_num = f"`{params.min_texts}`"
    if params.max_texts > params.min_texts:
        text_num += f" ~ `{params.max_texts}`"
    default_texts = f"{', '.join([f'`{text}`' for text in params.default_texts])}"

    def option_doc(
        option: Union[BooleanOption, StringOption, IntegerOption, FloatOption],
    ) -> str:
        if isinstance(option, BooleanOption):
            option_type = "boolean"
        elif isinstance(option, StringOption):
            option_type = "string"
        elif isinstance(option, IntegerOption):
            option_type = "integer"
        elif isinstance(option, FloatOption):
            option_type = "float"
        else:
            raise ValueError(f"未知的选项类型：{type(option)}")

        text = (
            f"    - `{option.name}`\n"
            f"        - 描述：{option.description}\n"
            f"        - 类型：`{option_type}`\n"
            f"        - 默认值：`{option.default}`"
        )

        if isinstance(option, (IntegerOption, FloatOption)):
            if option.minimum is not None:
                text += f"\n        - 最小值：`{option.minimum}`"
            if option.maximum is not None:
                text += f"\n        - 最大值：`{option.maximum}`"

        if isinstance(option, StringOption):
            if choices := option.choices:
                text += f"\n        - 可选值：{'、'.join([f'`{c}`' for c in choices])}"

        parser_flags = option.parser_flags
        short_aliases = list(parser_flags.short_aliases)
        if parser_flags.short:
            short_aliases.insert(0, option.name[0])
        long_aliases = list(parser_flags.long_aliases)
        if parser_flags.long:
            long_aliases.insert(0, option.name)
        flags = f"{'、'.join([f'`-{flag}`' for flag in short_aliases])}"
        if flags:
            flags += "、"
        flags += f"{'、'.join([f'`--{flag}`' for flag in long_aliases])}"
        text += f"\n        - 命令行选项：{flags}"

        return text

    options = "\n".join([option_doc(option) for option in params.options])

    def image_doc(meme: Meme, options: dict[str, Any] = {}) -> str:
        name = meme_image_name(meme, options)
        img_path = image_index.get(name)
        tmb_path = thumb_index.get(name)
        if img_path is None:
            return "> ⚠️ 预览生成失败"
        if tmb_path is None:
            rel = img_path.relative_to(current_path).as_posix()
            return f"[{rel}]({rel})"
        # 统一用正斜杠，避免 Windows 下的反斜杠被 Markdown 当作转义符
        return (
            f"[![]({tmb_path.relative_to(current_path).as_posix()})]"
            f"({img_path.relative_to(current_path).as_posix()})"
        )

    preview_image = image_doc(meme)

    for option in meme.info.params.options:
        if isinstance(option, BooleanOption):
            preview_image += (
                "\n\n"
                + f'> 选项：{{"{option.name}": True}}\n\n'
                + image_doc(meme, {option.name: True})
            )
        elif isinstance(option, StringOption):
            if option.choices:
                for value in option.choices:
                    preview_image += (
                        "\n\n"
                        + f'> 选项：{{"{option.name}": "{value}"}}\n\n'
                        + image_doc(meme, {option.name: value})
                    )

    return (
        f"## {meme.key}\n\n"
        + f"- 关键词：{keywords}\n"
        + (f"- 快捷指令：{shortcuts}\n" if shortcuts else "")
        + (f"- 标签：{tags}\n" if tags else "")
        + f"- 需要图片数目：{image_num}\n"
        + f"- 需要文字数目：{text_num}\n"
        + (f"- 默认文字：[{default_texts}]\n" if default_texts else "")
        + (f"- 其他选项：\n{options}\n" if options else "")
        + "- 预览：（点击图片查看原图）\n\n"
        + f"{preview_image}"
    )


def generate_toc():
    return "\n".join(
        f"{i}. [{meme.key} ({'/'.join(meme.info.keywords)})](#{meme.key})"
        for i, meme in enumerate(memes, start=1)
    )


def generate_doc():
    doc = "以下为表情的关键词、所需参数等信息及表情预览\n\n"
    doc += "按照表情的 `key` 排列\n\n"
    doc += f"> 共 {len(memes)} 个表情 ｜ 更新时间：{update_time()}（SGT，UTC+8）\n\n\n"
    doc += generate_toc() + "\n\n\n"
    doc += "\n\n".join(meme_doc(meme) for meme in memes) + "\n"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(doc)


def main():
    build_image_index()
    generate_preview_images()
    clean_stale_images(referenced_names())
    generate_doc()


if __name__ == "__main__":
    main()
