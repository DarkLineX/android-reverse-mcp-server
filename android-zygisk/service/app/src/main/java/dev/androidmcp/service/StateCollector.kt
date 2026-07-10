package dev.androidmcp.service

class StateCollector {
    fun capabilities(): Map<String, Any?> {
        return mapOf(
            "capabilities" to listOf(
                "state.device",
                "state.selinux",
                "app.package_info",
                "app.components",
                "app.permissions",
                "app.processes",
            ),
        )
    }

    fun selinux(): Map<String, Any?> {
        return mapOf(
            "status" to "not_collected",
            "note" to "Wire this to getenforce and process contexts.",
        )
    }

    fun packageInfo(params: Map<String, Any?>): Map<String, Any?> {
        return target(params) + mapOf("status" to "not_collected")
    }

    fun components(params: Map<String, Any?>): Map<String, Any?> {
        return target(params) + mapOf(
            "activities" to emptyList<Map<String, Any?>>(),
            "services" to emptyList<Map<String, Any?>>(),
            "receivers" to emptyList<Map<String, Any?>>(),
            "providers" to emptyList<Map<String, Any?>>(),
        )
    }

    fun permissions(params: Map<String, Any?>): Map<String, Any?> {
        return target(params) + mapOf("permissions" to emptyList<Map<String, Any?>>())
    }

    fun processes(params: Map<String, Any?>): Map<String, Any?> {
        return target(params) + mapOf("processes" to emptyList<Map<String, Any?>>())
    }

    private fun target(params: Map<String, Any?>): Map<String, Any?> {
        return mapOf("package" to params["package"])
    }
}
