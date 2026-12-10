# written by Roberto Franzosi October 2019, edited Spring 2020

import sys

import GUI_util
import IO_libraries_util

if IO_libraries_util.install_all_Python_packages(GUI_util.window, "file_merger_main.py", ["os", "tkinter"]) == False:
    sys.exit(0)

import os
import tkinter as tk

import file_merger_util
import GUI_IO_util
import GUI_theme_util as theme
import IO_user_interface_util

# RUN section ______________________________________________________________________________________________________________________________________________________


def run():
    # widget values read here at RUN time (was: run_script_command lambda + run() params)
    input_main_dir_path = GUI_util.input_main_dir_path.get()
    output_dir_path = GUI_util.output_dir_path.get()
    openOutputFiles = GUI_util.open_csv_output_checkbox.get()
    chartPackage = GUI_util.charts_package_options_widget.get()
    dataTransformation = GUI_util.data_transformation_options_widget.get()
    merge_processSubdir = merge_subdir_var.get()
    merge_saveFilenameInOutput = merge_save_fileName_var.get()
    merge_embed_filenames_inStringSeparators = merge_embed_filenames_inStringSeparators_var.get()
    merge_separator_entry_begin = merge_separator_entry_begin_var.get()
    merge_separator_entry_end = merge_separator_entry_end_var.get()
    merge_embed_subdir_name = merge_embed_subdir_name_var.get()
    merge_character_separator = merge_character_separator_var.get()

    config_filename = GUI_util.config_filename_selected_config.get()

    if IO_libraries_util.check_inputPythonJavaProgramFile("file_merger_util.py") == False:
        return

    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis start", "Started running 'File Merger' at", True, "", True, "", True
    )

    # by keyword: config_filename went by position into writeRootDirectory (#1825)
    file_merger_util.file_merger(
        GUI_util.window,
        input_main_dir_path,
        output_dir_path,
        openOutputFiles,
        processSubdir=merge_processSubdir,
        saveFilenameInOutput=merge_saveFilenameInOutput,
        merge_separator=merge_embed_filenames_inStringSeparators,
        startString=merge_separator_entry_begin,
        endString=merge_separator_entry_end,
        embedSubdir=merge_embed_subdir_name,
        separator=merge_character_separator,
        configFileName=config_filename,
    )

    IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis end", "Finished running 'File Merger' at", True, "", True, startTime, True
    )


# the values of the GUI widgets MUST be entered in the command otherwise they will not be updated
GUI_util.run_button.configure(command=run)

# GUI section ______________________________________________________________________________________________________________________________________________________

# the GUIs are all setup to run with a brief I/O display or full display (with filename, inputDir, outputDir)
#   just change the next statement to True or False IO_setup_display_brief=True
IO_setup_display_brief = True
GUI_width = GUI_IO_util.get_GUI_width(3)
GUI_height = 360  # height of GUI with full I/O display

if IO_setup_display_brief:
    GUI_height = GUI_height - 40
    y_multiplier_integer = GUI_util.y_multiplier_integer  # IO BRIEF display
    increment = 0  # used in the display of HELP messages
else:  # full display
    # GUI CHANGES add following lines to every special GUI
    # +3 is the number of lines starting at 1 of IO widgets
    # y_multiplier_integer=GUI_util.y_multiplier_integer+2
    y_multiplier_integer = GUI_util.y_multiplier_integer + 1  # IO FULL display
    increment = 1

GUI_size = str(GUI_width) + "x" + str(GUI_height)

GUI_label = "Graphical User Interface (GUI) for File Merger"
head, scriptName = os.path.split(os.path.basename(__file__))
# hardcode the default config at module init: config_filename_selected_config is empty this early,
# which would make the startup I/O check falsely report the INPUT/OUTPUT fields as missing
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
config_input_output_numeric_options = [0, 1, 0, 1]

GUI_util.set_window(GUI_size, GUI_label, config_filename, config_input_output_numeric_options)

window = GUI_util.window
config_input_output_numeric_options = GUI_util.config_input_output_numeric_options
config_filename = GUI_util.config_filename
input_main_dir_path = GUI_util.input_main_dir_path
output_dir_path = GUI_util.output_dir_path

GUI_util.GUI_top(config_input_output_numeric_options, config_filename, IO_setup_display_brief, scriptName)

merge_subdir_var = tk.IntVar()
merge_embed_subdir_name_var = tk.IntVar()
merge_character_separator_var = tk.StringVar()
merge_save_fileName_var = tk.IntVar()
merge_embed_filenames_inStringSeparators_var = tk.IntVar()
merge_separator_entry_begin_var = tk.StringVar()
merge_separator_entry_end_var = tk.StringVar()


P = GUI_IO_util.tool_parent(window)


def place_row(row, key, x=GUI_IO_util.labels_x_coordinate):
    global y_multiplier_integer
    y_multiplier_integer = GUI_IO_util.placeWidget(
        window, x, y_multiplier_integer, row, row_help=GUI_IO_util.help_text("file_merger", key)
    )
    return row


def pack(widget, gap=16):
    widget.pack(side="left", padx=(0, gap))
    return widget


def clear(e):
    merge_save_fileName_var.set(0)
    merge_subdir_var.set(0)
    merge_separator_entry_begin_var.set("<@#")
    merge_separator_entry_end_var.set("#@>")
    merge_character_separator_var.set("__")
    GUI_util.clear("Escape")


window.bind("<Escape>", clear)

# each option shows once the option it refines is ticked (1.6.58), in place of fields greyed until then
merge_save_fileName_var.set(0)
merge_embed_filenames_inStringSeparators_var.set(0)
merge_separator_entry_begin_var.set("<@#")
merge_separator_entry_end_var.set("#@>")
save_row = theme.row_frame(P)
pack(theme.checkbox(save_row, "Save each filename in the output", merge_save_fileName_var))
embed_checkbox = pack(theme.checkbox(save_row, "between separators", merge_embed_filenames_inStringSeparators_var), 10)
begin_field = pack(theme.text_field(save_row, merge_separator_entry_begin_var, 6), 6)
end_field = pack(theme.text_field(save_row, merge_separator_entry_end_var, 6), 0)
place_row(save_row, "save_filename")
GUI_IO_util.show_when(merge_save_fileName_var.get, [merge_save_fileName_var], embed_checkbox)
GUI_IO_util.show_when(
    lambda: merge_save_fileName_var.get() and merge_embed_filenames_inStringSeparators_var.get(),
    [merge_save_fileName_var, merge_embed_filenames_inStringSeparators_var],
    begin_field,
    end_field,
)

merge_subdir_var.set(0)
merge_embed_subdir_name_var.set(0)
merge_character_separator_var.set("__")
subdir_row = theme.row_frame(P)
pack(theme.checkbox(subdir_row, "Process subdirectories", merge_subdir_var))
embed_subdir_checkbox = pack(
    theme.checkbox(subdir_row, "Add the subdirectory's name to the filename", merge_embed_subdir_name_var), 10
)
separator_label = pack(theme.label(subdir_row, "joined by"), 6)
separator_field = pack(theme.text_field(subdir_row, merge_character_separator_var, 4), 0)
place_row(subdir_row, "subdirs")
GUI_IO_util.show_when(
    lambda: merge_save_fileName_var.get() and merge_subdir_var.get(),
    [merge_save_fileName_var, merge_subdir_var],
    embed_subdir_checkbox,
)
GUI_IO_util.show_when(
    lambda: merge_save_fileName_var.get() and merge_subdir_var.get() and merge_embed_subdir_name_var.get(),
    [merge_save_fileName_var, merge_subdir_var, merge_embed_subdir_name_var],
    separator_label,
    separator_field,
)


def untick_hidden(*args):
    """A refinement that no longer shows is not passed to the merger ticked (before, only the separators were)."""
    if not merge_save_fileName_var.get():
        merge_embed_filenames_inStringSeparators_var.set(0)
    if not (merge_save_fileName_var.get() and merge_subdir_var.get()):
        merge_embed_subdir_name_var.set(0)


merge_save_fileName_var.trace_add("write", untick_hidden)
merge_subdir_var.trace_add("write", untick_hidden)


videos_lookup = {"No videos available": ""}
videos_options = "No videos available"

TIPS_lookup = {
    "File manager": "TIPS_NLP_File manager.pdf",
    "File handling in NLP Suite": "TIPS_NLP_File handling in NLP Suite.pdf",
    "Filename checker": "TIPS_NLP_Filename checker.pdf",
    "Filename matcher": "TIPS_NLP_Filename matcher.pdf",
    "File classifier (By date)": "TIPS_NLP_File classifier (By date).pdf",
    "File classifier (By NER)": "TIPS_NLP_File classifier (By NER).pdf",
    "File content checker & converter": "TIPS_NLP_File checker & converter & cleaner.pdf",
    "Text encoding (utf-8)": "TIPS_NLP_Text encoding (utf-8).pdf",
    "Spelling checker": "TIPS_NLP_Spelling checker.pdf",
    "File merger": "TIPS_NLP_File merger.pdf",
    "File splitter": "TIPS_NLP_File splitter.pdf",
}
TIPS_options = (
    "File merger",
    "File splitter",
    "File handling in NLP Suite",
    "File manager",
    "Filename checker",
    "Filename matcher",
    "File classifier (By date)",
    "File classifier (By NER)",
    "File content checker & converter",
    "Text encoding (utf-8)",
    "Spelling checker",
)


# change the value of the readMe_message
readMe_message = "This Python 3 script merges txt files into a single txt file with a number of processing options.\n\nYou can also create simple merged files in command prompt/terminal. Please, read the TIPS file TIPS_NLP_File merger.pdf for instructions."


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
