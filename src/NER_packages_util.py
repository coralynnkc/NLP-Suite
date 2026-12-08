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
