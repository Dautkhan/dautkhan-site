# T3. Software Design and UML

## 1. Sitemap

```mermaid
flowchart TD
    ROOT["/ (index.html)<br/>language entry + auto-redirect"]
    ROOT --> KK["/kk/"]
    ROOT --> RU["/ru/"]
    ROOT --> EN["/en/"]
    subgraph "Same 5 pages in every language"
      H[index.html<br/>Home: photo, intro, plans]
      E[education.html<br/>KBTU, school, subjects]
      P[projects.html<br/>skills, Finance Tracker API]
      L[life.html<br/>hobbies, achievements, extracurricular]
      C[contact.html<br/>links, form, privacy]
    end
    KK --> H
    RU --> H
    EN --> H
    H --- E --- P --- L --- C
    NF["/404.html<br/>links to 3 home pages"]
```

URLs are identical across languages except for the folder: `/kk/projects.html`, `/ru/projects.html`, `/en/projects.html`. This is what makes "switch language and stay on the same page" simple.

## 2. Low-fidelity wireframes

Desktop (≥ 900 px), Home page:

```
+--------------------------------------------------------------------+
| [Skip to content]                                                  |
| DS  Dautkhan Seitzhapar    Home Education Projects Hobbies Contact |
|                                                 [ҚАЗ] [РУС] [ENG]  |
+--------------------------------------------------------------------+
|                                                                    |
|   +-----------+   Hi! I'm Dautkhan Seitzhapar                      |
|   |           |   3rd-year KBTU student · Aspiring backend dev     |
|   |   PHOTO   |   Intro paragraph .................................|
|   |           |   ..................................................|
|   +-----------+   [ See projects ]  [ Get in touch ]               |
|                                                                    |
|   Future plans                                                     |
|   Paragraph .......................................................|
+--------------------------------------------------------------------+
| © 2026 ...                                   Privacy               |
+--------------------------------------------------------------------+
```

Desktop, content page (Education / Projects / Hobbies):

```
+--------------------------------------------------------------------+
| DS  Dautkhan Seitzhapar    [nav ............]   [ҚАЗ][РУС][ENG]    |
+--------------------------------------------------------------------+
|  H1 Page title                                                     |
|  +--------------------------+  +--------------------------+        |
|  | Card: KBTU               |  | Card: Dostyq School      |        |
|  +--------------------------+  +--------------------------+        |
|  H2 Completed subjects                                             |
|  +------------+ +------------+ +------------+                      |
|  | Subject 1  | | Subject 2  | | Subject 3  |   (3-column grid)    |
|  +------------+ +------------+ +------------+                      |
+--------------------------------------------------------------------+
```

Mobile (≤ 600 px), Home page:

```
+----------------------------+
| DS            [☰ Menu]    |
| [ҚАЗ] [РУС] [ENG]          |
+----------------------------+
|       +----------+         |
|       |  PHOTO   |         |
|       +----------+         |
|  Hi! I'm Dautkhan ...      |
|  3rd-year KBTU student     |
|  Intro paragraph ......... |
|  [   See projects    ]     |
|  [   Get in touch    ]     |
|  Future plans              |
|  Paragraph ............... |
+----------------------------+
| © 2026 ...  Privacy        |
+----------------------------+

Menu opened:
+----------------------------+
| DS            [✕ Menu]    |
|  Home                      |
|  Education                 |
|  Projects & skills         |
|  Hobbies & achievements    |
|  Contact                   |
+----------------------------+
```

Mobile, Contact page:

```
+----------------------------+
| H1 Contact                 |
| Intro text                 |
| ✉ Email   ⌂ GitHub          |
| Your name  [____________]  |
|   ! error message          |
| Message    [____________]  |
|            [____________]  |
| [   Write an email    ]    |
| Privacy statement ........ |
+----------------------------+
```

## 3. Architecture

The site is a static website generated from data. There is no server-side code and no database.

| Layer | Files | Responsibility |
|-------|-------|----------------|
| Content | `content/kk.json`, `ru.json`, `en.json` | All texts, including menu labels, titles, meta descriptions and validation messages |
| Presentation | `templates/*.html`, `assets/style.css` | Page structure and look; no texts hard-coded |
| Behaviour | `assets/early.js`, `assets/main.js`, `assets/entry.js` | `early.js` marks that JS works (so the menu can collapse without flicker); `main.js`: mobile menu, saving the chosen language, contact-form validation and mailto link; `entry.js`: root language redirect |
| Build | `build.py` | Combines content and templates into `dist/`; checks that all three JSON files have the same keys |
| Hosting | `dist/` uploaded to `htdocs/` on InfinityFree, `.htaccess` | Serves files over HTTPS, redirects HTTP to HTTPS, shows the custom 404 page |

Diagram sources (editable):

- `docs/diagrams/sequence_language_switch.mmd`: sequence diagram (Mermaid)
- `docs/diagrams/components.puml`: component diagram (PlantUML)

## 4. Page and component structure

Each page = `base.html` (shared parts) + one page template.

- Shared parts: skip link, header with the "DS" monogram and name, navigation, language switcher, footer with the privacy link.
- Page templates: `home`, `education`, `projects`, `life`, `contact`.
- Reused UI blocks: card (subjects, project, hobbies), tag (skills, stack), button.

## 5. Navigation

- The same 5-item menu on every page; the current item gets `aria-current="page"`.
- Any page is 1 click away from any other page (NFR-02 asks for ≤ 2).
- On screens ≤ 768 px the menu collapses into a "Menu" button (`aria-expanded`). Without JavaScript the menu stays open, so navigation still works.

## 6. Language-switching mechanism

1. Every page is generated three times, one copy per language folder, with the correct `<html lang="kk|ru|en">`, title and meta description.
2. The switcher on every page has three normal links to the same file in the other folders, e.g. on `/ru/projects.html`: `../kk/projects.html`, `../en/projects.html`. It works without JavaScript.
3. When a language link is clicked, `main.js` saves the choice in `localStorage` under the key `lang`.
4. The root `/index.html` reads `localStorage.lang`, then `navigator.languages`, otherwise uses `kk`, and redirects. It also shows three plain links in case JavaScript is off.
5. Each page has `<link rel="alternate" hreflang="...">` tags pointing to its translations.

See the sequence diagram for the full flow.

## 7. Storage approach

| Data | Where it is stored | Why |
|------|--------------------|-----|
| Website texts | JSON files in the repository | Separate from presentation; easy to review and translate |
| Photo | `assets/img/` (WebP + JPEG fallback, ~20–37 KB) | Small and fast |
| Language choice | Visitor's browser `localStorage` | Not personal data; no cookies needed |
| Contact-form input | Nowhere | The form only builds a `mailto:` link in the browser |
| Source backup | GitHub repository + release tag | Protects against hosting problems (R-01) |

## 8. Design decisions and trade-offs

DD-01. Pre-generated static pages per language instead of translating in the browser with JavaScript.

- Chosen because: each URL has the correct `lang`, title and meta description; pages work with JavaScript turned off; no flash of untranslated text; fast on free hosting.
- Trade-off: needs a build step (`python build.py`) and produces 15 HTML files to upload instead of 5.

DD-02. Contact form that opens the visitor's email app (mailto) instead of a PHP mail script or a third-party form service.

- Chosen because: InfinityFree restricts outgoing PHP mail; no third-party service receives visitor data; nothing is stored, so there is nothing to leak.
- Trade-off: the visitor needs an email app, and I cannot confirm delivery. GitHub is offered as an alternative channel.

DD-03. Hand-written CSS with custom properties instead of a CSS framework (Bootstrap, Tailwind).

- Chosen because: the page stays small (NFR-06), there are no external downloads, and I understand every rule.
- Trade-off: more manual work for the grid and the mobile menu; fewer ready-made components.

## 9. Reuse and licenses

| Reused item | Where | License |
|-------------|-------|---------|
| Shared `base.html` layout, card/tag/button blocks | All pages | Own code, MIT (see LICENSE) |
| Python standard library (`json`, `pathlib`, `string`, `shutil`, `html`) | `build.py` | Python Software Foundation License |
| System font stack | `style.css` | Fonts installed on the visitor's device; nothing distributed |
| Photo | Home | Own photo; all rights reserved, not covered by the MIT license |

No third-party CSS, JavaScript, icons or fonts are used.
