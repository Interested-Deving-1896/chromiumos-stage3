cmake_minimum_required(VERSION 3.24)
project(chromiumos_kde_control_plane VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(Qt6 6.4 REQUIRED COMPONENTS Widgets)
find_package(KF6CoreAddons REQUIRED)
find_package(KF6I18n REQUIRED)

set(STAGE3_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../..")
foreach(registry
    kde-source-engines.json
    qt-source-engines.json
    kport.json)
    configure_file(
        "${STAGE3_ROOT}/integrations/${registry}"
        "${CMAKE_CURRENT_BINARY_DIR}/${registry}"
        COPYONLY
    )
endforeach()

add_executable(chromiumos-kde-control-plane main.cpp)
target_link_libraries(chromiumos-kde-control-plane
    PRIVATE
        Qt6::Widgets
        KF6::CoreAddons
        KF6::I18n
)

include(GNUInstallDirs)
install(TARGETS chromiumos-kde-control-plane
    RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR})
install(FILES
    "${STAGE3_ROOT}/integrations/kde-source-engines.json"
    "${STAGE3_ROOT}/integrations/qt-source-engines.json"
    "${STAGE3_ROOT}/integrations/kport.json"
    DESTINATION ${CMAKE_INSTALL_DATADIR}/chromiumos-kde-control-plane)
