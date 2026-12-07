"""The shell of a CustomTkinter tool window, for the pilots in this folder (not used by the app yet).

What goes where, after the 7 Dec review of the Tk windows:

* Header: the tool's name and one line on what it does. On the right, three small menus: the parser and
  language the tool will use (what the Setup menu set), "Open another tool" (what "Data tools" and the
  "GUIs available for more analyses" checkboxes did) and Help (Read Me, TIPS, videos, reminders). The
  welcome block, the logo and the version label are gone from tool windows; the NLP menu keeps them.
* Input and output: one card, each path shown as folder name plus where it is, with ↗ to open it and
  Change… to pick another. Paste text is a link beside the input.
* The tool's own options, in cards with a heading each. A row's help is an ⓘ after its label, not a column
  of marks down the left edge.
* Footer: what happens to the results on the left (open the files, chart package, chart type, transform),
  then why Run is disabled, Close and Run on the right. Nothing else.

The pilots lay out each tool's real options but are not wired to its analysis: Run says what it would do.
"""

import os
import tkinter as tk
import tkinter.messagebox as mb

import customtkinter as ctk

ctk.set_appearance_mode("light")

ACCENT = "#b10a0a"
ACCENT_HOVER = "#8f0808"
WINDOW_BG = "#f5f5f6"
CARD = "#ffffff"
CARD_BORDER = "#e2e2e5"
TEXT = "#1f1f1f"
MUTED = "#5f5f66"  # about 6:1 on white
SOFT_HOVER = "#f4ecec"
FIELD = "#f1f1f3"

PAD = 20  # window edge
GAP = 12  # between cards


def font(size=13, weight="normal"):
    return ctk.CTkFont(size=size, weight=weight)


class Tooltip:
    """Help that shows on hover, under the widget."""

    def __init__(self, widget, text):
        self.widget, self.text, self.tip = widget, text, None
        widget.bind("<Enter>", self.show, add="+")
        widget.bind("<Leave>", self.hide, add="+")

    def show(self, _event=None):
        if self.tip:
            return
        x = self.widget.winfo_rootx()
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 6
        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        self.tip.wm_geometry("+%d+%d" % (x, y))
        tk.Label(
            self.tip, text=self.text, justify="left", wraplength=360, background="#24262b", foreground="#f2f3f5",
            padx=10, pady=7, font=("TkDefaultFont", 12),
        ).pack()

    def hide(self, _event=None):
        if self.tip:
            self.tip.destroy()
            self.tip = None


def menu_button(parent, text, entries, width=None, filled=False):
    """A small button that opens a menu of (label, command) entries; None is a separator."""
    menu = tk.Menu(parent, tearoff=0)
    for entry in entries:
        if entry is None:
            menu.add_separator()
        elif isinstance(entry[1], list):  # a submenu
            sub = tk.Menu(menu, tearoff=0)
            for label, command in entry[1]:
                sub.add_command(label=label, command=command)
            menu.add_cascade(label=entry[0], menu=sub)
        else:
            menu.add_command(label=entry[0], command=entry[1])
    button = ctk.CTkButton(
        parent, text=text + "  ▾", height=30, font=font(13), corner_radius=8,
        fg_color=FIELD if not filled else ACCENT, text_color=TEXT if not filled else "white",
        hover_color="#e6e6ea" if not filled else ACCENT_HOVER, **({"width": width} if width else {}),
    )
    button.configure(command=lambda: menu.tk_popup(button.winfo_rootx(), button.winfo_rooty() + button.winfo_height() + 2))
    return button


def link(parent, text, command):
    return ctk.CTkButton(
        parent, text=text, command=command, height=24, width=0, font=font(13), fg_color="transparent",
        text_color=ACCENT, hover_color=SOFT_HOVER, corner_radius=6,
    )


def help_mark(parent, title, text):
    """The ⓘ after a label: hover for the help, click to keep it open."""
    mark = ctk.CTkLabel(parent, text="ⓘ", font=font(13), text_color=MUTED, width=16, cursor="hand2")
    Tooltip(mark, text)
    mark.bind("<Button-1>", lambda e: mb.showinfo(title, text))
    return mark


class ToolWindow:
    def __init__(self, title, description, parser="Stanza · English", related_tools=(), tips=(), videos=(),
                 reminders=(), input_path="~/Documents/qtm446/corpus_txt", output_path="~/Documents/qtm446/NLP_output",
                 input_kind="Folder of txt files", width=900):
        self.title = title
        self.root = ctk.CTk(fg_color=WINDOW_BG)
        self.root.title(title + " — NLP Suite")
        self.width = width
        self.root.grid_columnconfigure(0, weight=1)
        self._row = 0
        self._header(title, description, parser, related_tools, tips, videos, reminders)
        self._io_card(input_path, output_path, input_kind)

    # --- layout --------------------------------------------------------------------------------------------
    def _place(self, widget, pady=(0, GAP)):
        widget.grid(row=self._row, column=0, sticky="ew", padx=PAD, pady=pady)
        self._row += 1

    def _header(self, title, description, parser, related_tools, tips, videos, reminders):
        bar = ctk.CTkFrame(self.root, fg_color="transparent")
        bar.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(bar, text=title, font=font(22, "bold"), text_color=TEXT, anchor="w").grid(
            row=0, column=0, sticky="w")
        ctk.CTkLabel(bar, text=description, font=font(13), text_color=MUTED, anchor="w", justify="left",
                     wraplength=self.width - 2 * PAD).grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 0))
        right = ctk.CTkFrame(bar, fg_color="transparent")
        right.grid(row=0, column=1, sticky="e")
        parser_menu = menu_button(right, parser, [
            ("Change parser & language…", lambda: self.say("Opens the Parser & language setup.")),
            ("External software…", lambda: self.say("Opens the External software setup.")),
        ])
        parser_menu.pack(side="left", padx=(0, 8))
        Tooltip(parser_menu, "The NLP package and corpus language this tool will use. Set once for every tool.")
        if related_tools:
            menu_button(right, "Open another tool", [
                (name, lambda n=name: self.say("Opens " + n + ".")) for name in related_tools
            ]).pack(side="left", padx=(0, 8))
        help_entries = [("Read Me", lambda: self.say("Shows what this tool does."))]
        if tips:
            help_entries.append(("TIPS", [(t, lambda t=t: self.say("Opens the TIPS page " + t + ".")) for t in tips]))
        if videos:
            help_entries.append(("Videos", [(v, lambda v=v: self.say("Plays " + v + ".")) for v in videos]))
        if reminders:
            help_entries.append(None)
            help_entries.append(("Reminders", [(r, lambda r=r: self.say("Shows the reminder " + r + ", with on/off."))
                                               for r in reminders]))
        menu_button(right, "Help", help_entries, width=84).pack(side="left")
        self._place(bar, pady=(PAD, 14))

    def _path_row(self, card, row, label, path, kind, extra=None):
        ctk.CTkLabel(card, text=label, font=font(13), text_color=MUTED, width=64, anchor="w").grid(
            row=row, column=0, sticky="w", padx=(16, 8), pady=6)
        folder, parent = os.path.basename(path), os.path.dirname(path)
        shown = ctk.CTkFrame(card, fg_color=FIELD, corner_radius=8, height=32)
        shown.grid(row=row, column=1, sticky="ew", pady=6)
        ctk.CTkLabel(shown, text=folder, font=font(13, "bold"), text_color=TEXT).pack(side="left", padx=(12, 6))
        ctk.CTkLabel(shown, text="in " + parent, font=font(12), text_color=MUTED).pack(side="left")
        ctk.CTkLabel(shown, text=kind, font=font(12), text_color=MUTED).pack(side="right", padx=12)
        Tooltip(shown, path)
        buttons = ctk.CTkFrame(card, fg_color="transparent")
        buttons.grid(row=row, column=2, sticky="e", padx=(8, 12))
        opener = ctk.CTkButton(buttons, text="↗", width=32, height=30, font=font(14), fg_color=FIELD,
                               text_color=TEXT, hover_color="#e6e6ea", corner_radius=8,
                               command=lambda: self.say("Opens " + path + "."))
        opener.pack(side="left")
        Tooltip(opener, "Open it in Finder or Explorer")
        link(buttons, "Change…", lambda: self.say("Picks another " + label.lower() + ".")).pack(side="left", padx=(4, 0))
        if extra:
            extra(buttons)

    def _io_card(self, input_path, output_path, input_kind):
        card = self.card()
        card.grid_columnconfigure(1, weight=1)
        self._path_row(card, 0, "Input", input_path, input_kind)
        self._path_row(card, 1, "Output", output_path, "Folder")
        note = ctk.CTkFrame(card, fg_color="transparent")
        note.grid(row=2, column=1, columnspan=2, sticky="w", pady=(0, 10))
        ctk.CTkLabel(note, text="The default input and output of every tool.", font=font(12), text_color=MUTED).pack(
            side="left")
        link(note, "Use different ones here", lambda: self.say("Switches to this tool's own input and output.")).pack(
            side="left", padx=(4, 0))
        ctk.CTkLabel(note, text="·", font=font(12), text_color=MUTED).pack(side="left")
        link(note, "Paste text instead of a file", lambda: self.say("Opens a box to paste text.")).pack(side="left")

    def card(self, heading=None, help_text=None):
        """A white card in the next row; returns its body (grid inside it)."""
        card = ctk.CTkFrame(self.root, fg_color=CARD, border_color=CARD_BORDER, border_width=1, corner_radius=12)
        self._place(card)
        if heading is None:
            card.grid_columnconfigure(0, weight=0)
            return card
        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=16, pady=(10, 0))
        ctk.CTkLabel(top, text=heading, font=font(15, "bold"), text_color=TEXT).pack(side="left")
        if help_text:
            help_mark(top, heading, help_text).pack(side="left", padx=(6, 0))
        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(fill="x", padx=16, pady=(6, 12))
        return body

    def cards(self, *headings):
        """Cards side by side in the next row, one per heading; returns their bodies."""
        row = ctk.CTkFrame(self.root, fg_color="transparent")
        self._place(row)
        bodies = []
        for i, heading in enumerate(headings):
            row.grid_columnconfigure(i, weight=1, uniform="cards")
            card = ctk.CTkFrame(row, fg_color=CARD, border_color=CARD_BORDER, border_width=1, corner_radius=12)
            card.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else GAP, 0))
            ctk.CTkLabel(card, text=heading, font=font(15, "bold"), text_color=TEXT).pack(
                anchor="w", padx=16, pady=(10, 0))
            body = ctk.CTkFrame(card, fg_color="transparent")
            body.pack(fill="x", padx=16, pady=(6, 12))
            bodies.append(body)
        return bodies

    # --- option widgets ------------------------------------------------------------------------------------
    @staticmethod
    def labelled(parent, widget_maker, text, help_text=None, title=""):
        """A frame holding a widget made by widget_maker(frame) and, if given, its ⓘ."""
        holder = ctk.CTkFrame(parent, fg_color="transparent")
        widget = widget_maker(holder, text)
        widget.pack(side="left")
        if help_text:
            help_mark(holder, title or text, help_text).pack(side="left", padx=(6, 0))
        holder.widget = widget
        return holder

    @classmethod
    def check(cls, parent, text, value=False, help_text=None, command=None):
        var = tk.BooleanVar(value=value)
        holder = cls.labelled(parent, lambda f, t: ctk.CTkCheckBox(
            f, text=t, variable=var, font=font(13), text_color=TEXT, fg_color=ACCENT, hover_color=ACCENT_HOVER,
            checkbox_width=18, checkbox_height=18, border_width=2, corner_radius=4, command=command,
        ), text, help_text)
        holder.var = var
        return holder

    @classmethod
    def switch(cls, parent, text, value=False, help_text=None, command=None):
        var = tk.BooleanVar(value=value)
        holder = cls.labelled(parent, lambda f, t: ctk.CTkSwitch(
            f, text=t, variable=var, font=font(13), text_color=TEXT, progress_color=ACCENT, command=command,
            switch_width=34, switch_height=18,
        ), text, help_text)
        holder.var = var
        return holder

    @staticmethod
    def dropdown(parent, values, value=None, width=220, command=None):
        var = tk.StringVar(value=value or values[0])
        menu = ctk.CTkOptionMenu(
            parent, values=values, variable=var, width=width, height=30, font=font(13), dropdown_font=font(13),
            fg_color=FIELD, button_color=FIELD, button_hover_color="#e6e6ea", text_color=TEXT,
            dropdown_fg_color=CARD, dropdown_text_color=TEXT, dropdown_hover_color=SOFT_HOVER, corner_radius=8,
            command=command,
        )
        menu.var = var
        return menu

    @staticmethod
    def segmented(parent, values, value=None, command=None):
        var = tk.StringVar(value=value or values[0])
        seg = ctk.CTkSegmentedButton(
            parent, values=values, variable=var, font=font(13), height=30, corner_radius=8,
            fg_color=FIELD, unselected_color=FIELD, unselected_hover_color="#e6e6ea",
            selected_color=ACCENT, selected_hover_color=ACCENT_HOVER, text_color=TEXT, command=command,
        )
        seg.var = var
        return seg

    @staticmethod
    def field_label(parent, text):
        return ctk.CTkLabel(parent, text=text, font=font(13), text_color=MUTED, anchor="w")

    # --- footer --------------------------------------------------------------------------------------------
    def footer(self, charts=True, run_check=None):
        """Results options on the left, Close and Run on the right. run_check() returns why Run is disabled,
        or "" when it can run."""
        self.run_check = run_check or (lambda: "")
        line = ctk.CTkFrame(self.root, fg_color=CARD_BORDER, height=1)
        self._place(line, pady=(4, 0))
        bar = ctk.CTkFrame(self.root, fg_color="transparent")
        bar.grid_columnconfigure(1, weight=1)
        results = ctk.CTkFrame(bar, fg_color="transparent")
        results.grid(row=0, column=0, sticky="w")
        self.open_files = self.check(results, "Open the results when done", True)
        self.open_files.pack(side="left", padx=(0, 16))
        if charts:
            self.field_label(results, "Charts").pack(side="left", padx=(0, 6))
            self.dropdown(results, ["Excel", "Plotly (interactive)", "Plotly (image)", "No charts"], width=120).pack(
                side="left", padx=(0, 6))
            self.dropdown(results, ["Bar", "Line", "Pie"], width=76).pack(side="left", padx=(0, 6))
            transform = self.dropdown(results, ["No transformation", "Log", "Min-max", "Z-score"], width=150)
            transform.pack(side="left")
            Tooltip(transform, "Transform the values before charting them")
        right = ctk.CTkFrame(bar, fg_color="transparent")
        right.grid(row=0, column=2, sticky="e")
        self.status = ctk.CTkLabel(right, text="", font=font(12), text_color=ACCENT, wraplength=260, justify="right")
        self.status.pack(side="left", padx=(0, 12))
        ctk.CTkButton(right, text="Close", width=84, height=34, font=font(14), fg_color="transparent",
                      border_width=1, border_color="#c9c9ce", text_color=TEXT, hover_color="#ececef",
                      corner_radius=8, command=self.root.destroy).pack(side="left", padx=(0, 8))
        self.run_button = ctk.CTkButton(right, text="Run", width=96, height=34, font=font(14, "bold"),
                                        fg_color=ACCENT, hover_color=ACCENT_HOVER, corner_radius=8,
                                        command=self._run)
        self.run_button.pack(side="left")
        self._place(bar, pady=(12, PAD))
        self.refresh()

    def refresh(self, *_):
        reason = self.run_check()
        self.status.configure(text=reason)
        self.run_button.configure(state="disabled" if reason else "normal",
                                  fg_color=ACCENT if not reason else "#d9b3b3")

    def _run(self):
        self.say("Run would start " + self.title + " with the options shown.")

    def say(self, text):
        mb.showinfo(self.title, text + "\n\n(Pilot: not wired to the analysis yet.)")

    def show(self):
        self.root.update_idletasks()
        self.root.minsize(self.width, 0)
        self.root.geometry("%dx%d" % (self.width, self.root.winfo_reqheight()))
        self.root.mainloop()
