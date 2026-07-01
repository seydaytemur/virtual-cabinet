package com.virtualcabinet.app.util

import android.content.Context

object SessionManager {

    private const val PREF_NAME = "virtual_cabinet_session"
    private const val KEY_USER_ID = "user_id"
    private const val KEY_USER_FULL_NAME = "user_full_name"
    private const val KEY_DEVICE_SERIAL = "device_serial"
    private const val KEY_SESSION_ID = "session_id"

    fun saveSession(context: Context, userId: String, userFullName: String, deviceSerial: String, sessionId: Int) {
        context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE).edit()
            .putString(KEY_USER_ID, userId)
            .putString(KEY_USER_FULL_NAME, userFullName)
            .putString(KEY_DEVICE_SERIAL, deviceSerial)
            .putInt(KEY_SESSION_ID, sessionId)
            .apply()
    }

    fun clearSession(context: Context) {
        context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE).edit()
            .clear()
            .apply()
    }

    fun getDeviceSerial(context: Context): String? {
        // Önce session prefs'ten dene, yoksa device_prefs'ten oku
        val fromSession = context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE)
            .getString(KEY_DEVICE_SERIAL, null)
        if (!fromSession.isNullOrEmpty()) return fromSession

        return context.getSharedPreferences("device_prefs", Context.MODE_PRIVATE)
            .getString("serial_number", null)
    }

    fun getUserFullName(context: Context): String? {
        return context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE)
            .getString(KEY_USER_FULL_NAME, null)
    }

    fun hasActiveSession(context: Context): Boolean {
        return context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE)
            .getString(KEY_USER_ID, null) != null
    }
}
