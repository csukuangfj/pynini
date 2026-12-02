# pynini

This repository provides pre-built wheels of `pynini`.

For the original README and full documentation of the library, please see
[README.md](https://github.com/kylebgorman/pynini/blob/master/README.md) in the
original repository.

Note that the original repository publishes pre-built wheels to
[PyPI](https://pypi.org/project/pynini/) for **Linux x86_64 only** — on any
other platform, `pip install pynini` falls back to a slow build from source.
This repository provides more: pre-built wheels for Linux, macOS, and Windows
on both x86 and ARM CPUs.

## Installation

Install the pre-built wheel with:

```bash
pip install pynini -f https://csukuangfj.github.io/pynini/download.html
```

The wheels are self-contained (OpenFst is statically linked) and support
Linux, macOS, and Windows for various CPUs:

| OS      | CPU                          |
|---------|------------------------------|
| Linux   | x86_64, aarch64              |
| macOS   | x86_64, arm64 (incl. universal2) |
| Windows | x64, x86 (Win32), ARM64      |

`Python >= 3.8` is known to work (CPython 3.8 to 3.15 wheels are provided).

All available wheels are listed at
<https://csukuangfj.github.io/pynini/download.html>, and the documentation is
at <https://csukuangfj.github.io/pynini/>.

## Build the wheels yourself

Everything is open source. The GitHub Actions workflows that build these
wheels live in [.github/workflows](.github/workflows):

- `build-wheels-linux.yaml`, `build-wheels-aarch64.yaml`
- `build-wheels-macos.yaml` (x86_64, arm64, universal2)
- `build-wheels-win64.yaml`, `build-wheels-win32.yaml`, `build-wheels-win-arm64.yaml`

Fork this repository and run them to build the wheels yourself: each workflow
compiles OpenFst statically into the extensions, runs the unit tests on every
built wheel, and uploads the results — no extra toolchain setup is needed
beyond what the workflows already install.
