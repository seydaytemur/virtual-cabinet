package com.virtualcabinet.app.ui.splash

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.virtualcabinet.app.repository.DeviceRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

sealed class SplashState {
    object Loading : SplashState()
    object NavigateToLogin : SplashState()
    object NavigateToHome : SplashState()
    object DeviceNotRecognized : SplashState()
    object NavigateToSerialInput : SplashState()
}

class SplashViewModel(application: Application) : AndroidViewModel(application) {

    val state: StateFlow<SplashState> get() = _state
    private val _state = MutableStateFlow<SplashState>(SplashState.Loading)

    private val repository = DeviceRepository(application)

    init {
        checkDevice()
    }

    private fun checkDevice() {
        viewModelScope.launch {
            try {
                val serial = repository.getDeviceSerial()
                android.util.Log.d("VirtualCabinet", "Seri no: $serial")

                if (serial == "UNKNOWN") {
                    _state.value = SplashState.NavigateToSerialInput
                    return@launch
                }

                val registerResult = repository.registerDevice()
                android.util.Log.d("VirtualCabinet", "Register: ${registerResult.recognized} - ${registerResult.message}")

                if (!registerResult.recognized) {
                    _state.value = SplashState.DeviceNotRecognized
                    return@launch
                }

                val sessionResult = repository.checkActiveSession()
                if (sessionResult.has_active_session) {
                    _state.value = SplashState.NavigateToHome
                } else {
                    _state.value = SplashState.NavigateToLogin
                }
            } catch (e: Exception) {
                android.util.Log.e("VirtualCabinet", "Hata: ${e.message}")
                _state.value = SplashState.NavigateToLogin
            }
        }
    }
}
