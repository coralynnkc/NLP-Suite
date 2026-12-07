"""Second pilot: Sentiment analysis, the Tk window's rows and labels in the v2 shell."""

import ctk_shell_v2 as shell


def build():
    w = shell.ToolWindow(
        "Sentiment analysis", "Score the sentiment of each sentence with a language model or a dictionary.",
        tips=["Sentiment analysis", "BERT", "VADER", "NRC", "Shape of stories"])
    more = shell.ctk.CTkFrame(w.body, fg_color="transparent")
    w.check("GUIs available for more analyses", parent=more).pack(side="left", padx=(0, 18))
    menu = w.dropdown(more, ["Shape of stories", "Sentiments/emotions (ALL options)"], width=220)
    menu.configure(state="disabled")
    menu.pack(side="left")
    w.row("Tick to pick another GUI that takes these results further.", "More analyses", more)
    more.grid_configure(columnspan=3)
    w.row("Each document's mean and median sentence score.", "Mean/median",
          (w.check("Calculate sentence mean", True), 1), (w.check("Calculate sentence median", True), 2))
    algorithm = shell.ctk.CTkFrame(w.body, fg_color="transparent")
    w.label("Select sentiment analysis algorithm", parent=algorithm).pack(side="left", padx=(0, 14))
    w.dropdown(algorithm, ["All", "BERT", "ANEW", "Hedonometer", "NRC", "VADER", "SentiWordNet"],
               width=160).pack(side="left")
    w.row("BERT reads each sentence in context; the dictionaries score the words they know. All runs each one.",
          "Algorithm", algorithm)
    algorithm.grid_configure(columnspan=3)
    for text, enabled, tip in (
        ("Do sentiments fluctuate across a document (Sentiment scores by sentence index)", False,
         "Scores by sentence number, charted per document."),
        ("Do sentiments fluctuate across documents (Open 'Shape of stories' GUI)", False,
         "Opens Shape of stories."),
        ("Do sentiments fluctuate across actors and/or locations? (Sentiment scores by NER values)", True,
         "Scores by the people and places NER finds."),
    ):
        box = w.check(text, enabled=enabled)
        w.row(tip, "Fluctuation", (box, 1, 28))
        box.grid_configure(columnspan=3)
    w.row("Every sentiment and emotion tool in one GUI.", "ALL options",
          w.button(w.body, "Sentiments/emotions (ALL options GUI)"))
    w.output_row()
    w.bottom()
    return w


if __name__ == "__main__":
    build().show()
