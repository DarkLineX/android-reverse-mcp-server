#include "androidmcp/ipc.h"
#include "androidmcp/logging.h"

// This file intentionally keeps the Zygisk entry minimal until the build is
// wired against the target Magisk/Zygisk headers. The module layout and service
// contract are stable, while the actual zygisk::Module implementation can be
// added once the local Android NDK/Magisk headers are available.

extern "C" __attribute__((visibility("default"))) void androidmcp_module_init() {
    androidmcp::log_info("AndroidMcp Zygisk native placeholder loaded");
    androidmcp::start_control_socket();
}
