# Backlog

Planned features, refactoring, and milestones leading up to `autosar v0.6.0` (aligned with the `cfile` / `py-apx` / `c-apx` `v0.6.0` toolchain release).

---

## v0.5.11 — Documentation & Verification

* [x] Retire legacy `doc/` directory, relocate XSD schemas to `references/schema/`, and update `dev_utils/`.
* [x] Set up Sphinx documentation in `docs/` + `.readthedocs.yaml` (matching `cfile` / `py-apx`).
* [ ] Write user guides for:
  * [x] Getting Started / Simple API
  * [ ] Advanced / Template API & namespaces (including `@swc_template` / `@element_template` decorators)
  * [ ] `autosar.model` (semantic type & component resolution for code generators and `py-apx`)
  * [ ] `ContractPhaseGenerator` (standalone vs. vendor BSW header modes, `GeneratorConfig`, CMake integration)
* [ ] Add Google-style docstrings across `autosar.xml` (preserving XML schema metadata for `dev_utils/refresh_implementation.py`) and publish API reference pages.
* [ ] Compare generated contract-phase headers (`Rte_Type.h`, `Rte_<SWC>_Type.h`, `Rte_<SWC>.h`) against reference Vector DaVinci headers and address any compatibility gaps.

---

## v0.5.12 — AUTOSAR R23-11 Support

* [ ] Add `AUTOSAR_00052.xsd` (R23-11) support in `references/schema/` and `dev_utils/validate_xml.py`.
* [ ] Review R23-11 `SWS_RTE`, `SWS_PlatformTypes`, and `SWS_StandardTypes` deltas against `autosar.xml`, `autosar.model`, and `autosar.generator`.

---

## v0.6.0 — Stable Release (PyPI)

* [ ] Upgrade `cfile` dependency to stable `cfile>=0.6.0` on PyPI and remove the temporary git-tag install workaround in `.github/workflows/python-package.yml`.
* [ ] Run full verification pass (unit tests, `flake8`, `pylint`, `pyrefly`, `./validate_examples.sh`, `./validate_xml.sh`, CMake C99 builds).
* [ ] Finalize `CHANGELOG.md`, bump version to `0.6.0`, tag, and publish to PyPI.
