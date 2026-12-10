"""The NLP_menu tool browser: building one catalog from the category dropdowns, and searching it.

The menu used to hide ~100 tools in seven dropdowns, so finding a tool meant guessing its dropdown.
NLP_menu_tools_util is the pure part of the replacement: the catalog the browser lists by category,
and the search that matches what a user types against labels, scripts and keywords.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import NLP_menu_tools_util as tools  # noqa: E402

PYDICT = {
    "": ["", 0],
    "Topic modeling (MALLET & Gensim)": ["topic_modeling_main.py", 1],
    "Shape of stories": ["shape_of_stories_main.py", 1],
    "Semantic analysis": ["semantic_analysis_main.py", 1],
    "SRL Semantic Role Labeling": ["", 0],
    "Search (ALL options GUI)": ["file_search_ALL_main.py", 1],
    "Sentiment analysis": ["sentiment_analysis_main.py", 1],
    "Duplicates (documents that copy one another)": ["corpus_checker_PCACE_data_main.py", 1],
    "------------------": ["", 2],
}

CATEGORIES = [
    ("Corpus", ("Shape of stories", "Topic modeling (MALLET & Gensim)")),
    (
        "Corpus/document",
        (
            "Fundamental NLP tools -----------------------",
            "",
            "Search (ALL options GUI)",
            "",
            "Specialized tools ---------------------------",
            "",
            "Semantic analysis",
            "SRL Semantic Role Labeling",
            "Hedge/uncertainty annotator",
        ),
    ),
    ("Pre-processing", ("Search (ALL options GUI)", "", "-------------------------", "", "Shape of stories")),
]


def labels(entries):
    return [entry["label"] for entry in entries]


class TestBuildCatalog:
    def test_spacers_and_headers_are_not_tools(self):
        catalog = tools.build_catalog(CATEGORIES, PYDICT)
        assert "" not in labels(catalog)
        assert not any("-----" in label for label in labels(catalog))

    def test_a_header_names_the_section_of_the_tools_below_it(self):
        corpus_document = tools.entries_in_category(tools.build_catalog(CATEGORIES, PYDICT), "Corpus/document")
        sections = {entry["label"]: entry["section"] for entry in corpus_document}
        assert sections["Search (ALL options GUI)"] == "Fundamental NLP tools"
        assert sections["Semantic analysis"] == "Specialized tools"

    def test_a_bare_dashed_line_ends_the_section(self):
        pre_processing = tools.entries_in_category(tools.build_catalog(CATEGORIES, PYDICT), "Pre-processing")
        assert [entry["section"] for entry in pre_processing] == ["", ""]

    def test_a_tool_listed_in_two_categories_appears_in_both(self):
        catalog = tools.build_catalog(CATEGORIES, PYDICT)
        assert labels(tools.entries_in_category(catalog, "Pre-processing")) == [
            "Search (ALL options GUI)",
            "Shape of stories",
        ]
        assert "Search (ALL options GUI)" in labels(tools.entries_in_category(catalog, "Corpus/document"))

    def test_an_empty_script_or_a_label_missing_from_pydict_is_unavailable(self):
        availability = {entry["label"]: entry["available"] for entry in tools.build_catalog(CATEGORIES, PYDICT)}
        assert availability["Semantic analysis"] is True
        assert availability["SRL Semantic Role Labeling"] is False
        assert availability["Hedge/uncertainty annotator"] is False

    def test_pydict_tools_in_no_category_are_kept_under_other_tools(self):
        other = tools.entries_in_category(tools.build_catalog(CATEGORIES, PYDICT), tools.OTHER_CATEGORY)
        assert labels(other) == ["Sentiment analysis", "Duplicates (documents that copy one another)"]


class TestSearch:
    catalog = tools.build_catalog(CATEGORIES, PYDICT)

    def find(self, query):
        return labels(tools.search(self.catalog, query, PYDICT))

    def test_an_empty_query_finds_nothing(self):
        assert self.find("   ") == []

    def test_matching_ignores_case(self):
        assert self.find("TOPIC") == ["Topic modeling (MALLET & Gensim)"]

    def test_every_word_must_match(self):
        assert self.find("topic mallet") == ["Topic modeling (MALLET & Gensim)"]
        assert self.find("topic stories") == []

    def test_a_tool_in_two_categories_is_listed_once(self):
        assert self.find("search all") == ["Search (ALL options GUI)"]

    def test_the_script_filename_matches(self):
        assert self.find("file_search_ALL") == ["Search (ALL options GUI)"]

    def test_keywords_find_a_tool_its_label_does_not_name(self):
        # word sense induction lives inside the Semantic analysis GUI
        assert self.find("WSI") == ["Semantic analysis"]
        assert self.find("word sense") == ["Semantic analysis"]

    def test_tools_in_no_category_are_found(self):
        assert self.find("duplicate") == ["Duplicates (documents that copy one another)"]

    def test_a_label_starting_with_the_query_ranks_first(self):
        assert self.find("se")[:3] == ["Search (ALL options GUI)", "Semantic analysis", "Sentiment analysis"]

    def test_a_query_word_must_start_a_word(self):
        # 'ram' sits inside 'N-grams' and 'Paragraphs'; matching it there filled the list with noise
        catalog = tools.build_catalog([("Tools", ("N-grams", "Paragraphs", "RAM usage"))], {})
        assert labels(tools.search(catalog, "ram")) == ["RAM usage"]
        # 'N-grams' is split at the hyphen, so 'grams' starts a word
        assert labels(tools.search(catalog, "grams")) == ["N-grams"]

    def test_punctuation_in_the_query_splits_words(self):
        catalog = tools.build_catalog([("Tools", ("N-grams & Co-Occurrences", "Topic modeling"))], {})
        assert labels(tools.search(catalog, "co-occ")) == ["N-grams & Co-Occurrences"]

    def test_common_words_are_ignored(self):
        assert self.find("the topic of a corpus") == ["Topic modeling (MALLET & Gensim)"]

    def test_the_description_matches(self):
        catalog = tools.build_catalog([("Tools", ("Shape of stories", "Topic modeling (MALLET & Gensim)"))], PYDICT)
        assert labels(tools.search(catalog, "emotional arc")) == ["Shape of stories"]

    def test_all_words_in_the_name_outrank_some(self):
        catalog = tools.build_catalog([("Tools", ("Search CoNLL table", "Search (ALL options GUI)"))], PYDICT)
        # 'all' starts no word of 'Search CoNLL table', so only the second tool matches
        assert labels(tools.search(catalog, "search all")) == ["Search (ALL options GUI)"]
        catalog = tools.build_catalog([("Search tools", ("Search CoNLL table", "Search (ALL options GUI)"))], PYDICT)
        # 'tools' matches both through the category; 'conll' is in the name of the first only
        assert labels(tools.search(catalog, "search tools conll")) == ["Search CoNLL table"]

    def test_unavailable_tools_rank_last(self):
        assert self.find("semantic") == ["Semantic analysis", "SRL Semantic Role Labeling"]


def _real_pydict():
    """pydict as NLP_menu_main.py writes it: each pydict["label"] = ["script.py", ...] line, read without importing the menu."""
    import ast
    import re

    menu = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "NLP_menu_main.py")
    with open(menu, encoding="utf-8") as f:
        source = f.read()
    pydict = {}
    for key, value in re.findall(r"""^pydict\[(".*?"|'.*?')\]\s*=\s*(\[.*?\])""", source, re.M):
        try:
            pydict[ast.literal_eval(key)] = ast.literal_eval(value)
        except (ValueError, SyntaxError):
            pydict[ast.literal_eval(key)] = ["?", 1]  # a value built from a variable: count it as available
    return pydict


class TestRealMenu:
    def test_wsi_finds_its_own_menu_item_first(self):
        import constants_util

        categories = [
            (name, getattr(constants_util, name))
            for name in dir(constants_util)
            if name.startswith("NLP_Suite_") and name.endswith("_menu")
        ]
        pydict = _real_pydict()
        found = labels(tools.search(tools.build_catalog(categories, pydict), "WSI", pydict))
        assert found[0] == "Word Sense Induction (WSI) via BERT"
        assert "Semantic analysis (ALL)" in found


class TestToolNames:
    catalog = tools.build_catalog(CATEGORIES, PYDICT)

    def name_of(self, label):
        return next(entry["name"] for entry in self.catalog if entry["label"] == label)

    def test_a_renamed_label_shows_its_readable_name(self):
        assert self.name_of("SRL Semantic Role Labeling") == "Semantic role labeling (SRL)"

    def test_a_label_without_a_new_name_shows_as_it_is(self):
        assert self.name_of("Shape of stories") == "Shape of stories"

    def test_search_matches_the_new_name_and_the_old_label(self):
        # 'role' only in the new name's word order; 'SRL' leads the old label
        assert labels(tools.search(self.catalog, "role labeling", PYDICT)) == ["SRL Semantic Role Labeling"]
        # Semantic analysis matches too, through its SRL keyword
        assert labels(tools.search(self.catalog, "srl semantic", PYDICT)) == [
            "Semantic analysis",
            "SRL Semantic Role Labeling",
        ]

    def test_ranking_uses_the_name(self):
        # the label 'CoreNLP annotator - quote' is shown as 'CoreNLP annotator: quotations'; a name starting with
        # the query outranks one that only contains it
        catalog = tools.build_catalog([("Tools", ("Search CoNLL table", "CoreNLP annotator - quote"))], {})
        assert labels(tools.search(catalog, "quot")) == ["CoreNLP annotator - quote"]
        catalog = tools.build_catalog([("Tools", ("Find quotes", "Quotations"))], {})
        assert labels(tools.search(catalog, "quot")) == ["Quotations", "Find quotes"]

    def test_every_renamed_label_is_a_real_menu_label(self):
        # a typo in a TOOL_NAMES key would silently leave the old label on screen
        import re

        import constants_util

        listed = set()
        for name in dir(constants_util):
            if name.startswith("NLP_Suite_") and name.endswith("_menu"):
                listed.update(getattr(constants_util, name))
        menu = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "NLP_menu_main.py")
        with open(menu, encoding="utf-8") as f:
            source = f.read()
        # pydict keys are written pydict["..."] or pydict['...'] at the start of a line
        for double, single in re.findall(r"""^pydict\[(?:"([^"]*)"|'([^']*)')\]""", source, re.M):
            listed.add(double or single)
        assert set(tools.TOOL_NAMES) - listed == set()


class TestToolDescriptions:
    def test_every_described_label_is_a_real_menu_label(self):
        # same check as for TOOL_NAMES: a typo would leave a tool without its description
        import re

        import constants_util

        listed = set()
        for name in dir(constants_util):
            if name.startswith("NLP_Suite_") and name.endswith("_menu"):
                listed.update(getattr(constants_util, name))
        menu = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "NLP_menu_main.py")
        with open(menu, encoding="utf-8") as f:
            source = f.read()
        for double, single in re.findall(r"""^pydict\[(?:"([^"]*)"|'([^']*)')\]""", source, re.M):
            listed.add(double or single)
        assert set(tools.TOOL_DESCRIPTIONS) - listed == set()

    def test_a_catalog_entry_carries_its_description(self):
        catalog = tools.build_catalog([("Corpus", ("Shape of stories", "Unknown tool"))], PYDICT)
        assert catalog[0]["description"] == tools.TOOL_DESCRIPTIONS["Shape of stories"]
        assert catalog[1]["description"] == ""

    def test_every_available_menu_tool_has_a_description(self):
        # a tool added to a dropdown upstream would otherwise show no description line
        import constants_util

        pydict = _real_pydict()
        missing = []
        for name in dir(constants_util):
            if name.startswith("NLP_Suite_") and name.endswith("_menu"):
                for label in getattr(constants_util, name):
                    if label and "-----" not in label and tools.is_available(label, pydict):
                        if label not in tools.TOOL_DESCRIPTIONS:
                            missing.append(label)
        assert missing == []

    def test_descriptions_fit_on_one_line(self):
        assert [label for label, text in tools.TOOL_DESCRIPTIONS.items() if len(text) > 80] == []


def _menu_pydict_keys():
    """Every key NLP_menu_main.py assigns in pydict, read with ast (values may span several lines)."""
    import ast

    menu = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "NLP_menu_main.py")
    with open(menu, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    keys = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Subscript):
            target = node.targets[0]
            if getattr(target.value, "id", "") == "pydict" and isinstance(target.slice, ast.Constant):
                keys.add(target.slice.value)
    return keys


def test_every_menu_label_has_a_script_entry():
    """A label with no pydict key is listed as '(not available yet)' though its tool may exist (the spelling
    checker cleaner and WordNet were)."""
    import constants_util

    keys = _menu_pydict_keys()
    missing = [
        item
        for name in dir(constants_util)
        if name.startswith("NLP_Suite_") and name.endswith("_menu")
        for item in getattr(constants_util, name)
        if item and "-----" not in item and item not in keys
    ]
    assert not missing, missing


def test_sentence_case_keeps_acronyms():
    assert tools.sentence_case("FUNDAMENTAL NLP TOOLS") == "Fundamental NLP tools"
    assert tools.sentence_case("CoNLL TABLE (SVO & NER)") == "CONLL table (SVO & NER)"


def test_setup_status_lines_say_what_is_set_and_what_is_missing():
    io, parser, external = tools.setup_status_lines(
        os.path.join("home", "corpus_txt") + os.sep,
        os.path.join("home", "NLP_output"),
        "Stanza",
        "English",
        "MALLET\n\nGEPHI\n\n",
    )
    assert io == "corpus_txt → NLP_output"
    assert parser == "Stanza · English"
    assert external == "Missing: MALLET, Gephi"
    assert tools.setup_status_lines("", "", "", "", "") == ("", "", "All found")


def test_a_long_folder_name_is_shortened_so_the_setup_card_keeps_its_width():
    io, _, _ = tools.setup_status_lines(
        os.path.join("home", "newspaperArticles"), os.path.join("home", "my thesis corpus results 2026"), "", "", ""
    )
    assert io == "newspaperArticles → my thesis corpus…"


def test_a_window_whose_first_menu_entry_is_one_of_its_parts_says_what_the_whole_window_does():
    assert tools.description_for_script("style_analysis_main.py").startswith("Vocabulary, sentence complexity")
    assert "chart them over time" in tools.description_for_script("NGrams_CoOccurrences_main.py")
    src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
    for script in tools.WINDOW_DESCRIPTIONS:
        assert os.path.exists(os.path.join(src, script)), script


def test_the_parser_shows_in_tools_that_read_it(tmp_path):
    (tmp_path / "style_analysis_main.py").write_text("x = config_util.read_NLP_package_language_config()\n")
    (tmp_path / "wordclouds_main.py").write_text("x = 1\n")
    (tmp_path / "NLP_setup_IO_main.py").write_text("x = config_util.read_NLP_package_language_config()\n")
    assert tools.uses_parser(str(tmp_path), "style_analysis_main.py")
    assert not tools.uses_parser(str(tmp_path), "wordclouds_main.py")
    assert not tools.uses_parser(str(tmp_path), "NLP_setup_IO_main.py")
    assert not tools.uses_parser(str(tmp_path), "missing_main.py")


def test_a_tool_whose_util_reads_the_parser_uses_it(tmp_path):
    # Nominalization tags words through basic_NLP_util, which reads the setting; its window file never does
    (tmp_path / "nominalization_main.py").write_text("import nominalization_util\n")
    (tmp_path / "nominalization_util.py").write_text("tagged = basic_NLP_util.basic_nlp_many(texts)\n")
    (tmp_path / "wordclouds_main.py").write_text("x = 1\n")
    (tmp_path / "wordclouds_util.py").write_text("y = 2\n")
    assert tools.uses_parser(str(tmp_path), "nominalization_main.py")
    assert not tools.uses_parser(str(tmp_path), "wordclouds_main.py")


class _Setup:
    """A setup window's state for setup_close / setup_save_and_close: whether it has unsaved changes."""

    def __init__(self, changed, save_refuses=False):
        self.unsaved, self.save_refuses, self.closed, self.asked = changed, save_refuses, False, 0

    def changed(self):
        return self.unsaved

    def save(self):
        if not self.save_refuses:  # a setup's save refuses (with a warning) when a choice is missing
            self.unsaved = False

    def close(self):
        self.closed = True


def test_close_asks_only_when_something_is_unsaved():
    s = _Setup(changed=False)
    assert tools.setup_close(s.changed, lambda: 1 / 0, s.save, s.close) and s.closed  # no question
    for answer, closed, unsaved in ((True, True, False), (False, True, True), (None, False, True)):
        s = _Setup(changed=True)
        assert tools.setup_close(s.changed, lambda a=answer: a, s.save, s.close) == closed
        assert (s.closed, s.unsaved) == (closed, unsaved)
    s = _Setup(changed=True, save_refuses=True)  # Yes, but the save refused: the window stays
    assert not tools.setup_close(s.changed, lambda: True, s.save, s.close) and not s.closed


def test_save_closes_once_saved():
    s = _Setup(changed=True)
    assert tools.setup_save_and_close(s.changed, s.save, s.close) and s.closed and not s.unsaved
    s = _Setup(changed=True, save_refuses=True)
    assert not tools.setup_save_and_close(s.changed, s.save, s.close) and not s.closed
