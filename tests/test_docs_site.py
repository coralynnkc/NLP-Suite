"""The documentation site (docs-site/) is written from the TIPS and the wiki by docs-site/sync.py: each page needs a
section, or the site's build fails."""

import importlib.util
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _sync():
    spec = importlib.util.spec_from_file_location("docs_site_sync", os.path.join(ROOT, "docs-site", "sync.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


def test_every_tips_file_has_a_section():
    sync = _sync()
    names = [f[:-3].removeprefix("TIPS_NLP_") for f in os.listdir(sync.TIPS) if f.endswith(".md")]
    unplaced = [n for n in names if not any(re.search(rule, n) for _, _, rule in sync.SECTIONS)]
    assert not unplaced, "add a rule to SECTIONS in docs-site/sync.py for: " + ", ".join(unplaced)


def test_every_wiki_page_has_a_section():
    sync = _sync()
    pages = {f[:-3] for f in os.listdir(sync.WIKI) if f.endswith(".md") and not f.startswith("_")}
    placed = {name for names in sync.WIKI_SECTIONS.values() for name in names}
    assert pages == placed


def test_headings_go_one_level_down_outside_code():
    sync = _sync()
    md = "# Section\n\ntext\n\n```bash\n# a comment\n```\n\n## Sub"
    assert sync.headings_down(md) == "## Section\n\ntext\n\n```bash\n# a comment\n```\n\n### Sub"
    assert sync.headings_down("## Already second\n") == "## Already second\n"


def test_a_link_to_another_tips_pdf_becomes_a_link_to_its_page(tmp_path, monkeypatch):
    sync = _sync()
    monkeypatch.setattr(sync, "OUT", str(tmp_path / "docs"))
    sync.main()
    text = (tmp_path / "docs" / "ideas" / "things-to-do-with-words-frame-analysis.md").read_text(encoding="utf-8")
    assert "TIPS_NLP_Sentiment analysis.pdf" not in text
    assert "](../sentiment/sentiment-analysis.md)" in text
