"""Which NER packages a run uses: "*" runs all five, and skips the English-only two (BERT, GLiNER) for other languages
instead of stopping the whole run (1.6.57)."""

import importlib.util
import os

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
spec = importlib.util.spec_from_file_location("NER_packages_util_real", os.path.join(_SRC, "NER_packages_util.py"))
assert spec is not None and spec.loader is not None
packages = importlib.util.module_from_spec(spec)
spec.loader.exec_module(packages)


def test_all_packages_include_GLiNER_in_English():
    assert packages.packages_to_run("*", "English") == (["BERT", "GLiNER", "spaCy", "CoreNLP", "Stanza"], [])


def test_all_packages_skip_the_English_only_ones_for_another_language():
    assert packages.packages_to_run("*", "German") == (["spaCy", "CoreNLP", "Stanza"], ["BERT", "GLiNER"])


def test_one_package_is_that_package_whatever_the_language():
    # an English-only package chosen on its own keeps its own warning, which stops the run
    assert packages.packages_to_run("GLiNER (zero-shot, English)", "German") == (["GLiNER"], [])
    assert packages.packages_to_run("BERT (English language model)", "English") == (["BERT"], [])
    assert packages.packages_to_run("Stanford CoreNLP", "English") == (["CoreNLP"], [])
