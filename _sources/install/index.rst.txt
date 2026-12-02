Installation
============

Install `pynini`_ on Windows (Win64/Win32/ARM64), Linux (x86_64/aarch64),
and macOS (x86_64/arm64/universal2) with:

.. code-block:: bash

   pip install pynini -f https://csukuangfj.github.io/pynini/download.html

This downloads the newest wheel that matches your Python version and
platform. Nothing else needs to be installed — OpenFst is statically
linked into the wheels. ``Python >= 3.8`` is known to work.

Finding pre-built wheels
------------------------

To see all pre-built wheels, visit:

https://csukuangfj.github.io/pynini/download.html

That page lists every wheel with a direct download link, grouped so you
can find the one matching your operating system and Python version. The
same catalog is available on the :doc:`wheels` page and in the
`Hugging Face repo <pynini wheels>`_.

To install a specific version, download the matching ``.whl`` — from the
page above or from the version directory on Hugging Face — and install
it directly:

.. code-block:: bash

   # Example: Python 3.12 on Linux x86_64
   pip install https://huggingface.co/csukuangfj/pynini/resolve/main/v2.1.7/pynini-2.1.7-cp312-cp312-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl

To uninstall `pynini`_, use:

.. code-block:: bash

   pip uninstall pynini

Check the installation
----------------------

To check that `pynini`_ was installed successfully, use:

.. code-block:: bash

   python3 -c "import pynini; print(pynini.string_map([('hello', 'world')]).string())"

It should print ``world``.
