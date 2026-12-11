package com.virtualcabinet.app.receiver

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import androidx.core.app.NotificationCompat
import com.virtualcabinet.app.MainActivity
import com.virtualcabinet.app.R
import com.virtualcabinet.app.model.DeviceRegisterRequest
import com.virtualcabinet.app.model.LogoutRequest
import com.virtualcabinet.app.network.RetrofitClient
import com.virtualcabinet.app.util.SessionManager
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

class ChargingReceiver : BroadcastReceiver() {

    override fun onReceive(context: Context, intent: Intent) {
        val serial = SessionManager.getDeviceSerial(context) ?: return

        when (intent.action) {
            Intent.ACTION_POWER_CONNECTED -> {
                // Şarja takıldı → aktif oturum varsa otomatik logout
                if (SessionManager.hasActiveSession(context)) {
                    CoroutineScope(Dispatchers.IO).launch {
                        try {
                            RetrofitClient.getApi(context).logout(LogoutRequest(serial))
                            SessionManager.clearSession(context)
                        } catch (e: Exception) {
                            android.util.Log.e("VirtualCabinet", "Auto logout hatası: ${e.message}")
                        }
                    }
                }
            }

            Intent.ACTION_POWER_DISCONNECTED -> {
                // Şarjdan çıktı → backend'e bildir (cihaz OUT)
                CoroutineScope(Dispatchers.IO).launch {
                    try {
                        RetrofitClient.getApi(context).deviceUnplugged(DeviceRegisterRequest(serial))
                    } catch (e: Exception) {
                        android.util.Log.e("VirtualCabinet", "Unplugged bildirim hatası: ${e.message}")
                    }

                    // 30 saniye bekle, hala oturum yoksa bildirim gönder
                    delay(30_000)
                    if (!SessionManager.hasActiveSession(context)) {
                        showLoginNotification(context)
                    }
                }
            }
        }
    }

    private fun showLoginNotification(context: Context) {
        val channelId = "vc_login_reminder"
        val manager = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager

        val channel = NotificationChannel(
            channelId,
            "Giriş Hatırlatıcı",
            NotificationManager.IMPORTANCE_HIGH
        )
        manager.createNotificationChannel(channel)

        val tapIntent = Intent(context, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK
        }
        val pendingIntent = PendingIntent.getActivity(
            context, 0, tapIntent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )

        val notification = NotificationCompat.Builder(context, channelId)
            .setSmallIcon(R.mipmap.ic_launcher)
            .setContentTitle("Virtual Cabinet")
            .setContentText("Cihazı kullanmaya başlamak için giriş yapın.")
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setAutoCancel(true)
            .setContentIntent(pendingIntent)
            .build()

        manager.notify(2, notification)
    }
}
