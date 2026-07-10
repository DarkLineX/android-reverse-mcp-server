#include "androidmcp/logging.h"

#include <android/log.h>

namespace androidmcp {

void log_info(const char* message) {
    __android_log_print(ANDROID_LOG_INFO, "AndroidMcp", "%s", message);
}

void log_error(const char* message) {
    __android_log_print(ANDROID_LOG_ERROR, "AndroidMcp", "%s", message);
}

}
