:og:description: Build a printable GS1 logistic label as a PDF with pyStrich and WeasyPrint: an SSCC and a content GTIN as GS1-128 symbols, laid out in HTML and CSS.

.. meta::
   :description: Build a printable GS1 logistic label as a PDF with pyStrich and WeasyPrint: an SSCC and a content GTIN as GS1-128 symbols, laid out in HTML and CSS.

A GS1 logistic label with WeasyPrint
====================================

A GS1 logistic label goes on the outside of a pallet or carton: a block of
human-readable fields above one or more GS1-128 barcodes carrying an SSCC and
application identifiers (AIs) for the contents. Laying it out in HTML and CSS
with ``@page`` is much simpler than positioning boxes by coordinates, and
WeasyPrint renders the result to a PDF at an exact physical size.

.. image:: ../../examples/gs1_logistic_label/gs1_logistic_label.png
   :alt: A 105x152mm logistic label with SSCC, content, count, use-by, variant and batch fields above three GS1-128 barcodes with human-readable interpretation beneath each
   :width: 320px

WeasyPrint doesn't have built-in barcode support, but
:meth:`~pystrich.code128.Code128Encoder.svg_dataurl` gives you a ``data:`` URL
to pass straight to an ``<img src="...">``. Because the barcode stays
vector SVG all the way into the PDF, the bars remain sharp at any print
resolution without intermediate image files.

Each field is defined once and passed to both the barcodes and the printed
text block, so the human-readable fields and the encoded AIs can't drift out
of sync:

.. literalinclude:: ../../examples/gs1_logistic_label/gs1_logistic_label.py
   :language: python
   :start-at: GS1Field = GS1Fixed | GS1Variable
   :end-before: def barcode_svg

Two small helpers turn those field lists into the barcode SVG and the
human-readable interpretation (HRI) printed underneath:

.. literalinclude:: ../../examples/gs1_logistic_label/gs1_logistic_label.py
   :language: python
   :pyobject: barcode_svg

.. literalinclude:: ../../examples/gs1_logistic_label/gs1_logistic_label.py
   :language: python
   :pyobject: hri

Passing ``show_label=False`` suppresses pyStrich's built-in text below the
bars. GS1 labels format the HRI with parenthesised AIs like ``(00)...``, which
``hri()`` builds and the CSS typesets directly beneath the bare bars.

Use :class:`~pystrich.gs1.GS1Fixed` for fixed-length AIs and
:class:`~pystrich.gs1.GS1Variable` for variable-length ones so pyStrich
inserts ``FNC1`` separators wherever a variable-length field isn't last in the
symbol. Under the GS1 Logistic Label Standard, the ``(00)`` SSCC sits alone in
the bottom barcode rather than concatenated with trade-item AIs. See
:ref:`code128-gs1` for the full rules.

The layout here is illustrative: for production labels, follow the GS1
Logistic Label Standard for required symbol sizes, bar heights and AI
placement.

The complete script, including the HTML and CSS template, is in
:example:`gs1_logistic_label`.

.. tip::

   WeasyPrint depends on the Pango system libraries in addition to
   its Python package. With those installed, run it from the repo to write
   ``gs1_logistic_label.pdf`` in the current working directory:

   .. code-block:: console

      $ uv run https://raw.githubusercontent.com/mmulqueen/pyStrich/main/examples/gs1_logistic_label/gs1_logistic_label.py

.. seealso::

   :ref:`code128-gs1`
      How GS1-128 payloads are built, and what the AIs mean.

   :doc:`../printing`
      X-dimension and quiet-zone figures -- logistic labels are scanned at
      distance, so use generous sizing.

   :doc:`reportlab-pdf`
      Building a PDF with ReportLab instead.
