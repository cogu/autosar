# Backlog

Planned features, refactoring, and milestones leading up to `autosar v0.6.0` (aligned with the `cfile` / `py-apx` / `c-apx` `v0.6.0` toolchain release).

---

## v0.5.11 — Documentation & Verification

* [x] Retire legacy `doc/` directory, relocate XSD schemas to `references/schema/`, and update `dev_utils/`.
* [x] Set up Sphinx documentation in `docs/` + `.readthedocs.yaml` (matching `cfile` / `py-apx`).
* [x] Write user guides for:
  * [x] Getting Started / Simple API
  * [x] Reading & Traversing ARXML Files
  * [x] Advanced / Template API & namespaces (including `@swc_template` / `@element_template` decorators)
  * [x] `autosar.model` (semantic type & component resolution for code generators and `py-apx`)
  * [x] `ContractPhaseGenerator` (standalone vs. vendor BSW header modes, `GeneratorConfig`, CMake integration)
  * [x] Migrating from v0.4.x to v0.5.x
* [x] Add Google-style docstrings across `autosar.xml` (preserving XML schema metadata for `dev_utils/refresh_implementation.py`) and publish API reference pages.
* [ ] Compare generated contract-phase headers (`Rte_Type.h`, `Rte_<SWC>_Type.h`, `Rte_<SWC>.h`) against reference headers and address any compatibility gaps.

---

## v0.5.12 — ARXML Reading & Workspace Loading Improvements

* [ ] Add recursive traversal helpers on `PackageCollection` and `Package` (`iter_packages()`, `iter_elements(element_type=None)`) and recursive `Package.merge(other, on_duplicate=...)`.
* [ ] Add `Workspace.load_document()` and `Workspace.load_documents()` to parse and merge one or more ARXML files directly into a `Workspace` while preserving per-file document metadata (`file_path`, `schema_version`, `file_info_comment`, `admin_data`, `introduction`, and contributed package/element provenance).
* [ ] Complete `Reader` parsing of document-level `<FILE-INFO-COMMENT>`, `<ADMIN-DATA>`, and `<INTRODUCTION>` on `<AUTOSAR>`, and support aggregating `observed_unsupported_elements` across multi-file loads.
* [ ] Update the `docs/guide/reading_arxml.rst` guide to showcase the new `Workspace.load_documents()` and `iter_elements()` APIs.

---

## v0.5.13 — AUTOSAR R23-11 Support

* [ ] Add `AUTOSAR_00052.xsd` (R23-11) support in `references/schema/` and `dev_utils/validate_xml.py`.
* [ ] Review R23-11 `SWS_RTE`, `SWS_PlatformTypes`, and `SWS_StandardTypes` deltas against `autosar.xml`, `autosar.model`, and `autosar.generator`.

---

## v0.6.0 — Stable Release (PyPI)

* [ ] Upgrade `cfile` dependency to stable `cfile>=0.6.0` on PyPI and remove the temporary git-tag install workaround in `.github/workflows/python-package.yml`.
* [ ] Run full verification pass (unit tests, `flake8`, `pylint`, `pyrefly`, `./validate_examples.sh`, `./validate_xml.sh`, CMake C99 builds).
* [ ] Finalize `CHANGELOG.md`, bump version to `0.6.0`, tag, and publish to PyPI.
