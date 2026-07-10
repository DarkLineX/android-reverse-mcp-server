package dev.androidmcp.service

class AndroidMcpService(
    private val stateCollector: StateCollector = StateCollector(),
    private val policy: PermissionPolicy = PermissionPolicy(),
) {
    fun handle(request: ServiceRequest): ServiceResponse {
        if (!policy.allow(request)) {
            return ServiceResponse.error(
                code = "policy_denied",
                message = "Request denied by AndroidMcp policy",
            )
        }

        return when (request.method) {
            "zygisk.get_capabilities" -> ServiceResponse.ok(stateCollector.capabilities())
            "zygisk.get_selinux" -> ServiceResponse.ok(stateCollector.selinux())
            "app.get_package_info" -> ServiceResponse.ok(stateCollector.packageInfo(request.params))
            "app.list_components" -> ServiceResponse.ok(stateCollector.components(request.params))
            "app.list_permissions" -> ServiceResponse.ok(stateCollector.permissions(request.params))
            "app.get_processes" -> ServiceResponse.ok(stateCollector.processes(request.params))
            else -> ServiceResponse.error(
                code = "unknown_method",
                message = "Unknown AndroidMcp service method: ${request.method}",
            )
        }
    }
}
