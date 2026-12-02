# pynini

This repository provides pre-built wheels of `pynini`.

For the original README and full documentation of the library, please see
[README.md](https://github.com/kylebgorman/pynini/blob/master/README.md) in the
original repository.

Note that the original repository publishes pre-built wheels to
[PyPI](https://pypi.org/project/pynini/) for **Linux x86_64** and
**Python 3.9–3.15 only** — on anything else, `pip install pynini` falls back to
a slow build from source. This repository provides more: pre-built wheels for
Linux, macOS, and Windows on both x86 and ARM CPUs, for **Python 3.8–3.15**.

## Supported platforms

| CPU             | Linux | macOS | Windows |
|-----------------|-------|-------|---------|
| x86_64          | ✔️    | ✔️    | ✔️      |
| x86 (32-bit)    |       |       | ✔️      |
| arm64           | ✔️    | ✔️    | ✔️      |
| universal2      |       | ✔️    |         |

## Supported Python versions

| Python | Linux | macOS | Windows |
|--------|-------|-------|---------|
| 3.8    | ✔️    | ✔️    | ✔️      |
| 3.9    | ✔️    | ✔️    | ✔️      |
| 3.10   | ✔️    | ✔️    | ✔️      |
| 3.11   | ✔️    | ✔️    | ✔️      |
| 3.12   | ✔️    | ✔️    | ✔️      |
| 3.13   | ✔️    | ✔️    | ✔️      |
| 3.14   | ✔️    | ✔️    | ✔️      |
| 3.15   | ✔️    | ✔️    | ✔️      |

Windows ARM64 wheels are provided for Python 3.11 and later.

## Installation

Install the pre-built wheel with:

```bash
pip install pynini -f https://csukuangfj.github.io/pynini/download.html
```

The wheels are self-contained: OpenFst is statically linked into the
extensions, so nothing else needs to be installed.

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
