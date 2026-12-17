#!/usr/bin/env python3
"""篇幅和问句密度：聚焦定目标篇幅，写作交稿后查草稿。不联网。

用法：
  draft_stats.py --target <竞对正文.md>...
      聚焦第 7 步。打印每篇正文词数、中位数、目标篇幅，表原样贴进组件卡"篇幅"节。
      只传博客类竞对（SERP 摘要前 10 名表页面类型为博客的那几篇）。
  draft_stats.py --check <草稿.md> --budget <目标篇幅> [--client-domain <客户域名>]
                 [--no-link-domains <域名,域名>] [--max-external-links 5] [--prev <改前草稿.md>]
      写作第 2 步及改稿后核对。打印正文词数、含问句的段落、正文外部链接、重复小标签、研究方法词、问句标题、句子长短，判断过不过；
      传 --prev 时额外对照改前版本，列出缺失的站内 URL 和带单位数字（只列不判，供核对是否误删）。

正文词数：去掉 YAML frontmatter、HTML 注释、图片（含 alt）、链接网址（保留锚文字）、裸网址、
  表格分隔行后，按英文词计。表格单元格、标题、列表都算。竞对文件的 word_count 字段含这些噪声，不用它。
目标篇幅 = 中位数 × TARGET_RATIO，向上取整到 ROUND_TO。字数不是排名因素，这是篇幅预算：
  比首页文章的中位数略高，多出的篇幅花在焦点话题的增益上。
--check 通过线，任一不过即不过：
  正文词数 ≤ 目标篇幅 × WORD_TOLERANCE
  含问句的段落 ≤ 段落数 × QUESTION_PARAGRAPH_MAX
  段落指空行隔开的正文块，不含标题、表格、列表、图片和只有注释的块；含问句指块里有"?"。
  正文外部链接 ≤ MAX_EXTERNAL_LINKS（--max-external-links 可改）。正文指第一个 "## Resources" 标题之前；
                    链接主机名等于客户域名或是它的子域名算站内，不计数。没给 --client-domain 时跳过这一项并说明。
  不该链的域名 = 0。--no-link-domains 传竞对和媒体的域名（SERP 摘要前 10 名表的域名列，加来源里的媒体），
                    正文里链到它们或它们的子域名就不过。这些来源点名不加链接，只列在 Resources。
  同一个行首小标签（"Why it works:" 这类，1 到 4 个词加冒号）出现次数 < LABEL_REPEAT_MAX。列表项不算。
  研究方法词（RESEARCH_WORDS）只列出不判：正文不写研究方法，但点一下来源名是允许的，由人看。
  问句标题（以"?"结尾的 H2、H3）只列出不判，PAA 原句做 H3 是允许的，由评审对照 brief 看。
  句子长短只列不判，不影响结论和退出码。只数 Resources 之前的正文段落，按句末的 . ! ? 切句，缩写会被多切，数字只看大概。
    列出句数、平均句长、句长标准差、长句占比（LONG_SENTENCE_WORDS 词以上的句子占全部句子的比例）、最长一句的词数。
    句数不少于 SENTENCE_HINT_MIN_COUNT，且长句占比 < LONG_SENTENCE_SHARE_HINT 或标准差 < SENTENCE_STDEV_HINT 时，
    行尾加"提示"：句子长度太齐。两条参考线来自一篇文章的五版草稿（用户认可的一版 15%、7.4，其余 0% 到 4%、5.2 到 6.0），
    是暂定值，写满 3 篇后重定（D061）。

退出码：0 通过（--target 总是 0）；1 --check 有一项不过；2 参数错误或文件不存在
"""
import argparse
import math
import re
import statistics
import sys
from pathlib import Path

TARGET_RATIO = 1.1
ROUND_TO = 50
WORD_TOLERANCE = 1.1
QUESTION_PARAGRAPH_MAX = 0.2
LABEL_REPEAT_MAX = 3
MAX_EXTERNAL_LINKS = 5
LONG_SENTENCE_WORDS = 25
LONG_SENTENCE_SHARE_HINT = 0.08
SENTENCE_STDEV_HINT = 6.5
SENTENCE_HINT_MIN_COUNT = 30
RESEARCH_WORDS = ("meta-analysis", "preregistered", "participants", "sample size", "peer-reviewed", "clo", "iso")

WORD_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*")
SENTENCE_END_PATTERN = re.compile(r"(?<=[.!?])[\"”’)]*\s+")
MEASURED_NUMBER_PATTERN = re.compile(
    r"(?:"
    r"[$£€]\d+(?:,\d{3})*(?:\.\d+)?(?:\s*[-–—]\s*[$£€]?\d+(?:,\d{3})*(?:\.\d+)?)?"
    r"|\b(?:UPF|SPF)\s*\d+\+?"
    r"|\b\d+(?:,\d{3})*(?:\.\d+)?(?:\s*[-–—]\s*\d+(?:,\d{3})*(?:\.\d+)?)?\s*%"
    r"|\b\d+(?:\.\d+)?(?:\s*[-–—]\s*\d+(?:\.\d+)?)?\s*(?:°\s*[CF]\b|g/m²)"
    r"|\b\d+(?:,\d{3})*(?:\.\d+)?(?:\s*[-–—]\s*\d+(?:,\d{3})*(?:\.\d+)?)?\s*"
    r"(?:gsm|g/m2|oz|lbs?|kg|mm|cm|inch(?:es)?|ft|mins?|minutes?|hrs?|hours?|days?|weeks?|months?|years?|washes?)\b"
    r")",
    flags=re.I,
)


def strip_frontmatter(text):
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            return parts[2]
    return text


def denoise(body):
    body = re.sub(r"<!--.*?-->", " ", body, flags=re.S)
    body = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", body)
    body = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", body)
    body = re.sub(r"https?://\S+", " ", body)
    body = re.sub(r"^\s*\|?\s*:?-{3,}.*$", " ", body, flags=re.M)
    return body


def body_word_count(text):
    return len(WORD_PATTERN.findall(denoise(strip_frontmatter(text))))


def prose_paragraphs(text):
    body = re.sub(r"<!--.*?-->", "", strip_frontmatter(text), flags=re.S)
    blocks = [block.strip() for block in re.split(r"\n\s*\n", body)]
    skip_prefixes = ("#", "|", "!", "-", "*", "<")
    return [block for block in blocks if block and not block.startswith(skip_prefixes) and not re.match(r"^\d+\.\s", block)]


def question_headings(text):
    return [h.strip() for h in re.findall(r"^#{2,3} (.+)$", strip_frontmatter(text), flags=re.M) if h.strip().endswith("?")]


def body_before_resources(text):
    body = re.sub(r"<!--.*?-->", "", strip_frontmatter(text), flags=re.S)
    return re.split(r"^## Resources\s*$", body, maxsplit=1, flags=re.M)[0]


def link_host(url):
    return re.sub(r"^https?://", "", url).split("/")[0].lower().removeprefix("www.")


def host_in_domain(host, domain):
    domain = domain.lower().removeprefix("www.")
    return host == domain or host.endswith("." + domain)


def external_links(text, client_domain):
    links = re.findall(r"\]\((https?://[^)\s]+)\)", body_before_resources(text))
    return [url for url in links if not host_in_domain(link_host(url), client_domain)]


def internal_links(text, client_domain):
    body = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", body_before_resources(text))
    urls = re.findall(r"\]\(((?:https?://|/)[^)\s]+)\)", body)
    if not client_domain:
        return urls
    return [url for url in urls if url.startswith("/") or host_in_domain(link_host(url), client_domain)]


def measured_numbers(text):
    clean = denoise(body_before_resources(text))
    items = {}
    for match in MEASURED_NUMBER_PATTERN.findall(clean):
        key = re.sub(r"\s+", "", match.strip().lower()).replace("–", "-").replace("—", "-")
        items.setdefault(key, match.strip())
    return items


def diff_prev_lines(prev_path_text, curr_text, client_domain):
    prev_path, prev_text = read_file(prev_path_text)
    prev_urls = set(internal_links(prev_text, client_domain))
    curr_urls = set(internal_links(curr_text, client_domain))
    missing_urls = sorted(prev_urls - curr_urls)
    prev_nums = measured_numbers(prev_text)
    curr_nums = measured_numbers(curr_text)
    missing_nums = [prev_nums[k] for k in prev_nums if k not in curr_nums]
    url_label = "站内 URL" if client_domain else "正文 URL"
    if not missing_urls and not missing_nums:
        return [f"- 改稿核对（对照 {prev_path.name}，只列不判）：{url_label} 与带单位数字无缺失"]
    lines = [f"- 改稿核对（对照 {prev_path.name}，只列不判）："]
    if missing_urls:
        lines.append(f"  - 缺失{url_label}（{len(missing_urls)}）：{'、'.join(missing_urls)} 提示：核对是否误删")
    if missing_nums:
        lines.append(f"  - 缺失数字/参数（{len(missing_nums)}）：{'、'.join(missing_nums)} 提示：核对是否误删")
    return lines


def links_to_no_link_domains(urls, no_link_domains):
    counts = {}
    for url in urls:
        for domain in no_link_domains:
            if host_in_domain(link_host(url), domain):
                counts[domain] = counts.get(domain, 0) + 1
    return counts


def repeated_labels(text):
    labels = re.findall(r"^([A-Z][A-Za-z']*(?: [A-Za-z']+){0,3}):(?=\s)", body_before_resources(text), flags=re.M)
    counts = {}
    for label in labels:
        counts[label] = counts.get(label, 0) + 1
    return {label: count for label, count in counts.items() if count >= LABEL_REPEAT_MAX}


def research_word_hits(text):
    body = body_before_resources(text).lower()
    return [word for word in RESEARCH_WORDS for _ in re.findall(rf"\b{re.escape(word)}\b", body)]


def sentence_word_counts(text):
    counts = []
    for paragraph in prose_paragraphs(body_before_resources(text)):
        for sentence in SENTENCE_END_PATTERN.split(denoise(paragraph).replace("\n", " ")):
            word_count = len(WORD_PATTERN.findall(sentence))
            if word_count:
                counts.append(word_count)
    return counts


def sentence_rhythm_line(sentence_counts):
    if not sentence_counts:
        return "- 句子长短：正文没有成段的句子，跳过"
    long_share = sum(1 for count in sentence_counts if count >= LONG_SENTENCE_WORDS) / len(sentence_counts)
    spread = statistics.pstdev(sentence_counts)
    line = (
        f"- 句子长短：{len(sentence_counts)} 句，平均 {statistics.mean(sentence_counts):.1f} 词，标准差 {spread:.1f}，"
        f"{LONG_SENTENCE_WORDS} 词以上的长句 {long_share:.0%}，最长 {max(sentence_counts)} 词（只列不判）"
    )
    too_even = long_share < LONG_SENTENCE_SHARE_HINT or spread < SENTENCE_STDEV_HINT
    if len(sentence_counts) >= SENTENCE_HINT_MIN_COUNT and too_even:
        line += f" 提示：句子长度太齐（参考线：长句不少于 {LONG_SENTENCE_SHARE_HINT:.0%}，标准差不低于 {SENTENCE_STDEV_HINT}）"
    return line


def read_file(path_text):
    path = Path(path_text)
    if not path.is_file():
        print(f"文件不存在：{path}", file=sys.stderr)
        sys.exit(2)
    return path, path.read_text(encoding="utf-8")


def report_target(paths):
    counts = []
    print("| 文件 | 正文词数 |\n|---|---|")
    for path_text in paths:
        path, text = read_file(path_text)
        count = body_word_count(text)
        counts.append(count)
        print(f"| {path.name} | {count} |")
    median = statistics.median(counts)
    target = math.ceil(median * TARGET_RATIO / ROUND_TO) * ROUND_TO
    print(f"\n- 中位数：{median:g}（{len(counts)} 篇）")
    print(f"- 目标篇幅：{target}（中位数 × {TARGET_RATIO}，向上取整到 {ROUND_TO}）")
    return 0


def report_check(path_text, budget, client_domain=None, no_link_domains=(), max_external_links=MAX_EXTERNAL_LINKS, prev_path=None):
    _, text = read_file(path_text)
    count = body_word_count(text)
    paragraphs = prose_paragraphs(text)
    question_paragraphs = [p for p in paragraphs if "?" in p]
    headings = question_headings(text)
    word_limit = math.floor(budget * WORD_TOLERANCE)
    question_limit = math.floor(len(paragraphs) * QUESTION_PARAGRAPH_MAX)
    word_ok = count <= word_limit
    question_ok = len(question_paragraphs) <= question_limit
    print(f"- 正文词数：{count}（上限 {word_limit} = 目标篇幅 {budget} × {WORD_TOLERANCE}）{'过' if word_ok else '不过'}")
    print(f"- 含问句的段落：{len(question_paragraphs)} / {len(paragraphs)}（上限 {question_limit}）{'过' if question_ok else '不过'}")
    if client_domain:
        outside = external_links(text, client_domain)
        blocked = links_to_no_link_domains(outside, no_link_domains)
        link_ok = len(outside) <= max_external_links and not blocked
        print(f"- 正文外部链接：{len(outside)}（上限 {max_external_links}，Resources 之前）{'过' if len(outside) <= max_external_links else '不过'}")
        for url in outside:
            print(f"  - {url}")
        blocked_text = "、".join(f"{domain} × {count}" for domain, count in blocked.items()) or "无"
        print(f"- 不该链的域名：{blocked_text}{'' if not blocked else ' 不过'}")
    else:
        link_ok = True
        print("- 正文外部链接：没给 --client-domain，跳过")
    labels = repeated_labels(text)
    label_ok = not labels
    label_text = "、".join(f"{label} × {count}" for label, count in labels.items()) or "无"
    print(f"- 重复小标签：{label_text}（同一个行首标签出现 {LABEL_REPEAT_MAX} 次以上不过）{'过' if label_ok else '不过'}")
    research_hits = research_word_hits(text)
    print(f"- 研究方法词：{len(research_hits)}（只列不判）{'：' + '、'.join(sorted(set(research_hits))) if research_hits else ''}")
    print(f"- 问句标题：{len(headings)}（只列不判，PAA 原句做 H3 允许）")
    for heading in headings:
        print(f"  - {heading}")
    print(sentence_rhythm_line(sentence_word_counts(text)))
    if prev_path:
        for line in diff_prev_lines(prev_path, text, client_domain):
            print(line)
    passed = word_ok and question_ok and link_ok and label_ok
    print(f"\n结论：{'通过' if passed else '不过'}")
    return 0 if passed else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--target", nargs="+", metavar="竞对正文", help="算中位数和目标篇幅")
    mode.add_argument("--check", metavar="草稿", help="查草稿的篇幅和问句密度")
    parser.add_argument("--budget", type=int, help="目标篇幅，--check 必填")
    parser.add_argument("--client-domain", help="客户域名，用来区分站内链接；不给就跳过外部链接检查")
    parser.add_argument("--no-link-domains", default="", help="正文里不该链的域名，逗号分：竞对和媒体")
    parser.add_argument("--max-external-links", type=int, default=MAX_EXTERNAL_LINKS, help="正文外部链接的上限")
    parser.add_argument("--prev", metavar="改前草稿", help="对照改前草稿，列出缺失的站内 URL 和带单位数字（只列不判）")
    args = parser.parse_args()
    if args.target:
        sys.exit(report_target(args.target))
    if args.budget is None:
        parser.error("--check 要配 --budget")
    no_link_domains = [domain.strip() for domain in args.no_link_domains.split(",") if domain.strip()]
    sys.exit(report_check(args.check, args.budget, args.client_domain, no_link_domains, args.max_external_links, args.prev))


if __name__ == "__main__":
    main()
