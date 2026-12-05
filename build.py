"""Build the personal website into dist/.

Usage:  python build.py

Content (content/*.json) + templates (templates/*.html) -> static pages in
dist/kk, dist/ru, dist/en, plus the root language page, 404 page and .htaccess.
Uses only the Python standard library (NFR-07). Fails loudly if a translation
key is missing (NFR-08) or a placeholder is left in the output (AGENTS.md).
"""

from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
TEMPLATES = ROOT / "templates"
ASSETS = ROOT / "assets"
DIST = ROOT / "dist"

LANGS = ["kk", "ru", "en"]                      # order used in the switcher
PAGES = ["home", "education", "projects", "life", "contact"]
FILE_NAMES = {page: ("index" if page == "home" else page) + ".html" for page in PAGES}

PLACEHOLDER = re.compile(r"\{\{\s*([\w.]+)\s*\}\}")
FORBIDDEN_IN_OUTPUT = ["{{", "}}", "lorem ipsum", "todo", "example.com", "your-email"]


class BuildError(Exception):
    """Raised when the site cannot be built correctly."""


# ---------------------------------------------------------------- helpers

def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def key_shape(value, prefix: str = "") -> set[str]:
    """Return every key path in a JSON value, e.g. 'pages.home.title' or 'x[2].name'."""
    paths = set()
    if isinstance(value, dict):
        for key, child in value.items():
            path = f"{prefix}.{key}" if prefix else key
            paths.add(path)
            paths |= key_shape(child, path)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            path = f"{prefix}[{index}]"
            paths.add(path)
            paths |= key_shape(child, path)
    return paths


def check_translations(data: dict[str, dict]) -> None:
    """All language files must have exactly the same structure (NFR-08)."""
    reference_lang = LANGS[0]
    reference = key_shape(data[reference_lang])
    problems = []
    for lang in LANGS[1:]:
        shape = key_shape(data[lang])
        for missing in sorted(reference - shape):
            problems.append(f"{lang}.json is missing '{missing}'")
        for extra in sorted(shape - reference):
            problems.append(f"{lang}.json has extra key '{extra}' (not in {reference_lang}.json)")
    for lang in LANGS:
        for path in sorted(key_shape(data[lang])):
            value = lookup(data[lang], path.replace("[", ".").replace("]", ""))
            if isinstance(value, str) and not value.strip():
                problems.append(f"{lang}.json has an empty value at '{path}'")
    if problems:
        raise BuildError("Translation check failed:\n  " + "\n  ".join(problems))


def lookup(context: dict, dotted: str):
    value = context
    for part in dotted.split("."):
        if isinstance(value, list) and part.isdigit():
            value = value[int(part)]
        elif isinstance(value, dict) and part in value:
            value = value[part]
        else:
            raise KeyError(dotted)
    return value


def render(template: str, context: dict, name: str) -> str:
    """Replace {{ key.path }} with escaped values; keys ending in _html are inserted raw."""
    def replace(match: re.Match) -> str:
        key = match.group(1)
        try:
            value = lookup(context, key)
        except KeyError:
            raise BuildError(f"{name}: unknown placeholder '{{{{ {key} }}}}'") from None
        if not isinstance(value, str):
            raise BuildError(f"{name}: placeholder '{key}' is not text")
        return value if key.endswith("_html") else html.escape(value, quote=True)

    return PLACEHOLDER.sub(replace, template)


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def read_template(name: str) -> str:
    return (TEMPLATES / name).read_text(encoding="utf-8")


# ---------------------------------------------------------- HTML fragments

def nav_html(lang_data: dict, current: str) -> str:
    items = []
    for page in PAGES:
        current_attr = ' aria-current="page"' if page == current else ""
        items.append(
            f'          <li><a href="{FILE_NAMES[page]}"{current_attr}>{esc(lang_data["nav"][page])}</a></li>'
        )
    return "\n".join(items)


def lang_html(data: dict[str, dict], current_lang: str, page: str) -> str:
    links = []
    for lang in LANGS:
        meta = data[lang]["meta"]
        current_attr = ' aria-current="true"' if lang == current_lang else ""
        links.append(
            f'        <a href="../{lang}/{FILE_NAMES[page]}" hreflang="{lang}" lang="{lang}" '
            f'data-lang="{lang}" title="{esc(meta["native"])}"{current_attr}>{esc(meta["short"])}</a>'
        )
    return "\n".join(links)


def alternates_html(base_url: str, page: str, lang: str | None = None) -> str:
    """Canonical + hreflang links. Search engines require absolute URLs (Lighthouse 'hreflang' audit)."""
    lines = []
    if lang:
        lines.append(f'  <link rel="canonical" href="{base_url}/{lang}/{FILE_NAMES[page]}">')
    lines += [
        f'  <link rel="alternate" hreflang="{l}" href="{base_url}/{l}/{FILE_NAMES[page]}">'
        for l in LANGS
    ]
    lines.append(f'  <link rel="alternate" hreflang="x-default" href="{base_url}/">')
    return "\n".join(lines)


def page_fragments(page: str, lang_data: dict, shared: dict) -> dict[str, str]:
    """Lists that templates cannot loop over themselves."""
    p = lang_data["pages"][page]
    if page == "education":
        cards = [
            f'        <li class="card"><h3 class="card__title">{esc(s["name"])}</h3><p>{esc(s["text"])}</p></li>'
            for s in p["subjects"]
        ]
        return {"subjects_html": "\n".join(cards)}
    if page == "projects":
        return {
            "skills_html": "\n".join(f"        <li>{esc(s)}</li>" for s in shared["skills"]),
            "stack_html": "\n".join(f"          <li>{esc(s)}</li>" for s in shared["project"]["stack"]),
        }
    if page == "life":
        hobbies = [
            f'        <li class="card"><h3 class="card__title">{esc(h["name"])}</h3><p>{esc(h["text"])}</p></li>'
            for h in p["hobbies"]
        ]
        return {
            "hobbies_html": "\n".join(hobbies),
            "achievements_html": "\n".join(f"        <li>{esc(a)}</li>" for a in p["achievements"]),
        }
    return {}


# ------------------------------------------------------------------ build

def build_language_pages(data: dict[str, dict], shared: dict) -> int:
    base = read_template("base.html")
    count = 0
    for lang in LANGS:
        out_dir = DIST / lang
        out_dir.mkdir(parents=True)
        for page in PAGES:
            lang_data = data[lang]
            context = {
                **lang_data,
                "page": lang_data["pages"][page],
                "shared": shared,
                **page_fragments(page, lang_data, shared),
            }
            content = render(read_template(f"{page}.html"), context, f"{lang}/{page}.html")
            context.update(
                content_html=content,
                nav_html=nav_html(lang_data, page),
                lang_html=lang_html(data, lang, page),
                alternates_html=alternates_html(shared["base_url"], page, lang),
            )
            html_text = render(base, context, f"{lang}/base.html")
            (out_dir / FILE_NAMES[page]).write_text(html_text, encoding="utf-8")
            count += 1
    return count


def build_entry_page(data: dict[str, dict], shared: dict) -> None:
    choices = []
    for lang in LANGS:
        d = data[lang]
        choices.append(
            f'      <li><a class="btn" href="{lang}/index.html" hreflang="{lang}" lang="{lang}" data-lang="{lang}">'
            f'{esc(d["meta"]["native"])}<small>{esc(d["choose"])}</small></a></li>'
        )
    context = {
        "names": " · ".join(dict.fromkeys(data[l]["site"]["name"] for l in LANGS)),
        "descriptions": " / ".join(data[l]["pages"]["home"]["description"] for l in ("kk", "en")),
        "alternates_html": alternates_html(shared["base_url"], "home"),
        "choices_html": "\n".join(choices),
    }
    (DIST / "index.html").write_text(render(read_template("entry.html"), context, "index.html"), encoding="utf-8")


def build_404(data: dict[str, dict]) -> None:
    blocks = []
    for lang in LANGS:
        nf = data[lang]["notfound"]
        blocks.append(
            f'    <section class="entry__block" lang="{lang}">\n'
            f'      <h1>{esc(nf["title"])}</h1>\n'
            f'      <p>{esc(nf["text"])} <a href="/{lang}/index.html">{esc(data[lang]["nav"]["home"])}</a></p>\n'
            f"    </section>"
        )
    context = {
        "titles": " · ".join(data[l]["notfound"]["title"] for l in LANGS),
        "blocks_html": "\n".join(blocks),
    }
    (DIST / "404.html").write_text(render(read_template("404.html"), context, "404.html"), encoding="utf-8")


JUNK_FILES = (".DS_Store", "Thumbs.db", "desktop.ini", "*.psd", "*.tmp")   # review R-06
ASSET_REF = re.compile(r'((?:href|src|srcset)="[^"]*assets/[^"?#]+\.(?:css|js|svg|webp|jpg))"')


def copy_static() -> None:
    shutil.copytree(ASSETS, DIST / "assets", ignore=shutil.ignore_patterns(*JUNK_FILES))
    shutil.copyfile(TEMPLATES / "htaccess.txt", DIST / ".htaccess")


def add_asset_versions() -> int:
    """Append ?v=<content hash> to every asset URL (review R-01).

    Browsers cache CSS/JS for 7 days (.htaccess). A new hash after each change
    makes them download the new file immediately instead of using a stale copy.
    """
    def version(match: re.Match) -> str:
        attr_and_url = match.group(1)
        name = attr_and_url.split("assets/", 1)[1]
        digest = hashlib.sha256((DIST / "assets" / name).read_bytes()).hexdigest()[:8]
        return f'{attr_and_url}?v={digest}"'

    count = 0
    for page in DIST.rglob("*.html"):
        text = page.read_text(encoding="utf-8")
        new_text, n = ASSET_REF.subn(version, text)
        page.write_text(new_text, encoding="utf-8")
        count += n
    return count


def check_output() -> None:
    problems = []
    for file in DIST.rglob("*.html"):
        text = file.read_text(encoding="utf-8").lower()
        for word in FORBIDDEN_IN_OUTPUT:
            if word in text:
                problems.append(f"{file.relative_to(DIST)} contains '{word}'")
    if problems:
        raise BuildError("Output check failed:\n  " + "\n  ".join(problems))


def main() -> int:
    try:
        shared = load_json(CONTENT / "shared.json")
        data = {lang: load_json(CONTENT / f"{lang}.json") for lang in LANGS}
        check_translations(data)

        if DIST.exists():
            shutil.rmtree(DIST)
        DIST.mkdir()

        pages = build_language_pages(data, shared)
        build_entry_page(data, shared)
        build_404(data)
        copy_static()
        versioned = add_asset_versions()
        check_output()
    except (BuildError, json.JSONDecodeError, OSError) as error:
        print(f"BUILD FAILED: {error}", file=sys.stderr)
        return 1

    print(f"OK: {pages} language pages + index.html + 404.html + .htaccess -> {DIST.relative_to(ROOT)}/"
          f" ({versioned} asset links versioned)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
