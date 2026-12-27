"""Configuration classes for AUTOSAR C code generators."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
import cfile


class CpuType(Enum):
    """AUTOSAR Platform_Types CPU_TYPE values ([SWS_Platform_00064])."""

    CPU_TYPE_8 = "CPU_TYPE_8"
    CPU_TYPE_16 = "CPU_TYPE_16"
    CPU_TYPE_32 = "CPU_TYPE_32"
    CPU_TYPE_64 = "CPU_TYPE_64"


class CpuBitOrder(Enum):
    """AUTOSAR Platform_Types CPU_BIT_ORDER values ([SWS_Platform_00038])."""

    MSB_FIRST = "MSB_FIRST"
    LSB_FIRST = "LSB_FIRST"


class CpuByteOrder(Enum):
    """AUTOSAR Platform_Types CPU_BYTE_ORDER values ([SWS_Platform_00039])."""

    HIGH_BYTE_FIRST = "HIGH_BYTE_FIRST"
    LOW_BYTE_FIRST = "LOW_BYTE_FIRST"


@dataclass
class PlatformProfile:
    """Target platform settings used when generating Platform_Types.h."""

    cpu_type: CpuType = CpuType.CPU_TYPE_32
    cpu_bit_order: CpuBitOrder = CpuBitOrder.LSB_FIRST
    cpu_byte_order: CpuByteOrder = CpuByteOrder.LOW_BYTE_FIRST


@dataclass
class GeneratorConfig:  # pylint: disable=too-many-instance-attributes
    """Configuration options shared across AUTOSAR RTE header generators."""

    style: cfile.StyleOptions = field(default_factory=cfile.StyleOptions)
    platform: PlatformProfile = field(default_factory=PlatformProfile)
    generate_platform_types: bool = False
    generate_std_types: bool = False
    generate_comstack_types: bool = False
    generate_rte_header: bool = True
    use_memmap: bool = False
    generate_memmap_stubs: bool = False
    emit_impl_type_limits: bool = False
    generate_test_doubles: bool = False

    @classmethod
    def standalone(
        cls,
        style: cfile.StyleOptions | None = None,
        platform: PlatformProfile | None = None,
        *,
        emit_impl_type_limits: bool = False,
        generate_test_doubles: bool = False,
    ) -> "GeneratorConfig":
        """Create a config generating all standalone base headers (Platform_Types, Std_Types, ComStack_Types, Rte)."""
        return cls(
            style=style if style is not None else cfile.StyleOptions(),
            platform=platform if platform is not None else PlatformProfile(),
            generate_platform_types=True,
            generate_std_types=True,
            generate_comstack_types=True,
            generate_rte_header=True,
            emit_impl_type_limits=emit_impl_type_limits,
            generate_test_doubles=generate_test_doubles,
        )

    @classmethod
    def vendor_bsw(
        cls,
        style: cfile.StyleOptions | None = None,
        platform: PlatformProfile | None = None,
        *,
        emit_impl_type_limits: bool = False,
        generate_test_doubles: bool = False,
    ) -> "GeneratorConfig":
        """Create a config that skips all base headers so vendor-provided BSW headers are used."""
        return cls(
            style=style if style is not None else cfile.StyleOptions(),
            platform=platform if platform is not None else PlatformProfile(),
            generate_platform_types=False,
            generate_std_types=False,
            generate_comstack_types=False,
            generate_rte_header=False,
            emit_impl_type_limits=emit_impl_type_limits,
            generate_test_doubles=generate_test_doubles,
        )
