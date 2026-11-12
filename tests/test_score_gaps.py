"""score_gaps.py 的 --add 语义：阅读单有评级用评级，没评的竞对才记未覆盖。"""
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = REPO / "skills/writing-seo-articles/scripts/score_gaps.py"
FIXTURES = pathlib.Path(__file__).parent / "fixtures"


def run_score_gaps(*extra_args):
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT),
         "--facets", str(FIXTURES / "话题卡.md"),
         "--readings", str(FIXTURES / "readings/01-a.md"), str(FIXTURES / "readings/02-b.md"),
         *extra_args],
        capture_output=True, text=True,
    )


def test_add_keeps_reading_grade_and_defaults_missing_to_uncovered():
    result = run_score_gaps("--add", "会不会缩水")
    assert result.returncode == 0, result.stderr
    assert "| 会不会缩水 | 薄弱 | 未覆盖 | 2.0 |" in result.stdout
    assert "未匹配" not in result.stdout


def test_extra_facet_without_add_is_reported_unmatched():
    result = run_score_gaps()
    assert result.returncode == 0, result.stderr
    assert "话题名称对不上话题卡 “会不会缩水”" in result.stdout


def test_help_flag_works_without_required_args():
    """`-h` 单独跑要能打印用法并退出 0，不能先报缺 --facets。"""
    import subprocess
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "-h"], capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "用法" in result.stdout


def test_old_reading_sheet_with_leftover_section_is_tolerated_and_ignored():
    """追问话题这条通路删了：阅读单不再有"遗留"节，脚本不汇总、不输出。
    旧阅读单（夹具 01-a）还带"## 遗留"时不报错，里面的条目不进任何输出。"""
    result = run_score_gaps()
    assert result.returncode == 0, result.stderr
    assert "遗留" not in result.stdout
    assert "追问" not in result.stdout
    assert "shrink" not in result.stdout


def test_fully_covered_topic_is_benchmark_tier():
    """竞对都写充分的话题记"共识"：要写到竞对的深度，只是不加料。旧档名"必提不聚焦""对标"不再当类型名。"""
    result = run_score_gaps("--add", "会不会缩水")
    assert result.returncode == 0, result.stderr
    assert "| 怎么熨 | 2 | 0.0 | 0.0 | 共识 |" in result.stdout
    assert "必提不聚焦" not in result.stdout


def test_original_question_has_no_special_type():
    """"主干"这个类型删了。原话问题那一行（来源定位卡）和别的话题一样分类：竞对都写充分，就是共识。"""
    result = run_score_gaps("--add", "会不会缩水")
    assert result.returncode == 0, result.stderr
    assert "| 怎么选尺码 | 1 | 0.0 | 0.0 | 共识 |" in result.stdout
    assert "主干" not in result.stdout


def test_benchmark_standard_lists_how_each_competitor_covered_it():
    """阅读单"充分靠什么"列按话题汇总，只收评为充分的行；写"无"的不出行。"""
    result = run_score_gaps("--add", "会不会缩水")
    assert result.returncode == 0, result.stderr
    benchmark_block = result.stdout.split("## 对标标准", 1)[1].split("\n## ", 1)[0]
    assert "| 怎么选尺码 | 01-a | 尺码表加三种身形的实测 |" in benchmark_block
    assert "| 怎么熨 | 01-a | 分三步讲温度和蒸汽 |" in benchmark_block
    assert "02-b" not in benchmark_block
    assert "| 怎么洗 |" not in benchmark_block


def test_reading_sheet_rows_answering_no_topic_are_skipped():
    """阅读单按竞对标题一行一行写，答不上话题卡任何话题的行"答的话题"写"无"。
    脚本跳过这些行：不进矩阵，不报未匹配，也不把"无"当话题。"""
    result = run_score_gaps("--add", "会不会缩水")
    assert result.returncode == 0, result.stderr
    assert "| 无 |" not in result.stdout.split("## 对标标准", 1)[0]
    assert "未匹配" not in result.stdout


def test_topic_answered_in_two_sections_takes_the_best_grade():
    """同一话题被几节答到就写几行。合并时取覆盖最好的那行，"充分靠什么"也取那行。
    01-a 里"怎么熨"在 3.2 节薄弱、第 4 节充分，算充分，供给缺口 0。"""
    result = run_score_gaps()
    assert result.returncode == 0, result.stderr
    assert "| 怎么熨 | 充分 | 充分 | 0.0 |" in result.stdout
    assert "| 怎么熨 | 2 | 0.0 | 0.0 | 共识 |" in result.stdout


def test_columns_are_found_by_header_name_not_position():
    """列按表头名找，不按位置：老格式（话题 / 覆盖 / 证据 / 充分靠什么）照样能读。"""
    import tempfile
    old_sheet = (
        "# 阅读单：03-c\n\n"
        "| 话题 | 覆盖 | 证据 | 充分靠什么 |\n|---|---|---|---|\n"
        "| 怎么洗 | 充分 | x | 水温和洗涤剂各一段 |\n"
        "| 怎么选尺码 | 充分 | x | 无 |\n| 怎么熨 | 充分 | x | 无 |\n| 怎么收纳 | 充分 | x | 无 |\n"
        "| 怎么叠 | 充分 | x | 无 |\n| 怎么染 | 充分 | x | 无 |\n| 怎么补 | 充分 | x | 无 |\n\n"
        "## 定位冲突\n无\n"
    )
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as handle:
        handle.write(old_sheet)
    result = subprocess.run(
        [sys.executable, "-I", str(SCRIPT), "--facets", str(FIXTURES / "话题卡.md"),
         "--readings", handle.name],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "| 怎么洗 | 03-c | 水温和洗涤剂各一段 |" in result.stdout
    assert "未匹配" not in result.stdout


def test_demand_weight_counts_sources_and_volume_band():
    """需求权重 = 来源种数（PAA 算 2）+ 搜索量档（<10 记 0，10 到 99 记 1，100 到 999 记 2，≥1000 记 3）。
    怎么洗：PAA（2）+ 100（2）= 4；怎么选尺码：定位卡（1）+ 空（0）= 1。覆盖不再按必答砍词，权重在这里算。"""
    result = run_score_gaps()
    assert result.returncode == 0, result.stderr
    assert "| 怎么洗 | 4 |" in result.stdout
    assert "| 怎么选尺码 | 1 | 0.0 | 0.0 | 共识 |" in result.stdout
    assert "必答" not in result.stdout


def test_output_names_tier_focus_without_the_word_gap():
    """用词统一：等级叫"焦点"不叫"焦点 gap"，分数叫"缺口分"不叫"gap 分"，输出里不再出现 gap。"""
    result = run_score_gaps()
    assert result.returncode == 0, result.stderr
    assert "## 缺口分" in result.stdout
    assert "gap" not in result.stdout.lower()


def test_topic_types_consensus_needs_half_sufficient_else_coverage():
    """类型三种：共识 / 焦点 / 覆盖。共识的门槛是不少于一半竞对写充分，不要求全部；
    怎么收纳：两家里一家充分，算共识。表头叫"类型"，不叫"等级"。"""
    result = run_score_gaps()
    assert result.returncode == 0, result.stderr
    assert "| 话题 | 需求权重 | 供给缺口 | 缺口分 | 类型 |" in result.stdout
    assert "| 怎么收纳 | 2 | 0.5 | 1.0 | 共识 |" in result.stdout


def test_focus_is_top_three_non_consensus_by_gap_score_rest_is_coverage():
    """焦点 = 不是共识的话题里缺口分最高的 3 个，竞对都写得浅（depth gap）也能进。
    怎么洗 8.0、怎么叠 2.0、怎么染 2.0 进前三。怎么补：两家都薄弱、没人搜，缺口分 1.0 排第四，
    是 commodity gap，落到覆盖。"""
    result = run_score_gaps()
    assert result.returncode == 0, result.stderr
    assert "| 怎么洗 | 4 | 2.0 | 8.0 | 焦点 |" in result.stdout
    assert "| 怎么叠 | 2 | 1.0 | 2.0 | 焦点 |" in result.stdout
    assert "| 怎么染 | 2 | 1.0 | 2.0 | 焦点 |" in result.stdout
    assert "| 怎么补 | 1 | 1.0 | 1.0 | 覆盖 |" in result.stdout


def test_rows_appended_by_focus_step_with_source_competitor_shared_are_skipped():
    """聚焦往话题卡追加的行来源写"竞对共有"，阅读单里没有它的评级。重跑脚本时跳过，不进矩阵，不报未匹配。"""
    result = run_score_gaps("--add", "会不会缩水")
    assert result.returncode == 0, result.stderr
    assert "面料有哪些" not in result.stdout
    assert "未匹配" not in result.stdout
