#!/usr/bin/env python3
"""合并阅读员的阅读单，输出覆盖矩阵、缺口分、类型和对标标准。

用法：
  score_gaps.py --facets articles/<slug>/02-话题卡.md --readings articles/<slug>/03-readings/*.md
                [--add "<话题>"]...   # 不在话题卡里的话题：阅读单里评过的用评级，没评的竞对记未覆盖
  --facets 指话题卡文件（templates/话题卡.md 的格式，第一张表）；--brief 是旧名，等价

打分（文档只写公式，权重在这里改）：
  缺口分 = 需求权重 × 供给缺口
  需求权重：来源种数 + 搜索量档。来源种数按话题卡"来源"列的顿号数，PAA 算 2 种；
            搜索量档按"搜索量合计"列：<10 记 0，10 到 99 记 1，100 到 999 记 2，≥1000 记 3，空记 0。
            --add 进来的话题没有这两列，记 2
  供给缺口：每家竞对 未覆盖 3 / 偏离 3 / 薄弱 1 / 充分 0，取平均
  定位系数（落在"不能写成"里出局）是语义判断，脚本不做，增益规划那步由模型剔除

类型（话题卡里每个话题属于哪一类，决定写多深）：
  共识     ：不少于一半竞对评为充分（Consensus Topics）；写到"对标标准"那一深度，不加料
  焦点     ：不是共识的话题里，缺口分最高的 3 个（Gap Topics）。竞对没写是 topic gap，写得浅是 depth gap；
             比所有竞对深，加增益
  覆盖     ：其余；顺着 JTBD 旅程自然提及并解释，一两段答完。
             竞对都写得浅、又没什么人搜的话题（commodity gap）需求权重低，缺口分排不进前 3，自然落在这一类
  话题卡里来源写"竞对共有"的行是聚焦追加的共识话题，脚本跳过，不进矩阵

对标标准：阅读单"充分靠什么"列，按话题汇总评为充分的那几家；写"无"或没有这列的不出行。

阅读单（格式见 agents/competitor-reader.md）：第一个二级标题之前的那张表，按竞对标题一行一行写。
  列按表头名找，不按位置：话题列叫"答的话题"（旧格式叫"话题"），评级列叫"覆盖"，深度列叫"充分靠什么"。
  话题名称必须和话题卡逐字一致，对不上的会列在"未匹配"里。
  "答的话题"写"无"的行是竞对有、话题卡没有的标题，跳过。
  同一话题出现多行（几节都答到）取覆盖最好的那行，"充分靠什么"也取那行。
  "## 定位冲突"节按标题名读；"## 遗留"节不再读，也不报错。
退出码：0 成功；2 参数错；3 话题卡文件里没有表；4 没有可用阅读单
"""
import argparse
import pathlib
import re
import statistics
import sys

DEFICIT = {"未覆盖": 3, "偏离": 3, "薄弱": 1, "充分": 0}
FOCUS_TOP_N = 3


def table_header_and_rows(block):
    """Markdown 表格：返回 (表头单元格, 正文行列表)，分隔行去掉。没有表返回 ([], [])。"""
    rows = []
    for line in block.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
            continue
        rows.append(cells)
    return (rows[0], rows[1:]) if rows else ([], [])


def table_rows(block):
    """Markdown 表格正文行，去掉表头和分隔行，返回每行的单元格列表。"""
    return table_header_and_rows(block)[1]


def column_index(header, *names):
    """按表头名找列号，几个名字里先命中的算；都没有返回 None。"""
    for name in names:
        if name in header:
            return header.index(name)
    return None


def section(text, heading):
    """返回某个标题下、到下一个同级或更高级标题前的文本。"""
    m = re.search(rf"^(#{{1,6}})\s*{re.escape(heading)}\s*$", text, flags=re.M)
    if not m:
        return ""
    level = len(m.group(1))
    rest = text[m.end():]
    nxt = re.search(rf"^#{{1,{level}}}\s", rest, flags=re.M)
    return rest[: nxt.start()] if nxt else rest


ADDED_FACET_WEIGHT = 2   # --add 进来的话题没有来源和搜索量，给一个中间值
VOLUME_BANDS = ((1000, 3), (100, 2), (10, 1))   # 搜索量下限 → 档位；低于 10 或空记 0


def demand_weight(source, volume):
    """需求权重 = 来源种数 + 搜索量档。来源按顿号或逗号分，PAA 算 2 种。"""
    kinds = [k.strip() for k in re.split(r"[、,，]", source) if k.strip()]
    source_count = sum(2 if k.upper() == "PAA" else 1 for k in kinds)
    digits = re.sub(r"[^0-9]", "", volume)
    volume_number = int(digits) if digits else 0
    band = next((b for floor, b in VOLUME_BANDS if volume_number >= floor), 0)
    return source_count + band


def load_facets(facets_path):
    """话题卡：优先取“话题卡”一节，没有这一节就取整个文件的第一张表。"""
    text = pathlib.Path(facets_path).read_text()
    block = section(text, "话题卡") or text
    facets = {}
    for cells in table_rows(block):
        if not cells or not cells[0] or cells[0].startswith("<"):
            continue
        name = cells[0]
        source = cells[1] if len(cells) > 1 else ""
        volume = cells[2] if len(cells) > 2 else ""
        # 来源"竞对共有"的行是聚焦追加的，阅读单里没有它的评级，不进矩阵
        if "竞对共有" in source:
            continue
        facets[name] = demand_weight(source, volume)
    if not facets:
        print("话题卡里没有表或表为空：%s" % facets_path, file=sys.stderr)
        sys.exit(3)
    return facets


def load_reading(path):
    text = pathlib.Path(path).read_text()
    title = re.search(r"^#\s*阅读单：\s*(.+)$", text, flags=re.M)
    competitor = title.group(1).strip() if title else pathlib.Path(path).stem
    grades, how_covered, unmatched = {}, {}, []
    # 评级表在第一个二级标题之前；后面的结构元素、旧阅读单的遗留都不读
    header, rows = table_header_and_rows(text.split("\n## ")[0])
    topic_col = column_index(header, "答的话题", "话题")
    grade_col = column_index(header, "覆盖")
    how_col = column_index(header, "充分靠什么")
    if topic_col is None or grade_col is None:
        unmatched.append(f"{competitor}: 评级表缺“答的话题”或“覆盖”列")
        rows = []
    for cells in rows:
        if len(cells) <= max(topic_col or 0, grade_col or 0):
            continue
        name, grade = cells[topic_col], cells[grade_col]
        if name in ("", "无"):
            continue  # 竞对有、话题卡没有的标题
        if grade not in DEFICIT:
            unmatched.append(f"{competitor}: 覆盖值不合法 “{grade}”（{name}）")
            continue
        # 同一话题几节都答到：留覆盖最好的那行
        if name in grades and DEFICIT[grades[name]] <= DEFICIT[grade]:
            continue
        grades[name] = grade
        how_text = cells[how_col] if how_col is not None and len(cells) > how_col else ""
        if grade == "充分" and how_text not in ("", "无", "-"):
            how_covered[name] = how_text
        else:
            how_covered.pop(name, None)
    conflict = section(text, "定位冲突").strip()
    return competitor, grades, conflict, unmatched, how_covered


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
        facets.setdefault(name, ADDED_FACET_WEIGHT)

    readings = [load_reading(p) for p in args.readings if pathlib.Path(p).is_file()]
    if not readings:
        print("没有可用阅读单", file=sys.stderr)
        return 4
    competitors = [r[0] for r in readings]

    # 覆盖矩阵
    print("## 覆盖矩阵")
    print("| 话题 | " + " | ".join(competitors) + " | 供给缺口 |")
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

    # 分数与分档
    print("\n## 缺口分")
    print("| 话题 | 需求权重 | 供给缺口 | 缺口分 | 类型 |")
    print("|---|---|---|---|---|")
    ranked = sorted((s for s in scores if s[3] == s[3]), key=lambda s: -s[3])
    def is_consensus(grades):
        graded_count = sum(1 for g in grades if g in DEFICIT)
        return graded_count > 0 and sum(1 for g in grades if g == "充分") * 2 >= graded_count

    # 先分出共识；剩下的按缺口分取前 3 名当焦点，缺口分为 0 的不算
    gap_candidates = [s for s in ranked if not is_consensus(s[4]) and s[3] > 0]
    focus_names = {s[0] for s in gap_candidates[:FOCUS_TOP_N]}
    for name, weight, deficit, score, grades in ranked:
        if is_consensus(grades):
            topic_type = "共识"
        elif name in focus_names:
            topic_type = "焦点"
        else:
            topic_type = "覆盖"
        print(f"| {name} | {weight} | {deficit:.1f} | {score:.1f} | {topic_type} |")

    # 对标标准：竞对写充分时靠的是什么，写手照这个深度写
    print("\n## 对标标准")
    print("| 话题 | 竞对 | 充分靠什么 |")
    print("|---|---|---|")
    benchmark_rows = [(name, competitor, how[name])
                      for name in facets
                      for competitor, _, _, _, how in readings if name in how]
    for name, competitor, how_text in benchmark_rows:
        print(f"| {name} | {competitor} | {how_text} |")
    if not benchmark_rows:
        print("| 无 | | |")

    # 定位冲突与未匹配
    conflicts = [(c, x) for c, _, x, _, _ in readings if x and x != "无"]
    print("\n## 定位冲突")
    for competitor, x in conflicts:
        print(f"- {competitor}：{x}")
    if not conflicts:
        print("- 无")

    unmatched = [u for *_, us, _ in readings for u in us]
    for competitor, g, _, _, _ in readings:
        for name in g:
            if name not in facets:
                unmatched.append(f"{competitor}: 话题名称对不上话题卡 “{name}”")
        for name in facets:
            if name not in g and name not in args.add:
                unmatched.append(f"{competitor}: 缺话题 “{name}”")
    if unmatched:
        print("\n## 未匹配（修阅读单后重跑）")
        for u in unmatched:
            print(f"- {u}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
