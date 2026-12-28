"""Real headless Chrome smoke tests using only the standard library and ChromeDriver.

Run in a disposable local environment; only repository file:// pages are loaded.
Set CHROMEDRIVER or CHROME_BIN if the binaries are not on PATH.
"""
import argparse
import base64
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import time
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]

def driver_path():
    explicit = os.environ.get("CHROMEDRIVER")
    if explicit:
        return explicit
    found = shutil.which("chromedriver")
    if found:
        return found
    directory = os.environ.get("CHROMEWEBDRIVER")
    return str(Path(directory) / "chromedriver") if directory and (Path(directory) / "chromedriver").is_file() else None

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require", action="store_true", help="Fail if ChromeDriver is unavailable")
    args = parser.parse_args()
    driver = driver_path()
    if not driver:
        print("ChromeDriver unavailable; real-browser validation not executed.")
        return 2 if args.require else 0
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    endpoint = f"http://127.0.0.1:{port}"
    # The driver listens only locally, with no external browser navigation.
    def call(method, path, payload=None):
        data = json.dumps(payload).encode() if payload is not None else None
        req = Request(endpoint + path, data=data, method=method, headers={"Content-Type": "application/json"})
        with urlopen(req, timeout=30) as response:
            result = json.load(response)
        return result["value"]
    with tempfile.TemporaryDirectory() as tmp:
        log_path = Path(tmp) / "driver.log"
        with log_path.open("w+", encoding="utf-8") as log:
            process = subprocess.Popen([driver, f"--port={port}", "--allowed-ips=127.0.0.1"], stdout=log, stderr=log)
            session = None
            try:
                for _ in range(50):
                    try:
                        call("GET", "/status")
                        break
                    except OSError:
                        if process.poll() is not None:
                            raise RuntimeError("ChromeDriver exited")
                        time.sleep(.1)
                else:
                    raise RuntimeError("ChromeDriver did not start")
                chrome = {"args": ["--headless=new", "--disable-dev-shm-usage", "--disable-background-networking",
                                   "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost",
                                   "--no-first-run", "--no-default-browser-check",
                                   "--window-size=1280,950"]}
                binary = os.environ.get("CHROME_BIN")
                if binary:
                    chrome["binary"] = binary
                if hasattr(os, "geteuid") and os.geteuid() == 0:
                    chrome["args"].append("--no-sandbox")
                result = call("POST", "/session", {"capabilities": {"alwaysMatch": {"browserName": "chrome", "goog:chromeOptions": chrome}}})
                session = "/session/" + result["sessionId"]
                def run(script):
                    return call("POST", session + "/execute/sync", {"script": script, "args": []})
                def cdp(method, params):
                    return call("POST", session + "/goog/cdp/execute", {"cmd": method, "params": params})
                pages = [("index.html", "pt-PT"), ("en/index.html", "en-GB")]
                for relative, language in pages:
                    call("POST", session + "/url", {"url": (ROOT / relative).as_uri()})
                    assert run("return document.documentElement.lang;") == language
                    assert run("return performance.getEntriesByType('resource').every(r=>r.name.startsWith('file:'));")
                    # Keyboard navigation to the first skip link.
                    call("POST", session + "/actions", {"actions": [{"type":"key","id":"keyboard","actions":[{"type":"keyDown","value":"\ue004"},{"type":"keyUp","value":"\ue004"}]}]})
                    assert run("return document.activeElement.classList.contains('skip');"), (relative, "skip link keyboard focus")
                    call("POST", session + "/actions", {"actions": [{"type":"key","id":"keyboard","actions":[{"type":"keyDown","value":"\ue007"},{"type":"keyUp","value":"\ue007"}]}]})
                    assert run("return document.activeElement.id==='main';"), (relative, "skip link target")
                    assert run("return document.querySelectorAll('select[data-audit]').length;") == 10
                    assert run("return Array.from(document.querySelectorAll('.requires-js')).every(x=>!x.hidden);")
                    for width in (320, 375, 768, 1280):
                        cdp("Emulation.setDeviceMetricsOverride", {"width": width, "height": 900, "deviceScaleFactor": 1, "mobile": width < 600})
                        sizes = run("return [innerWidth, document.documentElement.scrollWidth];")
                        assert sizes[1] <= sizes[0] + 1, (relative, width, sizes)
                    cdp("Emulation.clearDeviceMetricsOverride", {})
                    assert run("""
                        const s=document.querySelector('select[data-audit]');
                        s.value='yes'; s.dispatchEvent(new Event('change'));
                        return document.querySelector('[data-count=yes]').textContent==='1' &&
                               document.querySelector('[data-count=unknown]').textContent==='9';
                    """)
                    csv_text = call("POST", session + "/execute/async", {"script": """
                        const done=arguments[arguments.length-1], orig=URL.createObjectURL, click=HTMLAnchorElement.prototype.click;
                        let captured;
                        URL.createObjectURL=function(b){captured=b;return orig.call(URL,b);};
                        HTMLAnchorElement.prototype.click=function(){if(!this.download)click.call(this);};
                        document.getElementById('export-audit').click();
                        URL.createObjectURL=orig;HTMLAnchorElement.prototype.click=click;
                        if(!captured){done(null);return;} captured.text().then(done);
                    """, "args": []})
                    assert csv_text and csv_text.startswith("item_id,status\r\nA01,yes"), (relative, "CSV export")
                    assert run("document.getElementById('reset-audit').click();return document.querySelector('[data-count=unknown]').textContent==='10';")
                    # Intercept native print; inspect computed print CSS, then restore.
                    assert run("window.print=()=>{};return true;")
                    for mode in ("plan", "review", "audit"):
                        run("document.querySelector('[data-print=" + mode + "]').click();")
                        cdp("Emulation.setEmulatedMedia", {"media": "print"})
                        visible = run("return Array.from(document.querySelectorAll('main section')).filter(x=>getComputedStyle(x).display!=='none').map(x=>x.id);")
                        assert visible == [mode], (relative, mode, visible)
                        assert run("return getComputedStyle(document.querySelector('#" + mode + " .print-note')).display!=='none';"), (relative, mode, "missing print notice")
                        pdf = base64.b64decode(cdp("Page.printToPDF", {"printBackground": False})["data"], validate=True)
                        assert pdf.startswith(b"%PDF-") and len(pdf) > 1024, (relative, mode, "PDF")
                        extractor = shutil.which("pdftotext")
                        if extractor:
                            path = Path(tmp) / (language + "-" + mode + ".pdf")
                            path.write_bytes(pdf)
                            printed = subprocess.check_output([extractor, str(path), "-"], text=True)
                            assert "v0.2.2" in printed, (relative, mode, "PDF version notice")
                            if mode != "audit":
                                assert "112" in printed, (relative, mode, "PDF emergency notice")
                        cdp("Emulation.setEmulatedMedia", {"media": "screen"})
                        run("window.dispatchEvent(new Event('afterprint'));")
                    print(f"PASS browser: {language}, 4 widths, keyboard skip, local CSV, audit interaction, 3 print sections and PDFs")
                print("PDF text checks:", "executed" if shutil.which("pdftotext") else "extractor unavailable; PDF header/size checked")
                # New session with page JavaScript disabled, to verify progressive enhancement.
                call("DELETE", session)
                session = None
                chrome["prefs"] = {"profile.managed_default_content_settings.javascript": 2}
                result = call("POST", "/session", {"capabilities": {"alwaysMatch": {"browserName": "chrome", "goog:chromeOptions": chrome}}})
                session = "/session/" + result["sessionId"]
                for relative, language in pages:
                    call("POST", session + "/url", {"url": (ROOT / relative).as_uri()})
                    assert run("return Array.from(document.querySelectorAll('.requires-js')).every(x=>x.hidden);"), (relative, "JS-disabled controls")
                    assert run("return Array.from(document.querySelectorAll('#plan a[download],#review a[download]')).length===2;"), (relative, "static worksheets")
                    assert run("return document.querySelector('noscript').textContent.length>0;")
                    print(f"PASS browser: {language}, JavaScript disabled, static worksheets accessible")
            except Exception:
                log.flush()
                print(log_path.read_text(encoding="utf-8", errors="replace")[-3000:])
                raise
            finally:
                if session:
                    try:
                        call("DELETE", session)
                    except OSError:
                        pass
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
