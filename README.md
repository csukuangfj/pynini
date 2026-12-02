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
pip install pynini -f https://csukuangfj.github.io/pynini/download.html --no-index
```

The wheels are self-contained: OpenFst is statically linked into the
extensions, so nothing else needs to be installed.

All available wheels are listed at
<https://csukuangfj.github.io/pynini/download.html>, and the documentation is
at <https://csukuangfj.github.io/pynini/>.

## Usage examples

### Map strings with a transducer

`pynini.string_map` compiles a table of input/output pairs into a weighted
transducer; `pynini.compose` (or the `@` operator) applies it to a string:

```python
import pynini

# Compile a table of pairs into a transducer.
cheese2country = pynini.string_map([
    ("Red Leicester", "England"),
    ("Tilsit", "Russia"),
    ("Caerphilly", "Wales"),
    ("Bel Paese", "Italy"),
]).optimize()

print(pynini.compose("Tilsit", cheese2country).string())
# => Russia

# A raw string is coerced to an acceptor; @ is composition.
print(("Caerphilly" @ cheese2country).string())
# => Wales

# Strings outside the domain map to nothing:
result = pynini.compose("Wisconsin Cheddar", cheese2country)
print(result.num_states() == 0)
# => True
```

### Build acceptors and transducers

`pynini.accep` compiles an acceptor, `pynini.cross` a transducer mapping one
string to another, and `union` / concatenation / `closure` build bigger
languages:

```python
import pynini

cheese = pynini.accep("cheese")
reply = pynini.accep("please")

# Cross product: "cheese" -> "please".
exchange = pynini.cross(cheese, reply).optimize()
print(exchange.string())
# => please

# Every string of a's and b's:
sigstar = pynini.union("a", "b").closure().optimize()
print(("abab" @ sigstar).string())
# => abab
```

### Context-dependent rewrite rules

`pynini.cdrewrite` compiles a context-dependent rewrite rule. The rule below
turns `b` into `a` when it occurs between two `b`'s (Bale & Reiss 2018,
*Phonology: A Formal Introduction*, section 11.1):

```python
import pynini
from pynini.lib import rewrite

sigstar = pynini.union("a", "b").closure().optimize()
tau = pynini.cross("b", "a")

rule = pynini.cdrewrite(tau, "b", "b", sigstar, direction="ltr").optimize()

print(rewrite.one_top_rewrite("abbbba", rule))
# => ababba
print(rewrite.one_top_rewrite("bbba", rule))
# => baba
print(rewrite.one_top_rewrite("abbabbba", rule))
# => abbababa
```

### A toy pluralizer

Transducers compose into larger rules — here a lexicon of nouns plus a rule
that appends `s`:

```python
import pynini
from pynini.lib import pynutil

noun = pynini.union("cat", "dog", "mouse")
plural = (noun + pynutil.insert("s")).optimize()

print(pynini.compose("cat", plural).string())
# => cats
print(pynini.compose("dog", plural).string())
# => dogs
```

### Read and write FST archives (FARs)

A FAR file stores many FSTs under sorted keys:

```python
import pynini

with pynini.Far("my.far", "w", far_type="default") as far:
    # Keys must be added in sorted order.
    far["farewell"] = pynini.string_map([("bye", "goodbye")]).optimize()
    far["greeting"] = pynini.string_map([("hello", "world")]).optimize()

with pynini.Far("my.far", "r") as far:
    print(far["greeting"].string())
    # => world
    print(far["farewell"].string())
    # => goodbye
```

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
