# Development Utilities (`dev_utils`)

This directory contains developer tooling and utility scripts for developing, exploring AUTOSAR XML schemas, validating XML, and maintaining documentation in the `autosar` codebase.

---

## Tool Overview

| Script | Purpose | Wrapper Script |
|---|---|---|
| [`diff_schema.py`](diff_schema.py) | Scoped XSD diff between two AUTOSAR schema revisions across implemented types, groups, and enums. | — |
| [`explore_subelement.py`](explore_subelement.py) | Schema inspection, child element analysis, and dependency tree explorer. | — |
| [`refresh_implementation.py`](refresh_implementation.py) | AST scanner that indexes implemented classes and enums into `.implementation_cache.json`. | — |
| [`inspect_tags.py`](inspect_tags.py) | Reports XML tag mappings and the Git release tags scanned. | — |
| [`validate_xml.py`](validate_xml.py) | Multi-schema XSD validator (`00048`–`00052`) using `lxml` and `references/schema/`. | `validate_xml.cmd`, `validate_xml.sh` |

---

## 1. Schema Explorer: `explore_subelement.py`

Inspects AUTOSAR XSD schemas ([`references/schema/AUTOSAR_00052.xsd`](../references/schema/AUTOSAR_00052.xsd)) to analyze element structures, wrapper hierarchies, cardinality, and implementation wiring status.

### Usage
```bash
# Explore child elements and inherited groups of a complexType or group
python dev_utils/explore_subelement.py SWC-INTERNAL-BEHAVIOR

# Drill down into a specific child path or wrapper
python dev_utils/explore_subelement.py SWC-INTERNAL-BEHAVIOR/RUNNABLES

# Generate a recursive dependency tree with bottom-up implementation leaf order
python dev_utils/explore_subelement.py SWC-INTERNAL-BEHAVIOR/AR-TYPED-PER-INSTANCE-MEMORYS

# Limit search depth
python dev_utils/explore_subelement.py SWC-INTERNAL-BEHAVIOR/RUNNABLES -d 1

# Include variant handling / blueprint elements (omitted by default)
python dev_utils/explore_subelement.py SWC-INTERNAL-BEHAVIOR --include-ignored

# Include deprecated (removed/obsolete) elements (omitted by default)
python dev_utils/explore_subelement.py APPLICATION-ENDPOINT --include-deprecated
```

### Deprecation & Status Handling (`atp.Status`)
- **`removed` / `obsolete`**: Filtered out and marked `[REMOVED]` / `[OBSOLETE]` (or `[NOT SUPPORTED: Removed/Obsolete]`) to prevent implementing obsolete elements.
- **`draft` / `candidate`**: Tagged clearly as `[DRAFT]` / `[CANDIDATE]` across child listings, dependency trees, bottom-up order, and implementation summaries.


---

## 2. Implementation Cache Builder: `refresh_implementation.py`

Uses Python's AST parser to scan the modules in [`src/autosar/xml/element/`](../src/autosar/xml/element/) and [`src/autosar/xml/enumeration.py`](../src/autosar/xml/enumeration.py), extracting docstring mappings (`Complex type AR:...`, `group AR:...`, `Tag Variants:...`) and constructor parameter wiring.

Saves cache to `dev_utils/.implementation_cache.json` (gitignored).

### Usage
```bash
python dev_utils/refresh_implementation.py
```

---

## 3. XML Schema Validator: `validate_xml.py`

Validates generated `*.arxml` files across all target schemas in [`references/schema/`](../references/schema) (`00048` / R19-11 through `00052` / R23-11) using Python's `lxml` bindings.

- **Silent on success** (exit code `0`).
- **Detailed errors on failure** (exit code `1`, compiler-style `file:line:col` error format).
- **Directory Exception Rules** (e.g. automatically skips `00048`/`00049` for `examples/xml/component` where `<CAN-ENTERS>` requires `00050`+).

### Usage
```bash
# Validate default directories (examples/xml and examples/demo_system/arxml_export/output) silently
validate_xml.cmd               # Windows
./validate_xml.sh              # Linux

# Verbose output with full summary
validate_xml.cmd -v

# Validate all ARXML files under examples/
validate_xml.cmd --all -v

# Target specific schema versions
python dev_utils/validate_xml.py examples/xml/port -s 48,52
```

---

## 4. Scoped Schema Diff: `diff_schema.py`

Compares two AUTOSAR XSD schemas (default `00051` / R22-11 -> `00052` / R23-11) specifically across the complex types, groups, enumerations, and reference subtype enums implemented in `autosar.xml`.

### Usage
```bash
# Diff R22-11 (00051) -> R23-11 (00052) using Classic Platform filter
python dev_utils/diff_schema.py --refresh

# Compare arbitrary schema versions
python dev_utils/diff_schema.py --old 00050 --new 00052
```

---

## 5. XML Tag Diagnostics: `inspect_tags.py`

```bash
python dev_utils/refresh_implementation.py
python dev_utils/inspect_tags.py
```

See [Updating the XML Element Index](../docs/README.md#updating-the-xml-element-index) to regenerate
the public documentation page.
