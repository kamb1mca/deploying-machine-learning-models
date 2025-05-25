#include <iostream>
#include <vector>
#include <string>
#include <jni.h>
#include <cstdlib> // For getenv

#ifdef _WIN32
#define PATH_SEPARATOR ';'
#else
#define PATH_SEPARATOR ':'
#endif

// These should be defined by CMake during compilation via target_compile_definitions
#ifndef FOP_LIB_DIR_ROOT_CMAKE
#define FOP_LIB_DIR_ROOT_CMAKE "/app/lib/fop-2.11" // Default fallback if not defined by CMake
#endif
#ifndef JAVA_CLASSES_OUTPUT_DIR_CMAKE
#define JAVA_CLASSES_OUTPUT_DIR_CMAKE "/app/build/cpp_build/java_classes" // Default fallback
#endif
#ifndef JNI_LIB_OUTPUT_DIR_CMAKE
#define JNI_LIB_OUTPUT_DIR_CMAKE "/app/build/cpp_build" // Default fallback
#endif


void print_usage(const std::string& app_name) {
    std::cerr << "Usage: " << app_name << " <xml_file_path> <xsl_file_path> <output_pdf_path>" << std::endl;
}

int main(int argc, char *argv[]) {
    std::cout << "CLI log: Application started." << std::endl;
    std::vector<std::string> cli_args;
    for (int i = 1; i < argc; ++i) {
        cli_args.push_back(argv[i]);
    }

    if (cli_args.size() != 3) {
        std::cerr << "CLI Error: Incorrect number of arguments. Expected 3, got " << cli_args.size() << "." << std::endl;
        print_usage(argv[0]);
        return 1;
    }

    std::string xml_file_path = cli_args[0];
    std::string xsl_file_path = cli_args[1];
    std::string output_pdf_path = cli_args[2];

    std::cout << "CLI log: Arguments parsed:" << std::endl;
    std::cout << "  XML File Path: " << xml_file_path << std::endl;
    std::cout << "  XSL File Path: " << xsl_file_path << std::endl;
    std::cout << "  Output PDF Path: " << output_pdf_path << std::endl;

    JavaVM *jvm = nullptr;
    JNIEnv *env = nullptr;
    JavaVMInitArgs vm_args;
    JavaVMOption* options = new JavaVMOption[2]; 
    jint result_code = 1; // Default to error

    // Construct classpath string
    std::string fop_lib_dir_root = FOP_LIB_DIR_ROOT_CMAKE;
    std::string fop_main_jar = fop_lib_dir_root + "/fop/build/fop-2.11.jar";
    std::string fop_deps_dir = fop_lib_dir_root + "/fop/lib/";
    
    std::string classpath_str_val = fop_main_jar;
    classpath_str_val += PATH_SEPARATOR + fop_deps_dir + "xmlgraphics-commons-2.11.jar";
    classpath_str_val += PATH_SEPARATOR + fop_deps_dir + "commons-logging-1.3.0.jar";
    classpath_str_val += PATH_SEPARATOR + fop_deps_dir + "commons-io-2.17.0.jar";
    classpath_str_val += PATH_SEPARATOR + fop_deps_dir + "xml-apis-1.4.01.jar";
    classpath_str_val += PATH_SEPARATOR + fop_deps_dir + "xml-apis-ext-1.3.04.jar";
    classpath_str_val += PATH_SEPARATOR + fop_deps_dir + "fontbox-3.0.3.jar";
    classpath_str_val += PATH_SEPARATOR + fop_deps_dir + "pdfbox-io-3.0.3.jar";
    // All batik jars
    const char* batik_jars[] = {
        "batik-anim-1.19.jar", "batik-awt-util-1.19.jar", "batik-bridge-1.19.jar",
        "batik-codec-1.19.jar", "batik-constants-1.19.jar", "batik-css-1.19.jar",
        "batik-dom-1.19.jar", "batik-ext-1.19.jar", "batik-extension-1.19.jar",
        "batik-gvt-1.19.jar", "batik-i18n-1.19.jar", "batik-parser-1.19.jar",
        "batik-script-1.19.jar", "batik-shared-resources-1.19.jar", "batik-svg-dom-1.19.jar",
        "batik-svggen-1.19.jar", "batik-transcoder-1.19.jar", "batik-util-1.19.jar", "batik-xml-1.19.jar"
    };
    for (const char* jar : batik_jars) {
        classpath_str_val += PATH_SEPARATOR;
        classpath_str_val += fop_deps_dir;
        classpath_str_val += jar;
    }
    
    std::string java_classes_dir = JAVA_CLASSES_OUTPUT_DIR_CMAKE;
    classpath_str_val += PATH_SEPARATOR + java_classes_dir;

    std::string full_classpath_option = "-Djava.class.path=" + classpath_str_val;
    options[0].optionString = const_cast<char*>(full_classpath_option.c_str());
    
    std::string lib_path_option_str = "-Djava.library.path=" JNI_LIB_OUTPUT_DIR_CMAKE;
    options[1].optionString = const_cast<char*>(lib_path_option_str.c_str());

    vm_args.version = JNI_VERSION_1_8;
    vm_args.nOptions = 2;
    vm_args.options = options;
    vm_args.ignoreUnrecognized = false;

    std::cout << "CLI log: Initializing JVM..." << std::endl;
    std::cout << "  Classpath: " << options[0].optionString << std::endl;
    std::cout << "  Library path: " << options[1].optionString << std::endl;

    jint res = JNI_CreateJavaVM(&jvm, (void**)&env, &vm_args);
    delete[] options; // Clean up options array

    if (res != JNI_OK) {
        std::cerr << "CLI Error: Failed to create Java VM. JNI_CreateJavaVM returned error code: " << res << std::endl;
        // Specific error messages based on JNI error codes:
        if (res == JNI_ERR) std::cerr << "  (JNI_ERR: unknown error)" << std::endl;
        if (res == JNI_EDETACHED) std::cerr << "  (JNI_EDETACHED: thread detached from the VM)" << std::endl;
        if (res == JNI_EVERSION) std::cerr << "  (JNI_EVERSION: JNI version error)" << std::endl;
        if (res == JNI_ENOMEM) std::cerr << "  (JNI_ENOMEM: not enough memory)" << std::endl;
        if (res == JNI_EEXIST) std::cerr << "  (JNI_EEXIST: VM already created)" << std::endl;
        if (res == JNI_EINVAL) std::cerr << "  (JNI_EINVAL: invalid arguments)" << std::endl;
        return 1;
    }
    std::cout << "CLI log: JVM initialized successfully." << std::endl;

    jclass fopConverterClass = env->FindClass("com/example/fop/FopConverter");
    if (fopConverterClass == nullptr) {
        std::cerr << "CLI Error: Could not find Java class 'com/example/fop/FopConverter'." << std::endl;
        if(env->ExceptionCheck()) env->ExceptionDescribe();
        jvm->DestroyJavaVM();
        return 1;
    }
    std::cout << "CLI log: Found FopConverter class." << std::endl;

    jmethodID nativeConvertMethod = env->GetStaticMethodID(fopConverterClass, "nativeConvertFOToPDF", "(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I");
    if (nativeConvertMethod == nullptr) {
        std::cerr << "CLI Error: Could not find static Java method 'nativeConvertFOToPDF(String, String, String)' in FopConverter class." << std::endl;
        if(env->ExceptionCheck()) env->ExceptionDescribe();
        jvm->DestroyJavaVM();
        return 1;
    }
    std::cout << "CLI log: Found nativeConvertFOToPDF method." << std::endl;

    jstring xmlPathJ = env->NewStringUTF(xml_file_path.c_str());
    jstring xslPathJ = env->NewStringUTF(xsl_file_path.c_str());
    jstring pdfPathJ = env->NewStringUTF(output_pdf_path.c_str());

    if (xmlPathJ == nullptr || xslPathJ == nullptr || pdfPathJ == nullptr) {
        std::cerr << "CLI Error: Failed to create Java strings for file paths." << std::endl;
        if(env->ExceptionCheck()) env->ExceptionDescribe();
        // Ensure already created jstrings are deleted if some failed
        if(xmlPathJ) env->DeleteLocalRef(xmlPathJ);
        if(xslPathJ) env->DeleteLocalRef(xslPathJ);
        if(pdfPathJ) env->DeleteLocalRef(pdfPathJ);
        jvm->DestroyJavaVM();
        return 1;
    }

    std::cout << "CLI log: Attempting PDF conversion with XSL='" << xsl_file_path << "', XML='" << xml_file_path << "'..." << std::endl;
    jint conversion_jni_result = env->CallStaticIntMethod(fopConverterClass, nativeConvertMethod, xmlPathJ, xslPathJ, pdfPathJ);
    
    bool conversion_succeeded = false;
    if (env->ExceptionCheck()) {
        std::cerr << "CLI Error: Exception occurred during JNI call to nativeConvertFOToPDF." << std::endl;
        env->ExceptionDescribe(); // This prints to Java's System.err, which might be redirected.
        env->ExceptionClear();
        conversion_succeeded = false;
    } else {
        conversion_succeeded = (conversion_jni_result == 0);
    }
    
    std::cout << "CLI log: Conversion process completed (JNI result code: " << conversion_jni_result 
              << ", Success: " << (conversion_succeeded ? "true" : "false") << ")." << std::endl;

    env->DeleteLocalRef(xmlPathJ);
    env->DeleteLocalRef(xslPathJ);
    env->DeleteLocalRef(pdfPathJ);
    // No need to DeleteLocalRef for fopConverterClass as FindClass returns a global reference implicitly,
    // or a local one that's fine until JVM shutdown for this app structure.
    // However, it's good practice for long-running apps or complex JNI. For this CLI, it's okay.

    std::cout << "CLI log: Shutting down JVM..." << std::endl;
    jvm->DestroyJavaVM();
    std::cout << "CLI log: JVM shut down." << std::endl;

    if (conversion_succeeded) {
        std::cout << "CLI: PDF conversion successful." << std::endl;
        result_code = 0;
    } else {
        std::cerr << "CLI Error: PDF conversion failed. Check logs for details from Java/JNI side." << std::endl;
        result_code = 1;
    }

    return result_code;
}
