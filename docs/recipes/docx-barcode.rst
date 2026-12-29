:og:description: Insert a barcode into a Word .docx document with pyStrich and python-docx, passing PNG bytes directly to add_picture via BytesIO.

.. meta::
   :description: Insert a barcode into a Word .docx document with pyStrich and python-docx, passing PNG bytes directly to add_picture via BytesIO.

Adding a barcode to a Word document
===================================

``python-docx`` accepts a file-like object anywhere it accepts a filename, so
you can wrap the PNG bytes from
:meth:`~pystrich.ean13.EAN13Encoder.get_imagedata` in an :class:`io.BytesIO`
and pass it straight to ``add_picture`` without creating a temporary file:

.. literalinclude:: ../../examples/docx_barcode/docx_barcode.py
   :language: python
   :caption: examples/docx_barcode/docx_barcode.py

Always give ``add_picture`` a physical size using ``docx.shared.Mm`` (or
``Inches`` / ``Pt``) so Word places the barcode at a predictable printed width.
An EAN-13 symbol is 113 modules wide including quiet zones, so ``Mm(40)`` gives
an X-dimension of about 0.35 mm -- close to the GS1 nominal 0.33 mm (37.3 mm
overall width). See :doc:`../printing` for recommended sizes across
symbologies.

Make sure the PNG has enough pixels for that print size. The default
``bar_width=3`` produces a 339 px wide image (215 DPI at 40 mm), which looks
soft when Word scales it for print. Passing ``bar_width=6`` produces 678 px
(431 DPI at 40 mm), staying sharp on a 300 DPI office printer.

``python-docx``'s ``add_picture`` only supports raster image formats, so PNG
is the right choice here and Pillow is required (``pystrich[png]``).

.. tip::

   Run it straight from the repo (:example:`docx_barcode`) to write
   ``docx_barcode.docx`` in the current working directory:

   .. code-block:: console

      $ uv run https://raw.githubusercontent.com/mmulqueen/pyStrich/main/examples/docx_barcode/docx_barcode.py

.. seealso::

   :doc:`reportlab-pdf`
      The same approach for a PDF built with ReportLab.

   :doc:`gs1-logistic-label`
      Laying a label out in HTML and CSS instead.
