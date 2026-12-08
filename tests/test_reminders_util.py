"""Reminders: the texts in lib/reminders.csv, the user's on/off choices in reminders/reminders_choices.json (1.6.58).

Until 1.6.57 one reminders/reminders.csv held both: a changed text never reached an existing install (the updater
keeps reminders/), and a release shipped its developers' choices (143 of 147 rows OFF). Every GUI reads the texts
when it opens, with the csv module (pandas cost about a second per window).
"""

import csv
import importlib.util
import json
import os
import sys
from unittest import mock

import _real_pandas
import pytest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SRC = os.path.join(_ROOT, "src")

TEXTS = (
    "Routine,Title,Message,Default\n"
    "*,Reset to ON all reminders,Turn ON all available reminders for all GUIs,-\n"
    "*,Reset to OFF all reminders,Turn OFF all available reminders for all GUIs,-\n"
    'SVO,SVO timing,"Takes an hour, or more",ON\n'
    "SVO,SVO output,Output goes to a subfolder,OFF\n"
    "*,Gephi,Gephi needs Java,ON\n"
    "SVO,Gephi,Gephi needs Java,ON\n"
)
SHIPPED = {"SVO timing": "OFF", "SVO output": "OFF", "Gephi": "ON"}


@pytest.fixture
def reminders(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("reminders_util_real", os.path.join(_SRC, "reminders_util.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    lib, user = tmp_path / "lib", tmp_path / "reminders"
    lib.mkdir()
    (lib / "reminders.csv").write_text(TEXTS, encoding="utf-8")
    (lib / "reminders_shipped_1.6.56.json").write_text(json.dumps(SHIPPED), encoding="utf-8")
    box = mock.MagicMock(return_value="yes")
    monkeypatch.setattr(
        module, "GUI_IO_util", mock.MagicMock(libPath=str(lib), remindersPath=str(user), message_box_widget=box)
    )
    monkeypatch.setattr(module, "mb", mock.MagicMock())
    monkeypatch.delenv("NLP_SILENT", raising=False)
    return module, user, box


def choices(user):
    return json.loads((user / "reminders_choices.json").read_text(encoding="utf-8"))


# quoted commas and newlines, a short row, a row with an extra field (pandas skips it), a blank line, a BOM
MESSY = (
    "﻿Routine,Title,Message,Status\r\n"
    'SVO,SVO system requirements,"Needs Java, CoreNLP\nand Gephi",ON\r\n'
    "GIS,Short row,Only a message\r\n"
    "GIS,Too long,a,ON,extra\r\n"
    "\r\n"
    'NGrams,"Quoted ""title""",Text,OFF\r\n'
)


def test_reads_what_pandas_read(reminders, tmp_path):
    module, _, _ = reminders
    try:
        pandas, saved = _real_pandas.swap_in()
    except ImportError as exc:
        pytest.skip(f"real pandas not available: {exc}")
    try:
        (tmp_path / "messy.csv").write_bytes(MESSY.encode("utf-8"))
        df = pandas.read_csv(tmp_path / "messy.csv", encoding="utf-8", on_bad_lines="skip", keep_default_na=False)
        rows = module._read_reminders(str(tmp_path / "messy.csv"))
        assert list(rows[0].keys()) == list(df.columns)
        assert [list(r.values()) for r in rows] == df.values.tolist()
    finally:
        _real_pandas.swap_out(saved)


def test_no_pandas_when_a_gui_opens(reminders):
    module, _, _ = reminders
    with mock.patch.dict(sys.modules, {"pandas": None}):  # importing pandas now raises ImportError
        assert module.getReminders_list("SVO_main.py", silent=True) == [
            "Reset to ON all reminders",
            "Reset to OFF all reminders",
            "Gephi",
            "SVO timing",
            "SVO output",
        ]
        assert module.checkReminder("SVO_config.csv", ["SVO output"], silent=True) == "OFF"


def test_a_reminder_on_by_default_shows_and_no_turns_it_off(reminders):
    module, user, box = reminders
    box.return_value = "no"  # "Do you want to see this message again?"
    assert module.checkReminder("SVO_config.csv", ["SVO timing"]) == "ON"
    assert box.call_args.args[2] == "Takes an hour, or more"
    assert choices(user) == {"SVO timing": "OFF"}
    box.reset_mock()
    assert module.checkReminder("SVO_config.csv", ["SVO timing"]) == "OFF"
    box.assert_not_called()
    assert (user.parent / "lib" / "reminders.csv").read_text(encoding="utf-8") == TEXTS  # the texts are never written


def test_a_reminder_off_by_default_stays_quiet_until_turned_on(reminders):
    module, user, box = reminders
    assert module.checkReminder("SVO_config.csv", ["SVO output"]) == "OFF"
    box.assert_not_called()
    module.resetReminder("SVO_main.py", "SVO output")  # "Now this reminder is turned OFF. Do you want to turn it ON?"
    assert choices(user) == {"SVO output": "ON"}
    assert module.checkReminder("SVO_config.csv", ["SVO output"]) == "ON"


def test_the_code_s_message_wins_and_an_unknown_reminder_is_off(reminders):
    module, user, box = reminders
    module.checkReminder("SVO_config.csv", ["SVO timing"], "Your language is German")
    assert box.call_args.args[2] == "Your language is German"
    box.reset_mock()
    assert module.checkReminder("*", ["Available memory"], "Only 4 GB") == "OFF"  # no row in lib: not shown
    box.assert_not_called()


def test_routine_reminder_falls_back_to_all_routines(reminders):
    module, _, _ = reminders
    rows = module._read_texts()
    assert module._find_reminder(rows, "GIS", "Gephi") == 4
    assert module._find_reminder(rows, "SVO", "Gephi") == 5
    assert module._find_reminder(rows, "GIS", "SVO output") is None


def test_dropdown_lists_a_duplicated_reminder_once(reminders):
    module, _, _ = reminders
    assert module.getReminders_list("SVO_main.py", silent=True).count("Gephi") == 1


def test_switching_off_in_the_dropdown_stops_the_popup(reminders):
    module, user, box = reminders
    module.resetReminder("SVO_main.py", "Gephi")  # "Now this reminder is turned ON. Do you want to turn it OFF?"
    assert choices(user) == {"Gephi": "OFF"}
    box.reset_mock()
    assert module.checkReminder("SVO_main.py", ["Gephi"]) == "OFF"
    box.assert_not_called()


def test_reset_all_turns_every_reminder_on_or_off(reminders):
    module, user, _ = reminders
    module.mb.askyesno.return_value = True  # "Are you sure ...?"
    module.resetReminder("SVO_main.py", "Reset to OFF all reminders")
    assert choices(user) == {"Gephi": "OFF", "SVO output": "OFF", "SVO timing": "OFF"}
    module.resetReminder("SVO_main.py", "Reset to ON all reminders")
    assert set(choices(user).values()) == {"ON"}


def test_an_older_reminders_csv_gives_only_the_user_s_own_choices(reminders):
    # its statuses that equal what 1.6.56 shipped were never the user's: the new defaults apply to them
    module, user, _ = reminders
    user.mkdir()
    old = (
        "Routine,Title,Message,Status\n"
        "*,Reset to ON all reminders,x,OFF\n"
        "SVO,SVO timing,x,OFF\n"  # as shipped: the new default (ON) applies
        "SVO,SVO output,x,ON\n"  # turned on by the user
        "SVO,Gephi,x,ON\n"
        "*,Gephi,x,No\n"  # one copy turned off, the old way: OFF
        "*,Available memory,x,Yes\n"  # added ON when first shown and left so: not a choice
        "*,CoreNLP pronouns detected,x,No\n"  # added ON when first shown, then turned off
    )
    (user / "reminders.csv").write_text(old, encoding="utf-8")
    assert module.checkReminder("SVO_config.csv", ["SVO timing"], silent=True) == "ON"
    assert choices(user) == {"CoreNLP pronouns detected": "OFF", "Gephi": "OFF", "SVO output": "ON"}
    assert (user / "reminders.csv").read_text(encoding="utf-8") == old  # left alone
    (user / "reminders.csv").write_text(old.replace("SVO output,x,ON", "SVO output,x,OFF"), encoding="utf-8")
    assert module.checkReminder("SVO_config.csv", ["SVO output"], silent=True) == "ON"  # carried over once only


def test_an_unreadable_choices_file_warns_and_uses_the_defaults(reminders):
    module, user, _ = reminders
    user.mkdir()
    (user / "reminders_choices.json").write_text("{not json", encoding="utf-8")
    assert module.checkReminder("SVO_config.csv", ["SVO output"], silent=True) == "OFF"
    module.mb.showwarning.assert_called()


def test_the_shipped_texts_are_well_formed():
    with open(os.path.join(_ROOT, "lib", "reminders.csv"), newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert list(rows[0].keys()) == ["Routine", "Title", "Message", "Default"]
    assert [r["Title"] for r in rows[:2]] == ["Reset to ON all reminders", "Reset to OFF all reminders"]
    defaults = {}
    for r in rows:
        assert r["Default"] in (("-",) if r["Title"].startswith("Reset to ") else ("ON", "OFF")), r
        assert defaults.setdefault(r["Title"], r["Default"]) == r["Default"], r["Title"]  # one default per title
        assert r["Message"].strip(), r["Title"]
    assert len({(r["Routine"], r["Title"]) for r in rows}) == len(rows)
    with open(os.path.join(_ROOT, "lib", "reminders_shipped_1.6.56.json"), encoding="utf-8") as f:
        assert set(json.load(f).values()) <= {"ON", "OFF"}


def test_a_gui_s_own_reminder_keeps_its_default_when_its_main_asks(reminders):
    # a _main.py looks under * only; "SVO output" exists only under SVO, and was treated as new (ON) until 1.6.58
    module, _, box = reminders
    assert module.checkReminder("SVO_main.py", ["SVO output"]) == "OFF"
    box.assert_not_called()
