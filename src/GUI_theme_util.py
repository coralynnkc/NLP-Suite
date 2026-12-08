"""The look of the CustomTkinter windows (UI overhaul, step 2): colours, fonts and the widgets every tool window uses.

Decided by Cora on 7 Dec from the CTk pilots (branch ctk/pilot, pilot/ctk_shell_v2.py, the "familiar" pilot): each
window keeps the Tk window's rows, labels and button names, so people who know it still find everything; options sit
on a white card on a light grey window; red only on Run, the one main action (ticks and selected states near-black);
Run then Close at the right of the bottom row, with the reason Run is disabled written beside it; an ⓘ after the
label it explains, whose help shows on hover and stays when clicked (no popup); a ↗ beside each path it opens; menus
as outlined buttons with a small ▾ after the label.

Nothing uses this module yet: the conversion of GUI_util and the tools comes after (future-work, UI overhaul, steps
3-5). customtkinter is imported inside the functions that build widgets, so the colours and helpers can be imported
and tested without it (CI) and without a Tk root. Tested in tests/test_GUI_theme_util.py.
"""

from typing import Literal

# colours, light mode only (the menu has always set light); each text colour passes WCAG AA on what it sits on,
# checked in the tests
WINDOW_BG = "#f3f3f5"
CARD = "#ffffff"
CARD_BORDER = "#e0e0e4"
TEXT = "#1f1f1f"
MUTED = "#5f5f66"  # secondary text: "in ~/Documents", the version
DISABLED_TEXT = "#8a8a90"
FIELD = "#f1f1f3"  # the INPUT/OUTPUT lines, hover on outlined buttons
FIELD_HOVER = "#e6e6ea"
BUTTON_BORDER = "#c9c9ce"
ACCENT = "#2b2d33"  # ticks, selected states, links: near-black, so red stays Run's alone
ACCENT_HOVER = "#000000"
RUN = "#b10a0a"
RUN_HOVER = "#8f0808"
RUN_DISABLED = "#d6d6da"
RUN_DISABLED_TEXT = "#6b6b70"
TIP_BG = "#24262b"
TIP_TEXT = "#f2f3f5"

PAD = 20  # around the window's cards
ROW_PAD = 5  # above and below each option row
CORNER = 6
MENU_MARK = "▾"  # ▾
OPEN_MARK = "↗"  # ↗
INFO_MARK = "ⓘ"  # ⓘ


# ------------------------------------------------------------------------------------------- helpers (no Tk)


def _channel(c):
    c /= 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_colour):
    """WCAG relative luminance of a #rrggbb colour."""
    h = hex_colour.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)


def contrast_ratio(a, b):
    """WCAG contrast ratio of two #rrggbb colours, from 1 to 21."""
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def menu_text(label):
    """What a menu button shows: its label and the ▾ that says it opens a menu."""
    return label + "  " + MENU_MARK


def clamp_tooltip(x, y, *, tip_w, tip_h, screen_w, screen_h, widget_top, margin=8):
    """Where to put a tooltip asked for at (x, y): kept on the screen, and above the widget when there is no room
    below it."""
    if y + tip_h > screen_h - margin:
        y = widget_top - tip_h - 6
    x = min(max(x, margin), max(margin, screen_w - tip_w - margin))
    y = max(y, margin)
    return x, y


def shorten_path(path, home=None):
    """A path as the INPUT/OUTPUT lines show it: the folder's name, and where it is with ~ for the home folder."""
    import os

    home = os.path.expanduser("~") if home is None else home
    path = os.path.normpath(path)
    parent = os.path.dirname(path)
    if home and (parent == home or parent.startswith(home + os.sep)):
        parent = "~" + parent[len(home) :]
    return os.path.basename(path), parent


def middle_ellipsis(text, limit=48):
    """text cut in the middle to at most limit characters, so both ends of a long path stay readable."""
    if len(text) <= limit:
        return text
    keep = limit - 1
    return text[: keep - keep // 2] + "\u2026" + text[len(text) - keep // 2 :]


# ------------------------------------------------------------------------------------------- widgets


_initialised = False


def init():
    """Once per process, before the first CTk widget: light mode, and no DPI awareness of CTk's own on Windows,
    which would make the whole process DPI-aware and rescale the Tk rows around the CTk ones (as NLP_menu_main
    found)."""
    global _initialised
    if _initialised:
        return
    import customtkinter as ctk

    ctk.deactivate_automatic_dpi_awareness()
    ctk.set_appearance_mode("light")
    _initialised = True


# One step smaller than the familiar pilot's sizes everywhere: its text read a little large (Cora, 7 Dec)
TEXT_STEP = -1


def font(size=13, weight: Literal["normal", "bold"] = "normal"):
    import customtkinter as ctk

    return ctk.CTkFont(size=size + TEXT_STEP, weight=weight)


def card(parent):
    """A white card with a thin border; options go in its .body (a grid, column 0 for the ⓘ)."""
    import customtkinter as ctk

    frame = ctk.CTkFrame(parent, fg_color=CARD, border_color=CARD_BORDER, border_width=1, corner_radius=10)
    body = ctk.CTkFrame(frame, fg_color="transparent")
    body.pack(fill="x", padx=14, pady=10)
    body.grid_columnconfigure(0, minsize=28)
    setattr(frame, "body", body)  # noqa: B010 (CTkFrame declares no such attribute)
    return frame


def label(parent, text, bold=False, muted=False, size=13):
    import customtkinter as ctk

    return ctk.CTkLabel(
        parent,
        text=text,
        font=font(size, "bold" if bold else "normal"),
        text_color=MUTED if muted else TEXT,
        anchor="w",
    )


def button(parent, text, command=None, width=0):
    """An outlined button (Read Me, Setup INPUT/OUTPUT configuration, Paste text…, Close)."""
    import customtkinter as ctk

    return ctk.CTkButton(
        parent,
        text=text,
        width=width,
        height=30,
        font=font(13),
        fg_color=CARD,
        border_width=1,
        border_color=BUTTON_BORDER,
        text_color=TEXT,
        text_color_disabled=DISABLED_TEXT,
        hover_color=FIELD,
        corner_radius=CORNER,
        command=command,
    )


def open_button(parent, command=None, tip=""):
    """The ↗ beside a path, which opens it."""
    import customtkinter as ctk

    b = ctk.CTkButton(
        parent,
        text=OPEN_MARK,
        width=30,
        height=26,
        font=font(13),
        fg_color="transparent",
        text_color=TEXT,
        hover_color=FIELD_HOVER,
        corner_radius=CORNER,
        command=command,
    )
    if tip:
        Tooltip(b, tip)
    return b


def checkbox(parent, text, variable=None, command=None, enabled=True):
    import tkinter as tk

    import customtkinter as ctk

    variable = variable if variable is not None else tk.IntVar(value=0)
    box = ctk.CTkCheckBox(
        parent,
        text=text,
        variable=variable,
        onvalue=1,
        offvalue=0,
        font=font(13),
        text_color=TEXT,
        text_color_disabled=DISABLED_TEXT,
        fg_color=ACCENT,
        hover_color=ACCENT_HOVER,
        border_color=DISABLED_TEXT,
        checkbox_width=16,
        checkbox_height=16,
        border_width=2,
        corner_radius=4,
        command=command,
        state="normal" if enabled else "disabled",
    )
    setattr(box, "var", variable)  # noqa: B010
    return box


def menu_button(parent, values, variable=None, title=None, command=None):
    """A menu as an outlined button with a ▾ after its label.

    Without title it shows the chosen value, kept in variable (a tk.StringVar, as the Tk OptionMenus used, so the
    tools' traces keep working); with title it keeps that label and each entry is an action (Open TIPS files,
    Setup). None in values is a separator."""
    import tkinter as tk

    import customtkinter as ctk

    if variable is None:
        variable = tk.StringVar(value=next((v for v in values if v is not None), ""))
    b = ctk.CTkButton(
        parent,
        text=menu_text(title or variable.get()),
        width=0,
        height=30,
        font=font(13),
        fg_color=CARD,
        border_width=1,
        border_color=BUTTON_BORDER,
        text_color=TEXT,
        text_color_disabled=DISABLED_TEXT,
        hover_color=FIELD,
        corner_radius=CORNER,
    )
    menu = tk.Menu(b, tearoff=0)

    def pick(v):
        if title is None:
            variable.set(v)
        if command:
            command(v)

    for v in values:
        if v is None:
            menu.add_separator()
        else:
            menu.add_command(label=v, command=lambda v=v: pick(v))
    if title is None:  # follow the variable, set by a pick or by the tool's own code
        variable.trace_add("write", lambda *_: b.configure(text=menu_text(variable.get())))
    b.configure(command=lambda: menu.tk_popup(b.winfo_rootx(), b.winfo_rooty() + b.winfo_height()))
    setattr(b, "var", variable)  # noqa: B010
    setattr(b, "menu", menu)  # noqa: B010
    return b


def info(parent, text):
    """The ⓘ after a label: its help shows on hover, and stays when the ⓘ is clicked (click again to close)."""
    import customtkinter as ctk

    mark = ctk.CTkLabel(parent, text=INFO_MARK, font=font(14), text_color=MUTED, width=18, cursor="hand2")
    tip = Tooltip(mark, text)
    mark.bind("<Button-1>", lambda e: tip.toggle_pinned())
    return mark


def path_line(parent, caption, path, command=None, tip=""):
    """An INPUT/OUTPUT line: INPUT DIR, the folder's name in bold, where it is, and a ↗ that opens it."""
    import customtkinter as ctk

    line = ctk.CTkFrame(parent, fg_color=FIELD, corner_radius=CORNER)
    label(line, caption, muted=True, size=12).pack(side="left", padx=(10, 8))
    name, where = shorten_path(path) if path else ("(none)", "")
    name_label = label(line, name, bold=True)
    name_label.pack(side="left")
    where_label = label(line, "  in " + where if where else "", muted=True, size=12)
    where_label.pack(side="left")
    setattr(line, "name", name_label)  # noqa: B010 (for a tool to show a new path)
    setattr(line, "where", where_label)  # noqa: B010
    open_button(line, command, tip).pack(side="right", padx=4, pady=2)
    return line


def run_button(parent, command=None):
    """Run: red when enabled, grey when disabled. The grey follows configure(state=...), which the tools call on
    GUI_util.run_button directly (about 80 places), so none of them has to know the colours."""
    import customtkinter as ctk

    class _RunButton(ctk.CTkButton):
        def configure(self, require_redraw=False, **kwargs):
            if "state" in kwargs and "fg_color" not in kwargs:
                kwargs["fg_color"] = RUN_DISABLED if str(kwargs["state"]) == "disabled" else RUN
            super().configure(require_redraw, **kwargs)

        def config(self, require_redraw=False, **kwargs):  # pyright: ignore[reportIncompatibleMethodOverride] (Tk alias the tools call)
            self.configure(require_redraw, **kwargs)

    return _RunButton(
        parent,
        text="Run",
        width=92,
        height=34,
        font=font(14, "bold"),
        fg_color=RUN,
        hover_color=RUN_HOVER,
        text_color_disabled=RUN_DISABLED_TEXT,
        corner_radius=CORNER,
        command=command,
    )


def set_run_state(run, reason_label, reason):
    """Run enabled when reason is "", else greyed with the reason written beside it."""
    run.configure(state="disabled" if reason else "normal", fg_color=RUN_DISABLED if reason else RUN)
    reason_label.configure(text=reason)


def run_close_bar(parent, run_command=None, close_command=None):
    """Run then Close, with the line that says why Run is disabled to their left. Returns (frame, run, reason)."""
    import customtkinter as ctk

    bar = ctk.CTkFrame(parent, fg_color="transparent")
    reason = ctk.CTkLabel(bar, text="", font=font(12), text_color=TEXT, wraplength=260, justify="right")
    reason.pack(side="left", padx=(0, 12))
    run = run_button(bar, run_command)
    run.pack(side="left", padx=(0, 8))
    button(bar, "Close", close_command, width=92).pack(side="left")
    return bar, run, reason


class Tooltip:
    """Help text beside a widget: shown on hover; pinned open by toggle_pinned() (a click on an ⓘ)."""

    def __init__(self, widget, text, wraplength=380):
        self.widget, self.text, self.wraplength = widget, text, wraplength
        self.tip = None
        self.pinned = False
        widget.bind("<Enter>", self.show, add="+")
        widget.bind("<Leave>", lambda e: None if self.pinned else self.hide(), add="+")

    def show(self, _event=None):
        if self.tip is not None:
            return
        import tkinter as tk

        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        tk.Label(
            self.tip,
            text=self.text,
            justify="left",
            wraplength=self.wraplength,
            background=TIP_BG,
            foreground=TIP_TEXT,
            padx=10,
            pady=7,
        ).pack()
        self.tip.bind("<Button-1>", lambda e: self.unpin())
        self.tip.update_idletasks()
        w = self.widget
        x, y = clamp_tooltip(
            w.winfo_rootx(),
            w.winfo_rooty() + w.winfo_height() + 6,
            tip_w=self.tip.winfo_reqwidth(),
            tip_h=self.tip.winfo_reqheight(),
            screen_w=w.winfo_screenwidth(),
            screen_h=w.winfo_screenheight(),
            widget_top=w.winfo_rooty(),
        )
        self.tip.wm_geometry(f"+{x}+{y}")

    def hide(self, _event=None):
        if self.tip is not None:
            self.tip.destroy()
            self.tip = None

    def toggle_pinned(self):
        if self.pinned:
            self.unpin()
        else:
            self.pinned = True
            self.show()

    def unpin(self):
        self.pinned = False
        self.hide()


class PathsBox:
    """The INPUT and OUTPUT lines of a window: for each, its caption, the folder or file name in bold, where it is,
    and a ↗ that opens it (in place of the I/O text box and the four unlabelled ↗ buttons, future-work #3, #19).
    Stacked, or side by side for the windows still laid out by pixel, whose rows are 40 px apart."""

    def __init__(self, parent, side_by_side=False):
        import customtkinter as ctk

        self.frame = ctk.CTkFrame(parent, fg_color="transparent")
        self.side_by_side = side_by_side
        self.lines = []

    def winfo_exists(self):
        return self.frame.winfo_exists()

    def set_lines(self, lines):
        """lines: [(caption, path, open_command, tip)], path "" when it is not set."""
        import customtkinter as ctk

        for line in self.lines:
            line.destroy()
        self.lines = []
        for i, (caption, path, command, tip) in enumerate(lines):
            line = ctk.CTkFrame(self.frame, fg_color=FIELD, corner_radius=CORNER, height=28)
            label(line, caption, muted=True, size=12).pack(side="left", padx=(10, 8))
            if path:
                name, where = shorten_path(path)
                label(line, middle_ellipsis(name, 40), bold=True).pack(side="left")
                if where:
                    label(line, "  in " + middle_ellipsis(where), muted=True, size=12).pack(side="left")
                open_button(line, command, tip).pack(side="right", padx=(8, 3), pady=1)
                Tooltip(line, path)
            else:
                label(line, "not set: use Setup INPUT/OUTPUT configuration", muted=True, size=12).pack(
                    side="left", padx=(0, 10)
                )
            if self.side_by_side:
                line.grid(row=0, column=i, sticky="w", padx=(0 if i == 0 else 8, 0))
            else:
                line.grid(row=i, column=0, sticky="ew", pady=(0 if i == 0 else 3, 0))
            self.lines.append(line)
