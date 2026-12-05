# T6. Testing, Quality Assurance and Traceability

- System under test: `dautkhan-site`, v0.1 (commit `895e213`) and the fixed build of iteration 2
- Live site: https://bbd.freedev.app (InfinityFree, free subdomain, HTTPS)
- Test date: 05.12.2026
- Tester: Dautkhan Seitzhapar, with Claude (Anthropic) running the automated checks

## 1. Test approach

| Level | Tool | What it covers | How to run |
|-------|------|----------------|-----------|
| Build checks | `build.py` | Translation keys identical in kk/ru/en; unknown placeholders; "TODO"/"lorem ipsum" in output | `python build.py` |
| Static checks (13) | `tests/check_static.py` (Python standard library) | lang/title/meta, Kazakh letters, internal links and anchors, external link safety, alt text and headings, privacy scan, secrets scan, page weight, `.htaccess`, required content, privacy statement, junk files and asset versions (S-13, added after code review) | `python tests/check_static.py` |
| Browser checks (12) | `tests/check_browser.py` (Playwright 1.63, Chromium 158) + axe-core 4.14.1 | navigation, language switching, root redirect, 5 screen widths, mobile menu, contact form, keyboard, no-JS fallback, 404 page, WCAG 2.1 A/AA rules, console errors, first screen | `python tests/check_browser.py --axe node_modules/axe-core/axe.min.js` |
| Audits | Lighthouse 13.7.0, html5validator 0.4.2 (Nu Html Checker) | performance, accessibility, best practices, SEO; HTML and CSS validity | see `docs/test-results/` |
| Manual | Safari (macOS), phones, another person | real devices, live hosting, HTTPS, usability | sections 5 and 6 |

The automated checks run against the local build served by `python -m http.server`. Raw outputs are saved in `docs/test-results/` (`static_checks.txt`, `browser_checks.txt`, `lighthouse.txt`, `w3c_validation.txt`, `screens/`).

## 2. Test cases

Type: A = automated, M = manual. "v0.1" is the first run on the AI-generated version; "Final" is the run after the iteration 2 fixes.

| ID | Area | Steps | Expected result | Type / check | v0.1 | Final |
|----|------|-------|-----------------|--------------|------|-------|
| TC-01 | Navigation | From each of the 15 pages click every menu item | The right page opens in 1 click; the current item has `aria-current="page"` | A: B-01 (75 clicks) | PASS | PASS |
| TC-02 | Language switching | On each page click ҚАЗ / РУС / ENG | The same page opens in the chosen language; `<html lang>` changes | A: B-02 (45 switches) | PASS | PASS |
| TC-03 | Language memory | Open `/` with browser language ru, en, kk, de; choose ENG, reopen `/` | ru→/ru/, en→/en/, kk→/kk/, other→/kk/; saved choice wins | A: B-03 | PASS | PASS |
| TC-04 | Translations | Compare keys of kk/ru/en; check titles, meta, Kazakh letters | 113 keys in each file; unique translated titles; ә ғ қ ң ө ұ ү і present | A: S-01, S-02, S-03 + M: read every page | PASS | PASS |
| TC-05 | Required content | Check education, subjects, skills, project card, hobbies, olympiad in every language | All items present on kk, ru and en pages | A: S-11, B-12 | (added in it. 2) | PASS |
| TC-06 | Responsive layout | Render all 15 pages at 320, 375, 768, 1280, 1920 px | No horizontal scroll; body text ≥ 16 px on mobile | A: B-04 (75 renders) | FAIL (test selector) | PASS after D-05 |
| TC-07 | Mobile menu | At 375 px open and close the menu; at 1280 px look at the header | Collapsed → opens with button → Esc closes; desktop shows full menu | A: B-05 | PASS | PASS |
| TC-08 | Links | Check every internal link, anchor and asset; check external links | 0 broken internal references; external links open in a new tab with `rel="noopener noreferrer"` and are reachable | A: S-04, S-05 + reachability check | **FAIL: D-06** | PASS (link removed) |
| TC-09 | Contact form | Submit empty, too short, then valid input in kk/ru/en | Translated errors, focus on the first error, short input rejected, valid input opens a `mailto:` letter with subject and body | A: B-06 | **FAIL: D-02** | PASS |
| TC-10 | Keyboard access | Press Tab from the top; Enter on skip link; Tab through the contact page | First Tab = visible "skip to content"; Enter jumps to `#main`; all 16 focusable elements show an outline | A: B-07, S-06 | FAIL (test script) | PASS |
| TC-11 | Accessibility rules | axe-core WCAG 2.1 A/AA + best-practice on 16 pages at 375 and 1280 px; Lighthouse | 0 violations; Lighthouse Accessibility ≥ 90 | A: B-10, Lighthouse | FAIL (test timing) | PASS after D-04 (0 violations, Lighthouse 100) |
| TC-12 | Performance | Page weight; Lighthouse mobile and desktop on 6 pages | Page < 300 KB, photo < 50 KB, Performance ≥ 85 | A: S-09, Lighthouse | PASS (38.8 KB, photo 19.9 KB, 100) | PASS (same) |
| TC-13 | No-JavaScript fallback | Disable JS; open a page, switch language, open `/` | Menu visible, language links work, root shows 3 language links | A: B-08 | PASS | PASS |
| TC-14 | Error handling (404) | Open `/404.html` locally; open a wrong URL on the live site | Custom page with home links in kk, ru, en | A: B-09 + M: live | PASS (local) | PASS (local); live: see §5 |
| TC-15 | Privacy and security | Scan published files for date of birth, student ID, phone, grades; scan repo for secrets; check `.htaccess` | 0 matches; HTTPS redirect, 404 rule, UTF-8, security headers present; privacy link on all pages | A: S-07, S-08, S-10, S-12 | PASS | PASS |
| TC-16 | HTML / CSS validity | Validate 17 HTML files and `style.css` with the Nu Html Checker | No HTML errors | A: html5validator | **FAIL: D-03** (3 errors) | PASS (0 HTML errors; 2 CSS notes rejected, see §3) |
| TC-17 | SEO / metadata | Lighthouse SEO on 6 pages | SEO ≥ 90, hreflang valid | A: Lighthouse | 90–91, **D-01** hreflang | 100 |
| TC-18 | Browser compatibility | Open the site in Safari (macOS), Safari (iPhone), Chrome (desktop/Android) | Same layout and behaviour; Kazakh letters render | M (Chromium automated in all A tests) | Safari macOS PASS (evidence 05–07) | see §5 |
| TC-19 | Deployed site | Open https://bbd.freedev.app, all pages, HTTPS, Kazakh text | Site loads over HTTPS; language redirect; Kazakh letters correct | M | PASS (evidence 05, 06, 07) | re-check after v1.0 upload, §5 |
| TC-20 | User test | Another person completes 4 tasks on their own phone | All tasks completed without help; problems recorded | M | — | PASS (§6) |

## 3. Defects found and fixed

| ID | Found by | Description | Severity | Fix | Re-test |
|----|----------|-------------|----------|-----|---------|
| D-01 | Lighthouse SEO (TC-17) | `hreflang` links used relative URLs (`../kk/contact.html`); search engines require absolute URLs. SEO score 90–91 | Low | `base_url` added to `content/shared.json`; `build.py` now writes absolute `hreflang` and `canonical` links | SEO 100 on all 12 runs |
| D-02 | Browser test B-06 (TC-09) | After an invalid submit, correcting the message and clicking "Write an email" once did nothing. The error text disappeared on `blur`, the button moved up during the click and the click was lost | **High** (main contact path broken for a real user flow) | `main.js`: errors are now cleared while the visitor types (`input` event) instead of on `blur`, so the button no longer moves under the pointer | B-06 PASS in kk/ru/en, including the regression flow |
| D-03 | Nu Html Checker (TC-16) | `fetchpriority` attribute on the home photo reported as not allowed (3 errors, one per language) | Low | Attribute removed; LCP unchanged (1.0 s mobile) | 0 HTML errors |
| D-04 | axe-core B-10 (TC-11) | "404" heading in gold `#c9a227` on `#fbfaf7` had contrast 2.3:1 (needs ≥ 3:1 for large text) | Medium | Colour changed to `#8a6a00` (4.9:1) | 0 axe violations on 32 scans |
| D-05 | Browser test B-04 (TC-06) | Form hint and error messages were 14.4 px, below the 16 px rule of AC-08 | Low | `.form__hint` and `.field__error` set to 1 rem (16 px) | B-04 PASS |
| D-06 | Reachability check (TC-08) | The "Code on GitHub" link points to `github.com/Dautkhan/Finance-Tracker-API`, but the repository is not publicly accessible (Git asks for credentials), so visitors get a 404 | **High** (dead link in the portfolio) | Owner decision: the repository stays private and the link is removed from the Projects page in all languages; FR-06 and AC-05 updated | S-04, S-05, S-11 PASS; no link to the private repository in `dist/` |

Problems in the test scripts themselves (not product defects), corrected and recorded honestly:

- B-04 first measured the small uppercase labels (12.8–13.6 px) instead of body text. The selector was narrowed to paragraphs and list items.
- B-07 counted the browser leaving the page after the last link as "no outline". The test now tabs through the page and stops at `BODY`.
- B-10 ran axe in the middle of the 0.5 s fade-in animation, so text was half-transparent and failed contrast. The test now uses `reduced_motion="reduce"`. A manual check with a 1.5 s wait showed 0 violations, which confirms it was a timing artefact.

Rejected findings:

- The CSS validator reports `text-underline-offset` and `aspect-ratio` as unknown. Both are standard properties (CSS Text Decoration Level 4, CSS Box Sizing Level 4) supported by all target browsers; the bundled validator only knows CSS 3. No change.

## 4. Automated results (final run)

- `build.py`: OK, 15 language pages + `index.html` + `404.html` + `.htaccess`.
- Static checks: **13/13 PASS** (`docs/test-results/static_checks.txt`, re-run after the code review fixes). Heaviest page 38.8 KB, photo 19.9 KB, 246 internal references, 0 broken.
- Browser checks: **12/12 PASS** (`docs/test-results/browser_checks.txt`, re-run after the code review fixes; B-06 now also checks the R-02 and R-03 changes). 75 navigation clicks, 45 language switches, 75 responsive renders, 32 axe scans with 0 violations, 0 console errors.
- Lighthouse (6 pages × mobile/desktop): Performance 100, Accessibility 100, Best Practices 100, SEO 100; LCP 0.9–1.1 s mobile, 0.3 s desktop; CLS 0; TBT 0–20 ms (`docs/test-results/lighthouse.txt`).
- Nu Html Checker: 17 HTML files, 0 errors (`docs/test-results/w3c_validation.txt`).

Limits of the automated tests: only Chromium could be installed in the test environment (Firefox and WebKit downloads were blocked), so other browsers are covered by the manual checks below. Lighthouse ran on a local server; the live host adds its own latency.

## 5. Manual checks on the live site (to be run by Dautkhan after uploading v1.0)

| # | Check | Device / browser | Expected | Result | Evidence |
|---|-------|------------------|----------|--------|----------|
| M-01 | https://bbd.freedev.app loads, address starts with `https://` | Safari, macOS | Site opens over HTTPS | PASS (v0.1) | `evidence/06_live_https_url.png` |
| M-02 | Kazakh home page renders all letters | Safari, macOS | ә ғ қ ң ө ұ ү і correct | PASS (v0.1) | `evidence/07_live_kk_home.png` |
| M-03 | Russian home page, photo loaded | Safari, macOS | Photo, text, menu visible | PASS (v0.1) | `evidence/05_live_ru_home.png` |
| M-04 | `http://bbd.freedev.app` redirects to `https://` | Safari, macOS | Address changes to https | PASS (05.12.2026) | `evidence/12_live_http_to_https.png` |
| M-05 | `https://bbd.freedev.app/abc` shows the custom 404 page | Safari, macOS | Page with 3 home links | PASS (05.12.2026). Note: the "404" was still the old light gold, because Safari served the cached `style.css` from v0.1 (the `.htaccess` caches CSS for 7 days). Recorded as review finding: no cache-busting | `evidence/10_live_404_page.png` |
| M-06 | All 5 pages × 3 languages open; switcher keeps the page | Safari, macOS | 15 pages OK | PASS (v0.2, 05.12.2026) | `evidence/09_live_en_education_safari.png`, `evidence/08_htdocs_v0.2_upload.png` |
| M-07 | iPhone: menu button, language switch, no horizontal scroll | Safari, iOS | Works, readable | PASS (reported by owner, no screenshot) | — |
| M-08 | Contact form opens the Mail app with the letter | Safari / Mail | Mail opens with subject and text | PASS (reported by owner; the email link opening Mail was screenshotted, the form itself was not) | — |
| M-09 | Desktop Chrome or Android Chrome: one full pass | Chrome | Same as Safari | PASS (reported by owner, no screenshot) | — |
| M-10 | GitHub profile link on the Contact page opens in a new tab | Safari, macOS | github.com/Dautkhan opens | PASS (05.12.2026) | `evidence/11_live_github_profile_link.png` |

## 6. User test with another person

Protocol: the participant uses their own phone, gets only the address `bbd.freedev.app` and the tasks below, and is not helped. Write down what happens, then any changes made because of it.

Tasks:

1. Switch the site to the language you read best.
2. Find which university Dautkhan studies at and in which year.
3. Find one project and open its code.
4. Write him a short message through the form.

| Participant (role, no full name needed) | Device / browser | Task 1 | Task 2 | Task 3 | Task 4 | Comments | Change made |
|----------------------------------------|------------------|--------|--------|--------|--------|----------|-------------|
| Younger brother (not an IT student) | his phone | Done | Done | Done (project card; the code link had been removed by then, see D-06) | Done | "Everything works"; no problems reported | None needed |

Result: TC-20 PASS (05.12.2026, reported by the author).

## 7. Requirements traceability

| Acceptance criterion | Requirement | Test cases | Automated checks | Result |
|----------------------|-------------|-----------|------------------|--------|
| AC-01 First screen: photo, name, tagline, Projects and Contact buttons at 1280 px | FR-01 | TC-05 | B-12 | PASS |
| AC-02 ENG→ҚАЗ on Projects opens Kazakh Projects, `lang="kk"` | FR-02, NFR-08 | TC-02, TC-04 | B-02, S-01, S-02, S-03 | PASS |
| AC-03 Saved language used by the root URL | FR-11 | TC-03 | B-03 | PASS |
| AC-04 Education page: KBTU, major, year, Dostyq School 2024, subjects without grades | FR-03, FR-04, NFR-04 | TC-05, TC-15 | S-11, S-07 | PASS |
| AC-05 Projects page: 7 skills, Finance Tracker card with description and stack (updated after D-06) | FR-05, FR-06 | TC-05, TC-08 | S-11, S-05 | PASS |
| AC-06 Empty/short form shows translated errors, nothing sent | FR-09 | TC-09 | B-06 | PASS (after D-02) |
| AC-07 Valid form opens the email app with subject and message, nothing stored | FR-09, NFR-04 | TC-09, TC-15 | B-06, S-12 + M-08 | PASS (automated); M-08 on phone pending |
| AC-08 375 px: collapsed menu, no horizontal scroll, text ≥ 16 px | FR-08, NFR-01 | TC-06, TC-07 | B-04, B-05 + M-07 | PASS (after D-05); M-07 pending |
| AC-09 Keyboard only: skip link, menu, switcher, buttons with visible focus; alt text | NFR-03 | TC-10, TC-11 | B-07, S-06, B-10 | PASS (after D-04) |
| AC-10 Privacy statement linked from every page | FR-10, NFR-04 | TC-15 | S-12 | PASS |
| AC-11 Hobbies page: dombra, guitar, boxing, Akbota 2nd place | FR-07 | TC-05 | S-11 | PASS |
| AC-12 Wrong URL shows custom 404 with links in 3 languages | FR-12 | TC-14 | B-09 + M-05 | PASS (local); M-05 live pending |

NFR coverage: NFR-01 → TC-06; NFR-02 → TC-01; NFR-03 → TC-10, TC-11; NFR-04 → TC-15; NFR-05 → TC-08, TC-15, M-04; NFR-06 → TC-12; NFR-07 → TC-04 (build key check); NFR-08 → TC-02, TC-04; NFR-09 → TC-18.

## 8. Security test summary

| Check | Result |
|-------|--------|
| HTTPS only (`.htaccess` redirect using `X-Forwarded-Proto`) | Rule present (S-10); live redirect M-04 pending |
| Security headers: `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, `Content-Security-Policy` (scripts, styles, images only from the site itself) | Present (S-10); CSP does not break the site: 0 console errors (B-11) |
| No third-party scripts, cookies or trackers set by the site | Verified by code review and S-12 |
| Contact form stores nothing; input only goes into the visitor's own `mailto:` link, URL-encoded | B-06 |
| No secrets or `.env` in the repository | S-08: 0 matches |
| Private data not published | S-07: 0 matches for date of birth, student ID, phone, grades |
| No private repository linked from the site | D-06 resolved by removing the link |
