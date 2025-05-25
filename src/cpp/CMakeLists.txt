cmake_minimum_required(VERSION 3.10)
project(fop_jni CXX)

# --- JNI Configuration ---
# Find JNI (Java Native Interface)
find_package(JNI REQUIRED)

if (NOT JNI_FOUND)
    message(FATAL_ERROR "JNI not found. Please ensure JDK is installed and JNI_INCLUDE_DIRS and JNI_LIBRARIES are set.")
else()
    message(STATUS "JNI_INCLUDE_DIRS: ${JNI_INCLUDE_DIRS}")
    message(STATUS "JNI_LIBRARIES: ${JNI_LIBRARIES}")
endif()

# --- Java Executable and FOP JARs ---
# These paths will be passed from the root CMakeLists.txt or configured externally
# For now, placeholders or direct paths if known and stable.
# The FOP JARs are expected to be in /app/lib/fop-2.11/
set(FOP_LIB_DIR_ROOT "/app/lib/fop-2.11" CACHE PATH "Root directory of the extracted FOP distribution")
set(FOP_MAIN_JAR "${FOP_LIB_DIR_ROOT}/fop/build/fop-2.11.jar")
set(FOP_DEPS_DIR "${FOP_LIB_DIR_ROOT}/fop/lib")

# List of FOP dependency JARs (can be globbed if CMake version allows and files are present at configure time)
# For now, listing them explicitly based on prior knowledge.
# This list might need adjustment based on actual runtime dependencies.
set(FOP_DEPENDENCY_JARS
    "${FOP_DEPS_DIR}/xmlgraphics-commons-2.11.jar"
    "${FOP_DEPS_DIR}/commons-logging-1.3.0.jar"
    "${FOP_DEPS_DIR}/commons-io-2.17.0.jar"
    "${FOP_DEPS_DIR}/xml-apis-1.4.01.jar"
    "${FOP_DEPS_DIR}/xml-apis-ext-1.3.04.jar"
    # Batik JARs (essential for SVG handling, which FOP uses)
    "${FOP_DEPS_DIR}/batik-anim-1.19.jar"
    "${FOP_DEPS_DIR}/batik-awt-util-1.19.jar"
    "${FOP_DEPS_DIR}/batik-bridge-1.19.jar"
    "${FOP_DEPS_DIR}/batik-codec-1.19.jar"
    "${FOP_DEPS_DIR}/batik-constants-1.19.jar"
    "${FOP_DEPS_DIR}/batik-css-1.19.jar"
    "${FOP_DEPS_DIR}/batik-dom-1.19.jar"
    "${FOP_DEPS_DIR}/batik-ext-1.19.jar"
    "${FOP_DEPS_DIR}/batik-extension-1.19.jar"
    "${FOP_DEPS_DIR}/batik-gvt-1.19.jar"
    "${FOP_DEPS_DIR}/batik-i18n-1.19.jar"
    "${FOP_DEPS_DIR}/batik-parser-1.19.jar"
    "${FOP_DEPS_DIR}/batik-script-1.19.jar"
    "${FOP_DEPS_DIR}/batik-shared-resources-1.19.jar"
    "${FOP_DEPS_DIR}/batik-svg-dom-1.19.jar"
    "${FOP_DEPS_DIR}/batik-svggen-1.19.jar"
    "${FOP_DEPS_DIR}/batik-transcoder-1.19.jar"
    "${FOP_DEPS_DIR}/batik-util-1.19.jar"
    "${FOP_DEPS_DIR}/batik-xml-1.19.jar"
    # PDFBox/FontBox (for font handling)
    "${FOP_DEPS_DIR}/fontbox-3.0.3.jar"
    "${FOP_DEPS_DIR}/pdfbox-io-3.0.3.jar"
)

# Construct classpath
set(FOP_CLASSPATH "${FOP_MAIN_JAR}")
foreach(jar_file ${FOP_DEPENDENCY_JARS})
    set(FOP_CLASSPATH "${FOP_CLASSPATH}:${jar_file}") # Use ':' for Linux/macOS, ';' for Windows
endforeach()
message(STATUS "FOP_CLASSPATH: ${FOP_CLASSPATH}")

# --- JNI Library ---
add_library(fop_jni SHARED fop_converter.cpp)

# Include JNI headers
target_include_directories(fop_jni PRIVATE ${JNI_INCLUDE_DIRS})

# Link with JVM libraries (specifics might vary by system/CMake version)
# JNI_LIBRARIES should provide the necessary link flags/libraries
target_link_libraries(fop_jni PRIVATE ${JNI_LIBRARIES})

# --- Java Compilation (Example - usually handled by Gradle/Maven) ---
# This is a placeholder to show how CMake *could* try to compile Java
# In a real project, a dedicated Java build system is preferred.
# Find Java compiler
find_package(Java COMPONENTS Development)
if (Java_JAVA_EXECUTABLE AND Java_JAVAC_EXECUTABLE)
    message(STATUS "Java compiler found: ${Java_JAVAC_EXECUTABLE}")
    set(JAVA_SOURCE_DIR "${CMAKE_SOURCE_DIR}/../java") # Path to com/example/fop/FopConverter.java
    set(JAVA_CLASS_OUTPUT_DIR "${CMAKE_BINARY_DIR}/java_classes")
    file(MAKE_DIRECTORY ${JAVA_CLASS_OUTPUT_DIR})

    # Add a custom command to compile the Java source file
    # This is a simplified example. Real Java compilation is more complex.
    add_custom_command(
        OUTPUT ${JAVA_CLASS_OUTPUT_DIR}/com/example/fop/FopConverter.class
        COMMAND ${Java_JAVAC_EXECUTABLE} -d ${JAVA_CLASS_OUTPUT_DIR} -cp "${FOP_CLASSPATH}" ${JAVA_SOURCE_DIR}/com/example/fop/FopConverter.java
        DEPENDS ${JAVA_SOURCE_DIR}/com/example/fop/FopConverter.java
        COMMENT "Compiling Java source"
    )
    add_custom_target(CompileJava ALL DEPENDS ${JAVA_CLASS_OUTPUT_DIR}/com/example/fop/FopConverter.class)
    
    # Generate JNI headers (e.g., using javah or javac -h)
    # This step is crucial for type safety between Java and C++
    set(JNI_HEADER_OUTPUT_DIR "${CMAKE_BINARY_DIR}/jni_headers")
    file(MAKE_DIRECTORY ${JNI_HEADER_OUTPUT_DIR})
    add_custom_command(
        OUTPUT ${JNI_HEADER_OUTPUT_DIR}/com_example_fop_FopConverter.h
        COMMAND ${Java_JAVAC_EXECUTABLE} -h ${JNI_HEADER_OUTPUT_DIR} -cp "${JAVA_CLASS_OUTPUT_DIR}" ${JAVA_SOURCE_DIR}/com/example/fop/FopConverter.java
        DEPENDS ${JAVA_CLASS_OUTPUT_DIR}/com/example/fop/FopConverter.class
        COMMENT "Generating JNI headers"
    )
    add_custom_target(GenerateJNIHeaders ALL DEPENDS ${JNI_HEADER_OUTPUT_DIR}/com_example_fop_FopConverter.h)
    
    # Ensure JNI headers are available for the C++ build
    target_include_directories(fop_jni PRIVATE ${JNI_HEADER_OUTPUT_DIR})
    add_dependencies(fop_jni GenerateJNIHeaders)

else()
    message(WARNING "Java compiler (javac) not found. Java sources and JNI headers will not be compiled/generated by CMake.")
endif()

# --- Installation (Optional) ---
# install(TARGETS fop_jni DESTINATION lib)
# install(FILES ${FOP_MAIN_JAR} DESTINATION lib) # Example, better to handle dependencies properly
# foreach(dep_jar ${FOP_DEPENDENCY_JARS})
#    install(FILES ${dep_jar} DESTINATION lib)
# endforeach()

# --- Testing (Example using CTest) ---
# enable_testing()
# add_executable(run_fop_test main_test.cpp) # Assuming a C++ test runner
# target_link_libraries(run_fop_test fop_jni)
# add_test(NAME FopConversionTest COMMAND run_fop_test)
#
# To run the Java part, you might need a custom test command:
# add_test(NAME FopJavaTest
#          COMMAND ${Java_JAVA_EXECUTABLE} -cp "${JAVA_CLASS_OUTPUT_DIR}:${FOP_CLASSPATH}" -Djava.library.path=${CMAKE_LIBRARY_OUTPUT_DIRECTORY} com.example.fop.FopConverter
# )
# add_dependencies(FopJavaTest CompileJava fop_jni)


# --- CLI Application ---
add_executable(fop_converter_cli main.cpp)

# Link CLI with fop_jni if it's intended to use JNI functions.
# For now, main.cpp is self-contained for argument parsing,
# but linking is good practice for future JNI calls.
target_link_libraries(fop_converter_cli PRIVATE fop_jni)

# --- Definitions for main.cpp (CLI) ---
# Path to the root of the FOP distribution (used in main.cpp to find JARs)
set(FOP_LIB_DIR_ROOT_CMAKE_DEF ${FOP_LIB_DIR_ROOT})

# Path to where FopConverter.class is compiled by the custom Java compilation command
# CMAKE_BINARY_DIR in this context (src/cpp/CMakeLists.txt) usually refers to the build output for this specific subdirectory
# e.g. /app/build/cpp_build if the root CMakeLists.txt does add_subdirectory(src/cpp cpp_build)
set(JAVA_CLASSES_OUTPUT_DIR_CMAKE_DEF "${CMAKE_CURRENT_BINARY_DIR}/java_classes")

# Path to where libfop_jni.so (or .dll) is built.
# CMAKE_CURRENT_BINARY_DIR is typically where shared libraries from the current CMakeLists.txt are placed.
set(JNI_LIB_OUTPUT_DIR_CMAKE_DEF ${CMAKE_CURRENT_BINARY_DIR})

# Pass these paths and the FOP classpath to the fop_converter_cli target
target_compile_definitions(fop_converter_cli PRIVATE
    "FOP_LIB_DIR_ROOT_CMAKE=\"${FOP_LIB_DIR_ROOT_CMAKE_DEF}\""
    "FOP_CLASSPATH_CMAKE=\"${FOP_CLASSPATH}\""  # FOP_CLASSPATH is already constructed above
    "JAVA_CLASSES_OUTPUT_DIR_CMAKE=\"${JAVA_CLASSES_OUTPUT_DIR_CMAKE_DEF}\""
    "JNI_LIB_OUTPUT_DIR_CMAKE=\"${JNI_LIB_OUTPUT_DIR_CMAKE_DEF}\""
)

message(STATUS "Configuration for fop_jni library and fop_converter_cli complete.")
message(STATUS "fop_converter_cli will be compiled with:")
message(STATUS "  FOP_LIB_DIR_ROOT_CMAKE=${FOP_LIB_DIR_ROOT_CMAKE_DEF}")
message(STATUS "  FOP_CLASSPATH_CMAKE=${FOP_CLASSPATH}")
message(STATUS "  JAVA_CLASSES_OUTPUT_DIR_CMAKE=${JAVA_CLASSES_OUTPUT_DIR_CMAKE_DEF}")
message(STATUS "  JNI_LIB_OUTPUT_DIR_CMAKE=${JNI_LIB_OUTPUT_DIR_CMAKE_DEF}")
message(STATUS "To build: cd to build directory, run 'cmake /path/to/src/cpp' then 'cmake --build .'")
message(STATUS "Ensure FOP JARs are at: ${FOP_LIB_DIR_ROOT}")
message(STATUS "Java sources expected at: ${CMAKE_SOURCE_DIR}/../java")
message(STATUS "Compiled Java classes will be in: ${CMAKE_BINARY_DIR}/java_classes")
message(STATUS "Generated JNI headers will be in: ${CMAKE_BINARY_DIR}/jni_headers")
