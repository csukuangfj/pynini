"""Pynini helper library.

Also installs the historical flat name `_pywrapfst` into sys.modules: the
_pynini extension was compiled against the flat module name and does
`PyImport_ImportModule("_pywrapfst")` at init time, while the module now
lives at pywrapfst.lib._pywrapfst (like kaldifst.lib._kaldifst). This package
is always imported before _pynini, so the alias is in place by then.
"""

from __future__ import annotations

import sys

from pywrapfst.lib import _pywrapfst as _pywrapfst_module

sys.modules.setdefault("_pywrapfst", _pywrapfst_module)
