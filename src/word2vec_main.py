import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "word2vec_main.py", ["os", "tkinter", "gensim", "spacy"]
    )
    == False
):
    sys.exit(0)

import os
import tkinter as tk
import tkinter.messagebox as mb

import config_util
import embedding_model_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_files_util
import reminders_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    remove_stopwords_var = globals()["remove_stopwords_var"].get()
    lemmatize_var = globals()["lemmatize_var"].get()
    WSI_var = globals()["WSI_var"].get()
    BERT_var = globals()["BERT_var"].get()
    Gensim_var = globals()["Gensim_var"].get()
    sg_menu_var = globals()["sg_menu_var"].get()
    vector_size_var = theme.step_value(
        vector_size_entry.get(), 0, low=1
    )  # an IntVar failed on anything typed but a number
    window_var = theme.step_value(window_size_entry.get(), 0, low=1)  # an IntVar failed on anything typed but a number
    min_count_var = theme.step_value(min_count_entry.get(), 0, low=1)  # an IntVar failed on anything typed but a number
    vis_menu_var = globals()["vis_menu_var"].get()
    dim_menu_var = globals()["dim_menu_var"].get()
    compute_distances_var = globals()["compute_distances_var"].get()
    top_words_var = theme.step_value(top_words_entry.get(), 0, low=2)  # an IntVar failed on anything typed but a number
    keywords_var = globals()["keywords_var"].get()

    config_filename = GUI_util.config_filename_selected_config.get()

    import word2vec_distances_util

    if search_distances_var.get():
        # a previously computed distance file: search it for the keywords, no Word2Vec run (#1535, #1536)
        filesToOpen = word2vec_distances_util.search_distance_file(
            word_distance_file_var.get(), keywords_var, outputDir
        )
        if openOutputFiles and filesToOpen:
            IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir)
        return

    message = word2vec_distances_util.run_requirements_message(BERT_var, Gensim_var, WSI_var, compute_distances_var)
    if message:
        mb.showwarning(title="Warning", message=message)
        return

    filesToOpen = []

    if "Do not" not in vis_menu_var:  # at RUN, when there will be a plot (it was shown when the GUI opened)
        reminders_util.checkReminder(
            scriptName, reminders_util.title_options_Word2Vec, reminders_util.message_Word2Vec, True
        )

    # create a subdirectory of the output directory; should create a subdir with increasing number to avoid writing ver
    label = ""
    if BERT_var:
        label = "Word2Vec_BERT"
    if Gensim_var:
        label = "Word2Vec_Gensim"
    if WSI_var:
        label = "WSI"
    Word2Vec_Dir = IO_files_util.make_output_subdirectory(inputFilename, inputDir, outputDir, label=label, silent=True)
    if Word2Vec_Dir == "":
        return

    ## if statements for any requirements
    if BERT_var:
        reminders_util.checkReminder(
            scriptName,
            reminders_util.title_options_BERT_Word2Vec_timing,
            reminders_util.message_BERT_Word2Vec_timing,
            True,
        )
        import BERT_util

        BERT_output = BERT_util.word_embeddings_BERT(
            GUI_util.window,
            inputFilename,
            inputDir,
            Word2Vec_Dir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            vis_menu_var,
            dim_menu_var,
            compute_distances_var,
            top_words_var,
            keywords_var,
            lemmatize_var,
            remove_stopwords_var,
            config_filename,
        )
        filesToOpen.append(BERT_output)

    if Gensim_var:
        reminders_util.checkReminder(
            scriptName,
            reminders_util.title_options_Gensim_Word2Vec_timing,
            reminders_util.message_Gensim_Word2Vec_timing,
            True,
        )
        # if vis_menu_var == 'Plot word vectors' and keywords_var == '':
        #     mb.showwarning(title='Missing keywords',message='The algorithm requires a comma-separated list of case-sensitive keywords taken from the corpus to be used as a Word2Vec run.\n\nPlease, enter the keywords and try again.')
        #     return
        import word2vec_Gensim_util

        filesToOpen = word2vec_Gensim_util.run_Gensim_word2vec(
            inputFilename,
            inputDir,
            Word2Vec_Dir,
            config_filename,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            remove_stopwords_var,
            lemmatize_var,
            keywords_var,
            compute_distances_var,
            top_words_var,
            sg_menu_var,
            vector_size_var,
            window_var,
            min_count_var,
            vis_menu_var,
            dim_menu_var,
        )

    if openOutputFiles == True:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, Word2Vec_Dir, scriptName)


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=600,  # height at brief display
    GUI_height_full=680,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Word2Vec/Word embeddings with BERT & Gensim"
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

# config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
# config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename
input_main_dir_path = GUI_util.input_main_dir_path
outputDir = GUI_util.output_dir_path

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)


remove_stopwords_var = tk.IntVar()
lemmatize_var = tk.IntVar()

WSI_var = tk.IntVar()
BERT_var = tk.IntVar()
Gensim_var = tk.IntVar()
compute_distances_var = tk.IntVar()
top_words_var = tk.IntVar()

method_var = tk.StringVar()
search_distances_var = tk.IntVar()
sg_menu_var = tk.StringVar()
vector_size_var = tk.IntVar()
window_var = tk.IntVar()
min_count_var = tk.IntVar()
vis_menu_var = tk.StringVar()
dim_menu_var = tk.StringVar()
keywords_var = tk.StringVar()
word_distance_var = tk.StringVar()  # word-distance
word_distance_file_var = tk.StringVar()  # word-distance csv file

METHOD_BERT = "BERT"
METHOD_GENSIM = "Gensim Word2Vec"


def clear(e):
    search_distances_var.set(0)
    word_distance_file_var.set("")
    method_var.set("")
    remove_stopwords_var.set(1)
    lemmatize_var.set(1)
    vis_menu_var.set("Do not plot word vectors")
    sg_menu_var.set("Skip-Gram")
    vector_size_var.set(100)
    window_var.set(5)
    min_count_var.set(5)
    compute_distances_var.set(1)
    top_words_var.set(200)
    keywords_var.set("")
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)

# searching an earlier run's distances is its own tick, first, and hides the training options below while it is
# ticked: a chosen distance file used to switch the window to that search silently (batch 2 review question 6)
search_distances_var.set(0)
search_distances_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window), "Search the distances of an earlier run", search_distances_var
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    search_distances_checkbox,
    row_help="Tick the checkbox to search a word-distance csv file computed by an earlier run "
    "(..._Cos_Similarity.csv or ..._Euclidean_dist.csv) for the Keywords below, closest pairs first, "
    "without running BERT or Word2Vec again.",
)


def get_word_distance_file(window, title, fileType):
    word_distance_filePath = tk.filedialog.askopenfilename(title=title, initialdir=outputDir.get(), filetypes=fileType)
    if len(word_distance_filePath) > 0:
        word_distance_file_var.set(word_distance_filePath)


distance_file_row = theme.row_frame(GUI_IO_util.tool_parent(window))
word_distance_button = theme.button(
    distance_file_row,
    "Select distance file",
    command=lambda: get_word_distance_file(window, "Select INPUT distance file", [("distance files", "*.csv")]),
)
word_distance_button.pack(side="left", padx=(0, 10))
word_distance_file = theme.file_field(distance_file_row, word_distance_file_var)
word_distance_file.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    distance_file_row,
    row_help="Select the word-distance csv file of an earlier run. Its name shows beside the button; point at it "
    "for the whole path, and its ↗ opens it.",
)

# one Method menu in place of two ticks that excluded one another (batch 2 review question 4); it sets BERT_var and
# Gensim_var, which run() reads
method_row = theme.row_frame(GUI_IO_util.tool_parent(window))
theme.label(method_row, "Method").pack(side="left", padx=(0, 10))
method_menu = theme.menu_button(method_row, [METHOD_BERT, METHOD_GENSIM], method_var)
method_menu.pack(side="left", padx=(0, 12))
# what BERT encodes with, and "English only" when the corpus language is not English and the model is
method_note = theme.label(method_row, "", muted=True, size=12)
method_note.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    method_row,
    row_help="BERT encodes each distinct word of your corpus ON ITS OWN, as a one-word sentence, with the "
    "Embedding model chosen in Setup > Parser and language (all-distilroberta-v1, English, unless you chose "
    "another): the vector of 'bank' is the same whatever your corpus and however your corpus uses the word. Your "
    "corpus decides only WHICH words get a vector, not where they sit (GitHub issue #1671). With an English model, "
    "BERT is greyed for a corpus in another language: choose a 50+ language model in Setup for it.\n\n"
    "Gensim Word2Vec (Tomas Mikolov and his team at Google, 2013) is trained on your corpus, so its vectors "
    "describe how YOUR corpus uses each word. Comparing the two compares general language with your corpus.",
)


def method_chosen(*_):
    BERT_var.set(1 if method_var.get() == METHOD_BERT else 0)
    Gensim_var.set(1 if method_var.get() == METHOD_GENSIM else 0)


method_var.trace_add("write", method_chosen)


def bert_blocked():
    """Whether BERT is greyed: an English-only Embedding model on a corpus in another language (question 7)."""
    try:
        language = config_util.read_NLP_package_language_config()[4]
    except Exception:  # noqa: BLE001 (an unreadable setting: Run says so)
        return False
    return embedding_model_util.blocked_for_language(language, embedding_model_util.model_for("word embeddings"))


def language_fit(_event=None):
    """Grey BERT in the Method menu, and say why, when bert_blocked(); asked again when the window gets the focus
    back, as after the Parser and language setup closes."""
    blocked = bert_blocked()
    try:
        method_menu.menu.entryconfigure(0, state="disabled" if blocked else "normal")
        model = embedding_model_util.model_for("word embeddings").split("/")[-1]
        if blocked:
            method_note.configure(text="BERT: English only (" + model + ")")
        elif method_var.get() == METHOD_BERT:
            method_note.configure(text="with " + model)
        else:
            method_note.configure(text="")
    except tk.TclError:
        return  # the window was closed
    if blocked and method_var.get() == METHOD_BERT:
        method_var.set("")


method_var.trace_add("write", lambda *_: language_fit())
window.bind("<FocusIn>", language_fit, add="+")

## option for Gensim model architecture
sg_row = theme.row_frame(GUI_IO_util.tool_parent(window))
sg_lb = theme.label(sg_row, "Training model architecture")
sg_lb.pack(side="left", padx=(0, 10))
sg_menu_var.set("Skip-Gram")
sg_menu = theme.menu_button(sg_row, ["Skip-Gram", "CBOW"], sg_menu_var)
sg_menu.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    sg_row,
    row_help="The model architecture for training Word2Vec: Skip-Gram or CBOW (Continuous Bag of Words).\n\n"
    "According to Mikolov et al. (2013), Skip-Gram works well with small datasets and better represents less "
    "frequent words; CBOW trains faster and better represents more frequent words.\n\nMikolov, Tomas, Kai Chen, Greg "
    "Corrado, and Jeffrey Dean. 2013. 'Efficient Estimation of Word Representations in Vector Space' arXiv:1301.3781.",
)

## Gensim's vector size, window size and minimum count: whole numbers with ▲ ▼, in one frame
sizes_row = theme.row_frame(GUI_IO_util.tool_parent(window))
vector_size_var.set(100)
window_var.set(5)
min_count_var.set(5)
size_entries = []
for _text, _var in (("Vector size", vector_size_var), ("Window size", window_var), ("Minimum count", min_count_var)):
    theme.label(sizes_row, _text).pack(side="left", padx=(0, 8))
    _entry = theme.stepper(sizes_row, _var, low=1)
    _entry.pack(side="left", padx=(0, 24))
    size_entries.append(_entry)
vector_size_entry, window_size_entry, min_count_entry = size_entries
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    sizes_row,
    row_help="'Vector size' is the number of dimensions of the word vectors: up to 100-300 for a large corpus "
    "(billions of tokens); more dimensions generally give better results.\n\n'Window size' is the largest distance "
    "between the current and the predicted word within a sentence: how many words before and after it.\n\n"
    "'Minimum count' is the frequency threshold: words less frequent are ignored.",
)

## stopwords and Lemmatization, one frame so Lemmatize sits beside it
stopwords_row = theme.row_frame(GUI_IO_util.tool_parent(window))
remove_stopwords_var.set(1)
remove_stopwords_checkbox = theme.checkbox(stopwords_row, "Remove stopwords & punctuation", remove_stopwords_var)
remove_stopwords_checkbox.pack(side="left", padx=(0, 24))
lemmatize_var.set(1)
lemmatize_checkbox = theme.checkbox(stopwords_row, "Lemmatize", lemmatize_var)
lemmatize_checkbox.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    stopwords_row,
    row_help="Tick 'Remove stopwords & punctuation' to leave out determiners, personal and possessive pronouns, "
    "auxiliaries and the like.\nTick 'Lemmatize' to use lemmas: the singular of nouns (ox for oxen, child for "
    "children) and the infinitive of verbs (go for going, went, goes).",
)

# the plot menu and its 2D/3D in one frame; 2D/3D shows only when there is a plot. No plot by default, and no
# "are you sure" popup on Run: the ⓘ says what a plot costs (batch 2 review question 5)
vis_row = theme.row_frame(GUI_IO_util.tool_parent(window))
theme.label(vis_row, "Visualization").pack(side="left", padx=(0, 10))
vis_menu_var.set("Do not plot word vectors")
vis_menu = theme.menu_button(vis_row, ["Do not plot word vectors", "Plot word vectors"], vis_menu_var)
vis_menu.pack(side="left", padx=(0, 10))
dim_menu_var.set("")
dim_menu = theme.menu_button(vis_row, ["2D", "3D"], dim_menu_var)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    vis_row,
    row_help="Plot the word vectors in 2 or 3 dimensions (t-SNE), in an interactive html file.\n\nDepending upon the "
    "number of words in your corpus, a plot is computationally VERY demanding: it can take many hours on a standard "
    "laptop, particularly with BERT. Compressing an n-dimensional space into 2 or 3 dimensions can also mislead: "
    "cosine similarities are a better guide.",
)


def activate_plot_options(*args):
    if "Do not" not in vis_menu_var.get():
        if not dim_menu_var.get():
            dim_menu_var.set("2D")
        if not dim_menu.winfo_manager():
            dim_menu.pack(side="left")
    else:
        dim_menu_var.set("")
        dim_menu.pack_forget()


vis_menu_var.trace_add("write", activate_plot_options)

compute_distances_var.set(1)
distances_row = theme.row_frame(GUI_IO_util.tool_parent(window))
compute_distances_checkbox = theme.checkbox(distances_row, "Compute word distances", compute_distances_var)
compute_distances_checkbox.pack(side="left", padx=(0, 24))
# a short label (batch 2 review question 6): the long one set the window's width
top_words_lb = theme.label(distances_row, "Top words for distances")
top_words_lb.pack(side="left", padx=(0, 10))
top_words_var.set(200)
top_words_entry = theme.stepper(distances_row, top_words_var, low=2)
top_words_entry.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    distances_row,
    row_help="Tick 'Compute word distances' to compute the Euclidean distances (in the 2-dimensional plot and in the "
    "n-dimensional space) and the cosine similarity between pairs of the top words: VERY useful to locate words in a "
    "semantic space, but slow for many words. Untick it and only the cosine similarities are computed.\n\n"
    "'Top words for distances' is how many of the corpus's most frequent words are paired: the more words, the longer "
    "it takes.\n\nCosine similarity varies between 0 (words far apart in the semantic space) and 1 (words close).",
)

keywords_var.set("")
keywords_row = theme.row_frame(GUI_IO_util.tool_parent(window))
keywords_lb = theme.label(keywords_row, "Keywords")
keywords_lb.pack(side="left", padx=(0, 10))
keywords_entry = tk.Entry(keywords_row, textvariable=keywords_var, width=GUI_IO_util.widget_width_short)
keywords_entry.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    keywords_row,
    row_help="Enter comma-separated, case-sensitive keywords to focus on: their distances and cosine similarities "
    "with every other word. The words MUST be in the file(s) being analyzed, as lemma or as the original word; "
    "words not present are skipped.",
)

videos_lookup = {"Word2Vec": "https://www.youtube.com/watch?v=Yjj50_l9sd8"}
videos_options = "Word2Vec"

TIPS_lookup = {
    "Lemmas & stopwords": "TIPS_NLP_NLP Basic language.pdf",
    "Word embeddings with BERT": "TIPS_NLP_BERT word embeddings.pdf",
    "Word Sense Induction (WSI) (via BERT & K-means)": "TIPS_NLP_Word Sense Induction (WSI).pdf",
    "Word Sense Disambiguation (WSD) (via CoNLL & WordNet)": "TIPS_NLP_Word Sense Disambiguation (WSD).pdf",
    "Word2Vec with Gensim": "TIPS_NLP_Word2Vec.pdf",
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
    "Statistical measures": "TIPS_NLP_Statistical measures.pdf",
    "Stopwords": "TIPS_NLP_Stopwords.pdf",
}

TIPS_options = (
    "Lemmas & stopwords",
    "Word embeddings with BERT",
    "Word Sense Induction (WSI) (via BERT & K-means)",
    "Word Sense Disambiguation (WSD) (via CoNLL & WordNet)",
    "Word2Vec with Gensim",
    "csv files - Problems & solutions",
    "Statistical measures",
    "Stopwords",
)


error = False


def changed_filename(tracedInputFile):
    # a new INPUT keeps the options chosen (batch 2 review question 5): only Escape resets them
    global error
    error = os.path.isfile(tracedInputFile) and not tracedInputFile.endswith((".csv", ".txt"))


GUI_util.inputFilename.trace_add("write", lambda x, y, z: changed_filename(GUI_util.inputFilename.get()))

# change the value of the readMe_message
readMe_message = "This Python 3 script analyzes a set of documents for Gensim Word2Vec word embeddings (trained on your corpus) or BERT word embeddings (each word encoded on its own by a model pretrained on general English; see the BERT help).\n\nIn INPUT the algorithms expect either a single txt file or a set of txt files in a directory or a csv file containing each word, their n-dimensional vectors, sentence, document, the output of a previous Word2Vec run with txt file(s) in input.\n\nIn OUTPUT, the algorithms display the multi-dimensional output vectors in an html interactive file in either a 2- or 3-dimensional space. To facilitate the search for words in the vsual output, the algorithms also produce a csv file with the Eucledian distances of every word with every other word for the 10 most-frequent words."
readMe_command = lambda: GUI_IO_util.display_help_button_info("NLP Suite Help", readMe_message)
# only what applies shows (1.6.58, the pilot's rule): the search's file while searching, the training options
# while not, and Gensim's own settings only for Gensim
GUI_IO_util.show_when(search_distances_var.get, [search_distances_var], distance_file_row)
GUI_IO_util.show_when(
    lambda: not search_distances_var.get(),
    [search_distances_var],
    method_row,
    stopwords_row,
    vis_row,
    distances_row,
)
GUI_IO_util.show_when(
    lambda: not search_distances_var.get() and method_var.get() == METHOD_GENSIM,
    [search_distances_var, method_var],
    sg_row,
    sizes_row,
)


def run_reason():
    """Why Run waits (GUI_util.run_requirement), or "" when it can start."""
    if search_distances_var.get():
        return "" if word_distance_file_var.get() else "Select a distance file"
    if not method_var.get():
        return "Choose a method"
    return ""


GUI_util.run_requirement = run_reason
language_fit()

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
    reminders_util.title_options_Word2Vec_eucledian_distance,
    reminders_util.message_Word2Vec_eucledian_distance,
    True,
)

if error:
    mb.showwarning(
        title="Warning",
        message="The Word2Vec algorithms expect in input either a txt file/directory of txt files or a csv file of previosuly computed Euclidean distances.",
    )
GUI_util.window.mainloop()
