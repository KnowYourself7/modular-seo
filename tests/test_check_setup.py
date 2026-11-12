"""check_setup.sh：只检查客户卡和环境，不碰网络。"""
import os
import pathlib
import subprocess

REPO = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = REPO / "skills/checking-seo-setup/scripts/check_setup.sh"
FIXTURES = pathlib.Path(__file__).parent / "fixtures"
BASE_ENV = {k: v for k, v in os.environ.items() if not k.startswith(("DATAFORSEO_", "FIRECRAWL_", "PERPLEXITY_"))}
FULL_ENV = {**BASE_ENV, "DATAFORSEO_LOGIN": "x", "DATAFORSEO_PASSWORD": "y", "FIRECRAWL_API_KEY": "z", "PERPLEXITY_API_KEY": "p"}


def run(*args, env):
    return subprocess.run(["bash", str(SCRIPT), *args], capture_output=True, text=True, env=env)


def test_help_exits_zero():
    result = run("-h", env=FULL_ENV)
    assert result.returncode == 0 and "用法" in result.stdout


def test_missing_keys_is_exit_3_stop():
    result = run("--client-dir", str(FIXTURES / "client-ok"), env=BASE_ENV)
    assert result.returncode == 3, result.stdout + result.stderr
    assert "| DATAFORSEO_LOGIN / DATAFORSEO_PASSWORD | 缺失 | 停" in result.stdout
    assert "| FIRECRAWL_API_KEY | 缺失 | 停" in result.stdout
    assert "| PERPLEXITY_API_KEY | 缺失 | 停" in result.stdout


def test_all_present_is_exit_0_with_author_warn():
    result = run("--client-dir", str(FIXTURES / "client-ok"), env=FULL_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "| 作者卡：署名 | 通过 |" in result.stdout
    assert "| 作者卡：作者页 URL | WARN |" in result.stdout
    assert "| 子代理 draft-writer |" in result.stdout


def test_missing_card_is_exit_3():
    result = run("--client-dir", str(FIXTURES / "client-missing"), env=FULL_ENV)
    assert result.returncode == 3, result.stdout + result.stderr
    assert "| 买家卡.md | 缺失 |" in result.stdout
    assert "语气卡" not in result.stdout   # 语气卡已取消（D052）


def test_out_writes_file_with_date(tmp_path):
    out = tmp_path / "检查单.md"
    result = run("--client-dir", str(FIXTURES / "client-ok"), "--out", str(out), env=FULL_ENV)
    assert result.returncode == 0
    first_line = out.read_text(encoding="utf-8").splitlines()[0]
    assert "20" in first_line and "检查单" in first_line


def test_client_config_fields_pass():
    result = run("--client-dir", str(FIXTURES / "client-ok"), env=FULL_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "| 客户配置：客户域名 | 通过 | example.com" in result.stdout
    assert "| 客户配置：location_code | 通过 | 2840" in result.stdout
    assert "客户信息卡：客户域名" not in result.stdout


def test_missing_client_config_is_exit_3_pointing_to_onboarding():
    result = run("--client-dir", str(FIXTURES / "client-no-config"), env=FULL_ENV)
    assert result.returncode == 3, result.stdout + result.stderr
    assert "| 客户配置.md | 缺失 |" in result.stdout
    assert "onboarding-seo-client" in result.stdout


def test_client_config_requires_industry_library_field(tmp_path):
    """客户配置多一个必填字段"行业库"：知识卡是行业级的，路径从这里读。缺了和缺 location_code 一样，停。"""
    import shutil
    client = tmp_path / "client"
    shutil.copytree(FIXTURES / "client-ok", client)
    config = client / "客户配置.md"
    config.write_text(config.read_text(encoding="utf-8").replace("- 行业库：", "- 行业库旧："), encoding="utf-8")
    result = run("--client-dir", str(client), env=FULL_ENV)
    assert result.returncode == 3, result.stdout + result.stderr
    assert "| 客户配置：行业库 | 缺失 | 停" in result.stdout


def test_industry_library_relative_path_resolves_against_client_dir():
    """行业库可以写相对路径，相对客户库解析；index.md 在就通过。"""
    result = run("--client-dir", str(FIXTURES / "client-ok"), env=FULL_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "| 客户配置：行业库 | 通过 |" in result.stdout
    assert "| 行业库 知识卡/index.md | 通过 |" in result.stdout


def test_industry_library_without_index_is_stop_pointing_to_onboarding(tmp_path):
    """行业库由 onboarding 建好，写文章的 skill 不再补建。index.md 不在就停，让用户重跑 onboarding。"""
    import shutil
    client = tmp_path / "client"
    shutil.copytree(FIXTURES / "client-ok", client)
    empty_industry = tmp_path / "empty-industry"
    empty_industry.mkdir()
    config = client / "客户配置.md"
    config.write_text(config.read_text(encoding="utf-8").replace("- 行业库：../industry-ok", f"- 行业库：{empty_industry}"), encoding="utf-8")
    result = run("--client-dir", str(client), env=FULL_ENV)
    assert result.returncode == 3, result.stdout + result.stderr
    assert "| 行业库 知识卡/index.md | 缺失 | 停，重跑 onboarding-seo-client" in result.stdout


def test_client_cards_are_four_fact_cards_plus_author():
    """客户库：五张客户卡加客户知识卡目录。每样都要在。语气卡已取消（D052）。"""
    result = run("--client-dir", str(FIXTURES / "client-ok"), env=FULL_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    for card in ("客户信息卡.md", "产品卡.md", "买家卡.md", "已有内容卡.md", "作者卡.md"):
        assert f"| {card} | 通过 |" in result.stdout, card
    assert "语气卡" not in result.stdout
    assert "| 客户信息卡：用词红线 | 通过 |" in result.stdout
    assert "| 客户库 知识卡/index.md | 通过 |" in result.stdout   # 客户一手资料做成知识卡，目录由 onboarding 建
    assert "| 产品卡：集合页 URL | 通过 |" in result.stdout
    assert "客户事实卡" not in result.stdout
    assert "一手资料卡" not in result.stdout


def test_missing_atomic_card_is_stop_and_product_card_without_url_degrades(tmp_path):
    import shutil
    client = tmp_path / "client"
    shutil.copytree(FIXTURES / "client-ok", client)
    (client / "买家卡.md").unlink()
    result = run("--client-dir", str(client), env=FULL_ENV)
    assert result.returncode == 3, result.stdout + result.stderr
    assert "| 买家卡.md | 缺失 | 停，重跑 onboarding-seo-client" in result.stdout

    client2 = tmp_path / "client2"
    shutil.copytree(FIXTURES / "client-ok", client2)
    shutil.copytree(FIXTURES / "industry-ok", tmp_path / "industry-ok")   # 客户配置里行业库是 ../industry-ok
    product = client2 / "产品卡.md"
    product.write_text(product.read_text(encoding="utf-8").replace("https://example.com/collections/mens-sets", "待补"), encoding="utf-8")
    result = run("--client-dir", str(client2), env=FULL_ENV)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "| 产品卡：集合页 URL | 缺失 |" in result.stdout


def test_missing_client_knowledge_index_is_stop(tmp_path):
    import shutil
    client = tmp_path / "client"
    shutil.copytree(FIXTURES / "client-ok", client)
    shutil.copytree(FIXTURES / "industry-ok", tmp_path / "industry-ok")
    (client / "知识卡" / "index.md").unlink()
    result = run("--client-dir", str(client), env=FULL_ENV)
    assert result.returncode == 3, result.stdout + result.stderr
    assert "| 客户库 知识卡/index.md | 缺失 | 停，重跑 onboarding-seo-client" in result.stdout


def test_html_renderer_row_is_reported_and_never_blocks():
    """冻结时要把冻结稿渲染成 HTML，需要 uv 或已装 markdown-it-py。缺了只 WARN，不拦写作。"""
    result = run("--client-dir", str(FIXTURES / "client-ok"), env=FULL_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "| HTML 渲染（uv 或 markdown-it-py） |" in result.stdout


def test_client_info_card_without_word_rules_degrades(tmp_path):
    """用词红线（人称、标题式样、禁用表达）在客户信息卡里；没有这一节只降级，不停。"""
    import shutil
    client = tmp_path / "client"
    shutil.copytree(FIXTURES / "client-ok", client)
    shutil.copytree(FIXTURES / "industry-ok", tmp_path / "industry-ok")
    info_card = client / "客户信息卡.md"
    info_card.write_text(info_card.read_text(encoding="utf-8").split("## 用词红线")[0], encoding="utf-8")
    result = run("--client-dir", str(client), env=FULL_ENV)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "| 客户信息卡：用词红线 | 缺失 |" in result.stdout
