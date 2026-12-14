"""
Optional AUTOSAR Memory Mapping stub generator (<SWC>_MemMap.h and Rte_MemMap.h).
Conforms to AUTOSAR R22-11 SWS_MemoryMapping multiple-inclusion pattern.
Requires cfile v0.5.2
"""
from __future__ import annotations

import os
import cfile
import cfile.core
from autosar.generator.config import GeneratorConfig
from autosar.model.component import ComponentModel

C = cfile.CFactory()


class MemMapGenerator:
    """Generates minimal standalone AUTOSAR <Module>_MemMap.h stub files."""

    def __init__(
        self,
        style: cfile.StyleOptions | None = None,
        config: GeneratorConfig | None = None,
    ) -> None:
        if config is not None:
            self.config = config
            self.style = style if style is not None else config.style
        else:
            self.style = style if style is not None else cfile.StyleOptions()
            self.config = GeneratorConfig(style=self.style)
        self.writer = cfile.Writer(self.style)

    @staticmethod
    def build_sequence(module_prefix: str, sections: list[str]) -> cfile.core.Sequence:
        """
        Build a multiple-inclusion MemMap stub sequence handling START_SEC / STOP_SEC
        macros for each section name in sections.
        """
        macros: list[str] = []
        for sec in sections:
            for suffix in (f"{module_prefix}_START_SEC_{sec}", f"{module_prefix}_STOP_SEC_{sec}"):
                if suffix not in macros:
                    macros.append(suffix)

        code = C.sequence([
            C.line_comment(f"Minimal standalone AUTOSAR MemMap stub for {module_prefix}"),
        ])
        for idx, macro in enumerate(macros):
            if idx == 0:
                code.append(C.ifdef_directive(macro))
            else:
                code.append(C.elif_directive(f"defined({macro})"))
            code.append(C.undef_directive(macro))
        if macros:
            code.append(C.else_directive())
            code.append(C.error_directive(f"{module_prefix}_MemMap.h: unknown memory mapping section"))
            code.append(C.endif_directive())
        return code

    @staticmethod
    def collect_swc_sections(component: ComponentModel) -> list[str]:
        """Collect deduplicated SwAddrMethod section names used by a component's runnables."""
        sections: list[str] = []
        for runnable in component.runnables:
            sec = runnable.sw_addr_method or "CODE"
            if sec not in sections:
                sections.append(sec)
        if not sections:
            sections.append("CODE")
        return sections

    def write_swc_memmap_str(self, component: ComponentModel) -> str:
        """Render <SWC>_MemMap.h contents as a string."""
        sections = self.collect_swc_sections(component)
        return self.writer.write_str(self.build_sequence(component.symbol_name, sections))

    def write_swc_memmap(self, component: ComponentModel, dest_dir: str = ".") -> str:
        """Write <SWC>_MemMap.h to dest_dir and return the written path."""
        os.makedirs(dest_dir, exist_ok=True)
        file_path = os.path.join(dest_dir, f"{component.symbol_name}_MemMap.h")
        sections = self.collect_swc_sections(component)
        self.writer.write_file(self.build_sequence(component.symbol_name, sections), file_path)
        return file_path

    def write_rte_memmap_str(self) -> str:
        """Render Rte_MemMap.h contents as a string."""
        return self.writer.write_str(self.build_sequence("RTE", ["CONST_UNSPECIFIED", "CODE"]))

    def write_rte_memmap(self, dest_dir: str = ".") -> str:
        """Write Rte_MemMap.h to dest_dir and return the written path."""
        os.makedirs(dest_dir, exist_ok=True)
        file_path = os.path.join(dest_dir, "Rte_MemMap.h")
        self.writer.write_file(self.build_sequence("RTE", ["CONST_UNSPECIFIED", "CODE"]), file_path)
        return file_path
