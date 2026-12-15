#!/usr/bin/env python3
"""Diagnostic script to inspect XML tag variants and git release introduction history.

Usage:
    python dev_utils/inspect_tags.py
"""

from __future__ import annotations
import inspect
import json
from pathlib import Path
import re
import sys

# Ensure src is on path
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT / "dev_utils"))

import autosar.xml.element as element  # noqa: E402 # pylint: disable=wrong-import-position
import refresh_implementation  # noqa: E402 # pylint: disable=wrong-import-position


def main() -> None:
    """Run tag diagnostic and release history analysis."""
    cache_path = Path(refresh_implementation.get_default_cache_path())
    index_path = REPO_ROOT / "docs" / "xml_index.md"

    print("=" * 80)
    print("AUTOSAR XML Tag Index Diagnostic & Git History Inspector")
    print("=" * 80)

    if index_path.exists():
        rows = sum(line.startswith("| `") for line in index_path.read_text(encoding="utf-8").splitlines())
        print(f"Loaded {rows} tag rows from {index_path.name}.")

    # 2. Get git release tags
    _, git_tags = refresh_implementation._get_git_class_versions(str(REPO_ROOT))  # pylint: disable=protected-access

    # 3. Read cache or inspect the element package
    classes_dict = {}
    if cache_path.exists():
        with open(cache_path, "r", encoding="utf-8") as f:
            cache = json.load(f)
            classes_dict = cache.get("classes", {})

    all_element_classes = [
        cls for name, cls in inspect.getmembers(element, inspect.isclass)
        if cls.__module__ == "autosar.xml.element" or cls.__module__.startswith("autosar.xml.element.")
    ]

    total_with_tags = 0
    total_tag_variants = 0
    package_elements_count = 0
    child_elements_count = 0
    classes_without_tags = []

    for cls in all_element_classes:
        cname = cls.__name__
        cinfo = classes_dict.get(cname, {})
        tags = cinfo.get("tag_variants", [])
        is_pkg = cinfo.get("package_element", False)

        if not tags:
            # Check docstring directly
            doc = inspect.getdoc(cls) or ""
            m = re.search(r"Tag [Vv]ariants?:\s*(.+)", doc)
            if not m:
                classes_without_tags.append(cname)
                continue

        total_with_tags += 1
        total_tag_variants += len(tags)
        if is_pkg:
            package_elements_count += len(tags)
        else:
            child_elements_count += len(tags)

    print(f"\nTotal Python classes in autosar.xml.element: {len(all_element_classes)}")
    print(f"Classes implementing XML tags:              {total_with_tags}")
    print(f"Total XML Tag variants mapped:              {total_tag_variants}")
    print(f"  - Package Element tags:                   {package_elements_count}")
    print(f"  - Child Element tags:                     {child_elements_count}")
    print(f"Classes without tag variants (base/helper): {len(classes_without_tags)}")
    print(f"\nGit release versions scanned: {', '.join(git_tags)}\n")


if __name__ == "__main__":
    main()
