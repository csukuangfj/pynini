#!/usr/bin/env python3
"""Generates HTML/RST pages listing the prebuilt pynini wheels.

Follows the scheme of icefall-models/k2's update-cpu-html.py: the wheels
are listed on the Hugging Face repo csukuangfj/pynini under v<version>/
directories and this script produces:

1. docs/source/download.html -- a flat page of anchor links that pip accepts
   directly:

       pip install pynini -f https://csukuangfj.github.io/pynini/download.html

2. docs/source/install/wheels.rst -- the same catalog grouped by platform
   for the Sphinx docs.

The script lives in this repository (unlike k2, whose generators live in
the Hugging Face repo) and is invoked from .github/workflows/build-doc.yml.
"""

import argparse
import re
import sys
from pathlib import Path

HF_REPO = "csukuangfj/pynini"
BASE_URL = f"https://huggingface.co/{HF_REPO}/resolve/main/"

REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def list_wheels():
    """Returns the wheel paths (e.g. v2.1.7/pynini-...whl) on Hugging Face."""
    from huggingface_hub import list_repo_files

    files = list_repo_files(HF_REPO, repo_type="model")
    wheels = [f for f in files if f.endswith(".whl")]
    if not wheels:
        raise RuntimeError(f"No wheels found in Hugging Face repo {HF_REPO}")
    return wheels


def wheel_sort_key(path: str):
    """Sorts by version (newest first), platform, then Python tag."""
    name = path.rsplit("/", 1)[-1]
    version = "0.0.0"
    if path.startswith("v") and "/" in path:
        version = path[1:].split("/", 1)[0]
    # pynini-2.1.7-cp312-cp312-macosx_11_0_arm64.whl
    m = re.match(r"pynini-[^-]+-(cp\d+)-[^-]+-(.+)\.whl", name)
    py_tag = m.group(1) if m else ""
    platform = m.group(2) if m else name
    platform_order = {"linux": 0, "manylinux": 0, "musllinux": 0,
                      "macosx": 1, "win": 2}
    order = 3
    for key, value in platform_order.items():
        if platform.startswith(key):
            order = value
            break
    return (
        tuple(int(x) for x in re.findall(r"\d+", version)),
        order,
        platform,
        tuple(-int(x) for x in re.findall(r"\d+", py_tag)),
    )


def platform_of(name: str) -> str:
    if "macosx" in name:
        return "macOS"
    if "win" in name:
        return "Windows"
    return "Linux"


def generate_download_html(wheels) -> str:
    """Generates the pip-compatible index page (same format as k2)."""
    lines = []
    for w in sorted(wheels, key=wheel_sort_key, reverse=True):
        name = w.rsplit("/", 1)[-1]
        url = BASE_URL + w
        lines.append(f'<a href="{url}">{name}</a><br/>')
    return "\n".join(lines) + "\n"


def generate_wheels_rst(wheels) -> str:
    """Generates the Sphinx page listing every wheel by platform."""
    s = """Prebuilt wheels
===============

This page lists the pre-compiled ``pynini`` wheels hosted on
`Hugging Face <pynini wheels>`_.

Install any of them with:

.. code-block:: bash

   pip install pynini -f https://csukuangfj.github.io/pynini/download.html

"""
    sorted_wheels = sorted(wheels, key=wheel_sort_key, reverse=True)
    by_platform = {}
    for w in sorted_wheels:
        name = w.rsplit("/", 1)[-1]
        by_platform.setdefault(platform_of(name), []).append((name, BASE_URL + w))

    for platform in ("Linux", "macOS", "Windows"):
        entries = by_platform.get(platform, [])
        if not entries:
            continue
        s += platform + "\n"
        s += "-" * len(platform) + "\n\n"
        for name, url in entries:
            s += f"`{name} <{url}>`_\n\n"
    return s


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo-root",
        default=str(REPO_ROOT),
        help="Root of the pynini checkout (default: inferred from __file__)",
    )
    args = parser.parse_args()
    root = Path(args.repo_root)

    wheels = list_wheels()
    print(f"Found {len(wheels)} wheels in {HF_REPO}")

    download_html = root / "docs" / "source" / "download.html"
    download_html.write_text(generate_download_html(wheels), encoding="utf8")
    print(f"Wrote {download_html}")

    wheels_rst = root / "docs" / "source" / "install" / "wheels.rst"
    wheels_rst.write_text(generate_wheels_rst(wheels), encoding="utf8")
    print(f"Wrote {wheels_rst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
