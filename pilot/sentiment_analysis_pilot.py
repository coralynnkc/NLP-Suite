"""Pilot: Sentiment analysis in CustomTkinter (the options of src/sentiment_analysis_main.py)."""

import ctk_shell as shell

ALGORITHMS = [
    "All algorithms",
    "BERT (English)",
    "BERT (multilingual)",
    "ANEW",
    "Hedonometer",
    "NRC (emotion wheel)",
    "VADER",
    "Character emotion arcs (NER + NRC)",
    "Legacy: Stanford CoreNLP",
    "Legacy: Stanza",
    "Legacy: spaCy (TextBlob)",
    "Legacy: SentiWordNet",
]


def build():
    w = shell.ToolWindow(
        "Sentiment analysis",
        "Score how positive or negative each sentence is, with a language model or a dictionary, and chart how "
        "it changes.",
        related_tools=["Shape of stories", "Sentiments & emotions (all tools)", "File pre-processing",
                       "Document statistics"],
        tips=["Sentiment analysis", "BERT", "VADER", "NRC", "Shape of stories"],
        reminders=["Sentiment analysis output", "BERT runs slowly on a CPU"],
    )

    method, measures = w.cards("Method", "For each document")
    w.field_label(method, "Algorithm").grid(row=0, column=0, sticky="w", padx=(0, 12))
    w.dropdown(method, ALGORITHMS, width=260).grid(row=0, column=1, sticky="w")
    shell.help_mark(method, "Method", "A language model (BERT) reads each sentence in context. A dictionary (ANEW, "
                                      "VADER, NRC…) adds up the scores of the words it knows. All algorithms runs "
                                      "each one, to compare them.").grid(row=0, column=2, padx=(6, 0))
    w.check(measures, "Mean sentence score", True).pack(anchor="w", pady=3)
    w.check(measures, "Median sentence score", True).pack(anchor="w", pady=3)

    questions = w.card("Questions to ask of the scores")
    w.check(questions, "How does sentiment move through each document?", False,
            "Scores by sentence number, charted for each document.").grid(row=0, column=0, sticky="w", pady=3)
    w.check(questions, "How does it differ across actors and places?", False,
            "Scores by the people and locations NER finds in each sentence.").grid(row=1, column=0, sticky="w",
                                                                                  pady=3)
    hint = shell.ctk.CTkFrame(questions, fg_color="transparent")
    hint.grid(row=2, column=0, sticky="w", pady=(6, 0))
    w.field_label(hint, "Comparing whole documents?").pack(side="left")
    shell.link(hint, "Shape of stories →", lambda: w.say("Opens Shape of stories.")).pack(side="left")

    w.footer()
    return w


if __name__ == "__main__":
    build().show()
