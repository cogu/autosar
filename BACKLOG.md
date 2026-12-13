# Backlog

Planned features, refactoring, and milestones leading up to `autosar v0.6.0` (aligned with the `cfile` / `py-apx` / `c-apx` `v0.6.0` toolchain release).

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
