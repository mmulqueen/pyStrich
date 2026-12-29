:og:description: Compose a complete 4x6 inch thermal printer label as a single raster image with pyStrich and Pillow, compositing a Code 128 barcode with get_pilimage.

.. meta::
   :description: Compose a complete 4x6 inch thermal printer label as a single raster image with pyStrich and Pillow, compositing a Code 128 barcode with get_pilimage.

Composing a thermal printer label with Pillow
=============================================

Thermal label printers (Zebra, Brother, Dymo and similar) expect a bitmap at
the printer's exact pixel resolution. Rather than letting a printer driver
rescale a smaller image, it's best to build the whole label at native device
pixels and send it as-is.

:meth:`~pystrich.code128.Code128Encoder.get_pilimage` returns a
:class:`PIL.Image.Image`, so Pillow can draw the addresses and service banner
and ``paste`` the barcode directly onto the canvas:

.. literalinclude:: ../../examples/pillow_label/pillow_label.py
   :language: python
   :caption: examples/pillow_label/pillow_label.py

.. image:: ../../examples/pillow_label/pillow_label.png
   :alt: A 4x6 inch shipping label with sender and recipient addresses, a service class, and a Code 128 barcode of the tracking number
   :width: 260px

At 203 DPI (the most common thermal resolution), a 4 x 6 inch label is
``812 x 1218`` pixels; at 300 DPI it's ``1200 x 1800``. Because every
coordinate maps one-to-one to a printer dot, you control the X-dimension
exactly: ``get_pilimage(3)`` sets ``bar_width=3``, which at 203 DPI is 3/203
inch (about 0.38 mm) -- well inside the reliable range for Code 128 in
:doc:`../printing` (even ``bar_width=2``, at 0.25 mm, scans well when label
width is tighter).

Avoid resizing a rendered barcode raster afterwards. Non-integer resampling
blurs bar edges and distorts relative bar widths, and frequently produces
labels that scan only intermittently. Checking
``barcode.width > WIDTH`` before pasting catches payloads that would
otherwise silently clip their quiet zones at the chosen ``bar_width`` (drop
to ``bar_width=2`` if your tracking numbers are longer).

If the label is heading for a laser printer or PDF rather than a thermal
printer, :doc:`gs1-logistic-label` shows how to lay it out in HTML and CSS
with WeasyPrint so it stays vector and is easier to restyle.

.. tip::

   Run it straight from the repo (:example:`pillow_label`) to write
   ``pillow_label.png`` in the current working directory:

   .. code-block:: console

      $ uv run https://raw.githubusercontent.com/mmulqueen/pyStrich/main/examples/pillow_label/pillow_label.py

.. seealso::

   :doc:`../code128`
      What Code 128 encodes, and its options.

   :doc:`../printing`
      Choosing an X-dimension that scans.
