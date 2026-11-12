"""render_html.py：把冻结稿 Markdown 渲染成一份可预览、可发布的 HTML。不联网。"""
import pathlib
import shutil
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = REPO / "skills/writing-seo-articles/scripts/render_html.py"
FIXTURE_DIR = pathlib.Path(__file__).parent / "fixtures/render"


def render(markdown_path, html_path):
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--md", str(markdown_path), "--out", str(html_path)],
        capture_output=True, text=True,
    )


def copy_fixture(tmp_path):
    article_dir = tmp_path / "article"
    shutil.copytree(FIXTURE_DIR, article_dir)
    return article_dir


def test_help_exits_zero():
    result = subprocess.run([sys.executable, str(SCRIPT), "-h"], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert "用法" in result.stdout


def test_head_comes_from_frontmatter_and_language_is_english(tmp_path):
    article_dir = copy_fixture(tmp_path)
    html_path = article_dir / "07-冻结稿.html"
    result = render(article_dir / "07-冻结稿.md", html_path)
    assert result.returncode == 0, result.stdout + result.stderr
    html_text = html_path.read_text()
    assert '<html lang="en">' in html_text
    assert "<title>Sweater Vest Outfits for Men: What to Wear Under and With One</title>" in html_text
    assert '<meta name="description" content="A collar-first way to build sweater vest outfits for the office and the weekend.">' in html_text
    assert html_text.count("<h1>") == 1


def test_all_html_comments_are_stripped_and_counted(tmp_path):
    """冻结稿里留着的待补注释不能带到线上：HTML 里一条注释都没有，脚本报删了几条。"""
    article_dir = copy_fixture(tmp_path)
    html_path = article_dir / "07-冻结稿.html"
    result = render(article_dir / "07-冻结稿.md", html_path)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "<!--" not in html_path.read_text()
    assert "待补" not in html_path.read_text()
    assert "删掉注释 1 条" in result.stdout


def test_table_and_link_render(tmp_path):
    article_dir = copy_fixture(tmp_path)
    html_path = article_dir / "07-冻结稿.html"
    render(article_dir / "07-冻结稿.md", html_path)
    html_text = html_path.read_text()
    assert "<table>" in html_text and "<td>Navy</td>" in html_text
    assert '<a href="https://example.com/vests">suit vests</a>' in html_text


def test_raw_html_in_body_is_escaped_not_executed(tmp_path):
    article_dir = copy_fixture(tmp_path)
    html_path = article_dir / "07-冻结稿.html"
    render(article_dir / "07-冻结稿.md", html_path)
    assert "<script>" not in html_path.read_text()


def test_missing_image_file_is_exit_5_and_named(tmp_path):
    article_dir = copy_fixture(tmp_path)
    (article_dir / "images/01-flow.svg").unlink()
    result = render(article_dir / "07-冻结稿.md", article_dir / "07-冻结稿.html")
    assert result.returncode == 5, result.stdout + result.stderr
    assert "images/01-flow.svg" in result.stderr


def test_markdown_without_frontmatter_is_exit_3(tmp_path):
    markdown_path = tmp_path / "plain.md"
    markdown_path.write_text("# Title\n\nBody.\n")
    result = render(markdown_path, tmp_path / "plain.html")
    assert result.returncode == 3, result.stdout + result.stderr
