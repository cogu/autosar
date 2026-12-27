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

Official AUTOSAR Spefications are found here: ../../Documents/specs/autosar/released