#!/usr/bin/env python3
"""Smoke test for an installed pynini wheel.

Exercises both extension modules (pynini pulls in pywrapfst), a few core FST
operations, and a FAR roundtrip. Run it from *outside* the source tree so the
installed package is used.
"""

import sys

import pywrapfst  # noqa: F401  (must work standalone too)
import pynini


def main() -> int:
    print(f"python: {sys.version}")
    print(f"pynini: {pynini.__version__}")
    print(f"pywrapfst: {pywrapfst.__file__}")
    print(f"pynini: {pynini.__file__}")

    # The extensions must live inside the packages' lib/ directories.
    from pywrapfst.lib import _pywrapfst
    from pynini.lib import _pynini

    print(f"_pywrapfst: {_pywrapfst.__file__}")
    print(f"_pynini: {_pynini.__file__}")

    # Tiny grammar: hello -> world, then compose and shortest path.
    hello = pynini.string_map([("hello", "world")]).optimize()
    result = pynini.compose(pynini.accep("hello"), hello).string()
    assert result == "world", result
    print("string_map/compose: ok")

    a = pynini.accep("abc")
    b = pynini.accep("abc")
    assert pynini.shortestpath((a @ b).optimize()).string() == "abc"
    print("compose/shortestpath: ok")

    # FAR roundtrip (exercises the FAR extension + FST type registration).
    import tempfile
    import os

    with tempfile.TemporaryDirectory() as d:
        far_path = os.path.join(d, "test.far")
        with pynini.Far(far_path, "w", far_type="default") as far:
            far["key"] = pynini.string_map([("x", "y")]).optimize()
        with pynini.Far(far_path, "r") as far:
            fst = far["key"]
            assert fst.string() == "y", fst.string()
    print("far roundtrip: ok")

    print("smoke test passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
