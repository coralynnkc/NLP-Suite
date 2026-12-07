"""Pilot: the NLP menu, in the familiar pilots' style (red on the one main action only).

Kept from the menu: the logo and version, About / Release history / NLP Suite team / How to cite, the Setup
card with its three rows and Start here, the tool browser (search, categories, tools, the selected tool and
Open), and the bottom row (Read Me, Watch videos, Open TIPS files, Reminders, Close). The tool lists are the
real ones, from constants_util and NLP_menu_tools_util.

Changed:
* The welcome text goes: it is about a RUN button and ⓘ marks the menu does not have.
* Red was on nine things (four About buttons, three Set up buttons, both Start here buttons, the selected
  category); now it is on Open only, the one action the menu exists for, and only when a tool is picked.
* The About links are plain text; Set up and Start here are neutral buttons; the selected category and tool
  are a grey fill with bold text.
* Setup says what is set (corpus_txt → NLP_output, Stanza · English) and, when something is missing, what
  (MALLET, Gephi), in amber: missing software is something to do, not an error. "csv" becomes ↗ (open the
  settings file) and "?" the ⓘ every tool window uses.
* Section headings in sentence case, not grey capitals.
"""

import os
import sys
import tkinter as tk
import tkinter.messagebox as mb

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))

import constants_util  # noqa: E402  (plain lists, no side effects)
import customtkinter as ctk  # noqa: E402
import NLP_menu_tools_util  # noqa: E402
from ctk_shell_v2 import (  # noqa: E402
    BUTTON_BORDER, CARD, CARD_BORDER, FIELD, FIELD_HOVER, MUTED, TEXT, WINDOW_BG, Tooltip, brand, font,
)

RED, RED_HOVER = "#b10a0a", "#8f0808"
GREEN = "#2e7d32"
AMBER = "#b25e00"  # 4.6:1 on white
SELECTED = "#e9e9ee"
WIDTH, HEIGHT = 1180, 760

CATEGORIES = [
    ("Corpus", "Tools that apply to a corpus only: a folder of files.", constants_util.NLP_Suite_corpus_tools_menu),
    ("Corpus / document", "Tools that apply to a corpus or a single document.",
     constants_util.NLP_Suite_corpus_document_tools_menu),
    ("Sentence", "Tools that report results by sentence.", ["Sentence analysis (ALL options GUI)"]),
    ("Data & files", "Check, convert, find, match and rename files; query databases.",
     constants_util.NLP_Suite_data_file_handling_tools_menu),
    ("Pre-processing", "Check and clean documents before analyzing them.",
     constants_util.NLP_Suite_pre_processing_tools_menu),
    ("Statistics", "Summary statistics for csv and txt files.",
     ["Statistics (csv files)", "Corpus/document(s) statistics (Sentences, words, lines)",
      "Corpus/document(s) statistics (Nouns, verbs, adjectives, pronouns, ...)", "N-grams & Co-occurrences"]),
    ("Visualization", "Charts, maps and networks.", constants_util.NLP_Suite_visualization_tools_menu),
]
GROUPS = [("Linguistic analysis", ["Corpus", "Corpus / document", "Sentence"]),
          ("General utility", ["Data & files", "Pre-processing", "Statistics", "Visualization"])]


class AllAvailable(dict):
    def __missing__(self, key):
        return ["pilot.py", 0]


CATALOG = NLP_menu_tools_util.build_catalog([(n, items) for n, _, items in CATEGORIES], AllAvailable())


ACRONYMS = {"nlp", "conll", "html", "csv", "svo", "ner", "bert", "srl", "kml", "gis", "pdf", "txt", "db", "sql"}


def sentence_case(text):
    words = text.lower().split()
    words = [w.upper() if w.strip("()&,") in ACRONYMS else w for w in words]
    return " ".join(words)[:1].upper() + " ".join(words)[1:]


def say(text):
    mb.showinfo("NLP Suite", text + "\n\n(Pilot: not wired to the app.)")


def outline(parent, text, command=None, width=0, height=30, size=13):
    return ctk.CTkButton(parent, text=text, width=width, height=height, font=font(size), fg_color=CARD,
                         border_width=1, border_color=BUTTON_BORDER, text_color=TEXT, hover_color=FIELD,
                         corner_radius=6, command=command or (lambda: say("Opens " + text + ".")))


def plain(parent, text, width=0, size=13, command=None):
    return ctk.CTkButton(parent, text=text, width=width, height=28, font=font(size), fg_color="transparent",
                         text_color=TEXT, hover_color=FIELD_HOVER, corner_radius=6,
                         command=command or (lambda: say("Opens " + text + ".")))


def help_mark(parent, text):
    mark = ctk.CTkLabel(parent, text="ⓘ", font=font(14), text_color=MUTED, width=18, cursor="hand2")
    Tooltip(mark, text)
    return mark


class Menu:
    def __init__(self):
        self.root = ctk.CTk(fg_color=WINDOW_BG)
        self.root.title("NLP Suite")
        self.width, self.height = WIDTH, HEIGHT
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(1, weight=1)
        self.header()
        body = ctk.CTkFrame(self.root, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew", padx=20)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)
        self.setup(body)
        self.browser(body)
        self.bottom()
        self.show_category("Corpus / document")
        self.select(self.shown[0])

    # --- header -------------------------------------------------------------------------------------------
    def header(self):
        bar = ctk.CTkFrame(self.root, fg_color="transparent")
        bar.grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 12))
        bar.grid_columnconfigure(1, weight=1)
        brand(bar).grid(row=0, column=0, rowspan=2, sticky="w", padx=(0, 22))
        ctk.CTkLabel(bar, text="Pick a tool", font=font(20, "bold"), text_color=TEXT, anchor="w").grid(
            row=0, column=1, sticky="sw")
        ctk.CTkLabel(bar, text="Set up once on the left, then search or browse the tools on the right.",
                     font=font(13), text_color=MUTED, anchor="w").grid(row=1, column=1, sticky="nw")
        links = ctk.CTkFrame(bar, fg_color="transparent")
        links.grid(row=0, column=2, rowspan=2, sticky="e")
        for text in ("About", "Release history", "NLP Suite team", "How to cite"):
            plain(links, text).pack(side="left", padx=(6, 0))

    # --- setup --------------------------------------------------------------------------------------------
    def setup(self, body):
        card = ctk.CTkFrame(body, fg_color=CARD, border_color=CARD_BORDER, border_width=1, corner_radius=10,
                            width=360)
        card.grid(row=0, column=0, sticky="nw", padx=(0, 14))
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=16, pady=14)
        inner.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(inner, text="Setup", font=font(17, "bold"), text_color=TEXT).grid(
            row=0, column=0, columnspan=4, sticky="w", pady=(0, 6))
        rows = (
            ("Input & output", True, "corpus_txt → NLP_output", "NLP_default_IO_config.csv",
             "The input file or folder (your corpus) and the output folder every tool uses."),
            ("Parser & language", True, "Stanza · English", "NLP_default_package_language_config.csv",
             "The NLP package (spaCy, Stanford CoreNLP, Stanza) and the language of your corpus."),
            ("External software", False, "Missing: MALLET, Gephi", "NLP_setup_external_software_config.csv",
             "Where Stanford CoreNLP, MALLET, Java, WordNet, Gephi and Google Earth Pro are installed. Only the "
             "tools that use them need them."),
        )
        for i, (title, ready, status, config, help_text) in enumerate(rows, start=1):
            ctk.CTkLabel(inner, text="●", font=font(14), text_color=GREEN if ready else AMBER, width=16).grid(
                row=i, column=0, sticky="nw", pady=(10, 0), padx=(0, 8))
            text = ctk.CTkFrame(inner, fg_color="transparent")
            text.grid(row=i, column=1, sticky="w", pady=(8, 0))
            ctk.CTkLabel(text, text=title, font=font(14, "bold"), text_color=TEXT, height=20).pack(anchor="w")
            ctk.CTkLabel(text, text=status, font=font(12), text_color=MUTED if ready else AMBER, height=18).pack(
                anchor="w")
            outline(inner, "Set up…", width=78).grid(row=i, column=2, padx=(8, 4), pady=(8, 0))
            opener = plain(inner, "↗", width=28, command=lambda c=config: say("Opens " + c + "."))
            opener.grid(row=i, column=3, pady=(8, 0))
            Tooltip(opener, "Open " + config)
            help_mark(inner, help_text).grid(row=i, column=4, padx=(2, 0), pady=(8, 0))
        ctk.CTkFrame(inner, fg_color=CARD_BORDER, height=1).grid(row=4, column=0, columnspan=5, sticky="ew",
                                                                  pady=16)
        ctk.CTkLabel(inner, text="Start here", font=font(15, "bold"), text_color=TEXT).grid(
            row=5, column=0, columnspan=5, sticky="w")
        outline(inner, "Corpus profiler: what's in your corpus?", height=36).grid(
            row=6, column=0, columnspan=5, sticky="ew", pady=(8, 2))
        ctk.CTkLabel(inner, text="A first look at a new corpus, with sensible defaults.", font=font(12),
                     text_color=MUTED).grid(row=7, column=0, columnspan=5, sticky="w", pady=(0, 8))
        outline(inner, "Which tools work with my corpus language?", height=36).grid(
            row=8, column=0, columnspan=5, sticky="ew")

    # --- tool browser -------------------------------------------------------------------------------------
    def browser(self, body):
        card = ctk.CTkFrame(body, fg_color=CARD, border_color=CARD_BORDER, border_width=1, corner_radius=10)
        card.grid(row=0, column=1, sticky="nsew")
        card.grid_columnconfigure(1, weight=1)
        card.grid_rowconfigure(1, weight=1)
        self.search = ctk.CTkEntry(card, height=36, font=font(14), corner_radius=8, border_color=BUTTON_BORDER,
                                   fg_color=CARD, text_color=TEXT,
                                   placeholder_text="Search all tools (topic, sentiment, word sense…)")
        self.search.grid(row=0, column=0, columnspan=2, sticky="ew", padx=14, pady=(14, 8))
        self.search.bind("<KeyRelease>", lambda e: self.do_search())
        cats = ctk.CTkFrame(card, fg_color="transparent")
        cats.grid(row=1, column=0, rowspan=2, sticky="nsw", padx=(10, 8), pady=(0, 12))
        self.cat_buttons = {}
        for group, names in GROUPS:
            ctk.CTkLabel(cats, text=group, font=font(12, "bold"), text_color=MUTED, height=22).pack(
                anchor="w", padx=8, pady=(8, 2))
            for name in names:
                b = ctk.CTkButton(cats, text=name, anchor="w", width=170, height=32, font=font(13),
                                  corner_radius=6, fg_color="transparent", hover_color=FIELD, text_color=TEXT,
                                  command=lambda n=name: self.show_category(n))
                b.pack(anchor="w")
                self.cat_buttons[name] = b
        self.list = ctk.CTkScrollableFrame(card, fg_color="transparent", corner_radius=0)
        self.list.grid(row=1, column=1, sticky="nsew", padx=(0, 8))
        self.list.grid_columnconfigure(0, weight=1)
        detail = ctk.CTkFrame(card, fg_color=FIELD, corner_radius=8)
        detail.grid(row=2, column=1, sticky="ew", padx=(0, 14), pady=(6, 14))
        detail.grid_columnconfigure(0, weight=1)
        self.d_name = ctk.CTkLabel(detail, text="", font=font(14, "bold"), text_color=TEXT, anchor="w")
        self.d_name.grid(row=0, column=0, sticky="ew", padx=14, pady=(10, 0))
        self.d_info = ctk.CTkLabel(detail, text="", font=font(12), text_color=MUTED, anchor="w", justify="left",
                                   wraplength=520)
        self.d_info.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 10))
        self.open = ctk.CTkButton(detail, text="Open", width=96, height=34, font=font(14, "bold"), fg_color=RED,
                                  hover_color=RED_HOVER, text_color_disabled="#6b6b70", corner_radius=6,
                                  command=lambda: say("Opens " + self.selected["name"] + "."))
        self.open.grid(row=0, column=1, rowspan=2, padx=12)
        self.rows, self.shown, self.selected = [], [], None

    def fill(self, entries, sections=True):
        for w in self.rows:
            w.destroy()
        self.rows, self.shown, self.buttons = [], entries, {}
        section, r = None, 0
        for e in entries:
            if sections and e["section"] and e["section"] != section:
                section = e["section"]
                label = ctk.CTkLabel(self.list, text=sentence_case(section),
                                     font=font(13, "bold"), text_color=TEXT, anchor="w")
                label.grid(row=r, column=0, sticky="w", padx=10, pady=(12 if r else 2, 2))
                self.rows.append(label)
                r += 1
            b = ctk.CTkButton(self.list, text=e["name"], anchor="w", height=30, font=font(13), corner_radius=6,
                              fg_color="transparent", hover_color=FIELD, text_color=TEXT,
                              command=lambda e=e: self.select(e))
            b.grid(row=r, column=0, sticky="ew")
            self.rows.append(b)
            self.buttons[e["label"]] = b
            r += 1

    def show_category(self, name):
        for n, b in self.cat_buttons.items():
            b.configure(fg_color=SELECTED if n == name else "transparent",
                        font=font(13, "bold" if n == name else "normal"))
        self.fill([e for e in CATALOG if e["category"] == name])
        self.select(None, category=name)

    def do_search(self):
        q = self.search.get().strip().lower()
        if not q:
            return
        hits = [e for e in CATALOG if q in (e["name"] + " " + e["description"]).lower()]
        for b in self.cat_buttons.values():
            b.configure(fg_color="transparent", font=font(13))
        self.fill(hits, sections=False)
        self.select(None, category=None, count=len(hits))

    def select(self, entry, category=None, count=None):
        if self.selected and self.selected["label"] in getattr(self, "buttons", {}):
            self.buttons[self.selected["label"]].configure(fg_color="transparent", font=font(13))
        self.selected = entry
        if entry:
            self.buttons[entry["label"]].configure(fg_color=SELECTED, font=font(13, "bold"))
            self.d_name.configure(text=entry["name"])
            self.d_info.configure(text=entry["description"] or "")
            self.open.configure(state="normal", fg_color=RED)
        else:
            self.d_name.configure(text=category or "%d tools match" % (count or 0))
            self.d_info.configure(text=next((d for n, d, _ in CATEGORIES if n == category), "Pick one to open it.")
                                  if category else "Pick one to open it.")
            self.open.configure(state="disabled", fg_color="#d6d6da")

    # --- bottom -------------------------------------------------------------------------------------------
    def bottom(self):
        bar = ctk.CTkFrame(self.root, fg_color="transparent")
        bar.grid(row=2, column=0, sticky="ew", padx=20, pady=16)
        bar.grid_columnconfigure(1, weight=1)
        left = ctk.CTkFrame(bar, fg_color="transparent")
        left.grid(row=0, column=0, sticky="w")
        outline(left, "Read Me", width=96).pack(side="left", padx=(0, 8))
        for values, width in ((["Watch videos", "Introduction to the NLP Suite"], 140),
                              (["Open TIPS files", "NLP Suite overview", "Corpus profiler"], 150),
                              (["Reminders", "NLP menu"], 120)):
            ctk.CTkOptionMenu(left, values=values, width=width, height=30, font=font(13), dropdown_font=font(13),
                              fg_color=FIELD, button_color=FIELD, button_hover_color=FIELD_HOVER, text_color=TEXT,
                              dropdown_fg_color=CARD, dropdown_text_color=TEXT, dropdown_hover_color=FIELD,
                              corner_radius=6).pack(side="left", padx=(0, 8))
        ctk.CTkButton(bar, text="Close", width=92, height=34, font=font(14), fg_color=CARD, border_width=1,
                      border_color=BUTTON_BORDER, text_color=TEXT, hover_color=FIELD, corner_radius=6,
                      command=self.root.destroy).grid(row=0, column=2, sticky="e")

    def show(self):
        self.root.geometry("%dx%d" % (WIDTH, HEIGHT))
        self.root.mainloop()


def build():
    menu = Menu()
    menu.root.geometry("%dx%d" % (WIDTH, HEIGHT))
    return menu


if __name__ == "__main__":
    build().show()
