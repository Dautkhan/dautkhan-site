# T4 evidence: exact initial prompt and first usable output

- Tool / model: Claude (Anthropic), Claude Opus 5.5, Claude app
- Date: 05.12.2026, 00:43 (Asia/Almaty)
- Context given to the model before this prompt: the assignment PDF, my personal facts, my answers to its questions, and the files `AGENTS.md`, `docs/01_requirements.md`, `docs/02_content_privacy.md`, `docs/content_texts.md`, `docs/03_design.md` (context engineering).

## Exact initial prompt

```
Role: You are my AI coding assistant for KBTU Software Engineering TSIS #01.
Task: Generate the first working version (v0.1) of my personal website in the repository dautkhan-site.

Context — read first: AGENTS.md, docs/01_requirements.md, docs/02_content_privacy.md, docs/content_texts.md, docs/03_design.md.

Build:
1. content/kk.json, ru.json, en.json from docs/content_texts.md (identical keys).
2. templates/base.html + home, education, projects, life, contact templates.
3. assets/style.css (mobile-first, plain CSS, no frameworks) and assets/main.js (mobile menu, save language in localStorage, contact-form validation that builds a mailto link).
4. build.py (Python standard library only): generates dist/kk|ru|en/*.html, root index.html with language redirect, 404.html, .htaccess (HTTPS redirect, ErrorDocument 404, UTF-8), copies assets, fails if JSON keys differ.
5. README.md and LICENSE (MIT for code, photo excluded).

Constraints: follow the "Must not" list in AGENTS.md. Contact email: bbdavi@icloud.com. No placeholder text.
Acceptance: cover FR-01–FR-12 and AC-01–AC-12. Run the build, show the file tree and explain how to preview locally.
```

## First usable output

The first usable output is the commit tagged `v0.1` in this repository: `content/`, `templates/`, `assets/`, `build.py`, `README.md`, `LICENSE`.

Checks the model ran on that output before handing it over:

- `python build.py` → `OK: 15 language pages + index.html + 404.html + .htaccess`
- Missing-key check: deleting a key from `ru.json` makes the build fail with the exact key name.
- Headless Chromium at 1280 px and 375 px: no horizontal scroll on any page, no console errors.
- Menu button opens and closes the menu (Escape closes it); the language switch keeps the same page and saves the choice; the root URL then redirects to the saved language.
- Empty form → translated error messages, focus moves to the first invalid field; valid form → a `mailto:` link with an encoded subject and body.

Problems found in the generated output and fixed in the same session:

1. The `main` element lost its top padding because the `.container` class overrode it. Fixed with the `main.container` selector.
2. On desktop the long Kazakh menu labels did not fit in one row with the brand and the language switcher. The header was changed to two rows (brand + languages, then menu).
3. The privacy statement said "no cookies", but InfinityFree may set its own anti-bot cookie. The text was corrected in all three languages.
