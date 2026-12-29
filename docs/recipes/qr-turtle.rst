:og:description: Draw a QR code yourself from pyStrich's get_rect_marks geometry, using Python's turtle module to demonstrate a custom renderer.

.. meta::
   :description: Draw a QR code yourself from pyStrich's get_rect_marks geometry, using Python's turtle module to demonstrate a custom renderer.

Drawing a QR code with turtle graphics
======================================

When none of pyStrich's built-in output formats fit -- for example, driving a
plotter or laser cutter, or drawing onto an HTML canvas, game engine or GUI
painter -- :meth:`~pystrich.qrcode.QRCodeEncoder.get_rect_marks` gives you the
dark modules as ``(x, y, width, height)`` rectangles on a top-left-origin grid
so you can render them yourself.

Python's built-in ``turtle`` module makes a simple example you can watch draw
module by module:

.. literalinclude:: ../../examples/qr_turtle/qr_turtle.py
   :language: python
   :caption: examples/qr_turtle/qr_turtle.py

.. image:: ../../examples/qr_turtle/qr_turtle.png
   :alt: Python Turtle Graphics window showing a QR code drawn from get_rect_marks
   :width: 260px

Passing ``MarkShape.SQUARE_CELLS`` returns one 1 x 1 rectangle per module.
The default, ``MarkShape.HORIZONTAL_RUNS``, merges horizontally adjacent dark
modules into wider rectangles. Horizontal runs produce far fewer shapes (which
helps when drawing cost scales with primitive count, as in SVG), whereas one
square per module is often simpler for plotters or custom path generators.

Check your target's coordinate origin before drawing. ``get_rect_marks`` uses
a top-left origin with ``y`` increasing downwards (matching PIL and SVG),
while ``turtle``, PostScript and many plotters have ``y`` increasing upwards.
Negating ``y`` avoids drawing a vertically mirrored QR code, which won't scan.

The returned ``width``, ``height`` and mark coordinates already include the
quiet zone, so you don't need to add an extra margin -- just make sure you
don't crop the four-module border away when mapping into your canvas.

.. note::

   This example (:example:`qr_turtle`) opens a ``turtle`` window, so it needs
   a display and won't run in a headless environment:

   .. code-block:: console

      $ uv run https://raw.githubusercontent.com/mmulqueen/pyStrich/main/examples/qr_turtle/qr_turtle.py

.. seealso::

   :doc:`../qrcode`
      Capacity, error-correction levels and encoding options.

   :doc:`../types`
      ``SymbolMarks``, ``MarkShape`` and the rest of the geometry types.
