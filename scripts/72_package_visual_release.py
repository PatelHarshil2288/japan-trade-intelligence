"""Package the finished dashboards and their supporting notes for sharing."""

from __future__ import annotations

import shutil
import re
import json
import os
import socket
import subprocess
import sys
import time
import zipfile
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
DIST = ROOT / "dist"
BUNDLE = DIST / "japan_trade_intelligence"
PAGES_SITE = DIST / "japan_trade_intelligence_pages"
ARCHIVE = DIST / "japan_trade_intelligence_release.zip"
OMIT_REPORTS = {"71_project_execution_report.md"}  # Per-run log links are local to the full repository.
MARKDOWN_LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:[^)]*)\)")
SERVER_FILES = (
    ROOT / "scripts" / "69_trade_insight_server.py",
    ROOT / "scripts" / "70_run_full_project.py",
)


class HtmlLinks(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.hrefs: list[str] = []

    def handle_starttag(self, _tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.hrefs.extend(value for key, value in attrs if key == "href" and value)


def write_release_readme() -> None:
    readme = """# Japan Trade Intelligence — visual release

Interactive historical dashboards and the notes needed to interpret them.

## Open the dashboards

Open `reports/index.html` in a current desktop or mobile browser. The charts and map work from the standalone files. The archive covers January 1988 through December 2020; values are nominal, not inflation-adjusted.

## Optional AI copilot

The overview works without an API key. To run its local copilot server, use Python 3.10 or newer from this folder:

```powershell
python scripts/69_trade_insight_server.py
```

Then open `http://127.0.0.1:8765/`. The copilot stays disabled without `OPENAI_API_KEY`. Set a key in your own shell before starting the server to enable model answers; requests may incur API charges. The server binds to loopback and the key stays on the server.

## Contents and limits

- `reports/index.html` — landing page
- `reports/japan_trade_overview_1988_2020.html` — 33-year overview
- `reports/semiconductor_trade_dashboard_2017_2020.html` — semiconductor case study
- `reports/` — supporting findings, quality checks, model card, data contract, and audit
- `scripts/69_trade_insight_server.py` — optional local copilot server
- `scripts/70_run_full_project.py` — full-repository runner reference

This compact package contains the finished visual outputs and supporting reports. It does not include the raw trade archive, databases, virtual environment, or per-script execution logs. Reproducing the analysis requires the full repository and its source data. HS relationship-label discrepancies and classification-vintage limits are documented in `reports/71_project_completion_audit.md`.
"""
    (BUNDLE / "README.md").write_text(readme, encoding="utf-8")


def copy_release_files() -> None:
    BUNDLE.mkdir(parents=True, exist_ok=True)
    (BUNDLE / "reports").mkdir(parents=True, exist_ok=True)
    (BUNDLE / "scripts").mkdir(parents=True, exist_ok=True)

    for report in sorted(REPORTS.iterdir()):
        if report.is_file() and report.name not in OMIT_REPORTS:
            shutil.copy2(report, BUNDLE / "reports" / report.name)

    for script in SERVER_FILES:
        if not script.is_file():
            raise FileNotFoundError(script)
        shutil.copy2(script, BUNDLE / "scripts" / script.name)

    write_release_readme()


def validate_local_links() -> int:
    return validate_documents(BUNDLE)


def validate_documents(root: Path) -> int:
    checked = 0
    for html_file in sorted(root.rglob("*.html")):
        parser = HtmlLinks()
        parser.feed(html_file.read_text(encoding="utf-8"))
        for href in parser.hrefs:
            checked += validate_local_target(root, html_file, href)
    for markdown_file in sorted(root.rglob("*.md")):
        markdown = markdown_file.read_text(encoding="utf-8")
        for match in MARKDOWN_LINK.finditer(markdown):
            checked += validate_local_target(root, markdown_file, match.group(1))
    return checked


def validate_local_target(root: Path, source: Path, href: str) -> int:
    parsed = urlsplit(href)
    if parsed.scheme or not parsed.path:
        return 0
    target = (source.parent / parsed.path).resolve()
    if not target.is_relative_to(root.resolve()):
        raise ValueError(f"Link escapes the release folder: {source.name} → {href}")
    if not target.exists():
        raise FileNotFoundError(f"Broken release link: {source.name} → {href}")
    return 1


def build_pages_site() -> int:
    shutil.copytree(BUNDLE, PAGES_SITE, dirs_exist_ok=True)
    landing = (PAGES_SITE / "reports" / "index.html").read_text(encoding="utf-8")
    landing = re.sub(r'href="\./([^"#]+)', r'href="reports/\1', landing)
    landing = landing.replace('href="../README.md"', 'href="README.md"')
    (PAGES_SITE / "index.html").write_text(landing, encoding="utf-8")
    (PAGES_SITE / ".nojekyll").write_text("", encoding="utf-8")
    return validate_documents(PAGES_SITE)


def write_archive() -> int:
    ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
    files = sorted(path for path in BUNDLE.rglob("*") if path.is_file())
    with zipfile.ZipFile(
        ARCHIVE,
        mode="w",
        compression=zipfile.ZIP_DEFLATED,
        compresslevel=9,
    ) as archive:
        for path in files:
            archive.write(path, arcname=path.relative_to(BUNDLE).as_posix())
    return len(files)


def validate_archive() -> None:
    with zipfile.ZipFile(ARCHIVE) as archive:
        corrupt_member = archive.testzip()
        if corrupt_member:
            raise zipfile.BadZipFile(f"Release archive is corrupt at {corrupt_member}")


def smoke_test_release_server() -> str:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = int(probe.getsockname()[1])

    env = os.environ.copy()
    env.pop("OPENAI_API_KEY", None)
    env["TRADE_APP_PORT"] = str(port)
    server_script = BUNDLE / "scripts" / "69_trade_insight_server.py"
    process = subprocess.Popen(
        [sys.executable, str(server_script)],
        cwd=BUNDLE,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    try:
        status = None
        for _ in range(40):
            if process.poll() is not None:
                raise RuntimeError(f"Bundled server exited with code {process.returncode}.")
            try:
                with urlopen(f"http://127.0.0.1:{port}/api/status", timeout=2) as response:
                    status = json.loads(response.read().decode("utf-8"))
                break
            except OSError:
                time.sleep(0.25)
        if status is None:
            raise TimeoutError("Bundled server status endpoint did not respond.")
        if status.get("ready") is not False:
            raise RuntimeError("Release smoke test expected no-key status to be disabled.")
        with urlopen(f"http://127.0.0.1:{port}/", timeout=5) as response:
            page = response.read()
            content_type = response.headers.get("Content-Type", "")
        if b"Japan Trade Intelligence" not in page or "text/html" not in content_type:
            raise RuntimeError("Bundled server did not serve the overview HTML.")
        return f"PASS: bundled server HTTP 200 ({len(page):,} bytes), no model key or request."
    finally:
        process.terminate()
        try:
            process.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate()


def smoke_test_pages_site() -> str:
    class QuietHandler(SimpleHTTPRequestHandler):
        def log_message(self, _format: str, *args: object) -> None:
            return

    server = ThreadingHTTPServer(
        ("127.0.0.1", 0),
        lambda *args, **kwargs: QuietHandler(
            *args,
            directory=str(PAGES_SITE),
            **kwargs,
        ),
    )
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_port}"
    try:
        with urlopen(f"{base_url}/", timeout=3) as response:
            landing = response.read()
            landing_type = response.headers.get("Content-Type", "")
        with urlopen(
            f"{base_url}/reports/japan_trade_overview_1988_2020.html",
            timeout=3,
        ) as response:
            dashboard = response.read()
            dashboard_type = response.headers.get("Content-Type", "")
        if b"Japan, through trade." not in landing or "text/html" not in landing_type:
            raise RuntimeError("Pages site did not serve its root landing page.")
        if b"Japan Trade Intelligence" not in dashboard or "text/html" not in dashboard_type:
            raise RuntimeError("Pages site did not serve the historical dashboard.")
        return "PASS: Pages root and historical dashboard served over loopback."
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def main() -> None:
    copy_release_files()
    link_count = validate_local_links()
    pages_link_count = build_pages_site()
    file_count = write_archive()
    validate_archive()
    server_result = smoke_test_release_server()
    pages_result = smoke_test_pages_site()
    print(f"Release folder: {BUNDLE}")
    print(f"Archive: {ARCHIVE} ({ARCHIVE.stat().st_size:,} bytes)")
    print(f"Files included: {file_count}")
    print(f"Local document links checked: {link_count}")
    print(f"Pages site: {PAGES_SITE} ({pages_link_count} local links checked)")
    print("Archive integrity: PASS")
    print(server_result)
    print(pages_result)
    print("Release package built successfully.")


if __name__ == "__main__":
    main()
