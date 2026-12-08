"""N-grams: every entry field is tied to a Tk variable, so run() reads what was typed.

The +K field was given `GUI_IO_util.style_show_ngrams_button_pos + 115` as its textvariable, a number, so the K
words after a search match were never read (1.6.57)."""

import ast
import os

MAIN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "NGrams_CoOccurrences_main.py")


def _entries():
    with open(MAIN, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Assign)
            and isinstance(node.value, ast.Call)
            and getattr(node.value.func, "attr", "") == "Entry"
            and isinstance(node.targets[0], ast.Name)
        ):
            kw = {k.arg: k.value for k in node.value.keywords}
            yield node.targets[0].id, kw.get("textvariable")


def test_each_entry_is_tied_to_a_variable():
    for name, variable in _entries():
        assert isinstance(variable, ast.Name), name


def test_minus_K_and_plus_K_are_read_from_their_variables():
    # since 1.6.58 they are steppers, theme.stepper(parent, variable)
    with open(MAIN, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    tied = {}
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Assign)
            and isinstance(node.value, ast.Call)
            and getattr(node.value.func, "attr", "") == "stepper"
            and isinstance(node.targets[0], ast.Name)
        ):
            tied[node.targets[0].id] = getattr(node.value.args[1], "id", None)
    assert tied == {"minus_K_words_entry": "minus_K_words_var", "plus_K_words_entry": "plus_K_words_var"}
