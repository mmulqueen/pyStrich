"""Sphinx configuration for pyStrich documentation."""

import inspect
import shutil
import sys
from pathlib import Path

import tomllib
from docutils import nodes
from sphinx.transforms import SphinxTransform

# Docs-only helpers (anatomy diagrams) live alongside conf.py.
sys.path.insert(0, str(Path(__file__).parent))

_pyproject = tomllib.loads((Path(__file__).parent.parent / "pyproject.toml").read_text())

project = "pyStrich"
author = "Michael Mulqueen"
copyright = "pyStrich contributors"
release = _pyproject["project"]["version"]
version = release

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.doctest",
    "sphinx.ext.extlinks",
    "sphinx.ext.napoleon",
    "sphinx.ext.intersphinx",
    "sphinx.ext.linkcode",
    "sphinx_copybutton",
    "sphinx_sitemap",
    "sphinx_argparse_cli",
    "sphinxext.opengraph",
]

copybutton_prompt_text = r">>> |\.\.\. |\$ "
copybutton_prompt_is_regexp = True

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "pillow": ("https://pillow.readthedocs.io/en/stable", None),
}

autodoc_member_order = "bysource"
autodoc_default_options = {
    "members": True,
    "show-inheritance": True,
    "inherited-members": "object, dict, BaseException, tuple",
}
autodoc_type_aliases = {
    "PILImage": "PIL.Image.Image",
}
add_module_names = False

language = "en_GB"
locale_dirs = ["locale_overrides/", "locale/"]
gettext_compact = False

exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

templates_path = ["_templates"]

html_baseurl = "https://www.method-b.uk/pyStrich/docs/"
html_theme = "furo"
html_title = f"pyStrich {release} – the Python 1D/2D barcode encoder"  # noqa: RUF001
html_logo = "static/logo.svg"
html_favicon = "static/favicon.svg"
html_static_path = ["static"]
html_css_files = ["custom.css"]

# sphinx-sitemap: omit the default {lang}{version} URL prefix and skip
# auto-generated pages that aren't useful in search results.
sitemap_url_scheme = "{link}"
sitemap_excludes = [
    "search.html",
    "genindex.html",
    "py-modindex.html",
]

# sphinx.ext.extlinks: :example:`qr_vcard` links to that example directory in the
# repo, pinned to this version's tag so the docs never point at a file that has
# since changed. Mirrors the linkcode pinning below.
extlinks = {
    "example": (f"https://github.com/mmulqueen/pyStrich/tree/{release}/examples/%s", "examples/%s"),
}

# sphinx.ext.linkcode: [source] links point at the tag for this version.
_GITHUB_BLOB = f"https://github.com/mmulqueen/pyStrich/blob/{release}"
_REPO_ROOT = Path(__file__).parent.parent


def linkcode_resolve(domain, info):
    """Map a documented Python object to its source on GitHub."""
    if domain != "py" or not info["module"]:
        return None
    module = sys.modules.get(info["module"])
    if module is None:
        return None
    obj = module
    for part in info["fullname"].split("."):
        try:
            obj = getattr(obj, part)
        except AttributeError:
            return None
    obj = inspect.unwrap(obj)
    try:
        source_file = inspect.getsourcefile(obj)
        lines, start = inspect.getsourcelines(obj)
    except (OSError, TypeError):
        return None
    try:
        rel_path = Path(source_file).resolve().relative_to(_REPO_ROOT)
    except ValueError:
        return None
    return f"{_GITHUB_BLOB}/{rel_path.as_posix()}#L{start}-L{start + len(lines) - 1}"


# sphinxext-opengraph: per-page :description: drives <meta name="description">;
# per-page :og:description: drives the social-preview description. Auto-extraction
# is disabled (ogp_description_length=0) so untagged pages get no description
# rather than a comma-mashed dump of headings.
ogp_site_url = html_baseurl
ogp_site_name = "pyStrich"
ogp_type = "website"
ogp_image = f"{html_baseurl}_static/logo-social.png"
ogp_image_alt = "pyStrich — Python 1D/2D barcode encoder"
ogp_enable_meta_description = False
ogp_description_length = 0


def _generate_example_images(app):
    from pystrich.aztec import AztecEncoder
    from pystrich.code39 import Code39Encoder
    from pystrich.code128 import Code128Data, Code128Encoder
    from pystrich.datamatrix import DataMatrixData, DataMatrixEncoder
    from pystrich.ean13 import EAN13Encoder
    from pystrich.gs1 import GS1Fixed, GS1Variable
    from pystrich.itf import ITF14Encoder, ITFEncoder
    from pystrich.marks import MarkShape
    from pystrich.pdf417 import PDF417Encoder
    from pystrich.qrcode import QRCodeData, QRCodeEncoder

    out = Path(app.srcdir) / "examples"
    out.mkdir(exist_ok=True)

    pystrich_url = DataMatrixData("https://github.com/mmulqueen/pyStrich", encoding="ascii")

    # Text-only assets used by .. literalinclude:: in every builder.
    (out / "qrcode-terminal.txt").write_text(
        QRCodeEncoder("https://github.com/mmulqueen/pyStrich").get_terminal_art(ansi_bg=False),
        encoding="utf-8",
    )
    (out / "qrcode-wifi-terminal.txt").write_text(
        QRCodeEncoder(
            QRCodeData.wifi_network(ssid="DoubleDeuceGuest", password="PainDontHurt")
        ).get_terminal_art(ansi_bg=False),
        encoding="utf-8",
    )
    (out / "datamatrix-terminal.txt").write_text(
        DataMatrixEncoder(pystrich_url).get_terminal_art(ansi_bg=False),
        encoding="utf-8",
    )
    (out / "datamatrix-rausschmeisser-terminal.txt").write_text(
        DataMatrixEncoder(DataMatrixData("Rausschmeißer", auto_encoding=True)).get_terminal_art(
            ansi_bg=False
        ),
        encoding="utf-8",
    )
    (out / "pdf417-terminal.txt").write_text(
        PDF417Encoder("WDBCA45D2HA327260").get_terminal_art(ansi_bg=False),
        encoding="utf-8",
    )
    (out / "aztec-terminal.txt").write_text(
        AztecEncoder("https://github.com/mmulqueen/pyStrich").get_terminal_art(ansi_bg=False),
        encoding="utf-8",
    )

    if app.builder.name != "html":
        # Non-HTML builders parse .. image:: directives but don't render the
        # bytes, so missing example PNGs are a non-issue. Suppress the
        # corresponding warning so we can skip generation here without
        # breaking -W.
        app.config.suppress_warnings.append("image.not_readable")
        return

    label_options = {
        "height": 200,
        "label_border": 10,
        "bottom_border": 10,
        "ttf_fontsize": 24,
    }

    Code39Encoder("64755").save(str(out / "code39-example.png"))
    Code39Encoder("64755").save(str(out / "code39-wide.png"), bar_width=6)
    Code39Encoder("64755", options=label_options).save(str(out / "code39-custom.png"), bar_width=4)
    Code39Encoder("64755").save_svg(str(out / "code39-example.svg"))

    Code128Encoder("WDBCA45D2HA327260").save(str(out / "code128-example.png"))
    Code128Encoder("WDBCA45D2HA327260").save(str(out / "code128-wide.png"), bar_width=6)
    Code128Encoder("WDBCA45D2HA327260", options=label_options).save(
        str(out / "code128-custom.png"), bar_width=4
    )
    Code128Encoder("WDBCA45D2HA327260").save_svg(str(out / "code128-example.svg"))
    Code128Encoder(
        Code128Data.gs1(
            GS1Fixed("01", "09501234543213"),
            GS1Fixed("17", "261231"),
            GS1Variable("10", "BF07"),
        )
    ).save(str(out / "code128-gs1.png"))
    Code128Encoder(Code128Data("Rausschmeißer", encoding="iso-8859-1")).save(
        str(out / "code128-latin1.png")
    )

    DataMatrixEncoder(pystrich_url).save(str(out / "datamatrix-example.png"))
    DataMatrixEncoder(pystrich_url).save_svg(str(out / "datamatrix-example.svg"))
    DataMatrixEncoder(pystrich_url).save_svg(
        str(out / "datamatrix-example-circles.svg"),
        mark_shape=MarkShape.CIRCULAR_CELLS,
    )
    DataMatrixEncoder(pystrich_url).save(str(out / "datamatrix-large.png"), cellsize=10)
    DataMatrixEncoder(
        DataMatrixData("A1268172415", encoding="ascii"), symbol_shape="rectangular"
    ).save_svg(str(out / "datamatrix-rectangular.svg"))
    DataMatrixEncoder(DataMatrixData.gs1(GS1Fixed("01", "05050070007664"))).save(
        str(out / "datamatrix-gs1.png"), cellsize=8
    )
    DataMatrixEncoder(
        DataMatrixData.gs1(
            GS1Fixed("01", "09501234543213"),
            GS1Fixed("17", "261231"),
            GS1Variable("10", "BF07"),
        )
    ).save(str(out / "datamatrix-gs1-multi-fixed.png"), cellsize=8)
    DataMatrixEncoder(
        DataMatrixData.gs1(GS1Variable("10", "BF07"), GS1Variable("21", "19890519"))
    ).save(str(out / "datamatrix-gs1-multi.png"), cellsize=8)
    DataMatrixEncoder(
        DataMatrixData("Ich dachte, Sie wären kräftiger", encoding="iso-8859-1")
    ).save(str(out / "datamatrix-latin1.png"), cellsize=8)
    DataMatrixEncoder(DataMatrixData("€5 親切にしろ 🐻‍❄️", encoding="utf-8")).save(
        str(out / "datamatrix-utf8.png"), cellsize=8
    )

    EAN13Encoder("5050070007664").save(str(out / "ean13-example.png"))
    EAN13Encoder("5050070007664").save(str(out / "ean13-wide.png"), bar_width=6)
    EAN13Encoder("5050070007664", options={"first_digit_y_offset": 0}).save(
        str(out / "ean13-level.png"), bar_width=4
    )
    EAN13Encoder("5050070007664").save_svg(str(out / "ean13-example.svg"))

    ITF14Encoder("1505007000766").save(str(out / "itf14-example.png"))
    ITF14Encoder("1505007000766").save_svg(str(out / "itf14-example.svg"))
    ITFEncoder("1234567890").save_svg(str(out / "itf-example.svg"))

    QRCodeEncoder("https://github.com/mmulqueen/pyStrich").save(str(out / "qrcode-example.png"))
    QRCodeEncoder("https://github.com/mmulqueen/pyStrich").save_svg(str(out / "qrcode-example.svg"))
    QRCodeEncoder("https://github.com/mmulqueen/pyStrich").save_svg(
        str(out / "qrcode-example-circles.svg"),
        mark_shape=MarkShape.CIRCULAR_CELLS,
    )
    QRCodeEncoder("https://github.com/mmulqueen/pyStrich").save(
        str(out / "qrcode-large.png"), cellsize=10
    )
    QRCodeEncoder(QRCodeData("親切にしろ", encoding="shift_jis")).save_svg(
        str(out / "qrcode-shift-jis.svg")
    )
    QRCodeEncoder(
        QRCodeData.wifi_network(ssid="DoubleDeuceGuest", password="PainDontHurt")
    ).save_svg(str(out / "qrcode-wifi.svg"))
    QRCodeEncoder("https://github.com/mmulqueen/pyStrich").save_svg(
        str(out / "qrcode-colour.svg"), dark_hex="#1b3a5c", light_hex="#e8e8e8"
    )

    PDF417Encoder("WDBCA45D2HA327260").save(str(out / "pdf417-example.png"))
    PDF417Encoder("WDBCA45D2HA327260").save_svg(str(out / "pdf417-example.svg"))
    PDF417Encoder("WDBCA45D2HA327260").save(str(out / "pdf417-large.png"), cellsize=10)
    PDF417Encoder("Ich dachte, Sie wären kräftiger").save(
        str(out / "pdf417-latin1.png"), cellsize=4
    )
    PDF417Encoder("€5 親切にしろ 🐻‍❄️").save(str(out / "pdf417-utf8.png"), cellsize=4)

    AztecEncoder("https://github.com/mmulqueen/pyStrich").save(str(out / "aztec-example.png"))
    AztecEncoder("https://github.com/mmulqueen/pyStrich").save_svg(str(out / "aztec-example.svg"))
    AztecEncoder("https://github.com/mmulqueen/pyStrich").save(
        str(out / "aztec-large.png"), cellsize=10
    )
    AztecEncoder("Ich dachte, Sie wären kräftiger").save(str(out / "aztec-latin1.png"), cellsize=8)
    AztecEncoder("€5 親切にしろ 🐻‍❄️").save(str(out / "aztec-utf8.png"), cellsize=8)

    from _anatomy import (
        aztec_anatomy_svg,
        datamatrix_anatomy_svg,
        qrcode_anatomy_svg,
    )

    (out / "aztec-anatomy.svg").write_text(aztec_anatomy_svg(), encoding="utf-8")
    (out / "datamatrix-anatomy.svg").write_text(datamatrix_anatomy_svg(), encoding="utf-8")
    (out / "qrcode-anatomy.svg").write_text(qrcode_anatomy_svg(), encoding="utf-8")

    # Damage-tolerance demos for docs/printing.rst. The matching
    # ``test_*_smudge_tolerance`` tests in each symbology's test module
    # apply the same damage and assert zxing-cpp still decodes.
    from pystrich._simulate_damage import (
        aztec_smudge_demo,
        datamatrix_smudge_demo,
        qrcode_smudge_demo,
    )

    url = "https://github.com/mmulqueen/pyStrich"
    aztec_smudge_demo(url).save(str(out / "aztec-damaged.png"))
    datamatrix_smudge_demo(url).save(str(out / "datamatrix-damaged.png"))
    qrcode_smudge_demo(url).save(str(out / "qrcode-damaged.png"))


def _copy_text_to_html(app, exception):
    """Sit the text-builder output next to its HTML siblings.

    The page.html template adds a "View as plain text" link to <pagename>.txt,
    which only resolves if the text file is alongside the HTML in the served
    output. Avoids html_extra_path = ["_build/text"], which Sphinx warns
    about because the path lives inside the source tree's _build directory.
    """
    if exception is not None or app.builder.name != "html":
        return
    # Per-language plain text: English lives in _build/text, translated builds
    # in _build/text-<lang>, matching the build-docs pipeline. Without this a
    # translated HTML build would serve the English .txt behind its "View as
    # plain text" links.
    lang = app.config.language or "en"
    text_subdir = "text" if lang.startswith("en") else f"text-{lang}"
    text_dir = Path(app.srcdir) / "_build" / text_subdir
    if not text_dir.exists():
        return
    for src in text_dir.rglob("*.txt"):
        dest = Path(app.outdir) / src.relative_to(text_dir)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, dest)


def _filter_version_notes(app, doctree):
    """Drop autodoc version notes at or below a page's ``:min-version:``
    docinfo field. Symbology pages document classes whose inherited members
    carry version notes predating or coinciding with the symbology's own
    first release. Hand-written page-level notes (the symbology's own
    ``versionadded``) and deprecations are kept."""
    from packaging.version import parse as parse_version
    from sphinx import addnodes

    threshold = app.env.metadata.get(app.env.docname, {}).get("min-version")
    if not threshold:
        return
    threshold = parse_version(threshold)
    for node in list(doctree.findall(addnodes.versionmodified)):
        if node["type"] == "deprecated" or parse_version(node["version"]) > threshold:
            continue
        ancestor = node.parent
        while ancestor is not None and not isinstance(ancestor, addnodes.desc):
            ancestor = ancestor.parent
        if ancestor is not None:  # inside an autodoc member; not a page-level note
            node.parent.remove(node)


class _StampArgparseSource(SphinxTransform):
    """Route the argparse reference block on cli.rst through gettext, keeping
    option names and metavars out of the translatable stream.

    sphinx_argparse_cli builds its nodes without a ``source``, and Sphinx's
    ``is_translatable`` skips any ``TextElement`` whose ``source`` is unset, so
    nothing reaches ``locale/<lang>/LC_MESSAGES/cli.po`` unless a source is
    stamped here, before the i18n ``Locale`` transform (priority 20).

    Prose paragraphs (descriptions, the parser summary, section titles) are
    stamped whole. An option line, though, is ``--flag METAVAR - help``: only
    the help is prose. Stamping the whole line would make its gettext message
    the flattened plain text, and the translated build -- which re-parses that
    message -- would drop the ``--flag`` / ``METAVAR`` inline literals and the
    option's cross-reference anchor. So the help is moved into its own
    translatable ``inline`` and the signature nodes are left untranslated,
    keeping their markup identical in every language.
    """

    default_priority = 5

    def apply(self):
        docsource = self.document.get("source") or ""
        if not docsource.endswith("cli.rst"):
            return
        for node in list(self.document.findall(nodes.TextElement)):
            if node.source:
                continue
            if self._is_option_line(node):
                self._wrap_option_help(node, docsource)
            else:
                node.source = docsource
                node.line = node.line or 1

    @staticmethod
    def _is_option_line(node):
        return (
            isinstance(node, nodes.paragraph)
            and isinstance(node.parent, nodes.list_item)
            and any(isinstance(child, nodes.reference) for child in node.children)
        )

    @staticmethod
    def _wrap_option_help(paragraph, docsource):
        for index, child in enumerate(paragraph.children):
            if isinstance(child, nodes.Text) and child == " - ":
                help_nodes = list(paragraph.children[index + 1 :])
                if not help_nodes:
                    return
                help_inline = nodes.inline(translatable=True)
                help_inline.source = docsource
                help_inline.line = 1
                help_inline.rawsource = "".join(n.astext() for n in help_nodes)
                del paragraph[index + 1 :]
                help_inline.extend(help_nodes)
                paragraph += help_inline
                return


# html_title / ogp_image_alt are config values, not doctree content, so gettext
# never extracts them; a translated build otherwise keeps the English title.
# Keyed by language prefix; a language with no entry keeps the English strings.
_LOCALISED_TITLES = {
    "de": (
        "pyStrich – der Python-Encoder für 1D/2D-Barcodes",  # noqa: RUF001
        "pyStrich – Python-Encoder für 1D/2D-Barcodes",  # noqa: RUF001
    ),
    "fr": (
        "pyStrich — l'encodeur de codes-barres 1D/2D pour Python",
        "pyStrich — encodeur de codes-barres 1D/2D pour Python",
    ),
}


def _localise_title(app, config):
    # config-inited fires after the -D language override is applied, so
    # config.language is the build language here (unlike the module-level one).
    if not config.language:
        return
    for prefix, (title, image_alt) in _LOCALISED_TITLES.items():
        if config.language.startswith(prefix):
            config.html_title = title
            config.ogp_image_alt = image_alt
            return


def setup(app):
    app.add_transform(_StampArgparseSource)
    app.connect("config-inited", _localise_title)
    app.connect("builder-inited", _generate_example_images)
    app.connect("build-finished", _copy_text_to_html)
    app.connect("doctree-read", _filter_version_notes)
