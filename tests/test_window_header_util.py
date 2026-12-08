"""The window header: the release label says what its numbers are, the title is the tool's name (UI overhaul #4, #6)."""

import window_header_util as r


def test_parse_release_version():
    assert r.parse_release_version("1.6.22") == (1, 6, 22)
    assert r.parse_release_version("v1.7\n") == (1, 7, 0)
    assert r.parse_release_version("Not Found") == (0, 0, 0)


def test_one_short_line():
    """ "Version 1.6.49 (checking…)" was much wider than the logo above it; two lines sat too close to the first
    row (Cora, 4 Dec): one line, without the word "Version"."""
    for GitHub in (None, "0.0.0", "1.6.54", "1.6.49"):
        text = r.label("1.6.49", GitHub)
        assert "\n" not in text and "Version" not in text and len(text) <= 26


def test_while_checking():
    assert r.label("1.6.54\n") == "1.6.54 (checking…)"


def test_offline():
    assert r.label("1.6.54", "0.0.0") == "1.6.54 (offline)"


def test_newer_on_GitHub():
    assert r.label("1.6.49", "1.6.54") == "1.6.49 (1.6.54 available)"


def test_up_to_date_or_ahead():
    assert r.label("1.6.54", "1.6.54") == "1.6.54 (up to date)"
    # a development checkout ahead of the last release
    assert r.label("1.6.55", "1.6.54") == "1.6.55 (up to date)"


def test_unparseable_shows_only_the_version():
    assert r.label("1.6.54", "Not Found") == "1.6.54"


def test_darker_when_an_update_is_waiting_and_never_red():
    # red is Run's alone (1.6.58, Cora 7 Dec): an update makes the version line dark, not red
    assert r.colour("1.6.49", "1.6.54") == "#1f1f1f"
    for local, github in (("1.6.54", "1.6.54"), ("1.6.54", None), ("1.6.54", "0.0.0")):
        assert r.colour(local, github) == "#5f5f66"


def test_window_title_drops_the_GUI_prefix():
    assert r.window_title("Graphical User Interface (GUI) for Wordclouds") == "Wordclouds"
    assert r.window_title("Graphical User Interface (GUI) for the Corpus checker (PC-ACE data)") == (
        "Corpus checker (PC-ACE data)"
    )
    assert r.window_title("Graphical User Interface (GUI) for a suite of tools") == "Suite of tools"
    # GUI_label = ("..." "...") concatenations can carry doubled spaces or a newline
    assert r.window_title("Graphical User Interface (GUI) for  NER\n(Named Entity Recognition)") == (
        "NER (Named Entity Recognition)"
    )


def test_window_title_keeps_other_labels():
    assert r.window_title("License agreement for suite of NLP tools") == "License agreement for suite of NLP tools"
    assert r.window_title("") == ""


def test_window_title_has_no_em_dash():
    assert r.window_title(
        "Graphical User Interface (GUI) for Non-geocodable (Symbolic) Space — from Text to Narrative-Space Map"
    ) == ("Non-geocodable (Symbolic) Space: from Text to Narrative-Space Map")


def test_with_corpus():
    assert r.with_corpus("Wordclouds", "newspaperArticles") == "Wordclouds (newspaperArticles)"
    assert r.with_corpus("Wordclouds", "") == "Wordclouds"
