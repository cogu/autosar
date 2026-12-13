# Backlog

Planned features, refactoring, and milestones leading up to `autosar v0.6.0` (aligned with the `cfile` / `py-apx` / `c-apx` `v0.6.0` toolchain release).

---

## v0.5.10 — Refactoring and API Improvements

### 1. Migrate XML Enumerations to `StrEnum` (Completed)

Replace the ~1,000+ lines of hand-maintained `xml_to_enum_map` and `enum_to_xml_map` tables in `src/autosar/xml/enumeration.py` with Python 3.11+ `StrEnum` classes:

* [x] Convert XML `Enum` classes in `autosar.xml.enumeration` to `StrEnum` with XML literal strings as values (following `BaseTypeEncoding` and preserving custom Python names such as `ByteOrder.BIG_ENDIAN = "MOST-SIGNIFICANT-BYTE-FIRST"`).
* [x] Handle legacy/alternate XML aliases cleanly via `_missing_` (e.g., `CalibrationAxisCategory` accepting both `COM_AXIS` and `COM-AXIS`).
* [x] Keep schema-version validation lightweight for the rare version-restricted enum values (e.g., `ArrayImplPolicy`), ready for future schema versions (R23-11+).
* [x] Remove positional integer-indexed `enum_to_xml_map` lists so sorting or adding members (such as `IdentifiableSubTypes`) can never silently shift indices.
* [x] Update `xml_to_enum` and `src/autosar/xml/reader.py` to return concrete enum types instead of generic `Enum`, resolving the related `pyright` type errors in `reader.py`.
* [x] Verify full round-trip compatibility across all existing XML unit tests and `./validate_xml.sh`.

### 2. Template Mechanism Improvements (`autosar.xml.template`) (Completed)

Streamline `ElementTemplate` and bring the most ergonomic patterns from production `vap_template` workflows into the namespace-based architecture:

* [x] **Generic `ElementTemplate[T]`**: Parameterize `ElementTemplate` by its created `ARElement` type so `workspace.apply(tpl)` returns `T` directly with full IDE autocomplete and static type checking.
* [x] **Single-argument `create()` & on-demand dependencies**: Replace the 4-argument `create(package, workspace, dependencies, **kwargs)` signature with a single argument (`workspace`), resolving dependencies on demand via `workspace.apply(dep)` instead of maintaining duplicate `depends=[...]` lists and `deps[tpl.ref(ws)]` lookups.
* [x] **Default namespace**: Default `namespace_name` to `"Default"` to eliminate repetitive `NAMESPACE` boilerplate across model files.
* [x] **Eliminate the `append_to_package=False` footgun**: Provide component template base classes (`SwComponentTemplate`, `ApplicationSwcTemplate`, `CompositionSwcTemplate`) and `@swc_template` / `@composition_swc_template` decorators that create and attach the SWC to its package automatically before populating ports, behavior, and connectors.
* [x] **Reusable Port / Signal templates**: Add `PortTemplate` / `SignalTemplate` abstractions bundling port name, port interface, init value, and `com_spec` defaults into `.Send`/`.Receive` or `.Provide`/`.Require` helpers so large teams don't duplicate `com_spec` dicts across SWCs.
* [x] **Upgrade `examples/demo_system/`**: Refactor `examples/demo_system/model/` to showcase the improved template API while keeping both `arxml_export/` and `contract_phase/` outputs clean and validated.

---

## v0.5.11 — Documentation & Verification

* [ ] Write user guides for:
  * Advanced / Template API & namespaces
  * `autosar.model` (semantic type & component resolution for code generators and `py-apx`)
  * `ContractPhaseGenerator` (standalone vs. vendor BSW header modes, `GeneratorConfig`, CMake integration)
* [ ] Rebuild and verify documentation templates (`./build_docs.sh` / `python dev_utils/build_docs.py --check`).
* [ ] Compare generated contract-phase headers (`Rte_Type.h`, `Rte_<SWC>_Type.h`, `Rte_<SWC>.h`) against reference Vector DaVinci headers and address any compatibility gaps.

---

## v0.5.12 — AUTOSAR R23-11 Support

* [ ] Add `AUTOSAR_00052.xsd` (R23-11) to `doc/schema/` and `dev_utils/validate_xml.py`.
* [ ] Review R23-11 `SWS_RTE`, `SWS_PlatformTypes`, and `SWS_StandardTypes` deltas against `autosar.xml`, `autosar.model`, and `autosar.generator`.

---

## v0.6.0 — Stable Release (PyPI)

* [ ] Upgrade `cfile` dependency to stable `cfile>=0.6.0` on PyPI and remove the temporary git-tag install workaround in `.github/workflows/python-package.yml`.
* [ ] Run full verification pass (unit tests, `flake8`, `pylint`, `pyrefly`, `./validate_examples.sh`, `./validate_xml.sh`, CMake C99 builds).
* [ ] Finalize `CHANGELOG.md`, bump version to `0.6.0`, tag, and publish to PyPI.
