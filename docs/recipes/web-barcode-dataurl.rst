:og:description: Inline barcodes directly into Flask (Jinja2) and Django templates as data URLs with pyStrich, using a custom template filter and no second HTTP request.

.. meta::
   :description: Inline barcodes directly into Flask (Jinja2) and Django templates as data URLs with pyStrich, using a custom template filter and no second HTTP request.

Inlining barcodes in templates with data URLs
=============================================

Every encoder provides :meth:`~pystrich.ean13.EAN13Encoder.svg_dataurl` and
:meth:`~pystrich.ean13.EAN13Encoder.png_dataurl` (taking ``bar_width`` for 1D
and ``cellsize`` for 2D) to return a complete ``data:`` URL in one call. Put
that in an ``<img src="...">`` and the barcode is embedded directly in the
HTML, saving a second HTTP request.

Inlining works best when the barcode is unique to the response and wouldn't be
cached anyway, or in print views and self-contained HTML reports (such as
WeasyPrint templates). If the same barcode is served repeatedly across pages,
:doc:`web-serve-barcode` is better because browsers and CDNs can cache it.

.. note::

   Avoid ``data:`` URLs in HTML email: major clients such as Gmail and Outlook
   strip ``data:`` URIs from ``<img>`` tags (and Outlook doesn't render SVG).
   Use MIME ``cid:`` PNG attachments from ``get_imagedata()`` for email
   instead.

``svg_dataurl`` needs no Pillow dependency and scales losslessly at any zoom
level or print size. If response size matters more than vector scaling -- for
example, a page embedding dozens of 2D symbols -- ``png_dataurl`` is
substantially smaller because pyStrich writes 1-bit PNGs whereas SVG data URLs
percent-encode the full XML markup.

Flask and Jinja2
----------------

Registering the encoder calls as Jinja2 template filters keeps barcode
generation out of your view functions:

.. literalinclude:: ../../examples/flask_barcode_dataurl/flask_barcode_dataurl.py
   :language: python
   :caption: examples/flask_barcode_dataurl/flask_barcode_dataurl.py

In a larger app, the template would live in its own file:

.. code-block:: jinja

   <img src="{{ product.gtin | ean13_dataurl }}" alt="EAN-13 for {{ product.name }}">
   <img src="{{ product.url | qr_dataurl }}" alt="QR code">

Wrapping the argument in ``str(...)`` converts an integer or ``Decimal`` GTIN
to a string before it reaches the encoder.

.. tip::

   Run it straight from the repo (:example:`flask_barcode_dataurl`), then open
   http://127.0.0.1:5000/:

   .. code-block:: console

      $ uv run https://raw.githubusercontent.com/mmulqueen/pyStrich/main/examples/flask_barcode_dataurl/flask_barcode_dataurl.py

Django
------

In a normal Django project, put the filters in a ``templatetags`` module such
as ``<app>/templatetags/pystrich_filters.py`` (with an ``__init__.py`` beside
it so Django discovers the package):

.. code-block:: python

   from django import template
   from django.template.defaultfilters import stringfilter

   from pystrich.qrcode import QRCodeEncoder

   register = template.Library()


   @register.filter
   @stringfilter
   def qr_dataurl(text):
       return QRCodeEncoder(text, ecl="H").svg_dataurl(cellsize=8)

Then load the library in a template and apply the filter:

.. code-block:: html+django

   {% load pystrich_filters %}
   <img src="{{ product.url|qr_dataurl }}" alt="QR code for {{ product.name }}">

To stay self-contained as a single runnable file, the example below registers
its own module under the ``TEMPLATES`` ``libraries`` option and renders the
template from a string, so ``{% load pystrich_filters %}`` works without a full
project directory:

.. literalinclude:: ../../examples/django_barcode_dataurl/django_barcode_dataurl.py
   :language: python
   :caption: examples/django_barcode_dataurl/django_barcode_dataurl.py

Keep ``@stringfilter`` on your filters: it converts values to ``str`` before
they reach the encoder, avoiding type errors if a template passes a
``Decimal`` GTIN or an integer identifier.

.. tip::

   Run it straight from the repo (:example:`django_barcode_dataurl`), then
   open http://127.0.0.1:8000/:

   .. code-block:: console

      $ uv run https://raw.githubusercontent.com/mmulqueen/pyStrich/main/examples/django_barcode_dataurl/django_barcode_dataurl.py

.. seealso::

   :doc:`web-serve-barcode`
      Serve the symbol from its own cacheable URL instead.
