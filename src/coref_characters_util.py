"""Characters from coreference in one Run (1.6.59): after coreference resolution, parse the resolved text with the
package of Setup > Parser and language, then draw the character network and attribute the quotations from that CoNLL
table. It was three steps: Coreference, Parsers & annotators on the resolved files, then the CoNLL table analyzer.

Resolving first lets "He met Ron" count as Harry meeting Ron: the character tools read the PERSON entities of the
CoNLL table, and a pronoun is not one. Called by coreference_main.run(); tested in tests/test_coref_characters_util.py.
"""

import os

import character_network_util
import quote_attribution_util


def parse_step(package, parsers):
    """(parser package, annotator) for the configured package: CoreNLP's first parser of the setup (PCFG when none
    is named), the dependency parser of spaCy and Stanza."""
    package = str(package or "")
    if "corenlp" in package.lower():
        first = next((p.strip() for p in parsers or [] if p.strip()), "")
        return "CoreNLP", "parser (nn)" if first == "Neural Network" else "parser (pcfg)"
    if package.strip().lower().startswith("spacy"):
        return "spaCy", "depparse"
    return "Stanza", "depparse"


def resolved_input(files):
    """(inputFilename, inputDir) for the parser: the one resolved txt file, or the folder of several."""
    txt = [f for f in files or [] if str(f).lower().endswith(".txt")]
    if not txt:
        return "", ""
    if len(txt) == 1:
        return str(txt[0]), ""
    return "", os.path.dirname(str(txt[0]))


def conll_table(files):
    """The CoNLL table among the parser's output files (not its frequency tables or charts), or ""."""
    if isinstance(files, str):
        files = [files]
    for f in files or []:
        name = os.path.basename(str(f))
        if name.lower().endswith(".csv") and "conll" in name.lower() and "freq" not in name.lower():
            return str(f)
    return ""


def _parse(kind, annotator, inputFilename, inputDir, outputDir):
    """The configured parser, without its charts (the character tables are what this Run is for)."""
    import config_util

    (_, _, _, _, language, _, _, export_json, memory, document_length, sentence_length) = (
        config_util.read_NLP_package_language_config()
    )
    config = "NLP_default_IO_config.csv"
    if kind == "CoreNLP":
        import Stanford_CoreNLP_util

        return Stanford_CoreNLP_util.CoreNLP_annotate(
            config, inputFilename, inputDir, outputDir, False, "No charts", "No transformation", annotator, False, language,
            export_json, memory, document_length, sentence_length,
        )  # fmt: skip
    if kind == "spaCy":
        import spaCy_util

        return spaCy_util.spaCy_annotate(
            config, inputFilename, inputDir, outputDir, False, "No charts", "No transformation", [annotator], False, language,
            memory, document_length, sentence_length,
        )  # fmt: skip
    import Stanza_util

    return Stanza_util.Stanza_annotate(
        config, inputFilename, inputDir, outputDir, False, "No charts", "No transformation", [annotator], False, [language],
        memory, document_length, sentence_length,
    )  # fmt: skip


def _chart(edges, output_dir):
    import charts_util

    return charts_util.network_graph_visjs(
        edges, output_dir, "Character 1", "Co-occurs with", "Character 2", top_n_per_role=30
    )


def run(resolved_files, output_dir, package, parsers, parse=_parse, chart=_chart):
    """Parse the resolved files, then the character network (same sentence, and within five words) and the quote
    attribution, written next to the CoNLL table. Returns the files to open; ValueError says what stopped it."""
    inputFilename, inputDir = resolved_input(resolved_files)
    if not inputFilename and not inputDir:
        raise ValueError("coreference resolved no txt file, so there is nothing to parse.")
    kind, annotator = parse_step(package, parsers)
    table = conll_table(parse(kind, annotator, inputFilename, inputDir, output_dir))
    if not table:
        raise ValueError("the " + kind + " parser wrote no CoNLL table for the resolved text.")
    out_dir = os.path.dirname(table)
    pairs, characters, edges = character_network_util.run(table, out_dir, character_network_util.SENTENCE)
    pairs5, _, _ = character_network_util.run(
        table, out_dir, character_network_util.WORDS, 5, base="NLP_character_network_5_words"
    )
    files = [table, pairs, characters, pairs5]
    files.extend(quote_attribution_util.run(table, out_dir))
    if chart is not None:
        files.extend(chart(edges, out_dir) or [])
    return files
