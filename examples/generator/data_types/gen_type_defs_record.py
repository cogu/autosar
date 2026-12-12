"""
Example generation of RTE type header - Record type
Requires cfile v0.5.2
"""
import autosar
import autosar.xml.element as ar_element
from autosar.model import ImplementationModel
import autosar.generator

EXPECTED_HEADER = """#ifndef RTE_TYPE_H_
#define RTE_TYPE_H_

/***********************************
*             INCLUDES             *
************************************/
#include "Rte.h"
#include "Platform_Types.h"

#ifdef __cplusplus
extern "C"
{
#endif

/***********************************
*     CONSTANTS AND DATA TYPES     *
************************************/

typedef uint8 InactiveActive_T;
struct Rte_struct_MyRecord_T
{
    InactiveActive_T First;
    uint32 Second;
};
typedef struct Rte_struct_MyRecord_T MyRecord_T;

#ifdef __cplusplus
}
#endif // extern "C"

#endif // RTE_TYPE_H_"""


def main():
    """
    Create workspace and generate type header
    """
    workspace = autosar.xml.Workspace()
    packages = dict(zip(["BaseTypes", "ImplementationDataTypes"],
                        workspace.make_packages("DataTypes/BaseTypes",
                                                "DataTypes/ImplementationDataTypes")))
    uint8_base_type = ar_element.SwBaseType("uint8")
    packages["BaseTypes"].append(uint8_base_type)
    uint32_base_type = ar_element.SwBaseType("uint32")
    packages["BaseTypes"].append(uint32_base_type)
    uint8_impl_type = ar_element.ImplementationDataType(
        "uint8",
        category="VALUE",
        sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=uint8_base_type.ref()),
        type_emitter="Platform_Types.h",
    )
    packages["ImplementationDataTypes"].append(uint8_impl_type)
    uint32_impl_type = ar_element.ImplementationDataType(
        "uint32",
        category="VALUE",
        sw_data_def_props=ar_element.SwDataDefPropsConditional(base_type_ref=uint32_base_type.ref()),
        type_emitter="Platform_Types.h",
    )
    packages["ImplementationDataTypes"].append(uint32_impl_type)
    sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=uint8_impl_type.ref())
    inactive_active_t = ar_element.ImplementationDataType("InactiveActive_T",
                                                          category="TYPE_REFERENCE",
                                                          sw_data_def_props=sw_data_def_props)
    packages["ImplementationDataTypes"].append(inactive_active_t)

    record_members = []
    sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=inactive_active_t.ref())
    record_members.append(ar_element.ImplementationDataTypeElement("First",
                                                                   category="TYPE_REFERENCE",
                                                                   sw_data_def_props=sw_data_def_props))
    sw_data_def_props = ar_element.SwDataDefPropsConditional(impl_data_type_ref=uint32_impl_type.ref())
    record_members.append(ar_element.ImplementationDataTypeElement("Second",
                                                                   category="TYPE_REFERENCE",
                                                                   sw_data_def_props=sw_data_def_props))
    record_type = ar_element.ImplementationDataType("MyRecord_T",
                                                    category="STRUCTURE",
                                                    sub_elements=record_members)
    packages["ImplementationDataTypes"].append(record_type)

    implementation = ImplementationModel(workspace)
    implementation.create_from_element(record_type)
    type_generator = autosar.generator.TypeGenerator(implementation)
    header_str = type_generator.write_type_header_str()
    assert header_str == EXPECTED_HEADER, f"Generated header mismatch:\n{header_str}"


if __name__ == "__main__":
    main()
