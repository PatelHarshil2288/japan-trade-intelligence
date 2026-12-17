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


class AccessibilityAudit(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.lang = ""
        self.ids: list[str] = []
        self.programmatic_focus_targets: set[str] = set()
        self.label_targets: set[str] = set()
        self.skip_targets: list[str] = []
        self.controls_without_names: list[str] = []
        self.button_stack: list[tuple[dict[str, str | None], list[str]]] = []
        self.button_errors: list[str] = []
        self.main_count = 0
        self.h1_count = 0
        self.label_depth = 0

    def handle_starttag(self, tag: str, raw_attrs: list[tuple[str, str | None]]) -> None:
        attrs = dict(raw_attrs)
        if tag == "html":
            self.lang = attrs.get("lang") or ""
        if attrs.get("id"):
            self.ids.append(attrs["id"])
            if attrs.get("tabindex") == "-1":
                self.programmatic_focus_targets.add(attrs["id"])
        if tag == "main":
            self.main_count += 1
        if tag == "h1":
            self.h1_count += 1
        if tag == "label":
            self.label_depth += 1
            if attrs.get("for"):
                self.label_targets.add(attrs["for"])
        if tag == "a" and "skip-link" in (attrs.get("class") or "").split():
            self.skip_targets.append(attrs.get("href") or "")
        if tag in {"input", "select", "textarea"}:
            has_name = any(attrs.get(key) for key in ("aria-label", "aria-labelledby", "title"))
            has_label = bool(attrs.get("id") in self.label_targets or self.label_depth)
            if not has_name and not has_label:
                self.controls_without_names.append(tag)
        if tag == "button":
            self.button_stack.append((attrs, []))

    def handle_data(self, data: str) -> None:
        for _attrs, pieces in self.button_stack:
            pieces.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "label" and self.label_depth:
            self.label_depth -= 1
        if tag == "button" and self.button_stack:
            attrs, pieces = self.button_stack.pop()
            has_name = any(
                attrs.get(key)
                for key in ("aria-label", "aria-labelledby", "title", "data-title")
            ) or "".join(pieces).strip()
            if not has_name:
                self.button_errors.append("button")


def _hex_rgb(value: str) -> tuple[float, float, float]:
    value = value.removeprefix("#")
    return tuple(int(value[index:index + 2], 16) / 255 for index in (0, 2, 4))


def _relative_luminance(value: str) -> float:
    channels = [
        channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
        for channel in _hex_rgb(value)
    ]
    return sum(channel * weight for channel, weight in zip(channels, (0.2126, 0.7152, 0.0722)))


def _contrast_ratio(foreground: str, background: str) -> float:
    first = _relative_luminance(foreground)
    second = _relative_luminance(background)
    return (max(first, second) + 0.05) / (min(first, second) + 0.05)


def _css_color(css: str, token: str) -> str:
    match = re.search(rf"{re.escape(token)}\s*:\s*(#[0-9a-fA-F]{{6}})\s*;", css)
    if not match:
        raise ValueError(f"Missing six-digit CSS color token {token}.")
    return match.group(1)


def validate_accessible_document(path: Path) -> int:
    parser = AccessibilityAudit()
    parser.feed(path.read_text(encoding="utf-8"))
    errors = []
    if parser.lang != "en":
        errors.append("missing <html lang=\"en\">")
    if parser.main_count != 1:
        errors.append(f"expected one main landmark, found {parser.main_count}")
    if parser.h1_count != 1:
        errors.append(f"expected one h1, found {parser.h1_count}")
    if len(parser.ids) != len(set(parser.ids)):
        errors.append("duplicate id attributes")
    if not parser.skip_targets or any(
        not target.startswith("#")
        or target[1:] not in parser.ids
        or target[1:] not in parser.programmatic_focus_targets
        for target in parser.skip_targets
    ):
        errors.append("skip link is missing or does not point to a focusable target")
    if parser.controls_without_names:
        errors.append(f"unlabeled form controls: {parser.controls_without_names}")
    if parser.button_errors:
        errors.append(f"buttons without accessible names: {parser.button_errors}")
    if errors:
        raise ValueError(f"Accessibility smoke check failed for {path.name}: {'; '.join(errors)}")
    return 1


def validate_text_contrast(path: Path, tokens: tuple[str, ...], backgrounds: tuple[str, ...]) -> int:
    css = path.read_text(encoding="utf-8")
    foregrounds = {token: _css_color(css, token) for token in tokens}
    background_colors = {token: _css_color(css, token) for token in backgrounds}
    failures = [
        f"{foreground} on {background} ({_contrast_ratio(color, bg):.2f}:1)"
        for foreground, color in foregrounds.items()
        for background, bg in background_colors.items()
        if _contrast_ratio(color, bg) < 4.5
    ]
    if failures:
        raise ValueError(f"Text contrast check failed for {path.name}: {', '.join(failures)}")
    return len(foregrounds) * len(background_colors)


def validate_explicit_contrast(pairs: tuple[tuple[str, str], ...]) -> int:
    failures = [
        f"{foreground} on {background} ({_contrast_ratio(foreground, background):.2f}:1)"
        for foreground, background in pairs
        if _contrast_ratio(foreground, background) < 4.5
    ]
    if failures:
        raise ValueError(f"Text contrast check failed: {', '.join(failures)}")
    return len(pairs)


def validate_accessibility() -> tuple[int, int]:
    overview = REPORTS / "japan_trade_overview_1988_2020.html"
    landing = REPORTS / "index.html"
    semiconductor = REPORTS / "semiconductor_trade_dashboard_2017_2020.html"
    documents = sum(
        validate_accessible_document(path)
        for path in (landing, overview, semiconductor)
    )
    contrast_pairs = validate_text_contrast(
        overview,
        ("--ink", "--muted", "--navy", "--vermillion", "--gold"),
        ("--paper", "--surface"),
    )
    contrast_pairs += validate_text_contrast(
        landing,
        ("--ink", "--muted", "--navy", "--blue", "--red", "--gold"),
        ("--paper", "--card"),
    )
    contrast_pairs += validate_explicit_contrast(
        tuple(
            (foreground, background)
            for foreground in ("#17242d", "#4f5c64", "#315f79")
            for background in ("#f2efe8", "#fbfaf6", "#e8e5de")
        )
        + (("#ffffff", "#101d2a"),)
    )
    return documents, contrast_pairs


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

    shutil.copy2(ROOT / "README.md", BUNDLE / "README.md")
    shutil.copy2(ROOT / "requirements.txt", BUNDLE / "requirements.txt")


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
    accessibility_documents, contrast_pairs = validate_accessibility()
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
    print(
        f"Accessibility smoke checks: PASS ({accessibility_documents} documents, "
        f"{contrast_pairs} theme contrast pairs)."
    )
    print("Archive integrity: PASS")
    print(server_result)
    print(pages_result)
    print("Release package built successfully.")


if __name__ == "__main__":
    main()
