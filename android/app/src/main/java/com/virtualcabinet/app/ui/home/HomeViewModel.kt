package com.virtualcabinet.app.ui.home

import android.app.Application
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.virtualcabinet.app.repository.DeviceRepository
import com.virtualcabinet.app.util.SessionManager
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

sealed class HomeState {
    object Idle : HomeState()
    object Loading : HomeState()
    object LoggedOut : HomeState()
    data class ChargingLoggedOut(val userName: String) : HomeState()
    data class Error(val message: String) : HomeState()
}

class HomeViewModel(application: Application) : AndroidViewModel(application) {

    val state: StateFlow<HomeState> get() = _state
    private val _state = MutableStateFlow<HomeState>(HomeState.Idle)

    private val repository = DeviceRepository(application)

    private val chargingReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context, intent: Intent) {
            if (intent.action == Intent.ACTION_POWER_CONNECTED) {
                val userName = getUserFullName()
                viewModelScope.launch {
                    try {
                        repository.autoLogout()
                    } catch (e: Exception) {
                        android.util.Log.e("VirtualCabinet", "Auto logout hatası: ${e.message}")
                    }
                    _state.value = HomeState.ChargingLoggedOut(userName)
                    delay(3000)
                    _state.value = HomeState.LoggedOut
                }
            }
        }
    }

    init {
        val filter = IntentFilter(Intent.ACTION_POWER_CONNECTED)
        application.registerReceiver(chargingReceiver, filter)
    }

    override fun onCleared() {
        super.onCleared()
        getApplication<Application>().unregisterReceiver(chargingReceiver)
    }

    fun getUserFullName(): String {
        return SessionManager.getUserFullName(getApplication()) ?: "Kullanıcı"
    }

    fun logout() {
        viewModelScope.launch {
            _state.value = HomeState.Loading
            try {
                val result = repository.logout()
                if (result.success) {
                    _state.value = HomeState.LoggedOut
                } else {
                    _state.value = HomeState.Error(result.message)
                }
            } catch (e: Exception) {
                _state.value = HomeState.Error("Sunucuya bağlanılamadı.")
            }
        }
    }
}
