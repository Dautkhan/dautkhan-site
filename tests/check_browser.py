"""Browser checks on the generated site with Playwright (Chromium) and axe-core.

Usage:
  python build.py
  python -m http.server 8765 -d dist          # in another terminal
  python tests/check_browser.py [--axe path/to/axe.min.js] [--base http://localhost:8765]

Covers: navigation (FR-08, NFR-02), language switching and root redirect
(FR-02, FR-11, AC-02, AC-03), responsive layout (NFR-01, AC-08), mobile
menu, contact form (AC-06, AC-07), keyboard access (AC-09), no-JS
fallback, 404 page (AC-12), console errors and automated accessibility
rules (axe-core, NFR-03).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from urllib.parse import unquote

from playwright.sync_api import sync_playwright

EMAIL = json.loads((Path(__file__).resolve().parent.parent / "content" / "shared.json").read_text(encoding="utf-8"))["email"]
LANGS = ["kk", "ru", "en"]
PAGES = ["index", "education", "projects", "life", "contact"]
WIDTHS = [320, 375, 768, 1280, 1920]
ERRORS = {
    "kk": ("Атыңызды енгізіңіз", "Хабарлама кемінде 10"),
    "ru": ("Введите имя", "Сообщение должно быть"),
    "en": ("Enter your name", "The message must be"),
}

results: list[tuple[str, str, bool, str]] = []


def record(test_id, name, ok, detail=""):
    results.append((test_id, name, bool(ok), detail))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:8765")
    ap.add_argument("--axe", default=None, help="path to axe.min.js (npm install axe-core)")
    args = ap.parse_args()
    B = args.base

    with sync_playwright() as p:
        browser = p.chromium.launch()
        console_errors: list[str] = []

        def new_page(**kw):
            ctx = browser.new_context(**kw)
            page = ctx.new_page()
            page.on("console", lambda m: console_errors.append(f"{page.url}: {m.text}") if m.type == "error" else None)
            page.on("pageerror", lambda e: console_errors.append(f"{page.url}: {e}"))
            return ctx, page

        # B-01 navigation: every menu item on every page opens the right page in one click
        ctx, page = new_page(viewport={"width": 1280, "height": 900})
        bad = []
        clicks = 0
        for lang in LANGS:
            for src in PAGES:
                for i, dst in enumerate(PAGES):
                    page.goto(f"{B}/{lang}/{src}.html")
                    page.locator("#site-nav a").nth(i).click()
                    page.wait_for_load_state()
                    clicks += 1
                    if not page.url.endswith(f"/{lang}/{dst}.html"):
                        bad.append(f"{lang}/{src} -> item {i} -> {page.url}")
                    elif page.locator('#site-nav a[aria-current="page"]').get_attribute("href") != f"{dst}.html":
                        bad.append(f"{lang}/{dst} aria-current wrong")
        record("B-01", "Menu: every page reaches every other page in 1 click; current item marked", not bad,
               "; ".join(bad[:5]) or f"{clicks} clicks checked")
        ctx.close()

        # B-02 language switch keeps the page and changes lang/title
        ctx, page = new_page(viewport={"width": 1280, "height": 900})
        bad = []
        n = 0
        for src_lang in LANGS:
            for pg in PAGES:
                for dst_lang in LANGS:
                    page.goto(f"{B}/{src_lang}/{pg}.html")
                    page.click(f'.lang-switch a[data-lang="{dst_lang}"]')
                    page.wait_for_load_state()
                    n += 1
                    if not page.url.endswith(f"/{dst_lang}/{pg}.html") or page.get_attribute("html", "lang") != dst_lang:
                        bad.append(f"{src_lang}/{pg} -> {dst_lang}: {page.url}")
        record("B-02", "Language switch opens the same page in the chosen language (lang attr updated)", not bad,
               "; ".join(bad[:5]) or f"{n} switches checked")
        ctx.close()

        # B-03 root redirect: browser language, saved choice, fallback
        bad = []
        for locale, expected in [("ru-RU", "ru"), ("en-US", "en"), ("kk-KZ", "kk"), ("de-DE", "kk")]:
            ctx, page = new_page(locale=locale)
            page.goto(f"{B}/")
            page.wait_for_url(f"**/{expected}/index.html", timeout=5000)
            if not page.url.endswith(f"/{expected}/index.html"):
                bad.append(f"{locale} -> {page.url}")
            ctx.close()
        ctx, page = new_page(locale="ru-RU")
        page.goto(f"{B}/ru/projects.html")
        page.click('.lang-switch a[data-lang="en"]')
        page.wait_for_load_state()
        page.goto(f"{B}/")
        page.wait_for_url("**/en/index.html", timeout=5000)
        saved_ok = page.url.endswith("/en/index.html")
        ctx.close()
        record("B-03", "Root URL: browser language (ru/en/kk), fallback to kk, saved choice wins", not bad and saved_ok,
               "; ".join(bad) or f"ru-RU→ru, en-US→en, kk-KZ→kk, de-DE→kk; saved 'en' overrides ru-RU: {saved_ok}")

        # B-04 responsive: no horizontal scroll at 5 widths on all 15 pages, 16px text on mobile
        bad = []
        n = 0
        for w in WIDTHS:
            ctx, page = new_page(viewport={"width": w, "height": 800})
            for lang in LANGS:
                for pg in PAGES:
                    page.goto(f"{B}/{lang}/{pg}.html")
                    n += 1
                    sw = page.evaluate("document.documentElement.scrollWidth")
                    if sw > w:
                        bad.append(f"{lang}/{pg} @{w}px scrollWidth={sw}")
                    if w == 375:
                        # body text = paragraphs and list items, not small uppercase labels
                        fs = page.evaluate("""Math.min(...[...document.querySelectorAll(
                            'main .lead, main .prose, main .card p:not(.card__label), main .achievements li')]
                            .map(e => parseFloat(getComputedStyle(e).fontSize)))""")
                        if fs < 16:
                            bad.append(f"{lang}/{pg} body text {fs}px")
            ctx.close()
        record("B-04", "No horizontal scroll at 320/375/768/1280/1920 px; body text ≥ 16 px on mobile", not bad,
               "; ".join(bad[:5]) or f"{n} page renders checked")

        # B-05 mobile menu
        ctx, page = new_page(viewport={"width": 375, "height": 800})
        page.goto(f"{B}/ru/index.html")
        hidden_first = not page.is_visible("#site-nav")
        page.click(".nav-toggle")
        opened = page.is_visible("#site-nav") and page.get_attribute(".nav-toggle", "aria-expanded") == "true"
        page.keyboard.press("Escape")
        closed = not page.is_visible("#site-nav") and page.get_attribute(".nav-toggle", "aria-expanded") == "false"
        ctx.close()
        ctx, page = new_page(viewport={"width": 1280, "height": 900})
        page.goto(f"{B}/ru/index.html")
        desktop = page.is_visible("#site-nav") and not page.is_visible(".nav-toggle")
        ctx.close()
        record("B-05", "Mobile menu collapsed, opens with button, closes with Esc; desktop shows full menu",
               hidden_first and opened and closed and desktop,
               f"collapsed={hidden_first}, opens={opened}, Esc closes={closed}, desktop full menu={desktop}")

        # B-06 contact form validation in all languages + mailto
        bad = []
        mailto = None
        for lang in LANGS:
            ctx, page = new_page(viewport={"width": 375, "height": 800})
            captured = []
            page.on("requestfailed", lambda r: captured.append(r.url) if r.url.startswith("mailto:") else None)
            page.goto(f"{B}/{lang}/contact.html")
            page.click("#contact-form button[type=submit]")
            e1 = page.inner_text("#cf-name-error")
            e2 = page.inner_text("#cf-message-error")
            focus = page.evaluate("document.activeElement.id")
            inv = page.get_attribute("#cf-name", "aria-invalid")
            if not (e1.startswith(ERRORS[lang][0]) and e2.startswith(ERRORS[lang][1]) and focus == "cf-name" and inv == "true"):
                bad.append(f"{lang}: empty form -> '{e1}' / '{e2}', focus={focus}")
            page.fill("#cf-name", "A")
            page.fill("#cf-message", "Short")
            page.click("#contact-form button[type=submit]")
            if page.is_hidden("#cf-name-error") or page.is_hidden("#cf-message-error"):
                bad.append(f"{lang}: too-short values accepted")
            # D-02 regression: correct both fields after errors, then ONE click must send
            page.fill("#cf-name", "Айгерим")
            page.fill("#cf-message", "Сәлем! Тағылымдама туралы сөйлескім келеді.")
            page.click("#contact-form button[type=submit]")
            page.wait_for_timeout(400)
            if not captured:
                bad.append(f"{lang}: no mailto navigation")
            else:
                mailto = mailto or unquote(captured[0])
            if not page.is_hidden("#cf-name-error"):
                bad.append(f"{lang}: error still shown for valid name")
            if EMAIL not in page.inner_text(".form__status"):   # review R-03 fallback
                bad.append(f"{lang}: status has no fallback address")
            if page.get_attribute("#cf-message", "maxlength") != "300":   # review R-02
                bad.append(f"{lang}: message maxlength is not 300")
            ctx.close()
        ok_mail = bool(mailto) and mailto.startswith(f"mailto:{EMAIL}?subject=") and "Айгерим" in mailto
        record("B-06", "Contact form: translated errors, focus on first error, short input rejected, valid input → mailto",
               not bad and ok_mail, "; ".join(bad) or f"kk/ru/en OK; e.g. {mailto[:90]}…")

        # B-07 keyboard: skip link first, visible focus
        ctx, page = new_page(viewport={"width": 1280, "height": 900})
        page.goto(f"{B}/en/projects.html")
        page.keyboard.press("Tab")
        first = page.evaluate("document.activeElement.className")
        skip_visible = page.evaluate("document.activeElement.getBoundingClientRect().top >= 0")
        page.keyboard.press("Enter")
        main_focused = page.evaluate("location.hash") == "#main"
        # Tab through every focusable element of the contact page (the richest page)
        page.goto(f"{B}/en/contact.html")
        no_outline, seen = [], 0
        for _ in range(40):
            page.keyboard.press("Tab")
            info = page.evaluate("[document.activeElement.tagName, getComputedStyle(document.activeElement).outlineStyle,"
                                 " document.activeElement.textContent.trim().slice(0, 20)]")
            if info[0] == "BODY":
                break
            seen += 1
            if info[1] == "none":
                no_outline.append(info[2] or info[0])
        ctx.close()
        record("B-07", "Keyboard: first Tab = visible skip link, Enter jumps to content, every focusable element shows an outline",
               first == "skip-link" and skip_visible and main_focused and not no_outline,
               f"first focus={first}, skip→#main={main_focused}, {seen} focusable elements, without outline: {no_outline or 0}")

        # B-08 works without JavaScript
        ctx, page = new_page(viewport={"width": 375, "height": 800}, java_script_enabled=False)
        page.goto(f"{B}/kk/education.html")
        nav_visible = page.is_visible("#site-nav")
        page.click('.lang-switch a[data-lang="en"]')
        switched = page.url.endswith("/en/education.html")
        page.goto(f"{B}/")
        entry_links = page.locator(".entry__langs a").count()
        ctx.close()
        record("B-08", "Without JavaScript: menu visible, language links work, root shows 3 language links",
               nav_visible and switched and entry_links == 3,
               f"menu visible={nav_visible}, switch={switched}, root links={entry_links}")

        # B-09 404 page
        ctx, page = new_page()
        page.goto(f"{B}/404.html")
        links = page.eval_on_selector_all(".entry__block a", "els => els.map(e => e.getAttribute('href'))")
        langs = page.eval_on_selector_all(".entry__block", "els => els.map(e => e.lang)")
        ctx.close()
        record("B-09", "404 page offers home links in kk/ru/en", links == ["/kk/index.html", "/ru/index.html", "/en/index.html"]
               and langs == LANGS, f"links={links}")

        # B-10 axe-core automated accessibility rules
        if args.axe:
            axe_src = open(args.axe, encoding="utf-8").read()
            violations = []
            n = 0
            for w in (375, 1280):
                # reduced motion: axe must not measure contrast in the middle of the fade-in animation
                ctx, page = new_page(viewport={"width": w, "height": 900}, reduced_motion="reduce")
                urls = [f"{B}/{l}/{pg}.html" for l in LANGS for pg in PAGES] + [f"{B}/404.html"]
                for url in urls:
                    page.goto(url)
                    page.add_script_tag(content=axe_src)
                    res = page.evaluate("axe.run(document, {runOnly: ['wcag2a','wcag2aa','wcag21a','wcag21aa','best-practice']})")
                    n += 1
                    for v in res["violations"]:
                        violations.append(f"{url.split(B)[1]}@{w}: {v['id']} ({len(v['nodes'])})")
                ctx.close()
            record("B-10", "axe-core WCAG 2.1 A/AA + best-practice rules on all pages (375 and 1280 px)", not violations,
                   "; ".join(violations[:6]) or f"{n} page scans, 0 violations")

        # B-12 first screen at 1280x800 shows photo, name, tagline and both buttons (AC-01)
        bad = []
        ctx, page = new_page(viewport={"width": 1280, "height": 800}, reduced_motion="reduce")
        for lang in LANGS:
            page.goto(f"{B}/{lang}/index.html")
            page.wait_for_function("document.querySelector('.hero__photo img').complete")
            for sel in (".hero__photo img", ".eyebrow", "#page-title", ".actions .btn--primary", ".actions .btn:not(.btn--primary)"):
                box = page.locator(sel).bounding_box()
                if not box or box["y"] + box["height"] > 800:
                    bad.append(f"{lang}: {sel} below the fold")
            if page.evaluate("document.querySelector('.hero__photo img').naturalWidth") == 0:
                bad.append(f"{lang}: photo not loaded")
        ctx.close()
        record("B-12", "Home first screen (1280×800): photo, name, tagline, Projects and Contact buttons visible", not bad,
               "; ".join(bad) or "kk, ru, en OK")

        record("B-11", "No JavaScript errors in the console on any visited page", not console_errors,
               "; ".join(console_errors[:3]) or "0 errors")
        browser.close()

    width = max(len(r[1]) for r in results)
    failed = 0
    for test_id, name, ok, detail in results:
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {test_id}  {name.ljust(width)}  {detail}")
    print(f"\n{len(results) - failed}/{len(results)} browser checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
