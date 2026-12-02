# Documentation

Sphinx documentation for pynini, built and deployed to
<https://csukuangfj.github.io/pynini/> by
[build-doc.yml](../.github/workflows/build-doc.yml).

## Local build

```bash
cd docs
python3 -m pip install -r requirements.txt

# Optional: refresh the prebuilt-wheel pages from Hugging Face
python3 -m pip install huggingface_hub
python3 ../.github/scripts/generate_wheel_pages.py

make html
```

The output is in `build/html/`.

## Pages

- `source/install/index.rst` — installation (prebuilt wheels + from source)
- `source/install/wheels.rst` — generated wheel catalog
- `source/download.html` — generated `pip install -f` index of all wheels
