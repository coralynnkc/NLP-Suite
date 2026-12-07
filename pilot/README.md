# CustomTkinter pilots

Three tool windows redrawn in CustomTkinter, to decide the look and what belongs in the top and bottom rows
before the CTk migration. They use each tool's real options but are not wired to its analysis: Run, the menus
and the links say what they would do.

Run one with the dev env (`~/envs/NLP313`, which has customtkinter 6.0.0):

    ~/envs/NLP313/bin/python3 pilot/svo_pilot.py
    ~/envs/NLP313/bin/python3 pilot/sentiment_analysis_pilot.py
    ~/envs/NLP313/bin/python3 pilot/topic_modeling_pilot.py

`python pilot/screenshot.py` saves a screenshot of each to `pilot/screenshots/` (not committed).

## What goes where

| Was (Tk window) | Now |
|---|---|
| Five-line welcome block, logo, version label | Gone from tool windows: the tool's name and one line on what it does. The NLP menu keeps the logo and version |
| Setup menu (parser & language, external software) | A chip in the header: "Stanza · English" |
| Data tools, "GUIs available for more analyses" | "Open another tool" in the header |
| Read Me, Watch videos, Open TIPS files, Open reminders | One Help menu in the header |
| Setup I/O button, I/O config menu, the I/O box, four ↗ buttons | One card: Input and Output as folder name + where it is, ↗ and Change… each; a note with "Use different ones here" and "Paste text instead of a file" |
| A column of ⓘ down the left edge | An ⓘ after the label it explains (hover for the text, click to keep it) |
| Open output files and the chart menus mid-window | Footer, left: what happens to the results |
| RUN, CLOSE, the red RUN line | Footer, right: why Run is disabled, Close, Run |

## Choices worth a second look

- Red only for the one primary action (Run), selected states and links; everything else is grey on white.
- Options that only matter for one choice appear only for it (Topic modeling shows the chosen method's
  options; SVO's "correct by hand" is enabled only with coreference).
- Options are worded as what the user gets ("Keep only words in social-actor-list.csv", "How does sentiment
  move through each document?"), not as the tool's internals.
- Windows are as tall as their content; short cards sit side by side so SVO fits a 13-inch screen.
