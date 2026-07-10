package dev.androidmcp.service

data class ServiceRequest(
    val method: String,
    val params: Map<String, Any?> = emptyMap(),
)

data class ServiceResponse(
    val ok: Boolean,
    val data: Map<String, Any?> = emptyMap(),
    val error: Map<String, Any?>? = null,
) {
    companion object {
        fun ok(data: Map<String, Any?>): ServiceResponse {
            return ServiceResponse(ok = true, data = data)
        }

        fun error(code: String, message: String): ServiceResponse {
            return ServiceResponse(
                ok = false,
                error = mapOf("code" to code, "message" to message),
            )
        }
    }
}
