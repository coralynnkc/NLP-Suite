# written by Catherine Xiao, Apr 2018
# edited by Elaine Dong, Dec 04 2019
# edited by Roberto Franzosi, Nov 2019, October 2020


import os
import tkinter as tk
import tkinter.messagebox as mb

import GUI_IO_util
import GUI_theme_util as theme
import GUI_util
import IO_files_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    inputFilename = GUI_util.inputFilename.get()
    inputDir = GUI_util.input_main_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()

    config_filename = GUI_util.config_filename_selected_config.get()
    filesToOpen = []
    if SRL_var.get() == 1:
        import SRL_util

        if inputFilename and inputFilename[-4:].lower() == ".csv":
            mb.showwarning(
                title="SRL input error",
                message="Semantic Role Labeling needs txt input (a txt file or a folder "
                "of txt files), not a csv file.\n\nPlease select txt input and try again.",
            )
            return
        srl_result = SRL_util.run_SRL(
            GUI_util.window, inputFilename, inputDir, outputDir, chartPackage, dataTransformation
        )
        # run_SRL returns (all_files, subset_of_key_visuals) on a full run, or [] / None on an early exit
        srl_files, srl_subset = srl_result if isinstance(srl_result, tuple) else (srl_result or [], [])
        if srl_files:
            # SRL produces many files; open only the curated subset (interactive networks + Sankey flows)
            IO_files_util.OpenOutputFiles(
                GUI_util.window, openOutputFiles, srl_files, outputDir, scriptName, filesToOpenSubset=srl_subset
            )
        return


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
GUI_util.run_button.configure(command=run)


# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=360,  # height at brief display
    GUI_height_full=440,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=2,  # to be added for full display
    increment=2,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for Semantic Role Labelling (SRL)"

head, scriptName = os.path.split(os.path.basename(__file__))
# hardcode the default config here (as every other GUI does): at module-init time
# GUI_util.config_filename_selected_config is not yet populated and .get() returns '', which makes
# the startup I/O check read an empty config and falsely report the INPUT/OUTPUT fields as missing
config_filename = "NLP_default_IO_config.csv"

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
config_input_output_numeric_options = [2, 1, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename
input_main_dir_path = GUI_util.input_main_dir_path

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

extra_GUIs_var = tk.IntVar()
extra_GUIs_menu_var = tk.StringVar()

SRL_var = tk.IntVar()

# the "Select INPUT CSV file" row is gone (1.6.58): SRL reads the txt INPUT, and run() never read the csv chosen
OTHER_TOOLS = {  # three entries said "not available" when picked: each opens its window now
    "Subject-Verb-Object (SVO)": "SVO_main.py",
    "Semantic analysis": "semantic_analysis_main.py",
    "Parsers & annotators": "parsers_annotators_main.py",
    "N-grams & Co-Occurrences": "NGrams_CoOccurrences_main.py",
    "CoNLL table analyzer": "CoNLL_table_analyzer_main.py",
    "WordNet (Semantic aggregation)": "semantic_aggregation_main.py",
    "Corpus profiler": "corpus_profiler_main.py",
}


def open_GUI(*args):
    import run_script_util

    script = OTHER_TOOLS.get(extra_GUIs_menu_var.get())
    if script:
        run_script_util.run_script(script)


extra_GUIs_menu_var.trace_add("write", open_GUI)

extra_GUIs_var.set(0)
extra_GUIs_menu, y_multiplier_integer = GUI_IO_util.more_tools(
    window,
    y_multiplier_integer,
    list(OTHER_TOOLS),
    extra_GUIs_menu_var,
    extra_GUIs_var,
    text_info=GUI_IO_util.help_text("SRL", "other_tools"),
)

SRL_var.set(1)
SRL_checkbox = theme.checkbox(GUI_IO_util.tool_parent(window), "Semantic Role Labelling (SRL)", SRL_var)
y_multiplier_integer = GUI_IO_util.placeWidget(
    window,
    GUI_IO_util.labels_x_coordinate,
    y_multiplier_integer,
    SRL_checkbox,
    row_help=GUI_IO_util.help_text("SRL", "SRL"),
)


def run_reason():
    """Why Run waits (GUI_util.run_requirement), or "" when it can start: the csv-input popup, before RUN."""
    if not SRL_var.get():
        return "Tick SRL"
    if GUI_util.inputFilename.get().lower().endswith(".csv"):
        return "SRL reads txt input"
    return ""


GUI_util.run_requirement = run_reason

videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "Nominalization": "TIPS_NLP_Nominalization.pdf",
    "Lexical databases (WordNet, VerbNet, FrameNet)": "TIPS_NLP_Lexical databases (WordNet, VerbNet, FrameNet).pdf",
    "Style analysis": "TIPS_NLP_Style analysis.pdf",
    "CoNLL Table": "TIPS_NLP_Stanford CoreNLP CoNLL table.pdf",
}
TIPS_options = "Nominalization", "Lexical databases (WordNet, VerbNet, FrameNet)", "Style analysis", "CoNLL Table"


# add all the lines to the end to every special GUI
# change the last item (message displayed) of each line of the function y_multiplier_integer = help_buttons
# any special message (e.g., msg_anyFile stored in GUI_IO_util) will have to be prefixed by GUI_IO_util.

# change the value of the readMe_message
readMe_message = "This tool runs Semantic Role Labeling (SRL): for every verb (predicate) in a sentence it identifies WHO did WHAT to WHOM - the Agent (ARG0, the doer), the Patient (ARG1, the one acted upon/affected), the Recipient or Beneficiary (ARG2), plus modifiers for Where (ARGM-LOC), When (ARGM-TMP), How (ARGM-MNR), and Why (ARGM-CAU).\n\nSRL is the richer successor to Subject-Verb-Object (SVO) analysis. In INPUT it expects a txt file or a directory of txt files (ENGLISH ONLY). In OUTPUT it produces a csv file with one row per sentence-and-predicate (a sentence with several verbs yields several rows).\n\nBeyond the raw PropBank arguments, SRL enriches each predicate via SemLink (Palmer's PropBank-VerbNet-FrameNet linking):\n   - Refined roles: VerbNet thematic roles (Agent, Patient/Theme, Experiencer, Stimulus, Recipient, Goal, Result...);\n   - VerbNet class: the sense-disambiguated VerbNet class of the predicate (e.g., murder.01 = murder-42.1) - a backbone for grouping verbs into categories such as 'violence';\n   - FrameNet frame: the disambiguated FrameNet frame (Killing, Destroying, Execution, Attack, Cause_harm...) - interpretable action categories for content analysis (e.g., lynch = Killing).\n\nVisualizations include a 'who did what to whom' network and Sankey flow (both entity-level and VerbNet-role-level), plus frequency charts of the refined roles, VerbNet classes, and FrameNet frames.\n\nSRL runs in a separate, isolated Python 3.8 engine (it cannot share the Suite's packages) that is set up once per machine by running  python setup_SRL.py  - this creates the environment, downloads the BERT model, and fetches the SemLink maps. The first run loads the BERT-based model and may take 30-60 seconds just to START; then SRL processes your corpus with NO progress shown - its isolated engine's output is not streamed back to this window - and on a large corpus this can take a LONG time (hours). The GUI will appear frozen (Not Responding) the whole time. This is normal, NOT a freeze; please be patient and let it finish."
readMe_command = lambda: GUI_IO_util.display_help_button_info("NLP Suite Help", readMe_message)
# the file fields have their own ↗ (1.6.58)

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
