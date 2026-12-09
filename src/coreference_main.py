# written by Roberto Franzosi October 2021

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "coreference_main", ["subprocess", "os", "tkinter", "csv"]
    )
    == False
):
    sys.exit(0)

import os
import tkinter as tk
import tkinter.messagebox as mb

import config_util
import file_splitter_merged_txt_util

# to install stanfordnlp, first install
#   pip3 install torch===1.4.0 torchvision===0.5.0 -f https://download.pytorch.org/whl/torch_stable.html
#   pip3 install stanfordnlp
# import stanfordnlp
import GUI_IO_util
import GUI_theme_util as theme
import GUI_util
import IO_files_util
import reminders_util
import run_script_util

# RUN section ______________________________________________________________________________________________________________________________________________________

files_to_open = []


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    import Stanford_CoreNLP_coreference_util
    import Stanza_util

    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    # an earlier run's file is split or edited on its own, without resolving the corpus again (1.6.58)
    earlier_file = earlier_file_var.get()
    Coref = "" if earlier_file else CoRef_var.get()
    Manual_Coref_var = 0 if earlier_file else manual_Coref_var.get()
    split_coreferenced_files_var = earlier_file and globals()["split_coreferenced_files_var"].get()
    continue_manual_Coref_var = earlier_file and globals()["continue_manual_Coref_var"].get()
    corefed_txt_file = corefed_txt_file_var.get()

    config_filename = GUI_util.config_filename_selected_config.get()

    # pull the widget names from the GUI since the scripts change the IO values
    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()

    outputCorefedDir = ""

    filesToOpen = []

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

    filename_embeds_date_var, date_format_var, items_separator_var, date_position_var, config_file_exists = (
        config_util.get_date_options(config_filename, config_input_output_numeric_options)
    )
    extract_date_from_text_var = 0

    if package_display_area_value == "":
        mb.showwarning(
            title="No setup for NLP package and language",
            message="The default NLP package and language has not been setup.\n\nPlease, use the Setup dropdown menu at the bottom of this GUI, select 'Setup NLP package (parsers & annotators) and corpus language' and try again.",
        )
        return

    inputFileBase = ""
    inputDirBase = ""

    if (not Coref or Coref == "") and split_coreferenced_files_var == False and continue_manual_Coref_var == False:
        mb.showerror(
            title="Missing required information",
            message="No options have been selected.\n\nPlease, tick one of the available options and try again.",
        )
        return False

    # CoRef _____________________________________________________

    if Coref:
        if "Stanza" in Coref:
            # ── Stanza coreference path ──
            if language_var != "English":
                mb.showwarning(
                    title="Language", message="Stanza coreference resolution is currently available only for English."
                )
                return

            files_to_open, error_indicator = Stanza_util.Stanza_coref(
                config_filename,
                inputFilename,
                inputDir,
                outputDir,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                language_var,
                Manual_Coref_var,
            )
            if error_indicator:
                return

            # determine outputCorefedDir from the first returned file
            outputCorefedDir = ""
            if len(files_to_open) > 0:
                outputCorefedDir = os.path.dirname(files_to_open[0])

        elif "BERT" in Coref or "Maverick" in Coref:
            # ── neural coreference path: BERT (fastcoref) or Maverick (1.6.57) ──
            import coreference_neural_util

            if "Maverick" in Coref:
                engine_fn = coreference_neural_util.maverick_coref
            else:
                engine_fn = coreference_neural_util.fastcoref_coref
            files_to_open, error_indicator = engine_fn(
                config_filename,
                inputFilename,
                inputDir,
                outputDir,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                language_var,
                Manual_Coref_var,
            )
            if error_indicator:
                return

            outputCorefedDir = ""
            if len(files_to_open) > 0:
                outputCorefedDir = os.path.dirname(files_to_open[0])

        else:
            # ── Stanford CoreNLP coreference path (default) ──
            if language_var != "English" and language_var != "Chinese":
                mb.showwarning(
                    title="Language",
                    message="The Stanford CoreNLP coreference resolution annotator is only available for English and Chinese.",
                )
                return

            label = "coref_CoreNLP"
            if inputFilename != "":
                inputBaseName = os.path.basename(inputFilename)[0:-4]  # without .txt
            else:
                inputBaseName = os.path.basename(inputDir)
            outputCorefDir = os.path.join(outputDir, label + "_" + inputBaseName)

            # create a subdirectory of the output directory
            outputCorefedDir = IO_files_util.make_output_subdirectory("", "", outputCorefDir, "", silent=False)
            if outputCorefedDir == "":
                return

            # inputFilename and inputDir are the original txt files to be coreferenced
            # 2 items are returned: filename string and true/False for error
            files_to_open, error_indicator = Stanford_CoreNLP_coreference_util.run(
                config_filename,
                inputFilename,
                inputDir,
                outputCorefedDir,
                openOutputFiles,
                chartPackage,
                dataTransformation,
                language_var,
                memory_var,
                export_json_var,
                Manual_Coref_var,
            )
            if error_indicator != 0:
                return

        if inputFilename != "":
            inputFilename = str(files_to_open)
            inputDir = ""
        else:
            # processing a directory
            inputFilename = ""
            inputDir = outputCorefedDir

        if len(files_to_open) > 0:
            # mb.showwarning("Output directory",
            #                "All output files have been saved to a subdirectory of the selected output directory at\n\n" + str(
            #                    outputCorefedDir))
            filesToOpen.extend(files_to_open)

    # split merged coreferenced file  --------------------------------------------------------------------------------------------------------
    # split <@# #@> --------------------------------------------------------------------------------------

    if split_coreferenced_files_var:
        subDir = ""
        nFiles = 0
        subDir, nFiles = file_splitter_merged_txt_util.run(corefed_txt_file_var.get(), "<@#", "#@>", outputDir)
        mb.showwarning(
            title="Exported files",
            message=str(nFiles) + " split files were created in the subdirectory of the output directory\n\n" + subDir,
        )
        return

    # continue manual resolution --------------------------------------------------------------------------------------------------------

    if continue_manual_Coref_var:
        error = Stanford_CoreNLP_coreference_util.manualCoref(inputFilename, corefed_txt_file, corefed_txt_file)

    if openOutputFiles == True and len(filesToOpen) > 0:
        # The coreferenced txt files ARE the corpus and are saved to disk; do not flood the screen by
        # opening every one (a few hundred Harry Potter chapters would be unusable). Auto-open only a
        # handful of them, but ALWAYS open the analytical outputs (coref_table csv, charts, Sankey).
        MAX_COREF_TXT_TO_OPEN = 5
        txt_files = [f for f in filesToOpen if str(f).lower().endswith(".txt")]
        other_files = [f for f in filesToOpen if not str(f).lower().endswith(".txt")]
        if len(txt_files) > MAX_COREF_TXT_TO_OPEN:
            mb.showinfo(
                title="Coreferenced corpus",
                message=str(len(txt_files))
                + " coreferenced txt files were saved to\n\n"
                + str(outputCorefedDir)
                + "\n\nTo avoid opening hundreds of files, they were NOT opened automatically.\n\n"
                "Open the output folder to view them; the coref_table and any charts are opened below.",
            )
            files_for_opening = other_files
        else:
            files_for_opening = filesToOpen
        if len(files_for_opening) > 0:
            IO_files_util.OpenOutputFiles(
                GUI_util.window, openOutputFiles, files_for_opening, outputCorefedDir, scriptName
            )


# the values of the GUI widgets MUST be entered in the command as widget.get() otherwise they will not be updated
GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=470,  # height at brief display
    GUI_height_full=550,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display

# the long title set the window's width; the subtitle and the package menu say the rest (batch 3 review question 2)
GUI_label = "Graphical User Interface (GUI) for Coreference Resolution"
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

# location of this src python file
scriptPath = GUI_IO_util.scriptPath
# one folder UP, the NLP folder
NLPPath = GUI_IO_util.NLPPath
# subdirectory of script directory where config files are saved
# libPath = GUI_IO_util.libPath +os.sep+'wordLists'

window = GUI_util.window
# config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
# config_filename = GUI_util.config_filename

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

inputFilename = GUI_util.inputFilename
input_main_dir_path = GUI_util.input_main_dir_path


def clear(e):
    earlier_file_var.set(0)
    CoRef_var.set(config_util.default_coref_package(config_util.read_NLP_package_language_config()[4]))
    manual_Coref_var.set(0)
    corefed_txt_file_var.set("")
    continue_manual_Coref_var.set(0)
    split_coreferenced_files_var.set(0)
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)

language_var = tk.StringVar()
earlier_file_var = tk.IntVar()
CoRef_var = tk.StringVar()
manual_Coref_var = tk.IntVar()
split_coreferenced_files_var = tk.IntVar()
continue_manual_Coref_var = tk.IntVar()
corefed_txt_file_var = tk.StringVar()


# the file checker was a full-width button above the options (batch 3 review question 3, as in Parsers & annotators)
OTHER_TOOLS = {"File checking & cleaning": "file_checker_converter_cleaner_main.py"}
other_tool_var = tk.StringVar()
other_tool_flag = tk.IntVar()


def open_other_tool(*_):
    script = OTHER_TOOLS.get(other_tool_var.get())
    if script:
        run_script_util.run_script(script)


other_tool_var.trace_add("write", open_other_tool)
_, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    other_tool_var,
    other_tool_flag,
    text_info="Open another tool of the NLP Suite: file checking & cleaning before you resolve coreference (utf-8 "
    "encoding, non-ASCII apostrophes and quotes, % signs and very long sentences, which can break Stanford CoreNLP). "
    "It opens at once, without Run.",
)

# working on an earlier run's coreferenced file is its own tick, as Word2Vec's search of earlier distances (batch 2
# review question 6): the package menu always had a value, so splitting or continuing a file ran coreference on the
# whole INPUT first
earlier_file_var.set(0)
earlier_file_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window), "Work on the coreferenced file of an earlier run", earlier_file_var
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    earlier_file_checkbox,
    row_help="Tick the checkbox to split, or to go on editing by hand, a txt file coreferenced by an earlier run, "
    "without resolving the corpus again.",
)

COREF_PACKAGES = ["Stanford CoreNLP", "Stanza", "BERT", "Maverick"]
coref_row = theme.row_frame(GUI_IO_util.tool_parent(window))
theme.label(coref_row, "Coreference resolution").pack(side="left", padx=(0, 10))
CoRef_var.set(config_util.default_coref_package(config_util.read_NLP_package_language_config()[4]))
CoRef_var_menu = theme.menu_button(coref_row, COREF_PACKAGES, CoRef_var)
CoRef_var_menu.pack(side="left", padx=(0, 12))
# the languages greyed packages lack, and the download BERT's or Maverick's first run makes (a note in place of a popup)
coref_note = theme.label(coref_row, "", muted=True, size=12)
coref_note.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    coref_row,
    row_help="Select the NLP package for coreference resolution.\n\nStanford CoreNLP: requires Java and CoreNLP "
    "installed; supports English and Chinese.\nStanza: pure Python, no Java needed; a large model, accurate but slow "
    "(minutes per document on a laptop); English only.\nBERT (fastcoref, the default for English): English only, and "
    "much faster than Stanza; the first run downloads its model (about 500 MB).\nMaverick (ACL 2024, trained on "
    "LitBank's novels): English only, the most accurate on fiction (75 CoNLL F1 on LitBank's held-out novels, against "
    "61 for BERT and 71 for Stanza), and as slow as Stanza (about 30 seconds per 2,000 words on a laptop); a long "
    "text is read in chunks of about 2,000 words, so a chain does not cross from one chunk into the next. The first "
    "run downloads its model (about 2 GB). Maverick is for non-commercial use only (licence CC BY-NC-SA 4.0).\n\nA package that does not resolve "
    "the corpus language set in Setup > Parser and language is greyed.\n\nOnly pronominal, and not nominal, "
    "coreference resolution is implemented, for four types of PRONOUNS:\n   nominative: I, you, he/she, it, we, they;"
    "\n   possessive: my, mine, our(s), his/her(s), their, its, yours;\n   objective: me, you, him, her, it, them;\n"
    "   reflexive: myself, yourself, himself, herself, oneself, itself, ourselves, yourselves, themselves.\n\nPlease, "
    "BE PATIENT. Depending upon size and number of documents the algorithm may take a long a time.\n\nIn OUTPUT the "
    "algorithm produces coreferenced copies of the input txt files.",
)


def _fastcoref_downloaded():
    import fastcoref_vendored

    model = "models--" + fastcoref_vendored.MODEL_ID.replace("/", "--")
    return os.path.isdir(os.path.join(os.path.expanduser("~"), ".cache", "huggingface", "hub", model))


def _maverick_downloaded():
    import maverick_vendored

    model = "models--" + maverick_vendored.MODEL_ID.replace("/", "--")
    return os.path.isdir(os.path.join(os.path.expanduser("~"), ".cache", "huggingface", "hub", model))


def corpus_language():
    try:
        return config_util.read_NLP_package_language_config()[4]
    except Exception:  # noqa: BLE001 (an unreadable setting: RUN says so)
        return ""


def language_fit(_event=None):
    """Grey the packages that do not resolve the corpus language, and say so beside the menu; asked again when the
    window gets the focus back, as after the Parser and language setup closes."""
    language = corpus_language()
    try:
        for i, package in enumerate(COREF_PACKAGES):
            CoRef_var_menu.menu.entryconfigure(
                i, state="normal" if config_util.coref_resolves(package, language) else "disabled"
            )
        if not config_util.coref_resolves(CoRef_var.get(), language):
            CoRef_var.set(config_util.default_coref_package(language))
        if not config_util.coref_resolves(CoRef_var.get(), language):
            coref_note.configure(text="No package resolves " + language)
        elif language and language != "English":
            coref_note.configure(text="Stanza, BERT and Maverick: English only")
        elif CoRef_var.get() == "BERT" and not _fastcoref_downloaded():
            coref_note.configure(text="the first run downloads its model (about 500 MB)")
        elif CoRef_var.get() == "Maverick" and not _maverick_downloaded():
            coref_note.configure(text="non-commercial use only; the first run downloads its model (about 2 GB)")
        else:
            coref_note.configure(text="")
    except tk.TclError:
        return  # the window was closed


CoRef_var.trace_add("write", lambda *_: language_fit())
window.bind("<FocusIn>", language_fit, add="+")

manual_Coref_var.set(0)
manual_Coref_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window), "Manually edit the coreferenced document", manual_Coref_var
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    manual_Coref_checkbox,
    row_help="Tick the checkbox if you wish to resolve manually cases of unresolved or wrongly resolved "
    "coreferences.\n\nThe option is greyed with a directory in INPUT.\n\nMANUAL EDITING REQUIRES A LOT OF MEMORY "
    "SINCE BOTH ORIGINAL AND CO-REFERENCED FILE ARE BROUGHT IN MEMORY. DEPENDING UPON FILE SIZES, YOU MAY NOT HAVE "
    "ENOUGH MEMORY FOR THIS STEP.\n\nIn output, the manual coreference algorithm will display the original text on "
    "the left, highlighting in BLUE the pronouns not coreferenced, and in YELLOW the coreferenced pronouns, and the "
    "coreferenced text on the right, highlighting in RED the coreferenced pronoun.",
)


def get_corefed_txt_file(window, title, fileType):
    # the folder of the file chosen before: the test compared the file field widget with "", so it always failed
    # and the dialog opened in the src folder
    if corefed_txt_file_var.get():
        initialFolder = os.path.dirname(os.path.abspath(corefed_txt_file_var.get()))
    else:
        initialFolder = GUI_util.output_dir_path.get() or os.path.dirname(os.path.abspath(__file__))
    filePath = tk.filedialog.askopenfilename(title=title, initialdir=initialFolder, filetypes=fileType)
    if len(filePath) > 0:
        corefed_txt_file_var.set(filePath)
    return filePath


corefed_file_row = theme.row_frame(GUI_IO_util.tool_parent(window))
corefed_txt_file_button = theme.button(
    corefed_file_row,
    "Select coreferenced txt file",
    command=lambda: get_corefed_txt_file(
        window, "Select INPUT coreferenced txt file", [("coreferenced file", "*.txt")]
    ),
)
corefed_txt_file_button.pack(side="left", padx=(0, 10))
corefed_txt_file = theme.file_field(corefed_file_row, corefed_txt_file_var)
corefed_txt_file.pack(side="left")
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    corefed_file_row,
    row_help="Select a txt file coreferenced by an earlier run. Its name shows beside the button; point at it for the "
    "whole path, and its ↗ opens it.",
)

split_coreferenced_files_var.set(0)
split_coreferenced_files_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window),
    "Split a merged coreferenced file (filenames in <@# #@>) to fit memory",
    split_coreferenced_files_var,
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    split_coreferenced_files_checkbox,
    row_help="Tick the checkbox if you wish to automatically split files that may be too long to bring in memory for "
    "original vs. coreferenced files.\n\nIn INPUT the algorithm expects the coreferenced merged file (selected via "
    "the button 'Select coreferenced txt file').\n\nIn OUTPUT the algorithm will save the split individual files into "
    "a subfolder of the the output directory.",
)

continue_manual_Coref_var.set(0)
continue_manual_Coref_var_checkbox = theme.checkbox(
    GUI_IO_util.tool_parent(window),
    "Continue manual coreferencing of the coreferenced file",
    continue_manual_Coref_var,
)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_indented_coordinate,
    y_multiplier_integer,
    continue_manual_Coref_var_checkbox,
    row_help="Tick the checkbox if you wish to go on coreferencing by hand a previously coreferenced file.\n\nIn "
    "INPUT the algorithm expects the original txt file (selected in the INPUT/OUTPUT configuration) and the "
    "previously coreferenced file (selected via the button 'Select coreferenced txt file').\n\nIn OUTPUT the "
    "algorithm will save the same newly manually coreferenced file.",
)


def activateCoRefOptions():
    if GUI_util.input_main_dir_path.get() != "":
        reminders_util.checkReminder(
            scriptName, reminders_util.title_options_CoreNLP_coref, reminders_util.message_CoreNLP_coref, True
        )
        manual_Coref_checkbox.configure(state="disabled")
        manual_Coref_var.set(0)
    else:
        manual_Coref_checkbox.configure(state="normal")


def changed_filename(tracedInputFile):
    activateCoRefOptions()


GUI_util.input_main_dir_path.trace_add("write", lambda x, y, z: changed_filename(GUI_util.input_main_dir_path.get()))
# must trace on input_main_dir_path, rather than inputFilename,
#   because inputFilename is set BEFORE input_main_dir_path in GUI_util and it is not up-to-date

# only what applies shows (1.6.58): the earlier file's row and what can be done with it while the tick is on, the
# package and manual edit while it is off
GUI_IO_util.show_when(lambda: not earlier_file_var.get(), [earlier_file_var], coref_row, manual_Coref_checkbox)
GUI_IO_util.show_when(
    earlier_file_var.get,
    [earlier_file_var],
    corefed_file_row,
    split_coreferenced_files_checkbox,
    continue_manual_Coref_var_checkbox,
)


def run_reason():
    """Why Run waits (GUI_util.run_requirement), or "" when it can start."""
    if earlier_file_var.get():
        if not corefed_txt_file_var.get():
            return "Select a coreferenced file"
        if not split_coreferenced_files_var.get() and not continue_manual_Coref_var.get():
            return "Tick split or continue"
        return ""
    if not config_util.coref_resolves(CoRef_var.get(), corpus_language()):
        return "No package for " + corpus_language()
    return ""


GUI_util.run_requirement = run_reason

videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "Coreference resolution": "TIPS_NLP_Coreference resolution.pdf",
    "Stanford CoreNLP supported languages": "TIPS_NLP_Stanford CoreNLP supported languages.pdf",
    "Stanford CoreNLP performance & accuracy": "TIPS_NLP_Stanford CoreNLP performance and accuracy.pdf",
    "Stanza coreference resolution": "TIPS_NLP_Coreference resolution.pdf",
    "utf-8 encoding": "TIPS_NLP_Text encoding (utf-8).pdf",
    "Stanford CoreNLP memory issues": "TIPS_NLP_Stanford CoreNLP memory issues.pdf",
    "csv files - Problems & solutions": "TIPS_NLP_csv files - Problems & solutions.pdf",
}

TIPS_options = (
    "Coreference resolution",
    "Stanford CoreNLP supported languages",
    "Stanford CoreNLP performance & accuracy",
    "utf-8 encoding",
    "Stanford CoreNLP memory issues",
    "csv files - Problems & solutions",
)


# change the value of the readMe_message
readMe_message = "This set of Python 3 scripts implement different options to carry out coreference resolution, with one of four packages: Stanford CoreNLP, Stanza, BERT (fastcoref) or Maverick. All four use neural networks; the NLP Suite resolves four different types of PRONOUNS:\n   nominative: I, you, he/she, it, we, they;\n   possessive: my, mine, our(s), his/her(s), their, its, yours;\n   objective: me, you, him, her, it, them;\n   reflexive: myself, yourself, himself, herself, oneself, itself, ourselves, yourselves, themselves.\n\nThe NLP Suite implements only PRONOMINAL coreference but NOT NOMINAL.\n\nIn INPUT the scripts expect either a single txt file or a set of txt files in a directory.\n\nIn OUTPUT, the scripts will produce\n   1. coreferenced txt file(s);\n   2. a csv file coref_table with each pronoun (antecedent) and its referent;\n   3. bar charts of frequency distributions of antecedents and referents;\n   4. a Sankey flowchart of pronouns (antecedents) and their referents.\n\nIf manual edit is selected, the script will also display a split-screen file for manual editing. On the left-hand side, pronouns resolved by the selected package are tagged in YELLOW; pronouns NOT resolved are tagged in BLUE. On the right-hand side, resolved pronouns are tagged in RED, with the pronouns replaced by the referenced nouns.\n\nThe user can edit any unresolved or wrongly resolved pronominal cases directly on the right panel, as if it were any text editor and then save the changes."
readMe_command = lambda: GUI_IO_util.display_help_button_info("NLP Suite Help", readMe_message)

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

# the merged-files reminder is checked by activateCoRefOptions() below. The reminder that listed the three packages
# went (1.6.58): the menu's ⓘ says it
activateCoRefOptions()
language_fit()

GUI_util.window.mainloop()
