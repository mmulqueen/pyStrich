:og:description: Serve a barcode as a PNG image from a Flask route or Django view with pyStrich, streaming bytes from get_imagedata() without temporary files.

.. meta::
   :description: Serve a barcode as a PNG image from a Flask route or Django view with pyStrich, streaming bytes from get_imagedata() without temporary files.

Serving a barcode as PNG from a web request
===========================================

:meth:`~pystrich.ean13.EAN13Encoder.get_imagedata` returns PNG ``bytes`` in
memory, so a route or view can stream a barcode straight back to the client
without writing to disk. Giving each barcode its own URL lets browsers and
CDNs cache the response and keeps the embedding HTML small -- ideal for
product pages or warehouse tools fetching the same label repeatedly. When
you'd rather avoid a second HTTP request, see :doc:`web-barcode-dataurl`.

Encoding on demand from a database lookup also avoids storing barcode image
files that fall out of sync when a product code changes. The same pattern
applies to FastAPI, Starlette, Pyramid, Bottle or plain WSGI: return the
``bytes`` from ``get_imagedata()`` with an ``image/png`` content type.

PNG output requires Pillow (``pystrich[png]``). To avoid that dependency, call
:meth:`~pystrich.ean13.EAN13Encoder.get_svg` instead and return it with
``image/svg+xml``; SVG, EPS, DXF and terminal output are pure Python. If
stored codes aren't guaranteed valid on write, catch
:exc:`~pystrich.exceptions.PyStrichInvalidInput` (see :doc:`../exceptions`) so
a malformed identifier returns a 4xx response instead of a 500.

Flask
-----

Here ``PRODUCTS`` stands in for a database lookup:

.. literalinclude:: ../../examples/flask_serve_barcode/flask_serve_barcode.py
   :language: python
   :caption: examples/flask_serve_barcode/flask_serve_barcode.py

To enable browser or CDN caching, include a ``Cache-Control`` header (for
example ``headers={"Cache-Control": "public, max-age=86400"}``) or an
``ETag``.

.. tip::

   Run it straight from the repo (:example:`flask_serve_barcode`), then open
   http://127.0.0.1:5000/product/1/barcode.png:

   .. code-block:: console

      $ uv run https://raw.githubusercontent.com/mmulqueen/pyStrich/main/examples/flask_serve_barcode/flask_serve_barcode.py

Django
------

.. literalinclude:: ../../examples/django_serve_barcode/django_serve_barcode.py
   :language: python
   :caption: examples/django_serve_barcode/django_serve_barcode.py

The example puts ``settings.configure`` and ``urlpatterns`` in one file so it
can run without a surrounding project. In a real app, move the route into
``urls.py``:

.. code-block:: python

   path("product/<int:product_id>/barcode.png", barcode)

and replace the ``PRODUCTS`` dictionary lookup with your model:

.. code-block:: python

   from django.shortcuts import get_object_or_404


   def barcode(request, product_id):
       product = get_object_or_404(Product, pk=product_id)
       return HttpResponse(
           EAN13Encoder(product.gtin).get_imagedata(), content_type="image/png"
       )

Because the view returns an ordinary image response, Django's normal caching
decorators work directly -- for example ``@cache_control(max_age=...)``, or
an ``@etag`` decorator paired with ``ConditionalGetMiddleware`` if the barcode
is requested frequently.

.. tip::

   Run it straight from the repo (:example:`django_serve_barcode`), then open
   http://127.0.0.1:8000/product/1/barcode.png:

   .. code-block:: console

      $ uv run https://raw.githubusercontent.com/mmulqueen/pyStrich/main/examples/django_serve_barcode/django_serve_barcode.py

.. seealso::

   :doc:`web-barcode-dataurl`
      Inline the symbol in a template instead of serving it from its own URL.

   :doc:`../printing`
      Sizing rules, if the served image is destined for paper.
