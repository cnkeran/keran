"""Run against the static directory on port 3000 with Python Playwright."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:3000/"


def check(page, url, offline):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.set_default_timeout(5000)
    if offline:
        page.context.set_offline(True)
        page.set_content(Path("index.html").read_text(encoding="utf8"))
    else:
        page.goto(url)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.locator("article").count() == 72
    assert page.evaluate("""new Set(words.map(w=>w.name)).size===words.length &&
        words.every(w=>w.py && w.year && w.sense && w.usage && w.topic && w.sentence)""")
    for text in ("显眼包", "xian yan bao", "XYB", "ＸＹＢ", "显眼宝"):
        page.fill("#query", text)
        assert page.locator(".word").first.inner_text() == "显眼包"
    page.locator(".open").first.click()
    assert page.inner_text("#title") == "显眼包"
    page.click("#save")
    if not offline:
        page.reload()
        assert page.inner_text("#title") == "显眼包"
        page.click("#copy")
        page.wait_for_selector("#copied:not(:empty)")
    page.locator("#related button").first.click()
    assert page.inner_text("#title") != "显眼包"
    page.keyboard.press("Escape")
    if not offline:
        page.reload()
        assert not page.is_visible("dialog")
    page.click("nav button:last-child")
    assert page.locator(".word").all_text_contents() == ["显眼包"]
    with page.expect_download() as info:
        page.click("#export")
    data = info.value.path().read_bytes()
    assert json.loads(data) == ["显眼包"]
    page.click(".star")
    assert page.is_disabled("#random")
    for buf in (b"not JSON", data, data):
        page.set_input_files("#file", {"name":"save.json","mimeType":"application/json","buffer":buf})
        page.wait_for_function("!document.getElementById('file').value")
        if buf != data:
            page.wait_for_selector("#notice:text('无法识别')")
            assert page.is_disabled("#export")
        else:
            page.wait_for_selector(".star")
            assert page.locator(".word").all_text_contents() == ["显眼包"]
    page.click("nav button:nth-child(2)")
    assert page.locator(".year").count() == 21
    page.select_option("#year", "2010")
    page.select_option("#topic", "情绪")
    page.click("#random")
    assert page.inner_text("#title") == "给力"
    page.click("#close")
    page.fill("#query", "abc123")
    assert page.is_visible("#reset") and page.is_disabled("#random")
    page.click("#clearFilters")
    assert page.locator("article").count() == 72
    assert not errors, errors


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path="/usr/bin/chromium")
        for width, height, offline in [(1440,920,False),(390,844,False),(320,640,True)]:
            page = browser.new_page(viewport={"width":width,"height":height})
            check(page, URL, offline)
            page.close()
            print(width, "offline" if offline else "HTTP", "passed")
        browser.close()
