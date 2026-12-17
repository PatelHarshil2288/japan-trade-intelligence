"""Run the Japan Trade Intelligence pipeline in dependency order.

The optional loopback server is health-checked after the dashboards build.
Its model endpoint is never called by this runner.
"""

from __future__ import annotations

import os
import argparse
import socket
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
LOG_ROOT = ROOT / "logs" / "project_runs"
REPORT = ROOT / "reports" / "71_project_execution_report.md"
PIPELINE_ORDER = [*range(67), 68, 67, 72]
REFERENCE_RIGHTS_ENV = "TRADE_REFERENCE_DATA_AUTHORIZED"
REFERENCE_PROCESSING_RANGE = range(20, 67)


def find_script(number: int) -> Path:
    matches = sorted(SCRIPTS.glob(f"{number:02d}_*.py"))
    if len(matches) != 1:
        raise FileNotFoundError(
            f"Expected one script numbered {number:02d}; found {len(matches)}."
        )
    return matches[0]


def run_script(script: Path, log_path: Path, command: list[str]) -> tuple[int, float]:
    started = time.perf_counter()
    process = subprocess.Popen(
        command,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
    )
    assert process.stdout is not None
    with log_path.open("w", encoding="utf-8", newline="") as log:
        for line in process.stdout:
            sys.stdout.write(line)
            sys.stdout.flush()
            log.write(line)
    return_code = process.wait()
    return return_code, time.perf_counter() - started


def free_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


def check_local_server(log_path: Path) -> tuple[bool, float, str]:
    started = time.perf_counter()
    port = free_loopback_port()
    env = os.environ.copy()
    env.pop("OPENAI_API_KEY", None)
    env["TRADE_APP_PORT"] = str(port)
    env["PYTHONIOENCODING"] = "utf-8"
    script = find_script(69)
    process = subprocess.Popen(
        [sys.executable, str(script)],
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    output = ""
    result = ""
    passed = False
    try:
        status = None
        for _ in range(40):
            if process.poll() is not None:
                raise RuntimeError(f"Local server exited with {process.returncode}.")
            try:
                with urlopen(f"http://127.0.0.1:{port}/api/status", timeout=2) as response:
                    status = response.read().decode("utf-8")
                break
            except OSError:
                time.sleep(0.25)
        if status is None:
            raise TimeoutError("Local server status route did not respond.")

        with urlopen(f"http://127.0.0.1:{port}/", timeout=5) as response:
            dashboard = response.read()
            content_type = response.headers.get("Content-Type", "")
        if b"Japan Trade Intelligence" not in dashboard or "text/html" not in content_type:
            raise RuntimeError("Local server did not return the dashboard HTML.")

        import json

        status_data = json.loads(status)
        if status_data.get("ready") is not False:
            raise RuntimeError("Server smoke test must run with no API key configured.")
        result = (
            f"PASS — dashboard HTTP 200 ({len(dashboard):,} bytes); "
            f"status route returned model {status_data.get('model')} with no API key."
        )
        passed = True
    except Exception as error:
        result = f"FAIL — {type(error).__name__}: {error}"
    finally:
        process.terminate()
        try:
            output, _ = process.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            output, _ = process.communicate()
        with log_path.open("w", encoding="utf-8", newline="") as log:
            log.write(output)
            log.write(result + "\n")

    return passed, time.perf_counter() - started, result


def write_report(
    run_id: str,
    rows: list[dict[str, object]],
    overall: str,
    scope: str,
) -> None:
    lines = [
        "# Project Execution Report",
        "",
        f"Run ID: `{run_id}`",
        f"Scope: {scope}",
        f"Overall result: **{overall}**",
        "",
        "Scripts and preflight checks are listed in dependency order. Script 68 is included before script 67 when the overview build is selected. Script 72 packages the completed dashboards only in the full pipeline. Script 69 is started briefly for a loopback health check when script 67 runs, with `OPENAI_API_KEY` removed; no model request is sent.",
        "",
        "The full project inspection, validation results, repairs and interpretation limits are in the [completion audit](71_project_completion_audit.md).",
        "",
        "| Step | Result | Seconds | Log |",
        "|---|---:|---:|---|",
    ]
    for row in rows:
        lines.append(
            f"| `{row['name']}` | **{row['status']}** | {row['seconds']:.1f} | `../logs/project_runs/{run_id}/{row['log']}` |"
        )
    generated_dashboards = []
    if any(str(row["name"]).startswith("67_") for row in rows):
        generated_dashboards.append(
            "- `japan_trade_overview_1988_2020.html` — historical overview"
        )
    if any(str(row["name"]).startswith("64_") for row in rows):
        generated_dashboards.append(
            "- `semiconductor_trade_dashboard_2017_2020.html` — semiconductor drilldown"
        )
    if generated_dashboards:
        lines.extend(["", "Generated dashboards:", "", *generated_dashboards, ""])
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-at", type=int, default=0, help="First numbered script to run (default: 0).")
    parser.add_argument("--through", type=int, default=72, help="Last numbered build script to run (default: 72).")
    parser.add_argument(
        "--customs-overview-only",
        action="store_true",
        help="Rebuild the Japan Customs overview without reference-data stages or release packaging.",
    )
    args = parser.parse_args()
    if args.start_at < 0 or args.through > 72 or args.start_at > args.through:
        parser.error("Use a range from 0 through 72, with start-at <= through.")

    if args.customs_overview_only:
        if args.start_at != 0 or args.through != 72:
            parser.error("--customs-overview-only cannot be combined with --start-at or --through.")
        selected_order = [*range(20), 68, 67]
    else:
        selected_order = [
            number for number in PIPELINE_ORDER
            if args.start_at <= number <= args.through
        ]
    if 67 in selected_order and 68 not in selected_order:
        selected_order.insert(selected_order.index(67), 68)

    scope = f"scripts {args.start_at:02d}–{args.through:02d}"
    if args.start_at == 0 and args.through == 72:
        scope = "full pipeline (analysis scripts 00–68, release package 72)"
    if args.customs_overview_only:
        scope = "Japan Customs overview refresh (scripts 00–19, 68, 67; no reference stages or package)"

    if (
        any(number in REFERENCE_PROCESSING_RANGE for number in selected_order)
        and os.environ.get(REFERENCE_RIGHTS_ENV) != "1"
    ):
        run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_dir = LOG_ROOT / run_id
        log_dir.mkdir(parents=True, exist_ok=True)
        log_name = "reference_data_rights_preflight.log"
        message = (
            "BLOCKED: scripts 20-66 process or depend on WCO/UN Comtrade "
            "reference material. Confirm that written permission covers local "
            "processing and intended outputs before setting "
            f"{REFERENCE_RIGHTS_ENV}=1."
        )
        (log_dir / log_name).write_text(message + "\n", encoding="utf-8")
        rows = [
            {
                "name": "reference data rights preflight",
                "status": "BLOCKED",
                "seconds": 0.0,
                "log": log_name,
            }
        ]
        write_report(run_id, rows, "BLOCKED", scope)
        print(message, file=sys.stderr)
        print(f"See {REPORT} and {log_dir}.", file=sys.stderr)
        return 2

    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_dir = LOG_ROOT / run_id
    log_dir.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, object]] = []

    for number in selected_order:
        script = find_script(number)
        log_name = f"{script.stem}.log"
        command = [sys.executable, str(script)]
        if args.customs_overview_only and number == 67:
            command.append("--without-reference-descriptions")
        print(f"\n=== RUN {script.name} ===", flush=True)
        return_code, elapsed = run_script(script, log_dir / log_name, command)
        status = "PASS" if return_code == 0 else f"FAIL ({return_code})"
        rows.append(
            {"name": script.name, "status": status, "seconds": elapsed, "log": log_name}
        )
        print(f"=== {status}: {script.name} ({elapsed:.1f}s) ===", flush=True)
        if return_code != 0:
            write_report(run_id, rows, "FAIL", scope)
            print(f"Stopped at {script.name}; see {REPORT} and {log_dir}.", file=sys.stderr)
            return return_code

    server_passed = True
    if 67 in selected_order:
        server_log = "69_trade_insight_server_health.log"
        print("\n=== LOOPBACK SERVER HEALTH CHECK ===", flush=True)
        server_passed, elapsed, result = check_local_server(log_dir / server_log)
        rows.append(
            {
                "name": "69_trade_insight_server.py (health check)",
                "status": "PASS" if server_passed else "FAIL",
                "seconds": elapsed,
                "log": server_log,
            }
        )
        print(result, flush=True)

    overall = "PASS" if server_passed else "FAIL"
    write_report(run_id, rows, overall, scope)
    print(f"\nOverall: {overall}")
    print(f"Execution report: {REPORT}")
    print(f"Per-script logs: {log_dir}")
    return 0 if server_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
