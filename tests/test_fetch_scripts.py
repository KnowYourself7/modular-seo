"""fetch_serp.sh / fetch_keywords.sh：不碰网络，只测参数校验和 -h。"""
import os
import pathlib
import subprocess

REPO = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "skills/writing-seo-articles/scripts"
NO_KEY_ENV = {k: v for k, v in os.environ.items() if not k.startswith("DATAFORSEO_")}


def run(script, *args, env=None):
    return subprocess.run(["bash", str(SCRIPTS / script), *args], capture_output=True, text=True, env=env)


def test_fetch_serp_help_exits_zero():
    result = run("fetch_serp.sh", "-h")
    assert result.returncode == 0
    assert "用法" in result.stdout and "DATAFORSEO_LOGIN" in result.stdout


def test_fetch_serp_without_credentials_is_exit_2(tmp_path):
    result = run("fetch_serp.sh", "--keyword", "x", "--out", str(tmp_path / "00-serp.json"), env=NO_KEY_ENV)
    assert result.returncode == 2
    assert "DATAFORSEO_LOGIN" in result.stderr


def test_fetch_keywords_requires_kind(tmp_path):
    result = run("fetch_keywords.sh", "--keyword", "x", "--out", str(tmp_path / "k.json"))
    assert result.returncode == 2
    assert "--kind" in result.stderr


def test_fetch_keywords_rejects_unknown_kind(tmp_path):
    result = run("fetch_keywords.sh", "--keyword", "x", "--kind", "ideas", "--out", str(tmp_path / "k.json"))
    assert result.returncode == 2


def test_fetch_keywords_overview_requires_keywords_file(tmp_path):
    result = run("fetch_keywords.sh", "--kind", "overview", "--out", str(tmp_path / "o.json"))
    assert result.returncode == 2
    assert "--keywords-file" in result.stderr


def test_fetch_keywords_overview_skips_invalid_keywords_before_credentials_check(tmp_path):
    """超过 80 字符或 10 个单词的词接口拒收，脚本先过滤；名单全被过滤掉时退出码 4。"""
    keywords_file = tmp_path / "missing.txt"
    keywords_file.write_text("one two three four five six seven eight nine ten eleven\n", encoding="utf-8")
    result = run("fetch_keywords.sh", "--kind", "overview", "--keywords-file", str(keywords_file),
                 "--out", str(tmp_path / "o.json"), env=NO_KEY_ENV)
    assert result.returncode == 4
    assert "跳过" in result.stderr


def test_fetch_serp_summarize_prints_tables_offline(tmp_path):
    """--summarize 不碰网络：打印摘要表（功能、客户页面）和前 10 名自然结果表，标题里的竖线要转义。"""
    fixtures = pathlib.Path(__file__).parent / "fixtures"
    result = run("fetch_serp.sh", "--summarize", str(fixtures / "00-serp-organic.json"),
                 "--client-domain", "example.com", env=NO_KEY_ENV)
    assert result.returncode == 0, result.stderr
    assert "| 取数日期 | 2026-11-01 |" in result.stdout
    assert "| 功能 | ai_overview、organic、people_also_ask |" in result.stdout
    assert "| 客户页面 | 排名 3 https://example.com/blog/linen-pants；AI 概览引用 https://example.com/blog/linen-pants |" in result.stdout
    assert "| 2 | https://a.com/post | a.com | A title \\| with pipe | A desc |  |  |" in result.stdout
    assert "| 5 | https://b.com/guide | b.com | B title | B desc |  |  |" in result.stdout
    assert "| 4 |" not in result.stdout  # PAA 不进自然结果表


def test_fetch_serp_summarize_without_client_domain_says_so():
    fixtures = pathlib.Path(__file__).parent / "fixtures"
    result = run("fetch_serp.sh", "--summarize", str(fixtures / "00-serp-organic.json"), env=NO_KEY_ENV)
    assert result.returncode == 0, result.stderr
    assert "| 客户页面 | 没给 --client-domain |" in result.stdout


NO_PPLX_ENV = {k: v for k, v in os.environ.items() if not k.startswith("PERPLEXITY_")}


def test_fetch_research_help_exits_zero():
    result = run("fetch_research.sh", "-h")
    assert result.returncode == 0
    assert "用法" in result.stdout and "PERPLEXITY_API_KEY" in result.stdout


def test_fetch_research_without_key_is_exit_2(tmp_path):
    result = run("fetch_research.sh", "--question", "x", "--out", str(tmp_path / "01-x.json"), env=NO_PPLX_ENV)
    assert result.returncode == 2
    assert "PERPLEXITY_API_KEY" in result.stderr


def test_fetch_research_summarize_writes_material_markdown(tmp_path):
    """--summarize 不碰网络：从已有返回写材料 Markdown（正文 + 来源表），打印费用和来源数。"""
    fixtures = pathlib.Path(__file__).parent / "fixtures"
    out_md = tmp_path / "01-linen.md"
    result = run("fetch_research.sh", "--summarize", str(fixtures / "04-research-sample.json"), "--out-md", str(out_md), env=NO_PPLX_ENV)
    assert result.returncode == 0, result.stderr
    assert "费用 0.41 USD" in result.stdout and "来源 2 条" in result.stdout
    text = out_md.read_text(encoding="utf-8")
    assert "Linen at 150-180 gsm" in text
    assert "| 1 | 2026-03-01 | OEKO-TEX STANDARD 100 \\| Standard | https://www.oeko-tex.com/en/our-standards/oeko-tex-standard-100 |" in text
    assert "| 2 | 2025-07-10 |" in text


def test_fetch_serp_top10_has_domain_column_resolved_from_breadcrumb():
    """前 10 名表加"域名"列：goto 跳转行从 breadcrumb 第一段取主机名；其余行取 domain 或 URL 主机，都去掉 www.。
    客户页面是 goto 行时也要认出来（breadcrumb 含客户域名）。"""
    fixtures = pathlib.Path(__file__).parent / "fixtures"
    result = run("fetch_serp.sh", "--summarize", str(fixtures / "00-serp-organic.json"),
                 "--client-domain", "gq.com", env=NO_KEY_ENV)
    assert result.returncode == 0, result.stderr
    assert "| 排名 | URL | 域名 | 标题 | 描述 | 页面类型 | 文章类型 |" in result.stdout
    assert "| 6 | https://google.com/goto?url=XYZ | gq.com | How to Wear a Sweater Vest |" in result.stdout
    assert "| 2 | https://a.com/post | a.com |" in result.stdout
    assert "| 客户页面 | 排名 6 https://google.com/goto?url=XYZ |" in result.stdout
