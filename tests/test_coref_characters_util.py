"""Characters from coreference in one Run (1.6.59): coreference, parse the resolved text, then the character network
and quote attribution. The parse is replaced by a stand-in that writes a CoNLL table, as the parser would."""

import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import coref_characters_util as cc  # noqa: E402

HEADER = ["ID", "Form", "Lemma", "POS", "NER", "Multi-Word Expression", "Head", "DepRel", "Sentence ID",
          "Document ID", "Document"]  # fmt: skip


def _conll_rows():
    # s1: "Hi," Harry said.  s2: Harry met Ron.  (what the parser gives for the resolved "He met Ron.")
    s1 = [("“", "O", "", 4, "punct"), ("Hi", "O", "", 4, "intj"), ("”", "O", "", 4, "punct"),
          ("said", "O", "", 0, "root"), ("Harry", "S-PERSON", "Harry", 4, "nsubj"), (".", "O", "", 4, "punct")]  # fmt: skip
    s2 = [("Harry", "S-PERSON", "Harry", 2, "nsubj"), ("met", "O", "", 0, "root"), ("Ron", "S-PERSON", "Ron", 2, "obj"),
          (".", "O", "", 2, "punct")]  # fmt: skip
    rows = []
    for sid, words in ((1, s1), (2, s2)):
        for i, (form, ner, mwe, head, deprel) in enumerate(words, 1):
            rows.append(
                [
                    str(i),
                    form,
                    "say" if form == "said" else form.lower(),
                    "",
                    ner,
                    mwe,
                    str(head),
                    deprel,
                    str(sid),
                    "1",
                    "a.txt",
                ]
            )
    return rows


def test_parse_step_follows_the_setup():
    assert cc.parse_step("Stanza", ["Dependency parser"]) == ("Stanza", "depparse")
    assert cc.parse_step("spaCy", ["Dependency parser"]) == ("spaCy", "depparse")
    assert cc.parse_step("spaCy (transformer)", []) == ("spaCy", "depparse")
    assert cc.parse_step("Stanford CoreNLP", ["Neural Network"]) == ("CoreNLP", "parser (nn)")
    assert cc.parse_step("Stanford CoreNLP", ["Probabilistic Context Free Grammar (PCFG)"]) == (
        "CoreNLP",
        "parser (pcfg)",
    )
    # a CoreNLP setup with no parser named still parses
    assert cc.parse_step("Stanford CoreNLP", [""]) == ("CoreNLP", "parser (pcfg)")


def test_resolved_input_one_file_or_the_folder(tmp_path):
    a = tmp_path / "a.txt"
    b = tmp_path / "b.txt"
    table = tmp_path / "NLP_coref_table.csv"
    assert cc.resolved_input([str(a), str(table)]) == (str(a), "")
    assert cc.resolved_input([str(a), str(b), str(table)]) == ("", str(tmp_path))
    assert cc.resolved_input([str(table)]) == ("", "")


def test_conll_table_picked_from_the_parser_output():
    files = [
        "/o/parser/NLP_DepRel_CoNLL_SpaCy_Bar_chart.xlsx",
        "/o/parser/NLP_byDoc_freq_CoNLL_SpaCy_no_hyperlinks.csv",
        "/o/parser/NLP_CoNLL_SpaCy.csv",
    ]
    assert cc.conll_table(files) == "/o/parser/NLP_CoNLL_SpaCy.csv"
    assert cc.conll_table("/o/NLP_CoreNLP_parser_CoNLL.csv") == "/o/NLP_CoreNLP_parser_CoNLL.csv"
    assert cc.conll_table(["/o/NLP_POS_chart.xlsx"]) == ""
    assert cc.conll_table(None) == ""


def test_run_parses_the_resolved_text_and_finds_the_characters(tmp_path):
    corefed = tmp_path / "corefed"
    corefed.mkdir()
    (corefed / "a.txt").write_text('"Hi," Harry said. Harry met Ron.', encoding="utf-8")
    called = {}

    def fake_parse(kind, annotator, inputFilename, inputDir, outputDir):
        called.update(kind=kind, annotator=annotator, inputFilename=inputFilename, inputDir=inputDir)
        path = os.path.join(outputDir, "NLP_CoNLL_SpaCy.csv")
        with open(path, "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows([HEADER] + _conll_rows())
        return [path]

    out = cc.run([str(corefed / "a.txt")], str(tmp_path), "spaCy", ["Dependency parser"], parse=fake_parse, chart=None)
    assert called == {"kind": "spaCy", "annotator": "depparse", "inputFilename": str(corefed / "a.txt"), "inputDir": ""}
    names = [os.path.basename(p) for p in out]
    assert "NLP_CoNLL_SpaCy.csv" in names
    assert "NLP_character_network_pairs.csv" in names
    assert "NLP_quote_attribution_speakers.csv" in names
    pairs = os.path.join(os.path.dirname(out[0]), "NLP_character_network_pairs.csv")
    assert list(csv.reader(open(pairs, encoding="utf-8")))[1][:3] == ["Harry", "Ron", "1"]
    speakers = os.path.join(os.path.dirname(out[0]), "NLP_quote_attribution_speakers.csv")
    assert list(csv.reader(open(speakers, encoding="utf-8")))[1][0] == "Harry"


def test_run_says_why_when_the_parser_gives_no_table(tmp_path):
    import pytest

    with pytest.raises(ValueError, match="CoNLL"):
        cc.run([str(tmp_path / "a.txt")], str(tmp_path), "Stanza", [], parse=lambda *a: [], chart=None)
    with pytest.raises(ValueError, match="resolved"):
        cc.run([], str(tmp_path), "Stanza", [], parse=lambda *a: [], chart=None)
