"""Generators for optional AUTOSAR R22-11 base and support header files."""

import os
import cfile
import cfile.core
from autosar.generator.config import GeneratorConfig

C = cfile.CFactory()


class _BaseHeaderGeneratorBase:
    """Shared base class for single-file C header generators."""

    filename: str = ""

    def __init__(self, config: GeneratorConfig | None = None) -> None:
        self.config = config if config is not None else GeneratorConfig()
        self.writer = cfile.Writer(self.config.style)

    def build_sequence(self) -> cfile.core.Sequence:
        """Build the cfile Sequence representing this header file."""
        raise NotImplementedError

    def write_str(self) -> str:
        """Render header file contents as a string."""
        return self.writer.write_str(self.build_sequence())

    def write_file(self, dest_dir: str = ".") -> str:
        """Write header file to dest_dir and return the written path."""
        file_path = os.path.join(dest_dir, self.filename)
        self.writer.write_file(self.build_sequence(), file_path)
        return file_path


class PlatformTypesGenerator(_BaseHeaderGeneratorBase):
    """Generates AUTOSAR R22-11 Platform_Types.h backed by C99 <stdbool.h> and <stdint.h>."""

    filename = "Platform_Types.h"

    def build_sequence(self) -> cfile.core.Sequence:
        """Build the Platform_Types.h cfile Sequence."""
        guard = "PLATFORM_TYPES_H"
        profile = self.config.platform

        return C.sequence([
            C.ifndef_directive(guard),
            C.define_directive(guard),
            C.blank(),
            C.include_directive("stdbool.h", sys=True),
            C.include_directive("stdint.h", sys=True),
            C.blank(),
            C.ifdef_directive("__cplusplus"),
            C.line(C.extern("C")),
            C.line("{"),
            C.endif_directive(),
            C.blank(),
            C.define_directive("CPU_TYPE_8", 8),
            C.define_directive("CPU_TYPE_16", 16),
            C.define_directive("CPU_TYPE_32", 32),
            C.define_directive("CPU_TYPE_64", 64),
            C.blank(),
            C.define_directive("MSB_FIRST", 0),
            C.define_directive("LSB_FIRST", 1),
            C.blank(),
            C.define_directive("HIGH_BYTE_FIRST", 0),
            C.define_directive("LOW_BYTE_FIRST", 1),
            C.blank(),
            C.define_directive("CPU_TYPE", profile.cpu_type.value),
            C.define_directive("CPU_BIT_ORDER", profile.cpu_bit_order.value),
            C.define_directive("CPU_BYTE_ORDER", profile.cpu_byte_order.value),
            C.blank(),
            C.ifndef_directive("TRUE"),
            C.define_directive("TRUE", "true"),
            C.endif_directive(),
            C.ifndef_directive("FALSE"),
            C.define_directive("FALSE", "false"),
            C.endif_directive(),
            C.blank(),
            C.declaration_statement(C.typedef("boolean", "bool")),
            C.blank(),
            C.declaration_statement(C.typedef("uint8", "uint8_t")),
            C.declaration_statement(C.typedef("uint16", "uint16_t")),
            C.declaration_statement(C.typedef("uint32", "uint32_t")),
            C.declaration_statement(C.typedef("uint64", "uint64_t")),
            C.declaration_statement(C.typedef("sint8", "int8_t")),
            C.declaration_statement(C.typedef("sint16", "int16_t")),
            C.declaration_statement(C.typedef("sint32", "int32_t")),
            C.declaration_statement(C.typedef("sint64", "int64_t")),
            C.blank(),
            C.declaration_statement(C.typedef("uint8_least", "uint_least8_t")),
            C.declaration_statement(C.typedef("uint16_least", "uint_least16_t")),
            C.declaration_statement(C.typedef("uint32_least", "uint_least32_t")),
            C.declaration_statement(C.typedef("sint8_least", "int_least8_t")),
            C.declaration_statement(C.typedef("sint16_least", "int_least16_t")),
            C.declaration_statement(C.typedef("sint32_least", "int_least32_t")),
            C.blank(),
            C.declaration_statement(C.typedef("float32", "float")),
            C.declaration_statement(C.typedef("float64", "double")),
            C.blank(),
            C.declaration_statement(C.typedef("VoidPtr", C.type("void", pointer=True))),
            C.declaration_statement(C.typedef("ConstVoidPtr", C.type("void", const=True, pointer=True))),
            C.blank(),
            C.ifdef_directive("__cplusplus"),
            C.line("}"),
            [C.endif_directive(), C.line_comment("__cplusplus")],
            [C.endif_directive(), C.line_comment(guard)],
        ])


class StdTypesGenerator(_BaseHeaderGeneratorBase):
    """Generates AUTOSAR R22-11 Std_Types.h."""

    filename = "Std_Types.h"

    def build_sequence(self) -> cfile.core.Sequence:
        """Build the Std_Types.h cfile Sequence."""
        guard = "STD_TYPES_H"

        version_info_struct = C.struct(None, [
            C.struct_member("vendorID", "uint16"),
            C.struct_member("moduleID", "uint16"),
            C.struct_member("sw_major_version", "uint8"),
            C.struct_member("sw_minor_version", "uint8"),
            C.struct_member("sw_patch_version", "uint8"),
        ])

        transformer_error_struct = C.struct(None, [
            C.struct_member("errorCode", "Std_TransformerErrorCode"),
            C.struct_member("transformerClass", "Std_TransformerClass"),
        ])

        return C.sequence([
            C.ifndef_directive(guard),
            C.define_directive(guard),
            C.blank(),
            C.include_directive("Platform_Types.h"),
            C.blank(),
            C.ifdef_directive("__cplusplus"),
            C.line(C.extern("C")),
            C.line("{"),
            C.endif_directive(),
            C.blank(),
            C.ifndef_directive("STATUSTYPEDEFINED"),
            C.define_directive("STATUSTYPEDEFINED"),
            C.define_directive("E_OK", "0x00u"),
            [C.declaration_statement(C.typedef("StatusType", "unsigned char")), C.line_comment("OSEK compliance")],
            C.endif_directive(),
            C.define_directive("E_NOT_OK", "0x01u"),
            C.blank(),
            C.define_directive("STD_HIGH", "0x01u"),
            C.define_directive("STD_LOW", "0x00u"),
            C.blank(),
            C.define_directive("STD_ACTIVE", "0x01u"),
            C.define_directive("STD_IDLE", "0x00u"),
            C.blank(),
            C.define_directive("STD_ON", "0x01u"),
            C.define_directive("STD_OFF", "0x00u"),
            C.blank(),
            C.ifndef_directive("NULL_PTR"),
            C.define_directive("NULL_PTR", "((void *)0)"),
            C.endif_directive(),
            C.blank(),
            C.declaration_statement(C.typedef("Std_ReturnType", "uint8")),
            C.blank(),
            C.declaration_statement(C.typedef("Std_VersionInfoType", C.declaration(version_info_struct))),
            C.blank(),
            C.declaration_statement(C.typedef("Std_TransformerErrorCode", "uint8")),
            C.declaration_statement(C.typedef("Std_TransformerClass", "uint8")),
            C.define_directive("STD_TRANSFORMER_UNSPECIFIED", "0x00u"),
            C.define_directive("STD_TRANSFORMER_SERIALIZER", "0x01u"),
            C.define_directive("STD_TRANSFORMER_SAFETY", "0x02u"),
            C.define_directive("STD_TRANSFORMER_SECURITY", "0x03u"),
            C.define_directive("STD_TRANSFORMER_CUSTOM", "0xFFu"),
            C.blank(),
            C.declaration_statement(C.typedef("Std_TransformerError", C.declaration(transformer_error_struct))),
            C.blank(),
            C.declaration_statement(C.typedef("Std_TransformerForwardCode", "uint8")),
            C.define_directive("E_SAFETY_INVALID_REP", "0x01u"),
            C.define_directive("E_SAFETY_INVALID_SEQ", "0x02u"),
            C.define_directive("E_SAFETY_INVALID_CRC", "0x03u"),
            C.blank(),
            C.declaration_statement(C.typedef("Std_MessageTypeType", "uint8")),
            C.define_directive("STD_MESSAGETYPE_REQUEST", "0x00u"),
            C.define_directive("STD_MESSAGETYPE_RESPONSE", "0x01u"),
            C.blank(),
            C.declaration_statement(C.typedef("Std_MessageResultType", "uint8")),
            C.define_directive("STD_MESSAGERESULT_OK", "0x00u"),
            C.define_directive("STD_MESSAGERESULT_ERROR", "0x01u"),
            C.blank(),
            C.ifdef_directive("__cplusplus"),
            C.line("}"),
            [C.endif_directive(), C.line_comment("__cplusplus")],
            [C.endif_directive(), C.line_comment(guard)],
        ])


class ComStackTypesGenerator(_BaseHeaderGeneratorBase):
    """Generates a minimal standalone AUTOSAR R22-11 ComStack_Types.h stub."""

    filename = "ComStack_Types.h"

    def build_sequence(self) -> cfile.core.Sequence:
        """Build the ComStack_Types.h cfile Sequence."""
        guard = "COMSTACK_TYPES_H"
        return C.sequence([
            C.ifndef_directive(guard),
            C.define_directive(guard),
            C.blank(),
            C.include_directive("Std_Types.h"),
            C.blank(),
            [C.endif_directive(), C.line_comment(guard)],
        ])


class RteHeaderGenerator(_BaseHeaderGeneratorBase):
    """Generates AUTOSAR R22-11 Rte.h with standard includes and RTE_E_* status codes."""

    filename = "Rte.h"

    def build_sequence(self) -> cfile.core.Sequence:
        """Build the Rte.h cfile Sequence."""
        guard = "RTE_H"
        return C.sequence([
            C.ifndef_directive(guard),
            C.define_directive(guard),
            C.blank(),
            C.include_directive("Std_Types.h"),
            C.include_directive("ComStack_Types.h"),
            C.blank(),
            C.ifdef_directive("__cplusplus"),
            C.line(C.extern("C")),
            C.line("{"),
            C.endif_directive(),
            C.blank(),
            C.define_directive("RTE_E_OK", "0U"),
            C.define_directive("RTE_E_INVALID", "1U"),
            C.blank(),
            C.define_directive("RTE_E_LOST_DATA", "64U"),
            C.define_directive("RTE_E_MAX_AGE_EXCEEDED", "64U"),
            C.blank(),
            C.define_directive("RTE_E_COM_STOPPED", "128U"),
            C.define_directive("RTE_E_TIMEOUT", "129U"),
            C.define_directive("RTE_E_LIMIT", "130U"),
            C.define_directive("RTE_E_NO_DATA", "131U"),
            C.define_directive("RTE_E_TRANSMIT_ACK", "132U"),
            C.define_directive("RTE_E_NEVER_RECEIVED", "133U"),
            C.define_directive("RTE_E_UNCONNECTED", "134U"),
            C.define_directive("RTE_E_IN_EXCLUSIVE_AREA", "135U"),
            C.define_directive("RTE_E_SEG_FAULT", "136U"),
            C.define_directive("RTE_E_OUT_OF_RANGE", "137U"),
            C.define_directive("RTE_E_SERIALIZATION_ERROR", "138U"),
            C.define_directive("RTE_E_HARD_TRANSFORMER_ERROR", "138U"),
            C.define_directive("RTE_E_SERIALIZATION_LIMIT", "139U"),
            C.define_directive("RTE_E_TRANSFORMER_LIMIT", "139U"),
            C.define_directive("RTE_E_SOFT_TRANSFORMER_ERROR", "140U"),
            C.define_directive("RTE_E_COM_BUSY", "141U"),
            C.define_directive("RTE_E_RAM_UNCHANGED", "142U"),
            C.blank(),
            C.ifdef_directive("__cplusplus"),
            C.line("}"),
            [C.endif_directive(), C.line_comment("__cplusplus")],
            [C.endif_directive(), C.line_comment(guard)],
        ])


class BaseHeaderGenerator:
    """Generates the subset of optional AUTOSAR base headers enabled in GeneratorConfig."""

    def __init__(self, config: GeneratorConfig | None = None) -> None:
        self.config = config if config is not None else GeneratorConfig()

    def generate(self, dest_dir: str = ".") -> list[str]:
        """Generate all enabled base headers into dest_dir and return written file paths."""
        os.makedirs(dest_dir, exist_ok=True)
        written: list[str] = []
        if self.config.generate_platform_types:
            written.append(PlatformTypesGenerator(self.config).write_file(dest_dir))
        if self.config.generate_std_types:
            written.append(StdTypesGenerator(self.config).write_file(dest_dir))
        if self.config.generate_comstack_types:
            written.append(ComStackTypesGenerator(self.config).write_file(dest_dir))
        if self.config.generate_rte_header:
            written.append(RteHeaderGenerator(self.config).write_file(dest_dir))
        return written
