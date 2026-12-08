"""GLiNER NER (zero-shot) in place of the never-implemented IBM zshot option (future-work, Outdated NLP tools).

GLiNER is prompted with plain-language entity types; the NLP Suite asks for the OntoNotes tags its other NER
packages use and writes the tag back, so charts and later tools read GLiNER's csv like BERT's.
"""

import importlib.util
import os

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
_spec = importlib.util.spec_from_file_location("GLiNER_util_real", os.path.join(_SRC, "GLiNER_util.py"))
g = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g)

ONTONOTES = [
    "CARDINAL",
    "ORDINAL",
    "PERCENT",
    "MONEY",
    "QUANTITY",
    "PERSON",
    "NORP",
    "ORG",
    "GPE",
    "LOC",
    "FAC",
    "DATE",
    "TIME",
    "PRODUCT",
    "EVENT",
    "WORK_OF_ART",
    "LAW",
    "LANGUAGE",
]


ALL_LABELS = [label for labels in g.PROMPTS.values() for label in labels]


def test_every_ontonotes_tag_has_labels_and_each_label_one_tag():
    assert set(g.PROMPTS) == set(ONTONOTES)
    assert all(g.PROMPTS.values())
    assert len(set(ALL_LABELS)) == len(ALL_LABELS)  # a label belongs to one tag, so a prediction maps back
    assert g.labels_for("PERSON, GPE") == {
        "person name": "PERSON",
        "country": "GPE",
        "city": "GPE",
        "town": "GPE",
        "county": "GPE",
    }


def test_nothing_or_all_selected_asks_for_every_tag():
    every = {label: tag for tag, labels in g.PROMPTS.items() for label in labels}
    assert g.labels_for("") == every
    assert g.labels_for("--- All social actors, " + ", ".join(ONTONOTES)) == every


def test_predictions_become_rows_with_the_ontonotes_tag():
    preds = [
        {"start": 0, "end": 5, "text": "Rosa ", "label": g.PROMPTS["PERSON"][0], "score": 0.9},
        {"start": 15, "end": 25, "text": "Montgomery", "label": g.PROMPTS["GPE"][1], "score": 0.8},
    ]
    rows = g.rows(preds, "Rosa Parks in Montgomery.", 3, 1, "doc")
    assert rows == [
        ["Rosa", "PERSON", 3, "Rosa Parks in Montgomery.", 1, "doc"],
        ["Montgomery", "GPE", 3, "Rosa Parks in Montgomery.", 1, "doc"],
    ]


def test_a_label_the_model_invented_is_dropped():
    assert g.rows([{"text": "x", "label": "spaceship", "score": 0.9}], "s", 1, 1, "d") == []


def test_a_name_tag_needs_a_capitalised_word():
    # GLiNER asked for "person name" still returns "he" and "his father" now and then: not named entities
    preds = [
        {"text": "he", "label": g.PROMPTS["PERSON"][0]},
        {"text": "his father", "label": g.PROMPTS["PERSON"][0]},
        {"text": "Nick Ellis", "label": g.PROMPTS["PERSON"][0]},
        {"text": "last week", "label": g.PROMPTS["DATE"][0]},  # dates and numbers can be lowercase
        {"text": "three", "label": g.PROMPTS["CARDINAL"][0]},
    ]
    assert [r[0] for r in g.rows(preds, "s", 1, 1, "d")] == ["Nick Ellis", "last week", "three"]


def test_a_pronoun_is_not_a_name_even_capitalised():
    preds = [{"text": w, "label": g.PROMPTS["PERSON"][0]} for w in ("She", "His", "They", "Junior")]
    assert [r[0] for r in g.rows(preds, "s", 1, 1, "d")] == ["Junior"]


# ---- the user's own entity types (1.6.57): any type named in plain words, beside or in place of the OntoNotes tags


def test_own_types_are_read_from_a_comma_separated_line():
    assert g.own_types(" ship name, disease ;political party,, Disease ") == ["ship name", "disease", "political party"]
    assert g.own_types("") == []


def test_an_own_type_becomes_a_tag_in_the_tags_style():
    assert g.tag_for_own_type("ship name") == "SHIP_NAME"
    assert g.tag_for_own_type("  political-party ") == "POLITICAL-PARTY"


def test_own_types_are_asked_for_beside_the_selected_tags():
    labels = g.labels_for("PERSON, GPE", "ship name, disease")
    assert labels == {
        "person name": "PERSON",
        "country": "GPE",
        "city": "GPE",
        "town": "GPE",
        "county": "GPE",
        "ship name": "SHIP_NAME",
        "disease": "DISEASE",
    }


def test_own_types_alone_when_no_tag_is_listed():
    assert g.labels_for("", "ship name") == {"ship name": "SHIP_NAME"}
    assert g.labels_for("", "") == g.labels_for("")  # nothing: every tag, as before


def test_an_own_type_is_kept_lowercase_and_not_filtered_as_a_name():
    labels = g.labels_for("", "disease")
    out = g.rows([{"text": "the plague", "label": "disease"}], "S", 1, 1, "d", labels=labels)
    assert out == [["the plague", "DISEASE", 1, "S", 1, "d"]]
