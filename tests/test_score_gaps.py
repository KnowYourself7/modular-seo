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
         "--facets", str(FIXTURES / "必答清单.md"),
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
    assert "需求面名称对不上必答清单 “会不会缩水”" in result.stdout


def test_help_flag_works_without_required_args():
    """`-h` 单独跑要能打印用法并退出 0，不能先报缺 --facets。"""
    import subprocess
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "-h"], capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "用法" in result.stdout


def test_leftovers_are_counted_by_tag():
    """遗留按 [标签] 聚合：同标签不同措辞算同一条，展示第一条原话。"""
    result = run_score_gaps()
    assert result.returncode == 0, result.stderr
    assert "- [shrink] Will it shrink after a wash? ×2（01-a, 02-b）" in result.stdout
