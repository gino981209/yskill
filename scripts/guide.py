#!/usr/bin/env python3
"""读取离线新手手册或鸢算官网的教程，按章节保留命令和输入文件中的换行。"""
import argparse
import csv
import re
import sys
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen


class Article(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active = False
        self.pre = False
        self.sections = []
        self.heading = None
        self.level = 0

    def handle_starttag(self, tag, attrs):
        if tag == "article" and "doc-article" in dict(attrs).get("class", "").split():
            self.active = True
            self.sections.append((0, "", []))
        if not self.active:
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.heading = []
            self.level = int(tag[1])
        elif tag == "pre":
            self.pre = True
            self.sections[-1][2].append("\n")
        elif tag in ("p", "tr", "li", "br", "figcaption"):
            self.sections[-1][2].append("\n")

    def handle_endtag(self, tag):
        if not self.active:
            return
        if tag == "article":
            self.active = False
        elif self.heading is not None and tag == f"h{self.level}":
            title = "".join(self.heading).strip().rstrip("#").strip()
            self.sections.append((self.level, title, []))
            self.heading = None
        elif tag == "pre":
            self.pre = False
            self.sections[-1][2].append("\n")
        elif tag in ("th", "td"):
            self.sections[-1][2].append(" | ")

    def handle_data(self, data):
        if self.active:
            if self.heading is not None:
                self.heading.append(data)
            elif self.pre or data.strip():
                self.sections[-1][2].append(data)


def markdown_sections(path):
    sections = []
    fence = None
    for line in path.read_text(encoding="utf-8").splitlines(keepends=True):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if fence and re.fullmatch(r" {0,3}" + re.escape(fence[0]) + r"{" + str(len(fence)) + r",}\s*", line):
            fence = None
        elif not fence and marker:
            fence = marker[1]
        elif not fence:
            heading = re.match(r"^(#{1,6})[ \t]+(.+?)\s*$", line)
            if heading:
                sections.append((len(heading[1]), heading[2], []))
                continue
            # Some handbook sections use HTML headings to preserve the website's anchors.
            html_heading = re.fullmatch(r'\s*<h([1-6])\b[^>]*>(.*?)</h\1>\s*', line, re.I)
            if html_heading:
                title = unescape(re.sub(r"<[^>]+>", "", html_heading[2])).strip()
                sections.append((int(html_heading[1]), title, []))
                continue
        if not sections:
            sections.append((0, "", []))
        sections[-1][2].append(line)
    return sections


def display_markdown(body):
    # The website lays out the module inventory with hundreds of styled spans.
    def module_list(match):
        return unescape(re.sub(r"</?(?:pre|code|span)\b[^>]*>", "", match[0])).strip()
    return re.sub(r'<pre id="module-av-output"[^>]*>.*?</pre>', module_list, body, flags=re.S)


def online_sections(url):
    try:
        with urlopen(url, timeout=12) as response:
            payload = response.read(8 * 1024 * 1024 + 1)
    except (OSError, URLError) as error:
        sys.exit(f"当前无法读取官网：{error}。可打开上面的网址，集群专用指南仍可离线读取。")
    if len(payload) > 8 * 1024 * 1024:
        sys.exit("页面超出单篇读取上限，请直接打开网址。")
    article = Article()
    article.feed(payload.decode("utf-8"))
    article.close()
    if not article.sections:
        sys.exit("未找到教程正文，请直接打开网址。")
    return article.sections


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("slug", help="lookup.py docs 返回的网址 /docs/ 与末尾斜杠之间的标识")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--headings", action="store_true")
    mode.add_argument("--section", help="按章节名中的文字选择，包含其子章节")
    source = p.add_mutually_exclusive_group()
    source.add_argument("--offline", action="store_true", help="只读本地手册，不访问网络")
    source.add_argument("--online", action="store_true", help="读取官网当前正文")
    args = p.parse_args()
    index = Path(__file__).resolve().parents[1] / "references/guide-index.tsv"
    with index.open(encoding="utf-8", newline="") as src:
        if not any(row["slug"] == args.slug for row in csv.DictReader(src, delimiter="\t")):
            p.error("没找到这个官网教程标识，请先用 lookup.py docs 查询。")
    url = f"https://yuansuan.top/docs/{args.slug}/"
    print(url, flush=True)
    local = index.parent / "handbook" / (args.slug + ".md")
    if local.is_file() and not args.online:
        print("离线手册 · " + str(local), flush=True)
        sections = markdown_sections(local)
    elif args.offline:
        p.exit(2, "这篇未随包收录；当前发行版离线提供新用户快速上手专题。\n")
    else:
        sections = online_sections(url)
    selected = None
    matches = 0
    for level, title, chunks in sections:
        if args.section:
            if selected is not None and level <= selected:
                selected = None
            if args.section.casefold() in title.casefold():
                if selected is None:
                    selected = level
                matches += 1
            if selected is None:
                continue
        if title:
            print("#" * level, title)
        if not args.headings:
            body = "".join(chunks).strip("\n")
            if body:
                print(display_markdown(body) if local.is_file() and not args.online else body)
    if args.section and not matches:
        sys.exit("没有匹配的章节，请用 --headings 查看目录。")


if __name__ == "__main__":
    main()
