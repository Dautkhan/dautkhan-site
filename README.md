# Dautkhan Seitzhapar: personal website

A three-language (Kazakh, Russian, English), responsive personal portfolio website, built through a documented vibe-coding workflow for the KBTU Software Engineering course (TSIS #01).

- Live site: the public HTTPS URL is recorded in `04_Demo.txt` and in the release notes after deployment.
- Author: Dautkhan Seitzhapar ([github.com/Dautkhan](https://github.com/Dautkhan))
- AI tool used: Claude (Anthropic), Claude Opus 5.5, in the Claude app.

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

1. Create a free InfinityFree account and a hosting account with a free subdomain (for example `dautkhan.freedev.app`).
2. In the client area open **SSL Certificates**, issue the free certificate for the subdomain and wait until it is active. The site must open over `https://`.
3. Run `python build.py`.
4. Open **File Manager**, go to `htdocs/`, delete the default placeholder file if there is one, and upload **the contents** of `dist/` (including the hidden `.htaccess` file and the `assets/`, `kk/`, `ru/`, `en/` folders).
5. Open `https://<subdomain>/` and check all three languages, every page, the photo and the contact form on desktop and mobile.

`.htaccess` redirects HTTP to HTTPS. If the SSL certificate is not active yet, upload `.htaccess` only after it becomes active, otherwise the site will not open.

## Requirements and testing

See `docs/01_requirements.md` (FR-01…FR-12, NFR-01…NFR-09, AC-01…AC-12). Test cases and the traceability table are added in iteration 2 (`docs/04_testing.md`).

## License

- Code (templates, CSS, JavaScript, `build.py`): MIT License, see `LICENSE`.
- Personal content (texts in `content/`, the photo in `assets/img/`): © 2026 Dautkhan Seitzhapar, all rights reserved; not covered by the MIT License.
- No third-party code, fonts or icons are included.
