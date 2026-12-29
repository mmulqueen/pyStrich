:og:description: Encode a GS1 Digital Link URL in a QR code with pyStrich, tying a GTIN and batch to a web page that a phone and a scanner can both read.

.. meta::
   :description: Encode a GS1 Digital Link URL in a QR code with pyStrich, tying a GTIN and batch to a web page that a phone and a scanner can both read.

A QR code holding a GS1 Digital Link
====================================

GS1 Digital Link encodes supply-chain identifiers (GTIN, batch, serial number
and so on) as path segments of an ordinary HTTPS URL. Because the payload is a
plain URL, you can pass it straight to :class:`~pystrich.qrcode.QRCodeEncoder`:

.. literalinclude:: ../../examples/qr_digital_link/qr_digital_link.py
   :language: python
   :caption: examples/qr_digital_link/qr_digital_link.py

.. image:: ../../examples/qr_digital_link/qr_digital_link.svg
   :alt: QR code holding a GS1 Digital Link URL for a GTIN and batch
   :width: 180px

Application identifiers alternate with their values in the path:
``/01/<gtin>/10/<batch>`` is AI 01 (GTIN) followed by AI 10 (batch/lot), the
same identifiers used in :ref:`GS1-128 <code128-gs1>` and
:ref:`GS1 Data Matrix <datamatrix-gs1>`:

.. code-block:: text

   https://id.example.com/01/05050070007664/10/W126

A single symbol then works for both consumers and supply-chain systems: a
phone camera opens it as a web page, while a warehouse or checkout scanner
parses the GS1 identifiers directly out of the URL. See the GS1 Digital Link
standard for domain, resolver and query-string rules.

Because Digital Link URLs can get long, keep the domain and query string as
short as possible. Every extra character can bump the QR code up to a denser
version, making it harder to scan on small packaging.

.. tip::

   Run it straight from the repo (:example:`qr_digital_link`) to write
   ``qr_digital_link.svg`` in the current working directory:

   .. code-block:: console

      $ uv run https://raw.githubusercontent.com/mmulqueen/pyStrich/main/examples/qr_digital_link/qr_digital_link.py

.. seealso::

   :ref:`code128-gs1`
      The same identifiers in a GS1-128 barcode.

   :ref:`datamatrix-gs1`
      The same identifiers in a GS1 Data Matrix.
