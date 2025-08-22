cmake_minimum_required(VERSION 3.8)
project(go2_cpp_driver)

set(CMAKE_CXX_STANDARD 17)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)

find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(nav_msgs REQUIRED)
find_package(robot_state_publisher REQUIRED)
find_package(tf2_ros REQUIRED)

add_subdirectory(unitree_sdk2)

include_directories(unitree_sdk2/include)
include_directories(unitree_sdk2/thirdparty/include)

add_executable(driver src/driver.cpp)
ament_target_dependencies(driver
    rclcpp
    std_msgs
    sensor_msgs
    nav_msgs
    robot_state_publisher
    tf2_ros
)

target_include_directories(driver PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include/${PROJECT_NAME}>)

target_link_libraries(driver unitree_sdk2)

target_compile_features(driver PUBLIC c_std_99 cxx_std_17)

install(TARGETS driver DESTINATION lib/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  set(ament_cmake_copyright_FOUND TRUE)
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
