package com.virtualcabinet.app.service

import android.Manifest
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.ConnectivityManager
import android.net.Network
import android.net.NetworkCapabilities
import android.net.NetworkRequest
import android.os.IBinder
import androidx.core.app.ActivityCompat
import androidx.core.app.NotificationCompat
import com.google.android.gms.location.LocationServices
import com.google.android.gms.location.Priority
import com.google.android.gms.tasks.CancellationTokenSource
import kotlinx.coroutines.tasks.await
import com.virtualcabinet.app.R
import com.virtualcabinet.app.data.local.AppDatabase
import com.virtualcabinet.app.data.local.LocationEntity
import com.virtualcabinet.app.model.DeviceLocationBatchRequest
import com.virtualcabinet.app.model.LocationPoint
import com.virtualcabinet.app.network.RetrofitClient
import com.virtualcabinet.app.util.SessionManager
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withTimeoutOrNull
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

class LocationService : Service() {

    private val channelId = "virtual_cabinet_location_channel"
    private var locationJob: Job? = null
    private val scope = CoroutineScope(Dispatchers.IO)
    private var db: AppDatabase? = null

    private lateinit var connectivityManager: ConnectivityManager
    private val networkCallback = object : ConnectivityManager.NetworkCallback() {
        override fun onAvailable(network: Network) {
            android.util.Log.d("VirtualCabinet", "Ağ bağlantısı geldi, senkronizasyon tetikleniyor")
            val database = db ?: return
            scope.launch {
                syncPendingLocations(database)
            }
        }
    }

    companion object {
        const val INTERVAL_MS = 20 * 60 * 1000L // 20 dakika
    }

    override fun onCreate() {
        super.onCreate()
        createNotificationChannel()
        startForeground(2, buildNotification())
        db = AppDatabase.getInstance(this)
        registerNetworkCallback()
        startLocationLoop()
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        return START_STICKY
    }

    override fun onDestroy() {
        super.onDestroy()
        locationJob?.cancel()
        connectivityManager.unregisterNetworkCallback(networkCallback)
    }

    private fun registerNetworkCallback() {
        connectivityManager = getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
        val request = NetworkRequest.Builder()
            .addCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
            .build()
        connectivityManager.registerNetworkCallback(request, networkCallback)
    }

    override fun onBind(intent: Intent?): IBinder? = null

    private fun startLocationLoop() {
        android.util.Log.d("VirtualCabinet", "LocationService döngüsü başlatılıyor")
        val database = db ?: return
        locationJob = scope.launch {
            while (true) {
                try {
                    collectCurrentLocation(database)
                    syncPendingLocations(database)
                } catch (e: Exception) {
                    android.util.Log.e("VirtualCabinet", "Konum döngüsü hatası: ${e.message}")
                }
                delay(INTERVAL_MS)
            }
        }
    }

    private suspend fun collectCurrentLocation(db: AppDatabase) {
        val fineGranted = ActivityCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED
        val coarseGranted = ActivityCompat.checkSelfPermission(this, Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED
        android.util.Log.d("VirtualCabinet", "Konum toplama başladı, fine=$fineGranted coarse=$coarseGranted")

        if (!fineGranted && !coarseGranted) {
            android.util.Log.w("VirtualCabinet", "Konum izni yok, atlanıyor")
            return
        }

        val fusedClient = LocationServices.getFusedLocationProviderClient(this)
        val request = com.google.android.gms.location.CurrentLocationRequest.Builder()
            .setPriority(Priority.PRIORITY_BALANCED_POWER_ACCURACY)
            .build()

        val location = try {
            val cancellationSource = CancellationTokenSource()
            withTimeoutOrNull(30_000) {
                fusedClient.getCurrentLocation(request, cancellationSource.token).await()
            } ?: run {
                cancellationSource.cancel()
                android.util.Log.w("VirtualCabinet", "Konum alma zaman aşımına uğradı, son bilinen konuma düşülüyor")
                fusedClient.lastLocation.await()
            }
        } catch (e: Exception) {
            android.util.Log.e("VirtualCabinet", "Konum alınamadı: ${e.message}")
            null
        } ?: return

        db.locationDao().insert(
            LocationEntity(
                latitude = location.latitude,
                longitude = location.longitude,
                recordedAt = isoNow(),
            )
        )
        android.util.Log.d("VirtualCabinet", "Konum kaydedildi: ${location.latitude}, ${location.longitude}")
    }

    private suspend fun syncPendingLocations(db: AppDatabase) {
        val serial = SessionManager.getDeviceSerial(this)
        if (serial.isNullOrEmpty()) {
            android.util.Log.w("VirtualCabinet", "Senkronizasyon atlandı: seri no yok")
            return
        }

        val pending = db.locationDao().getAll()
        android.util.Log.d("VirtualCabinet", "Senkronize edilecek kayıt sayısı: ${pending.size}")
        if (pending.isEmpty()) return

        try {
            val response = RetrofitClient.getApi(this@LocationService).sendLocations(
                DeviceLocationBatchRequest(
                    serial_number = serial,
                    locations = pending.map {
                        LocationPoint(it.latitude, it.longitude, it.recordedAt)
                    }
                )
            )
            if (response.success) {
                db.locationDao().deleteByIds(pending.map { it.id })
                android.util.Log.d("VirtualCabinet", "Konum senkronize edildi: ${pending.size} kayıt")
            }
        } catch (e: Exception) {
            android.util.Log.e("VirtualCabinet", "Konum senkronizasyonu hatası: ${e.message}")
        }
    }

    private fun isoNow(): String {
        val fmt = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss", Locale.US)
        return fmt.format(Date())
    }

    private fun createNotificationChannel() {
        val channel = NotificationChannel(
            channelId,
            "Virtual Cabinet Konum",
            NotificationManager.IMPORTANCE_LOW
        )
        getSystemService(NotificationManager::class.java).createNotificationChannel(channel)
    }

    private fun buildNotification(): Notification {
        return NotificationCompat.Builder(this, channelId)
            .setContentTitle("Virtual Cabinet")
            .setContentText("Konum takibi aktif")
            .setSmallIcon(R.mipmap.ic_launcher)
            .setPriority(NotificationCompat.PRIORITY_LOW)
            .build()
    }
}
