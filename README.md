# Dautkhan Seitzhapar: personal website

A three-language (Kazakh, Russian, English), responsive personal portfolio website, built through a documented vibe-coding workflow for the KBTU Software Engineering course (TSIS #01).

- Live site: https://bbd.freedev.app
- Author: Dautkhan Seitzhapar ([github.com/Dautkhan](https://github.com/Dautkhan))
- Vibe coding platform: Claude app (Anthropic), model Claude Opus 5.5. Prompts and responses: `03_AI_Evidence.pdf` (submitted separately).
- Release: tag `v1.0` (05.12.2026). Code review record: `docs/05_code_review.md`.

## Features

- 5 pages × 3 languages: Home, Education, Projects & skills, Hobbies & achievements, Contact.
- Language switcher on every page that keeps you on the same page; the root URL remembers your choice.
- Mobile-first layout with a collapsible menu; works without JavaScript.
- Contact form with translated validation messages that opens the visitor's email app (nothing is stored).
- Accessibility basics: skip link, visible focus, alt text, `lang` attributes, `aria-current`, labelled form fields.
- No cookies set by the site, no analytics, no third-party scripts, fonts or frameworks.

## Repository structure

```
content/        kk.json, ru.json, en.json (all texts) + shared.json (email, links, skills)
templates/      base.html, page templates, entry page, 404 page, .htaccess template
assets/         style.css, early.js, main.js, entry.js, img/
build.py        static site generator (Python standard library only)
dist/           generated release (not committed; created by build.py)
docs/           requirements, privacy review, texts, design, UML sources, AI evidence
AGENTS.md       instructions for AI coding agents
```

## Commands

Requires Python 3.10 or newer. No packages to install.

```bash
python build.py                        # generate dist/ and check translations
python -m http.server 8000 -d dist     # preview at http://localhost:8000
```

`build.py` stops with an error if a key is missing in one of the language files, if a placeholder is unknown, or if words like "TODO" or "lorem ipsum" appear in the output.

## Editing content

Change texts only in `content/*.json`. Keep the same keys in all three files, then run `python build.py`.

## Deployment (InfinityFree)

1. Create a free InfinityFree account and a hosting account with a free subdomain (this site uses `bbd.freedev.app`). If account creation fails with "A DNS error occurred", wait a few minutes and try again.
2. HTTPS: free InfinityFree subdomains are covered automatically by a system-wide certificate; no custom SSL certificate can or needs to be issued.
3. Run `python build.py`, then zip the **contents** of `dist/` (including the hidden `.htaccess`).
4. Open **File Manager**, **enter** `htdocs/` (extraction is only allowed inside it), delete the default `index2.html` and placeholder file, and use **Upload & Unzip** with the zip.
5. Open `https://bbd.freedev.app/` and check all three languages, every page, the photo and the contact form on desktop and mobile.

`.htaccess` redirects HTTP to HTTPS, serves the custom 404 page and sets security headers.

## Requirements and testing

See `docs/01_requirements.md` (FR-01…FR-12, NFR-01…NFR-09, AC-01…AC-12) and `docs/04_testing.md` (test cases, results, defects, traceability).

```bash
python build.py
python tests/check_static.py                       # 13 checks, standard library only
python -m http.server 8765 -d dist &               # serve the build
pip install playwright && python -m playwright install chromium
npm install axe-core                               # optional, for accessibility rules
python tests/check_browser.py --axe node_modules/axe-core/axe.min.js   # 12 browser checks
```

## License

- Code (templates, CSS, JavaScript, `build.py`): MIT License, see `LICENSE`.
- Personal content (texts in `content/`, the photo in `assets/img/`): © 2026 Dautkhan Seitzhapar, all rights reserved; not covered by the MIT License.
- No third-party code, fonts or icons are included.
