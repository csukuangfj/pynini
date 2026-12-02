#!/usr/bin/env python3
"""Generates HTML/RST pages listing the prebuilt pynini wheels.

Follows the scheme of icefall-models/k2's update-cpu-html.py: the wheels
are listed on the Hugging Face repo csukuangfj/pynini under v<version>/
directories and this script produces:

1. docs/source/download.html -- a flat page of anchor links that pip accepts
   directly:

       pip install pynini -f https://csukuangfj.github.io/pynini/download.html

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
    """Sorts by version (newest first), OS, then Python version."""
    name = path.rsplit("/", 1)[-1]
    version = (0,)
    if path.startswith("v") and "/" in path:
        version = tuple(int(x) for x in re.findall(r"\d+", path[1:].split("/", 1)[0]))
    # pynini-2.1.7-cp312-cp312-macosx_11_0_arm64.whl
    m = re.match(r"pynini-[^-]+-(cp\d+)-[^-]+-(.+)\.whl", name)
    py = int(re.findall(r"\d+", m.group(1))[0]) if m else 0
    platform = m.group(2) if m else name
    if platform.startswith(("linux", "manylinux", "musllinux")):
        os_order = 0
    elif platform.startswith("macosx"):
        os_order = 1
    else:
        os_order = 2
    return (
        tuple(-x for x in version),  # newest version first
        os_order,                    # Linux, macOS, Windows
        py,                          # 3.8 ... 3.15
        platform,                    # group by CPU within the above
    )


def generate_download_html(wheels) -> str:
    """Generates the pip-compatible index page (same format as k2)."""
    lines = []
    for w in sorted(wheels, key=wheel_sort_key):
        name = w.rsplit("/", 1)[-1]
        url = BASE_URL + w
        lines.append(f'<a href="{url}">{name}</a><br/>')
    return "\n".join(lines) + "\n"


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

    return 0


if __name__ == "__main__":
    sys.exit(main())
