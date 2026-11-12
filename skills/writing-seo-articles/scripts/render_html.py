#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["markdown-it-py>=3.0"]
# ///
"""把冻结稿 Markdown 渲染成一份 HTML，用来预览和发布。不联网，不出 PDF。

用法：
  uv run render_html.py --md articles/<slug>/07-冻结稿.md --out articles/<slug>/07-冻结稿.html
  python3 render_html.py --md ... --out ...     # 已装 markdown-it-py 时

做什么：
  1. 读顶部 frontmatter，取 title、h1、meta_description 写进 <head>；<html lang="en">，文章一律英文
  2. 删掉正文里全部 HTML 注释（待补、增益标记都算），报删了几条。冻结稿 .md 不动，注释留在那里当记录
  3. 按 CommonMark 加表格渲染正文。正文里的原始 HTML 一律转义，不透传
  4. 正文没有一级标题时，用 frontmatter 的 h1 补一个
  5. 检查：一级标题正好一个；正文引用的每张本地图片文件都在

打印一行摘要：写到哪、删掉注释几条、图几张、H2 几个。

依赖：markdown-it-py（CommonMark 解析器）。脚本头部按 PEP 723 声明了依赖，用 uv run 会自动装进隔离环境。

退出码：0 成功；2 参数错；3 读不到文件或没有 frontmatter；4 缺 markdown-it-py；5 检查没过（HTML 仍会写出，方便看）
"""
import argparse
import html
import pathlib
import re
import sys

COMMENT_PATTERN = re.compile(r"<!--.*?-->", flags=re.S)
FRONTMATTER_PATTERN = re.compile(r"\A---\n(.*?)\n---\n", flags=re.S)
IMAGE_SOURCE_PATTERN = re.compile(r'<img[^>]*\ssrc="([^"]+)"')

PAGE_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
</head>
<body>
<article>
{body}</article>
</body>
</html>
"""


def read_frontmatter(markdown_text):
    """返回 (字段字典, 正文)。只认顶层的 `键: 值` 行，列表项和缩进行跳过。没有 frontmatter 返回 (None, 原文)。"""
    match = FRONTMATTER_PATTERN.match(markdown_text)
    if not match:
        return None, markdown_text
    fields = {}
    for line in match.group(1).splitlines():
        if not line or line[0] in " \t-#":
            continue
        key, separator, value = line.partition(":")
        if separator:
            fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields, markdown_text[match.end():]


def is_local_path(image_source):
    return not re.match(r"^(?:[a-z][a-z0-9+.-]*:|//|/)", image_source, flags=re.I)


def main():
    if "-h" in sys.argv[1:] or "--help" in sys.argv[1:]:
        print(__doc__)
        return 0
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--md", required=True)
    parser.add_argument("--out", required=True)
    arguments = parser.parse_args()

    markdown_path = pathlib.Path(arguments.md)
    if not markdown_path.is_file():
        print(f"读不到文件：{markdown_path}", file=sys.stderr)
        return 3
    fields, body_markdown = read_frontmatter(markdown_path.read_text())
    if fields is None:
        print(f"没有 frontmatter：{markdown_path}", file=sys.stderr)
        return 3

    try:
        from markdown_it import MarkdownIt
    except ImportError:
        print("缺 markdown-it-py。用 uv run 跑这个脚本，或先 pip install markdown-it-py", file=sys.stderr)
        return 4

    body_markdown, removed_comment_count = COMMENT_PATTERN.subn("", body_markdown)
    renderer = MarkdownIt("commonmark", {"html": False}).enable("table")
    body_html = renderer.render(body_markdown)

    if "<h1>" not in body_html and fields.get("h1"):
        body_html = f"<h1>{html.escape(fields['h1'])}</h1>\n" + body_html

    problems = []
    heading_one_count = body_html.count("<h1>")
    if heading_one_count != 1:
        problems.append(f"一级标题要正好 1 个，现在 {heading_one_count} 个")
    image_sources = IMAGE_SOURCE_PATTERN.findall(body_html)
    for image_source in image_sources:
        if is_local_path(image_source) and not (markdown_path.parent / image_source).is_file():
            problems.append(f"图片文件不在：{image_source}")

    output_path = pathlib.Path(arguments.out)
    output_path.write_text(PAGE_TEMPLATE.format(
        title=html.escape(fields.get("title", "")),
        description=html.escape(fields.get("meta_description", ""), quote=True),
        body=body_html,
    ))
    print(f"写入 {output_path}｜删掉注释 {removed_comment_count} 条｜图 {len(image_sources)} 张｜H2 {body_html.count('<h2>')} 个")
    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        return 5
    return 0


if __name__ == "__main__":
    sys.exit(main())
