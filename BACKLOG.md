# Backlog

Planned features, refactoring, and milestones leading up to `autosar v0.6.0` (aligned with the `cfile` / `py-apx` / `c-apx` `v0.6.0` toolchain release).

---

## v0.5.13 — XML-Free Programmatic C99 Type Builders

* [x] Make `workspace` optional on `ImplementationModel` and add `ImplementationModel.c99()` / `register_c99_base_types()` for `<stdint.h>` and `<stdbool.h>` C99 base types.
* [x] Add `MemberSpec` and programmatic builders (`create_base_type`, `create_scalar_type`, `create_ref_type`, `create_array_type`, `create_record_type`, `add_record_member`, `create_union_type`, `create_pointer_type`) plus `get_ordered_implementation_types()`.
* [x] Support optional symbolic C array dimension expressions (`size_symbol` / `c_dimensions`) on `ArrayTypeElement` and `ArrayType`.

---

## v0.5.14 — Composite ValueSpecification Evaluation & SWC Helpers

* [x] Extend `autosar.model.value_evaluator` beyond `extract_scalar_value()` to recursively evaluate `ArrayValueSpecification`, `RecordValueSpecification`, string `TextValueSpecification` (distinguishing string literals from `TEXTTABLE` labels), `ApplicationValueSpecification`, and nested `ConstantReference` trees into native Python `int | float | bool | str | list | dict` values.
* [x] Allow passing optional explicit `data_type_mapping_refs` into `ComponentModel` for SWCs without an `SwcInternalBehavior` attaching a `DataTypeMappingSet`, and verify `CompuMethod` / `DataConstraint` metadata is cleanly accessible for downstream tools such as `py-apx`.

---

## v0.5.15 — AUTOSAR R23-11 Support

* [ ] Add `AUTOSAR_00052.xsd` (R23-11) support in `references/schema/` and `dev_utils/validate_xml.py`.
* [ ] Review R23-11 `SWS_RTE`, `SWS_PlatformTypes`, and `SWS_StandardTypes` deltas against `autosar.xml`, `autosar.model`, and `autosar.generator`.

---

## v0.6.0 — Stable Release (PyPI)

* [ ] Upgrade `cfile` dependency to stable `cfile>=0.6.0` on PyPI and remove the temporary git-tag install workaround in `.github/workflows/python-package.yml`.
* [ ] Run full verification pass (unit tests, `flake8`, `pylint`, `pyrefly`, `./validate_examples.sh`, `./validate_xml.sh`, CMake C99 builds).
* [ ] Finalize `CHANGELOG.md`, bump version to `0.6.0`, tag, and publish to PyPI.
