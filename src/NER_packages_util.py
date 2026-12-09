"""Which NER packages a run of the NER GUI uses (a pure helper, so it can be tested without the GUI)."""

ALL = ("BERT", "GLiNER", "spaCy", "CoreNLP", "Stanza")  # the order NER_main runs them in
ENGLISH_ONLY = ("BERT", "GLiNER")


def packages_to_run(NER_package, language):
    """(packages to run, English-only packages skipped) for the package menu's value and the corpus language.

    "*" runs all of them, GLiNER included (1.6.57): for a language other than English it leaves out BERT and GLiNER,
    which are English models, and runs the others, where until 1.6.57 BERT's warning stopped the whole run. A package
    chosen on its own is run as chosen; an English-only one then warns and stops, as before."""
    if "*" in NER_package:
        chosen = list(ALL)
        if language == "English":
            return chosen, []
        skipped = [p for p in chosen if p in ENGLISH_ONLY]
        return [p for p in chosen if p not in skipped], skipped
    return [p for p in ALL if p in NER_package], []


# the menu's entry that runs every package; run() reads it as "*", which the menu showed until 1.6.58
ALL_LABEL = "All packages"

# the tags each scheme tags, in the order the tags menu lists them (by kind: quantities, actors, places, times,
# others). CoreNLP has its own fine-grained scheme; BERT, GLiNER, spaCy and Stanza (English) use OntoNotes
CORENLP_TAGS = (
    "NUMBER", "ORDINAL", "PERCENT",
    "PERSON", "ORGANIZATION",
    "CITY", "STATE_OR_PROVINCE", "COUNTRY", "LOCATION",
    "DATE", "TIME", "DURATION", "SET",
    "CAUSE_OF_DEATH", "CRIMINAL_CHARGE", "EMAIL", "IDEOLOGY", "MISC", "MONEY", "NATIONALITY", "RELIGION", "TITLE", "URL",
)  # fmt: skip
ONTONOTES_TAGS = (
    "CARDINAL", "ORDINAL", "PERCENT", "MONEY", "QUANTITY",
    "PERSON", "NORP", "ORG",
    "GPE", "LOC", "FAC",
    "DATE", "TIME",
    "PRODUCT", "EVENT", "WORK_OF_ART", "LAW", "LANGUAGE",
)  # fmt: skip


def tags_for(NER_package):
    """The tags the package's menu lists: CoreNLP's own scheme, or OntoNotes for the others."""
    return CORENLP_TAGS if "CoreNLP" in NER_package else ONTONOTES_TAGS


def tag_selection(ticked, NER_package):
    """The tags a run extracts, comma-separated as run() reads them: those ticked, or all the package's tags with
    none ticked (1.6.58: the menu of ticks in place of a menu, + and Reset, where "All NER tags" was the default)."""
    return ", ".join(ticked or tags_for(NER_package))
