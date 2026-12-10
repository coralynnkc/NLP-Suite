# written by Roberto Franzosi October 2019, edited Spring 2020

import os

import GUI_IO_util
import GUI_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    """A hub runs nothing: its Run waits, saying "Open a tool above" (run_reason)."""


GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
GUI_label = "Graphical User Interface (GUI) for Searches (ALL)"
head, scriptName = os.path.split(os.path.basename(__file__))
IO_setup_display_brief = True
config_filename = ""

GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=480,  # height at brief display
    GUI_height_full=560,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display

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
config_input_output_numeric_options = [0, 0, 0, 0]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

TOOLS = [
    ("conll", "CoNLL table analyzer", "CoNLL_table_analyzer_main.py", "Search a CoNLL table by word, tag or relation"),
    ("file_manager", "File manager", "file_manager_main.py", "Search for files on your computer by name"),
    (
        "ngrams",
        "N-grams and co-occurrences",
        "NGrams_CoOccurrences_main.py",
        "Search word sequences and chart them over time",
    ),
    (
        "word_senses",
        "Semantic analysis (word senses)",
        "semantic_analysis_main.py",
        "The different meanings a word has in your corpus",
    ),
    ("word2vec", "Word embeddings", "word2vec_main.py", "How close words are in the semantic space"),
    ("wordnet", "WordNet, VerbNet, FrameNet", "semantic_aggregation_main.py", "Search words in WordNet's hierarchy"),
    ("by_word", "Words and collocations", "file_search_byWord_main.py", "Search txt files for words and collocations"),
    ("export", "Data manipulation", "data_manipulation_main.py", "Export a csv column to a csv or txt file"),
]

y_multiplier_integer = GUI_IO_util.hub_rows(window, y_multiplier_integer, TOOLS, "file_search_ALL")

# a hub runs nothing: Run waits, saying so, in place of a run() that printed "Exit" or warned


def run_reason():
    return "Open a tool above"


GUI_util.run_requirement = run_reason

videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {"No TIPS available": ""}
TIPS_options = "No TIPS available"


# add all the lines to the end to every special GUI
# change the last item (message displayed) of each line of the function y_multiplier_integer = help_buttons
# any special message (e.g., msg_anyFile stored in GUI_IO_util) will have to be prefixed by GUI_IO_util.

# change the value of the readMe_message
readMe_message = "The GUI allows you to access all the specialized searches available in the NLP Suite."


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

GUI_util.window.mainloop()
