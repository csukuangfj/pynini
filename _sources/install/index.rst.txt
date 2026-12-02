Installation
============

You can use the following methods to install `pynini`_ on Windows
(Win64/Win32/ARM64), Linux (x86_64/aarch64), and macOS
(x86_64/arm64/universal2).

``Python >= 3.8`` is known to work.

.. toctree::
   :maxdepth: 2

   wheels

Prebuilt wheels
---------------

Pre-compiled wheels are hosted on `Hugging Face <pynini wheels>`_ and
indexed on a `wheel page <prebuilt wheels_>`_ that you can pass directly to
``pip``:

.. code-block:: bash

   pip install pynini -f https://csukuangfj.github.io/pynini/cpu.html

This installs the newest wheel that matches your Python version and
platform. To see all available wheels — including older versions — check
the :doc:`wheels` page or the
`Hugging Face repo <pynini wheels>`_.

If you prefer a specific version, download the matching ``.whl`` from the
version directory on Hugging Face and install it directly:

.. code-block:: bash

   # Example: Python 3.12 on Apple silicon
   pip install https://huggingface.co/csukuangfj/pynini/resolve/main/v2.1.7/pynini-2.1.7-cp312-cp312-macosx_11_0_arm64.whl

The wheels are self-contained: OpenFst is statically linked into the
extension modules, so nothing else needs to be installed.

To uninstall `pynini`_, use:

.. code-block:: bash

   pip uninstall pynini

From source
-----------

Building from source needs a C++17 compiler and ``CMake >= 3.13``. The
build downloads and statically links OpenFst automatically.

.. code-block:: bash

   git clone https://github.com/csukuangfj/pynini
   cd pynini
   python3 -m pip install --verbose .

Useful environment variables:

- ``OPENFST_SOURCE_DIR``: build against a local OpenFst source tree
  instead of downloading it.
- ``OPENFST_ROOT``: use a prebuilt OpenFst install (static libraries
  required).
- ``PYNINI_CMAKE_ARGS``: extra arguments for the OpenFst CMake configure,
  e.g. ``-A Win32``.

Check the installation
----------------------

To check that `pynini`_ was installed successfully, use:

.. code-block:: bash

   python3 -c "import pynini; print(pynini.string_map([('hello', 'world')]).string())"

It should print ``world``.
