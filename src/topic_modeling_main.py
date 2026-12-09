# command line tool for implementing gensim
# by Jack Hester
# code partly based on "https://www.machinelearningplus.com/nlp/topic-modeling-gensim-python/"
# OFFICIAL DOCUMENTATION https://pyldavis.readthedocs.io/en/latest/modules/API.html

# last updated 11/3/2019
# TODO: make GUI and save topics to a single text file separate from html
# WARNING: you may need to comment out matplotlib.use(...) especially if on windows

# TODO
# https://radimrehurek.com/gensim/models/ldamodel.html
# get_document_topics(bow, minimum_probability=None, minimum_phi_value=None, per_word_topics=False)
# Get the topic distribution for the given document.

# Parameters
# bow (corpus : list of (int, float)) – The document in BOW format.
# minimum_probability (float) – Topics with an assigned probability lower than this threshold will be discarded.
# minimum_phi_value (float) –
# If per_word_topics is True, this represents a lower bound on the term probabilities that are included.
# If set to None, a value of 1e-8 is used to prevent 0s.
# per_word_topics (bool) – If True, this function will also return two extra lists as explained in the “Returns” section.
# Returns
# list of (int, float) – Topic distribution for the whole document. Each element in the list is a pair of a topic’s id, and the probability that was assigned to it.
# list of (int, list of (int, float), optional – Most probable topics per word. Each element in the list is a pair of a word’s id, and a list of topics sorted by their relevance to this word. Only returned if per_word_topics was set to True.
# list of (int, list of float), optional – Phi relevance values, multiplied by the feature length, for each word-topic combination. Each element in the list is a pair of a word’s id and a list of the phi values between this word and each topic. Only returned if per_word_topics was set to True.

import sys

import GUI_util
import IO_libraries_util

# @@@
# if IO_libraries_util.install_all_Python_packages(GUI_util.window,"topic_modeling_main.py",['nltk','os','tkinter','multiprocessing','pandas','gensim','spacy','pyLDAvis','matplotlib','logging','IPython','bertopic'])==False:
#     sys.exit(0)

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window,
        "topic_modeling_main.py",
        ["nltk", "os", "tkinter", "multiprocessing", "pandas", "gensim", "spacy", "pyLDAvis", "matplotlib", "logging"],
    )
    == False
):
    sys.exit(0)

# necessary to avoid opening the GUI repeatedly
from multiprocessing import current_process
import os
import tkinter as tk
import tkinter.messagebox as mb

# python -m spacy download en_core_web_sm)
import GUI_IO_util
import GUI_theme_util as theme
import IO_files_util
import IO_internet_util
import reminders_util

# @@@
# import topic_modeling_bert_util

# RUN section ______________________________________________________________________________________________________________________________________________________

"""
# get CLAs of input dir and output file name
parser = argparse.ArgumentParser()
parser.add_argument("-i", "--inputDir", help="Directs the input to your text directory")
parser.add_argument("-o", "--outputFilename", help="Directs the output to a file name and path of your choice, MUST end in .html")
args = parser.parse_args()
"""


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    import topic_modeling_gensim_util
    import topic_modeling_mallet_util

    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    # what is typed, as a whole number of at least 2 (an IntVar's get() failed on anything else)
    num_topics = theme.step_value(num_topics_entry.get(), 0, low=2)
    num_topics_var.set(num_topics)
    BERT_var = globals()["BERT_var"].get()
    split_docs_var = globals()["split_docs_var"].get()
    MALLET_var = globals()["MALLET_var"].get()
    optimize_intervals_var = globals()["optimize_intervals_var"].get()
    Gensim_var = globals()["Gensim_var"].get()
    remove_stopwords_var = globals()["remove_stopwords_var"].get()
    lemmatize_var = globals()["lemmatize_var"].get()
    nounsOnly_var = globals()["nounsOnly_var"].get()

    if not BERT_var and not MALLET_var and not Gensim_var:
        mb.showwarning(
            title="Warning",
            message="There are no options selected.\n\nPlease, select one of the available options (BERTopic, MALLET or Gensim) and try again.",
        )
        return

    config_filename = GUI_util.config_filename_selected_config.get()

    filesToOpen = []

    if BERT_var:
        label = "BERTopic"
    if MALLET_var:
        label = "MALLET"
    if Gensim_var:
        label = "Gensim"

    if not IO_internet_util.check_internet_availability_warning(label + " Topic Modeling"):
        return

    if num_topics == 20:
        reminders_util.checkReminder(
            scriptName,
            reminders_util.title_options_topic_modelling_number_of_topics,
            reminders_util.message_topic_modelling_number_of_topics,
            True,
        )

    # create a subdirectory of the output directory
    outputDir = IO_files_util.make_output_subdirectory("", inputDir, outputDir, label="TM-" + label, silent=True)
    if outputDir == "":
        return
    if BERT_var:
        import topic_modeling_bert_util

        filesToOpen = topic_modeling_bert_util.run_BERTopic(inputDir, outputDir, openOutputFiles, split_docs_var)
    if MALLET_var:
        filesToOpen = topic_modeling_mallet_util.run_MALLET(
            inputDir, outputDir, openOutputFiles, chartPackage, dataTransformation, optimize_intervals_var, num_topics
        )
    if Gensim_var:
        filesToOpen = topic_modeling_gensim_util.run_Gensim(
            GUI_util.window,
            inputDir,
            outputDir,
            config_filename,
            num_topics,
            remove_stopwords_var,
            lemmatize_var,
            nounsOnly_var,
            openOutputFiles,
            chartPackage,
            dataTransformation,
        )

    if openOutputFiles:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)


GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=640,  # height at brief display
    GUI_height_full=680,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=1,  # to be added for full display
    increment=1,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Topic Modeling with BERTopic, MALLET and Gensim"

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
config_filename = "NLP_default_IO_config.csv"
config_input_output_numeric_options = [0, 1, 0, 1]

# necessary to avoid opening the GUI repeatedly
if current_process().name == "MainProcess":
    GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)
    window = GUI_util.window
    # config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
    # config_filename = GUI_util.config_filename
    inputFilename = GUI_util.inputFilename

    GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

    num_topics_var = tk.IntVar()
    BERT_var = tk.IntVar()
    split_docs_var = tk.IntVar()
    Gensim_var = tk.IntVar()
    MALLET_var = tk.IntVar()
    remove_stopwords_var = tk.IntVar()
    lemmatize_var = tk.IntVar()
    nounsOnly_var = tk.IntVar()
    optimize_intervals_var = tk.IntVar()

    num_topics_var.set(20)
    # the label and its number in one frame, so the grid keeps them together (1.6.58: the number sat in a column
    # past the longest tick, far from its label)
    num_topics_row = theme.row_frame(GUI_IO_util.tool_parent(window))
    num_topics_lb = theme.label(num_topics_row, "Number of topics")
    num_topics_lb.pack(side="left", padx=(0, 10))
    num_topics_entry = theme.stepper(num_topics_row, num_topics_var, low=2)
    num_topics_entry.pack(side="left")
    # place widget with hover-over info
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.labels_x_coordinate,
        y_multiplier_integer,
        num_topics_row,
        False,
        False,
        True,
        False,
        90,
        GUI_IO_util.labels_x_coordinate,
        "Enter the number of topics to be used. Try different number of topics for better results (e.g., 70, 5).",
    )
    BERT_var.set(0)
    BERT_checkbox = theme.checkbox(
        GUI_IO_util.tool_parent(window),
        "Topic modeling (via BERTopic)",
        BERT_var,
        command=lambda: activate_options(),  # noqa: PLW0108 (activate_options is defined later)
    )
    # place widget with hover-over info
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.labels_x_coordinate,
        y_multiplier_integer,
        BERT_checkbox,
        False,
        False,
        True,
        False,
        90,
        GUI_IO_util.labels_x_coordinate,
        "Tick/untick the checkbox to run the BERtopic LLM (Large Language Model) topic modeling.\nBERTopic was developed by Maarten Grootendorst in 2022.\nBERTopic is based on BERT, released by Google in October 2018.",
    )
    split_docs_var.set(0)
    split_docs_checkbox = theme.checkbox(
        GUI_IO_util.tool_parent(window),
        "Split documents into sentences (recommended for datasets consisting of a small number of long documents)",
        split_docs_var,
        command=lambda: activate_options(),  # noqa: PLW0108 (activate_options is defined later)
    )
    # place widget with hover-over info
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, GUI_IO_util.labels_x_indented_coordinate, y_multiplier_integer, split_docs_checkbox
    )

    MALLET_var.set(0)
    MALLET_checkbox = theme.checkbox(
        GUI_IO_util.tool_parent(window),
        "Topic modeling (via MALLET)",
        MALLET_var,
        command=lambda: activate_options(),  # noqa: PLW0108 (activate_options is defined later)
    )
    # place widget with hover-over info
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.labels_x_coordinate,
        y_multiplier_integer,
        MALLET_checkbox,
        False,
        False,
        True,
        False,
        90,
        GUI_IO_util.labels_x_coordinate,
        "Tick/untick the checkbox to run the java-based MALLET LDA (Latent Dirichlet Allocation) topic modeling algorithm, first released in 2002.\nMALLET was developed by Andrew McCallum of the University of Massachusetts Amherst.\nMALLET does not come with any visual displays of its own.",
    )

    optimize_intervals_var.set(1)
    optimize_intervals_checkbox = theme.checkbox(
        GUI_IO_util.tool_parent(window),
        "Optimize topic intervals",
        optimize_intervals_var,
    )
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, GUI_IO_util.labels_x_indented_coordinate, y_multiplier_integer, optimize_intervals_checkbox
    )

    Gensim_var.set(0)
    Gensim_checkbox = theme.checkbox(
        GUI_IO_util.tool_parent(window),
        "Topic modeling (via Gensim)",
        Gensim_var,
        command=lambda: activate_options(),  # noqa: PLW0108 (activate_options is defined later)
    )
    # place widget with hover-over info
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window,
        GUI_IO_util.labels_x_coordinate,
        y_multiplier_integer,
        Gensim_checkbox,
        False,
        False,
        True,
        False,
        90,
        GUI_IO_util.labels_x_coordinate,
        "Tick/untick the checkbox to run the Gensim LDA (Latent Dirichlet Allocation) topic modeling algorithm.\nGensim runs its own LDA (not MALLET) and displays the results in interactive visuals.",
    )
    remove_stopwords_var.set(1)
    remove_stopwords_checkbox = theme.checkbox(
        GUI_IO_util.tool_parent(window),
        "Remove stopwords",
        remove_stopwords_var,
    )
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, GUI_IO_util.labels_x_indented_coordinate, y_multiplier_integer, remove_stopwords_checkbox
    )

    lemmatize_var.set(1)
    lemmatize_checkbox = theme.checkbox(
        GUI_IO_util.tool_parent(window),
        "Lemmatize words (Nouns, verbs, adverbs, adjectives)",
        lemmatize_var,
    )
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, GUI_IO_util.labels_x_indented_coordinate, y_multiplier_integer, lemmatize_checkbox
    )

    nounsOnly_var.set(0)
    nounsOnly_checkbox = theme.checkbox(
        GUI_IO_util.tool_parent(window),
        "Use nouns only (lemmatized)",
        nounsOnly_var,
    )
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, GUI_IO_util.labels_x_indented_coordinate, y_multiplier_integer, nounsOnly_checkbox
    )

    def nothing_ticked():
        """Why Run waits (GUI_util.run_requirement), or "" once a topic model is ticked."""
        return "" if BERT_var.get() or MALLET_var.get() or Gensim_var.get() else "Tick a topic model"

    GUI_util.run_requirement = nothing_ticked

    def activate_options():
        # BERTopic finds its own number of topics
        num_topics_entry.configure(state="disabled" if BERT_var.get() else "normal")
        if BERT_var.get():
            BERT_checkbox.configure(state="normal")
            MALLET_checkbox.configure(state="disabled")
            optimize_intervals_checkbox.configure(state="disabled")
            Gensim_checkbox.configure(state="disabled")
            remove_stopwords_checkbox.configure(state="disabled")
            lemmatize_checkbox.configure(state="disabled")
            nounsOnly_checkbox.configure(state="disabled")
        elif MALLET_var.get():
            MALLET_checkbox.configure(state="normal")
            optimize_intervals_checkbox.configure(state="normal")
            Gensim_checkbox.configure(state="disabled")
            remove_stopwords_checkbox.configure(state="disabled")
            lemmatize_checkbox.configure(state="disabled")
            nounsOnly_checkbox.configure(state="disabled")
            BERT_checkbox.configure(state="disabled")
        elif Gensim_var.get():
            Gensim_checkbox.configure(state="normal")
            remove_stopwords_checkbox.configure(state="normal")
            lemmatize_checkbox.configure(state="normal")
            nounsOnly_checkbox.configure(state="normal")
            MALLET_checkbox.configure(state="disabled")
            optimize_intervals_checkbox.configure(state="disabled")
            BERT_checkbox.configure(state="disabled")
        else:
            MALLET_checkbox.configure(state="normal")
            optimize_intervals_checkbox.configure(state="normal")
            Gensim_checkbox.configure(state="normal")
            remove_stopwords_checkbox.configure(state="normal")
            lemmatize_checkbox.configure(state="normal")
            nounsOnly_checkbox.configure(state="normal")
            BERT_checkbox.configure(state="normal")

    videos_lookup = {"No videos available": ""}
    videos_options = "No videos available"

    TIPS_lookup = {
        "Topic modeling": "TIPS_NLP_Topic modeling.pdf",
        "Topic modeling in Gensim": "TIPS_NLP_Topic modeling Gensim.pdf",
        "Topic modeling in MALLET": "TIPS_NLP_Topic modeling MALLET.pdf",
        "Topic modeling and corpus size": "TIPS_NLP_Topic modeling and corpus size.pdf",
        "Lemmas & stopwords": "TIPS_NLP_NLP Basic language.pdf",
        "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
        "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
        "Stopwords": "TIPS_NLP_Stopwords.pdf",
    }
    TIPS_options = (
        "Topic modeling",
        "Topic modeling in Gensim",
        "Topic modeling in MALLET",
        "Topic modeling and corpus size",
        "Lemmas & stopwords",
        "csv files - Problems & solutions",
        "Statistical measures",
        "Stopwords",
    )

    # add all the lines to the end to every special GUI
    # change the last item (message displayed) of each line of the function y_multiplier_integer = help_buttons
    # any special message (e.g., msg_anyFile stored in GUI_IO_util) will have to be prefixed by GUI_IO_util.
    def help_buttons(window, help_button_x_coordinate, y_multiplier_integer):
        if not IO_setup_display_brief:
            y_multiplier_integer = GUI_IO_util.place_help_button(
                window, help_button_x_coordinate, y_multiplier_integer, "NLP Suite Help", GUI_IO_util.msg_corpusData
            )
            y_multiplier_integer = GUI_IO_util.place_help_button(
                window,
                help_button_x_coordinate,
                y_multiplier_integer,
                "NLP Suite Help",
                GUI_IO_util.msg_outputDirectory,
            )
        else:
            y_multiplier_integer = GUI_IO_util.place_help_button(
                window, help_button_x_coordinate, y_multiplier_integer, "NLP Suite Help", GUI_IO_util.msg_IO_setup
            )

        y_multiplier_integer = GUI_IO_util.place_help_button(
            window,
            help_button_x_coordinate,
            y_multiplier_integer,
            "NLP Suite Help",
            "Please, enter the number of topics to be used (recommended default = 20).\n\nVarying the number of topics may provide better results.",
        )
        y_multiplier_integer = GUI_IO_util.place_help_button(
            window,
            help_button_x_coordinate,
            y_multiplier_integer,
            "NLP Suite Help",
            "Please, tick the checkbox if you wish to run BERtopic LLM (Large Language Model) topic modeling.\nBERTopic was developed by Maarten Grootendorst in 2022.\n\nBERTopic is based on BERT released by Google in October 2018.",
        )
        y_multiplier_integer = GUI_IO_util.place_help_button(
            window,
            help_button_x_coordinate,
            y_multiplier_integer,
            "NLP Suite Help",
            "Please, tick the checkbox to split long documents to improve the effiency of BERtopic topic modeling algorithms.",
        )
        y_multiplier_integer = GUI_IO_util.place_help_button(
            window,
            help_button_x_coordinate,
            y_multiplier_integer,
            "NLP Suite Help",
            "Please, tick the checkbox if you wish to run the java-based MALLET LDA (Latent Dirichlet Allocation) topic modeling algorithm, first released in 2002.\n\nMALLET was developed by Andrew McCallum, of the University of Massachusetts Amherst.",
        )
        y_multiplier_integer = GUI_IO_util.place_help_button(
            window,
            help_button_x_coordinate,
            y_multiplier_integer,
            "NLP Suite Help",
            "Please, tick the checkbox if you do NOT wish to optimize intervals.\n\n"
            "Optimization, however, seems to lead to better reults "
            "(https://programminghistorian.org/lessons/topic-modeling-and-mallet).",
        )
        y_multiplier_integer = GUI_IO_util.place_help_button(
            window,
            help_button_x_coordinate,
            y_multiplier_integer,
            "NLP Suite Help",
            "Please, tick the checkbox if you wish to run Gensim LDA (Latent Dirichlet Allocation) topic modeling algorithm.\nGensim runs its own LDA (not MALLET) and displays the results in interactive visuals.",
        )
        y_multiplier_integer = GUI_IO_util.place_help_button(
            window,
            help_button_x_coordinate,
            y_multiplier_integer,
            "NLP Suite Help",
            "Please, tick the checkbox if you wish to run Gensim LDA topic modeling removing stopwords first.\n\nRemoving stopwords may provide better results.",
        )
        y_multiplier_integer = GUI_IO_util.place_help_button(
            window,
            help_button_x_coordinate,
            y_multiplier_integer,
            "NLP Suite Help",
            "Please, tick the checkbox if you wish to run Gensim LDA topic modeling using lemmatized words. Nouns, verbs, adjectives, and advervbs will be lemmatized.\n\nLemmatizing words may provide better results.",
        )
        y_multiplier_integer = GUI_IO_util.place_help_button(
            window,
            help_button_x_coordinate,
            y_multiplier_integer,
            "NLP Suite Help",
            "Please, tick the checkbox if you wish to run Gensim LDA topic modeling using lemmatized nouns only.\n\nFocusing on nouns only may provide better results.\n\nhttps://msaxton.github.io/topic-model-best-practices/compare_noun_and_regular.html\n\nMartin, Fiona and Mark Johnson. 2015. “More Efficient Topic Modelling Through a Noun Only Approach.” Proceedings of the Australasian Language Technology Association Workshop, pp. 111−115.",
        )
        y_multiplier_integer = GUI_IO_util.place_help_button(
            window, help_button_x_coordinate, y_multiplier_integer, "NLP Suite Help", GUI_IO_util.msg_openOutputFiles
        )
        return y_multiplier_integer - 1

    y_multiplier_integer = help_buttons(window, GUI_IO_util.help_button_x_coordinate, 0)

    # change the value of the readMe_message
    readMe_message = "This Python 3 script analyzes a set of documents for topic modeling with BERTopic, MALLET or Gensim.\n\nIn INPUT the script expects a set of text files stored in a directory.\n\nIn OUTPUT, the script creates an html file with graphical displays of topic information.\n\nGensim topic modelling requires internet connection to run."
    readMe_command = lambda: GUI_IO_util.display_help_button_info("NLP Suite Help", readMe_message)
    # each method's options show only while it is ticked (1.6.58, the pilot's rule)
    GUI_IO_util.show_when(BERT_var.get, [BERT_var], split_docs_checkbox)
    GUI_IO_util.show_when(MALLET_var.get, [MALLET_var], optimize_intervals_checkbox)
    GUI_IO_util.show_when(Gensim_var.get, [Gensim_var], remove_stopwords_checkbox, lemmatize_checkbox)
    # nouns only works on the lemmas: unlemmatized, it was ignored (topic_modeling_gensim_util)
    GUI_IO_util.show_when(
        lambda: Gensim_var.get() and lemmatize_var.get(), [Gensim_var, lemmatize_var], nounsOnly_checkbox
    )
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

    reminders_util.checkReminder(
        scriptName,
        reminders_util.title_options_English_language_Gensim,
        reminders_util.message_English_language_Gensim,
        True,
    )

    GUI_util.window.mainloop()
