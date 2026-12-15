## Prerequisites

The documentation toolchain requires **Python 3.11+** and **Sphinx** with the **Furo** theme.

## Python Environment Setup

### Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements-dev.txt
```

## Building the Documentation

### Single Build

Build the HTML documentation once (from inside the `docs/` directory):

```bash
python -m sphinx -b html . _build/html
```

Or run a strict build (treating warnings as errors) from the repository root:

```bash
python -m sphinx -W -b html docs docs/_build/html
```

### Live Reload Preview (Development)

To rebuild automatically when documentation files change and preview the site with live reload, run:

```bash
sphinx-autobuild . _build/html
```

The preview server is available at <http://127.0.0.1:8000> by default. Stop it with `Ctrl+C`.

## Updating the XML Element Index

From the repository root, using a Git checkout with the release tags available, run:

```bash
python docs/generate_xml_index.py
```

Commit the regenerated [`xml_index.md`](xml_index.md) when XML tag mappings change. The generator
scans element docstrings and uses Git tags to find the first release containing each class;
classes not found in any release are marked `unreleased`. When preparing a release, use
`--unreleased-version vX.Y.Z` to label these classes with the upcoming version.
Sphinx builds the checked-in page without running the generator.
