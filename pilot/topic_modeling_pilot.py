"""Pilot: Topic modeling in CustomTkinter (the options of src/topic_modeling_main.py). Only the options of the
chosen method are shown, where the Tk window lists all three methods' options at once."""

import ctk_shell as shell

METHODS = ["BERTopic", "MALLET", "Gensim"]
ABOUT = {
    "BERTopic": "Groups documents by meaning with a language model, then names each group by its typical words. "
                "Best for short texts.",
    "MALLET": "LDA, the classic topic model: each document is a mix of topics, each topic a mix of words. Needs "
              "MALLET and Java (Setup › External software).",
    "Gensim": "LDA in Python, no external software. Slower than MALLET on a large corpus.",
}


def build():
    w = shell.ToolWindow(
        "Topic modeling",
        "Find the themes that run through a corpus, and which documents lean on each.",
        related_tools=["Word embeddings", "Semantic analysis (all tools)", "File pre-processing"],
        tips=["Topic modeling", "BERTopic", "MALLET", "Gensim"],
        reminders=["Topic modeling needs a corpus of many documents"],
    )

    model = w.card("Model")
    w.field_label(model, "Number of topics").grid(row=0, column=0, sticky="w", padx=(0, 12))
    topics = shell.ctk.CTkEntry(model, width=64, height=30, font=shell.font(13), corner_radius=8,
                                border_color=shell.CARD_BORDER, fg_color=shell.FIELD, justify="center")
    topics.insert(0, "20")
    topics.grid(row=0, column=1, sticky="w")
    w.field_label(model, "Method").grid(row=1, column=0, sticky="w", padx=(0, 12), pady=(12, 0))

    about = shell.ctk.CTkLabel(model, text="", font=shell.font(12), text_color=shell.MUTED, justify="left",
                               anchor="w", wraplength=640)
    options = shell.ctk.CTkFrame(model, fg_color="transparent")

    def show_method(name):
        about.configure(text=ABOUT[name])
        for child in options.winfo_children():
            child.destroy()
        if name == "BERTopic":
            w.check(options, "Split documents into sentences", False,
                    "Better when the corpus has a few long documents.").pack(anchor="w", pady=2)
        elif name == "MALLET":
            w.check(options, "Optimize topic intervals", True,
                    "Let MALLET re-estimate how common each topic is while it trains.").pack(anchor="w", pady=2)
        else:
            w.check(options, "Remove stopwords", True).pack(anchor="w", pady=2)
            w.check(options, "Lemmatize nouns, verbs, adverbs and adjectives", True).pack(anchor="w", pady=2)
            w.check(options, "Use nouns only", False).pack(anchor="w", pady=2)

    method = w.segmented(model, METHODS, "MALLET", command=show_method)
    method.grid(row=1, column=1, columnspan=2, sticky="w", pady=(12, 0))
    about.grid(row=2, column=1, columnspan=2, sticky="w", pady=(6, 4))
    options.grid(row=3, column=1, columnspan=2, sticky="w")
    show_method("MALLET")

    w.footer(run_check=lambda: "" if topics.get().isdigit() and int(topics.get()) > 1
             else "Enter a whole number of topics, 2 or more.")
    topics.bind("<KeyRelease>", w.refresh)
    return w


if __name__ == "__main__":
    build().show()
