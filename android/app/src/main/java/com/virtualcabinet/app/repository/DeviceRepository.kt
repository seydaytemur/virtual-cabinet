package com.virtualcabinet.app.repository

import android.annotation.SuppressLint
import android.content.Context
import android.os.Build
import com.virtualcabinet.app.model.*
import com.virtualcabinet.app.network.RetrofitClient
import com.virtualcabinet.app.util.SessionManager

class DeviceRepository(private val context: Context) {

    private val api = RetrofitClient.api


    fun getDeviceSerial(): String {
        // Önce SharedPreferences'tan oku
        val saved = context.getSharedPreferences("device_prefs", Context.MODE_PRIVATE)
            .getString("serial_number", null)
        if (!saved.isNullOrEmpty()) return saved

        // Zebra'ya özel: Settings.Secure
        try {
            val serial = android.provider.Settings.Secure.getString(
                context.contentResolver,
                "serialno"
            )
            if (!serial.isNullOrEmpty() && serial != "unknown") {
                android.util.Log.d("VirtualCabinet", "Seri no (Settings.Secure): $serial")
                // Bul kaydettik, bir daha sorulmayacak
                context.getSharedPreferences("device_prefs", Context.MODE_PRIVATE)
                    .edit().putString("serial_number", serial).apply()
                return serial
            }
        } catch (e: Exception) {
            android.util.Log.e("VirtualCabinet", "Settings.Secure hata: ${e.message}")
        }

        return "UNKNOWN"
    }





    suspend fun registerDevice(): DeviceRegisterResponse {
        val serial = getDeviceSerial()
        return api.registerDevice(DeviceRegisterRequest(serial))
    }

    suspend fun checkActiveSession(): ActiveSessionResponse {
        val serial = getDeviceSerial()
        return api.getActiveSession(serial)
    }

    suspend fun login(userid: String, password: String): LoginResponse {
        val serial = getDeviceSerial()
        val response = api.login(LoginRequest(userid, password, serial))
        if (response.success && response.session_id != null && response.user_full_name != null) {
            SessionManager.saveSession(
                context = context,
                userId = userid,
                userFullName = response.user_full_name,
                deviceSerial = serial,
                sessionId = response.session_id
            )
        }
        return response
    }

    suspend fun logout(): LogoutResponse {
        val serial = getDeviceSerial()
        val response = api.logout(LogoutRequest(serial, "MANUAL"))
        if (response.success) {
            SessionManager.clearSession(context)
        }
        return response
    }

    suspend fun autoLogout(): LogoutResponse {
        val serial = getDeviceSerial()
        val response = api.logout(LogoutRequest(serial, "AUTO"))
        if (response.success) {
            SessionManager.clearSession(context)
        }
        return response
    }
}
