"""
High-level AUTOSAR R22-11 SWC RTE Contract Phase Generator facade.
Orchestrates optional base headers, Rte_Type.h, Rte_DataHandleType.h,
Rte_<SWC>_Type.h, and Rte_<SWC>.h into a target directory.
"""

from collections.abc import Iterable
import os
from autosar.generator.app_header_generator import AppHeaderGenerator
from autosar.generator.app_type_generator import AppTypeGenerator
from autosar.generator.base_headers import BaseHeaderGenerator
from autosar.generator.config import GeneratorConfig
from autosar.generator.data_handle_generator import DataHandleGenerator
from autosar.generator.memmap_generator import MemMapGenerator
from autosar.generator.test_double_generator import TestDoubleGenerator
from autosar.generator.type_generator import TypeGenerator
from autosar.model.component import ComponentModel
from autosar.model.implementation import ImplementationModel
from autosar.xml import Workspace
import autosar.xml.element as ar_element


class ContractPhaseGenerator:
    """
    Facade generating a complete AUTOSAR R22-11 RTE contract-phase header bundle
    for one or more AtomicSoftwareComponentTypes.
    """

    def __init__(
        self,
        workspace: Workspace,
        components: (
            ar_element.AtomicSoftwareComponentType
            | ComponentModel
            | Iterable[ar_element.AtomicSoftwareComponentType | ComponentModel]
        ),
        config: GeneratorConfig | None = None,
        impl_model: ImplementationModel | None = None,
    ) -> None:
        self.workspace = workspace
        self.config = config if config is not None else GeneratorConfig()
        self.impl_model = impl_model if impl_model is not None else ImplementationModel(workspace)

        if isinstance(components, (ar_element.AtomicSoftwareComponentType, ComponentModel)):
            raw_items: list[ar_element.AtomicSoftwareComponentType | ComponentModel] = [components]
        else:
            raw_items = list(components)

        self.components: list[ComponentModel] = []
        for item in raw_items:
            if isinstance(item, ComponentModel):
                self.components.append(item)
            elif isinstance(item, ar_element.AtomicSoftwareComponentType):
                self.components.append(ComponentModel.from_xml(workspace, item, impl_model=self.impl_model))
            else:
                raise TypeError(
                    f"Expected AtomicSoftwareComponentType or ComponentModel, got {type(item).__name__}"
                )

    def generate(self, dest_dir: str = ".") -> list[str]:
        """Generate all contract-phase headers into dest_dir and return the written file paths."""
        os.makedirs(dest_dir, exist_ok=True)
        written: list[str] = []

        # 1. Optional AUTOSAR base headers (Platform_Types.h, Std_Types.h, ComStack_Types.h, Rte.h)
        written.extend(BaseHeaderGenerator(self.config).generate(dest_dir))

        # 2. Shared RTE Types Header File (Rte_Type.h)
        TypeGenerator(self.impl_model, config=self.config).write_type_header(dest_dir)
        written.append(os.path.join(dest_dir, "Rte_Type.h"))

        # 3. Shared RTE Data Handle Types Header File (Rte_DataHandleType.h)
        written.append(DataHandleGenerator(self.components, config=self.config).write_file(dest_dir))

        # 4. Per-SWC Application Types Header (Rte_<SWC>_Type.h) & Application Header (Rte_<SWC>.h)
        for comp in self.components:
            written.append(AppTypeGenerator(comp, config=self.config).write_file(dest_dir))
            written.append(AppHeaderGenerator(comp, config=self.config).write_file(dest_dir))

        # 5. Optional MemMap stubs (Rte_MemMap.h and <SWC>_MemMap.h)
        if self.config.generate_memmap_stubs:
            memmap_gen = MemMapGenerator(config=self.config)
            if any(not comp.supports_multiple_instantiation for comp in self.components):
                written.append(memmap_gen.write_rte_memmap(dest_dir))
            for comp in self.components:
                written.append(memmap_gen.write_swc_memmap(comp, dest_dir))

        # 6. Optional RTE Test Double files (Rte_<SWC>_Test.h and Rte_<SWC>_Test.c)
        if self.config.generate_test_doubles:
            for comp in self.components:
                written.extend(TestDoubleGenerator(comp, config=self.config).write_files(dest_dir))

        return written
