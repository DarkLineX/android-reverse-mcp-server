cmake_minimum_required(VERSION 3.22)
project(androidmcp_zygisk)

add_library(androidmcp_zygisk SHARED
    zygisk_entry.cpp
    bridge.cpp
    ipc.cpp
    logging.cpp
)

target_compile_features(androidmcp_zygisk PRIVATE cxx_std_20)
target_include_directories(androidmcp_zygisk PRIVATE include)

find_library(log-lib log)
target_link_libraries(androidmcp_zygisk PRIVATE ${log-lib})
