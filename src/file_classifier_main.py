# written by Roberto Franzosi October 2019, edited Spring 2020

import sys

import GUI_util
import IO_libraries_util

if (
    IO_libraries_util.install_all_Python_packages(
        GUI_util.window, "file_classifier_main.py", ["os", "tkinter", "subprocess"]
    )
    == False
):
    sys.exit(0)

import os
import tkinter as tk
import tkinter.messagebox as mb

import file_classifier_date_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_files_util
import IO_user_interface_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    import file_classifier_NER_util

    input_main_dir_path = GUI_util.input_main_dir_path.get()
    input_secondary_dir_path = GUI_util.input_secondary_dir_path.get()
    outputDir = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    by_date_var = globals()["by_date_var"].get()
    date_format = globals()["date_format"].get()
    date_separator = items_separator_var.get()
    date_position = date_position_var.get()
    date_distance_value = date_distance_value_var.get()
    date_type = date_type_var.get()
    by_NER_var = globals()["by_NER_var"].get()
    similarityIndex_var = globals()["similarityIndex_var"].get()

    filesToOpen = []

    if by_date_var == 0 and by_NER_var == 0:
        mb.showwarning(
            "Warning",
            "No options have been selected.\n\nPlease, tick either the 'By date embedded in filenames' or 'By NER values' checkbox and try again.",
        )
        return

    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis start", "Started running the File Classifier at", True, "", True, "", True
    )

    if by_date_var:
        if date_distance_value.isnumeric() == False:
            mb.showwarning(
                "Warning",
                "The required 'Date distance' is expected to be a number.\n\nPlease, enter a 'Date distance' numeric value and try again.",
            )
            return

        if date_distance_value == "":
            mb.showwarning(
                "Warning",
                "The required 'Date distance' is missing.\n\nPlease, enter a 'Date distance' value and try again.",
            )
            return

        if date_type == "":
            mb.showwarning(
                "Warning",
                "The required 'Date type' value is missing.\n\nPlease, enter a 'Date type' value and try again.",
            )
            return
        outputFiles = file_classifier_date_util.file_classifier_byDate_distance(
            input_main_dir_path,
            input_secondary_dir_path,
            outputDir,
            openOutputFiles,
            date_format,
            date_separator,
            date_position,
            date_distance_value,
            date_type,
        )
        if len(outputFiles) > 0:
            filesToOpen.append(outputFiles)
    if by_NER_var:
        outputFiles = file_classifier_NER_util.main(
            GUI_util.window,
            input_main_dir_path,
            input_secondary_dir_path,
            outputDir,
            openOutputFiles,
            chartPackage,
            dataTransformation,
            similarityIndex_var,
        )
        if len(outputFiles) > 0:
            filesToOpen.append(outputFiles)

    if openOutputFiles == True:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir, scriptName)

    IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis end", "Finished running the File Classifier at", True, "", True, startTime
    )


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

IO_setup_display_brief = False
GUI_size, y_multiplier_integer, increment = GUI_IO_util.GUI_settings(
    IO_setup_display_brief,
    GUI_width=GUI_IO_util.get_GUI_width(3),
    GUI_height_brief=620,  # height at brief display
    GUI_height_full=520,  # height at full display
    y_multiplier_integer=GUI_util.y_multiplier_integer,
    y_multiplier_integer_add=3,  # to be added for full display
    increment=3,
)  # to be added for full display

GUI_label = "Graphical User Interface (GUI) for File Classifier"
head, scriptName = os.path.split(os.path.basename(__file__))
config_filename = scriptName.replace("_main.py", "_config.csv")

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
# no input file: run() reads the two folders (it asked for a CoNLL table, 1.6.58)
config_input_output_numeric_options = [0, 1, 1, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename
inputFilename = GUI_util.inputFilename

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)


P = GUI_IO_util.tool_parent(window)


def place_row(row, key, x=GUI_IO_util.labels_x_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("file_classifier", key)
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


by_date_var = tk.IntVar()
date_format = tk.StringVar()
items_separator_var = tk.StringVar()
date_position_var = tk.IntVar()
date_distance_value_var = tk.StringVar()
date_type_var = tk.StringVar()
by_NER_var = tk.IntVar()
similarityIndex_var = tk.DoubleVar()

by_date_var.set(0)
date_format.set("mm-dd-yyyy")
items_separator_var.set("_")
date_position_var.set(2)
by_NER_var.set(0)

# each option's settings show when it is ticked (1.6.58), in place of fields always shown
date_row = theme.row_frame(P)
by_date_checkbox = pack(theme.checkbox(date_row, "By the date in the filenames", by_date_var))
format_label = pack(theme.label(date_row, "Format"), 6)
date_format_menu = pack(
    theme.menu_button(
        date_row, ["mm-dd-yyyy", "dd-mm-yyyy", "yyyy-mm-dd", "yyyy-dd-mm", "yyyy-mm", "yyyy"], date_format
    )
)
separator_label = pack(theme.label(date_row, "Separator"), 6)
date_separator = pack(theme.text_field(date_row, items_separator_var, 2))
position_label = pack(theme.label(date_row, "Position"), 6)
date_position_menu = pack(theme.menu_button(date_row, ["1", "2", "3", "4", "5"], date_position_var), 0)
place_row(date_row, "by_date")

distance_row = theme.row_frame(P)
distance_label = pack(theme.label(distance_row, "Within"), 6)
date_distance_value = pack(theme.text_field(distance_row, date_distance_value_var, 4), 6)
date_type = pack(theme.menu_button(distance_row, ["day", "month", "year"], date_type_var, placeholder="unit"), 10)
distance_note = pack(theme.label(distance_row, "of a TARGET file's date", muted=True), 0)
place_row(distance_row, "distance", GUI_IO_util.labels_x_indented_coordinate)
GUI_IO_util.show_when(
    lambda: bool(by_date_var.get()),
    [by_date_var],
    format_label,
    date_format_menu,
    separator_label,
    date_separator,
    position_label,
    date_position_menu,
    distance_label,
    date_distance_value,
    date_type,
    distance_note,
)

similarityIndex_var.set(0.25)
ner_row = theme.row_frame(P)
by_NER_checkbox = pack(theme.checkbox(ner_row, "By NER values", by_NER_var))
similarity_label = pack(theme.label(ner_row, "Similarity threshold"), 6)
similarityIndex_menu = pack(
    theme.menu_button(ner_row, [f"{v / 100:g}" for v in range(10, 95, 5)], similarityIndex_var), 0
)
place_row(ner_row, "by_NER")
GUI_IO_util.show_when(lambda: bool(by_NER_var.get()), [by_NER_var], similarity_label, similarityIndex_menu)


def run_reason():
    """Why Run waits (GUI_util.run_requirement): the warnings run() gave after starting, before."""
    if not (by_date_var.get() or by_NER_var.get()):
        return "Tick an option"
    if by_date_var.get():
        if not date_distance_value_var.get().strip().isnumeric():
            return "Type the date distance"
        if not date_type_var.get():
            return "Choose day, month or year"
    return ""


GUI_util.run_requirement = run_reason


videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "Classify files (By date)": "TIPS_NLP_File classifier (By date).pdf",
    "Classify files (By NER)": "TIPS_NLP_File classifier (By NER).pdf",
    "NER (Named Entity Recognition)": "TIPS_NLP_NER (Named Entity Recognition).pdf",
    "CoNLL Table": "TIPS_NLP_Stanford CoreNLP CoNLL table.pdf",
}
TIPS_options = "Classify files (By date)", "Classify files (By NER)", "NER (Named Entity Recognition)", "CoNLL Table"


# change the value of the readMe_message
readMe_message = "The Python 3 script provides a way to classify unsorted files into the proper subdirectory using either a naive approach based on dates embedded in the filenames or a more sophisticated approach based on social actors and the NER (Named Entity Recognition) values of location, date, person, organization computed by the NLP package you selected in the NLP Suite setup (Stanford CoreNLP, Stanza, or spaCy). You are asked for the Stanford CoreNLP directory only when CoreNLP is the package you selected.\n\nThe NER classifier \n\nThe script will first build a dictionary of NER values for the documents in each subfolder, then process each unclassified document.\n\nIn INPUT the script takes two directories:\n  1. a main directory containing a list of SOURCE files with a date embedded in the filename;\n  2. a secondary directory containing a set of TARGET subdirectories, each with a set of files also with embedded dates.\n\nIn OUTPUT the sript produces a 2-columns csv file with: SOURCE filename; TARGET subdirectory.\n\nThe csv output file, after inspection, can be used to move the SOURCE files to the TARGET subdirectory.\n\nThe script processes each file in the SOURCE directory against each file in each sub-directory in the TARGET directory to compare embedded dates."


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
