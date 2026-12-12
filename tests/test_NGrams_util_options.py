"""N-grams options that did nothing (1.6.57): Normalize N-grams, and the hapax of unigrams."""

import pytest

try:
    import NGrams_util
except (ImportError, SystemExit):  # pragma: no cover - defensive
    pytest.skip("NGrams_util dependencies not available", allow_module_level=True)


def test_normalize_adds_each_ngrams_share_of_its_document():
    # [n-gram, frequency in document, frequency in corpus, document ID, document]
    rows = [["the war", 3, 4, 1, "a.txt"], ["a war", 1, 1, 1, "a.txt"], ["the war", 1, 4, 2, "b.txt"]]
    assert NGrams_util.with_relative_frequency(rows) == [
        ["the war", 3, 4, 1, "a.txt", 0.75],
        ["a war", 1, 1, 1, "a.txt", 0.25],
        ["the war", 1, 4, 2, "b.txt", 1.0],
    ]


def test_hapax_of_words_or_of_every_unigram():
    # hapax_words True keeps only words (with a letter); the unigrams option keeps numbers and symbols too
    assert NGrams_util.hapax_words_only(["Case sensitive (default)"]) is True
    assert NGrams_util.hapax_words_only(["Hapax legomena (once-occurring words)"]) is True
    assert NGrams_util.hapax_words_only(["Hapax legomena (once-occurring unigrams)"]) is False
    # 1.6.59: one entry, named for what it does
    assert NGrams_util.hapax_words_only(["Hapax: keep numbers and symbols"]) is False


def test_tokens_keep_numbers_and_accented_letters(tmp_path):
    # the regex tokenizer kept only A-Z: "1861" was dropped and "café" became "caf"
    f = tmp_path / "a.txt"
    f.write_text("The café opened in 1861; it's open.", encoding="utf-8")
    tokens = NGrams_util.readandsplit(str(f), False, False, False, False, 1, False, True, 0)
    assert tokens == ["The", "café", "opened", "in", "1861", "it's", "open"]
