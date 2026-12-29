:og:description: Encode a latitude and longitude in a QR code with pyStrich using the geo: URI scheme, so scanning it opens the location in a maps app.

.. meta::
   :description: Encode a latitude and longitude in a QR code with pyStrich using the geo: URI scheme, so scanning it opens the location in a maps app.

A QR code holding a location
============================

The ``geo:`` URI scheme (:rfc:`5870`) encodes a latitude/longitude pair that
supported scanners open in a maps app. Because the string is only a couple of
dozen characters long, the QR code stays low-density and scans easily from a
sign or poster.

.. literalinclude:: ../../examples/qr_geo/qr_geo.py
   :language: python
   :caption: examples/qr_geo/qr_geo.py

.. image:: ../../examples/qr_geo/qr_geo.svg
   :alt: QR code holding geo coordinates
   :width: 180px

Coordinates are decimal degrees in latitude-then-longitude order -- the
opposite of some mapping APIs and GeoJSON (see :rfc:`5870` for optional
altitude and uncertainty parameters).

Scanner support for ``geo:`` URIs varies across mobile platforms; if you can't
control the scanner, an HTTPS maps link is more widely supported even though
it produces a denser QR code.

.. tip::

   Run it straight from the repo (:example:`qr_geo`) to write ``qr_geo.svg``
   in the current working directory:

   .. code-block:: console

      $ uv run https://raw.githubusercontent.com/mmulqueen/pyStrich/main/examples/qr_geo/qr_geo.py

.. seealso::

   :doc:`../qrcode`
      Capacity, error-correction levels and encoding options.

   :doc:`qr-vcard`
      Another payload convention: a contact a phone will offer to save.
