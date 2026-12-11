package com.virtualcabinet.app.util

import android.content.Context

object Config {

    private const val PREF_NAME = "server_config"
    private const val KEY_SERVER_IP = "server_ip"
    private const val KEY_SERVER_PORT = "server_port"

    private const val DEFAULT_IP = "172.20.10.7"
    private const val DEFAULT_PORT = "8420"

    fun getBaseUrl(context: Context): String {
        val prefs = context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE)
        val ip = prefs.getString(KEY_SERVER_IP, DEFAULT_IP)
        val port = prefs.getString(KEY_SERVER_PORT, DEFAULT_PORT)
        return "http://$ip:$port/"
    }

    fun getServerIp(context: Context): String {
        return context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE)
            .getString(KEY_SERVER_IP, DEFAULT_IP) ?: DEFAULT_IP
    }

    fun getServerPort(context: Context): String {
        return context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE)
            .getString(KEY_SERVER_PORT, DEFAULT_PORT) ?: DEFAULT_PORT
    }

    fun setServer(context: Context, ip: String, port: String) {
        context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE).edit()
            .putString(KEY_SERVER_IP, ip.trim())
            .putString(KEY_SERVER_PORT, port.trim())
            .apply()
    }

    fun hasServerConfig(context: Context): Boolean {
        return context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE)
            .contains(KEY_SERVER_IP)
    }
}
