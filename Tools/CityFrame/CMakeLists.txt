# The compass picture and an engine-free check of the game's sun code. A separate project: the core build does not include it.
# See README.md. Needs Python 3; only the "picture" target also needs Pillow.
cmake_minimum_required(VERSION 3.24)
project(PerfectWorldCompassPicture LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
find_package(Python3 REQUIRED COMPONENTS Interpreter)
get_filename_component(PW_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../.." ABSOLUTE)
set(PW_SKY "${PW_ROOT}/Source/PerfectWorld/Private")
set(PW_CORE "${PW_ROOT}/Source/PerfectWorldCore")

add_custom_command(OUTPUT "${CMAKE_CURRENT_BINARY_DIR}/sky_cut.inc"
    COMMAND "${Python3_EXECUTABLE}" -I "${CMAKE_CURRENT_SOURCE_DIR}/extract_sky.py" "${PW_SKY}" "${CMAKE_CURRENT_BINARY_DIR}/sky_cut.inc"
    DEPENDS extract_sky.py "${PW_SKY}/PerfectWorldSky.h" "${PW_SKY}/PerfectWorldSky.cpp" VERBATIM)
file(GLOB PW_INTERIOR CONFIGURE_DEPENDS "${PW_CORE}/Private/LaneInterior*.cpp") # the plan reads the homes inside its buildings
add_executable(CompassDump dump.cpp "${CMAKE_CURRENT_BINARY_DIR}/sky_cut.inc"
    "${PW_CORE}/Private/CityFrame.cpp" "${PW_CORE}/Private/NeighbourhoodPlan.cpp" "${PW_CORE}/Private/NeighbourhoodTraffic.cpp"
    "${PW_CORE}/Private/LaneFrontageCatalogue.cpp" "${PW_CORE}/Private/LaneTallFlatsLayout.cpp"
    "${PW_CORE}/Private/LaneStairLayout.cpp" ${PW_INTERIOR})
target_include_directories(CompassDump PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}" "${CMAKE_CURRENT_BINARY_DIR}" "${PW_CORE}/Public")
if(MSVC)
    target_compile_options(CompassDump PRIVATE /W4)
    target_compile_definitions(CompassDump PRIVATE _CRT_SECURE_NO_WARNINGS)
endif()

# Fails when the sun code's winter noon light does not travel north (-Y), or the June morning light does not travel west (-X).
enable_testing()
add_test(NAME CompassSunCheck COMMAND CompassDump)

set(PW_PICTURE "${CMAKE_CURRENT_BINARY_DIR}/compass_north_up.png")
add_custom_target(picture
    COMMAND "$<TARGET_FILE:CompassDump>" "${CMAKE_CURRENT_BINARY_DIR}/dump.txt"
    COMMAND "${Python3_EXECUTABLE}" -I "${CMAKE_CURRENT_SOURCE_DIR}/draw.py" "${CMAKE_CURRENT_BINARY_DIR}/dump.txt" "${PW_PICTURE}"
    COMMENT "Drawing ${PW_PICTURE}" VERBATIM)
