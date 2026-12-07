"""Pilot: Subject-Verb-Object extraction in CustomTkinter (the options of src/SVO_main.py)."""

import ctk_shell as shell


def build():
    w = shell.ToolWindow(
        "Who did what to whom",
        "Extract subject–verb–object triplets from each sentence, then see them as networks, word clouds "
        "and maps.",
        related_tools=["Semantic Role Labeling", "Coreference", "File checking & cleaning", "Shape of stories"],
        tips=["SVO extraction", "Social actors and actions", "Coreference", "Gephi", "Google Earth Pro"],
        videos=["SVO extraction (YouTube)"],
        reminders=["SVO output folders", "SVO default visualization options"],
        width=940,
    )

    extract = w.card("Extraction")
    w.field_label(extract, "Parser").grid(row=0, column=0, sticky="w", padx=(0, 12))
    parser = w.segmented(extract, ["All three", "spaCy", "Stanford CoreNLP", "Stanza", "OpenIE"], "Stanza")
    parser.grid(row=0, column=1, sticky="w")
    shell.help_mark(extract, "Parser", "All three runs spaCy, Stanford CoreNLP and Stanza and compares their "
                                       "triplets. OpenIE extracts open relations through CoreNLP.").grid(
        row=0, column=2, sticky="w", padx=(6, 0))

    coref = w.switch(extract, "Resolve pronouns first (coreference)", False,
                     "Replace he, she, they… with the names they refer to, so they count as subjects and objects. "
                     "Stanford CoreNLP, slow on a large corpus.")
    coref.grid(row=1, column=0, columnspan=3, sticky="w", pady=(12, 0))
    edit = w.check(extract, "Let me correct the result by hand", False)
    edit.grid(row=2, column=0, columnspan=3, sticky="w", padx=(46, 0), pady=(4, 0))
    edit.widget.configure(state="disabled")
    coref.widget.configure(command=lambda: edit.widget.configure(state="normal" if coref.var.get() else "disabled"))

    words = w.card("Subjects, verbs and objects",
                   "Lemmatize turns each word into its dictionary form (ran → run). Filter keeps only the words "
                   "in a list: social actors for subjects and objects, social actions for verbs.")
    for column, (name, list_name, filtered) in enumerate((
        ("Subjects", "social-actor-list.csv", True),
        ("Verbs", "social-action-list.csv", True),
        ("Objects", "social-actor-list.csv", False),
    )):
        group = shell.ctk.CTkFrame(words, fg_color=shell.FIELD, corner_radius=10)
        group.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 10, 0))
        words.grid_columnconfigure(column, weight=1, uniform="svo")
        shell.ctk.CTkLabel(group, text=name, font=shell.font(14, "bold"), text_color=shell.TEXT).pack(
            anchor="w", padx=14, pady=(10, 6))
        w.check(group, "Lemmatize", True).pack(anchor="w", padx=14, pady=2)
        keep = w.check(group, "Keep only words in", filtered)
        keep.pack(anchor="w", padx=14, pady=2)
        chosen = shell.ctk.CTkFrame(group, fg_color="transparent")
        chosen.pack(anchor="w", fill="x", padx=(40, 10), pady=(0, 12))
        file_label = shell.ctk.CTkLabel(chosen, text=list_name, font=shell.font(12),
                                        text_color=shell.TEXT if filtered else shell.MUTED)
        file_label.pack(side="left")
        shell.link(chosen, "Change…", lambda n=name: w.say("Picks another list for " + n.lower() + ".")).pack(
            side="left")

    also, show = w.cards("Also find", "Show the results as")
    w.check(also, "Gender of subjects and objects", False, "Via Stanford CoreNLP.").pack(anchor="w", pady=3)
    w.check(also, "Who is quoted, and who speaks", False, "Via Stanford CoreNLP.").pack(anchor="w", pady=3)
    w.check(show, "A network of who acts on whom (Gephi, Sankey)", True).pack(anchor="w", pady=3)
    w.check(show, "Maps of where (Google Earth Pro, Google Maps)", True).pack(anchor="w", pady=3)
    w.check(show, "Subjects moving in time and space", False).pack(anchor="w", pady=3)

    w.footer()
    return w


if __name__ == "__main__":
    build().show()
