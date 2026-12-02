# pynini

This repository provides pre-built wheels of `pynini`.

For the original README and full documentation of the library, please see
[README.md](https://github.com/kylebgorman/pynini/blob/master/README.md) in the
original repository.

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
