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

The implementation tries to follow release R22-11. However, the generated ARXML validates against all versions listed below.
When calling `write_documents`, use the `schema_version` parameter to select desired version (integer with value 48-51).

* 48 (R19-11, Classic AUTOSAR 4.5)
* 49 (R20-11, Classic AUTOSAR 4.6)
* 50 (R21-11, Classic AUTOSAR 4.7)
* 51 (R22-11, Classic AUTOSAR 4.8)

Only Clasic AUTOSAR will be supported.

## Supported XML elements

For currently supported XML elements, see the [XML Index](https://github.com/cogu/autosar/wiki/XML-Index).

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

Some elements are quite complicated to create manually. Instead of using the constructor method, some classes offers one or several convenience-methods with names
beginning with either `make_` or `create_`. Exploring these methods is highly recomended.

List of convenience-methods:

* `MultiLanguageOverviewParagraph.make`
* `Computation.make_value_table`
* `Computation.make_rational`
* `DataConstraint.make_physical`
* `DataConstraint.make_internal`
* `ValueSpecification.make_value_with_check`
* `ValueSpecification.make_value`
* `ConstantSpecification.make_constant`
* `ModeDeclarationGroup.create_mode_declaration`
* `SenderReceiverInterface.create_data_element`
* `SenderReceiverInterface.create_invalidation_policy`
* `NvDataInterface.create_data_element`
* `ParameterInterface.create_parameter`
* `ClientServerOperation.create_argument`
* `ClientServerOperation.create_in_argument`
* `ClientServerOperation.create_inout_argument`
* `ClientServerOperation.create_out_argument`
* `ClientServerOperation.create_possible_error_ref`
* `ClientServerInterface.create_operation`
* `ClientServerInterface.create_possible_error`
* `ModeSwitchInterface.create_mode_group`
* `ProvidePortComSpec.make_from_port_interface`
* `ProvidePortComSpec.make_non_queued_sender_com_spec`
* `RequirePortComSpec.make_from_port_interface`
* `RequirePortComSpec.make_non_queued_receiver_com_spec`
* `SwComponentType.create_p_port`
* `SwComponentType.create_provide_port`
* `SwComponentType.create_r_port`
* `SwComponentType.create_require_port`
* `SwComponentType.create_pr_port`
* `AtomicSoftwareComponentType.create_internal_behavior`
* `CompositionSwComponentType.create_component_prototype`
* `CompositionSwComponentType.create_connector`
* `VariableAccess.make_from_port`
* `VariableAccess.make_from_port_with_args`
* `ExternalTriggeringPointIdent.make_with_args`
* `ModeAccessPointIdent.make_with_args`
* `RunnableEntity.create_port_access`
* `RunnableEntity.create_internal_triggering_point`
* `DataReceiveErrorEvent.make`
* `DataReceivedEvent.make`
* `ExternalTriggerOccurredEvent.make`
* `OperationInvokedEvent.make`
* `SwcModeManagerErrorEvent.make`
* `SwcModeSwitchEvent.make`
* `InternalBehavior.create_constant_memory`
* `InternalBehavior.create_exclusive_area`
* `SwcInternalBehavior.create_runnable`
* `SwcInternalBehavior.create_background_event`
* `SwcInternalBehavior.create_data_receive_error_event`
* `SwcInternalBehavior.create_data_received_event`
* `SwcInternalBehavior.create_data_send_completed_event`
* `SwcInternalBehavior.create_data_write_completed_event`
* `SwcInternalBehavior.create_init_event`
* `SwcInternalBehavior.create_operation_invoked_event`
* `SwcInternalBehavior.create_swc_mode_manager_error_event`
* `SwcInternalBehavior.create_swc_mode_mode_switch_event`
* `SwcInternalBehavior.create_timing_event`
* `SwcInternalBehavior.create_external_trigger_event`
* `SwcInternalBehavior.create_internal_trigger_event`
* `SwcInternalBehavior.create_port_api_options`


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

**v0.5.13:** AUTOSAR R23-11 support

* Add AUTOSAR R23-11 (`00052`) schema and spec support.

**v0.6.0:** Stable version, publish to PyPI.

**v0.7.0:** RTE generator

* RTE generator

**v0.8.0:** Stable version, publish to PyPI.

**v0.9.0:** System description

* System description support

**v1.0.0:** Stable version, publish to PyPI.
