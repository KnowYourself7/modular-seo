#!/usr/bin/env python3
"""知识卡的找、查、编目。只读文件，不联网。

用法：
  cards.py find --industry <行业库> --client <客户库> [--entity <实体>] [--attribute <属性>]
                [--tags a,b] [--query <文本>]
      同时查两个库的知识卡，打印命中的卡和材料里的线索。至少给一个条件。
  cards.py check <卡路径>...
      校验卡的头部和正文。全过退出码 0，有问题退出码 1，逐条打印。
  cards.py index <库路径>
      从 <库路径>/知识卡/*.md 的头部重新生成 <库路径>/知识卡/index.md。

卡的格式（头部是 YAML，键用英文；正文给人读）：
  id              K<NNN> 行业卡 / F<NNN> 客户卡，和文件名开头一致
  entity          实体（Entity）：这条事实讲的具体事物
  attribute       属性（Attribute）：要知道它的哪一点
  value           值（Value）：一句话的答案，转述
  claim_type      行业卡：fact / statistic / source_claim / expert_judgment
                  客户卡：test / sales_data / support_question / customer_voice / media_review / insider_quote，
                  以及客户公开的 fact / statistic
  tags            [主题词, ...]，三到五个
  source_name, source_url, source_tier, source_location（可选）
  published, checked, review_by   都是 YYYY-MM-DD；published 没有时写 页面未标日期
  status          current / review_due / retired
  superseded_by   可选，被哪张卡替代
  material        材料文件路径，客户卡可写"无"
  used_in         [客户/slug, ...]
  正文必须有：证据（Evidence）、语境（Context）、适用范围（Scope）
  正文可选：不可用于（Do not use as）；claim_type 为 statistic / sales_data 时必须有：方法和样本（Method / sample）

find 的匹配：--entity 按实体字面包含（两个方向都算）；--attribute 按属性包含；--tags 任一标签相同；
  --query 在实体、属性、值、证据里找文本。多个条件同时满足才算命中。
  status 为 retired 的不出现；review_by 早于今天的，状态列打印"待复查"。
  材料线索：行业库 知识卡/材料/*.md 里正文含 --entity 的文件，连同文件里"划掉："开头的行。

编号重复既查一起传进来的卡，也查同一目录里的其他卡。

退出码：0 成功；1 check 有问题；2 参数错；3 库目录不存在
"""
import argparse
import datetime
import pathlib
import re
import sys

INDUSTRY_TYPES = {"fact", "statistic", "source_claim", "expert_judgment"}
CLIENT_TYPES = {"test", "sales_data", "support_question", "customer_voice", "media_review", "insider_quote", "fact", "statistic"}
STATUSES = {"current", "review_due", "retired"}
REQUIRED_KEYS = ["id", "entity", "attribute", "value", "claim_type", "tags", "source_name", "source_url",
                 "source_tier", "published", "checked", "review_by", "status", "material", "used_in"]
DATE_KEYS = ["published", "checked", "review_by"]
REQUIRED_BODY = ["证据", "语境", "适用范围"]
NEEDS_METHOD = {"statistic", "sales_data"}
ID_RE = re.compile(r"^[KF]\d{3}$")


def parse_list(raw):
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        raw = raw[1:-1]
    return [x.strip().strip("\"'") for x in raw.split(",") if x.strip()]


def parse_card(path):
    """返回 (头部 dict, 正文 str)。头部只认 `key: value` 一行一对，列表写成 [a, b]。"""
    text = pathlib.Path(path).read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, flags=re.S)
    if not m:
        return {}, text
    head = {}
    for line in m.group(1).splitlines():
        if ":" not in line or line.startswith("#"):
            continue
        key, _, value = line.partition(":")
        value = value.split(" #", 1)[0].strip().strip("\"'")
        head[key.strip()] = value
    return head, m.group(2)


def body_sections(body):
    """正文按"名字（English）："切成 {名字: 内容}。"""
    found = {}
    for m in re.finditer(r"^([^\n（：]+)（[^）]*）：(.*)$", body, flags=re.M):
        found[m.group(1).strip()] = m.group(2).strip()
    return found


def load_library(lib_dir):
    cards_dir = pathlib.Path(lib_dir) / "知识卡"
    if not cards_dir.is_dir():
        print(f"库目录不存在：{cards_dir}", file=sys.stderr)
        sys.exit(3)
    cards = []
    for path in sorted(cards_dir.glob("*.md")):
        if path.name == "index.md":
            continue
        head, body = parse_card(path)
        if "id" in head:
            cards.append((path, head, body))
    return cards


def display_status(head, today):
    if head.get("status") == "review_due":
        return "待复查"
    try:
        if datetime.date.fromisoformat(head.get("review_by", "")) < today:
            return "待复查"
    except ValueError:
        pass
    return head.get("status", "")


def cmd_find(args):
    if not any([args.entity, args.attribute, args.tags, args.query]):
        print("find 至少要一个条件：--entity / --attribute / --tags / --query", file=sys.stderr)
        return 2
    cards = []
    for lib in (args.industry, args.client):
        if lib:
            cards += load_library(lib)
    today = datetime.date.today()
    wanted_tags = set(parse_list(args.tags)) if args.tags else set()
    hits = []
    for path, head, body in cards:
        if head.get("status") == "retired":
            continue
        reasons = []
        if args.entity:
            e = head.get("entity", "")
            if args.entity in e or e in args.entity:
                reasons.append("实体")
            else:
                continue
        if args.attribute:
            if args.attribute in head.get("attribute", ""):
                reasons.append("属性")
            else:
                continue
        if wanted_tags:
            if wanted_tags & set(parse_list(head.get("tags", ""))):
                reasons.append("标签")
            else:
                continue
        if args.query:
            haystack = " ".join([head.get("entity", ""), head.get("attribute", ""), head.get("value", ""), body])
            if args.query in haystack:
                reasons.append("关键词")
            else:
                continue
        hits.append((head, reasons))
    print("## 命中的卡")
    print("| 编号 | 实体 | 属性 | 值 | 状态 | 复查日期 | 匹配方式 |")
    print("|---|---|---|---|---|---|---|")
    for head, reasons in hits:
        print(f"| {head['id']} | {head.get('entity', '')} | {head.get('attribute', '')} | {head.get('value', '')} "
              f"| {display_status(head, today)} | {head.get('review_by', '')} | {'、'.join(reasons)} |")
    if not hits:
        print("- 无")
    print("\n## 材料里的线索")
    leads = []
    if args.entity and args.industry:
        materials_dir = pathlib.Path(args.industry) / "知识卡" / "材料"
        for path in sorted(materials_dir.glob("*.md")) if materials_dir.is_dir() else []:
            text = path.read_text(encoding="utf-8")
            if args.entity in text:
                crossed = [line.strip() for line in text.splitlines() if line.strip().startswith("划掉")]
                leads.append((path.name, crossed))
    for name, crossed in leads:
        print(f"- {name}")
        for line in crossed:
            print(f"  - {line}")
    if not leads:
        print("- 无")
    return 0


def check_card(path, seen_ids):
    problems = []
    head, body = parse_card(path)
    if not head:
        return [f"{path.name}: 没有 YAML 头部"]
    for key in REQUIRED_KEYS:
        if key not in head or head[key] == "":
            problems.append(f"缺字段 {key}")
    card_id = head.get("id", "")
    if card_id and not ID_RE.match(card_id):
        problems.append(f"id 格式不对：{card_id}")
    if card_id and not path.name.startswith(card_id + "-"):
        problems.append(f"id 和文件名不一致：{card_id} / {path.name}")
    # 编号重复：既查这次一起传进来的卡，也查同一个库目录里的其他卡
    if card_id in seen_ids and seen_ids[card_id] != path.name:
        problems.append(f"编号重复：{card_id} 已在 {seen_ids[card_id]}")
    seen_ids.setdefault(card_id, path.name)
    for sibling in path.parent.glob("*.md"):
        if sibling.name in (path.name, "index.md"):
            continue
        other_head, _ = parse_card(sibling)
        if other_head.get("id") == card_id:
            problems.append(f"编号重复：{card_id} 已在 {sibling.name}")
            break
    allowed = INDUSTRY_TYPES if card_id.startswith("K") else CLIENT_TYPES
    if head.get("claim_type") and head["claim_type"] not in allowed:
        problems.append(f"claim_type 取值不合法：{head['claim_type']}，可选 {' / '.join(sorted(allowed))}")
    if head.get("status") and head["status"] not in STATUSES:
        problems.append(f"status 取值不合法：{head['status']}，可选 current / review_due / retired")
    for key in DATE_KEYS:
        value = head.get(key, "")
        if key == "published" and value == "页面未标日期":
            continue
        if value:
            try:
                datetime.date.fromisoformat(value)
            except ValueError:
                problems.append(f"{key} 不是 YYYY-MM-DD：{value}")
    tags = parse_list(head.get("tags", ""))
    if head.get("tags") and not tags:
        problems.append("tags 为空")
    sections = body_sections(body)
    for name in REQUIRED_BODY:
        if not sections.get(name):
            problems.append(f"缺 {name}")
    if head.get("claim_type") in NEEDS_METHOD and not sections.get("方法和样本"):
        problems.append("数据类的卡缺 方法和样本")
    return [f"{path.name}: {p}" for p in problems]


def cmd_check(args):
    seen_ids = {}
    problems = []
    for raw in args.paths:
        path = pathlib.Path(raw)
        if not path.is_file():
            problems.append(f"{raw}: 文件不存在")
            continue
        problems += check_card(path, seen_ids)
    if problems:
        print("## 没过")
        for p in problems:
            print(f"- {p}")
        return 1
    print(f"## 通过：{len(args.paths)} 张")
    return 0


def cmd_index(args):
    lib = pathlib.Path(args.library)
    cards = load_library(lib)
    lines = [f"# 知识卡 index：{lib.name}", "",
             "由 `cards.py index` 从各卡头部生成，脚本生成，不手填；改卡后重跑。停用的卡也在，状态列标 retired。", "",
             "| 编号 | 实体 | 属性 | 值 | 声明类型 | 状态 | 核对日期 | 复查日期 | 下游引用 |",
             "|---|---|---|---|---|---|---|---|---|"]
    for _, head, _ in sorted(cards, key=lambda c: c[1].get("id", "")):
        used = "、".join(parse_list(head.get("used_in", ""))) or "无"
        lines.append(f"| {head.get('id', '')} | {head.get('entity', '')} | {head.get('attribute', '')} | {head.get('value', '')} "
                     f"| {head.get('claim_type', '')} | {head.get('status', '')} | {head.get('checked', '')} | {head.get('review_by', '')} | {used} |")
    out = lib / "知识卡" / "index.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"已写 {out}：{len(cards)} 张")
    return 0


def main():
    if "-h" in sys.argv[1:] or "--help" in sys.argv[1:] or len(sys.argv) == 1:
        print(__doc__)
        return 0
    ap = argparse.ArgumentParser(add_help=False)
    sub = ap.add_subparsers(dest="cmd")
    f = sub.add_parser("find", add_help=False)
    f.add_argument("--industry")
    f.add_argument("--client")
    f.add_argument("--entity")
    f.add_argument("--attribute")
    f.add_argument("--tags")
    f.add_argument("--query")
    c = sub.add_parser("check", add_help=False)
    c.add_argument("paths", nargs="+")
    i = sub.add_parser("index", add_help=False)
    i.add_argument("library")
    args = ap.parse_args()
    if args.cmd == "find":
        return cmd_find(args)
    if args.cmd == "check":
        return cmd_check(args)
    if args.cmd == "index":
        return cmd_index(args)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
