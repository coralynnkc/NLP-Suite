"""coreference_util: which engine a package name runs, the language check, and where the coreferenced txt files are
(SVO's coreference follows the Coreference GUI's default package, 1.6.57)."""

import os
import sys
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import coreference_util as cu


def test_engine_names():
    assert cu.engine("BERT") == "BERT"
    assert cu.engine("BERT (fastcoref)") == "BERT"
    assert cu.engine("Maverick") == "Maverick"
    assert cu.engine("Stanza") == "Stanza"
    assert cu.engine("Stanford CoreNLP") == "Stanford CoreNLP"
    assert cu.engine("") == "Stanford CoreNLP"


def test_language_problem():
    assert cu.language_problem("BERT", "English") == ""
    assert cu.language_problem("Stanford CoreNLP", "Chinese") == ""
    assert "English and Chinese" in cu.language_problem("Stanford CoreNLP", "French")
    assert "English" in cu.language_problem("BERT", "Chinese")
    assert cu.language_problem("Stanza", "") == ""  # no language set: RUN reads it again


def test_corefed_txt_dir_skips_tables():
    files = [os.path.join("out", "coref_BERT_x", "coref_table_BERT.csv"), os.path.join("out", "coref_BERT_x", "a.txt")]
    assert cu.corefed_txt_dir(files) == os.path.join("out", "coref_BERT_x")
    assert cu.corefed_txt_dir(["t.csv"], "fallback") == "fallback"


def test_run_package_dispatches_to_fastcoref():
    neural = mock.MagicMock()
    out_txt = os.path.join("out", "coref_BERT_corpus", "a.txt")
    neural.fastcoref_coref.return_value = ([out_txt], False)
    with mock.patch.dict(sys.modules, {"coreference_neural_util": neural}):
        files, error, folder = cu.run_package("BERT", "cfg", "", "corpus", "out", 0, "Excel", "", "English", 4, 0, 0)
    assert (files, error, folder) == ([out_txt], False, os.path.join("out", "coref_BERT_corpus"))
    neural.maverick_coref.assert_not_called()
    assert neural.fastcoref_coref.call_args.args[3] == "out"  # outputDir: the engine makes its own subfolder


def test_run_package_reports_an_engine_error():
    neural = mock.MagicMock()
    neural.maverick_coref.return_value = ([], True)
    with mock.patch.dict(sys.modules, {"coreference_neural_util": neural}):
        files, error, folder = cu.run_package(
            "Maverick", "cfg", "", "corpus", "out", 0, "Excel", "", "English", 4, 0, 0
        )
    assert error and files == [] and folder == ""
