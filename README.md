![Python package](https://github.com/cogu/autosar/actions/workflows/python-package.yml/badge.svg)

# Python AUTOSAR v0.5

A set of Python modules for working with [AUTOSAR](https://www.autosar.org/) XML files.

The primary use case is to enable Python to generate ARXML files for import in other (commercial) AUTOSAR toolchains.
It also has some support for parsing AUTOSAR XML files.

**Important notes:**

1. Python AUTOSAR v0.5+ uses a new API and is incompatible with the v0.4 API.
2. For Python AUTOSAR v0.4, see the [v0.4 maintenance branch](https://github.com/cogu/autosar/tree/maintenance/0.4).

## Documentation

Full documentation, guides, and API reference are available at **[autosar.readthedocs.io](https://autosar.readthedocs.io/en/latest/)**.

For legacy v0.4 documentation, see **[autosar.readthedocs.io/en/v0.4.0](https://autosar.readthedocs.io/en/v0.4.0/)**.

## Compatibility & Versioning with `py-apx`

`autosar` versions align directly with the [py-apx](https://github.com/cogu/py-apx) package:

| `autosar` Version | `py-apx` Version | Status | Notes |
| :--- | :--- | :--- | :--- |
| **v0.4.x** | **v0.4.x** | Maintenance | Legacy API compatibility maintained on the respective `maintenance/0.4` branches. |
| **v0.5.x** | **v0.5.x** | In Development | Modernized API redesign & architecture refactoring. |
| **v0.6.x** | **v0.6.x** | Planned | Stable modernized release with full `py-apx` v0.6.x compatibility, published to PyPI. |

## Major design changes

AUTOSAR v0.5 has been rewritten and modernized.

**Key features:**

* New class hierachy
  * Follows the structure of the AUTOSAR XML schema where possible.
* Snake-case naming of variables and methods (Follows PEP8 standard).
* Modern type hinting (requires Python 3.11 or later).
* Python Enum classes for enumeration types.
* Improved XML reading and writing using lxml.
* Linting support
  * Source code is checked with both Pylint and flake8.
* New unit test suite
  * More comprehensive unit tests for XML elements.
  * Much faster to run as it uses the new XML reader and writer.

## Supported AUTOSAR versions

The implementation tries to follow release R23-11. However, the generated ARXML validates against all versions listed below.
When calling `write_documents`, use the `schema_version` parameter to select desired version (integer with value 48-52).

* 48 (R19-11, Classic AUTOSAR 4.5)
* 49 (R20-11, Classic AUTOSAR 4.6)
* 50 (R21-11, Classic AUTOSAR 4.7)
* 51 (R22-11, Classic AUTOSAR 4.8)
* 52 (R23-11, Classic AUTOSAR 4.9)

Only Clasic AUTOSAR will be supported.

## Supported XML elements

For currently supported XML elements, see the [XML Element Index](https://autosar.readthedocs.io/en/latest/xml_index.html).

If you can't find it in the index it's not implemented.

## Usage

```python
import autosar.xml
import autosar.xml.element as ar_element


workspace = autosar.xml.Workspace()
workspace.create_package_map({"ApplicationDataTypes": "DataTypes/ApplicationDataTypes",
                              "DataConstrs": "DataTypes/DataConstrs"})
data_constraint = ar_element.DataConstraint.make_internal("uint8_ADT_DataConstr", 0, 255)
workspace.add_element("DataConstrs", data_constraint)
sw_data_def_props = ar_element.SwDataDefPropsConditional(data_constraint_ref=data_constraint.ref())
data_type = ar_element.ApplicationPrimitiveDataType("uint8_ADT",
                                                    category="VALUE",
                                                    sw_data_def_props=sw_data_def_props)
workspace.add_element("ApplicationDataTypes", data_type)
workspace.create_document("datatypes.arxml", packages="/DataTypes")
workspace.write_documents()
```

## Requirements

* Python 3.11+
* lxml
* [cfile](https://github.com/cogu/cfile) v0.5.2+

## Installation

Manual install required as this version is not yet available on PyPI.

### Preparation

Download a compressed source package from GitHub or clone this repo to a local directory.

### Installation steps for virtual environment

Start bash (Linux) or PowerShell (Windows).

#### Create virtual environment

```bash
python -m venv .venv
```

#### Activate virtual environment

On Windows run:

```powershell
.\.venv\Scripts\activate
```

On Linux run:

```bash
source .venv/bin/activate
```

#### Upgrade toolchain

Once virtual environment is active run:

```bash
python -m pip install --upgrade pip setuptools
python -m pip install -r requirements.txt
```

#### Installing the Python module

Your current directory must be either where you unzipped the source package or where you cloned the git repo.

For standard install (users):

```bash
pip install .
```

For an editable install with linting and packaging tools:

```bash
python -m pip install --editable ".[dev]"
```

### XML Workspace API

The `autosar.xml.Workspace` class offers two slightly different APIs for creating packages and elements. The main difference between them is the usage of namespaces.

#### Simple API methods

For small projects, use the simple API.

Methods in the simple API:

* Workspace.create_package_map
* Workspace.add_element
* Workspace.find_element
* Workspace.get_package

For more information, see the [Getting Started Guide](docs/guide/getting_started.rst).

#### Advanced API - Requires namespaces

The advanced API is recomended for larger projects. It requires you to write custom template classes in addition to creating namespaces.

Methods in the advanced API:

* Workspace.create_namespace
* Workspace.get_package_ref_by_role
* Workspace.apply
* Workspace.load_config

It can be quite powerful when used the right way but requires some setting up.

There's no user guide yet. See the files under [examples/demo_system](examples/demo_system/) for reference.

#### Common methods

A number of methods are common for both APIs. For the advanced API you can skip most of them and instead use config files (.toml) to let the
`Workspace` class handle both package and document creation automatically.

Common methods:

* Workspace.set_document_root
* Workspace.create_document
* Workspace.create_document_mapping
* Workspace.write_documents

### Creating XML elements

The module `autosar.xml.element` contains all supported elements that you can add to a package. Most often you simply call the constructor for an object you want to create and then add it to a package.

For shortcuts to construct elements, add children, and wire up references, see the
[XML Element Convenience Methods guide](https://autosar.readthedocs.io/en/latest/guide/convenience_methods.html).


## Python Module Hierachy

### autosar.xml

Packages for handling AUTOSAR XML (ARXML).

### autosar.model

Implementation model, an intermediate model between XML and RTE generation.

### autosar.generator

RTE generators. Right now it only has a generator for the RTE type header.
This part is in early stages of development and is probably not very useful.

## Development Roadmap

Below is a rough roadmap of planned releases.

**v0.5.0:** Data types

**v0.5.1:** Value specifications and constants

**v0.5.2:** Port interfaces

**v0.5.3:** Components and ports

**v0.5.4:** SwcInternalBehavior - basics

* Runnables
* Events

**v0.5.5** SwcInternalBehavior - advanced

* Data type mapping references
* Exclusive areas
* Port access
* Port-API options

**v0.5.6** Add some missing elements and functions that wasn't prioritized before.

**0.5.7** SwcInternalBehavior - improved

* Fully support the SwcInternalBehavior class.

**v0.5.8:** Fixes and refactoring

* Fix some early design mistakes.
* Standardize member naming rules across the classes.
* Attempt to break apart large Python files into smaller ones.

**v0.5.9:** Generator

* SWC RTE contract-phase generator
* Upgrade cfile dependency to v0.5.x

**v0.5.10:** Refactoring and improvements

* Migrate XML enumerations to `StrEnum` and simplify the template mechanism.

**v0.5.11:** Documentation

* Sphinx documentation, user guides, and API reference.

**v0.5.12:** ARXML reading & workspace loading improvements

* Direct multi-file ARXML loading into `Workspace` with preserved document metadata and built-in package/element traversal helpers.

**v0.5.13-v0.5.14:** Support functions for py-apx

* Add helper utilities needed for the downstream py-apx package.

**v0.5.15:** AUTOSAR R23-11 support

* Add AUTOSAR R23-11 (`00052`) schema and spec support.

**v0.6.0:** Stable version, publish to PyPI.

**v0.7.0:** RTE generator

* RTE generator

**v0.8.0:** Stable version, publish to PyPI.

**v0.9.0:** System description

* System description support

**v1.0.0:** Stable version, publish to PyPI.
