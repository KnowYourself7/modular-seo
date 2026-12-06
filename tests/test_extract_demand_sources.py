"""extract_demand_sources.sh：没有 00-serp.json 时，脚本仍要能抽扩词。"""
import json
import pathlib
import subprocess

REPO = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = REPO / "skills/writing-seo-articles/scripts/extract_demand_sources.sh"
FIXTURES = pathlib.Path(__file__).parent / "fixtures"


def test_runs_without_serp_and_marks_missing_sources():
    result = subprocess.run(
        ["bash", str(SCRIPT), "--suggestions", str(FIXTURES / "00-keywords-suggestions.json")],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "缺失来源：PAA、相关搜索 相关词" in result.stdout
    assert "| 扩词 | linen pants men | 500 | commercial |" in result.stdout


def test_no_input_at_all_is_a_usage_error():
    result = subprocess.run(["bash", str(SCRIPT)], capture_output=True, text=True)
    assert result.returncode == 2


def test_accepts_mcp_ai_subset_shape():
    """mcp__dataforseo__api_request 默认返回精简结构：items 在顶层，没有 tasks[0].result[0]。"""
    result = subprocess.run(
        [
            "bash", str(SCRIPT),
            "--serp", str(FIXTURES / "00-serp-mcp.json"),
            "--suggestions", str(FIXTURES / "00-keywords-suggestions-mcp.json"),
            "--related", str(FIXTURES / "00-keywords-related-mcp.json"),
        ],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "| PAA | Are linen pants business casual? |  |  |" in result.stdout
    assert "| 相关搜索 | linen pants men |  |  |" in result.stdout
    assert "| 扩词 | linen pants men | 500 | commercial |" in result.stdout
    assert "| 相关词 | linen pants women | 300 | commercial |" in result.stdout
    # 精简结构里核心词自己也是一个 item，没有 depth 字段，不能当相关词列出来
    assert "| 相关词 | linen pants |" not in result.stdout


def test_related_sub_keywords_are_listed_without_volume():
    """related_keywords 子列表里的词也要进表，来源"相关词子项"，去重，搜索量留空。"""
    result = subprocess.run(
        ["bash", str(SCRIPT), "--related", str(FIXTURES / "00-keywords-related-mcp.json")],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "| 相关词子项 | linen pants men |  |  |" in result.stdout
    assert result.stdout.count("| 相关词子项 | linen pants men |") == 1


def run(*args):
    return subprocess.run(["bash", str(SCRIPT), *args], capture_output=True, text=True)


def test_missing_lists_only_rows_without_volume():
    """--missing 只列没有搜索量的词：PAA、相关搜索、相关词子项，一行一个，小写、去问号、去重。"""
    result = run(
        "--serp", str(FIXTURES / "00-serp-mcp.json"),
        "--suggestions", str(FIXTURES / "00-keywords-suggestions-mcp.json"),
        "--related", str(FIXTURES / "00-keywords-related-mcp.json"),
        "--missing",
    )
    assert result.returncode == 0, result.stderr
    lines = result.stdout.strip().splitlines()
    assert "are linen pants business casual" in lines
    assert "linen pants men" in lines
    assert len(lines) == len(set(lines))
    assert not any(line.startswith("|") for line in lines)
    assert "linen pants women" not in lines  # 相关词有搜索量，不在缺量名单里


def test_overview_fills_volume_and_intent_for_rows_without_volume():
    result = run(
        "--serp", str(FIXTURES / "00-serp-mcp.json"),
        "--related", str(FIXTURES / "00-keywords-related-mcp.json"),
        "--overview", str(FIXTURES / "00-keywords-overview-mcp.json"),
    )
    assert result.returncode == 0, result.stderr
    assert "| PAA | Are linen pants business casual? | 50 | informational |" in result.stdout
    assert "| 相关词子项 | linen pants men | 500 | commercial |" in result.stdout
    assert "| 相关搜索 | linen pants men | 500 | commercial |" in result.stdout
    assert "未收录" in result.stdout  # 补查后仍无量的行在表头计数


def write_suggestions_with_monthly(tmp_path, monthly_volumes_newest_first):
    """造一份扩词返回：核心词带逐月搜索量。DataForSEO 的逐月数组最近的月份在前。"""
    monthly_searches = [{"year": year, "month": month, "search_volume": volume}
                        for (year, month), volume in monthly_volumes_newest_first]
    suggestions = {"tasks": [{"status_code": 20000, "result": [{
        "seed_keyword_data": {"keyword": "sweater vest outfits for men",
                              "keyword_info": {"search_volume": 880, "monthly_searches": monthly_searches},
                              "search_intent_info": {"main_intent": "commercial"}},
        "items": []}]}]}
    suggestions_file = tmp_path / "00-keywords-suggestions.json"
    suggestions_file.write_text(json.dumps(suggestions), encoding="utf-8")
    return suggestions_file


SWEATER_VEST_MONTHS = [((2026, 9), 880), ((2026, 8), 590), ((2026, 7), 590), ((2026, 6), 480),
                       ((2026, 5), 720), ((2026, 4), 720), ((2026, 3), 720), ((2026, 2), 720),
                       ((2026, 1), 1000), ((2025, 12), 1600), ((2025, 11), 1600), ((2025, 10), 1300)]


def test_seed_monthly_searches_listed_oldest_first_with_peak_and_trough(tmp_path):
    """核心词逐月搜索量按旧到新列出；最高月不低于最低月 2 倍记季节词，写旺季、淡季月份和倍数。"""
    result = run("--suggestions", str(write_suggestions_with_monthly(tmp_path, SWEATER_VEST_MONTHS)))
    assert result.returncode == 0, result.stderr
    assert ("核心词逐月（旧→新）：2025-10 1300、2025-11 1600、2025-12 1600、2026-01 1000、2026-02 720、2026-03 720、"
            "2026-04 720、2026-05 720、2026-06 480、2026-07 590、2026-08 590、2026-09 880") in result.stdout
    assert "季节词：是｜旺季 11、12 月（1600）｜淡季 6 月（480）｜最高是最低的 3.3 倍" in result.stdout


def test_flat_monthly_searches_is_not_seasonal(tmp_path):
    months = [((2026, month), 100 + month * 5) for month in range(12, 0, -1)]
    result = run("--suggestions", str(write_suggestions_with_monthly(tmp_path, months)))
    assert result.returncode == 0, result.stderr
    assert "季节词：否｜旺季 12 月（160）｜淡季 1 月（105）｜最高是最低的 1.5 倍" in result.stdout


def test_trough_of_zero_counts_as_seasonal(tmp_path):
    months = [((2026, month), 0 if month in (6, 7) else 50) for month in range(12, 0, -1)]
    result = run("--suggestions", str(write_suggestions_with_monthly(tmp_path, months)))
    assert result.returncode == 0, result.stderr
    assert "季节词：是｜旺季 1、2、3、4、5、8、9、10、11、12 月（50）｜淡季 6、7 月（0）｜最低月为 0" in result.stdout


def test_seed_without_monthly_searches_says_not_fetched():
    result = run("--suggestions", str(FIXTURES / "00-keywords-suggestions.json"))
    assert result.returncode == 0, result.stderr
    assert "核心词逐月：未取到" in result.stdout
    assert "季节词" not in result.stdout


def test_missing_mode_does_not_print_monthly_lines(tmp_path):
    result = run("--suggestions", str(write_suggestions_with_monthly(tmp_path, SWEATER_VEST_MONTHS)), "--missing")
    assert result.returncode == 0, result.stderr
    assert "逐月" not in result.stdout and "季节词" not in result.stdout
