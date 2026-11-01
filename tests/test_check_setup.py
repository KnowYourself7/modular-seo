"""check_setup.sh：只检查客户卡和环境，不碰网络。"""
import os
import pathlib
import subprocess

REPO = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = REPO / "skills/checking-seo-setup/scripts/check_setup.sh"
FIXTURES = pathlib.Path(__file__).parent / "fixtures"
BASE_ENV = {k: v for k, v in os.environ.items() if not k.startswith(("DATAFORSEO_", "FIRECRAWL_"))}
FULL_ENV = {**BASE_ENV, "DATAFORSEO_LOGIN": "x", "DATAFORSEO_PASSWORD": "y", "FIRECRAWL_API_KEY": "z"}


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


def test_all_present_is_exit_0_with_author_warn():
    result = run("--client-dir", str(FIXTURES / "client-ok"), env=FULL_ENV)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "| 作者卡：署名 | 通过 |" in result.stdout
    assert "| 作者卡：作者页 URL | WARN |" in result.stdout


def test_missing_card_is_exit_3():
    result = run("--client-dir", str(FIXTURES / "client-missing"), env=FULL_ENV)
    assert result.returncode == 3, result.stdout + result.stderr
    assert "| 语气卡.md | 缺失 |" in result.stdout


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
    assert "客户事实卡：客户域名" not in result.stdout


def test_missing_client_config_is_exit_3_pointing_to_onboarding():
    result = run("--client-dir", str(FIXTURES / "client-no-config"), env=FULL_ENV)
    assert result.returncode == 3, result.stdout + result.stderr
    assert "| 客户配置.md | 缺失 |" in result.stdout
    assert "onboarding-seo-client" in result.stdout
