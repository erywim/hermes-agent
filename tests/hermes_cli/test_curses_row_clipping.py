"""A menu row wider than the window ends with an ellipsis instead of a silent cut (#164779)."""

import sys
from types import SimpleNamespace

import pytest

from hermes_cli.curses_ui import _draw_plain_row, _draw_radio_item, _draw_segments


class _Screen:
    def __init__(self):
        self.writes = []

    def addnstr(self, y, x, text, n, attr):
        self.writes.append((y, x, text[:n]))


@pytest.fixture(autouse=True)
def fake_curses(monkeypatch):
    fake = SimpleNamespace(
        error=type("CursesError", (Exception,), {}),
        A_BOLD=1, A_DIM=2, A_NORMAL=0,
        has_colors=lambda: False, color_pair=lambda pair: 0,
    )
    monkeypatch.setitem(sys.modules, "curses", fake)


def test_fitting_row_unchanged():
    screen = _Screen()
    _draw_segments(screen, 2, 0, [("short row", None)], max_x=20)
    _draw_segments(screen, 3, 0, [("x" * 19, None)], max_x=20)
    assert screen.writes == [(2, 0, "short row"), (3, 0, "x" * 19)]


def test_cut_segment_gets_ellipsis():
    screen = _Screen()
    _draw_segments(screen, 2, 0, [("x" * 40, None), ("tail", None)], max_x=10)
    assert screen.writes == [(2, 0, "x" * 8 + "…")]


def test_wide_segment_clipped_by_cells():
    screen = _Screen()
    _draw_segments(screen, 2, 0, [("汉" * 10, None)], max_x=10)
    assert screen.writes == [(2, 0, "汉" * 4 + "…")]


def test_wide_exact_fit_unchanged():
    screen = _Screen()
    _draw_segments(screen, 2, 0, [("汉" * 5, None)], max_x=11)
    assert screen.writes == [(2, 0, "汉" * 5)]


def test_wide_exact_fit_followed_by_content():
    screen = _Screen()
    _draw_segments(screen, 2, 0, [("汉" * 5, None), ("tail", None)], max_x=11)
    assert screen.writes == [(2, 0, "汉" * 4 + "…")]


def test_exact_fit_followed_by_content():
    screen = _Screen()
    _draw_segments(screen, 2, 0, [("x" * 9, None), ("tail", None)], max_x=10)
    assert screen.writes == [(2, 0, "x" * 8 + "…")]


def test_trailing_spaces_after_exact_fill():
    screen = _Screen()
    _draw_segments(screen, 2, 0, [("x" * 9, None), ("  ", None)], max_x=10)
    assert screen.writes == [(2, 0, "x" * 9)]


def test_one_cell_left():
    screen = _Screen()
    _draw_segments(screen, 2, 8, [("long", None)], max_x=10)
    assert screen.writes == [(2, 8, "…")]


def test_plain_item_clipped():
    screen = _Screen()
    _draw_radio_item(screen, 2, 5, "x" * 40, 20, is_cursor=False)
    assert screen.writes == [(2, 5, "x" * 13 + "…")]


def test_wide_plain_item_clipped_by_cells():
    screen = _Screen()
    _draw_radio_item(screen, 2, 5, "汉" * 10, 20, is_cursor=False)
    assert screen.writes == [(2, 5, "汉" * 6 + "…")]


def test_plain_row_clipped():
    screen = _Screen()
    _draw_plain_row(screen, 2, "y" * 40, 10, is_cursor=False)
    assert screen.writes == [(2, 0, "y" * 8 + "…")]
