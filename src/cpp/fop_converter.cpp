#include <jni.h>
#include <iostream>
#include <fstream>
#include <sstream>
#include <string>

// No longer needed here as file reading is done in Java, but kept for potential future C++ side logic
// std::string readFileContent(const char* filePath) {
//     std::ifstream fileStream(filePath);
//     if (!fileStream.is_open()) {
//         std::cerr << "JNI (readFileContent): Error opening file: " << filePath << std::endl;
//         return "";
//     }
//     std::stringstream buffer;
//     buffer << fileStream.rdbuf();
//     return buffer.str();
// }

#ifdef __cplusplus
extern "C" {
#endif

/*
 * Class:     com_example_fop_FopConverter
 * Method:    nativeConvertFOToPDF
 * Signature: (Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)I
 * Takes XML, XSL, and PDF file paths.
 */
JNIEXPORT jint JNICALL Java_com_example_fop_FopConverter_nativeConvertFOToPDF
  (JNIEnv *env, jclass clazz, jstring xmlFilePathJ, jstring xslFilePathJ, jstring pdfFilePathJ) {

    const char *xmlPath = env->GetStringUTFChars(xmlFilePathJ, nullptr);
    const char *xslPath = env->GetStringUTFChars(xslFilePathJ, nullptr);
    const char *pdfPath = env->GetStringUTFChars(pdfFilePathJ, nullptr);

    if (xmlPath == nullptr || xslPath == nullptr || pdfPath == nullptr) {
        std::cerr << "JNI Error: Could not get C string from Java string inputs." << std::endl;
        if (xmlPath) env->ReleaseStringUTFChars(xmlFilePathJ, xmlPath);
        if (xslPath) env->ReleaseStringUTFChars(xslFilePathJ, xslPath);
        if (pdfPath) env->ReleaseStringUTFChars(pdfFilePathJ, pdfPath);
        return -1; // Indicate error
    }

    std::cout << "JNI: Received XML file path: " << xmlPath << std::endl;
    std::cout << "JNI: Received XSL file path: " << xslPath << std::endl;
    std::cout << "JNI: Received PDF output path: " << pdfPath << std::endl;

    // Get the FopConverter class (clazz is already provided for static methods)
    // jclass fopConverterClass = env->FindClass("com/example/fop/FopConverter");
    // if (fopConverterClass == nullptr) {
    //     std::cerr << "JNI: Could not find class com/example/fop/FopConverter." << std::endl;
    //     env->ReleaseStringUTFChars(xmlFilePathJ, xmlPath);
    //     env->ReleaseStringUTFChars(xslFilePathJ, xslPath);
    //     env->ReleaseStringUTFChars(pdfFilePathJ, pdfPath);
    //     return -1;
    // }

    // Get the static method ID for convertFOToPDF
    // Signature: (Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Z
    jmethodID convertMethod = env->GetStaticMethodID(clazz, "convertFOToPDF", "(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Z");
    if (convertMethod == nullptr) {
        std::cerr << "JNI: Could not find static method convertFOToPDF with signature (Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Z" << std::endl;
        env->ReleaseStringUTFChars(xmlFilePathJ, xmlPath);
        env->ReleaseStringUTFChars(xslFilePathJ, xslPath);
        env->ReleaseStringUTFChars(pdfFilePathJ, pdfPath);
        // env->DeleteLocalRef(fopConverterClass); // Not needed if clazz is used directly
        return -1;
    }

    // Call the static Java method
    // xmlFilePathJ, xslFilePathJ, pdfFilePathJ are already jstrings passed as arguments
    jboolean result = env->CallStaticBooleanMethod(clazz, convertMethod, xmlFilePathJ, xslFilePathJ, pdfFilePathJ);

    if (env->ExceptionCheck()) {
        std::cerr << "JNI: Exception occurred while calling static method convertFOToPDF." << std::endl;
        env->ExceptionDescribe(); // Prints a description of the exception to System.err (Java side)
        env->ExceptionClear();    // Clear the exception
        env->ReleaseStringUTFChars(xmlFilePathJ, xmlPath);
        env->ReleaseStringUTFChars(xslFilePathJ, xslPath);
        env->ReleaseStringUTFChars(pdfFilePathJ, pdfPath);
        // env->DeleteLocalRef(fopConverterClass);
        return -1; // Error
    }
    
    std::cout << "JNI: Call to Java method convertFOToPDF returned: " << (result == JNI_TRUE ? "true" : "false") << std::endl;

    // Clean up C strings
    env->ReleaseStringUTFChars(xmlFilePathJ, xmlPath);
    env->ReleaseStringUTFChars(xslFilePathJ, xslPath);
    env->ReleaseStringUTFChars(pdfFilePathJ, pdfPath);
    // env->DeleteLocalRef(fopConverterClass); // Not needed if clazz is used directly

    return (result == JNI_TRUE) ? 0 : -1; // 0 for success, -1 for failure
}

#ifdef __cplusplus
}
#endif
