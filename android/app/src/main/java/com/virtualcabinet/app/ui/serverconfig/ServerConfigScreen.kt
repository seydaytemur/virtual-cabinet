package com.virtualcabinet.app.ui.serverconfig

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavController
import com.virtualcabinet.app.util.Config

@Composable
fun ServerConfigScreen(navController: NavController) {
    val context = LocalContext.current
    var ip by remember { mutableStateOf(Config.getServerIp(context)) }
    var port by remember { mutableStateOf(Config.getServerPort(context)) }
    var error by remember { mutableStateOf("") }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Color(0xFF1A1A2E)),
        contentAlignment = Alignment.Center
    ) {
        Card(
            modifier = Modifier
                .fillMaxWidth()
                .padding(32.dp),
            colors = CardDefaults.cardColors(containerColor = Color.White)
        ) {
            Column(
                modifier = Modifier.padding(24.dp),
                verticalArrangement = Arrangement.spacedBy(16.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                Text(
                    "Sunucu Ayarları",
                    fontSize = 22.sp,
                    fontWeight = FontWeight.Bold,
                    color = Color(0xFF1A1A2E)
                )
                Text(
                    "Backend sunucusunun IP adresini ve portunu girin.",
                    fontSize = 13.sp,
                    color = Color.Gray
                )

                OutlinedTextField(
                    value = ip,
                    onValueChange = { ip = it; error = "" },
                    label = { Text("Sunucu IP") },
                    placeholder = { Text("192.168.1.10") },
                    modifier = Modifier.fillMaxWidth(),
                    singleLine = true,
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number)
                )

                OutlinedTextField(
                    value = port,
                    onValueChange = { port = it; error = "" },
                    label = { Text("Port") },
                    placeholder = { Text("8420") },
                    modifier = Modifier.fillMaxWidth(),
                    singleLine = true,
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number)
                )

                if (error.isNotEmpty()) {
                    Text(error, color = Color.Red, fontSize = 13.sp)
                }

                Button(
                    onClick = {
                        if (ip.isBlank()) {
                            error = "Sunucu IP boş bırakılamaz."
                            return@Button
                        }
                        if (port.isBlank()) {
                            error = "Port boş bırakılamaz."
                            return@Button
                        }
                        Config.setServer(context, ip.trim(), port.trim())
                        navController.navigate("splash") {
                            popUpTo("server_config") { inclusive = true }
                        }
                    },
                    modifier = Modifier.fillMaxWidth(),
                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF4361EE))
                ) {
                    Text("Kaydet", color = Color.White)
                }
            }
        }
    }
}
