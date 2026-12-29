:og:description: Draw a PDF417 or Aztec barcode into a ReportLab PDF with pyStrich, using drawImage or vector rectangles via get_rect_marks.

.. meta::
   :description: Draw a PDF417 or Aztec barcode into a ReportLab PDF with pyStrich, using drawImage or vector rectangles via get_rect_marks.

Drawing a barcode into a ReportLab PDF
======================================

To place a pyStrich barcode (such as PDF417 or Aztec Code) into a ReportLab
PDF, render PNG bytes with
:meth:`~pystrich.pdf417.PDF417Encoder.get_imagedata`, wrap them in an
``ImageReader``, and pass them to ``drawImage``:

.. literalinclude:: ../../examples/reportlab_pdf/reportlab_pdf.py
   :language: python
   :caption: examples/reportlab_pdf/reportlab_pdf.py

.. image:: ../../examples/reportlab_pdf/reportlab_pdf.png
   :alt: An A6 PDF page headed "Vehicle record" with a VIN and a PDF417 barcode beneath it
   :width: 300px

Pass ``preserveAspectRatio=True`` so ReportLab doesn't stretch the symbol to
fill the target box; distorting PDF417's row-height-to-X-dimension ratio
degrades scan reliability. ``mask="auto"`` makes the background transparent so
the symbol doesn't punch a white box over existing page content.

The script passes ``cellsize=10`` rather than the default ``5`` so the PNG has
enough resolution for print: at 69 mm wide (matching the 18 mm left and right
margins on A6), ``cellsize=5`` (620 px) works out to 228 DPI, whereas
``cellsize=10`` (1240 px) gives 456 DPI -- comfortably above a 300 DPI
printer.

If you want purely vector bars in ReportLab without Pillow, call
:meth:`~pystrich.pdf417.PDF417Encoder.get_rect_marks` and draw each rectangle
with ``pdf.rect(...)`` (remembering that PDF's ``y`` axis points upwards, just
as in :doc:`qr-turtle`). Alternatively, if you'd rather lay the page out in
HTML and CSS, :doc:`gs1-logistic-label` embeds SVG data URLs with WeasyPrint.

.. tip::

   Run it straight from the repo (:example:`reportlab_pdf`) to write
   ``reportlab_pdf.pdf`` in the current working directory:

   .. code-block:: console

      $ uv run https://raw.githubusercontent.com/mmulqueen/pyStrich/main/examples/reportlab_pdf/reportlab_pdf.py

.. seealso::

   :doc:`../pdf417`
      What PDF417 can encode, and its sizing options.

   :doc:`docx-barcode`
      The same approach for a Word document.
