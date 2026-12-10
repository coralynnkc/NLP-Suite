"""lib/help_text.json, the GUIs' row help (1.6.58): every key the code asks for is there, every key there is used,
every placeholder can be filled, and no help is longer than a tooltip can show comfortably."""

import ast
import glob
import importlib.util
import json
import os
import re
import string

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
HELP_FILE = os.path.join(ROOT, "lib", "help_text.json")
MAX_CHARS = 2500  # rendered; a longer help needs a 760 px tooltip taller than most of a laptop screen
# too long, to be shortened (the tooltip widens and scrolls meanwhile)
KNOWN_LONG: set[tuple[str, str]] = set()  # Sentiment's Algorithm help was, until cut to its TIPS (10 Dec)


def _texts():
    with open(HELP_FILE, encoding="utf-8") as f:
        return json.load(f)


def _msg_names():
    tree = ast.parse(open(os.path.join(SRC, "GUI_IO_util.py"), encoding="utf-8").read())
    return {
        n.targets[0].id
        for n in tree.body
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id.startswith("msg_")
    }


def _calls():
    """(window, row or a prefix ending in '*', keyword names, file:line) of every help_text call in src/."""
    found = []
    for path in sorted(glob.glob(os.path.join(SRC, "*.py"))):
        tree = ast.parse(open(path, encoding="utf-8").read())
        literals = {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and ast.unparse(n.func) == "GUI_IO_util.help_text":
                window = n.args[0].value  # type: ignore[attr-defined]
                row = n.args[1]
                where = f"{os.path.basename(path)}:{n.lineno}"
                kwargs = {k.arg for k in n.keywords}
                if isinstance(row, ast.Constant):
                    found.append((window, row.value, kwargs, where))
                elif isinstance(row, ast.BinOp):  # "role_" + role
                    found.append((window, row.left.value + "*", kwargs, where))  # type: ignore[attr-defined]
                else:  # a loop over the rows (_key): each key spelled out in the file
                    found += [(window, lit, kwargs, where) for lit in literals if lit in _texts().get(window, {})]
            elif isinstance(n, ast.Call) and ast.unparse(n.func) == "GUI_IO_util.hub_rows":
                # a hub's rows (window, y, TOOLS, help window): its TOOLS keys, spelled out in the file
                window = n.args[3].value  # type: ignore[attr-defined]
                where = f"{os.path.basename(path)}:{n.lineno}"
                found += [(window, lit, set(), where) for lit in literals if lit in _texts().get(window, {})]
    return found


def _placeholders(entry):
    text = "\n\n".join(entry) if isinstance(entry, list) else entry
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


def test_every_entry_is_text_or_paragraphs():
    for window, rows in _texts().items():
        for row, entry in rows.items():
            ok = isinstance(entry, str) or (isinstance(entry, list) and all(isinstance(p, str) for p in entry))
            assert ok, (window, row)


def test_every_key_asked_for_is_there_and_every_key_is_used():
    texts = _texts()
    used = set()
    for window, key, _, where in _calls():
        assert window in texts, where
        if key.endswith("*"):
            matches = {r for r in texts[window] if r.startswith(key[:-1])}
            assert matches, where
            used |= {(window, r) for r in matches}
        else:
            assert key in texts[window], where
            used.add((window, key))
    unused = {(w, r) for w, rows in texts.items() for r in rows} - used
    assert not unused, f"keys no code reads: {sorted(unused)}"


def test_every_placeholder_can_be_filled():
    texts, msgs = _texts(), _msg_names()
    for window, key, kwargs, where in _calls():
        rows = [r for r in texts[window] if (r.startswith(key[:-1]) if key.endswith("*") else r == key)]
        for row in rows:
            missing = _placeholders(texts[window][row]) - msgs - kwargs
            assert not missing, f"{where} {window}/{row}: {missing}"


def _real_gui_io():
    pytest.importorskip("tkinter")
    spec = importlib.util.spec_from_file_location("GUI_IO_util_help", os.path.join(SRC, "GUI_IO_util.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


def test_help_text_joins_paragraphs_and_fills_placeholders():
    gui_io = _real_gui_io()
    texts = {"w": {"r": ["First {x}.", "Second.{msg_Esc}"], "s": "Braces {{kept}}."}}
    assert gui_io.help_text("w", "r", texts=texts, x="one") == "First one.\n\nSecond." + gui_io.msg_Esc
    assert gui_io.help_text("w", "s", texts=texts) == "Braces {kept}."


def test_no_help_is_too_long():
    gui_io = _real_gui_io()
    texts = _texts()
    too_long = []
    for window, rows in texts.items():
        for row, entry in rows.items():
            values = {name: "" for name in _placeholders(entry) if not name.startswith("msg_")}
            n = len(gui_io.help_text(window, row, texts=texts, **values))
            if n > MAX_CHARS and (window, row) not in KNOWN_LONG:
                too_long.append((window, row, n))
    assert not too_long, too_long


def test_no_double_words():
    """Typos such as "the the checkbox" (NLP_setup_IO, fixed 9 Dec)."""
    doubled = re.compile(r"\b(\w+) \1\b", re.IGNORECASE)
    hits = []
    for window, rows in _texts().items():
        for row, entry in rows.items():
            text = "\n\n".join(entry) if isinstance(entry, list) else entry
            hits += [(window, row, m.group(0)) for m in doubled.finditer(text) if not m.group(1).isdigit()]
    assert not hits, hits
