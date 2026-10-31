#!/usr/bin/env python3
"""合并阅读员的阅读单，输出覆盖矩阵、gap 分数、三档分类和遗留汇总。

用法：
  score_gaps.py --facets articles/<slug>/02-必答清单.md --readings articles/<slug>/03-readings/*.md
                [--add "<需求面>"]...   # 清单外的新需求面：阅读单里评过的用评级，没评的竞对记未覆盖
  --facets 指必答清单文件（templates/必答清单.md 的格式，第一张表）；--brief 是旧名，等价

打分（文档只写公式，权重在这里改）：
  gap 分 = 需求权重 × 供给缺口
  需求权重：必答清单里的都是必答，记 2；来源含 PAA 再加 1
  供给缺口：每家竞对 未覆盖 3 / 偏离 3 / 薄弱 1 / 充分 0，取平均
  定位系数（落在"不能写成"里出局）是语义判断，脚本不做，增益规划那步由模型剔除

三档：
  焦点 gap   ：按分排序前 3 名，且供给缺口 ≥ 2
  必提不聚焦 ：供给缺口 = 0，所有竞对都充分
  一般       ：其余

阅读单格式见 agents/competitor-reader.md。需求面名称必须和必答清单逐字一致，对不上的会列在"未匹配"里。
遗留按 [标签] 聚合，标签格式见 agents/competitor-reader.md；没标签的条目逐字计数。
退出码：0 成功；2 参数错；3 必答清单文件里没有表；4 没有可用阅读单
"""
import argparse
import pathlib
import re
import statistics
import sys

DEFICIT = {"未覆盖": 3, "偏离": 3, "薄弱": 1, "充分": 0}
FOCUS_TOP_N = 3
FOCUS_MIN_DEFICIT = 2


def table_rows(block):
    """Markdown 表格正文行，去掉表头和分隔行，返回每行的单元格列表。"""
    rows = []
    for line in block.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
            continue
        rows.append(cells)
    return rows[1:] if rows else []  # 第一行是表头


def section(text, heading):
    """返回某个标题下、到下一个同级或更高级标题前的文本。"""
    m = re.search(rf"^(#{{1,6}})\s*{re.escape(heading)}\s*$", text, flags=re.M)
    if not m:
        return ""
    level = len(m.group(1))
    rest = text[m.end():]
    nxt = re.search(rf"^#{{1,{level}}}\s", rest, flags=re.M)
    return rest[: nxt.start()] if nxt else rest


def load_facets(facets_path):
    """必答清单：优先取“必答清单”一节，没有这一节就取整个文件的第一张表。"""
    text = pathlib.Path(facets_path).read_text()
    block = section(text, "必答清单") or text
    facets = {}
    for cells in table_rows(block):
        if not cells or not cells[0] or cells[0].startswith("<"):
            continue
        name = cells[0]
        source = cells[1] if len(cells) > 1 else ""
        facets[name] = 2 + (1 if "PAA" in source.upper() else 0)
    if not facets:
        print("必答清单里没有表或表为空：%s" % facets_path, file=sys.stderr)
        sys.exit(3)
    return facets


def load_reading(path):
    text = pathlib.Path(path).read_text()
    title = re.search(r"^#\s*阅读单：\s*(.+)$", text, flags=re.M)
    competitor = title.group(1).strip() if title else pathlib.Path(path).stem
    grades, unmatched = {}, []
    for cells in table_rows(text.split("## 遗留")[0]):
        if len(cells) < 2:
            continue
        name, grade = cells[0], cells[1]
        if grade not in DEFICIT:
            unmatched.append(f"{competitor}: 覆盖值不合法 “{grade}”（{name}）")
            continue
        grades[name] = grade
    # 遗留每条是 (标签, 原话)。标签格式 [shorts-at-ceremony]，见 agents/competitor-reader.md；没标签的标签为 None
    leftovers = []
    for line in section(text, "遗留").splitlines():
        line = line.strip()
        if not line.startswith("- ") or line[2:].strip() in ("无", "<", ""):
            continue
        m = re.match(r"-\s*\[([a-z0-9-]+)\]\s*(.+)$", line)
        leftovers.append((m.group(1), m.group(2).strip()) if m else (None, line[2:].strip()))
    conflict = section(text, "定位冲突").strip()
    return competitor, grades, leftovers, conflict, unmatched


def main():
    # -h 要在 argparse 检查必填参数之前处理，否则单独跑 -h 会先报缺 --facets
    if "-h" in sys.argv[1:] or "--help" in sys.argv[1:]:
        print(__doc__)
        return 0
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--facets", "--brief", dest="facets", required=True)
    ap.add_argument("--readings", nargs="+", required=True)
    ap.add_argument("--add", action="append", default=[])
    args = ap.parse_args()

    facets = load_facets(args.facets)
    for name in args.add:
        facets.setdefault(name, 2)

    readings = [load_reading(p) for p in args.readings if pathlib.Path(p).is_file()]
    if not readings:
        print("没有可用阅读单", file=sys.stderr)
        return 4
    competitors = [r[0] for r in readings]

    # 覆盖矩阵
    print("## 覆盖矩阵")
    print("| 需求面 | " + " | ".join(competitors) + " | 供给缺口 |")
    print("|---|" + "---|" * (len(competitors) + 1))
    scores = []
    for name, weight in facets.items():
        grades = []
        for _, g, _, _, _ in readings:
            grades.append(g.get(name, "未覆盖" if name in args.add else "？"))
        known = [DEFICIT[g] for g in grades if g in DEFICIT]
        deficit = statistics.mean(known) if known else float("nan")
        score = weight * deficit if known else float("nan")
        scores.append((name, weight, deficit, score, grades))
        print(f"| {name} | " + " | ".join(grades) + f" | {deficit:.1f} |")

    # 分数与三档
    print("\n## gap 分数")
    print("| 需求面 | 需求权重 | 供给缺口 | gap 分 | 档 |")
    print("|---|---|---|---|---|")
    ranked = sorted((s for s in scores if s[3] == s[3]), key=lambda s: -s[3])
    focus_names = {s[0] for s in ranked[:FOCUS_TOP_N] if s[2] >= FOCUS_MIN_DEFICIT}
    for name, weight, deficit, score, _ in ranked:
        tier = "焦点 gap" if name in focus_names else ("必提不聚焦" if deficit == 0 else "一般")
        print(f"| {name} | {weight} | {deficit:.1f} | {score:.1f} | {tier} |")

    # 遗留汇总：有标签的按标签计数，展示该标签第一次出现的原话；没标签的退回逐字计数。标签不同但意思相同的由模型合并
    print("\n## 遗留汇总（出现次数）")
    counts, first_text = {}, {}
    for competitor, _, leftovers, _, _ in readings:
        for tag, text_ in leftovers:
            key = tag or text_
            counts.setdefault(key, []).append(competitor)
            first_text.setdefault(key, (tag, text_))
    for key, who in sorted(counts.items(), key=lambda kv: -len(kv[1])):
        tag, text_ = first_text[key]
        label = f"[{tag}] {text_}" if tag else text_
        print(f"- {label} ×{len(who)}（{', '.join(who)}）")
    if not counts:
        print("- 无")

    # 定位冲突与未匹配
    conflicts = [(c, x) for c, _, _, x, _ in readings if x and x != "无"]
    print("\n## 定位冲突")
    for competitor, x in conflicts:
        print(f"- {competitor}：{x}")
    if not conflicts:
        print("- 无")

    unmatched = [u for *_, us in readings for u in us]
    for competitor, g, _, _, _ in readings:
        for name in g:
            if name not in facets:
                unmatched.append(f"{competitor}: 需求面名称对不上必答清单 “{name}”")
        for name in facets:
            if name not in g and name not in args.add:
                unmatched.append(f"{competitor}: 缺需求面 “{name}”")
    if unmatched:
        print("\n## 未匹配（修阅读单后重跑）")
        for u in unmatched:
            print(f"- {u}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
