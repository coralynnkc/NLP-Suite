# written by Roberto Franzosi (Spring/summer 2020)

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window,
        "syntactic_analysis_ALL_main.py",
        ["os", "csv", "tkinter", "ntpath", "collections", "subprocess"],
    )
    == False
):
    sys.exit(0)

import os
import tkinter as tk
import tkinter.messagebox as mb

import config_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_files_util
import reminders_util
import run_script_util
import syntactic_analysis_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    import style_analysis_abstract_concreteness_analysis_util
    import file_spell_checker_util
    import statistics_txt_util
    import Stanza_util

    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    extra_GUIs_var = globals()["extra_GUIs_var"].get()
    extra_GUIs_menu_var = globals()["extra_GUIs_menu_var"].get()
    WSD_var = globals()["WSD_var"].get()
    SRL_var = globals()["SRL_var"].get()
    SSC_var = globals()["SSC_var"].get()
    vocabulary_analysis_var = globals()["vocabulary_analysis_var"].get()
    vocabulary_analysis_menu_var = globals()["vocabulary_analysis_menu_var"].get()

    config_filename = GUI_util.config_filename_selected_config.get()

    filesToOpen = []  # Store all files that are to be opened once finished

    # get the NLP package and language options
    (
        error,
        package,
        parsers,
        package_basics,
        language,
        package_display_area_value,
        encoding_var,
        export_json_var,
        memory_var,
        document_length_var,
        limit_sentence_length_var,
    ) = config_util.read_NLP_package_language_config()
    language_var = language
    language_list = [language]

    # get the date options from filename
    # filename_embeds_date_var, date_format_var, items_separator_var, date_position_var, config_file_exists = config_util.get_date_options(
    #     config_filename, config_input_output_numeric_options)
    # extract_date_from_text_var = 0

    if package_display_area_value == "":
        mb.showwarning(
            title="No setup for NLP package and language",
            message="The default NLP package and language has not been setup.\n\nPlease, use the Setup dropdown menu at the bottom of this GUI, select 'Setup NLP package (parsers & annotators) and corpus language' and try again.",
        )
        return

    openOutputFilesSV = openOutputFiles
    outputDir_style = outputDir

    if (
        extra_GUIs_var == False
        and WSD_var == False
        and SRL_var == False
        and SSC_var == False
        and vocabulary_analysis_var == False
    ):
        mb.showwarning(
            "Warning",
            "No options have been selected.\n\nPlease, tick 'GUIs available for more analyses' and select a GUI, "
            "or click one of the (Open GUI) buttons, and try again.",
        )
        return

    if extra_GUIs_var:
        script = syntactic_analysis_util.extra_GUI_script(extra_GUIs_menu_var)
        if script == "":
            mb.showwarning(
                "Warning",
                "You have ticked 'GUIs available for more analyses' but selected no GUI.\n\n"
                "Please, select a GUI in the dropdown menu and try again.",
            )
            return
        run_script_util.run_script(script)

    if WSD_var:
        if "CoNLL" not in inputFilename and "CoNLL" not in csv_file.get():
            mb.showwarning(
                title="Warning",
                message="The script Word Sense Disambiguation (WSD) algorithm requires a CoNLL FILE in INPUT.\n\n"
                "Please, select a csv CoNLL file in I/O comfiguration or select a CoNLL file using the 'Select INPUT CSV file' button and try again.",
            )
            return
        import semantic_aggregation_util

        # WSD writes into a dedicated subdirectory (keeps the outputs out of the cluttered main output dir)
        wsd_outputDir = (
            IO_files_util.make_output_subdirectory(inputFilename, inputDir, outputDir, label="WSD", silent=True)
            or outputDir
        )
        noun_verb_list = ["NOUN", "VERB"]
        for noun_verb in noun_verb_list:
            outFiles = semantic_aggregation_util.wsd_aggregate_WordNet(
                inputFilename, wsd_outputDir, noun_verb, chartPackage, dataTransformation
            )
            if outFiles:
                filesToOpen.extend(outFiles)

    if SRL_var == 1:
        # SRL now has its own dedicated GUI (SRL_main.py); open it rather than running inline,
        # so the hub inherits future SRL options (engine choice, nominal SRL). The engine itself
        # still lives in SRL_util.run_SRL, called from that GUI.
        run_script_util.run_script("SRL_main.py")

    # DOCUMENT embeddings: semantic similarity & clustering (SBERT). Promoted from the old
    # 'More semantic analyses' dropdown to its own checkbox; runs inline like WSD.
    if SSC_var == 1:
        import semantic_similarity_util

        # write the similarity matrix/heatmap/clusters into a dedicated subdirectory
        # (keeps them out of the cluttered main output dir)
        simDir = (
            IO_files_util.make_output_subdirectory(
                inputFilename, inputDir, outputDir, label="semantic_similarity", silent=True
            )
            or outputDir
        )
        outFiles = semantic_similarity_util.document_similarity_clustering(
            window, inputFilename, inputDir, simDir, openOutputFiles, chartPackage, dataTransformation
        )
        if outFiles:
            filesToOpen.extend(outFiles)

    # vocabulary analysis    ---------------------------------------------------------------------

    if vocabulary_analysis_var == True:
        openOutputFilesSV = openOutputFiles
        openOutputFiles = False  # to make sure files are only opened at the end of this multi-tool script
        if vocabulary_analysis_menu_var == "":
            mb.showwarning(
                "Warning",
                "No option has been selected for Vocabulary analysis.\n\nPlease, select an option and try again.",
            )
            return

        if "Iconic" in vocabulary_analysis_menu_var:
            mb.showwarning("Warning", "The selected option is not available yet.\n\nSorry!")
            return

        if "*" == vocabulary_analysis_menu_var:
            outputDir_style = IO_files_util.make_output_subdirectory(
                inputFilename, inputDir, outputDir, label="style", silent=True
            )
            if outputDir_style == "":
                return
        else:
            outputDir_style = outputDir

        if "*" in vocabulary_analysis_menu_var or "Coreference" in vocabulary_analysis_menu_var:
            run_script_util.run_script("coreference_main.py")
            if mb.askyesno(
                title="Coreferenced corpus",
                message="You have run the coreference resolution algorithm, creating a new coreferenced corpus.\n\nDo you want to use the new coreferenced corpus for your analyses in this GUI?",
            ):
                # the coreference GUI writes the coreferenced txt files into a 'coref_*' subdirectory of the
                # output dir (e.g. coref_CoreNLP_<corpus>); use the newest one, descending to the folder that
                # actually holds the txt files, else let the user select the folder.
                import glob
                from tkinter import filedialog

                coref_dir = ""
                outDir = GUI_util.output_dir_path.get()
                if outDir and os.path.isdir(outDir):
                    cands = sorted(
                        [d for d in glob.glob(os.path.join(outDir, "coref_*")) if os.path.isdir(d)],
                        key=os.path.getmtime,
                        reverse=True,
                    )
                    if cands:
                        coref_dir = cands[0]
                        for r, ds, fs in os.walk(cands[0]):
                            if any(f.lower().endswith(".txt") for f in fs):
                                coref_dir = r
                                break
                if not coref_dir:
                    coref_dir = filedialog.askdirectory(
                        title="Select the coreferenced corpus folder (its coreferenced txt files)"
                    )
                if coref_dir:
                    GUI_util.input_main_dir_path.set(coref_dir)
                    GUI_util.inputFilename.set("")
                    # refresh the brief INPUT/OUTPUT display panel so it reflects the new corpus;
                    # the panel is built from the config, not the live StringVar, so it must be
                    # rewritten explicitly or the user sees the OLD input dir and thinks nothing changed
                    try:
                        if getattr(GUI_util, "IO_setup_brief_display_area", None) is not None:
                            io_display = (
                                "INPUT DIR: "
                                + os.path.basename(os.path.normpath(coref_dir))
                                + "\nOUTPUT DIR: "
                                + os.path.basename(os.path.normpath(GUI_util.output_dir_path.get()))
                            )
                            GUI_util.update_display_area(io_display, GUI_util.IO_setup_brief_display_area)
                    except Exception as e:
                        print("Could not refresh the INPUT/OUTPUT display panel: " + str(e))
                    mb.showinfo(
                        title="Input updated",
                        message="The GUI input is now the coreferenced corpus:\n\n"
                        + coref_dir
                        + "\n\nThe INPUT/OUTPUT panel above now shows this corpus. "
                        "Re-run your analyses; they will use it.",
                    )
            return

        if "*" in vocabulary_analysis_menu_var or "Vocabulary (via unigrams)" in vocabulary_analysis_menu_var:
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                "unigrams",
                language,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Hapax legomena" in vocabulary_analysis_menu_var:
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                "Hapax legomena",
                language,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        # Added this option to be able to test the subjectivity/objectivity output (Naman Sahni 10/01/2022)
        if (
            "*" in vocabulary_analysis_menu_var
            or "Objectivity/subjectivity (via spaCy)" in vocabulary_analysis_menu_var
        ):
            if "*" in vocabulary_analysis_menu_var:
                silent = True
            else:
                silent = False

            # annotator_available = spaCy_util.check_spaCy_annotator_availability(['Objectivity/subjectivity'], language,
            #                                                                     silent)
            annotator_available = True
            if annotator_available:
                outputFiles = statistics_txt_util.process_words(
                    window,
                    config_filename,
                    inputFilename,
                    inputDir,
                    outputDir_style,
                    openOutputFiles,
                    chartPackage,
                    dataTransformation,
                    "Objectivity/subjectivity (via spaCy)",
                    language,
                )
                if outputFiles != None:
                    if isinstance(outputFiles, str):
                        filesToOpen.append(outputFiles)
                    else:
                        filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Repetition: Words" in vocabulary_analysis_menu_var:
            if "*" in vocabulary_analysis_menu_var:
                # this will force a deafault setting of k_str = '4' to avoid stopping all algorithms
                process = "*Repetition: Words in first K and last K sentences"
            else:
                process = "Repetition: Words in first K and last K sentences"
            # a reminder about CoNLL table analyzer option is posted in process_words
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                process,
                language,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Repetition: Last" in vocabulary_analysis_menu_var:
            if "*" in vocabulary_analysis_menu_var:
                # this will force a deafault setting of k_str = '4' to avoid stopping all algorithms
                process = "*Repetition: Last K words of a sentence/First K words of next sentence"
            else:
                process = "Repetition: Last K words of a sentence/First K words of next sentence"
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                process,
                language,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Repetition across" in vocabulary_analysis_menu_var:
            if "*" in vocabulary_analysis_menu_var:
                process = "*Repetition across sentences (special ngrams)"
            else:
                process = "Repetition across sentences (special ngrams)"
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                process,
                language,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Stanza" in vocabulary_analysis_menu_var:
            annotator = "Lemma"
            language_list = ["English"]
            memory_var = 8
            document_length_var = 1
            limit_sentence_length_var = 1000
            outputFiles = Stanza_util.Stanza_annotate(
                config_filename,
                inputFilename,
                inputDir,
                outputDir,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                annotator,
                False,
                language_list,
                memory_var,
                document_length_var,
                limit_sentence_length_var,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "capital" in vocabulary_analysis_menu_var:
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                "capital",
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Sentence length" in vocabulary_analysis_menu_var:
            outputFiles = statistics_txt_util.compute_sentence_length(
                inputFilename, inputDir, outputDir, config_filename, chartPackage, dataTransformation
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Word length" in vocabulary_analysis_menu_var:
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                "Word length",
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Vowel" in vocabulary_analysis_menu_var:
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                "Vowel",
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "pathos" in vocabulary_analysis_menu_var:
            outputFiles = statistics_txt_util.process_words(
                window,
                config_filename,
                inputFilename,
                inputDir,
                outputDir_style,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                "pathos",
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" == vocabulary_analysis_menu_var or "NLTK" in vocabulary_analysis_menu_var:
            outputFiles = file_spell_checker_util.nltk_unusual_words(
                window,
                inputFilename,
                inputDir,
                outputDir_style,
                config_filename,
                False,
                chartPackage,
                dataTransformation,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" == vocabulary_analysis_menu_var or "Abstract" in vocabulary_analysis_menu_var:
            if language == "English":
                mode = "both"  # mean, median, both (calculates both mean and median)
                outputFiles = style_analysis_abstract_concreteness_analysis_util.main(
                    GUI_util.window,
                    inputFilename,
                    inputDir,
                    outputDir_style,
                    config_filename,
                    openOutputFiles,
                    chartPackage,
                    dataTransformation,
                    processType="",
                )
                if outputFiles != None:
                    if isinstance(outputFiles, str):
                        filesToOpen.append(outputFiles)
                    else:
                        filesToOpen.extend(outputFiles)
            elif not "*" == vocabulary_analysis_menu_var:
                mb.showwarning(
                    title="Warning",
                    message="The Abstract/concrete vocabulary analysis algorithm is only available for the English language.",
                )

        if "*" == vocabulary_analysis_menu_var or "Iconic" in vocabulary_analysis_menu_var:
            if language == "English":
                mode = "both"  # mean, median, both (calculates both mean and median)
                import style_analysis_iconicity_analysis_util

                outputFiles = style_analysis_iconicity_analysis_util.main(
                    GUI_util.window,
                    inputFilename,
                    inputDir,
                    outputDir_style,
                    config_filename,
                    openOutputFiles,
                    chartPackage,
                    dataTransformation,
                    processType="",
                )
                if outputFiles != None:
                    if isinstance(outputFiles, str):
                        filesToOpen.append(outputFiles)
                    else:
                        filesToOpen.extend(outputFiles)
            elif not "*" == vocabulary_analysis_menu_var:
                mb.showwarning(
                    title="Warning",
                    message="The Iconicity analysis algorithm is only available for the English language.",
                )

        if "*" == vocabulary_analysis_menu_var or "Yule" in vocabulary_analysis_menu_var:
            outputFiles = statistics_txt_util.yule(window, inputFilename, inputDir, outputDir, config_filename)
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "detection" in vocabulary_analysis_menu_var:
            outputFiles = file_spell_checker_util.language_detection(
                window,
                inputFilename,
                inputDir,
                outputDir_style,
                config_filename,
                openOutputFiles,
                chartPackage,
                dataTransformation,
            )
            if outputFiles != None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "TF-IDF" in vocabulary_analysis_menu_var:
            import statistics_corpus_tfidf_util

            outputFiles = statistics_corpus_tfidf_util.compute_tfidf(
                inputFilename, inputDir, outputDir_style, chartPackage, dataTransformation
            )
            if outputFiles is not None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Lexical diversity" in vocabulary_analysis_menu_var:
            import statistics_corpus_lexical_diversity_util

            outputFiles = statistics_corpus_lexical_diversity_util.compute_lexical_diversity(
                inputFilename, inputDir, outputDir_style, chartPackage, dataTransformation
            )
            if outputFiles is not None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

        if "*" in vocabulary_analysis_menu_var or "Word frequency distribution" in vocabulary_analysis_menu_var:
            import statistics_corpus_word_frequency_util

            outputFiles = statistics_corpus_word_frequency_util.compute_word_frequency(
                inputFilename, inputDir, outputDir_style, chartPackage, dataTransformation
            )
            if outputFiles is not None:
                if isinstance(outputFiles, str):
                    filesToOpen.append(outputFiles)
                else:
                    filesToOpen.extend(outputFiles)

    openOutputFiles = openOutputFilesSV
    if openOutputFiles == True:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir_style, scriptName)


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=520,  # height at brief display
    GUI_height_full=480,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=1,  # to be added for full display
    increment=1,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Syntactic Analysis"
config_filename = "NLP_default_IO_config.csv"
head, scriptName = os.path.split(os.path.basename(__file__))

# The 4 values of config_option refer to:
#   input file
# 1 for CoNLL file
# 2 for TXT file
# 3 for csv file
# 4 for any type of file
# 5 for txt or html
# 6 for txt or csv
#   input dir
#   input secondary dir
#   output dir
config_input_output_numeric_options = [6, 1, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
inputFilename = GUI_util.inputFilename

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

csv_file_var = tk.StringVar()
extra_GUIs_var = tk.IntVar()
WSD_var = tk.IntVar()
SRL_var = tk.IntVar()
SSC_var = tk.IntVar()  # semantic similarity & clustering

# WSD_menu_var= tk.StringVar()


def clear(e):
    csv_file_var.set("")
    GUI_util.inputFilename.set("")  # get_csv_file stores the CoNLL here too; clear it so RUN doesn't keep it as input
    extra_GUIs_var.set(0)
    extra_GUIs_menu_var.set("")

    WSD_var.set(0)
    SRL_var.set(0)
    SSC_var.set(0)

    vocabulary_analysis_var.set(0)

    vocabulary_analysis_menu_var.set("*")

    GUI_util.clear("Escape")


window.bind("<Escape>", clear)

# GUI CHANGES cut/paste special GUI widgets from GUI_util

ngrams_list = []

bySentenceIndex_var = tk.IntVar()

extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()
vocabulary_analysis_var = tk.IntVar()

# CoNLL_table_analysis_menu_var=tk.StringVar()
vocabulary_analysis_menu_var = tk.StringVar()


P = GUI_IO_util.tool_parent(window)

input_row = theme.row_frame(P)
theme.button(
    input_row,
    "Select INPUT csv file",
    lambda: IO_files_util.get_corpus_CoNLL_csv(
        window, csv_file_var, "Select INPUT csv CoNLL table file", [("csv files", "*.csv")], True
    ),
).pack(side="left", padx=(0, 10))
csv_file = theme.file_field(input_row, csv_file_var)
csv_file.config(state="disabled")
csv_file.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    input_row,
    row_help=GUI_IO_util.help_text("syntactic_analysis_ALL", "input_csv"),
)

extra_GUIs_var.set(0)
extra_GUIs_menu, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    ["Corpus statistics (Open GUI)", "N-grams & Co-Occurrences (Open GUI)", "Corpus Profiler (Open GUI)"],
    extra_GUIs_menu_var,
    extra_GUIs_var,
    text_info=GUI_IO_util.help_text("syntactic_analysis_ALL", "other_tools"),
)


def open_GUI(*args):
    script = syntactic_analysis_util.extra_GUI_script(extra_GUIs_menu_var.get())
    if script:
        run_script_util.run_script(script)


extra_GUIs_menu_var.trace_add("write", open_GUI)

TOOLS = [
    (
        "parsers",
        "Parsers & annotators",
        "parsers_annotators_main.py",
        "Parse the corpus into a CoNLL table (POS, lemma, NER)",
    ),
    ("conll", "CoNLL table analyzer", "CoNLL_table_analyzer_main.py", "POS and dependency counts, clauses, searches"),
    ("svo", "Subject-Verb-Object (SVO)", "SVO_main.py", "Who did what to whom, with maps of the actors"),
    ("sentence", "Sentence structure", "sentence_analysis_main.py", "Sentence length, complexity, readability, trees"),
    ("style", "Style analysis", "style_analysis_main.py", "Stylistic features for stylometry and authorship"),
]
y_multiplier_integer = GUI_IO_util.hub_rows(window, y_multiplier_integer, TOOLS, "syntactic_analysis_ALL")


def run_reason():
    """Why Run waits (GUI_util.run_requirement): every tool here opens from its own button."""
    return "Open a tool above"


GUI_util.run_requirement = run_reason

videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "CoNLL Table": "TIPS_NLP_Stanford CoreNLP CoNLL table.pdf",
    "Style analysis": "TIPS_NLP_Style analysis.pdf",
    "N-Grams (word & character)": "TIPS_NLP_Ngram (word & character).pdf",
    "NLP Ngram and Word Co-Occurrence VIEWER": "TIPS_NLP_Ngram and Word Co-Occurrence VIEWER.pdf",
    "Google Ngram Viewer": "TIPS_NLP_Ngram Google Ngram Viewer.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
    "Things to do with words: Overall view": "TIPS_NLP_Things to do with words Overall view.pdf",
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
    "English Language Benchmarks": "TIPS_NLP_English Language Benchmarks.pdf",
}

TIPS_options = (
    "CoNLL Table",
    "Style analysis",
    "N-Grams (word & character)",
    "NLP Ngram and Word Co-Occurrence VIEWER",
    "Google Ngram Viewer",
    "Statistical measures",
    "Things to do with words: Overall view",
    "csv files - Problems & solutions",
    "English Language Benchmarks",
)


# add all the lines to the end to every special GUI
# change the last item (message displayed) of each line of the function y_multiplier_integer = help_buttons
# any special message (e.g., msg_anyFile stored in GUI_IO_util) will have to be prefixed by GUI_IO_util.

# change the value of the readMe_message
readMe_message = "These Python 3 scripts bring together the NLP Suite's SYNTACTIC analyses - the analysis of grammatical FORM and STRUCTURE (as opposed to MEANING, handled by the Semantic analysis GUI).\n\nYou can: parse your corpus with Stanford CoreNLP, Stanza, or spaCy to produce a CoNLL table - each token tagged with its part of speech (POSTAG), dependency relation (DEPREL), lemma, and named entity (Parsers & annotators); analyze that CoNLL table for POS and dependency-relation distributions, clause structure, and noun/verb/adjective/adverb/function-word statistics (CoNLL table analyzer); extract Subject-Verb-Object triplets - who did what to whom - via dependency parsing, optionally with Semantic Role Labelling (SVO); measure sentence length, complexity and readability and visualize sentence structure as a dependency tree (Sentence structure); and profile writing style (Style analysis).\n\nUnder 'Open another tool' you can also open Corpus statistics, N-grams & Co-Occurrences, and the Corpus Profiler.\n\nMost syntactic analyses take a CoNLL table in input, produced by the Parsers & annotators GUI. Each button opens a dedicated GUI."


def readMe_command():
    GUI_IO_util.display_help_button_info("NLP Suite Help", readMe_message)


GUI_util.GUI_bottom(
    config_filename,
    config_input_output_numeric_options,
    y_multiplier_integer,
    readMe_command,
    videos_lookup,
    videos_options,
    TIPS_lookup,
    TIPS_options,
    IO_setup_display_brief,
    scriptName,
)


def activate_NLP_options(*args):
    global error, package_basics, package, language, language_var, language_list
    (
        error,
        package,
        parsers,
        package_basics,
        language,
        package_display_area_value_new,
        encoding_var,
        export_json_var,
        memory_var,
        document_length_var,
        limit_sentence_length_var,
    ) = config_util.read_NLP_package_language_config()
    language_var = language
    language_list = [language]


GUI_util.setup_menu.trace_add("write", activate_NLP_options)
activate_NLP_options()

if error:
    # the config could not be read (it is copied from lib/config_defaults when missing): open the setup window,
    # no warning dialog first (future-work, UI overhaul #9)
    print("The parser & language config could not be read: opening the Parser & language setup window.")
    run_script_util.run_script("NLP_setup_package_language_main.py")
    # this will display the correct hover-over info after the python call, in case options were changed
    (
        error,
        package,
        parsers,
        package_basics,
        language,
        package_display_area_value_new,
        encoding_var,
        export_json_var,
        memory_var,
        document_length_var,
        limit_sentence_length_var,
    ) = config_util.read_NLP_package_language_config()

title = ["NLP setup options"]
message = (
    "Some of the algorithms behind this GUI rely on a specific NLP package to carry out basic NLP functions (e.g., sentence splitting, tokenizing, lemmatizing) for a specific language your corpus is written in.\n\nYour selected corpus language is "
    + str(language)
    + ".\nYour selected NLP package for basic functions (e.g., sentence splitting, tokenizing, lemmatizing) is "
    + str(package_basics)
    + ".\n\nYou can always view your default selection saved in the config file NLP_default_package_language_config.csv by hovering over the Setup widget at the bottom of this GUI and change your default options by selecting Setup NLP package (parsers & annotators) and corpus language."
)
reminders_util.checkReminder(scriptName, title, message)

GUI_util.window.mainloop()
