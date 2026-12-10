"""Semantic aggregation's "Zoom OUT/UP (aggregate nouns & verbs from input text document(s))" tick: run() stopped
reading it in June 2026 (its CoreNLP call was taken out), so ticked alone it said "No options have been selected".
It now aggregates the nouns or verbs of the corpus's CoNLL table, parsed with the package set in the setup."""

import ast
import os
from unittest.mock import MagicMock

SRC = os.path.join(os.path.dirname(__file__), "..", "src", "semantic_aggregation_main.py")


def _function(name, namespace):
    with open(SRC, encoding="utf-8") as f:
        source = f.read()
    node = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name)
    exec(ast.get_source_segment(source, node), namespace)
    return namespace[name]


def _zoom_out(conlls, noun_verb="NOUN", answer=False):
    conll_util = MagicMock()
    conll_util.find_corpus_CoNLL.return_value = conlls
    conll_util.get_nouns_verbs_CoNLL.return_value = (
        "/o/n_form.csv",
        "/o/n_lemma.csv",
        "/o/v_form.csv",
        "/o/v_lemma.csv",
    )
    sem_util = MagicMock()
    sem_util.aggregate.return_value = ["/o/NLP_WordNet_UP.csv"]
    mb = MagicMock()
    mb.askyesno.return_value = answer
    run_script_util = MagicMock()
    namespace = {"CoNLL_util": conll_util, "mb": mb, "run_script_util": run_script_util}
    zoom = _function("zoom_out_from_texts", namespace)
    files = zoom(
        sem_util,
        outputDir="/out",
        inputFilename="",
        inputDir="/corpus",
        noun_verb=noun_verb,
        knowledge_base="WordNet",
        WordNetDir="",
        config_filename="cfg.csv",
        openOutputFiles=True,
        chartPackage="Excel",
        dataTransformation="No transformation",
        keywords=[],
    )
    return files, conll_util, sem_util, mb, run_script_util


def test_the_corpus_CoNLL_tables_nouns_are_aggregated():
    files, conll_util, sem_util, mb, _ = _zoom_out(["/out/new_CoNLL.csv", "/out/old_CoNLL.csv"])
    conll_util.find_corpus_CoNLL.assert_called_once_with("/out", "", "/corpus")
    conll_util.get_nouns_verbs_CoNLL.assert_called_once_with("/out/new_CoNLL.csv", "/out")  # the newest table
    args = sem_util.aggregate.call_args.args
    assert args[0] == "WordNet" and args[2] == "/o/n_lemma.csv" and args[5] == "NOUN"
    assert files == ["/o/n_lemma.csv", "/o/NLP_WordNet_UP.csv"]
    assert mb.showwarning.call_count == 0 and mb.askyesno.call_count == 0


def test_verbs_are_aggregated_from_the_verb_lemmas():
    _, _, sem_util, _, _ = _zoom_out(["/out/c_CoNLL.csv"], noun_verb="VERB")
    assert sem_util.aggregate.call_args.args[2] == "/o/v_lemma.csv"


def test_without_a_CoNLL_table_it_offers_to_parse_the_corpus():
    files, _, sem_util, mb, run_script_util = _zoom_out([], answer=True)
    assert files is None
    assert sem_util.aggregate.call_count == 0
    assert mb.askyesno.call_count == 1
    run_script_util.run_script.assert_called_once_with("parsers_annotators_main.py")


def test_the_csv_list_finds_every_zoom_in_word_list_and_lemma_list():
    is_semagg_csv = _function("is_semagg_csv", {"os": os})
    for name in (
        "NLP_WordNet_DOWN_person.csv",  # WordNet names the list after its category
        "NLP_VerbNet_DOWN_wordlist.csv",
        "NLP_CoreNLP_PCFG_CoNLL_nouns_lemma.csv",
        "NLP_CoreNLP_PCFG_CoNLL_verbs_lemma.csv",
    ):
        assert is_semagg_csv("/out/" + name), name
    for name in ("NLP_WordNet_DOWN_person-verbose.csv", "NLP_CoreNLP_PCFG_CoNLL.csv", "NLP_WordNet_UP_NOUN_x.csv"):
        assert not is_semagg_csv("/out/" + name), name
