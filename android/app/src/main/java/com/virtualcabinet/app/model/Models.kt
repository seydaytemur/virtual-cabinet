package com.virtualcabinet.app.model

data class DeviceRegisterRequest(val serial_number: String)
data class DeviceRegisterResponse(val recognized: Boolean, val message: String)

data class LoginRequest(val userid: String, val password: String, val device_serial: String)
data class LoginResponse(val success: Boolean, val message: String, val session_id: Int?, val user_full_name: String?)

data class LogoutRequest(val device_serial: String)
data class LogoutResponse(val success: Boolean, val message: String)

data class ActiveSessionResponse(val has_active_session: Boolean, val user_full_name: String?, val session_id: Int?)

data class LocationPoint(val latitude: Double, val longitude: Double, val recorded_at: String)
data class DeviceLocationBatchRequest(val serial_number: String, val locations: List<LocationPoint>)
data class DeviceLocationBatchResponse(val success: Boolean, val message: String? = null, val saved: Int? = null)
