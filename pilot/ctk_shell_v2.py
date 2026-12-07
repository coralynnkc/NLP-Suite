"""Second pilot shell: the Tk window as it is, tidied, so people who know it still find everything.

Kept from the Tk window: the logo and version at the top left, every option row in the same order with the
same label, the ⓘ column on the left, the I/O buttons (Setup INPUT/OUTPUT configuration, Default I/O
configuration, Paste text…), the "Open output files" row with the chart menus and Data tools, and the bottom
row (Read Me, Watch videos, Open TIPS files, Setup, Run, Close).

Changed: the five-line welcome text goes (the window title and one line say what the tool is); the four ↗
buttons with no label become one ↗ beside each path they open; options sit on a white card with more room
between rows; Run and Close join the bottom row instead of a row of their own.

Colour: no red except in the logo. Red reads as an error or a destructive action, and red–green colour
blindness makes it hard to tell from the greys around it. The one colour is a blue, for checked boxes, the
Run button and links; a disabled Run is grey, and the reason it is disabled is written next to it.
"""

import os
import tkinter as tk
import tkinter.messagebox as mb

import customtkinter as ctk
from PIL import Image

ctk.set_appearance_mode("light")

HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(os.path.dirname(HERE), "lib", "images", "logo.png")

ACCENT = "#1f5fbf"  # 6.1:1 on white
ACCENT_HOVER = "#184c99"
WINDOW_BG = "#f3f3f5"
CARD = "#ffffff"
CARD_BORDER = "#e0e0e4"
TEXT = "#1f1f1f"
MUTED = "#5f5f66"
FIELD = "#f1f1f3"
FIELD_HOVER = "#e6e6ea"
BUTTON_BORDER = "#c9c9ce"

PAD = 20

# NLP_PILOT_PALETTE=red-run: red earned by the one main action (Run) only, ticks in near-black.
RUN, RUN_HOVER = ACCENT, ACCENT_HOVER
if os.environ.get("NLP_PILOT_PALETTE") == "red-run":
    RUN, RUN_HOVER = "#b10a0a", "#8f0808"
    ACCENT, ACCENT_HOVER = "#2b2d33", "#000000"


def logo_image(width=66):
    """The logo cropped to its artwork (logo.png has a wide transparent border), at a given width."""
    logo = Image.open(LOGO)
    logo = logo.crop(logo.getbbox())
    return ctk.CTkImage(logo, size=(width, round(logo.height * width / logo.width)))


def brand(parent):
    """Logo centred over the version line."""
    frame = ctk.CTkFrame(parent, fg_color="transparent")
    ctk.CTkLabel(frame, image=logo_image(), text="").pack(anchor="center")
    ctk.CTkLabel(frame, text="1.6.56 (up to date)", font=font(11), text_color=MUTED).pack(anchor="center",
                                                                                         pady=(2, 0))
    return frame


def select_button(parent, values, value=None, width=0, title=None, command=None):
    """A menu as an outlined button with a small \u25be after its label, like Read Me beside it.

    With title, the button keeps that label and each entry is an action (Open TIPS files, Setup); None in values
    is a separator. Without it, the button shows the chosen value (Excel, Bar chart), kept in .var."""
    var = tk.StringVar(value=value or values[0])
    button = ctk.CTkButton(parent, text=(title or var.get()) + "  \u25be", width=width, height=30, font=font(13),
                           fg_color=CARD, border_width=1, border_color=BUTTON_BORDER, text_color=TEXT,
                           text_color_disabled="#9a9aa0", hover_color=FIELD, corner_radius=6,
                           anchor="w" if width else "center")
    menu = tk.Menu(button, tearoff=0)

    def pick(v):
        if title is None:
            var.set(v)
            button.configure(text=v + "  \u25be")
        if command:
            command(v)

    for v in values:
        if v is None:
            menu.add_separator()
        else:
            menu.add_command(label=v, command=lambda v=v: pick(v))
    button.configure(command=lambda: menu.tk_popup(button.winfo_rootx(), button.winfo_rooty() + button.winfo_height()))
    button.var = var
    return button


def font(size=13, weight="normal", family=None):
    return ctk.CTkFont(size=size, weight=weight, **({"family": family} if family else {}))


class Tooltip:
    def __init__(self, widget, text):
        self.widget, self.text, self.tip = widget, text, None
        widget.bind("<Enter>", self.show, add="+")
        widget.bind("<Leave>", self.hide, add="+")

    def show(self, _event=None):
        if self.tip:
            return
        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        self.tip.wm_geometry("+%d+%d" % (self.widget.winfo_rootx(),
                                         self.widget.winfo_rooty() + self.widget.winfo_height() + 6))
        tk.Label(self.tip, text=self.text, justify="left", wraplength=380, background="#24262b",
                 foreground="#f2f3f5", padx=10, pady=7, font=("TkDefaultFont", 12)).pack()

    def hide(self, _event=None):
        if self.tip:
            self.tip.destroy()
            self.tip = None


class ToolWindow:
    def __init__(self, title, description, tips=(), videos=(), data_tools=("Geographic maps", "Wordclouds"),
                 input_dir="corpus_txt", output_dir="NLP_output", width=980):
        self.title = title
        self.width = width
        self.tips, self.videos, self.data_tools = tips, videos, data_tools
        self.root = ctk.CTk(fg_color=WINDOW_BG)
        self.root.title(title)
        self.root.grid_columnconfigure(0, weight=1)
        self._header(title, description)
        self._io(input_dir, output_dir)
        self.card = ctk.CTkFrame(self.root, fg_color=CARD, border_color=CARD_BORDER, border_width=1,
                                 corner_radius=10)
        self.card.grid(row=2, column=0, sticky="ew", padx=PAD, pady=(0, 12))
        self.body = ctk.CTkFrame(self.card, fg_color="transparent")
        self.body.pack(fill="x", padx=14, pady=10)
        self.body.grid_columnconfigure(0, minsize=28)
        for c in (1, 2, 3):
            self.body.grid_columnconfigure(c, weight=1, uniform="cols")
        self._r = 0

    # --- top ------------------------------------------------------------------------------------------
    def _header(self, title, description):
        bar = ctk.CTkFrame(self.root, fg_color="transparent")
        bar.grid(row=0, column=0, sticky="ew", padx=PAD, pady=(PAD - 4, 12))
        bar.grid_columnconfigure(1, weight=1)
        brand(bar).grid(row=0, column=0, rowspan=2, sticky="w", padx=(0, 22))
        ctk.CTkLabel(bar, text=title, font=font(20, "bold"), text_color=TEXT, anchor="w").grid(
            row=0, column=1, sticky="sw")
        ctk.CTkLabel(bar, text=description + "  Point at any ⓘ for help on its line.", font=font(13),
                     text_color=MUTED, anchor="w", justify="left", wraplength=self.width - 200).grid(
            row=1, column=1, sticky="nw")

    def _io(self, input_dir, output_dir):
        card = ctk.CTkFrame(self.root, fg_color=CARD, border_color=CARD_BORDER, border_width=1, corner_radius=10)
        card.grid(row=1, column=0, sticky="ew", padx=PAD, pady=(0, 12))
        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(fill="x", padx=14, pady=10)
        body.grid_columnconfigure(0, minsize=28)
        body.grid_columnconfigure(2, weight=1)
        self.help(body, "INPUT/OUTPUT", "Setup INPUT/OUTPUT configuration picks the input file or folder and the "
                  "output folder. The menu switches between the default I/O, which every tool shares, and any other "
                  "saved I/O csv config file, to work on another corpus in this tool.").grid(row=0, column=0, sticky="w")
        buttons = ctk.CTkFrame(body, fg_color="transparent")
        buttons.grid(row=0, column=1, columnspan=2, sticky="w")
        self.button(buttons, "Setup INPUT/OUTPUT configuration").pack(side="left", padx=(0, 8))
        self.dropdown(buttons, ["Default I/O configuration", "Select any I/O csv config file"], width=230).pack(
            side="left")
        # the fourth \u2197 of the Tk window: the csv the menu's configuration is saved in
        config = ctk.CTkButton(buttons, text="\u2197", width=30, height=30, font=font(13), fg_color="transparent",
                               text_color=TEXT, hover_color=FIELD_HOVER, corner_radius=6,
                               command=lambda: self.say("Opens NLP_default_IO_config.csv."))
        config.pack(side="left", padx=(2, 8))
        Tooltip(config, "Open NLP_default_IO_config.csv, where this configuration is saved")
        self.button(buttons, "Paste text…").pack(side="left")
        for i, (label, name, where) in enumerate((("INPUT DIR", input_dir, "~/Documents/qtm446"),
                                                   ("OUTPUT DIR", output_dir, "~/Documents/qtm446"))):
            line = ctk.CTkFrame(body, fg_color=FIELD, corner_radius=6)
            line.grid(row=1 + i, column=1, columnspan=2, sticky="ew", pady=(8 if i == 0 else 4, 0))
            ctk.CTkLabel(line, text=label, font=font(12), text_color=MUTED, width=86, anchor="w").pack(
                side="left", padx=(10, 0))
            ctk.CTkLabel(line, text=name, font=font(13, "bold"), text_color=TEXT).pack(side="left")
            ctk.CTkLabel(line, text="  in " + where, font=font(12), text_color=MUTED).pack(side="left")
            opener = ctk.CTkButton(line, text="↗", width=30, height=26, font=font(13), fg_color="transparent",
                                   text_color=TEXT, hover_color=FIELD_HOVER, corner_radius=6,
                                   command=lambda n=name: self.say("Opens " + n + "."))
            opener.pack(side="right", padx=4, pady=2)
            Tooltip(opener, "Open the input folder" if label.startswith("INPUT") else "Open the output folder")

    # --- widgets --------------------------------------------------------------------------------------
    def help(self, parent, title, text):
        mark = ctk.CTkLabel(parent, text="ⓘ", font=font(14), text_color=MUTED, width=18, cursor="hand2")
        Tooltip(mark, text)
        mark.bind("<Button-1>", lambda e: mb.showinfo(title, text))
        return mark

    def button(self, parent, text, command=None, width=0):
        return ctk.CTkButton(parent, text=text, width=width, height=30, font=font(13), fg_color=CARD,
                             border_width=1, border_color=BUTTON_BORDER, text_color=TEXT, hover_color=FIELD,
                             corner_radius=6, command=command or (lambda: self.say("Opens " + text + ".")))

    def check(self, text, value=False, enabled=True, command=None, parent=None):
        var = tk.BooleanVar(value=value)
        box = ctk.CTkCheckBox(parent or self.body, text=text, variable=var, font=font(13), text_color=TEXT,
                              text_color_disabled="#8a8a90", fg_color=ACCENT, hover_color=ACCENT_HOVER,
                              border_color="#8a8a90", checkbox_width=16, checkbox_height=16, border_width=2,
                              corner_radius=4, command=command, state="normal" if enabled else "disabled")
        box.var = var
        return box

    def dropdown(self, parent, values, value=None, width=0, command=None, title=None):
        # sized to its text, so the \u25be sits right after the value (width is kept for the callers' sake)
        return select_button(parent, values, value, 0, title, command)

    def label(self, text, bold=False, parent=None):
        return ctk.CTkLabel(parent or self.body, text=text, font=font(13, "bold" if bold else "normal"),
                            text_color=TEXT, anchor="w")

    # --- rows -----------------------------------------------------------------------------------------
    def row(self, help_text=None, title="", *cells):
        """One option row: its ⓘ, then (widget, column, indent) cells; column 1..3."""
        r = self._r
        self._r += 1
        if help_text:
            self.help(self.body, title, help_text).grid(row=r, column=0, sticky="w", pady=5)
        for cell in cells:
            widget, column, indent = (cell + (0,))[:3] if isinstance(cell, tuple) else (cell, 1, 0)
            widget.grid(row=r, column=column, columnspan=3 if len(cells) == 1 else 1, sticky="w",
                        padx=(indent, 0), pady=5)
        return r

    def output_row(self, charts=True):
        line = ctk.CTkFrame(self.body, fg_color=CARD_BORDER, height=1)
        line.grid(row=self._r, column=0, columnspan=4, sticky="ew", pady=(8, 4))
        self._r += 1
        holder = ctk.CTkFrame(self.body, fg_color="transparent")
        self.open_files = self.check("Open output files", True, parent=holder)
        self.open_files.pack(side="left", padx=(0, 18))
        if charts:
            for values, width in ((["Excel", "Plotly", "No charts"], 110),
                                  (["Bar chart", "Line chart", "Pie chart"], 120),
                                  (["No transformation", "Log", "Min-max", "Z-score"], 160)):
                self.dropdown(holder, values, width=width).pack(side="left", padx=(0, 8))
        self.dropdown(holder, ["Data tools"] + list(self.data_tools), width=120).pack(side="left", padx=(10, 0))
        self.row(None, "Open output files",
                 (holder, 1, 0))
        holder.grid_configure(columnspan=3)

    # --- bottom ---------------------------------------------------------------------------------------
    def bottom(self, run_check=None):
        self.run_check = run_check or (lambda: "")
        bar = ctk.CTkFrame(self.root, fg_color="transparent")
        bar.grid(row=3, column=0, sticky="ew", padx=PAD, pady=(0, PAD))
        bar.grid_columnconfigure(1, weight=1)
        left = ctk.CTkFrame(bar, fg_color="transparent")
        left.grid(row=0, column=0, sticky="w")
        self.button(left, "Read Me", lambda: self.say("Shows what this tool does."), width=96).pack(side="left", padx=(0, 8))
        say = lambda v: self.say("Opens " + v + ".")  # noqa: E731
        if self.videos:
            self.dropdown(left, list(self.videos), title="Watch videos", command=say).pack(side="left", padx=(0, 8))
        self.dropdown(left, list(self.tips), title="Open TIPS files", command=say).pack(side="left", padx=(0, 8))
        self.dropdown(left, ["Setup NLP package (parsers & annotators) and corpus language", "Setup external software",
                             None, "Reminders\u2026"], title="Setup", command=say).pack(side="left")
        right = ctk.CTkFrame(bar, fg_color="transparent")
        right.grid(row=0, column=2, sticky="e")
        self.status = ctk.CTkLabel(right, text="", font=font(12), text_color=TEXT, wraplength=240, justify="right")
        self.status.pack(side="left", padx=(0, 12))
        self.run_button = ctk.CTkButton(right, text="Run", width=92, height=34, font=font(14, "bold"),
                                        fg_color=RUN, hover_color=RUN_HOVER, text_color_disabled="#6b6b70",
                                        corner_radius=6, command=lambda: self.say("Run would start " + self.title
                                                                                  + "."))
        self.run_button.pack(side="left", padx=(0, 8))
        ctk.CTkButton(right, text="Close", width=92, height=34, font=font(14), fg_color=CARD, border_width=1,
                      border_color=BUTTON_BORDER, text_color=TEXT, hover_color=FIELD, corner_radius=6,
                      command=self.root.destroy).pack(side="left")
        self.refresh()

    def refresh(self, *_):
        reason = self.run_check()
        self.status.configure(text=reason)
        self.run_button.configure(state="disabled" if reason else "normal",
                                  fg_color="#d6d6da" if reason else RUN)

    def say(self, text):
        mb.showinfo(self.title, text + "\n\n(Pilot: not wired to the analysis yet.)")

    def show(self):
        self.root.update_idletasks()
        self.root.geometry("%dx%d" % (self.width, self.root.winfo_reqheight()))
        self.root.mainloop()
