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

import config_util
import GUI_IO_util
import reminders_util
import run_script_util
import syntactic_analysis_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    """Every tool here opens from its own button or the "Open another tool" menu, so Run stays grey
    (run_requirement). The WSD, SRL, document similarity and vocabulary code copied from Semantic analysis in July,
    which no tick reached, is gone (Cora, 10 Dec); those analyses stay in Semantic analysis and Style analysis."""
    script = syntactic_analysis_util.extra_GUI_script(extra_GUIs_menu_var.get())
    if script:
        run_script_util.run_script(script)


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


def clear(e):
    extra_GUIs_var.set(0)
    extra_GUIs_menu_var.set("")

    GUI_util.clear("Escape")


window.bind("<Escape>", clear)

# GUI CHANGES cut/paste special GUI widgets from GUI_util

extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()


P = GUI_IO_util.tool_parent(window)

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
