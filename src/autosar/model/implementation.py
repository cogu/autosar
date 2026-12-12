"""
AUTOSAR Implementation Model

Resolves AUTOSAR XML data types into a validated semantic model for RTE code generation
and downstream tools such as py-apx.
"""
from collections import deque
from typing import Any, Iterator
from autosar.xml import Workspace
import autosar.xml.element as ar_element
import autosar.xml.enumeration as ar_enum
from autosar.xml.exception import InvalidReferenceError
import autosar.model.element as rte_element
import autosar.model.enumeration as rte_enumeration
from autosar.model.exception import ModelValidationError


class Node:
    """
    Node used for type dependency trees.
    """

    def __init__(self, data: rte_element.Element) -> None:
        self.data = data
        self.children: list[Node] = []

    def add_child(self, child: "Node") -> None:
        """
        Adds node to our list of children.
        """
        self.children.append(child)


def _get_sw_data_def_props_cond(
    element: ar_element.ImplementationDataType | ar_element.ImplementationDataTypeElement,
) -> ar_element.SwDataDefPropsConditional | None:
    if element.sw_data_def_props is not None and len(element.sw_data_def_props) > 0:
        return element.sw_data_def_props[0]
    return None


def _extract_common_props(
    cond: ar_element.SwDataDefPropsConditional | None,
) -> tuple[bool, str | None, str | None, str | None, Any]:
    if cond is None:
        return False, None, None, None, None
    is_const = cond.impl_policy == ar_enum.SwImplPolicy.CONST
    compu_ref = str(cond.compu_method_ref) if cond.compu_method_ref is not None else None
    constr_ref = str(cond.data_constraint_ref) if cond.data_constraint_ref is not None else None
    return is_const, cond.additional_native_type_qualifier, compu_ref, constr_ref, cond.invalid_value


class ImplementationModel:
    """
    Resolved implementation model built from an AUTOSAR XML workspace.
    """

    def __init__(self, workspace: Workspace) -> None:
        self.workspace = workspace
        self.data_types: dict[str, rte_element.DataType] = {}
        self.source_type_refs: set[str] = set()
        self.forward_declared_refs: set[str] = set()
        self.pim_types: list[rte_element.PimType] = []

    def add_pim_type(
        self,
        component_symbol: str,
        type_name: str,
        type_definition: str,
        xml_ref: str = "",
    ) -> rte_element.PimType:
        """
        Register a C-typed PerInstanceMemory entry for Rte_Type.h ([SWS_Rte_07133]).
        Deduplicates identical entries ([SWS_Rte_07134]) and rejects conflicting definitions ([SWS_Rte_07135]).
        """
        for existing in self.pim_types:
            if existing.component_symbol == component_symbol and existing.type_name == type_name:
                if existing.type_definition == type_definition:
                    return existing
                raise ModelValidationError(
                    f"Conflicting PerInstanceMemory typeDefinition for '{component_symbol}.{type_name}'"
                )
        pim = rte_element.PimType(xml_ref, component_symbol, type_name, type_definition)
        self.pim_types.append(pim)
        return pim

    def create_from_ref(self, ref: ar_element.BaseRef | str | None, is_source: bool = True) -> Any:
        """
        Creates or returns a resolved model element from an XML reference.
        """
        if ref is None:
            raise ModelValidationError("Missing required type reference")
        element = self.workspace.find(str(ref))
        if element is None:
            raise KeyError(f"Invalid reference: {str(ref)}")
        if not isinstance(element, ar_element.ARElement):
            raise NotImplementedError(str(type(element)))
        return self.create_from_element(element, is_source)

    def create_from_element(self, element: ar_element.ARElement, is_source: bool = True) -> Any:
        """
        Create or retrieve a resolved model type from an XML element attached to a package.
        """
        if not isinstance(element, (ar_element.SwBaseType, ar_element.ImplementationDataType)):
            raise NotImplementedError(str(type(element)))
        elem_ref = element.ref()
        if elem_ref is None:
            raise InvalidReferenceError(f"'{element.name}' must be attached to a package in a workspace or document")
        ref = str(elem_ref)

        if ref in self.data_types:
            if is_source:
                self.source_type_refs.add(ref)
            return self.data_types[ref]

        if is_source:
            self.source_type_refs.add(ref)
        if isinstance(element, ar_element.SwBaseType):
            return self._create_base_type(element)
        if not isinstance(element.category, str):
            raise ModelValidationError(f"ImplementationDataType '{element.name}' is missing category")
        category_creators = {
            "VALUE": self._create_scalar_type_from_element,
            "TYPE_REFERENCE": self._create_ref_type_from_element,
            "ARRAY": self._create_array_type_from_element,
            "STRUCTURE": self._create_struct_type_from_element,
            "UNION": self._create_union_type_from_element,
            "DATA_REFERENCE": self._create_ptr_type_from_element,
        }
        creator = category_creators.get(element.category)
        if creator is None:
            raise NotImplementedError("ImplementationDataType::" + str(element.category))
        return creator(element)

    def gen_type_dependency_trees(self) -> list[Node]:
        """
        Returns a list of root nodes (tree structures) showing how data types depend on each other.
        """
        self.forward_declared_refs.clear()
        dependency_trees: list[Node] = []
        for type_ref in sorted(self.source_type_refs):
            data_type = self.data_types[type_ref]
            dependency_trees.append(self._create_tree_node(data_type, set()))
        return dependency_trees

    def get_type_creation_order(self, root: Node) -> Iterator[Node]:
        """
        Given a type dependency tree, returns the creation order as an iterator.

        Applies reverse level-order traversal.
        """
        que: deque[Node] = deque()
        que.append(root)
        result: list[Node] = []
        while que:
            node = que.popleft()
            result.append(node)
            for child in reversed(node.children):
                que.append(child)
        return reversed(result)

    def _create_base_type(self, element: ar_element.SwBaseType) -> rte_element.BaseType:
        elem_ref = str(element.ref())
        base_type = rte_element.BaseType(
            elem_ref,
            element.name,
            native_declaration=element.native_declaration,
            size=element.size,
            encoding=element.encoding,
            alignment=element.alignment,
            byte_order=element.byte_order,
        )
        self.data_types[elem_ref] = base_type
        return base_type

    def _create_scalar_type_from_element(self, element: ar_element.ImplementationDataType) -> rte_element.ScalarType:
        elem_ref = str(element.ref())
        cond = _get_sw_data_def_props_cond(element)
        if cond is None or cond.base_type_ref is None:
            raise ModelValidationError(f"VALUE ImplementationDataType '{element.name}' is missing baseTypeRef")
        base_type = self.create_from_ref(cond.base_type_ref, False)
        symbol = element.symbol_props.symbol if element.symbol_props is not None else None
        is_const, add_tql, compu_ref, constr_ref, invalid_val = _extract_common_props(cond)
        scalar_type = rte_element.ScalarType(
            elem_ref,
            element.name,
            base_type,
            symbol_name=symbol,
            const=is_const,
            type_emitter=element.type_emitter,
            additional_native_type_qualifier=add_tql,
            compu_method_ref=compu_ref,
            data_constraint_ref=constr_ref,
            invalid_value=invalid_val,
        )
        self.data_types[elem_ref] = scalar_type
        return scalar_type

    def _create_ref_type_from_element(self, element: ar_element.ImplementationDataType) -> rte_element.RefType:
        elem_ref = str(element.ref())
        cond = _get_sw_data_def_props_cond(element)
        if cond is None or cond.impl_data_type_ref is None:
            raise ModelValidationError(
                f"TYPE_REFERENCE ImplementationDataType '{element.name}' is missing implementationDataTypeRef"
            )
        if str(cond.impl_data_type_ref) == elem_ref:
            raise ModelValidationError(f"Cyclic TYPE_REFERENCE detected for '{elem_ref}'")
        impl_type = self.create_from_ref(cond.impl_data_type_ref, False)
        symbol = element.symbol_props.symbol if element.symbol_props is not None else None
        is_const, add_tql, compu_ref, constr_ref, invalid_val = _extract_common_props(cond)
        ref_type = rte_element.RefType(
            elem_ref,
            element.name,
            impl_type,
            symbol_name=symbol,
            const=is_const,
            type_emitter=element.type_emitter,
            additional_native_type_qualifier=add_tql,
            compu_method_ref=compu_ref,
            data_constraint_ref=constr_ref,
            invalid_value=invalid_val,
        )
        self.data_types[elem_ref] = ref_type
        return ref_type

    def _create_array_type_from_element(self, element: ar_element.ImplementationDataType) -> rte_element.ArrayType:
        elem_ref = str(element.ref())
        symbol = element.symbol_props.symbol if element.symbol_props is not None else None
        cond = _get_sw_data_def_props_cond(element)
        _, add_tql, compu_ref, constr_ref, invalid_val = _extract_common_props(cond)
        data_type = rte_element.ArrayType(
            elem_ref,
            element.name,
            symbol_name=symbol,
            type_emitter=element.type_emitter,
            additional_native_type_qualifier=add_tql,
            compu_method_ref=compu_ref,
            data_constraint_ref=constr_ref,
            invalid_value=invalid_val,
        )
        self._populate_array_sub_elements(data_type, elem_ref, element.sub_elements)
        self.data_types[elem_ref] = data_type
        return data_type

    def _populate_array_sub_elements(
        self,
        array_type: rte_element.ArrayType,
        parent_ref: str,
        xml_sub_elements: list[ar_element.ImplementationDataTypeElement],
    ) -> None:
        if not xml_sub_elements:
            raise ModelValidationError(f"ARRAY ImplementationDataType '{array_type.name}' has no sub-elements")

        # Collect dimension chain from root to leaf.
        # AUTOSAR represents multi-dimensional arrays as nested sub_elements (Figure 5.5),
        # while legacy callers may pass a flat list of sub_elements.
        dim_elements: list[ar_element.ImplementationDataTypeElement] = []
        if len(xml_sub_elements) == 1:
            curr = xml_sub_elements[0]
            dim_elements.append(curr)
            while curr.category == "ARRAY" and curr.sub_elements:
                curr = curr.sub_elements[0]
                dim_elements.append(curr)
        else:
            dim_elements = list(xml_sub_elements)

        current_ref = parent_ref
        for idx, dim_elem in enumerate(dim_elements):
            current_ref = f"{current_ref}/{dim_elem.name}"
            if dim_elem.array_size is None or dim_elem.array_size < 1:
                raise ModelValidationError(
                    f"Array dimension '{dim_elem.name}' in '{array_type.name}' must have arraySize >= 1 "
                    f"([SWS_Rte_CONSTR_09042])"
                )
            is_leaf = idx == len(dim_elements) - 1
            leaf_type: rte_element.ImplementationType | None = None
            if is_leaf:
                leaf_type = self._create_inline_member_type(current_ref, dim_elem)
            rte_sub = rte_element.ArrayTypeElement(current_ref, dim_elem.name, dim_elem.array_size, leaf_type)
            if dim_elem.array_impl_policy is not None:
                rte_sub.impl_policy = rte_enumeration.ArrayImplPolicy(dim_elem.array_impl_policy.value)
            if dim_elem.array_size_handling is not None:
                rte_sub.size_handling = rte_enumeration.ArraySizeHandling(dim_elem.array_size_handling.value)
            if dim_elem.array_size_semantics is not None:
                rte_sub.size_semantics = rte_enumeration.ArraySizeSemantics(dim_elem.array_size_semantics.value)
            array_type.sub_elements.append(rte_sub)

    def _create_inline_member_type(
        self,
        element_ref: str,
        element: ar_element.ImplementationDataTypeElement,
    ) -> rte_element.ImplementationType:
        """Create an inline ImplementationType for a struct/union member or array leaf element."""
        category = element.category
        if category == "VALUE":
            cond = _get_sw_data_def_props_cond(element)
            if cond is None or cond.base_type_ref is None:
                raise ModelValidationError(f"VALUE element '{element.name}' is missing baseTypeRef")
            base_type = self.create_from_ref(cond.base_type_ref, False)
            is_const, add_tql, compu_ref, constr_ref, invalid_val = _extract_common_props(cond)
            return rte_element.ScalarType(
                element_ref,
                element.name,
                base_type,
                const=is_const,
                additional_native_type_qualifier=add_tql,
                compu_method_ref=compu_ref,
                data_constraint_ref=constr_ref,
                invalid_value=invalid_val,
            )
        if category == "TYPE_REFERENCE":
            cond = _get_sw_data_def_props_cond(element)
            if cond is None or cond.impl_data_type_ref is None:
                raise ModelValidationError(
                    f"TYPE_REFERENCE element '{element.name}' is missing implementationDataTypeRef"
                )
            impl_type = self.create_from_ref(cond.impl_data_type_ref, False)
            is_const, add_tql, compu_ref, constr_ref, invalid_val = _extract_common_props(cond)
            return rte_element.RefType(
                element_ref,
                element.name,
                impl_type,
                const=is_const,
                additional_native_type_qualifier=add_tql,
                compu_method_ref=compu_ref,
                data_constraint_ref=constr_ref,
                invalid_value=invalid_val,
            )
        if category == "ARRAY":
            arr_type = rte_element.ArrayType(element_ref, element.name)
            self._populate_array_sub_elements(arr_type, element_ref, element.sub_elements)
            return arr_type
        if category == "STRUCTURE":
            if not element.sub_elements:
                raise ModelValidationError(
                    f"STRUCTURE element '{element.name}' must have at least one sub-element ([SWS_Rte_CONSTR_09043])"
                )
            rec_type = rte_element.RecordType(element_ref, element.name)
            for sub in element.sub_elements:
                sub_ref = f"{element_ref}/{sub.name}"
                sub_data_type = self._create_inline_member_type(sub_ref, sub)
                rec_type.sub_elements.append(
                    rte_element.RecordTypeElement(sub_ref, sub.name, sub_data_type, is_optional=bool(sub.is_optional))
                )
            return rec_type
        if category == "UNION":
            if len(element.sub_elements) < 2:
                raise ModelValidationError(
                    f"UNION element '{element.name}' must have at least two sub-elements"
                )
            union_type = rte_element.UnionType(element_ref, element.name)
            for sub in element.sub_elements:
                sub_ref = f"{element_ref}/{sub.name}"
                sub_data_type = self._create_inline_member_type(sub_ref, sub)
                union_type.sub_elements.append(
                    rte_element.RecordTypeElement(sub_ref, sub.name, sub_data_type, is_optional=bool(sub.is_optional))
                )
            return union_type
        if category == "DATA_REFERENCE":
            return self._build_pointer_type(element_ref, element.name, _get_sw_data_def_props_cond(element))
        raise NotImplementedError(f"Unsupported ImplementationDataTypeElement category: {category}")

    def _create_struct_type_from_element(self, element: ar_element.ImplementationDataType) -> rte_element.RecordType:
        if not element.sub_elements:
            raise ModelValidationError(
                f"STRUCTURE ImplementationDataType '{element.name}' must have at least one element "
                f"([SWS_Rte_CONSTR_09043])"
            )
        elem_ref = str(element.ref())
        symbol = element.symbol_props.symbol if element.symbol_props is not None else None
        data_type = rte_element.RecordType(
            elem_ref,
            element.name,
            symbol_name=symbol,
            type_emitter=element.type_emitter,
            is_struct_with_optional_element=bool(element.is_struct_with_optional_element),
            dynamic_array_size_profile=element.dynamic_array_size_profile,
        )
        # Register before resolving members to support self-referential pointer members (Appendix F.4).
        self.data_types[elem_ref] = data_type
        try:
            for ar_sub_elem in element.sub_elements:
                sub_ref = f"{elem_ref}/{ar_sub_elem.name}"
                sub_data_type = self._create_inline_member_type(sub_ref, ar_sub_elem)
                data_type.sub_elements.append(
                    rte_element.RecordTypeElement(
                        sub_ref,
                        ar_sub_elem.name,
                        sub_data_type,
                        is_optional=bool(ar_sub_elem.is_optional),
                    )
                )
        except Exception:
            self.data_types.pop(elem_ref, None)
            raise
        return data_type

    def _create_union_type_from_element(self, element: ar_element.ImplementationDataType) -> rte_element.UnionType:
        if len(element.sub_elements) < 2:
            raise ModelValidationError(
                f"UNION ImplementationDataType '{element.name}' must have at least two elements"
            )
        elem_ref = str(element.ref())
        symbol = element.symbol_props.symbol if element.symbol_props is not None else None
        data_type = rte_element.UnionType(
            elem_ref,
            element.name,
            symbol_name=symbol,
            type_emitter=element.type_emitter,
        )
        # Register before resolving members to support self-referential pointer members.
        self.data_types[elem_ref] = data_type
        try:
            for ar_sub_elem in element.sub_elements:
                sub_ref = f"{elem_ref}/{ar_sub_elem.name}"
                sub_data_type = self._create_inline_member_type(sub_ref, ar_sub_elem)
                data_type.sub_elements.append(
                    rte_element.RecordTypeElement(
                        sub_ref,
                        ar_sub_elem.name,
                        sub_data_type,
                        is_optional=bool(ar_sub_elem.is_optional),
                    )
                )
        except Exception:
            self.data_types.pop(elem_ref, None)
            raise
        return data_type

    def _create_ptr_type_from_element(self, element: ar_element.ImplementationDataType) -> rte_element.PointerType:
        elem_ref = str(element.ref())
        symbol = element.symbol_props.symbol if element.symbol_props is not None else None
        data_type = self._build_pointer_type(
            elem_ref,
            element.name,
            _get_sw_data_def_props_cond(element),
            symbol_name=symbol,
            type_emitter=element.type_emitter,
        )
        self.data_types[elem_ref] = data_type
        return data_type

    def _build_pointer_type(
        self,
        elem_ref: str,
        name: str,
        cond: ar_element.SwDataDefPropsConditional | None,
        symbol_name: str | None = None,
        type_emitter: str | None = None,
    ) -> rte_element.PointerType:
        if cond is None or cond.ptr_target_props is None:
            raise ModelValidationError(f"DATA_REFERENCE '{name}' is missing swPointerTargetProps")
        ptr_target_props = cond.ptr_target_props
        target_cond = (
            ptr_target_props.sw_data_def_props[0]
            if ptr_target_props.sw_data_def_props is not None and len(ptr_target_props.sw_data_def_props) > 0
            else None
        )
        if target_cond is None:
            raise ModelValidationError(f"DATA_REFERENCE '{name}' swPointerTargetProps is missing swDataDefProps")

        target_category = ptr_target_props.target_category
        if target_category == "VALUE":
            target_type = self.create_from_ref(target_cond.base_type_ref, False)
        elif target_category == "TYPE_REFERENCE":
            target_type = self.create_from_ref(target_cond.impl_data_type_ref, False)
        else:
            raise NotImplementedError(f"Unsupported SwPointerTargetProps target_category: {target_category}")

        ptr_const, ptr_add_tql, _, _, _ = _extract_common_props(cond)
        target_const, target_add_tql, _, _, _ = _extract_common_props(target_cond)
        return rte_element.PointerType(
            elem_ref,
            name,
            target_type,
            symbol_name=symbol_name,
            const=ptr_const,
            type_emitter=type_emitter,
            target_const=target_const,
            target_additional_native_type_qualifier=target_add_tql,
            additional_native_type_qualifier=ptr_add_tql,
            target_category=target_category,
        )

    def _create_tree_node(self, data_type: rte_element.Element, visiting: set[str]) -> Node:
        node = Node(data_type)
        if isinstance(data_type, rte_element.BaseType):
            return node
        if data_type.ref in visiting:
            raise ModelValidationError(f"Cyclic value dependency detected involving '{data_type.ref}'")
        next_visiting = visiting | {data_type.ref}

        if isinstance(data_type, rte_element.ScalarType):
            node.add_child(self._create_tree_node(data_type.base_type, next_visiting))
        elif isinstance(data_type, rte_element.RefType):
            node.add_child(self._create_tree_node(data_type.impl_type, next_visiting))
        elif isinstance(data_type, rte_element.ArrayType):
            leaf_type = data_type.element_type
            if leaf_type is not None:
                self._collect_inline_dependencies(node, leaf_type, next_visiting)
        elif isinstance(data_type, (rte_element.RecordType, rte_element.UnionType)):
            for element in data_type.sub_elements:
                if element.data_type is not None:
                    self._collect_inline_dependencies(node, element.data_type, next_visiting)
        elif isinstance(data_type, rte_element.PointerType):
            self._add_pointer_dependency(node, data_type, next_visiting)
        else:
            raise NotImplementedError(str(type(data_type)))
        return node

    def _add_pointer_dependency(
        self,
        node: Node,
        ptr_type: rte_element.PointerType,
        visiting: set[str],
    ) -> None:
        target = ptr_type.target_type
        if isinstance(target, rte_element.BaseType):
            return
        if target.ref in visiting:
            if isinstance(target, (rte_element.RecordType, rte_element.UnionType)):
                self.forward_declared_refs.add(target.ref)
                return
            raise ModelValidationError(f"Cyclic pointer dependency detected involving '{target.ref}'")
        node.add_child(self._create_tree_node(target, visiting))

    def _collect_inline_dependencies(
        self,
        node: Node,
        element: rte_element.ImplementationType,
        visiting: set[str],
    ) -> None:
        if isinstance(element, rte_element.ScalarType):
            return  # Arrays/records/unions use the native declaration directly
        if isinstance(element, rte_element.RefType):
            node.add_child(self._create_tree_node(element.impl_type, visiting))
        elif isinstance(element, rte_element.ArrayType):
            if element.element_type is not None:
                self._collect_inline_dependencies(node, element.element_type, visiting)
        elif isinstance(element, (rte_element.RecordType, rte_element.UnionType)):
            for member in element.sub_elements:
                if member.data_type is not None:
                    self._collect_inline_dependencies(node, member.data_type, visiting)
        elif isinstance(element, rte_element.PointerType):
            self._add_pointer_dependency(node, element, visiting)
        else:
            raise NotImplementedError(str(type(element)))
