"""The notice footer sits at the bottom of the view until it is dismissed, then rests at the page bottom."""

from __future__ import annotations

import pytest
import reference as ref
from conftest import open_link


@pytest.fixture(autouse=True)
def quick(page):
    page.set_default_timeout(4000)
    page.set_viewport_size({"width": 1400, "height": 900})


def footer_box(page):
    return page.locator("#footer").bounding_box()


def scroll_top(page):
    page.evaluate("window.scrollTo(0, 0)")


def scroll_bottom(page):
    page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")


def position(page):
    return page.evaluate("getComputedStyle(document.querySelector('#footer')).position")


def test_the_footer_starts_pinned_to_the_bottom_of_the_view_with_a_dismiss_button(page):
    scroll_top(page)
    box = footer_box(page)
    assert box["y"] + box["height"] == pytest.approx(900, abs=1)  # its bottom edge is the view's
    assert page.locator("#footer-dismiss").is_visible()
    assert "Avalon Hill" in page.locator("#footer").inner_text()


def test_the_pinned_footer_stays_at_the_bottom_of_the_view_while_scrolling(page):
    for y in (0, 300, 700):
        page.evaluate(f"window.scrollTo(0, {y})")
        box = footer_box(page)
        assert box["y"] + box["height"] == pytest.approx(900, abs=1), y


def test_dismissing_it_puts_the_footer_back_at_the_real_bottom_of_the_page(page):
    page.click("#footer-dismiss")
    scroll_top(page)
    assert footer_box(page)["y"] >= 900  # no longer on screen at the top of the page
    assert position(page) != "sticky"
    assert page.locator("#footer-dismiss").is_hidden()
    scroll_bottom(page)
    box = footer_box(page)
    assert box["y"] + box["height"] == pytest.approx(900, abs=2)  # at the very end of the page
    assert (
        "Hasbro, Inc., Avalon Hill or any other owner of the game"
        in page.locator("#footer").inner_text()
    )


def test_the_footer_does_not_hide_the_end_of_the_page_while_pinned(page):
    scroll_bottom(page)
    main = page.locator("#app").bounding_box()
    assert main["y"] + main["height"] <= footer_box(page)["y"] + 1


def test_the_palette_can_be_scrolled_clear_of_the_pinned_footer(page):
    page.evaluate("window.scrollTo(0, 200)")  # past the header, so the palette is stuck to the view
    page.evaluate("document.querySelector('#tools').scrollTop = 1e6")
    last = page.locator("#tools button").last.bounding_box()
    assert last["y"] + last["height"] <= footer_box(page)["y"] + 1


def test_dismissing_is_not_stored_so_a_reload_pins_it_again_and_the_link_is_unchanged(page, site):
    st = ref.blank()
    st["title"] = "Footer"
    open_link(page, site, ref.encode(st))
    before = page.evaluate("location.hash")
    page.click("#footer-dismiss")
    assert page.evaluate("location.hash") == before
    page.reload()
    page.wait_for_function("window.QMG !== undefined")
    assert position(page) == "sticky"
    assert page.locator("#footer-dismiss").is_visible()


def test_the_dismiss_button_works_from_the_keyboard(page):
    page.focus("#footer-dismiss")
    page.keyboard.press("Enter")
    assert position(page) != "sticky"


def test_on_a_phone_the_pinned_footer_leaves_most_of_the_screen_free(page):
    page.set_viewport_size({"width": 390, "height": 844})
    scroll_top(page)
    box = footer_box(page)
    assert box["height"] < 844 * 0.4
    assert box["y"] + box["height"] == pytest.approx(844, abs=1)
    page.click("#footer-dismiss")
    assert footer_box(page)["y"] >= 844  # back at the page bottom, below the first screen


def test_the_footer_is_not_printed(page):
    page.emulate_media(media="print")
    assert page.locator("#footer").is_hidden()
