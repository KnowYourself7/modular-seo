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
