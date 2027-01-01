"""Optional visual smoke test. Run with Python Playwright and Chromium."""
from pathlib import Path
import os
import sys
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda r: errors.append(r.url) if r.url.startswith("http") else None)
    page.goto((root / "index.html").as_uri())
    assert page.locator("#catalog button").count() == 11
    for width in (360, 1280):
        page.set_viewport_size({"width":width,"height":820})
        for theme in ("dark","light"):
            assert page.locator("body").get_attribute("data-theme")==theme
            for btn in page.locator("#catalog button").all():
                btn.click()
                assert btn.get_attribute("aria-pressed")=="true"
                assert btn.inner_text() in page.title()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                page.click("#connect")
                assert "✓" in page.inner_text("#status")
                page.click("#connect")
                assert page.inner_text("#status")=="Не подключено"
            page.locator("#catalog button").first.click()
            if width==1280 and "--capture" in sys.argv and theme=="dark":
                page.screenshot(path=root / "docs/preview.png")
            page.click("#theme")
    page.locator("nav button").last.click()
    assert page.is_visible("#about")
    assert page.evaluate("Array.from(document.images).every(i=>i.naturalWidth>0)")
    page.goto((root / "starter/index.html").as_uri())
    page.click("#switch")
    assert page.locator("body").get_attribute("data-theme")=="dark"
    assert not errors,errors
    browser.close()
    print("44 combinations and starter passed")
