package com.virtualcabinet.app.ui.serial

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavController

@Composable
fun SerialInputScreen(navController: NavController) {
    var serial by remember { mutableStateOf("") }
    var error by remember { mutableStateOf("") }
    val context = androidx.compose.ui.platform.LocalContext.current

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
                    "Cihaz Kaydı",
                    fontSize = 22.sp,
                    fontWeight = FontWeight.Bold,
                    color = Color(0xFF1A1A2E)
                )
                Text(
                    "Cihazın seri numarası okunamadı.\nCihazın arkasındaki barkodu okutun veya seri numarasını girin.",
                    fontSize = 13.sp,
                    color = Color.Gray,
                    textAlign = TextAlign.Center
                )

                OutlinedTextField(
                    value = serial,
                    onValueChange = { serial = it; error = "" },
                    label = { Text("Seri Numarası") },
                    modifier = Modifier.fillMaxWidth(),
                    singleLine = true
                )

                if (error.isNotEmpty()) {
                    Text(error, color = Color.Red, fontSize = 13.sp)
                }

                Button(
                    onClick = {
                        if (serial.isBlank()) {
                            error = "Seri numarası boş bırakılamaz."
                            return@Button
                        }
                        // SharedPreferences'a kaydet
                        context.getSharedPreferences("device_prefs", android.content.Context.MODE_PRIVATE)
                            .edit()
                            .putString("serial_number", serial.trim())
                            .apply()
                        // Splash'a geri dön, bu sefer seri no okunacak
                        navController.navigate("splash") {
                            popUpTo("serial_input") { inclusive = true }
                        }
                    },
                    modifier = Modifier.fillMaxWidth(),
                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF4361EE))
                ) {
                    Text("Onayla", color = Color.White)
                }
            }
        }
    }
}
