"""Run every native Blender check: tests/blender_*.py inside Blender, tests/native_*_mcp.py over MCP."""

import argparse
import os
import shutil
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from cavi_mcp_core.proc import run_sync

TESTS = Path(__file__).resolve().parent
GOLDEN = TESTS / "blender_golden.py"
# These scripts take the server's Python; every other blender_*.py takes an empty folder.
PYTHON_ARGUMENT = {"blender_headless.py", "blender_runtime.py"}


def scripts(names):
    found = sorted(TESTS.glob("blender_*.py")) + sorted(TESTS.glob("native_*_mcp.py"))
    if not names:
        return found
    missing = set(names) - {script.name for script in found}
    if missing:
        raise SystemExit(f"No native check named {', '.join(sorted(missing))}")
    return [script for script in found if script.name in names]


def command(script, blender, folder):
    if script.name.startswith("native_"):
        return [sys.executable, str(script), "--blender", blender]
    argument = sys.executable if script.name in PYTHON_ARGUMENT else folder
    return [blender, "--background", "--factory-startup", "--python-exit-code", "1",
            "--python", str(script), "--", argument]


def check(script, blender, timeout):
    with tempfile.TemporaryDirectory() as folder:
        started = time.monotonic()
        try:
            result = run_sync(command(script, blender, folder), timeout, cwd=TESTS.parent,
                              env=os.environ)
            failed, output = result.returncode != 0, result.stdout + result.stderr
        except TimeoutError as exc:
            failed, output = True, str(exc)
        return script.name, failed, time.monotonic() - started, output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*", help="Script file names; all when omitted")
    parser.add_argument("--blender", default=shutil.which("blender"),
                        required=not shutil.which("blender"))
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--timeout", type=float, default=600)
    args = parser.parse_args()
    selected = scripts(args.names)
    results = []
    if GOLDEN in selected:
        # Measure the lightmap time budget without other Blender instances competing for CPU.
        selected.remove(GOLDEN)
        results.append(check(GOLDEN, args.blender, args.timeout))
    with ThreadPoolExecutor(max(1, args.jobs)) as pool:
        results.extend(pool.map(lambda script: check(script, args.blender, args.timeout), selected))
    failures = [result for result in results if result[1]]
    for name, failed, seconds, output in results:
        print(f"{'FAIL' if failed else 'ok  '} {seconds:6.1f}s {name}", flush=True)
    for name, _, _, output in failures:
        print(f"\n=== {name} ===\n{output[-4000:]}", flush=True)
    print(f"\n{len(results) - len(failures)} passed, {len(failures)} failed", flush=True)
    raise SystemExit(1 if failures else 0)


if __name__ == "__main__":
    main()
