"""check_setup.sh：只检查客户卡和环境，不碰网络。查余额的 curl 由 tests/fake-bin/curl 顶替。"""
import json
import os
import pathlib
import shutil
import subprocess

REPO = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = REPO / "skills/checking-seo-setup/scripts/check_setup.sh"
SCRIPT_IN_SKILL = pathlib.Path("skills/checking-seo-setup/scripts/check_setup.sh")
FIXTURES = pathlib.Path(__file__).parent / "fixtures"
FAKE_BIN = pathlib.Path(__file__).parent / "fake-bin"
AGENT_NAMES = ("competitor-reader", "draft-reviewer", "draft-writer")
BASE_ENV = {k: v for k, v in os.environ.items()
            if not k.startswith(("DATAFORSEO_", "FIRECRAWL_", "PERPLEXITY_", "FAKE_CURL_"))}
BASE_ENV["PATH"] = f"{FAKE_BIN}:{os.environ['PATH']}"
FULL_ENV = {**BASE_ENV, "DATAFORSEO_LOGIN": "x", "DATAFORSEO_PASSWORD": "y", "FIRECRAWL_API_KEY": "z", "PERPLEXITY_API_KEY": "p",
            "FAKE_CURL_BODY": str(FIXTURES / "user-data.json")}


def run(*args, env, script=SCRIPT):
    return subprocess.run(["bash", str(script), *args], capture_output=True, text=True, env=env)


def make_repo_copy(tmp_path):
    """复制仓库的 skills/ 和 agents/。脚本按自己所在位置推仓库根，在副本里跑就不受真实仓库 .claude/ 的影响。"""
    repo_copy = tmp_path / "repo"
    shutil.copytree(REPO / "skills", repo_copy / "skills", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(REPO / "agents", repo_copy / "agents")
    return repo_copy


def make_home(tmp_path, with_agents):
    """假的家目录，with_agents 时在 ~/.claude/agents/ 放三个子代理定义。"""
    home_dir = tmp_path / "home"
    home_agents_dir = home_dir / ".claude" / "agents"
    home_agents_dir.mkdir(parents=True)
    if with_agents:
        for agent_name in AGENT_NAMES:
            (home_agents_dir / f"{agent_name}.md").write_text("---\nname: x\n---\n", encoding="utf-8")
    return home_dir


def test_help_exits_zero():
    result = run("-h", env=FULL_ENV)
    assert result.returncode == 0 and "用法" in result.stdout


def test_missing_keys_is_exit_3_stop():
    result = run("--client-dir", str(FIXTURES / "client-ok"), env=BASE_ENV)
    assert result.returncode == 3, result.stdout + result.stderr
    assert "| DATAFORSEO_LOGIN / DATAFORSEO_PASSWORD | 缺失 | 停" in result.stdout
    assert "| FIRECRAWL_API_KEY | 缺失 | 停" in result.stdout
    assert "| PERPLEXITY_API_KEY | 缺失 | 停" in result.stdout
    assert "DataForSEO 余额" not in result.stdout   # 没密钥不查余额


def test_dataforseo_balance_is_reported():
    """密钥齐了查一次余额（appendix/user_data，不收费），余额大于 0 算通过，值写进说明列。"""
    result = run("--client-dir", str(FIXTURES / "client-ok"), env=FULL_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "| DataForSEO 余额 | 通过 | 12.34 USD |" in result.stdout


def test_dataforseo_zero_balance_is_stop(tmp_path):
    user_data = json.loads((FIXTURES / "user-data.json").read_text(encoding="utf-8"))
    user_data["tasks"][0]["result"][0]["money"]["balance"] = 0
    empty_account = tmp_path / "user-data.json"
    empty_account.write_text(json.dumps(user_data), encoding="utf-8")
    result = run("--client-dir", str(FIXTURES / "client-ok"), env={**FULL_ENV, "FAKE_CURL_BODY": str(empty_account)})
    assert result.returncode == 3, result.stdout + result.stderr
    assert "| DataForSEO 余额 | 缺失 | 停，余额 0 USD，先充值" in result.stdout


def test_dataforseo_wrong_credentials_is_stop(tmp_path):
    unauthorized = tmp_path / "unauthorized.json"
    unauthorized.write_text(json.dumps({"status_code": 40100, "status_message": "You are not authorized to access this resource."}),
                            encoding="utf-8")
    result = run("--client-dir", str(FIXTURES / "client-ok"),
                 env={**FULL_ENV, "FAKE_CURL_BODY": str(unauthorized), "FAKE_CURL_HTTP_CODE": "401"})
    assert result.returncode == 3, result.stdout + result.stderr
    assert "| DataForSEO 余额 | 缺失 | 停，密钥不对：核对 DATAFORSEO_LOGIN、DATAFORSEO_PASSWORD" in result.stdout


def test_dataforseo_unreachable_is_warn_only():
    """连不上（curl 打出 000）只 WARN：断网时其余检查照常给结果。"""
    env = {**FULL_ENV, "FAKE_CURL_HTTP_CODE": "000"}
    del env["FAKE_CURL_BODY"]
    result = run("--client-dir", str(FIXTURES / "client-ok"), env=env)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "| DataForSEO 余额 | WARN | 没查到（HTTP 000）" in result.stdout


def test_all_present_is_exit_0_with_author_warn():
    result = run("--client-dir", str(FIXTURES / "client-ok"), env=FULL_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "| 作者卡：署名 | 通过 |" in result.stdout
    assert "| 作者卡：作者页 URL | WARN |" in result.stdout
    assert "| 子代理 draft-writer |" in result.stdout


def test_agents_linked_in_project_claude_dir_pass(tmp_path):
    """项目级安装：仓库 .claude/agents/ 里有指回 agents/ 的链接，算已装成子代理类型。"""
    repo_copy = make_repo_copy(tmp_path)
    project_agents_dir = repo_copy / ".claude" / "agents"
    project_agents_dir.mkdir(parents=True)
    for agent_name in AGENT_NAMES:
        (project_agents_dir / f"{agent_name}.md").symlink_to(f"../../agents/{agent_name}.md")
    env = {**FULL_ENV, "HOME": str(make_home(tmp_path, with_agents=False))}
    result = run("--client-dir", str(FIXTURES / "client-ok"), env=env, script=repo_copy / SCRIPT_IN_SKILL)
    assert result.returncode == 0, result.stdout + result.stderr
    for agent_name in AGENT_NAMES:
        assert f"| 子代理 {agent_name} | 通过 |" in result.stdout, agent_name


def test_agents_only_in_home_dir_do_not_count(tmp_path):
    """只认项目级安装：家目录 ~/.claude/agents/ 里有也不算，仓库 .claude/agents/ 没有就 WARN。"""
    repo_copy = make_repo_copy(tmp_path)
    env = {**FULL_ENV, "HOME": str(make_home(tmp_path, with_agents=True))}
    result = run("--client-dir", str(FIXTURES / "client-ok"), env=env, script=repo_copy / SCRIPT_IN_SKILL)
    assert result.returncode == 0, result.stdout + result.stderr
    for agent_name in AGENT_NAMES:
        assert f"| 子代理 {agent_name} | WARN |" in result.stdout, agent_name


def test_run_through_symlinked_skill_dir_finds_real_repo(tmp_path):
    """经软链接的 skill 目录运行（如 .claude/skills/checking-seo-setup），仓库根按链接背后的真实路径算，子代理和取数脚本不误报缺失。"""
    repo_copy = make_repo_copy(tmp_path)
    linked_skills_dir = tmp_path / "elsewhere" / ".claude" / "skills"
    linked_skills_dir.mkdir(parents=True)
    (linked_skills_dir / "checking-seo-setup").symlink_to(repo_copy / "skills" / "checking-seo-setup")
    env = {**FULL_ENV, "HOME": str(make_home(tmp_path, with_agents=False))}
    result = run("--client-dir", str(FIXTURES / "client-ok"),
                 env=env, script=linked_skills_dir / "checking-seo-setup" / "scripts" / "check_setup.sh")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "| 子代理 draft-writer | 缺失 |" not in result.stdout
    assert "| fetch_serp.sh -h | 通过 |" in result.stdout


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
