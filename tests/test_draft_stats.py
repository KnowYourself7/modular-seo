"""draft_stats.py：竞对正文词数中位数和目标篇幅；草稿的篇幅和问句密度检查。"""
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = REPO / "skills/writing-seo-articles/scripts/draft_stats.py"


def run_draft_stats(*args):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], capture_output=True, text=True)


def write_markdown(directory, name, body, frontmatter="title: x"):
    path = directory / name
    path.write_text(f"---\n{frontmatter}\n---\n\n{body}\n", encoding="utf-8")
    return path


def words(count):
    return " ".join(["word"] * count)


def test_body_word_count_ignores_frontmatter_images_link_urls_and_comments(tmp_path):
    body = (
        "![a long alt text here](https://cdn.example.com/a/b.png)\n\n"
        "Read [our linen shirts](https://example.com/collections/linen) today.\n\n"
        "<!-- 待补：作者页 URL -->\n\n"
        "| Col one | Col two |\n|---|---|\n| cell | cell |\n"
    )
    competitor = write_markdown(tmp_path, "01-a.md", body, frontmatter="title: many words in frontmatter")
    result = run_draft_stats("--target", str(competitor))
    assert result.returncode == 0, result.stderr
    # Read our linen shirts today (5) + Col one Col two (4) + cell cell (2)
    assert "| 01-a.md | 11 |" in result.stdout


def test_target_is_median_times_ratio_rounded_up_to_fifty(tmp_path):
    files = [write_markdown(tmp_path, f"0{i}-x.md", words(n)) for i, n in enumerate((1000, 2000, 3000), 1)]
    result = run_draft_stats("--target", *map(str, files))
    assert result.returncode == 0, result.stderr
    assert "中位数：2000" in result.stdout
    assert "目标篇幅：2200" in result.stdout


def test_check_passes_short_draft_with_few_questions(tmp_path):
    paragraphs = ["Is this the question? Yes, it is."] + [f"Plain statement number {i}." for i in range(9)]
    draft = write_markdown(tmp_path, "06-草稿.md", "## A heading\n\n" + "\n\n".join(paragraphs))
    result = run_draft_stats("--check", str(draft), "--budget", "500")
    assert result.returncode == 0, result.stdout
    assert "通过" in result.stdout


def test_check_fails_when_too_many_paragraphs_have_questions(tmp_path):
    paragraphs = ["Why? Because.", "What next? This.", "How so? Like this.", "Plain one.", "Plain two."]
    draft = write_markdown(tmp_path, "06-草稿.md", "\n\n".join(paragraphs))
    result = run_draft_stats("--check", str(draft), "--budget", "500")
    assert result.returncode == 1
    assert "含问句的段落：3 / 5" in result.stdout
    assert "不过" in result.stdout


def test_check_fails_when_draft_exceeds_budget_tolerance(tmp_path):
    draft = write_markdown(tmp_path, "06-草稿.md", words(600))
    result = run_draft_stats("--check", str(draft), "--budget", "500")
    assert result.returncode == 1
    assert "正文词数：600" in result.stdout


def test_check_lists_question_headings(tmp_path):
    draft = write_markdown(tmp_path, "06-草稿.md", "## Fit Matters\n\n### What Color Should Men Wear?\n\nNavy works.")
    result = run_draft_stats("--check", str(draft), "--budget", "500")
    assert "问句标题：1" in result.stdout
    assert "What Color Should Men Wear?" in result.stdout


def test_missing_file_exits_two(tmp_path):
    result = run_draft_stats("--check", str(tmp_path / "nope.md"), "--budget", "500")
    assert result.returncode == 2


def test_help_flag_works():
    result = run_draft_stats("-h")
    assert result.returncode == 0, result.stderr
    assert "目标篇幅" in result.stdout


def test_check_allows_a_few_external_links_and_ignores_resources(tmp_path):
    """正文可以放少量外链（D060）：站内链接和 Resources 节里的链接不计数。"""
    body = (
        "## Step one\n\nRead [our shirts](https://client.com/collections/shirts) first, "
        "then [a survey](https://www.prnewswire.com/x).\n\n"
        "## Resources\n\n- [GQ](https://www.gq.com/story/x)\n"
    )
    draft = write_markdown(tmp_path, "d.md", body)
    result = run_draft_stats("--check", str(draft), "--budget", "500", "--client-domain", "client.com")
    assert result.returncode == 0, result.stdout
    assert "正文外部链接：1（上限 5" in result.stdout


def test_check_fails_when_external_links_exceed_max(tmp_path):
    links = " ".join(f"[s{i}](https://example{i}.org/a)" for i in range(6))
    draft = write_markdown(tmp_path, "d.md", f"Facts: {links}.")
    result = run_draft_stats("--check", str(draft), "--budget", "500", "--client-domain", "client.com")
    assert result.returncode == 1
    assert "正文外部链接：6（上限 5" in result.stdout
    relaxed = run_draft_stats("--check", str(draft), "--budget", "500", "--client-domain", "client.com", "--max-external-links", "6")
    assert relaxed.returncode == 0, relaxed.stdout


def test_check_fails_on_link_to_no_link_domain(tmp_path):
    """竞对和媒体点名不加链接：--no-link-domains 里的域名（含子域名）出现在正文链接里就不过。"""
    draft = write_markdown(tmp_path, "d.md", "As [GQ says](https://www.gq.com/story/x), wear a shirt.\n\n## Resources\n\n- [GQ](https://www.gq.com/story/x)\n")
    result = run_draft_stats("--check", str(draft), "--budget", "500", "--client-domain", "client.com", "--no-link-domains", "gq.com,hockerty.com")
    assert result.returncode == 1
    assert "不该链的域名：gq.com × 1" in result.stdout
    clean = run_draft_stats("--check", str(draft), "--budget", "500", "--client-domain", "client.com", "--no-link-domains", "hockerty.com")
    assert clean.returncode == 0, clean.stdout
    assert "不该链的域名：无" in clean.stdout


def test_check_skips_external_link_check_without_client_domain(tmp_path):
    draft = write_markdown(tmp_path, "d.md", "Read [GQ](https://www.gq.com/story/x).")
    result = run_draft_stats("--check", str(draft), "--budget", "500")
    assert result.returncode == 0, result.stdout
    assert "没给 --client-domain" in result.stdout


def test_check_fails_when_same_line_label_repeats_three_times(tmp_path):
    """重复单元不用同一组小标签（D054）。列表项里的 "- Shoes: ..." 不算。"""
    unit = "Why it works: it fits.\n\n- Shoes: loafers\n\n"
    draft = write_markdown(tmp_path, "d.md", unit * 3)
    result = run_draft_stats("--check", str(draft), "--budget", "500")
    assert result.returncode == 1
    assert "重复小标签：Why it works × 3" in result.stdout
    assert "Shoes" not in result.stdout.split("重复小标签")[1].splitlines()[0]


def test_check_lists_research_words_without_failing(tmp_path):
    draft = write_markdown(tmp_path, "d.md", "A meta-analysis of 2,000 participants found little.")
    result = run_draft_stats("--check", str(draft), "--budget", "500")
    assert result.returncode == 0, result.stdout
    assert "研究方法词：2" in result.stdout


def sentence(word_count):
    return words(word_count).capitalize() + "."


def test_check_lists_sentence_rhythm_without_hint_when_lengths_vary(tmp_path):
    paragraph = " ".join([sentence(5), sentence(30), sentence(12), sentence(8), sentence(26)])
    draft = write_markdown(tmp_path, "06-草稿.md", "\n\n".join([paragraph] * 8))
    result = run_draft_stats("--check", str(draft), "--budget", "2000")
    assert result.returncode == 0, result.stdout
    assert "句子长短：40 句，平均 16.2 词，标准差 10.0，25 词以上的长句 40%，最长 30 词" in result.stdout
    assert "提示" not in result.stdout


def test_check_hints_when_sentences_are_all_similar_length_but_still_passes(tmp_path):
    paragraph = " ".join([sentence(12), sentence(13), sentence(12), sentence(14)])
    draft = write_markdown(tmp_path, "06-草稿.md", "\n\n".join([paragraph] * 10))
    result = run_draft_stats("--check", str(draft), "--budget", "2000")
    assert result.returncode == 0, result.stdout
    assert "25 词以上的长句 0%" in result.stdout
    assert "提示：句子长度太齐" in result.stdout
    assert "结论：通过" in result.stdout


def test_sentence_rhythm_skips_hint_for_short_drafts_and_ignores_lists_and_resources(tmp_path):
    body = (
        "Short one here. Another short one here.\n\n"
        "- A list item that is a sentence. And one more.\n\n"
        "## Resources\n\n"
        "A source line that is a sentence. It has a second sentence too."
    )
    draft = write_markdown(tmp_path, "06-草稿.md", body)
    result = run_draft_stats("--check", str(draft), "--budget", "2000")
    assert result.returncode == 0, result.stdout
    assert "句子长短：2 句" in result.stdout
    assert "提示" not in result.stdout


def test_check_prev_reports_no_loss_when_internal_urls_and_numbers_preserved(tmp_path):
    prev = write_markdown(
        tmp_path,
        "06-草稿-R1.md",
        "A 55% linen blend at 180 GSM handles 30°C and shrinks 2–3%.\n\n"
        "See [linen shirts](https://client.com/collections/linen) and [guide](/blogs/linen).\n\n"
        "![weave](/images/a.png)\n",
    )
    curr = write_markdown(
        tmp_path,
        "06-草稿.md",
        "A 55% linen blend at 180gsm handles 30°C and shrinks 2-3%.\n\n"
        "See [our linen](https://client.com/collections/linen) and [guide](/blogs/linen).\n\n"
        "![weave](/images/b.png)\n",
    )
    result = run_draft_stats("--check", str(curr), "--budget", "500", "--client-domain", "client.com", "--prev", str(prev))
    assert result.returncode == 0, result.stdout
    assert "改稿核对（对照 06-草稿-R1.md，只列不判）：站内 URL 与带单位数字无缺失" in result.stdout


def test_check_prev_flags_dropped_internal_url_and_numbers_without_failing(tmp_path):
    prev = write_markdown(
        tmp_path,
        "06-草稿-R1.md",
        "A 55% linen blend at 180 GSM costs $45 with UPF 50+ protection.\n\n"
        "See [linen shirts](https://client.com/collections/linen).\n\n"
        "## Resources\n\n- [Old](https://client.com/ignored) 99%\n",
    )
    curr = write_markdown(
        tmp_path,
        "06-草稿.md",
        "A lightweight linen blend costs $45 with UPF 50+ protection.\n",
    )
    result = run_draft_stats("--check", str(curr), "--budget", "500", "--client-domain", "client.com", "--prev", str(prev))
    assert result.returncode == 0, result.stdout
    assert "缺失站内 URL（1）：https://client.com/collections/linen" in result.stdout
    assert "55%" in result.stdout and "180 GSM" in result.stdout
    assert "ignored" not in result.stdout and "99%" not in result.stdout
    assert "结论：通过" in result.stdout


def test_check_prev_missing_file_exits_two(tmp_path):
    curr = write_markdown(tmp_path, "06-草稿.md", "Plain text.")
    result = run_draft_stats("--check", str(curr), "--budget", "500", "--prev", str(tmp_path / "missing.md"))
    assert result.returncode == 2
