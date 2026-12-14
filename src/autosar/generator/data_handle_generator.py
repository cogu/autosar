"""
RTE Data Handle Types Header File generator (Rte_DataHandleType.h).
Conforms to AUTOSAR R22-11 SWS_RTE Section 5.3.5 and Section 5.4.2.1.
Requires cfile v0.5.2
"""
from __future__ import annotations

from collections.abc import Iterable
import os
import cfile
import cfile.core
from autosar.generator.config import GeneratorConfig
from autosar.model.component import ComponentModel
import autosar.model.element as rte_element

C = cfile.CFactory()


class DataHandleGenerator:
    """Generates Rte_DataHandleType.h for one or more ComponentModels."""

    filename = "Rte_DataHandleType.h"

    def __init__(
        self,
        components: ComponentModel | Iterable[ComponentModel],
        style: cfile.StyleOptions | None = None,
        config: GeneratorConfig | None = None,
    ) -> None:
        if isinstance(components, ComponentModel):
            self.components: list[ComponentModel] = [components]
        else:
            self.components = list(components)
        if config is not None:
            self.config = config
            self.style = style if style is not None else config.style
        else:
            self.style = style if style is not None else cfile.StyleOptions()
            self.config = GeneratorConfig(style=self.style)
        self.writer = cfile.Writer(self.style)

    def _collect_handles(self) -> list[tuple[rte_element.ImplementationType, bool]]:
        """Collect unique (ImplementationType, with_status) entries across all components."""
        seen: set[tuple[str, bool]] = set()
        result: list[tuple[rte_element.ImplementationType, bool]] = []
        for comp in self.components:
            for impl_type, with_status in comp.implicit_data_handles:
                key = (impl_type.symbol_name, with_status)
                if key not in seen:
                    seen.add(key)
                    result.append((impl_type, with_status))
        return result

    def build_sequence(self) -> cfile.core.Sequence:
        """Build the cfile Sequence for Rte_DataHandleType.h."""
        handles = self._collect_handles()
        decls = C.sequence()
        for impl_type, with_status in handles:
            dt_name = impl_type.symbol_name
            if with_status:
                members = [
                    C.struct_member("value", dt_name),
                    C.struct_member("status", "Std_ReturnType"),
                ]
                handle_name = f"Rte_DES_{dt_name}"
            else:
                members = [C.struct_member("value", dt_name)]
                handle_name = f"Rte_DE_{dt_name}"
            decls.append(C.typedef_statement(handle_name, C.struct(None, members)))

        # [SWS_Rte_07923], [SWS_Rte_80009]: always include Rte_Type.h.
        return C.header_guard(
            "RTE_DATA_HANDLE_TYPE_H",
            decls,
            extern_c=len(decls) > 0,
            includes=[C.include_directive("Rte_Type.h")],
        )

    def write_str(self) -> str:
        """Render Rte_DataHandleType.h contents as a string."""
        return self.writer.write_str(self.build_sequence())

    def write_file(self, dest_dir: str = ".") -> str:
        """Write Rte_DataHandleType.h to dest_dir and return the written path."""
        os.makedirs(dest_dir, exist_ok=True)
        file_path = os.path.join(dest_dir, self.filename)
        self.writer.write_file(self.build_sequence(), file_path)
        return file_path
