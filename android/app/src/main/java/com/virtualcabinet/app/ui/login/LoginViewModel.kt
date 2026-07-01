package com.virtualcabinet.app.ui.login


import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.virtualcabinet.app.repository.DeviceRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

sealed class LoginState {
    object Idle : LoginState()
    object Loading : LoginState()
    data class Success(val userFullName: String) : LoginState()
    data class Error(val message: String) : LoginState()
}

class LoginViewModel(application: Application) : AndroidViewModel(application) {

    val state: StateFlow<LoginState> get() = _state
    private val _state = MutableStateFlow<LoginState>(LoginState.Idle)

    private val repository = DeviceRepository(application)

    fun login(userid: String, password: String) {
        if (userid.isBlank() || password.isBlank()) {
            _state.value = LoginState.Error("Kullanıcı ID ve şifre boş bırakılamaz.")
            return
        }
        viewModelScope.launch {
            _state.value = LoginState.Loading
            try {
                val result = repository.login(userid, password)
                if (result.success && result.user_full_name != null) {
                    _state.value = LoginState.Success(result.user_full_name)
                } else {
                    _state.value = LoginState.Error(result.message)
                }
            } catch (e: Exception) {
                _state.value = LoginState.Error("Sunucuya bağlanılamadı.")
            }
        }
    }
}
