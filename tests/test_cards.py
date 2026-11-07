"""cards.py：找卡、校验卡、生成 index。不碰网络。"""
import pathlib
import shutil
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = REPO / "skills/writing-seo-articles/scripts/cards.py"
FIXTURES = pathlib.Path(__file__).parent / "fixtures"
INDUSTRY = FIXTURES / "industry-ok"
CLIENT = FIXTURES / "client-ok"


def run(*args):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], capture_output=True, text=True)


def test_help_exits_zero():
    result = run("-h")
    assert result.returncode == 0 and "用法" in result.stdout


def test_find_by_entity_searches_both_libraries_and_marks_review_due():
    """按实体找，行业库和客户库一起出；过了 review_by 的标"待复查"；retired 的不出现。"""
    result = run("find", "--industry", str(INDUSTRY), "--client", str(CLIENT), "--entity", "毛衣背心")
    assert result.returncode == 0, result.stderr
    assert "| K001 | 毛衣背心 | 要不要打领带 | 打不打都可以 | current |" in result.stdout
    assert "| K002 | 毛衣背心 | 配什么裤子 | 灰色配深色裤 | 待复查 |" in result.stdout
    assert "K003" not in result.stdout
    assert "F001" not in result.stdout   # 实体不同


def test_find_by_tag_and_query_and_client_cards():
    result = run("find", "--industry", str(INDUSTRY), "--client", str(CLIENT), "--tags", "物流")
    assert result.returncode == 0, result.stderr
    assert "| F001 | COOFANDY | 美仓直发时效 |" in result.stdout
    assert "K001" not in result.stdout
    result = run("find", "--industry", str(INDUSTRY), "--client", str(CLIENT), "--query", "深色裤")
    assert "| K002 |" in result.stdout


def test_find_lists_material_leads_for_entity():
    """材料里提过这个实体的文件和"划掉"记录也列出来，告诉模型以前查过什么。"""
    result = run("find", "--industry", str(INDUSTRY), "--client", str(CLIENT), "--entity", "毛衣背心")
    assert "## 材料里的线索" in result.stdout
    assert "2026-01-01-毛衣背心.md" in result.stdout
    assert "划掉：Pinterest 页面，二级来源。" in result.stdout


def test_find_nothing_prints_none_and_exits_zero():
    result = run("find", "--industry", str(INDUSTRY), "--client", str(CLIENT), "--entity", "不存在的实体")
    assert result.returncode == 0
    assert "- 无" in result.stdout


def test_check_passes_valid_cards_and_fails_on_missing_field_bad_value_and_id_mismatch(tmp_path):
    ok = run("check", str(INDUSTRY / "知识卡/K001-毛衣背心-要不要打领带.md"), str(CLIENT / "知识卡/F001-COOFANDY-美仓直发时效.md"))
    assert ok.returncode == 0, ok.stdout + ok.stderr
    undated = tmp_path / "K020-毛衣背心-来历.md"   # 原文没标日期时 published 写"页面未标日期"，不算错
    undated.write_text((INDUSTRY / "知识卡/K001-毛衣背心-要不要打领带.md").read_text(encoding="utf-8").replace("id: K001", "id: K020").replace("published: 2024-01-01", "published: 页面未标日期"), encoding="utf-8")
    assert run("check", str(undated)).returncode == 0
    bad = tmp_path / "K009-毛衣背心-颜色.md"
    text = (INDUSTRY / "知识卡/K001-毛衣背心-要不要打领带.md").read_text(encoding="utf-8")
    text = text.replace("id: K001", "id: K010").replace("status: current", "status: maybe").replace("适用范围（Scope）：日常场合。\n", "")
    bad.write_text(text, encoding="utf-8")
    result = run("check", str(bad))
    assert result.returncode == 1
    assert "id 和文件名不一致" in result.stdout
    assert "status 取值不合法" in result.stdout
    assert "缺 适用范围" in result.stdout


def test_check_statistic_card_needs_method_and_duplicate_ids_are_reported(tmp_path):
    lib = tmp_path / "lib" / "知识卡"
    shutil.copytree(INDUSTRY / "知识卡", lib)
    dup = lib / "K001-毛衣背心-重复.md"
    dup.write_text((lib / "K001-毛衣背心-要不要打领带.md").read_text(encoding="utf-8"), encoding="utf-8")
    stat = lib / "K004-针织-克重.md"
    stat.write_text((lib / "K001-毛衣背心-要不要打领带.md").read_text(encoding="utf-8").replace("id: K001", "id: K004").replace("claim_type: source_claim", "claim_type: statistic"), encoding="utf-8")
    result = run("check", str(dup), str(stat))
    assert result.returncode == 1
    assert "编号重复" in result.stdout
    assert "数据类的卡缺 方法和样本" in result.stdout


def test_index_regenerates_table_from_card_headers(tmp_path):
    lib = tmp_path / "mens-fashion"
    shutil.copytree(INDUSTRY, lib)
    result = run("index", str(lib))
    assert result.returncode == 0, result.stderr
    text = (lib / "知识卡/index.md").read_text(encoding="utf-8")
    assert text.startswith("# 知识卡 index：mens-fashion")
    assert "| 编号 | 实体 | 属性 | 值 | 声明类型 | 状态 | 核对日期 | 复查日期 | 下游引用 |" in text
    assert "| K001 | 毛衣背心 | 要不要打领带 | 打不打都可以 | source_claim | current | 2026-01-01 | 2099-01-01 |" in text
    assert "| K003 | 针织 | 缩水率 |" in text   # 停用的也在目录里，状态列标 retired
    assert "脚本生成" in text
