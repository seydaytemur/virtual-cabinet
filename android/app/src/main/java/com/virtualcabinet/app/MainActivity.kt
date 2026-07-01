package com.virtualcabinet.app

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.core.content.ContextCompat
import com.virtualcabinet.app.service.ChargingService
import com.virtualcabinet.app.ui.theme.VirtualCabinetTheme

class MainActivity : ComponentActivity() {

    private val requestPermissionLauncher = registerForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) {
        // İzin verilse de verilmese de uygulamayı başlat
        startApp()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            when {
                ContextCompat.checkSelfPermission(
                    this, Manifest.permission.READ_PHONE_STATE
                ) == PackageManager.PERMISSION_GRANTED -> startApp()

                else -> requestPermissionLauncher.launch(Manifest.permission.READ_PHONE_STATE)
            }
        } else {
            startApp()
        }
    }

    private fun startApp() {
        val serviceIntent = Intent(this, ChargingService::class.java)
        startForegroundService(serviceIntent)

        setContent {
            VirtualCabinetTheme {
                AppNavigation()
            }
        }
    }
}
