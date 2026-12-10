"""A window fits the screen's height: at 150 % on a 1080p laptop the Suite sees 1280x720 (10 Dec)."""

from test_help_text import _real_gui_io


def test_the_menu_fits_a_150_percent_laptop():
    gui_io = _real_gui_io()
    assert gui_io.fit_height(670, 720) == 720 - gui_io.SCREEN_HEIGHT_RESERVE  # was 670: Close behind the taskbar


def test_a_window_that_fits_keeps_its_height():
    gui_io = _real_gui_io()
    assert gui_io.fit_height(670, 1080) == 670
    assert gui_io.fit_height(400, 720) == 400
