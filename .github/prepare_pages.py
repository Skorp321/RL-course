"""Stage only the static course, then validate local URLs under the project prefix."""
from html.parser import HTMLParser
from pathlib import Path
from shutil import copy2, copytree
from urllib.parse import unquote, urlsplit

source = Path("HTML-pages-v2")
site = Path("_site")
site.mkdir()
copy2(source / "index.html", site)
for folder in ("assets", "modules", "labs", "practice", "reference"):
    copytree(source / folder, site / folder, ignore=lambda _, names: [
        n for n in names if n.startswith(".") or n.endswith((".tgz", ".pyc")) or n == "__pycache__"
    ])


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == "id":
                self.ids.add(value)
            if key in ("href", "src") and value:
                self.links.append(value)


pages = {}
for path in site.rglob("*.html"):
    parser = Links()
    parser.feed(path.read_text(encoding="utf-8-sig"))
    pages[path.resolve()] = parser

errors = []
for path, page in pages.items():
    for link in page.links:
        url = urlsplit(link)
        if url.scheme or url.netloc:
            continue
        target = (path.parent / unquote(url.path)).resolve() if url.path else path
        if not target.is_relative_to(site.resolve()) or not target.is_file():
            errors.append(f"{path.name}: {link}")
        elif url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
            errors.append(f"{path.name}: {link} (missing fragment)")
if errors:
    raise SystemExit("\n".join(errors))
print(f"Verified {len(pages)} pages and {sum(len(p.links) for p in pages.values())} links")
