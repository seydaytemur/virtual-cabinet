package com.virtualcabinet.app

import androidx.compose.runtime.Composable
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.virtualcabinet.app.ui.home.HomeScreen
import com.virtualcabinet.app.ui.login.LoginScreen
import com.virtualcabinet.app.ui.serial.SerialInputScreen
import com.virtualcabinet.app.ui.serverconfig.ServerConfigScreen
import com.virtualcabinet.app.ui.splash.SplashScreen

@Composable
fun AppNavigation() {
    val navController = rememberNavController()

    NavHost(navController = navController, startDestination = "splash") {
        composable("splash") { SplashScreen(navController) }
        composable("login") { LoginScreen(navController) }
        composable("home") { HomeScreen(navController) }
        composable("not_recognized") { NotRecognizedScreen() }
        composable("serial_input") { SerialInputScreen(navController) }
        composable("server_config") { ServerConfigScreen(navController) }
    }
}
