cmake_minimum_required(VERSION 3.14)
set(CMAKE_CXX_STANDARD 17)

set(PROJECT_NAME "low_level")
project(${PROJECT_NAME})

option(BUILD_SHARED_LIBS "" OFF)
option(CPR_ENABLE_SSL "" OFF)
option(CPR_CURL_USE_LIBPSL "" OFF)

include(FetchContent)
FetchContent_Declare(
  json
  DOWNLOAD_EXTRACT_TIMESTAMP OFF
  URL "https://github.com/nlohmann/json/releases/download/v3.12.0/json.tar.xz")
FetchContent_Declare(
  cpr
  DOWNLOAD_EXTRACT_TIMESTAMP OFF
  URL "https://github.com/libcpr/cpr/archive/refs/tags/1.15.1.tar.gz")
FetchContent_Declare(
  eigen
  DOWNLOAD_EXTRACT_TIMESTAMP OFF
  URL "https://gitlab.com/libeigen/eigen/-/archive/5.0.1/eigen-5.0.1.tar.gz")
FetchContent_MakeAvailable(json eigen cpr)
if(MINGW)
  set(_orig_suffixes "${CMAKE_FIND_LIBRARY_SUFFIXES}")
  set(CMAKE_FIND_LIBRARY_SUFFIXES .a)
endif()
find_package(OpenMP REQUIRED COMPONENTS CXX)
if(MINGW)
  set(CMAKE_FIND_LIBRARY_SUFFIXES "${_orig_suffixes}")
  set_property(TARGET OpenMP::OpenMP_CXX APPEND PROPERTY INTERFACE_LINK_LIBRARIES dl)
endif()

add_executable(${PROJECT_NAME} ${PROJECT_NAME}.cpp)
target_link_libraries(${PROJECT_NAME} nlohmann_json::nlohmann_json cpr::cpr
                      Eigen3::Eigen OpenMP::OpenMP_CXX)
if(MINGW)
  target_link_options(${PROJECT_NAME} PRIVATE -static)
endif()
