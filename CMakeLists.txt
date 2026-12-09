cmake_minimum_required(VERSION 3.14)
project(leet_code CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)  # 給 IDE（clangd）找 gtest 標頭

# 用系統裝的 googletest 原始碼（apt 套件 googletest 1.12.1），不用連網下載
set(GTEST_SOURCE_DIR /usr/src/googletest CACHE PATH "googletest 原始碼位置")
set(INSTALL_GTEST OFF CACHE BOOL "" FORCE)
# googletest 1.12 的 CMakeLists 寫 cmake_minimum_required(2.8)，CMake 4 會噴 deprecated 警告；
# 讓它當成 3.10 處理（CMake 4.0 起支援這個變數，舊版會忽略）
set(CMAKE_POLICY_VERSION_MINIMUM 3.10)
add_subdirectory(${GTEST_SOURCE_DIR} ${CMAKE_BINARY_DIR}/googletest EXCLUDE_FROM_ALL)
unset(CMAKE_POLICY_VERSION_MINIMUM)

enable_testing()
include(GoogleTest)

# 每一題：probN.h（解答）＋ probN_test.cpp（測試）
function(add_problem name)
    add_executable(${name}_test ${name}_test.cpp)
    target_compile_options(${name}_test PRIVATE -Wall -Wextra)
    target_link_libraries(${name}_test PRIVATE GTest::gmock_main)
    gtest_discover_tests(${name}_test)
endfunction()

add_problem(prob5)
