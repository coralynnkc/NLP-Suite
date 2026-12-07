"""Second pilot: SVO, the Tk window's rows and labels in the v2 shell."""

import ctk_shell_v2 as shell


def build():
    w = shell.ToolWindow(
        "SVO", "Extract subject–verb–object triplets and visualize who does what to whom, and where.",
        tips=["SVO extraction", "Social actors and actions", "Coreference", "Gephi", "Google Earth Pro"],
        videos=["SVO extraction (YouTube)"], width=1000)
    w.row("Opens the file checking & cleaning GUI, to fix the input before extracting SVOs.", "Pre-processing",
          w.button(w.body, "Pre-processing tools (Open file checking & cleaning GUI)"))
    edit = w.check("Manually edit coreferenced document", enabled=False)
    coref = w.check("Coreference Resolution, PRONOMINAL (via Stanford CoreNLP - Neural Network)")
    coref.configure(command=lambda: edit.configure(state="normal" if coref.var.get() else "disabled"))
    w.row("Replaces pronouns with the names they refer to before extracting SVOs.", "Coreference", (coref, 1, 0))
    coref.grid_configure(columnspan=3)
    w.row("Check the coreferenced text by hand before it is used.", "Manual edit", (edit, 1, 28))
    edit.grid_configure(columnspan=3)
    package = shell.ctk.CTkFrame(w.body, fg_color="transparent")
    w.label("SVO package", parent=package).pack(side="left", padx=(0, 14))
    w.dropdown(package, ["*", "spaCy", "Stanford CoreNLP", "Stanza", "OpenIE (via Stanford CoreNLP)"], "Stanza",
               width=220).pack(side="left")
    w.row("The parser that extracts the SVOs; * runs them all.", "SVO package", package)
    w.row("Each of subjects, verbs and objects can be lemmatized and filtered by a word list.", "S, V, O",
          (w.label("Subjects", True), 1), (w.label("Verbs", True), 2), (w.label("Objects", True), 3))
    checks, files = [], []
    for name, filtered, list_name in (("Subjects", True, "social-actor-list.csv"),
                                      ("Verbs", True, "social-action-list.csv"), ("Objects", False, "")):
        holder = shell.ctk.CTkFrame(w.body, fg_color="transparent")
        w.check("Lemmatize", True, parent=holder).pack(side="left", padx=(0, 24))
        w.check("Filter", filtered, parent=holder).pack(side="left")
        checks.append(holder)
        field = shell.ctk.CTkFrame(w.body, fg_color=shell.FIELD, corner_radius=6, width=250, height=30)
        field.pack_propagate(False)
        shell.ctk.CTkLabel(field, text=list_name or "No filter list", font=shell.font(12),
                           text_color=shell.TEXT if list_name else shell.MUTED).pack(side="left", padx=10)
        shell.ctk.CTkButton(field, text="↗", width=28, height=24, font=shell.font(13), fg_color="transparent",
                            text_color=shell.TEXT, hover_color=shell.FIELD_HOVER, corner_radius=6).pack(
            side="right", padx=3)
        files.append(field)
    w.row("Lemmatize uses each word's dictionary form; Filter keeps only the words in the list.", "Lemmatize/Filter",
          *[(c, i + 1) for i, c in enumerate(checks)])
    w.row("The word list each filter uses; ↗ opens it.", "Filter lists",
          *[(f, i + 1) for i, f in enumerate(files)])
    w.row("Gender, quotes and speakers via Stanford CoreNLP; SRL opens its own GUI.", "Also",
          (w.check("S & O gender (via CoreNLP)"), 1), (w.check("S & O quote/speaker (via CoreNLP)"), 2),
          (w.check("Semantic Role Labeling (SRL) (Open GUI)"), 3))
    w.row("Network graphs of the SVOs; maps of the locations.", "Visualize",
          (w.check("Visualize SVO relations", True), 1),
          (w.check("Visualize Where (via Google Earth Pro & Google Maps)", True), 2))
    w.body.grid_slaves(row=w._r - 1, column=2)[0].grid_configure(columnspan=2)
    w.row("Map where each subject is, over time.", "MAP S", (w.check("MAP S(ubjects) moving in time and space"), 1))
    w.row("Run every parser and compare their SVOs.", "Compare", (w.check("Compare SVO results across parsers"), 1))
    w.output_row()
    w.bottom()
    return w


if __name__ == "__main__":
    build().show()
