# Test and verification

Use the virtual environment in .venv for running all commands.

Running unit tests:

```bash
python -m unittest discover -v -s tests -p 'test_*.py'
```

Checking changes with flake:

```bash
flake8 --max-line-length=120 --extend-ignore=D107,D200,D205,D400,D401 src
flake8 --max-line-length=120 --extend-ignore=D101,D102,D107,D200,D205,D400,D401,E402 tests
flake8 --max-line-length=120 --extend-ignore=D107,D200,D205,D400,D401 examples
flake8 --max-line-length=120 --extend-ignore=D107,D200,D205,D400,D401 dev_utils
```

Running pylint:

```bash
pylint src
```

Running type checks (Pyrefly):

```bash
./run_pyrefly.sh
```

Validating examples:

```bash
./validate_examples.sh
```

Validating XML:

```bash
./validate_xml.sh
```

## Changelog

Keep the `[Unreleased]` section in `CHANGELOG.md` updated whenever user-facing features, API changes, or bug fixes are implemented.

## Updating enumeration.py

The entries of the enum IdentifiableSubTypes should be kept sorted.


## AUTOSAR Specifications

Official AUTOSAR Specifications are found here: ../../Documents/specs/autosar/released

## About versions

`autosar` uses odd/even minor versioning:

* **Even minor versions** (`0.4.x`, `0.6.x`, `0.8.x`, ...) are **stable tracks**, published to PyPI
  and updated only when patches are needed.
* **Odd minor versions** (`0.3.x`, `0.5.x`, `0.7.x`, ...) are **development tracks**, where active
  feature work happens leading toward the next stable release. Development tracks may introduce
  breaking API changes at any time and are **not** uploaded to PyPI.

* `autosar v0.5.x` is the active development track on `master`, leading toward stable `v0.6.0`.
  Planned work is tracked in [BACKLOG.md](BACKLOG.md).
* `autosar v0.4.x` (the `maintenance/0.4` branch) is the current stable release on PyPI and is only
  updated if patches are needed.
