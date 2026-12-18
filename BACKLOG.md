# Backlog

Planned features, refactoring, and milestones leading up to `autosar v0.6.0` (aligned with the `cfile` / `py-apx` / `c-apx` `v0.6.0` toolchain release).

---

## v0.5.13 — AUTOSAR R23-11 Support

* [ ] Add `AUTOSAR_00052.xsd` (R23-11) support in `references/schema/` and `dev_utils/validate_xml.py`.
* [ ] Review R23-11 `SWS_RTE`, `SWS_PlatformTypes`, and `SWS_StandardTypes` deltas against `autosar.xml`, `autosar.model`, and `autosar.generator`.

---

## v0.6.0 — Stable Release (PyPI)

* [ ] Upgrade `cfile` dependency to stable `cfile>=0.6.0` on PyPI and remove the temporary git-tag install workaround in `.github/workflows/python-package.yml`.
* [ ] Run full verification pass (unit tests, `flake8`, `pylint`, `pyrefly`, `./validate_examples.sh`, `./validate_xml.sh`, CMake C99 builds).
* [ ] Finalize `CHANGELOG.md`, bump version to `0.6.0`, tag, and publish to PyPI.
