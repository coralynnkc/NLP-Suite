"""OK alerts no longer hold up the analysis.

GUI_IO_util.message_box_widget waited until its popup closed, and its countdown ran timeout/500 seconds
(timeout/1500 for "Started/Finished running"): a "2000 ms" alert held a RUN for 4 s. An OK alert now returns at
once and closes after timeout; Yes/No questions still wait. Needs a display (skipped on CI).
"""

import importlib.util
import os
import sys
import time
import tkinter as tk
from unittest import mock

import pytest

_SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")


@pytest.fixture
def gui_io(monkeypatch):
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        pytest.skip(f"no display: {exc}")
    root.withdraw()
    monkeypatch.delenv("NLP_SILENT", raising=False)
    spec = importlib.util.spec_from_file_location("GUI_IO_util_real", os.path.join(_SRC, "GUI_IO_util.py"))
    module = importlib.util.module_from_spec(spec)
    stubbed = {}
    for _ in range(30):
        try:
            spec.loader.exec_module(module)
            break
        except ModuleNotFoundError as e:
            stubbed[e.name] = mock.MagicMock()
            monkeypatch.setitem(sys.modules, e.name, stubbed[e.name])
    yield module, root
    root.destroy()


def _pump(root, seconds):
    end = time.time() + seconds
    while time.time() < end:
        root.update()
        time.sleep(0.02)


def _popups(root):
    return [w for w in root.winfo_children() if isinstance(w, tk.Toplevel) and w.winfo_exists()]


def test_ok_alert_returns_at_once_and_closes_after_its_timeout(gui_io):
    # a busy machine only makes things later, so the bounds that could fail under load are generous: returning well
    # before the 4 s timeout shows the call does not wait for it; closing is checked as "not before 4 s", then polled
    module, root = gui_io
    start = time.time()
    assert module.message_box_widget(root, "Title", "Started running X", timeout=4000) == ""
    assert time.time() - start < 3
    assert len(_popups(root)) == 1
    _pump(root, 0.5)
    if time.time() - start < 3.5:
        assert len(_popups(root)) == 1  # still counting down
    deadline = time.time() + 15
    while _popups(root) and time.time() < deadline:
        _pump(root, 0.1)
    assert _popups(root) == []
    assert time.time() - start >= 3.9  # closed after its own 4 s, not sooner


def test_each_countdown_closes_its_own_alert(gui_io):
    module, root = gui_io
    # the countdown ticks once a second and ticks run late on a busy machine: wait for each close, with a deadline
    module.message_box_widget(root, "Short", "short", timeout=1000)
    module.message_box_widget(root, "Long", "long", timeout=4000)
    deadline = time.time() + 15
    while len(_popups(root)) == 2 and time.time() < deadline:
        _pump(root, 0.1)
    assert [w.title() for w in _popups(root)] == ["Long"]  # the short one closed first, the long one still open
    while _popups(root) and time.time() < deadline:
        _pump(root, 0.1)
    assert _popups(root) == []
