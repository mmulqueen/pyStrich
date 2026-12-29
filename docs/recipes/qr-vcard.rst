:og:description: Put a vCard contact into a QR code with pyStrich so a phone offers to save the contact when it scans the symbol.

.. meta::
   :description: Put a vCard contact into a QR code with pyStrich so a phone offers to save the contact when it scans the symbol.

A QR code holding a vCard contact
=================================

Scanning a QR code containing a vCard makes a phone offer to add the contact
directly. Nothing special is needed on the encoder side: the barcode carries a
plain string, and the scanner recognises the ``BEGIN:VCARD`` wrapper.

vCard is plain text, so short cards are easy to construct directly, as long as
you use ``CRLF`` (``\r\n``) line endings as required by :rfc:`2426` (vCard
3.0; likewise :rfc:`6350` for vCard 4.0). Strict scanners reject cards that
use bare ``\n`` newlines.

.. literalinclude:: ../../examples/qr_vcard/qr_vcard.py
   :language: python
   :caption: examples/qr_vcard/qr_vcard.py

.. image:: ../../examples/qr_vcard/qr_vcard.svg
   :alt: QR code holding a vCard contact for Red
   :width: 180px

See :rfc:`2426` (vCard 3.0) or :rfc:`6350` (vCard 4.0) for the full set of
properties. If you're generating cards dynamically with names that may contain
commas, semicolons or non-ASCII text, build the string with `vobject
<https://py-vobject.github.io/>`_ so escaping is handled properly.

Payload length grows quickly as you add fields: longer vCards push the QR
code into higher, denser versions that are harder to scan at a distance or in
poor light. For detailed contacts, encoding a URL that serves a ``.vcf`` file
keeps the barcode small and lets you update the contact details without
reprinting.

.. tip::

   Run it straight from the repo (:example:`qr_vcard`) to write
   ``qr_vcard.svg`` in the current working directory:

   .. code-block:: console

      $ uv run https://raw.githubusercontent.com/mmulqueen/pyStrich/main/examples/qr_vcard/qr_vcard.py

.. seealso::

   :doc:`../qrcode`
      Capacity, error-correction levels and encoding options.

   :doc:`qr-geo`
      Another payload convention: a location a maps app will open.
