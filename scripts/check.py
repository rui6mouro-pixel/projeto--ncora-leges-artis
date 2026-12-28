from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import csv
import json

root = Path(__file__).resolve().parents[1]
registry = json.loads((root / "registry/audit-items.json").read_text(encoding="utf-8"))
with (root / "registry/sources.csv").open(encoding="utf-8", newline="") as file:
    sources = list(csv.DictReader(file))
source_ids = {row["id"] for row in sources}
assert len(source_ids) == len(sources) == 8
assert all(row["url"].startswith("https://") and row["consulted_date"] for row in sources)
items = registry["items"]
ids = {item["id"] for item in items}
assert len(ids) == len(items) == 10
for item in items:
    assert item["pt"] and item["en"] and item["evpt"] and item["even"]
    assert set(item["src"]) <= source_ids | {"PROJECT"}

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.links = []
        self.audit = {}
        self.current = None
        self.labels = set()
        self.lang = ""
        self.h1 = 0
        self.main = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "h1":
            self.h1 += 1
        if tag == "main":
            self.main += 1
        if "id" in a:
            assert a["id"] not in self.ids, f"duplicate id {a['id']}"
            self.ids.add(a["id"])
        if tag == "label":
            self.labels.add(a.get("for"))
        if tag == "select":
            self.current = a.get("data-audit")
            assert self.current is not None
            self.audit[self.current] = []
        if tag == "option" and self.current:
            self.audit[self.current].append(a.get("value"))
        if tag in {"form", "input", "textarea", "iframe"}:
            raise AssertionError(f"Unexpected data collection element: {tag}")
        if tag == "script":
            assert a.get("src") and not urlsplit(a["src"]).scheme
        for key in ("href", "src"):
            if key in a:
                self.links.append(a[key])
    def handle_endtag(self, tag):
        if tag == "select":
            self.current = None

pages = {}
for path, lang in [(root / "index.html", "pt-PT"), (root / "en/index.html", "en-GB")]:
    p = Page()
    p.feed(path.read_text(encoding="utf-8"))
    pages[path] = p
    assert p.lang == lang and p.h1 == 1 and p.main == 1
    assert set(p.audit) == ids and p.labels >= ids
    assert source_ids <= p.ids and "#main" in p.links
    for statuses in p.audit.values():
        assert set(statuses) == set(registry["statuses"]) and statuses[0] == "unknown"
for path, page in pages.items():
    for href in page.links:
        url = urlsplit(href)
        if url.scheme or url.netloc:
            assert url.scheme == "https"
            continue
        target = (path.parent / unquote(url.path)).resolve() if url.path else path
        assert target.is_file() and root in target.parents, f"broken {path}: {href}"
        if url.fragment and target in pages:
            assert url.fragment in pages[target].ids, f"broken {href}"
for lang in ["pt", "en"]:
    for name in ["plano-de-crise", "auditoria", "adaptacao-local"]:
        assert (root / f"toolkit/{lang}/{name}.md").is_file()
    body = (root / f"toolkit/{lang}/auditoria.md").read_text(encoding="utf-8")
    assert all(f"| {ident} |" in body for ident in ids)
js = (root / "assets/audit.js").read_text(encoding="utf-8")
assert all(word not in js for word in ["fetch(", "XMLHttpRequest", "localStorage", "sessionStorage", "sendBeacon"])
print("PASS: 2 languages, 8 traceable sources, 10 matched audit items, local links, templates, no data transmission APIs")
