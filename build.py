"""Builds the Mubeen site: src/*.html (content only) -> docs/*.html (what GitHub Pages serves).

Run: python build.py. The address, e-mail, publisher and date stand once, here.
"""
import html
import pathlib
import re

SITE = "https://mkhakpaki.github.io/mubeen-site"
BASE_PATH = "/mubeen-site/"  # only the 404 page needs it: it is served at any depth
EMAIL = "mkhakpaki.ksas@gmail.com"
PUBLISHER = "Mohammad Khakpaki"
UPDATED = "23 December 2026"

ROOT = pathlib.Path(__file__).parent
NAV = [("support.html", "Help"), ("privacy.html", "Privacy"), ("terms.html", "Terms")]
FOOT = [("./", "Home"), ("support.html", "Help"), ("privacy.html", "Privacy policy"), ("terms.html", "Terms of use"), ("delete-data.html", "Delete your data")]


def toc(body: str) -> str:
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)
    rows = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in heads)
    return f'<details class="toc"><summary>On this page</summary><ol>{rows}</ol></details>'


def page(src: pathlib.Path) -> str:
    head, body = src.read_text(encoding="utf-8").split("---\n", 1)
    meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
    name = src.name
    body = body.replace("{{TOC}}", toc(body)).replace("{{UPDATED}}", UPDATED).replace("{{PUBLISHER}}", PUBLISHER)
    body = body.replace("{{EMAIL}}", f'<a href="mailto:{EMAIL}">{EMAIL}</a>')
    assert "{{" not in body, name
    title, desc = html.escape(meta["title"]), html.escape(meta["desc"])
    url = f"{SITE}/" if name == "index.html" else f"{SITE}/{name}"
    base = f'\n  <base href="{BASE_PATH}">\n  <meta name="robots" content="noindex">' if name == "404.html" else f'\n  <link rel="canonical" href="{url}">'
    nav = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == name else ""}>{t}</a></li>' for h, t in NAV)
    foot = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in FOOT)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">{base}
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="color-scheme" content="light dark">
  <meta name="theme-color" media="(prefers-color-scheme: light)" content="#f2f3f6">
  <meta name="theme-color" media="(prefers-color-scheme: dark)" content="#0f121b">
  <link rel="icon" type="image/svg+xml" href="icon.svg">
  <link rel="apple-touch-icon" href="icon-512.png">
  <meta property="og:site_name" content="Mubeen">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/icon-512.png">
  <meta name="twitter:card" content="summary">
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <a class="skip" href="{'404.html' if name == '404.html' else ''}#main">Skip to content</a>
  <header class="top"><div class="wrap">
    <a class="brand" href="./"><img src="icon.svg" alt="" width="40" height="40"><span>Mubeen</span></a>
    <nav aria-label="Main"><ul>{nav}</ul></nav>
  </div></header>
  <main id="main" class="{meta.get('class', 'reading')}">
{body.rstrip()}
  </main>
  <footer class="foot"><div class="wrap">
    <nav aria-label="Footer"><ul>{foot}</ul></nav>
    <p>Mubeen is made and published by {PUBLISHER}.</p>
  </div></footer>
</body>
</html>
"""


if __name__ == "__main__":
    for source in sorted((ROOT / "src").glob("*.html")):
        (ROOT / "docs" / source.name).write_text(page(source), encoding="utf-8", newline="\n")
        print("built", source.name)
