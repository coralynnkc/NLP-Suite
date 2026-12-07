"""Second pilot: Topic modeling, the Tk window's rows and labels in the v2 shell."""

import ctk_shell_v2 as shell


SUB_HELP = {
    "Split documents into sentences": "Model each sentence as its own document. Better when the corpus is a few long "
                                      "documents.",
    "Optimize topic intervals": "Let MALLET re-estimate how common each topic is while it trains.",
}


def build():
    w = shell.ToolWindow(
        "Topic modeling", "Find the topics that run through a corpus with BERTopic, MALLET or Gensim.",
        tips=["Topic modeling", "BERTopic", "MALLET", "Gensim"])
    topics = shell.ctk.CTkFrame(w.body, fg_color="transparent")
    w.label("Number of topics", parent=topics).pack(side="left", padx=(0, 14))
    entry = shell.ctk.CTkEntry(topics, width=56, height=30, font=shell.font(13), corner_radius=6, border_width=1,
                               border_color=shell.BUTTON_BORDER, fg_color="white", text_color=shell.TEXT,
                               justify="center")
    entry.insert(0, "20")
    entry.pack(side="left", pady=(2, 0))  # CTkEntry sits 2px above a CTkLabel of the same height on the Mac
    w.row("How many topics each model finds.", "Number of topics", topics)
    methods = []
    for method, subs in (
        ("Topic modeling (via BERTopic)",
         [("Split documents into sentences (recommended for datasets consisting of a small number of long "
           "documents)", False, 28)]),
        ("Topic modeling (via MALLET)", [("Optimize topic intervals", True, 28)]),
        ("Topic modeling (via Gensim)", [("Remove stopwords", True, 28),
                                         ("Lemmatize words (Nouns, verbs, adverbs, adjectives)", True, 28),
                                         ("Use nouns only (lemmatized)", False, 56)]),
    ):
        box = w.check(method, command=lambda: w.refresh())
        methods.append(box)
        w.row("Run " + method.split("via ")[1].rstrip(")") + ".", method, (box, 1, 0))
        for text, value, indent in subs:
            sub = w.check(text, value)
            w.row(SUB_HELP.get(text.split(" (")[0]), text, (sub, 1, indent))
            sub.grid_configure(columnspan=3)
    w.output_row()

    def reason():
        if not (entry.get().isdigit() and int(entry.get()) > 1):
            return "Enter a whole number of topics, 2 or more."
        if not any(m.var.get() for m in methods):
            return "Tick at least one topic model to run."
        return ""

    w.bottom(run_check=reason)
    entry.bind("<KeyRelease>", w.refresh)
    return w


if __name__ == "__main__":
    build().show()
