"""
Application Types Header File generator (Rte_<SWC>_Type.h)
Conforms to AUTOSAR R22-11 SWS_RTE Section 5.3.6 and Sections 5.5.3-5.5.6.
Requires cfile v0.5.2
"""
from __future__ import annotations

import os
import cfile
import cfile.core
from autosar.generator.config import GeneratorConfig
from autosar.model.component import ComponentModel
from autosar.model.value_evaluator import format_c_literal

C = cfile.CFactory()


class AppTypeGenerator:
    """Generates the per-SWC Application Types Header File (Rte_<SWC>_Type.h)."""

    def __init__(
        self,
        component: ComponentModel,
        style: cfile.StyleOptions | None = None,
        config: GeneratorConfig | None = None,
    ) -> None:
        self.component = component
        if config is not None:
            self.config = config
            self.style = style if style is not None else config.style
        else:
            self.style = style if style is not None else cfile.StyleOptions()
            self.config = GeneratorConfig(style=self.style)
        self.writer = cfile.Writer(self.style)

    @property
    def filename(self) -> str:
        """Header filename per [SWS_Rte_07122]: Rte_<component_symbol>_Type.h."""
        return f"Rte_{self.component.symbol_name}_Type.h"

    def write_str(self) -> str:
        """Render Rte_<SWC>_Type.h contents as a string."""
        return self.writer.write_str(self.build_sequence())

    def write_file(self, dest_dir: str = ".") -> str:
        """Write Rte_<SWC>_Type.h to dest_dir and return the written path."""
        os.makedirs(dest_dir, exist_ok=True)
        file_path = os.path.join(dest_dir, self.filename)
        self.writer.write_file(self.build_sequence(), file_path)
        return file_path

    def build_sequence(self) -> cfile.core.Sequence:
        """Build the cfile Sequence for Rte_<SWC>_Type.h."""
        # [SWS_Rte_07678]: no additional capitalization applied to <SWC>.
        guard = f"RTE_{self.component.symbol_name}_TYPE_H"

        decls = C.sequence()
        self._append_symbol_remaps(decls)
        self._append_enum_literals(decls)
        self._append_bitfield_constants(decls)
        self._append_range_constants(decls)
        self._append_invalid_value_constants(decls)
        self._append_mode_groups(decls)
        self._append_optional_member_macros(decls)

        if len(decls) > 0 and isinstance(decls.elements[0], cfile.core.Blank):
            decls = C.sequence(decls.elements[1:])
        return C.header_guard(
            guard,
            decls,
            extern_c=len(decls) > 0,
            includes=[C.include_directive("Rte_Type.h")],
        )

    def _append_symbol_remaps(self, code: cfile.core.Sequence) -> None:
        if not self.component.symbol_remaps:
            return
        code.append(C.blank())
        for remap in self.component.symbol_remaps:
            code.extend(C.sequence([
                C.ifndef_directive(remap.short_name),
                C.define_directive(remap.short_name, remap.symbol_name),
                C.endif_directive(),
            ]))

    def _append_enum_literals(self, code: cfile.core.Sequence) -> None:
        if not self.component.enum_literals:
            return
        code.append(C.blank())
        for lit in self.component.enum_literals:
            macro = lit.macro_name
            value_str = format_c_literal(lit.value, lit.suffix, parenthesize=True)
            code.extend(C.sequence([
                C.ifndef_directive(macro),
                C.define_directive(macro, value_str),
                C.endif_directive(),
            ]))

    def _append_bitfield_constants(self, code: cfile.core.Sequence) -> None:
        if not self.component.bitfield_constants:
            return
        code.append(C.blank())
        for bfl in self.component.bitfield_constants:
            code.extend(C.sequence([
                C.ifndef_directive(bfl.mask_macro_name),
                C.define_directive(bfl.mask_macro_name, f"({bfl.mask}U)"),
                C.endif_directive(),
            ]))
            if bfl.start_bit is not None and bfl.bit_length is not None:
                code.extend(C.sequence([
                    C.ifndef_directive(bfl.start_macro_name),
                    C.define_directive(bfl.start_macro_name, f"({bfl.start_bit}U)"),
                    C.endif_directive(),
                    C.ifndef_directive(bfl.length_macro_name),
                    C.define_directive(bfl.length_macro_name, f"({bfl.bit_length}U)"),
                    C.endif_directive(),
                ]))

    def _append_range_constants(self, code: cfile.core.Sequence) -> None:
        ranges = list(self.component.range_constants)
        if self.config.emit_impl_type_limits:
            seen = {(r.prefix, r.type_name) for r in ranges}
            for rng in self.component.impl_range_constants:
                if (rng.prefix, rng.type_name) not in seen:
                    seen.add((rng.prefix, rng.type_name))
                    ranges.append(rng)
        if not ranges:
            return
        code.append(C.blank())
        for rng in ranges:
            if rng.lower_limit is not None:
                code.append(
                    C.define_directive(
                        rng.lower_macro_name,
                        format_c_literal(rng.lower_limit, rng.suffix, parenthesize=True),
                    )
                )
            if rng.upper_limit is not None:
                code.append(
                    C.define_directive(
                        rng.upper_macro_name,
                        format_c_literal(rng.upper_limit, rng.suffix, parenthesize=True),
                    )
                )

    def _append_invalid_value_constants(self, code: cfile.core.Sequence) -> None:
        if not self.component.invalid_value_constants:
            return
        code.append(C.blank())
        for inv in self.component.invalid_value_constants:
            code.append(
                C.define_directive(
                    inv.macro_name,
                    format_c_literal(inv.value, inv.suffix, parenthesize=True),
                )
            )

    def _append_mode_groups(self, code: cfile.core.Sequence) -> None:
        if not self.component.mode_groups:
            return
        for group in self.component.mode_groups:
            code.append(C.blank())
            underlying_type = group.impl_type.symbol_name if group.impl_type is not None else "uint8"
            code.extend(C.sequence([
                C.ifndef_directive(group.type_guard_name),
                C.define_directive(group.type_guard_name),
                C.typedef_statement(group.c_type_name, underlying_type),
                C.endif_directive(),
            ]))
            code.extend(C.sequence([
                C.ifndef_directive(group.transition_macro_name),
                C.define_directive(group.transition_macro_name, f"({group.transition_value}U)"),
                C.endif_directive(),
            ]))
            for mode in group.modes:
                code.extend(C.sequence([
                    C.ifndef_directive(mode.macro_name),
                    C.define_directive(mode.macro_name, f"({mode.value}U)"),
                    C.endif_directive(),
                ]))

    def _append_optional_member_macros(self, code: cfile.core.Sequence) -> None:
        if not self.component.optional_member_macros:
            return
        code.append(C.blank())
        for opt in self.component.optional_member_macros:
            byte_idx = opt.position // 8
            bit_idx = opt.position % 8
            field_expr = f"(data)->availabilityBitfield[{byte_idx}]"
            code.append(
                C.define_directive(
                    f"Rte_IsAvailable_{opt.struct_name}_{opt.member_name}",
                    f"(({field_expr} & (1U << {bit_idx}U)) != 0U)",
                    params=["data"],
                )
            )
            code.append(
                C.define_directive(
                    f"Rte_SetAvailable_{opt.struct_name}_{opt.member_name}",
                    [
                        f"({field_expr} = ((available) ?",
                        f"    (uint8)({field_expr} | (uint8)(1U << {bit_idx}U)) :",
                        f"    (uint8)({field_expr} & (uint8)(~(1U << {bit_idx}U)))))",
                    ],
                    params=["data", "available"],
                )
            )
