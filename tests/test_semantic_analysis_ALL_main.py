"""The Semantic analysis (ALL) GUI and its place in the NLP menu.

The GUI builds a Tk window at import, so its button list is read from the source (TOOLS is a literal: key, button
label, script, description),
and the menu files are read as text: NLP_menu_main cannot be imported under the test stubs either.
"""

import ast
import pathlib
import re

SRC = pathlib.Path(__file__).resolve().parent.parent / "src"
GUI = "semantic_analysis_ALL_main.py"
LABEL = "Semantic analysis (ALL)"


def semantic_guis():
    tree = ast.parse((SRC / GUI).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "TOOLS" for t in node.targets):
            return {label: script for _key, label, script, _description in ast.literal_eval(node.value)}
    raise AssertionError("TOOLS not found")


def tools():
    tree = ast.parse((SRC / GUI).read_text(encoding="utf-8"))
    return next(
        ast.literal_eval(n.value)
        for n in tree.body
        if isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "TOOLS" for t in n.targets)
    )


def test_every_button_opens_a_GUI_that_exists():
    guis = semantic_guis()
    assert guis
    for label, script in guis.items():
        assert script.endswith("_main.py"), label
        assert (SRC / script).is_file(), f"{label} -> {script} is missing"


def test_word_sense_induction_and_word_embeddings_are_reachable():
    # the reason for the GUI: WSI lives in semantic_analysis_main, which students could no longer find
    scripts = set(semantic_guis().values())
    assert "semantic_analysis_main.py" in scripts
    assert "WSI" in (SRC / "semantic_analysis_main.py").read_text(encoding="utf-8")
    assert "word2vec_main.py" in scripts


def test_document_embeddings_button_follows_word_embeddings():
    # Roberto, 21 Oct 2026: a separate DOCUMENT embeddings button, AFTER Word embeddings, opening the Semantic analysis
    # GUI, whose checkbox reads "DOCUMENT embeddings: Semantic similarity & clustering (via SBERT)"
    labels = list(semantic_guis())
    doc = "Document embeddings"
    assert labels.index(doc) == labels.index("Word embeddings") + 1
    assert semantic_guis()[doc] == "semantic_analysis_main.py"
    assert "DOCUMENT embeddings: Semantic similarity & clustering (via SBERT)" in (
        SRC / "semantic_analysis_main.py"
    ).read_text(encoding="utf-8")


def test_each_button_says_what_its_tool_does():
    # 1.6.58 (batch 7): the description beside each button, in place of a help that said "Click on the button"
    for _key, label, _script, description in tools():
        assert description and description != label, label
    assert "SBERT" in dict((t[1], t[3]) for t in tools())["Document embeddings"]


def test_listed_in_the_menu_before_Syntactic_ALL_and_mapped_to_the_GUI():
    constants = (SRC / "constants_util.py").read_text(encoding="utf-8")
    # alphabetical (Roberto, 21 Oct 2026): Semantic before Syntactic; the plain "Semantic analysis" item, which the
    # hub reaches by its first button, is no longer in the dropdown (its pydict entry stays)
    # either quote style, with or without a line-continuation backslash (the file is ruff-formatted)
    assert re.search(rf"[\"']{re.escape(LABEL)}[\"'],\s*(\\\s*)?[\"']Syntactic analysis \(ALL\)[\"']", constants)
    assert not re.search(r"[\"']Semantic analysis[\"'],", constants)
    # "Semantic analysis (via TensorFlow)" had no tool behind it (its menu entry was dropped 1 Jul 2026)
    assert "Semantic analysis (via TensorFlow)" not in constants
    menu = (SRC / "NLP_menu_main.py").read_text(encoding="utf-8")
    assert re.search(r'pydict\["Semantic analysis \(ALL\)"\] = \["semantic_analysis_ALL_main\.py", 1\]', menu)
    # nothing moved: the existing entries are still there
    assert 'pydict["Semantic analysis"] = ["semantic_analysis_main.py", 1]' in menu
    assert 'pydict["Word embeddings (Word2Vec) (via BERT & Gensim)"] = ["word2vec_main.py", 1]' in menu
