import io
import os
import subprocess
import sys
import types
from shutil import which
from typing import Any, NoReturn

import pytest

from pystrich.exceptions import PyStrichPillowNotInstalled


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--run-examples",
        action="store_true",
        default=False,
        help="run the slow/network example-script tests marked with @pytest.mark.examples",
    )


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    if config.getoption("--run-examples"):
        return
    kept: list[pytest.Item] = []
    deselected: list[pytest.Item] = []
    for item in items:
        if item.get_closest_marker("examples"):
            deselected.append(item)
        else:
            kept.append(item)
    if deselected:
        config.hook.pytest_deselected(items=deselected)
        items[:] = kept


@pytest.fixture(autouse=True)
def simulate_missing_pillow(
    request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Hide Pillow from production code for every test except those marked ``png``.

    Pillow is an optional dependency, so pyStrich's encoding and vector-output
    paths must work without it. Production code reaches Pillow only through
    :mod:`pystrich._pillow`; replacing that module with a stub that raises
    :class:`~pystrich.exceptions.PyStrichPillowNotInstalled` makes every
    unmarked test run as a user without the ``png`` extra would. Test helpers
    that import Pillow directly (such as :func:`decode_barcode`) are
    unaffected. ``@pytest.mark.png`` restores the real module.
    """
    if request.node.get_closest_marker("png"):
        return

    stub = types.ModuleType("pystrich._pillow")

    def missing(name: str) -> NoReturn:
        # Dunder probes (__file__, __spec__, ...) come from tools that
        # introspect sys.modules; only real attribute use should raise.
        if name.startswith("__"):
            raise AttributeError(name)
        raise PyStrichPillowNotInstalled()

    # PEP 562 module __getattr__: any attribute access on the stub raises.
    stub.__dict__["__getattr__"] = missing
    monkeypatch.setitem(sys.modules, "pystrich._pillow", stub)


@pytest.fixture
def decode_barcode():
    """Decode a saved barcode image via zxing-cpp.

    Covers every symbology this project generates -- Code 39, Code 128,
    EAN-13, Data Matrix, QR Code and PDF417 -- through one Python binding.
    Returns the decoded text; pass ``full=True`` for the raw zxing-cpp
    result (e.g. ``ec_level``).
    """
    zxingcpp = pytest.importorskip("zxingcpp")
    PIL_Image = pytest.importorskip("PIL.Image")

    def _read(image_path: "str | os.PathLike[str]", *, full: bool = False) -> "str | Any":
        with PIL_Image.open(os.fspath(image_path)) as image:
            results = zxingcpp.read_barcodes(image)
        if not results:
            raise AssertionError(f"zxing-cpp could not decode {image_path}")
        return results[0] if full else str(results[0].text)

    return _read


@pytest.fixture
def assert_same_image():
    """Assert two image files decode to the same pixels.

    Compares mode, size and pixel data rather than file bytes, because the
    compressed PNG stream depends on which zlib Pillow was built with (e.g.
    zlib-ng produces different, equally valid output). Checking the mode
    still catches changes to the PNG bit depth or colour type.
    """
    PIL_Image = pytest.importorskip("PIL.Image")

    def _compare(generated: "str | os.PathLike[str]", reference: "str | os.PathLike[str]") -> None:
        with (
            PIL_Image.open(os.fspath(generated)) as got,
            PIL_Image.open(os.fspath(reference)) as want,
        ):
            assert (got.mode, got.size) == (want.mode, want.size)
            assert got.getpalette() == want.getpalette()
            assert got.tobytes() == want.tobytes()

    return _compare


@pytest.fixture
def dmtxread():
    path = which("dmtxread")
    if not path:
        pytest.skip("dmtxread not installed")

    def _read(
        image_path: "str | os.PathLike[str]",
        *,
        gs1: str | None = None,
        encoding: str = "utf-8",
    ) -> str:
        # -C 0 disables error correction; --corrections-max=0 is rejected by dmtxread.
        args = [path, "-C", "0"]
        if gs1 is not None:
            # -G enables GS1 mode and substitutes FNC1 codewords with the given character.
            # dmtxread expects the character as a decimal codepoint, not a literal.
            args += ["-G", str(ord(gs1))]
        args.append(os.fspath(image_path))
        return subprocess.check_output(args).decode(encoding)

    return _read


@pytest.fixture
def svg_to_png():
    path = which("rsvg-convert")
    if not path:
        pytest.skip("librsvg `rsvg-convert` not installed")

    def _convert(
        svg_path: "str | os.PathLike[str]",
        png_path: "str | os.PathLike[str]",
    ) -> None:
        subprocess.check_call(
            [
                path,
                "--background-color=white",
                "--dpi-x=150",
                "--dpi-y=150",
                "--output",
                os.fspath(png_path),
                os.fspath(svg_path),
            ]
        )

    return _convert


@pytest.fixture
def eps_to_png():
    path = which("gs")
    if not path:
        pytest.skip("Ghostscript `gs` not installed")

    def _convert(
        eps_path: "str | os.PathLike[str]",
        png_path: "str | os.PathLike[str]",
    ) -> None:
        subprocess.check_call(
            [
                path,
                "-q",
                "-dSAFER",
                "-dBATCH",
                "-dNOPAUSE",
                "-dEPSCrop",
                "-sDEVICE=png16m",
                "-r150",
                f"-sOutputFile={os.fspath(png_path)}",
                os.fspath(eps_path),
            ]
        )

    return _convert


@pytest.fixture
def audit_dxf():
    try:
        import ezdxf
    except ImportError:
        pytest.skip("ezdxf not installed")

    def _audit(dxf: str) -> None:
        doc = ezdxf.read(io.StringIO(dxf))
        auditor = doc.audit()
        assert not auditor.errors, [str(e) for e in auditor.errors]

    return _audit


@pytest.fixture
def dxf_to_svg():
    try:
        import ezdxf
        from ezdxf.addons.drawing import Frontend, RenderContext, config, layout
        from ezdxf.addons.drawing.svg import SVGBackend
    except ImportError:
        pytest.skip("ezdxf not installed")

    def _convert(
        dxf_path: "str | os.PathLike[str]",
        svg_path: "str | os.PathLike[str]",
        *,
        inverse: bool,
        margin_mm: float = 0,
    ) -> None:
        doc = ezdxf.readfile(os.fspath(dxf_path))
        if inverse:
            cfg = config.Configuration(
                color_policy=config.ColorPolicy.WHITE,
                background_policy=config.BackgroundPolicy.BLACK,
            )
        else:
            cfg = config.Configuration(
                color_policy=config.ColorPolicy.BLACK,
                background_policy=config.BackgroundPolicy.WHITE,
            )
        backend = SVGBackend()
        Frontend(RenderContext(doc), backend, config=cfg).draw_layout(doc.modelspace())
        page = layout.Page(0, 0, margins=layout.Margins.all(margin_mm))
        with open(svg_path, "w", encoding="utf-8") as fp:
            fp.write(backend.get_string(page))

    return _convert
