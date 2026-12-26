package org.aurelia.mobile

import android.content.Intent
import android.content.pm.PackageManager
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val Ink = Color(0xFF080B10)
private val Panel = Color(0xFF131922)
private val Silver = Color(0xFFE6EDF5)
private val Muted = Color(0xFF8996A8)
private val Blue = Color(0xFF75B8E8)

data class LaunchableApp(val label: String, val packageName: String, val icon: android.graphics.drawable.Drawable)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { AureliaHome(::launchApp, ::loadApps) }
    }

    private fun launchApp(packageName: String) {
        packageManager.getLaunchIntentForPackage(packageName)?.let(::startActivity)
    }

    private fun loadApps(): List<LaunchableApp> {
        val intent = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
        return packageManager.queryIntentActivities(intent, PackageManager.MATCH_ALL)
            .mapNotNull { info ->
                val pkg = info.activityInfo.packageName
                if (pkg == packageName) null else LaunchableApp(
                    info.loadLabel(packageManager).toString(), pkg, info.loadIcon(packageManager)
                )
            }
            .distinctBy { it.packageName }
            .sortedBy { it.label.lowercase() }
    }
}

@Composable
private fun AureliaHome(onLaunch: (String) -> Unit, loadApps: () -> List<LaunchableApp>) {
    var apps by remember { mutableStateOf(emptyList<LaunchableApp>()) }
    var search by remember { mutableStateOf("") }
    LaunchedEffect(Unit) { apps = loadApps() }
    val visible = apps.filter { it.label.contains(search, ignoreCase = true) }

    MaterialTheme(colorScheme = darkColorScheme(
        background = Ink, surface = Panel, onBackground = Silver, onSurface = Silver,
        primary = Blue, secondary = Muted
    )) {
        BoxWithConstraints(
            Modifier.fillMaxSize().background(
                Brush.verticalGradient(listOf(Color(0xFF111A27), Ink, Color(0xFF080B10)))
            )
        ) {
            val wide = maxWidth > 600.dp
            Column(
                Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding()
                    .padding(horizontal = if (wide) 30.dp else 20.dp, vertical = 16.dp)
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Column(Modifier.weight(1f)) {
                        Text("A U R É L I A", color = Silver, fontSize = 13.sp, letterSpacing = 4.sp, fontWeight = FontWeight.SemiBold)
                        Text("OBSIDIAN", color = Muted, fontSize = 10.sp, letterSpacing = 3.sp)
                    }
                    Surface(shape = CircleShape, color = Color(0xFF1B2938)) {
                        Icon(Icons.Default.WbTwilight, null, tint = Blue, modifier = Modifier.padding(11.dp).size(20.dp))
                    }
                }
                Spacer(Modifier.height(if (wide) 34.dp else 26.dp))
                Text("Good to see you.", color = Silver, fontSize = if (wide) 34.sp else 29.sp, fontWeight = FontWeight.Light)
                Text("Your space. Your system.", color = Muted, fontSize = 14.sp)
                Spacer(Modifier.height(22.dp))
                Surface(color = Panel.copy(alpha = .92f), shape = RoundedCornerShape(22.dp), tonalElevation = 2.dp) {
                    Row(Modifier.fillMaxWidth().padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
                        Icon(Icons.Default.AutoAwesome, null, tint = Blue)
                        Spacer(Modifier.width(12.dp))
                        Column {
                            Text("LUNA", color = Silver, fontWeight = FontWeight.SemiBold, letterSpacing = 2.sp)
                            Text("AURÉLIA assistant · coming online", color = Muted, fontSize = 12.sp)
                        }
                        Spacer(Modifier.weight(1f))
                        Icon(Icons.Default.ChevronRight, null, tint = Muted)
                    }
                }
                Spacer(Modifier.height(22.dp))
                OutlinedTextField(
                    value = search, onValueChange = { search = it },
                    modifier = Modifier.fillMaxWidth(),
                    placeholder = { Text("Search your apps", color = Muted) },
                    leadingIcon = { Icon(Icons.Default.Search, null, tint = Muted) },
                    singleLine = true, shape = RoundedCornerShape(18.dp),
                    colors = OutlinedTextFieldDefaults.colors(
                        focusedBorderColor = Blue, unfocusedBorderColor = Color(0xFF283342),
                        focusedTextColor = Silver, unfocusedTextColor = Silver,
                        cursorColor = Blue
                    )
                )
                Spacer(Modifier.height(18.dp))
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("APPLICATIONS", color = Muted, fontSize = 10.sp, letterSpacing = 2.sp, modifier = Modifier.weight(1f))
                    Text("${visible.size} installed", color = Muted, fontSize = 11.sp)
                }
                Spacer(Modifier.height(10.dp))
                LazyVerticalGrid(
                    columns = GridCells.Adaptive(minSize = if (wide) 112.dp else 88.dp),
                    modifier = Modifier.weight(1f),
                    verticalArrangement = Arrangement.spacedBy(14.dp),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                    contentPadding = PaddingValues(bottom = 18.dp)
                ) {
                    items(visible, key = { it.packageName }) { app ->
                        Column(
                            Modifier.fillMaxWidth().clickable { onLaunch(app.packageName) }.padding(vertical = 8.dp),
                            horizontalAlignment = Alignment.CenterHorizontally
                        ) {
                            Surface(shape = RoundedCornerShape(19.dp), color = Panel, modifier = Modifier.size(58.dp)) {
                                Box(contentAlignment = Alignment.Center) {
                                    androidx.compose.foundation.Image(
                                        painter = androidx.compose.ui.graphics.painter.rememberDrawablePainter(app.icon),
                                        contentDescription = app.label,
                                        modifier = Modifier.size(34.dp)
                                    )
                                }
                            }
                            Spacer(Modifier.height(7.dp))
                            Text(app.label, color = Silver, fontSize = 11.sp, maxLines = 1)
                        }
                    }
                }
                Row(
                    Modifier.fillMaxWidth().background(Panel.copy(alpha = .96f), RoundedCornerShape(22.dp)).padding(vertical = 13.dp),
                    horizontalArrangement = Arrangement.SpaceEvenly,
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    DockItem(Icons.Default.Home, "Home", true) { search = "" }
                    DockItem(Icons.Default.Apps, "Apps", false) { search = "" }
                    DockItem(Icons.Default.Settings, "Settings", false) {
                        startSettings()
                    }
                }
            }
        }
    }
}

@Composable
private fun DockItem(icon: ImageVector, label: String, selected: Boolean, onClick: () -> Unit) {
    Column(Modifier.clickable(onClick = onClick), horizontalAlignment = Alignment.CenterHorizontally) {
        Icon(icon, null, tint = if (selected) Blue else Muted, modifier = Modifier.size(21.dp))
        Spacer(Modifier.height(3.dp))
        Text(label, color = if (selected) Silver else Muted, fontSize = 10.sp)
    }
}

private fun startSettings() { /* Intentionally no privileged settings changes in launcher alpha. */ }
