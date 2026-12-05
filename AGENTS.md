# AGENTS.md: instructions for AI coding agents

## Project

Personal portfolio website of Dautkhan Seitzhapar (KBTU, Software Engineering TSIS #01).
Static, three-language (Kazakh `kk`, Russian `ru`, English `en`), responsive, hosted on InfinityFree over HTTPS.

Read before changing anything:

- `docs/01_requirements.md`: FR, NFR, user stories, acceptance criteria (AC-01 … AC-12)
- `docs/02_content_privacy.md`: what may and may not be published
- `docs/content_texts.md`: the approved texts in all three languages
- `docs/03_design.md`: sitemap, architecture, design decisions

## Repository map

```
content/        kk.json, ru.json, en.json: ALL visible texts (same keys in every file)
templates/      base.html + one template per page (no hard-coded texts)
assets/         style.css, early.js (JS flag), main.js (menu, language memory, form), entry.js (root redirect), img/
build.py        generates dist/ from content + templates (Python 3.10+, standard library only)
dist/           generated release, uploaded to InfinityFree htdocs/ (do not edit by hand)
tests/          check_static.py (stdlib) and check_browser.py (Playwright + axe-core)
docs/           requirements, privacy, design, diagrams, tests, AI evidence
```

## Commands

```bash
python build.py                       # build the site into dist/ and check translation keys
python -m http.server 8000 -d dist    # preview at http://localhost:8000
python tests/check_static.py          # 13 static checks
python -m http.server 8765 -d dist &  # then:
python tests/check_browser.py --axe node_modules/axe-core/axe.min.js   # 12 browser checks
```

## Conventions

- Semantic HTML5: `header`, `nav`, `main`, `section`, `footer`; one `h1` per page.
- Every visible string, `title`, meta description, `alt` text and validation message comes from `content/*.json`. Never hard-code text in templates or JavaScript.
- All three JSON files must have exactly the same keys; `build.py` fails if not.
- UTF-8 everywhere; each page sets `<html lang="...">` and `hreflang` alternates.
- CSS: plain CSS with custom properties, mobile-first, no frameworks, no external fonts.
- JavaScript: vanilla, no libraries, no inline event handlers, the site must stay usable without JS.
- External links: `target="_blank" rel="noopener noreferrer"`.
- Accessibility: skip link, visible focus, contrast ≥ 4.5:1, `aria-current` in the menu, `aria-expanded` on the menu button, form errors linked with `aria-describedby`.

## Must not

- Publish date of birth, student ID, phone, home address, grades, documents.
- Invent facts, skills, projects, links or achievements that are not in `docs/content_texts.md`.
- Leave placeholder text ("Lorem ipsum", "TODO", "your-email@example.com") in `dist/`.
- Add cookies, analytics, trackers, CDNs or any third-party scripts.
- Commit secrets, passwords or `.env` files.

## Definition of done for a change

1. `python build.py` runs without errors or missing-key warnings.
2. `tests/check_static.py` and `tests/check_browser.py` pass completely.
3. The related acceptance criteria in `docs/01_requirements.md` still pass.
4. Pages checked at 375 px and 1280 px wide, in all three languages.
