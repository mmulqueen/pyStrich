:og:description: Worked pyStrich examples: serving barcodes from Flask and Django, GS1 labels, barcodes in Word and PDF documents, bulk generation, vCard and Wi-Fi QR codes.

.. meta::
   :description: Worked pyStrich examples: serving barcodes from Flask and Django, GS1 labels, barcodes in Word and PDF documents, bulk generation, vCard and Wi-Fi QR codes.

Recipes and examples
====================

Common patterns for using pyStrich in real applications. Every recipe below
corresponds to a runnable script in the `examples directory
<https://github.com/mmulqueen/pyStrich/tree/main/examples>`_ with inline
dependency metadata, so you can try any of them directly with
`uv <https://docs.astral.sh/uv/>`_:

.. code-block:: console

   $ uv run https://raw.githubusercontent.com/mmulqueen/pyStrich/main/examples/qr_vcard/qr_vcard.py

For one-off generation from a shell, see :doc:`cli`.

.. toctree::
   :hidden:

   recipes/web-serve-barcode
   recipes/web-barcode-dataurl
   recipes/docx-barcode
   recipes/reportlab-pdf
   recipes/gs1-logistic-label
   recipes/pillow-label
   recipes/bulk
   recipes/qr-vcard
   recipes/qr-geo
   recipes/qr-digital-link
   recipes/terminal-art
   recipes/qr-turtle

Picking an output method
------------------------

Every encoder shares the same core output methods (plus terminal art and DXF
for 2D symbologies):

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - Method
     - Use it when
   * - ``save`` / ``save_svg`` / ``save_eps``
     - You want a PNG, SVG or EPS file on disk.
   * - ``get_imagedata``
     - You want PNG ``bytes`` to stream in an HTTP response, store in a
       database, or pass to a document library.
   * - ``get_svg`` / ``get_eps``
     - You want SVG or EPS markup as a ``str``.
   * - ``svg_dataurl`` / ``png_dataurl``
     - You want to inline the symbol in an HTML template or stylesheet without
       a separate image request.
   * - ``get_pilimage``
     - You want a :class:`PIL.Image.Image` to composite onto a larger image.
   * - ``get_terminal_art``
     - You want a scannable 2D symbol printed directly in a terminal.
   * - ``get_dxf``
     - You want 2D CAD geometry for laser marking or engraving.
   * - ``get_rect_marks``
     - You want the module or bar geometry to draw with your own renderer.

PNG output needs Pillow; SVG, EPS, DXF and terminal output are pure Python.

Serving barcodes from a web request
-----------------------------------

There are two main patterns here, depending on whether you want a separate
cacheable image URL or a single self-contained HTML response. Streaming PNG
bytes from a dedicated route keeps the HTML small and lets browsers and CDNs
cache the image, which suits product pages or catalogue listings. Inlining a
``data:`` URL avoids a second HTTP request and keeps the symbol inside the
document, which works well for one-off pages, print views and HTML-to-PDF
templates.

* :doc:`recipes/web-serve-barcode` -- serve a product's barcode as PNG from a
  Flask route or Django view, looked up by primary key.
* :doc:`recipes/web-barcode-dataurl` -- Flask (Jinja2) and Django template
  filters that inline barcodes as ``data:`` URLs.

Putting barcodes into documents
-------------------------------

Each of these passes PNG bytes or an SVG ``data:`` URL to a document library:

* :doc:`recipes/docx-barcode` -- insert a barcode into a Word document with
  ``python-docx``.
* :doc:`recipes/reportlab-pdf` -- draw a PDF417 symbol into a ReportLab PDF.
* :doc:`recipes/gs1-logistic-label` -- a GS1 logistic label carrying an SSCC
  and a content GTIN, laid out in HTML and rendered by WeasyPrint.

Labels and bulk output
----------------------

* :doc:`recipes/pillow-label` -- compose a 4 x 6 inch thermal label as a
  single 203 DPI raster image.
* :doc:`recipes/bulk` -- generate many barcodes in a loop, and when
  parallelism helps.

See :doc:`printing` for X-dimension and quiet-zone guidelines so your printed
labels scan reliably.

Encoding a payload a scanner will act on
----------------------------------------

A 2D barcode just stores a string; what makes a phone offer to save a contact,
open a map or join a Wi-Fi network is the payload format inside it.

* :doc:`recipes/qr-vcard` -- a vCard contact a phone offers to save.
* :doc:`recipes/qr-geo` -- a ``geo:`` URI (:rfc:`5870`) that opens in a maps
  app.
* :doc:`recipes/qr-digital-link` -- a GS1 Digital Link URL tying a GTIN and
  batch to a web page.
* :doc:`recipes/terminal-art` -- a Wi-Fi join code printed straight to the
  terminal.

Drawing the symbol yourself
---------------------------

If you're targeting a plotter, laser cutter, canvas or GUI toolkit where none
of the built-in formats fit, ``get_rect_marks`` gives you the dark modules as
rectangles so you can draw them yourself.

* :doc:`recipes/qr-turtle` -- render a QR code with Python's ``turtle``.

One file per symbology
----------------------

The repository also includes a minimal standalone script for each symbology
and for the two GS1 formats. They mirror the short snippets on the symbology
pages so the ``examples/`` directory stands on its own:

.. list-table::
   :header-rows: 1
   :widths: 44 56

   * - Example
     - Documented at
   * - :example:`datamatrix`
     - :doc:`datamatrix`
   * - :example:`code128`
     - :doc:`code128`
   * - :example:`code39`
     - :doc:`code39`
   * - :example:`ean13`
     - :doc:`ean13`
   * - :example:`itf14`
     - :doc:`itf`
   * - :example:`qrcode`
     - :doc:`qrcode`
   * - :example:`pdf417`
     - :doc:`pdf417`
   * - :example:`aztec`
     - :doc:`aztec`
   * - :example:`gs1_128`
     - :ref:`code128-gs1`
   * - :example:`gs1_datamatrix`
     - :ref:`datamatrix-gs1`
