package com.virtualcabinet.app.ui.splash


import androidx.compose.foundation.background
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.*
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.NavController

@Composable
fun SplashScreen(navController: NavController, viewModel: SplashViewModel = viewModel()) {
    val state by viewModel.state.collectAsState()

    LaunchedEffect(state) {
        when (state) {
            SplashState.NavigateToLogin -> navController.navigate("login") {
                popUpTo("splash") { inclusive = true }
            }
            SplashState.NavigateToHome -> navController.navigate("home") {
                popUpTo("splash") { inclusive = true }
            }
            SplashState.DeviceNotRecognized -> navController.navigate("not_recognized") {
                popUpTo("splash") { inclusive = true }
            }
            SplashState.NavigateToSerialInput -> navController.navigate("serial_input") {
                popUpTo("splash") { inclusive = true }
            }
            else -> {}
        }
    }


    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Color(0xFF1A1A2E))
            .combinedClickable(
                interactionSource = remember { MutableInteractionSource() },
                indication = null,
                onClick = {},
                onLongClick = {
                    navController.navigate("server_config")
                }
            ),
        contentAlignment = Alignment.Center
    ) {
        Column(
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(24.dp)
        ) {
            Text(
                text = "Virtual Cabinet",
                color = Color.White,
                fontSize = 28.sp,
                fontWeight = FontWeight.Bold
            )
            CircularProgressIndicator(color = Color(0xFF4361EE))
        }
    }
}
