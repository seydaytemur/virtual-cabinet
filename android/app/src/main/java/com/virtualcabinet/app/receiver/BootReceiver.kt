package com.virtualcabinet.app.receiver

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import com.virtualcabinet.app.service.ChargingService

class BootReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action == Intent.ACTION_BOOT_COMPLETED) {
            val serviceIntent = Intent(context, ChargingService::class.java)
            context.startForegroundService(serviceIntent)
        }
    }
}
