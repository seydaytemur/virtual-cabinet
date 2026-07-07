package com.virtualcabinet.app.ui.home

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.virtualcabinet.app.util.SessionManager
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

sealed class HomeState {
    object Idle : HomeState()
    object LoggedOut : HomeState()
    data class ChargingLoggedOut(val userName: String) : HomeState()
}

class HomeViewModel(application: Application) : AndroidViewModel(application) {

    val state: StateFlow<HomeState> get() = _state
    private val _state = MutableStateFlow<HomeState>(HomeState.Idle)

    private var pollingJob: Job? = null

    init {
        // Oturum, cihaz şarja takılınca ChargingService tarafından kapatılır.
        // Burada sadece bu durumu fark edip kullanıcıya bilgi ekranı gösteriyoruz.
        pollingJob = viewModelScope.launch {
            val userName = getUserFullName()
            while (SessionManager.hasActiveSession(getApplication())) {
                delay(2000)
            }
            _state.value = HomeState.ChargingLoggedOut(userName)
            delay(3000)
            _state.value = HomeState.LoggedOut
        }
    }

    override fun onCleared() {
        super.onCleared()
        pollingJob?.cancel()
    }

    fun getUserFullName(): String {
        return SessionManager.getUserFullName(getApplication()) ?: "Kullanıcı"
    }
}
