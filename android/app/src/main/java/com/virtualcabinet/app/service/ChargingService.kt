package com.virtualcabinet.app.service

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.Intent
import android.content.IntentFilter
import android.os.IBinder
import androidx.core.app.NotificationCompat
import com.virtualcabinet.app.R
import com.virtualcabinet.app.model.DeviceRegisterRequest
import com.virtualcabinet.app.network.RetrofitClient
import com.virtualcabinet.app.receiver.ChargingReceiver
import com.virtualcabinet.app.util.SessionManager
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

class ChargingService : Service() {

    private val chargingReceiver = ChargingReceiver()
    private val channelId = "virtual_cabinet_channel"
    private var heartbeatJob: Job? = null

    override fun onCreate() {
        super.onCreate()
        createNotificationChannel()
        startForeground(1, buildNotification())

        val filter = IntentFilter().apply {
            addAction(Intent.ACTION_POWER_CONNECTED)
            addAction(Intent.ACTION_POWER_DISCONNECTED)
        }
        registerReceiver(chargingReceiver, filter)

        startHeartbeat()
    }

    private fun startHeartbeat() {
        heartbeatJob = CoroutineScope(Dispatchers.IO).launch {
            while (true) {
                val serial = SessionManager.getDeviceSerial(this@ChargingService)
                if (!serial.isNullOrEmpty()) {
                    try {
                        RetrofitClient.getApi(this@ChargingService).heartbeat(DeviceRegisterRequest(serial))
                    } catch (e: Exception) {
                        android.util.Log.e("VirtualCabinet", "Heartbeat hatası: ${e.message}")
                    }
                }
                delay(60_000)
            }
        }
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        return START_STICKY
    }

    override fun onDestroy() {
        super.onDestroy()
        unregisterReceiver(chargingReceiver)
        heartbeatJob?.cancel()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    private fun createNotificationChannel() {
        val channel = NotificationChannel(
            channelId,
            "Virtual Cabinet",
            NotificationManager.IMPORTANCE_LOW
        )
        getSystemService(NotificationManager::class.java).createNotificationChannel(channel)
    }

    private fun buildNotification(): Notification {
        return NotificationCompat.Builder(this, channelId)
            .setContentTitle("Virtual Cabinet")
            .setContentText("Cihaz izleniyor")
            .setSmallIcon(R.mipmap.ic_launcher)
            .setPriority(NotificationCompat.PRIORITY_LOW)
            .build()
    }
}
