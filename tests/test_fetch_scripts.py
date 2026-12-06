"""fetch_serp.sh / fetch_keywords.sh：不碰网络。取数路径用 tests/fake-bin/curl 顶替真 curl。"""
import json
import os
import pathlib
import re
import subprocess

REPO = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "skills/writing-seo-articles/scripts"
FIXTURES = pathlib.Path(__file__).parent / "fixtures"
FAKE_BIN = pathlib.Path(__file__).parent / "fake-bin"
NO_KEY_ENV = {k: v for k, v in os.environ.items() if not k.startswith("DATAFORSEO_")}


def fake_api_env(response_file, args_log):
    """有密钥、PATH 最前面是假 curl：接口返回就是 response_file，收到的参数记进 args_log。"""
    return {**NO_KEY_ENV, "DATAFORSEO_LOGIN": "x", "DATAFORSEO_PASSWORD": "y",
            "PATH": f"{FAKE_BIN}:{os.environ['PATH']}",
            "FAKE_CURL_BODY": str(response_file), "FAKE_CURL_ARGS_LOG": str(args_log)}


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


def test_fetch_serp_prints_cost_after_writing(tmp_path):
    """取数成功后打印这次调用的费用，取返回里的 cost。"""
    result = run("fetch_serp.sh", "--keyword", "sweater vest outfits for men", "--out", str(tmp_path / "00-serp.json"),
                 env=fake_api_env(FIXTURES / "00-serp-live.json", tmp_path / "args.log"))
    assert result.returncode == 0, result.stderr
    assert f"写入 {tmp_path / '00-serp.json'}｜费用 0.004 USD" in result.stdout


def test_fetch_serp_sends_load_async_ai_overview_only_when_asked(tmp_path):
    """--load-async-ai-overview 才在请求体里带 load_async_ai_overview: true；不给就不带。"""
    args_log = tmp_path / "args.log"
    env = fake_api_env(FIXTURES / "00-serp-live.json", args_log)
    result = run("fetch_serp.sh", "--keyword", "x", "--out", str(tmp_path / "a.json"), env=env)
    assert result.returncode == 0, result.stderr
    assert "load_async_ai_overview" not in args_log.read_text(encoding="utf-8")

    args_log.unlink()
    result = run("fetch_serp.sh", "--keyword", "x", "--out", str(tmp_path / "b.json"), "--load-async-ai-overview", env=env)
    assert result.returncode == 0, result.stderr
    assert re.search(r'"load_async_ai_overview"\s*:\s*true', args_log.read_text(encoding="utf-8"))


def test_fetch_serp_writes_ai_overview_markdown_with_deduplicated_references(tmp_path):
    """--ai-overview-out：AI 概览正文原样写成 Markdown，引用按 URL 去重列成表；打印一行字符数、引用数和写到哪。"""
    ai_overview_file = tmp_path / "00-ai-overview.md"
    result = run("fetch_serp.sh", "--keyword", "x", "--out", str(tmp_path / "00-serp.json"),
                 "--ai-overview-out", str(ai_overview_file),
                 env=fake_api_env(FIXTURES / "00-serp-live.json", tmp_path / "args.log"))
    assert result.returncode == 0, result.stderr
    serp = json.loads((FIXTURES / "00-serp-live.json").read_text(encoding="utf-8"))
    overview_markdown = serp["tasks"][0]["result"][0]["items"][0]["markdown"]
    assert f"AI 概览：正文 {len(overview_markdown)} 字符，引用 2 条｜写入 {ai_overview_file}" in result.stdout
    text = ai_overview_file.read_text(encoding="utf-8")
    assert text.startswith("# AI 概览：sweater vest outfits for men\n")
    assert "取数日期 2026-12-01" in text
    assert overview_markdown in text
    assert "| 1 | How to Wear a Sweater Vest \\| GQ | https://www.gq.com/story/how-to-wear-a-sweater-vest |" in text
    assert "| 2 | Sweater Vest Outfits | https://example.com/blogs/guides/sweater-vest-outfits |" in text
    assert text.count("https://www.gq.com/story/how-to-wear-a-sweater-vest") == 1


def test_fetch_serp_summarize_can_write_ai_overview_offline(tmp_path):
    """--summarize 加 --ai-overview-out：不碰网络，从已有文件写出 AI 概览正文。"""
    ai_overview_file = tmp_path / "00-ai-overview.md"
    result = run("fetch_serp.sh", "--summarize", str(FIXTURES / "00-serp-live.json"),
                 "--ai-overview-out", str(ai_overview_file), env=NO_KEY_ENV)
    assert result.returncode == 0, result.stderr
    assert "AI 概览：正文" in result.stdout
    assert "### Key Outfit Formulas" in ai_overview_file.read_text(encoding="utf-8")


def test_fetch_serp_ai_overview_line_when_absent_or_not_loaded(tmp_path):
    """没有 AI 概览写"无"，不写文件；有但异步没加载（没正文）时提示加 --load-async-ai-overview 重跑。"""
    ai_overview_file = tmp_path / "00-ai-overview.md"
    serp = json.loads((FIXTURES / "00-serp-live.json").read_text(encoding="utf-8"))
    items = serp["tasks"][0]["result"][0]["items"]

    without_overview = tmp_path / "without.json"
    without_overview.write_text(json.dumps({**serp, "tasks": [{**serp["tasks"][0], "result": [
        {**serp["tasks"][0]["result"][0], "items": items[1:]}]}]}), encoding="utf-8")
    result = run("fetch_serp.sh", "--summarize", str(without_overview), "--ai-overview-out", str(ai_overview_file), env=NO_KEY_ENV)
    assert result.returncode == 0, result.stderr
    assert "AI 概览：无" in result.stdout
    assert not ai_overview_file.exists()

    not_loaded = tmp_path / "not-loaded.json"
    async_item = {"type": "ai_overview", "rank_absolute": 1, "asynchronous_ai_overview": True}
    not_loaded.write_text(json.dumps({**serp, "tasks": [{**serp["tasks"][0], "result": [
        {**serp["tasks"][0]["result"][0], "items": [async_item, *items[1:]]}]}]}), encoding="utf-8")
    result = run("fetch_serp.sh", "--summarize", str(not_loaded), "--ai-overview-out", str(ai_overview_file), env=NO_KEY_ENV)
    assert result.returncode == 0, result.stderr
    assert "AI 概览：有，正文没取到（异步加载），要正文加 --load-async-ai-overview 重跑" in result.stdout
    assert not ai_overview_file.exists()


def test_fetch_keywords_prints_cost(tmp_path):
    """fetch_keywords.sh 成功那一行带上这次调用的费用。"""
    response_file = tmp_path / "response.json"
    response_file.write_text(json.dumps({"status_code": 20000, "cost": 0.0132, "tasks": [
        {"status_code": 20000, "cost": 0.0132, "result": [{"items": [{"keyword": "a"}, {"keyword": "b"}]}]}]}), encoding="utf-8")
    out_file = tmp_path / "00-keywords-suggestions.json"
    result = run("fetch_keywords.sh", "--keyword", "x", "--kind", "suggestions", "--out", str(out_file),
                 env=fake_api_env(response_file, tmp_path / "args.log"))
    assert result.returncode == 0, result.stderr
    assert f"｜suggestions 2 条｜费用 0.0132 USD｜写入 {out_file}" in result.stdout
