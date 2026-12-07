"""NLP_SILENT also covers the timed alerts ("Started running ...") and the Yes/No reminders.

They go through GUI_IO_util.message_box_widget, which opened a window and waited out its countdown even in
silent mode, so a headless sweep showed a popup at every RUN and paused for it.
"""

import importlib.util
import os
from unittest import mock

import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


@pytest.fixture(scope="module")
def gui_io():
    pytest.importorskip("tkinter")
    # conftest replaces GUI_IO_util with a stub; load the real file under another name
    spec = importlib.util.spec_from_file_location("GUI_IO_util_real", os.path.join(_SRC, "GUI_IO_util.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("button_type", ["OK", "Yes-No", "Yes-No-Cancel"])
def test_silent_mode_prints_and_opens_no_window(gui_io, monkeypatch, capsys, button_type):
    monkeypatch.setenv("NLP_SILENT", "1")
    with mock.patch.object(gui_io.tk, "Toplevel", side_effect=AssertionError("opened a window")):
        answer = gui_io.message_box_widget(None, "Analysis start", "Started running X at 9:30.", button_type, 2000)
    assert answer == ""  # what a timeout answers: a reminder keeps its status
    assert "Started running X" in capsys.readouterr().out


def test_without_silent_mode_the_window_still_opens(gui_io, monkeypatch):
    monkeypatch.delenv("NLP_SILENT", raising=False)
    with mock.patch.object(gui_io.tk, "Toplevel", side_effect=RuntimeError("window")), pytest.raises(RuntimeError):
        gui_io.message_box_widget(None, "Analysis start", "Started running X.", "OK", 2000)


# --- the ⓘ fits a plain button's height; a gap after a button (future-work, UI overhaul #20) ---------------


def test_help_mark_keeps_the_mac_size_when_it_fits(gui_io):
    assert gui_io.help_mark_pixel_size(30, lambda px: px + 4) == 24


def test_help_mark_shrinks_to_a_short_windows_button(gui_io):
    # a 26 px button, a font whose line is 1.2 times its size: 21 px fits (25.2), 22 does not (26.4)
    assert gui_io.help_mark_pixel_size(26, lambda px: round(px * 1.2, 1)) == 21


def test_help_mark_never_below_the_smallest_size(gui_io):
    assert gui_io.help_mark_pixel_size(5, lambda px: px) == 10


def test_clear_x_leaves_the_gap(gui_io):
    assert gui_io.clear_x(560, 95) == 560 + 95 + gui_io.BUTTON_GAP
    assert gui_io.clear_x(560, 95, gap=0) == 655
