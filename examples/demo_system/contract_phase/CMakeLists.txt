cmake_minimum_required(VERSION 3.16)
project(demo_system_contract_phase LANGUAGES C)

# Enforce strict ISO C99 across all SWC translation units.
set(CMAKE_C_STANDARD 99)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)

# In the AUTOSAR RTE contract phase, SWCs are compiled into object files / static
# libraries against their generated Rte_<SWC>.h headers before Rte.c exists.
# No int main() or RTE runtime implementation is needed to compile and verify them.
add_library(demo_system_swcs STATIC
    src/TimerComponent.c
    src/VehicleMonitor.c
)

target_include_directories(demo_system_swcs PUBLIC
    ${CMAKE_CURRENT_SOURCE_DIR}/include
)

if(MSVC)
    target_compile_options(demo_system_swcs PRIVATE /W4 /WX)
else()
    target_compile_options(demo_system_swcs PRIVATE -Wall -Wextra -Werror -pedantic)
endif()
