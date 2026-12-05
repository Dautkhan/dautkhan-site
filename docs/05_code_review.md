# T7. Agentic Code Review

- Reviewer: Claude (Anthropic), Claude Opus 5.5, acting as a strict senior reviewer
- Reviewed revision: commit `c407475` (after iteration 2 testing fixes)
- Prompt: "Agentic code review: Review the dautkhan-site repository (after the iteration 2 fixes) as a strict senior reviewer against AGENTS.md, docs/01_requirements.md and docs/04_testing.md. Look at correctness, security, accessibility, privacy, maintainability and translation quality. Give numbered findings with file and line, severity and a suggested fix. Do not change any code yet — I will decide which findings to accept, correct or reject."
- The agent was told not to change code. I made every decision below myself; the changes were made afterwards and verified with the test suites.

## Findings and decisions

| ID | Severity | Location | Finding | Decision | Reason |
|----|----------|----------|---------|----------|--------|
| R-01 | Medium | `templates/htaccess.txt:23–24`, `base.html:12–14`, `404.html:9`, `entry.html:11` | CSS/JS are cached for 7 days but keep the same file names, so returning visitors get stale files after a deployment (seen in manual test M-05: the 404 heading kept its old colour) | **Accepted** | Real problem observed on the live site; a stale `main.js` could bring back defect D-02 |
| R-02 | Medium | `templates/contact.html:29` | `maxlength="1500"`: Cyrillic text is URL-encoded to 6 characters per letter, so a long message makes a ~9 000-character `mailto:` link; many mail clients and Windows cut links at about 2 000 characters | **Accepted with correction** | The AI proposed 300 characters **plus a live character counter**. I kept the 300 limit but dropped the counter: it needs three more translations and extra JavaScript, and the browser already stops typing at 300 |
| R-03 | Low | `assets/main.js:76–77` | After submit the page only says "Opening your email app…"; with no mail app configured the visitor is stuck | **Accepted** | Cheap fix, removes a dead end |
| R-04 | Low | `content/kk.json:29`, `ru.json:29`, `en.json:29` | The age "19" is hard-coded and becomes false on 15.02.2027 | **Rejected** | I chose to show my age; the site is assessed this semester, when it is true. Calculating it automatically would require publishing my date of birth, which my privacy review forbids. Recorded as a known limitation in `04_Demo.txt` |
| R-05 | Low | `templates/htaccess.txt:13–19` | No `Strict-Transport-Security` header, so the very first `http://` request can be intercepted before the redirect | **Accepted** | Standard hardening; added without `includeSubDomains`/`preload` because `freedev.app` is shared with other users |
| R-06 | Low | `build.py:243` | `copytree` publishes everything in `assets/`; macOS Finder creates `.DS_Store` files that would be uploaded | **Accepted** | I build on a Mac, so this would really happen |
| R-07 | Low | `tests/check_browser.py:185`, `AGENTS.md` | The test hard-codes the email address; `AGENTS.md` does not mention `tests/`, `early.js`, `entry.js` or the test commands, so an agent would not run the tests | **Accepted** | Keeps the repository agent-ready and the tests independent of content |
| R-08 | Info | `templates/base.html:13` | `early.js` is a render-blocking request; could be inlined with a CSP hash | **Rejected** | 89 bytes, cached, Lighthouse Performance is already 100; inlining needs a CSP hash in the build for no measurable gain |

Also checked by the reviewer, no issue: HTML escaping of all JSON text in `render()` (no XSS path), `encodeURIComponent` on form input (no `&cc=`/`&bcc=` injection into the email), no EXIF/GPS metadata in the photo, `rel="noopener noreferrer"` on external links, no secrets, consistent terminology across the three languages.

## Changes made

| Finding | Change | Verification |
|---------|--------|--------------|
| R-01 | `build.py` appends `?v=<first 8 hex of SHA-256>` to every asset URL (`add_asset_versions()`; 71 links per build) | S-13: all asset links versioned; S-04: 0 broken references |
| R-02 | `maxlength="300"` on the message field | B-06 checks the attribute |
| R-03 | `success` text in kk/ru/en now ends with "…if nothing opens, write to {email}"; `main.js` fills in the address from `data-email` | B-06 checks the address appears in the status line |
| R-05 | `Header always set Strict-Transport-Security "max-age=31536000"` | S-10 checks the header |
| R-06 | `copytree(..., ignore=shutil.ignore_patterns(".DS_Store", "Thumbs.db", "desktop.ini", "*.psd", "*.tmp"))` | Tested by creating `assets/.DS_Store`: not copied to `dist/`; S-13 |
| R-07 | Test reads the email from `content/shared.json`; `AGENTS.md` lists `tests/`, all JS files, the test commands and "both suites pass" in the definition of done | Suites run green |

Results after the changes: static checks 13/13, browser checks 12/12, Nu Html Checker 0 errors, Lighthouse 100/100/100/100 on 12 runs.
