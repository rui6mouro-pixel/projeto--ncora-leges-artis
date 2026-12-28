from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import csv
import json
import importlib.util
import io
import re
from html import unescape

root = Path(__file__).resolve().parents[1]
registry = json.loads((root / "registry/audit-items.json").read_text(encoding="utf-8"))
with (root / "registry/sources.csv").open(encoding="utf-8", newline="") as file:
    sources = list(csv.DictReader(file))
source_ids = {row["id"] for row in sources}
assert len(source_ids) == len(sources) == 9
assert all(row["url"].startswith("https://") and row["consulted_date"] for row in sources)
items = registry["items"]
ids = {item["id"] for item in items}
assert len(ids) == len(items) == 10
for item in items:
    assert item["pt"] and item["en"] and item["evpt"] and item["even"]
    assert item["ref"] and item["limit_pt"] and item["limit_en"]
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
        self.print_modes = set()
        self.hidden_js = 0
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
        if "requires-js" in a.get("class", "").split():
            assert "hidden" in a, "JS-only control must start hidden"
            self.hidden_js += 1
        if "data-print" in a:
            assert tag == "button" and "hidden" in a
            self.print_modes.add(a["data-print"])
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
    assert p.print_modes == {"plan", "review", "audit"} and p.hidden_js == 6
    assert "connect-src 'none'" in path.read_text(encoding="utf-8")
    assert 'name="referrer" content="no-referrer"' in path.read_text(encoding="utf-8")
    html = path.read_text(encoding="utf-8")
    for item in items:
        code = "pt" if lang == "pt-PT" else "en"
        assert f'<label for="{item["id"]}">{item[code]}</label>' in html, item["id"]
        assert item["ev" + code] in unescape(html), item["id"]
        assert item["ref"] in unescape(html) and item["limit_" + code] in unescape(html), item["id"]
    assert set(p.audit) == ids and p.labels >= ids
    assert source_ids <= p.ids and "#main" in p.links
    assert {"review", "pilot"} <= p.ids and {"#review", "#pilot"} <= set(p.links)
    code = "pt" if lang == "pt-PT" else "en"
    for resource in [f"toolkit/{code}/revisao-pos-crise.md", f"toolkit/{code}/piloto.md", f"toolkit/{code}/direitos-portugal.md", f"toolkit/{code}/revisao-independente.md", f"toolkit/{code}/registo-acoes.md", "registry/audit-actions-template.csv", "registry/indicators.csv", "registry/pilot-counts-template.csv"]:
        assert any(link.endswith(resource) for link in p.links), resource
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
    for name in ["plano-de-crise", "auditoria", "adaptacao-local", "revisao-pos-crise", "piloto", "direitos-portugal", "revisao-independente", "registo-acoes"]:
        assert (root / f"toolkit/{lang}/{name}.md").is_file()
    body = (root / f"toolkit/{lang}/auditoria.md").read_text(encoding="utf-8")
    assert all(f"| {ident} |" in body for ident in ids)
# All local Markdown links must resolve inside this repository.
for path in root.rglob("*.md"):
    for href in re.findall(r"\]\(([^)\s]+)\)", path.read_text(encoding="utf-8")):
        url = urlsplit(href)
        if url.scheme or url.netloc or not url.path:
            continue
        target = (path.parent / unquote(url.path)).resolve()
        assert target.is_file() and root in target.parents, f"broken Markdown link {path}: {href}"
# Structural check for print isolation; rendering still needs browser verification.
css = (root / "assets/site.css").read_text(encoding="utf-8")
for mode in ("plan", "review", "audit"):
    assert f".print-{mode} main .wrap>section:not(#{mode})" in css
assert "[hidden]{display:none!important}" in css
assert css.index(".print-note{display:none}") < css.index("@media print{") < css.index(".print-note{display:block")
with (root / "registry/indicators.csv").open(encoding="utf-8", newline="") as file:
    indicators = list(csv.DictReader(file))
indicator_ids = {row["id"] for row in indicators}
assert len(indicator_ids) == len(indicators) == 5
for row in indicators:
    assert row["audit_item"] in ids
    assert row["unit"] in {"people", "episodes", "gaps"}
    assert all(row[field] for field in ("label_pt", "label_en", "numerator_pt", "numerator_en", "denominator_pt", "denominator_en"))
for code in ("pt", "en"):
    body = (root / f"toolkit/{code}/auditoria.md").read_text(encoding="utf-8")
    for row in indicators:
        assert f'| {row["id"]} | {row["label_" + code]} | {row["numerator_" + code]} | {row["denominator_" + code]} |' in body
with (root / "registry/audit-actions-template.csv").open(encoding="utf-8", newline="") as file:
    actions = list(csv.DictReader(file))
assert len(actions) == len(ids) and {row["item_id"] for row in actions} == ids
assert all(row["status"] == "unknown" and all(not value for key, value in row.items() if key not in {"item_id", "status"}) for row in actions)
with (root / "registry/pilot-counts-template.csv").open(encoding="utf-8", newline="") as file:
    counts = list(csv.DictReader(file))
assert len(counts) == len(indicators)
assert {row["indicator_id"] for row in counts} == indicator_ids
assert all(not row[field] for row in counts for field in ("eligible", "positive", "negative", "unknown"))
spec = importlib.util.spec_from_file_location("pilot_report", root / "scripts/pilot-report.py")
pilot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pilot)
definitions = pilot.load_indicators()
header = ",".join(pilot.FIELDS) + "\n"
empty = header + "".join(ident + ",,,,\n" for ident in definitions)
assert all(value is None for value in pilot.validate(io.StringIO(empty), definitions).values())
synthetic = header + "".join(ident + (",10,6,2,2\n" if n == 0 else ",0,0,0,0\n") for n, ident in enumerate(definitions))
results = pilot.validate(io.StringIO(synthetic), definitions)
out = io.StringIO()
pilot.report(results, definitions, "en", out)
assert "60.0% | 80.0% | 60.0%–80.0%" in out.getvalue() and "N/A" in out.getvalue()
out = io.StringIO()
pilot.report(results, definitions, "pt", out)
assert "Proporção documentada" in out.getvalue() and "Cobertura" in out.getvalue()
all_unknown = header + "".join(ident + ",10,0,0,10\n" for ident in definitions)
unknown_results = pilot.validate(io.StringIO(all_unknown), definitions)
out = io.StringIO()
pilot.report(unknown_results, definitions, "en", out)
assert "0.0% | 0.0% | 0.0%–100.0%" in out.getvalue()
for invalid in [synthetic.replace(",10,6,2,2", ",10,9,2,2"), synthetic.replace(",10,6,2,2", ",10,,2,2"), synthetic.replace(",10,6,2,2", ",-10,6,2,2"), synthetic.replace("I01,", "I02,")]:
    try:
        pilot.validate(io.StringIO(invalid), definitions)
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid aggregate input accepted")
js = (root / "assets/audit.js").read_text(encoding="utf-8")
assert all(word not in js for word in ["fetch(", "XMLHttpRequest", "localStorage", "sessionStorage", "sendBeacon"])
print("PASS: 2 languages, 9 traceable sources, 10 matched audit items, HTML and Markdown links, audit labels and exact references, print isolation, action template and worksheet links, 5 bilingual pilot indicators, aligned aggregate definitions, report coverage and bounds, no data transmission APIs")
