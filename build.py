"""Builds the TossUp legal pages from the app's own legal text.

The app ships assets/legal/privacy-policy.md and terms.md, and this site
must carry the same words. Run after either file changes:

    python build.py ../Swiper/assets/legal
"""

import html
import re
import sys
from pathlib import Path

PAGES = {
    "privacy-policy.md": "privacy-policy",
    "terms.md": "terms",
}

LINK = re.compile(r"(https?://[^\s<]+[^\s<.,;:)])|([\w.+-]+@[\w-]+\.[\w.-]*\w)")


def inline(text: str) -> str:
    out, last = [], 0
    for m in LINK.finditer(text):
        out.append(html.escape(text[last : m.start()]))
        url, email = m.group(1), m.group(2)
        href = url if url else f"mailto:{email}"
        out.append(f'<a href="{html.escape(href)}">{html.escape(m.group(0))}</a>')
        last = m.end()
    out.append(html.escape(text[last:]))
    return "".join(out)


def body(markdown: str) -> tuple[str, str]:
    title, blocks, items = "", [], []

    def close_list():
        if items:
            blocks.append("<ul>\n" + "\n".join(items) + "\n</ul>")
            items.clear()

    for line in markdown.splitlines():
        line = line.strip()
        if line.startswith("- "):
            items.append(f"  <li>{inline(line[2:])}</li>")
            continue
        close_list()
        if not line:
            continue
        if line.startswith("# "):
            title = line[2:]
            blocks.append(f"<h1>{inline(title)}</h1>")
        elif line.startswith("### "):
            blocks.append(f"<h3>{inline(line[4:])}</h3>")
        elif line.startswith("## "):
            blocks.append(f"<h2>{inline(line[3:])}</h2>")
        elif line.startswith("Last updated:"):
            blocks.append(f'<p class="updated">{inline(line)}</p>')
        else:
            blocks.append(f"<p>{inline(line)}</p>")
    close_list()
    return title, "\n".join(blocks)


def page(title: str, content: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · TossUp</title>
<link rel="stylesheet" href="/style.css">
</head>
<body>
<main>
<p class="brand"><a href="/">TossUp</a></p>
{content}
</main>
</body>
</html>
"""


def main() -> None:
    source = Path(sys.argv[1])
    site = Path(__file__).parent
    for name, slug in PAGES.items():
        title, content = body((source / name).read_text(encoding="utf-8"))
        out = site / slug / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(page(title, content), encoding="utf-8", newline="\n")
        print(f"wrote {out.relative_to(site)}")


if __name__ == "__main__":
    main()
