#!/usr/bin/env python3
"""Scoped AUTOSAR XSD Schema Diff Utility.

Compares two AUTOSAR XSD schemas (for example AUTOSAR_00051.xsd vs AUTOSAR_00052.xsd)
specifically across the XML complex types, groups, enumerations, and reference subtype
enums implemented in ``autosar.xml``.

Usage:
    python dev_utils/diff_schema.py
    python dev_utils/diff_schema.py --old 00051 --new 00052 --refresh
    python dev_utils/diff_schema.py --all-standards
"""

# pylint: disable=duplicate-code
import argparse
from dataclasses import dataclass
import io
import os
import re
import sys
from typing import Any, Dict, List, Optional, Set
import lxml.etree as ET

_DEV_UTILS_DIR = os.path.dirname(os.path.abspath(__file__))
if _DEV_UTILS_DIR not in sys.path:
    sys.path.insert(0, _DEV_UTILS_DIR)
import refresh_implementation  # noqa: E402

if isinstance(sys.stdout, io.TextIOWrapper):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except (ValueError, OSError, AttributeError):
        pass

NS = {
    'xsd': 'http://www.w3.org/2001/XMLSchema',
    'AR': 'http://autosar.org/schema/r4.0',
}

XSD_NS = '{http://www.w3.org/2001/XMLSchema}'

IGNORED_SCHEMA_PATTERNS = (
    'Templates::GenericStructure::VariantHandling',
    'Templates::SWComponentTemplate::SwcInternalBehavior::VariantHandling',
    'Templates::CommonStructure::StandardizationTemplate',
)


@dataclass(frozen=True)
class ChildElemInfo:
    """Flattened child element signature within an XSD complexType or group."""

    name: str
    type_name: str
    min_occurs: str
    max_occurs: str
    status: Optional[str]
    is_cp: bool
    source_group: Optional[str] = None


@dataclass(frozen=True)
class AttrInfo:
    """Attribute signature on an XSD complexType or attributeGroup."""

    name: str
    type_name: str
    use: str
    status: Optional[str]
    is_cp: bool


@dataclass(frozen=True)
class EnumLiteralInfo:
    """Single xsd:enumeration literal signature inside an XSD simpleType."""

    value: str
    status: Optional[str]
    is_cp: bool


def parse_appinfo_tags(elem: Optional[ET._Element]) -> Dict[str, str]:
    """Extract key=value pairs from <xsd:appinfo source="tags"> annotations."""
    tags: Dict[str, str] = {}
    if elem is None:
        return tags
    for app in elem.xpath('./xsd:annotation/xsd:appinfo[@source="tags"]', namespaces=NS):
        text = app.text or ''
        for k, v1, v2 in re.findall(r'([a-zA-Z0-9_.]+)=(?:"([^"]*)"|([^;]+))', text):
            tags[k] = v1 if v1 != '' else v2
    return tags


def is_classic_platform(elem: Optional[ET._Element]) -> bool:
    """Return False if element/type is explicitly restricted to Adaptive Platform (AP) only."""
    if elem is None:
        return True
    tags = parse_appinfo_tags(elem)
    if 'mmt.RestrictToStandards' in tags:
        standards = [s.strip() for s in tags['mmt.RestrictToStandards'].split(',')]
        if 'CP' not in standards and standards == ['AP']:
            return False
    return True


def strip_prefix(name: str) -> str:
    """Strip leading 'AR:' prefix if present."""
    return name[3:] if name.startswith('AR:') else name


class SchemaIndex:
    """Parsed index of an AUTOSAR XSD file."""

    def __init__(self, xsd_path: str) -> None:
        self.xsd_path = os.path.abspath(xsd_path)
        if not os.path.exists(self.xsd_path):
            raise FileNotFoundError(f"Schema file not found: {self.xsd_path}")
        self.tree = ET.parse(self.xsd_path)
        self.root = self.tree.getroot()

        self.complex_types: Dict[str, ET._Element] = {}
        self.groups: Dict[str, ET._Element] = {}
        self.simple_types: Dict[str, ET._Element] = {}
        self.attr_groups: Dict[str, ET._Element] = {}
        self.ignored_types: Set[str] = set()

        for ct in self.root.findall('xsd:complexType', NS):
            name = ct.attrib.get('name')
            if name:
                self.complex_types[name] = ct
                self._check_ignored(name, ct)
        for grp in self.root.findall('xsd:group', NS):
            name = grp.attrib.get('name')
            if name:
                self.groups[name] = grp
                self._check_ignored(name, grp)
        for st in self.root.findall('xsd:simpleType', NS):
            name = st.attrib.get('name')
            if name:
                self.simple_types[name] = st
        for ag in self.root.findall('xsd:attributeGroup', NS):
            name = ag.attrib.get('name')
            if name:
                self.attr_groups[name] = ag

    def _check_ignored(self, name: str, elem: ET._Element) -> None:
        prev = elem.getprevious()
        if prev is not None and callable(prev.tag):
            text = prev.text or ''
            for pat in IGNORED_SCHEMA_PATTERNS:
                if pat in text:
                    self.ignored_types.add(name)
                    break

    def get_status(self, name: str) -> Optional[str]:
        """Return atp.Status on a complexType, group, or simpleType."""
        clean = strip_prefix(name)
        elem = self.complex_types.get(clean)
        if elem is None:
            elem = self.groups.get(clean)
        if elem is None:
            elem = self.simple_types.get(clean)
        if elem is None:
            return None
        return parse_appinfo_tags(elem).get('atp.Status')

    def get_children(self, name: str, is_group: bool = False) -> List[ChildElemInfo]:
        """Return ordered child elements for a complexType or group (expanding group refs)."""
        clean = strip_prefix(name)
        root_elem = self.groups.get(clean) if is_group else self.complex_types.get(clean)
        if root_elem is None:
            return []
        result: List[ChildElemInfo] = []
        self._collect_children(root_elem, result, source_group=None, visited=set())
        return result

    def _collect_children(
        self,
        node: ET._Element,
        out: List[ChildElemInfo],
        source_group: Optional[str],
        visited: Set[str],
    ) -> None:
        for child in node:
            tag = child.tag
            if not isinstance(tag, str):
                continue
            local = tag[len(XSD_NS):] if tag.startswith(XSD_NS) else tag
            if local in ('annotation', 'attribute', 'attributeGroup'):
                continue
            if local == 'element':
                elem_name = child.attrib.get('name', '')
                if not elem_name:
                    continue
                type_attr = strip_prefix(child.attrib.get('type', ''))
                if not type_attr:
                    # Inline anonymous complexType/simpleType wrapper (e.g. collection container)
                    inline_ct = child.find('xsd:complexType', NS)
                    if inline_ct is not None:
                        inner_elems = inline_ct.findall('.//xsd:element', NS)
                        inner_names = [e.attrib.get('name', '') for e in inner_elems if e.attrib.get('name')]
                        type_attr = f"INLINE({','.join(inner_names[:4])})" if inner_names else "INLINE"
                    else:
                        type_attr = "INLINE"
                tags = parse_appinfo_tags(child)
                status = tags.get('atp.Status')
                elem_cp = is_classic_platform(child)
                if elem_cp and type_attr in self.complex_types:
                    elem_cp = is_classic_platform(self.complex_types[type_attr])
                out.append(
                    ChildElemInfo(
                        name=elem_name,
                        type_name=type_attr,
                        min_occurs=child.attrib.get('minOccurs', '1'),
                        max_occurs=child.attrib.get('maxOccurs', '1'),
                        status=status,
                        is_cp=elem_cp,
                        source_group=source_group,
                    )
                )
            elif local == 'group':
                ref = strip_prefix(child.attrib.get('ref', ''))
                if ref and ref not in visited and ref in self.groups:
                    visited.add(ref)
                    self._collect_children(self.groups[ref], out, source_group=ref, visited=visited)
            elif local in ('sequence', 'choice', 'all', 'complexContent', 'extension', 'restriction'):
                base = strip_prefix(child.attrib.get('base', ''))
                if base and base in self.complex_types and base not in visited:
                    visited.add(base)
                    self._collect_children(self.complex_types[base], out, source_group=base, visited=visited)
                self._collect_children(child, out, source_group=source_group, visited=visited)

    def get_attributes(self, name: str) -> Dict[str, AttrInfo]:
        """Return attribute definitions on a complexType (expanding attributeGroup refs)."""
        clean = strip_prefix(name)
        ct = self.complex_types.get(clean)
        if ct is None:
            return {}
        out: Dict[str, AttrInfo] = {}
        self._collect_attrs(ct, out, visited=set())
        return out

    def _collect_attrs(self, node: ET._Element, out: Dict[str, AttrInfo], visited: Set[str]) -> None:
        for child in node:
            tag = child.tag
            if not isinstance(tag, str):
                continue
            local = tag[len(XSD_NS):] if tag.startswith(XSD_NS) else tag
            if local == 'attribute':
                attr_name = child.attrib.get('name') or child.attrib.get('ref', '')
                if not attr_name:
                    continue
                tags = parse_appinfo_tags(child)
                out[attr_name] = AttrInfo(
                    name=attr_name,
                    type_name=strip_prefix(child.attrib.get('type', '')),
                    use=child.attrib.get('use', 'optional'),
                    status=tags.get('atp.Status'),
                    is_cp=is_classic_platform(child),
                )
            elif local == 'attributeGroup':
                ref = strip_prefix(child.attrib.get('ref', ''))
                if ref and ref not in visited and ref in self.attr_groups:
                    visited.add(ref)
                    self._collect_attrs(self.attr_groups[ref], out, visited)
            elif local in ('complexContent', 'simpleContent', 'extension', 'restriction'):
                self._collect_attrs(child, out, visited)

    def get_enum_literals(self, type_name: str) -> Optional[Dict[str, EnumLiteralInfo]]:
        """Return xsd:enumeration literals for a simpleType (or complexType wrapping a --SIMPLE type)."""
        clean = strip_prefix(type_name)
        st = self.simple_types.get(clean)
        if st is None:
            st = self.simple_types.get(f"{clean}--SIMPLE")
        if st is None:
            return None
        literals: Dict[str, EnumLiteralInfo] = {}
        for enum_el in st.findall('.//xsd:enumeration', NS):
            val = enum_el.attrib.get('value')
            if val is None:
                continue
            tags = parse_appinfo_tags(enum_el)
            literals[val] = EnumLiteralInfo(
                value=val,
                status=tags.get('atp.Status'),
                is_cp=is_classic_platform(enum_el),
            )
        return literals


def _format_elem(e: ChildElemInfo) -> str:
    mult = f"[{e.min_occurs}..{e.max_occurs}]"
    st = f" ({e.status})" if e.status else ""
    grp = f" via {e.source_group}" if e.source_group else ""
    return f"<{e.name}> : {e.type_name} {mult}{st}{grp}"


def diff_structure(
    name: str,
    py_owner: str,
    old_schema: SchemaIndex,
    new_schema: SchemaIndex,
    *,
    is_group: bool,
    classic_only: bool,
    include_ignored: bool,
) -> Dict[str, Any]:
    """Compare a single complexType or group between two schema revisions."""
    clean = strip_prefix(name)
    old_table = old_schema.groups if is_group else old_schema.complex_types
    new_table = new_schema.groups if is_group else new_schema.complex_types

    result: Dict[str, Any] = {
        'name': clean,
        'owner': py_owner,
        'kind': 'group' if is_group else 'complexType',
        'breaking': [],
        'status_changes': [],
        'added_elements': [],
        'changed_elements': [],
        'added_attrs': [],
        'changed_attrs': [],
    }

    in_old = clean in old_table
    in_new = clean in new_table
    if in_old and not in_new:
        result['breaking'].append(f"{result['kind']} removed in new schema")
        return result
    if not in_old and not in_new:
        return result
    if not in_old and in_new:
        result['added_elements'].append(f"{result['kind']} newly introduced in new schema")
        return result

    old_st = old_schema.get_status(clean)
    new_st = new_schema.get_status(clean)
    if old_st != new_st:
        result['status_changes'].append(f"type status: {old_st or 'valid'} -> {new_st or 'valid'}")

    old_children = old_schema.get_children(clean, is_group=is_group)
    new_children = new_schema.get_children(clean, is_group=is_group)

    old_map: Dict[str, ChildElemInfo] = {c.name: c for c in old_children}
    new_map: Dict[str, ChildElemInfo] = {c.name: c for c in new_children}

    for c_name, c_old in old_map.items():
        if c_name not in new_map:
            if not classic_only or c_old.is_cp:
                result['breaking'].append(f"removed element: {_format_elem(c_old)}")

    for c_name, c_new in new_map.items():
        if c_name not in old_map:
            if classic_only and not c_new.is_cp:
                continue
            if not include_ignored and c_new.type_name in new_schema.ignored_types:
                continue
            if not include_ignored and c_new.source_group in new_schema.ignored_types:
                continue
            result['added_elements'].append(_format_elem(c_new))
        else:
            c_old = old_map[c_name]
            if classic_only and not (c_old.is_cp or c_new.is_cp):
                continue
            diffs: List[str] = []
            if c_old.type_name != c_new.type_name:
                diffs.append(f"type {c_old.type_name} -> {c_new.type_name}")
            if (c_old.min_occurs, c_old.max_occurs) != (c_new.min_occurs, c_new.max_occurs):
                diffs.append(
                    f"occurs [{c_old.min_occurs}..{c_old.max_occurs}] -> [{c_new.min_occurs}..{c_new.max_occurs}]"
                )
            if c_old.status != c_new.status:
                diffs.append(f"status {c_old.status or 'valid'} -> {c_new.status or 'valid'}")
            if diffs:
                entry = f"<{c_name}>: {', '.join(diffs)}"
                if c_new.status in ('removed', 'obsolete') or c_old.type_name != c_new.type_name:
                    result['breaking'].append(entry)
                elif c_old.status != c_new.status and len(diffs) == 1:
                    result['status_changes'].append(entry)
                else:
                    result['changed_elements'].append(entry)

    # Check relative order of common elements
    common_old = [c.name for c in old_children if c.name in new_map]
    common_new = [c.name for c in new_children if c.name in old_map]
    if common_old != common_new:
        result['breaking'].append(f"element order changed: old={common_old} vs new={common_new}")

    if not is_group:
        old_attrs = old_schema.get_attributes(clean)
        new_attrs = new_schema.get_attributes(clean)
        for a_name, a_old in old_attrs.items():
            if a_name not in new_attrs:
                if not classic_only or a_old.is_cp:
                    result['breaking'].append(f"removed attribute @{a_name}")
        for a_name, a_new in new_attrs.items():
            if a_name not in old_attrs:
                if classic_only and not a_new.is_cp:
                    continue
                result['added_attrs'].append(f"@{a_name} : {a_new.type_name} ({a_new.use})")
            else:
                a_old = old_attrs[a_name]
                a_diffs: List[str] = []
                if a_old.type_name != a_new.type_name:
                    a_diffs.append(f"type {a_old.type_name} -> {a_new.type_name}")
                if a_old.use != a_new.use:
                    a_diffs.append(f"use {a_old.use} -> {a_new.use}")
                if a_old.status != a_new.status:
                    a_diffs.append(f"status {a_old.status or 'valid'} -> {a_new.status or 'valid'}")
                if a_diffs:
                    result['changed_attrs'].append(f"@{a_name}: {', '.join(a_diffs)}")

    return result


def diff_enum(
    type_name: str,
    py_owner: str,
    old_schema: SchemaIndex,
    new_schema: SchemaIndex,
    *,
    classic_only: bool,
) -> Dict[str, Any]:
    """Compare an XSD simpleType enumeration between two schema revisions."""
    clean = strip_prefix(type_name)
    old_lits = old_schema.get_enum_literals(clean)
    new_lits = new_schema.get_enum_literals(clean)

    result: Dict[str, Any] = {
        'name': clean,
        'owner': py_owner,
        'removed': [],
        'added': [],
        'status_changes': [],
    }
    if old_lits is None or new_lits is None:
        return result

    for val, old_info in old_lits.items():
        if val not in new_lits:
            if not classic_only or old_info.is_cp:
                result['removed'].append(val)
    for val, new_info in new_lits.items():
        if val not in old_lits:
            if classic_only and not new_info.is_cp:
                continue
            st = f" ({new_info.status})" if new_info.status else ""
            result['added'].append(f"{val}{st}")
        else:
            old_info = old_lits[val]
            if old_info.status != new_info.status:
                result['status_changes'].append(
                    f"{val}: {old_info.status or 'valid'} -> {new_info.status or 'valid'}"
                )

    return result


def _has_struct_changes(d: Dict[str, Any]) -> bool:
    return bool(
        d['breaking']
        or d['status_changes']
        or d['added_elements']
        or d['changed_elements']
        or d['added_attrs']
        or d['changed_attrs']
    )


def _has_enum_changes(d: Dict[str, Any]) -> bool:
    return bool(d['removed'] or d['added'] or d['status_changes'])


def resolve_schema_path(schema_dir: str, token: str) -> str:
    """Resolve '51', '00051', or full path to an AUTOSAR XSD file."""
    if os.path.isfile(token):
        return token
    num = f"000{token}" if len(token) == 2 and token.isdigit() else token
    candidate = os.path.join(schema_dir, f"AUTOSAR_{num}.xsd")
    if os.path.isfile(candidate):
        return candidate
    raise FileNotFoundError(f"Cannot resolve schema '{token}' in {schema_dir}")


def main() -> None:
    """Run scoped XSD diff across all implemented AUTOSAR types, groups, and enums."""
    repo_root = os.path.abspath(os.path.join(_DEV_UTILS_DIR, '..'))
    default_schema_dir = os.path.join(repo_root, 'references', 'schema')

    parser = argparse.ArgumentParser(description="Diff two AUTOSAR XSD schemas on implemented types.")
    parser.add_argument('--old', default='00051', help="Old schema version or path (default: 00051)")
    parser.add_argument('--new', default='00052', help="New schema version or path (default: 00052)")
    parser.add_argument('--schema-dir', default=default_schema_dir, help="Directory with XSD files")
    parser.add_argument('--refresh', action='store_true', help="Refresh implementation cache before diffing")
    parser.add_argument('--all-standards', action='store_true', help="Include Adaptive Platform (AP) only changes")
    parser.add_argument('--include-ignored', action='store_true', help="Include VariantHandling / Blueprint elements")
    args = parser.parse_args()

    cache = (
        refresh_implementation.refresh_cache(repo_root=repo_root)
        if args.refresh
        else refresh_implementation.load_cached_implementations()
    )

    old_path = resolve_schema_path(args.schema_dir, args.old)
    new_path = resolve_schema_path(args.schema_dir, args.new)
    classic_only = not args.all_standards

    print(f"Loading old schema: {os.path.basename(old_path)}")
    old_schema = SchemaIndex(old_path)
    print(f"Loading new schema: {os.path.basename(new_path)}")
    new_schema = SchemaIndex(new_path)

    # 1. Complex types & groups
    struct_diffs: List[Dict[str, Any]] = []
    seen_ct: Set[str] = set()
    for xml_name, py_cls in sorted(cache.get('complex_types', {}).items()):
        clean = strip_prefix(xml_name)
        if clean in seen_ct:
            continue
        seen_ct.add(clean)
        d = diff_structure(
            clean, py_cls, old_schema, new_schema,
            is_group=False, classic_only=classic_only, include_ignored=args.include_ignored,
        )
        if _has_struct_changes(d):
            struct_diffs.append(d)

    seen_grp: Set[str] = set()
    for xml_name, py_cls in sorted(cache.get('groups', {}).items()):
        clean = strip_prefix(xml_name)
        if clean in seen_grp:
            continue
        seen_grp.add(clean)
        d = diff_structure(
            clean, py_cls, old_schema, new_schema,
            is_group=True, classic_only=classic_only, include_ignored=args.include_ignored,
        )
        if _has_struct_changes(d):
            struct_diffs.append(d)

    # 2. Enumerations & reference subtype enums
    enum_diffs: List[Dict[str, Any]] = []
    seen_enum: Set[str] = set()
    for xml_name, py_enum in sorted(cache.get('type_to_enum', {}).items()):
        clean = strip_prefix(xml_name)
        canonical = clean[:-8] if clean.endswith('--SIMPLE') else clean
        if canonical in seen_enum:
            continue
        seen_enum.add(canonical)
        d = diff_enum(clean, py_enum, old_schema, new_schema, classic_only=classic_only)
        if _has_enum_changes(d):
            enum_diffs.append(d)

    for xml_name, py_ref in sorted(cache.get('type_to_ref', {}).items()):
        clean = strip_prefix(xml_name)
        if not clean.endswith('--SUBTYPES-ENUM'):
            continue
        if clean in seen_enum:
            continue
        seen_enum.add(clean)
        d = diff_enum(clean, py_ref, old_schema, new_schema, classic_only=classic_only)
        if _has_enum_changes(d):
            enum_diffs.append(d)

    print("\n" + "=" * 80)
    print(f"SCOPED XSD DIFF: {os.path.basename(old_path)} -> {os.path.basename(new_path)}")
    print(f"Checked: {len(seen_ct)} complexTypes, {len(seen_grp)} groups, {len(seen_enum)} enums/subtype-enums")
    print("=" * 80)

    breaking_items = [d for d in struct_diffs if d['breaking']]
    print(f"\n[1] BREAKING / HIGH-PRIORITY STRUCTURE CHANGES ({len(breaking_items)})")
    for d in breaking_items:
        print(f"  * {d['kind']} {d['name']} ({d['owner']}):")
        for msg in d['breaking']:
            print(f"      - {msg}")

    status_items = [d for d in struct_diffs if d['status_changes']]
    print(f"\n[2] TYPE / ELEMENT STATUS TRANSITIONS ({len(status_items)})")
    for d in status_items:
        print(f"  * {d['kind']} {d['name']} ({d['owner']}):")
        for msg in d['status_changes']:
            print(f"      - {msg}")

    added_items = [
        d for d in struct_diffs
        if d['added_elements'] or d['changed_elements'] or d['added_attrs'] or d['changed_attrs']
    ]
    print(f"\n[3] ADDED / MODIFIED ELEMENTS & ATTRIBUTES ({len(added_items)})")
    for d in added_items:
        print(f"  * {d['kind']} {d['name']} ({d['owner']}):")
        for msg in d['added_elements']:
            print(f"      + {msg}")
        for msg in d['changed_elements']:
            print(f"      ~ {msg}")
        for msg in d['added_attrs']:
            print(f"      + attr {msg}")
        for msg in d['changed_attrs']:
            print(f"      ~ attr {msg}")

    print(f"\n[4] ENUMERATION & SUBTYPES-ENUM CHANGES ({len(enum_diffs)})")
    for d in enum_diffs:
        print(f"  * {d['name']} ({d['owner']}):")
        for val in d['removed']:
            print(f"      - REMOVED: {val}")
        for val in d['added']:
            print(f"      + ADDED:   {val}")
        for msg in d['status_changes']:
            print(f"      ~ STATUS:  {msg}")


if __name__ == '__main__':
    main()
