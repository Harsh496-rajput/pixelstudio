"""Browser regression tests for canvas editing.

From the repository root, run
    python -m pip install pytest playwright
    python -m playwright install chromium
    python -m pytest -q tests/test_pixelstudio.py
"""

import os
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        yield browser
        browser.close()


@pytest.fixture
def page(browser):
    # Use an isolated origin and storage for each test. No development server required.
    app = Path(__file__).resolve().parents[1] / "index.html"
    page = browser.new_page(viewport={"width": 1150, "height": 850})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.route("https://app.test/", lambda route: route.fulfill(path=app))
    page.goto("https://app.test/")
    yield page
    page.close()
    assert not errors, errors


def test_stroke_ownership_and_undo(page):
    p = page
    bounds = p.locator("#canvas").bounding_box()
    x, y = bounds["x"] + 50, bounds["y"] + 60

    def white():
        return p.evaluate("""() => {
          const c=document.querySelector('canvas');
          const pixel=c.getContext('2d').getImageData(Math.round(75*c.width/c.getBoundingClientRect().width), Math.round(60*c.height/c.getBoundingClientRect().height),1,1).data;
          return pixel[0]===255 && pixel[1]===255 && pixel[2]===255
        }""")

    assert white()
    p.mouse.move(x, y)
    p.mouse.down()
    p.dispatch_event(
        "#canvas",
        "pointermove",
        {"pointerId": 97, "clientX": x + 110, "clientY": y + 90},
    )
    p.dispatch_event("#canvas", "pointerup", {"pointerId": 97})
    p.mouse.move(x + 50, y)
    p.mouse.up()
    assert not white()
    p.click("#undo")
    assert white()
    p.mouse.move(x, y)
    p.mouse.down(button="right")
    p.mouse.move(x + 50, y)
    p.mouse.up(button="right")
    assert white()
    p.mouse.move(x, y)
    p.mouse.down()
    p.dispatch_event("#canvas", "lostpointercapture", {"pointerId": 1})
    p.mouse.move(x + 50, y)
    p.mouse.up()
    assert white()


def test_text_clear_undo_and_png_dimensions(page):
    def canvas_state():
        return page.locator("canvas").evaluate("c => c.toDataURL()")

    blank = canvas_state()
    page.fill("#text", "Artwork")
    page.click("#add")
    drawn = canvas_state()
    assert blank != drawn
    page.click("#clear")
    assert blank == canvas_state()
    page.click("#undo")
    assert drawn == canvas_state()
    with page.expect_download() as download:
        page.click("#download")
    data = download.value.path().read_bytes()
    assert data.startswith(bytes.fromhex("89504e470d0a1a0a"))
    assert int.from_bytes(data[16:20], "big") == 1000
    assert int.from_bytes(data[20:24], "big") == 600


def test_redo_restores_pixels_and_a_new_edit_discards_future_states(page):
    canvas = page.locator("#canvas")
    page.fill("#text", "First")
    page.click("#add")
    painted = canvas.evaluate("c => c.toDataURL()")
    page.click("#undo")
    assert canvas.evaluate("c => c.toDataURL()") != painted
    page.click("#redo")
    assert canvas.evaluate("c => c.toDataURL()") == painted
    assert page.is_disabled("#redo")
    page.click("#undo")
    page.fill("#text", "Second")
    page.click("#add")
    assert page.is_disabled("#redo")
    assert canvas.evaluate("c => c.toDataURL()") != painted


def test_history_shortcuts_preserve_native_text_edits(page):
    def pixels():
        return page.locator("canvas").evaluate("c => c.toDataURL()")

    empty = pixels()
    page.fill("#text", "Heading")
    page.click("#add")
    image = pixels()
    assert image != empty
    page.keyboard.press("Control+z")
    assert pixels() == empty
    page.keyboard.press("Control+y")
    assert pixels() == image
    page.keyboard.press("Meta+z")
    assert pixels() == empty
    page.keyboard.press("Meta+Shift+z")
    assert pixels() == image
    page.focus("#text")
    page.keyboard.press("End")
    page.keyboard.type("!")
    page.keyboard.press("Control+z")
    assert page.input_value("#text") == "Heading"
    assert pixels() == image
