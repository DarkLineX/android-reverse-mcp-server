package dev.androidmcp.service

class PermissionPolicy {
    fun allow(request: ServiceRequest): Boolean {
        if (request.method.startsWith("app.")) {
            return !request.params["package"].toString().isBlank()
        }
        return true
    }
}
