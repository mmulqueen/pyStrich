:og:description: Print a scannable Wi-Fi join QR code straight to the terminal with pyStrich so guests can connect by scanning without typing a password.

.. meta::
   :description: Print a scannable Wi-Fi join QR code straight to the terminal with pyStrich so guests can connect by scanning without typing a password.

Printing a Wi-Fi QR code to the terminal
========================================

:meth:`~pystrich.qrcode.QRCodeEncoder.get_terminal_art` renders a 2D symbol
using Unicode half-block characters so a phone can scan it directly off a
terminal screen. This is useful over SSH, inside containers or in CI logs where
opening an image viewer isn't practical.

Paired with :meth:`~pystrich.qrcode.QRCodeData.wifi_network`, it prints a
``WIFI:`` QR code that guests can scan to join a network without typing the
password:

.. literalinclude:: ../../examples/terminal_art/terminal_art.py
   :language: python
   :caption: examples/terminal_art/terminal_art.py

Which produces:

.. literalinclude:: ../examples/qrcode-wifi-terminal.txt
   :language: text
   :class: terminal-art

The preview above uses ``ansi_bg=False`` so it renders without ANSI escape
sequences in static HTML.
The default, ``ansi_bg=True``, emits the same Unicode half-block characters
wrapped in ANSI escape codes that force a white background and black
foreground, so the symbol scans on dark-themed terminals too. Only pass
``ansi_bg=False`` if you know the terminal has a light background (or you're
capturing plain text without ANSI escapes).

Make sure the terminal window is wide enough to avoid line wrapping. Because
half-block packing puts two matrix rows into each character and one module
into each column, a QR code needs its module width plus 8 columns for the
four-module quiet zone on each side -- 41 columns for this Version 4 Wi-Fi
symbol (37 for Version 3). If the window is narrower than that, wrapped rows
will make the symbol unreadable.

.. tip::

   Run it straight from the repo (:example:`terminal_art`):

   .. code-block:: console

      $ uv run https://raw.githubusercontent.com/mmulqueen/pyStrich/main/examples/terminal_art/terminal_art.py

.. seealso::

   :doc:`../cli`
      ``pystrich`` prints terminal art directly from the shell.

   :doc:`../qrcode`
      Capacity, error-correction levels and encoding options.
