cmake_minimum_required(VERSION 3.10)
project(FopJniIntegration LANGUAGES CXX)

# Set standard C++ version if needed
# set(CMAKE_CXX_STANDARD 11)
# set(CMAKE_CXX_STANDARD_REQUIRED True)

# --- Project Structure ---
# Assuming this CMakeLists.txt is in the project root.
# Java sources are in ${CMAKE_SOURCE_DIR}/src/java
# C++ JNI sources are in ${CMAKE_SOURCE_DIR}/src/cpp
set(JAVA_SOURCE_DIR "${CMAKE_SOURCE_DIR}/src/java" CACHE PATH "Directory for Java source files")
set(CPP_SOURCE_DIR "${CMAKE_SOURCE_DIR}/src/cpp" CACHE PATH "Directory for C++ JNI source files")

message(STATUS "Project Name: ${PROJECT_NAME}")
message(STATUS "Project Source Directory: ${CMAKE_SOURCE_DIR}")
message(STATUS "Java Source Directory: ${JAVA_SOURCE_DIR}")
message(STATUS "C++ Source Directory: ${CPP_SOURCE_DIR}")

# Add the C++ subdirectory which contains the JNI library definition
if(EXISTS "${CPP_SOURCE_DIR}/CMakeLists.txt")
    add_subdirectory(${CPP_SOURCE_DIR} ${CMAKE_BINARY_DIR}/cpp_build) # Build cpp part in a separate build dir
    message(STATUS "Added C++ JNI subdirectory: ${CPP_SOURCE_DIR}")
else()
    message(WARNING "C++ JNI subdirectory or its CMakeLists.txt not found: ${CPP_SOURCE_DIR}")
endif()

# --- FOP Configuration (passed to src/cpp/CMakeLists.txt) ---
# Path to the extracted FOP distribution. This should be an absolute path or well-defined relative path.
# For this example, assuming it's in /app/lib/fop-2.11 (as per previous download steps)
set(FOP_LIB_DIR_ROOT "/app/lib/fop-2.11" CACHE PATH "Root directory of the extracted FOP distribution")
if(NOT EXISTS "${FOP_LIB_DIR_ROOT}/fop/build/fop-2.11.jar")
    message(WARNING "FOP main JAR not found at ${FOP_LIB_DIR_ROOT}/fop/build/fop-2.11.jar. Please ensure FOP is downloaded and extracted correctly.")
endif()
# The FOP_LIB_DIR_ROOT is automatically available in the subdirectory's CMakeLists.txt

# --- Testing ---
enable_testing()

# Define a directory for test outputs within the build directory
set(TEST_OUTPUT_DIR ${CMAKE_BINARY_DIR}/test_output)

# Add a custom command to create the test output directory.
# This command is attached to the fop_converter_cli target and runs after it's built.
# This ensures the directory exists before any test that uses fop_converter_cli runs.
# Note: The fop_converter_cli target is defined in src/cpp/CMakeLists.txt. 
# For this to work seamlessly, ensure that the target name is globally unique or qualify it if necessary.
# If fop_converter_cli might not be built (e.g. if src/cpp is not added), this could be problematic.
# A more robust way if fop_converter_cli is not guaranteed, might be to attach to a dummy target or use a separate script.
# However, given our setup, fop_converter_cli is expected.
if(TARGET fop_converter_cli)
    add_custom_command(
        TARGET fop_converter_cli 
        POST_BUILD
        COMMAND ${CMAKE_COMMAND} -E make_directory ${TEST_OUTPUT_DIR}
        COMMENT "Creating test output directory: ${TEST_OUTPUT_DIR}"
    )
else()
    message(WARNING "Target fop_converter_cli not found when attempting to add custom command for creating test_output directory. Test setup might be incomplete.")
    # As a fallback, create it during configure time if not tied to target, though less ideal for clean builds.
    # file(MAKE_DIRECTORY ${TEST_OUTPUT_DIR}) 
endif()


# Add the test case for FOP conversion
# $<TARGET_FILE:fop_converter_cli> gets the path to the fop_converter_cli executable
add_test(
    NAME FOPConversionTest
    COMMAND $<TARGET_FILE:fop_converter_cli>
            "${CMAKE_SOURCE_DIR}/test_data/sample.xml"  # XML first, then XSL as per main.cpp
            "${CMAKE_SOURCE_DIR}/test_data/sample.xsl"
            "${TEST_OUTPUT_DIR}/sample_output.pdf"
    WORKING_DIRECTORY ${CMAKE_BINARY_DIR} # Or CMAKE_CURRENT_BINARY_DIR if specific context needed
)
# Set a property if the test depends on the fop_converter_cli target being built.
# CTest usually infers this from $<TARGET_FILE:...>, but explicit can be clearer.
if(TARGET fop_converter_cli)
    set_tests_properties(FOPConversionTest PROPERTIES FIXTURES_SETUP fop_converter_cli)
endif()

# Add a test to check if the PDF file was created
add_test(
    NAME FOPOutputCheck
    COMMAND ${CMAKE_COMMAND} -E verify_existence "${TEST_OUTPUT_DIR}/sample_output.pdf"
)
# Make FOPOutputCheck depend on the successful completion of FOPConversionTest
set_tests_properties(FOPOutputCheck PROPERTIES DEPENDS FOPConversionTest)


# --- Packaging (Optional - Example) ---
# If you want to package your application, you might use CPack.
# include(CPack)
# cpack_add_component(application DISPLAY_NAME "FOP JNI Application" DEPENDS fop_jni)
# cpack_add_component(libraries DISPLAY_NAME "Libraries" DEPENDS fop_jni)
# cpack_add_component(fop_jars DISPLAY_NAME "FOP JARs")
#
# CPack configuration would go here (e.g., setting package name, version, etc.)
# This is highly dependent on the specific packaging needs.

# --- Instructions for Building and Running (Informational) ---
message(STATUS "--------------------------------------------------------------------------------")
message(STATUS "FopJniIntegration Project Configuration Complete.")
message(STATUS " ")
message(STATUS "To Build:")
message(STATUS "1. Create a build directory: mkdir build && cd build")
message(STATUS "2. Configure CMake: cmake .. (or cmake /path/to/project/root)")
message(STATUS "3. Build the project: cmake --build . (or make/ninja depending on generator)")
message(STATUS " ")
message(STATUS "This will build the JNI library (e.g., libfop_jni.so or fop_jni.dll) in the build/cpp_build directory.")
message(STATUS "It will also attempt to compile Java sources and generate JNI headers if a JDK is found.")
message(STATUS " ")
message(STATUS "To Run (Example - after building):")
message(STATUS "1. Ensure FOP JARs are correctly located (current config: ${FOP_LIB_DIR_ROOT}).")
message(STATUS "2. The Java FopConverter class expects the native library 'fop_jni'.")
message(STATUS "   You'll need to set java.library.path to the directory containing the compiled JNI library.")
message(STATUS "   Example from project root, assuming build in 'build/':")
message(STATUS "   java -Djava.library.path=build/cpp_build -cp src/java:${FOP_LIB_DIR_ROOT}/fop/build/fop-2.11.jar:${FOP_LIB_DIR_ROOT}/fop/lib/* com.example.fop.FopConverter")
message(STATUS "   (Adjust classpath and library path separators for your OS: ':' for Linux/macOS, ';' for Windows)")
message(STATUS "--------------------------------------------------------------------------------")
