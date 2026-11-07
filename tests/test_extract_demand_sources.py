"""extract_demand_sources.sh：没有 00-serp.json 时，脚本仍要能抽扩词。"""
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
