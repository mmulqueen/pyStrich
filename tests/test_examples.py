"""Smoke-run the example scripts included in the recipe docs.

Pages under ``docs/recipes/`` include or excerpt the scripts in ``examples/``,
so these tests run each script against the local checkout and check its output.

Each script declares its own PEP 723 dependencies and runs via
``uv run --with-editable . --script`` in an ephemeral environment, keeping
Flask, Django, ReportLab, python-docx and WeasyPrint out of pyStrich's own
dependencies. Because uv resolves those environments over the network on first
run, these tests are slow and marked ``examples`` (deselected unless
``--run-examples`` is passed). Run them with::

    uv run pytest --run-examples -m examples
"""

from __future__ import annotations

import ctypes.util
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
EXAMPLES = REPO / "examples"

# Scripts that write files: example directory -> the artefacts it must produce,
# relative to the working directory it is run in.
ARTEFACTS: dict[str, tuple[str, ...]] = {
    "aztec": ("aztec.svg",),
    "bulk": (
        "labels/A1266470501.svg",
        "labels/A1268206342.svg",
        "labels/A0001513255.svg",
    ),
    "code128": ("code128.svg",),
    "code39": ("code39.svg",),
    "datamatrix": ("datamatrix.svg",),
    "docx_barcode": ("docx_barcode.docx",),
    "ean13": ("ean13.svg",),
    "gs1_128": ("gs1_128.svg",),
    "gs1_datamatrix": ("gs1_datamatrix.svg",),
    "gs1_logistic_label": ("gs1_logistic_label.pdf",),
    "itf14": ("itf14.svg",),
    "pdf417": ("pdf417.svg",),
    "pillow_label": ("pillow_label.png",),
    "qr_digital_link": ("qr_digital_link.svg",),
    "qr_geo": ("qr_geo.svg",),
    "qr_vcard": ("qr_vcard.svg",),
    "qrcode": ("qrcode.svg",),
    "reportlab_pdf": ("reportlab_pdf.pdf",),
}

# Scripts that start a development server: example directory -> (port, path,
# a fragment the 200 response body must contain). The ports are the framework
# defaults, which the examples deliberately do not override.
SERVERS: dict[str, tuple[int, str, bytes]] = {
    "flask_serve_barcode": (5000, "/product/1/barcode.png", b"\x89PNG\r\n"),
    "django_serve_barcode": (8000, "/product/1/barcode.png", b"\x89PNG\r\n"),
    "flask_barcode_dataurl": (5000, "/", b"data:image/svg+xml"),
    "django_barcode_dataurl": (8000, "/", b"data:image/svg+xml"),
}

# Scripts that only print.
STDOUT_ONLY: dict[str, str] = {
    "terminal_art": "█",  # full block -- the terminal art itself
}

# Scripts that cannot run unattended.
UNRUNNABLE: dict[str, str] = {
    "qr_turtle": "opens a turtle window, so it needs a display",
}

# Examples whose dependencies need shared libraries that pip cannot install.
# Absent them the example is skipped rather than failed, so a contributor
# without the system packages still gets a green suite; CI installs them.
SYSTEM_LIBRARIES: dict[str, tuple[str, ...]] = {
    # WeasyPrint renders text through Pango.
    "gs1_logistic_label": ("pango-1.0", "pangoft2-1.0"),
}


def _uv() -> str:
    uv = shutil.which("uv")
    if uv is None:  # pragma: no cover - uv is how the suite is invoked
        pytest.skip("uv is not on PATH")
    return uv


def _require_system_libraries(name: str) -> None:
    missing = [
        library
        for library in SYSTEM_LIBRARIES.get(name, ())
        if ctypes.util.find_library(library) is None
    ]
    if missing:
        pytest.skip(f"{name} needs shared libraries that are not installed: {', '.join(missing)}")


def _script(name: str) -> Path:
    """The single ``.py`` entry point of an example directory."""
    scripts = sorted((EXAMPLES / name).glob("*.py"))
    assert len(scripts) == 1, f"{name} should hold exactly one script, found {scripts}"
    return scripts[0]


def _uv_cmd(name: str) -> list[str]:
    return [_uv(), "run", "--with-editable", str(REPO), "--script", str(_script(name))]


def _port_open(port: int) -> bool:
    with socket.socket() as probe:
        probe.settimeout(0.5)
        return probe.connect_ex(("127.0.0.1", port)) == 0


def _run(name: str, cwd: Path, timeout: int = 600) -> subprocess.CompletedProcess[str]:
    _require_system_libraries(name)
    result = subprocess.run(
        _uv_cmd(name),
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if result.returncode != 0:
        pytest.fail(
            f"{name} exited {result.returncode}\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
    return result


@contextmanager
def _serving(name: str, port: int, cwd: Path, timeout: float = 600.0) -> Iterator[None]:
    """Run an example's dev server, yield once the port answers, then stop it.

    Django's runserver forks an autoreloader child, so the whole process group
    is signalled rather than just the process we spawned.
    """
    _require_system_libraries(name)
    if _port_open(port):
        pytest.fail(
            f"port {port} is already in use; stop the existing listener before running {name}"
        )
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as log:
        process = subprocess.Popen(
            _uv_cmd(name),
            cwd=cwd,
            stdout=log,
            stderr=subprocess.STDOUT,
            text=True,
            start_new_session=True,
        )
        try:
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    log.seek(0)
                    pytest.fail(f"{name} exited early ({process.returncode})\n{log.read()}")
                if _port_open(port):
                    break
                time.sleep(0.25)
            else:
                log.seek(0)
                pytest.fail(f"{name} did not listen on port {port} within {timeout}s\n{log.read()}")
            try:
                yield
            except Exception:
                _stop_process_group(process)
                log.seek(0)
                output = log.read()
                if output:
                    sys.stderr.write(f"\n--- {name} server output ---\n{output}\n")
                raise
        finally:
            _stop_process_group(process)


def _stop_process_group(process: subprocess.Popen[str], timeout: float = 30.0) -> None:
    """Terminate a session-leading process and wait for its whole process group."""
    # start_new_session=True makes process.pid the process group leader.
    pgid = process.pid
    for sig in (signal.SIGTERM, signal.SIGKILL):
        with suppress(ProcessLookupError, PermissionError):
            os.killpg(pgid, sig)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if process.poll() is not None:
                try:
                    os.killpg(pgid, 0)
                except (ProcessLookupError, PermissionError):
                    return
            time.sleep(0.05)


def test_every_example_is_accounted_for() -> None:
    """A new example directory must be added to one of the groups above.

    Without this, an example could be added, literalincluded into a page and
    never run by anything.
    """
    on_disk = {p.name for p in EXAMPLES.iterdir() if p.is_dir() and not p.name.startswith(".")}
    covered = set(ARTEFACTS) | set(SERVERS) | set(STDOUT_ONLY) | set(UNRUNNABLE)
    assert on_disk == covered, (
        f"examples not covered by tests: {sorted(on_disk - covered)}; "
        f"listed but missing from disk: {sorted(covered - on_disk)}"
    )


@pytest.mark.examples
@pytest.mark.parametrize("name", sorted(ARTEFACTS))
def test_example_writes_its_artefacts(name: str, tmp_path: Path) -> None:
    """The script runs, and every file it is supposed to write turns up."""
    _run(name, cwd=tmp_path)
    for relative in ARTEFACTS[name]:
        produced = tmp_path / relative
        assert produced.is_file(), f"{name} did not write {relative}"
        assert produced.stat().st_size > 0, f"{name} wrote an empty {relative}"


@pytest.mark.examples
@pytest.mark.parametrize("name", sorted(STDOUT_ONLY))
def test_example_prints_output(name: str, tmp_path: Path) -> None:
    result = _run(name, cwd=tmp_path)
    assert STDOUT_ONLY[name] in result.stdout, f"{name} printed no recognisable symbol"


@pytest.mark.examples
@pytest.mark.parametrize("name", sorted(SERVERS))
def test_example_server_responds(name: str, tmp_path: Path) -> None:
    """The documented URL serves what the page says it serves."""
    port, path, fragment = SERVERS[name]
    with _serving(name, port, cwd=tmp_path):
        with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=30) as response:
            assert response.status == 200
            body = response.read()
        assert fragment in body, f"{name} response did not contain {fragment!r}"
        if name.endswith("_serve_barcode"):
            with pytest.raises(urllib.error.HTTPError) as caught:
                urllib.request.urlopen(
                    f"http://127.0.0.1:{port}/product/99/barcode.png", timeout=30
                )
            assert caught.value.code == 404


@pytest.mark.examples
@pytest.mark.parametrize("name", sorted(UNRUNNABLE))
def test_example_is_deliberately_not_run(name: str) -> None:
    """Verify the script exists and record why it is skipped."""
    assert _script(name).is_file()
    pytest.skip(f"{name}: {UNRUNNABLE[name]}")
