"""Coreference resolution with any of the NLP Suite's packages, for the tools that resolve before they analyse.

SVO's "Coreference resolution first" calls run_package with the package the Coreference GUI preselects
(config_util.default_coref_package), 1.6.57. It resolved with Stanford CoreNLP only, while the Coreference GUI
preselects BERT (fastcoref) for English, which needs no Java and is faster (tool sweep, 5 Dec 2026, Mac: 31 s against CoreNLP's 68 s on the five sample articles).
"""

import os

# the languages each package resolves; a language not listed here gets the package's message
_LANGUAGES = {
    "Stanford CoreNLP": ("English", "Chinese"),
    "Stanza": ("English",),
    "BERT": ("English",),
    "Maverick": ("English",),
}
_LANGUAGE_MESSAGES = {
    "Stanford CoreNLP": "The Stanford CoreNLP coreference resolution annotator is only available for English and Chinese.",
    "Stanza": "Stanza coreference resolution is currently available only for English.",
    "BERT": "BERT (fastcoref) coreference resolution is available only for English.",
    "Maverick": "Maverick coreference resolution is available only for English.",
}


def engine(package):
    """The package a menu value names: 'Stanza', 'BERT', 'Maverick' or 'Stanford CoreNLP' (the default, as the
    Coreference GUI's run() treated any other value)."""
    package = package or ""
    for name in ("Stanza", "Maverick", "BERT"):
        if name in package:
            return name
    return "Stanford CoreNLP"


def language_problem(package, language):
    """The message to show when package does not resolve language, or "" when it does (or no language is set)."""
    name = engine(package)
    if not language or language in _LANGUAGES[name]:
        return ""
    return _LANGUAGE_MESSAGES[name]


def corefed_txt_dir(files, fallback=""):
    """The folder holding the coreferenced txt copies among an engine's output files (charts and tables beside them
    are not where they are), or fallback when there is no txt file."""
    for file in files:
        if str(file).lower().endswith(".txt"):
            return os.path.dirname(file)
    return fallback


def run_package(  # noqa: PLR0917 (the arguments every engine takes, in their order)
    package,
    config_filename,
    inputFilename,
    inputDir,
    outputDir,
    openOutputFiles,
    chartPackage,
    dataTransformation,
    language,
    memory_var,
    export_json_var,
    manual_coref,
):
    """Resolve the INPUT with package. Returns (files, error, corefed_dir): the engine's output files, True when it
    failed (it has said why), and the folder of the coreferenced txt files.

    BERT, Maverick and Stanza make their own coref_<engine>_<input> folder in outputDir; CoreNLP's is made here,
    as the Coreference GUI made it. The caller checks language_problem first."""
    name = engine(package)
    if name == "Stanza":
        import Stanza_util

        files, error = Stanza_util.Stanza_coref(
            config_filename,
            inputFilename,
            inputDir,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            language,
            manual_coref,
        )
        return files, bool(error), corefed_txt_dir(files, os.path.dirname(files[0]) if files else "")
    if name in ("BERT", "Maverick"):
        import coreference_neural_util

        engine_fn = (
            coreference_neural_util.maverick_coref if name == "Maverick" else coreference_neural_util.fastcoref_coref
        )
        files, error = engine_fn(
            config_filename,
            inputFilename,
            inputDir,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            language,
            manual_coref,
        )
        return files, bool(error), corefed_txt_dir(files, os.path.dirname(files[0]) if files else "")

    import IO_files_util
    import Stanford_CoreNLP_coreference_util

    inputBaseName = os.path.basename(inputFilename)[0:-4] if inputFilename != "" else os.path.basename(inputDir)
    corefed_dir = IO_files_util.make_output_subdirectory(
        "", "", os.path.join(outputDir, "coref_CoreNLP_" + inputBaseName), "", silent=False
    )
    if corefed_dir == "":
        return [], True, ""
    files, error = Stanford_CoreNLP_coreference_util.run(
        config_filename,
        inputFilename,
        inputDir,
        corefed_dir,
        openOutputFiles,
        chartPackage,
        dataTransformation,
        language,
        memory_var,
        export_json_var,
        manual_coref,
    )
    return files, error != 0, corefed_txt_dir(files, corefed_dir)
