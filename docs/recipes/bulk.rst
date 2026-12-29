:og:description: Generate many barcodes at once with pyStrich by looping over your identifiers -- each encoder builds a fresh symbol, with no shared state to reset.

.. meta::
   :description: Generate many barcodes at once with pyStrich by looping over your identifiers -- each encoder builds a fresh symbol, with no shared state to reset.

Generating barcodes in bulk
===========================

Each encoder builds a fresh symbol and holds no shared state between
instances, so generating barcodes in bulk is just a loop:

.. literalinclude:: ../../examples/bulk/bulk.py
   :language: python
   :caption: examples/bulk/bulk.py

Because encoders don't share mutable state, you can also parallelise across
processes with :class:`concurrent.futures.ProcessPoolExecutor` without any
locking:

.. code-block:: python

   from concurrent.futures import ProcessPoolExecutor
   from pathlib import Path

   from pystrich.code128 import Code128Encoder

   PART_NUMBERS = ["A1266470501", "A1268206342", "A0001513255"]


   def render(part_number):
       Code128Encoder(part_number).save_svg(Path("labels") / f"{part_number}.svg")


   if __name__ == "__main__":
       Path("labels").mkdir(exist_ok=True)
       with ProcessPoolExecutor() as pool:
           list(pool.map(render, PART_NUMBERS))

A process pool only helps once CPU time outweighs file I/O. Encoding short 1D
barcodes to SVG is fast enough that filesystem writes usually dominate. PNG
rendering through Pillow is heavier, and large 2D symbols (such as a long
PDF417 or a large high-ECL QR code or Aztec symbol) spend more time in
Reed-Solomon error correction, which is where multiple processes make a real
difference.

If the barcodes are going straight into a database or HTTP response, call
:meth:`~pystrich.code128.Code128Encoder.get_imagedata` or
:meth:`~pystrich.code128.Code128Encoder.get_svg` instead of writing to disk.

.. tip::

   Run it straight from the repo (:example:`bulk`) to write a ``labels/``
   directory in the current working directory:

   .. code-block:: console

      $ uv run https://raw.githubusercontent.com/mmulqueen/pyStrich/main/examples/bulk/bulk.py

.. seealso::

   :doc:`../cli`
      One-off generation from a shell, including in a shell loop.

   :doc:`web-serve-barcode`
      Generating on demand per request instead of up front.
