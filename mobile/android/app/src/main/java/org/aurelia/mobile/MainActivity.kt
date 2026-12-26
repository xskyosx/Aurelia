package org.aurelia.mobile

import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.Canvas as AndroidCanvas
import android.os.Bundle
import android.provider.Settings
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.delay
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

private val Ink = Color(0xFF070A10)
private val Panel = Color(0xFF111925)
private val Panel2 = Color(0xFF192536)
private val Silver = Color(0xFFEAF0F7)
private val Muted = Color(0xFF91A0B3)
private val Ice = Color(0xFF83C8F4)
private val Violet = Color(0xFFB6A0F6)
private val Mint = Color(0xFF83DCC3)

data class LaunchableApp(val label: String, val packageName: String, val icon: Bitmap?)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            AureliaHome(
                onLaunch = ::launchApp,
                loadApps = ::loadApps,
                onSettings = { startActivity(Intent(Settings.ACTION_SETTINGS)) },
                onSystemPage = ::openSystemPage
            )
        }
    }

    private fun launchApp(packageName: String) {
        packageManager.getLaunchIntentForPackage(packageName)?.let(::startActivity)
    }

    private fun openSystemPage(action: String) {
        runCatching { startActivity(Intent(action)) }
            .onFailure { startActivity(Intent(Settings.ACTION_SETTINGS)) }
    }

    private fun loadApps(): List<LaunchableApp> {
        val intent = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
        return packageManager.queryIntentActivities(intent, 0).mapNotNull { info ->
            val pkg = info.activityInfo.packageName
            if (pkg == packageName) null else {
                val bitmap = runCatching {
                    val drawable = packageManager.getApplicationIcon(pkg)
                    Bitmap.createBitmap(96, 96, Bitmap.Config.ARGB_8888).also { image ->
                        val canvas = AndroidCanvas(image)
                        drawable.setBounds(0, 0, canvas.width, canvas.height)
                        drawable.draw(canvas)
                    }
                }.getOrNull()
                LaunchableApp(info.loadLabel(packageManager).toString(), pkg, bitmap)
            }
        }.distinctBy { it.packageName }.sortedBy { it.label.lowercase() }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun AureliaHome(
    onLaunch: (String) -> Unit,
    loadApps: () -> List<LaunchableApp>,
    onSettings: () -> Unit,
    onSystemPage: (String) -> Unit
) {
    val context = LocalContext.current
    val preferences = remember(context) { context.getSharedPreferences("aurelia_preferences", Context.MODE_PRIVATE) }
    var apps by remember { mutableStateOf(emptyList<LaunchableApp>()) }
    var search by remember { mutableStateOf("") }
    var selectedTab by remember { mutableStateOf("Home") }
    var category by remember { mutableStateOf("All") }
    var showSettings by remember { mutableStateOf(false) }
    var showLuna by remember { mutableStateOf(false) }
    var buildTaps by remember { mutableIntStateOf(0) }
    var showAfterDark by remember { mutableStateOf(false) }
    var accentChoice by remember { mutableStateOf(preferences.getString("accent", "Ice") ?: "Ice") }
    var wallpaperChoice by remember { mutableStateOf(preferences.getString("wallpaper", "Aurora") ?: "Aurora") }
    var now by remember { mutableLongStateOf(System.currentTimeMillis()) }

    LaunchedEffect(accentChoice, wallpaperChoice) {
        preferences.edit().putString("accent", accentChoice).putString("wallpaper", wallpaperChoice).apply()
    }

    LaunchedEffect(Unit) {
        apps = loadApps()
        while (true) { now = System.currentTimeMillis(); delay(30_000) }
    }

    val accent = when (accentChoice) { "Violet" -> Violet; "Mint" -> Mint; else -> Ice }
    val visible = apps.filter { app ->
        val matchesCategory = when (category) {
            "Social" -> listOf("chat", "message", "mail", "social", "whatsapp", "telegram", "instagram", "facebook").any { app.label.contains(it, true) }
            "Media" -> listOf("camera", "photo", "gallery", "music", "video", "youtube", "spotify").any { app.label.contains(it, true) }
            "Tools" -> listOf("settings", "file", "drive", "calculator", "clock", "calendar").any { app.label.contains(it, true) }
            else -> true
        }
        matchesCategory && app.label.contains(search, ignoreCase = true)
    }
    val time = remember(now) { SimpleDateFormat("h:mm", Locale.getDefault()).format(Date(now)) }
    val date = remember(now) { SimpleDateFormat("EEEE, MMMM d", Locale.getDefault()).format(Date(now)) }

    MaterialTheme(colorScheme = darkColorScheme(
        background = Ink, surface = Panel, onBackground = Silver, onSurface = Silver,
        primary = accent, secondary = Muted, surfaceVariant = Panel2
    )) {
        BoxWithConstraints(
            Modifier.fillMaxSize().background(
                when (wallpaperChoice) {
                    "Midnight" -> Brush.verticalGradient(listOf(Color(0xFF111521), Ink, Color(0xFF05070B)))
                    "Nebula" -> Brush.linearGradient(listOf(Color(0xFF241A39), Color(0xFF101827), Ink))
                    else -> Brush.linearGradient(listOf(Color(0xFF12263A), Color(0xFF101724), Ink, Color(0xFF080B11)))
                }
            )
        ) {
            AuroraArtwork(Modifier.fillMaxSize(), accent, wallpaperChoice)
            val wide = maxWidth > 600.dp
            Column(
                Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding()
                    .padding(horizontal = if (wide) 34.dp else 20.dp, vertical = 12.dp)
            ) {
                Header(accent) { showSettings = true }
                Spacer(Modifier.height(if (wide) 20.dp else 13.dp))
                Row(verticalAlignment = Alignment.Bottom) {
                    Column(Modifier.weight(1f)) {
                        Text(time, color = Silver, fontSize = if (wide) 58.sp else 48.sp, fontWeight = FontWeight.ExtraLight, letterSpacing = (-2).sp)
                        Text(date.uppercase(), color = Muted, fontSize = 10.sp, letterSpacing = 2.sp)
                    }
                    Surface(color = Panel.copy(alpha = .82f), shape = RoundedCornerShape(15.dp)) {
                        Row(Modifier.padding(horizontal = 12.dp, vertical = 9.dp), verticalAlignment = Alignment.CenterVertically) {
                            Icon(Icons.Default.WbSunny, null, tint = accent, modifier = Modifier.size(15.dp))
                            Spacer(Modifier.width(7.dp))
                            Text("YOUR SPACE", color = Silver, fontSize = 9.sp, letterSpacing = 1.4.sp)
                        }
                    }
                }
                Spacer(Modifier.height(18.dp))
                LunaCard(accent, wide) { showLuna = true }
                Spacer(Modifier.height(16.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                    QuickTile(Icons.Default.CameraAlt, "Camera", Modifier.weight(1f), accent) { onSystemPage("android.media.action.IMAGE_CAPTURE") }
                    QuickTile(Icons.Default.DisplaySettings, "Display", Modifier.weight(1f), accent) { onSystemPage(Settings.ACTION_DISPLAY_SETTINGS) }
                    QuickTile(Icons.Default.Tune, "Controls", Modifier.weight(1f), accent) { onSystemPage(Settings.ACTION_SETTINGS) }
                    QuickTile(Icons.Default.Wifi, "Network", Modifier.weight(1f), accent) { onSystemPage(Settings.ACTION_WIFI_SETTINGS) }
                }
                Spacer(Modifier.height(18.dp))
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(if (selectedTab == "Home") "FAVORITES & APPS" else "APP LIBRARY", color = Silver, fontSize = 11.sp, letterSpacing = 2.sp, modifier = Modifier.weight(1f))
                    Text("${apps.size} APPS", color = Muted, fontSize = 9.sp, letterSpacing = 1.sp)
                }
                Spacer(Modifier.height(10.dp))
                OutlinedTextField(
                    value = search, onValueChange = { search = it }, modifier = Modifier.fillMaxWidth(),
                    placeholder = { Text("Find anything…", color = Muted) },
                    leadingIcon = { Icon(Icons.Default.Search, null, tint = Muted) },
                    trailingIcon = { if (search.isNotEmpty()) IconButton(onClick = { search = "" }) { Icon(Icons.Default.Close, "Clear", tint = Muted) } },
                    singleLine = true, shape = RoundedCornerShape(17.dp),
                    colors = OutlinedTextFieldDefaults.colors(
                        focusedBorderColor = accent, unfocusedBorderColor = Color(0xFF2A3748),
                        focusedTextColor = Silver, unfocusedTextColor = Silver, cursorColor = accent
                    )
                )
                Spacer(Modifier.height(9.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(7.dp)) {
                    listOf("All", "Social", "Media", "Tools").forEach { item ->
                        FilterChip(
                            selected = category == item, onClick = { category = item },
                            label = { Text(item, fontSize = 10.sp) },
                            leadingIcon = if (category == item) ({ Icon(Icons.Default.Check, null, modifier = Modifier.size(13.dp)) }) else null,
                            colors = FilterChipDefaults.filterChipColors(selectedContainerColor = accent.copy(alpha = .18f), selectedLabelColor = Silver, labelColor = Muted)
                        )
                    }
                }
                Spacer(Modifier.height(5.dp))
                LazyVerticalGrid(
                    columns = GridCells.Adaptive(minSize = if (wide) 106.dp else 82.dp),
                    modifier = Modifier.weight(1f),
                    verticalArrangement = Arrangement.spacedBy(8.dp),
                    horizontalArrangement = Arrangement.spacedBy(7.dp),
                    contentPadding = PaddingValues(top = 7.dp, bottom = 12.dp)
                ) {
                    items(visible, key = { it.packageName }) { app -> AppTile(app, accent) { onLaunch(app.packageName) } }
                }
                BottomDock(selectedTab, accent,
                    onHome = { selectedTab = "Home"; category = "All"; search = "" },
                    onApps = { selectedTab = "Apps"; category = "All"; search = "" },
                    onSettings = onSettings
                )
            }
        }
    }

    if (showLuna) { LunaCompanionSheet(accent, onDismiss = { showLuna = false }) }
    if (showAfterDark) { AfterDarkChamber(accent, onDismiss = { showAfterDark = false }) }

    if (showSettings) {
        ModalBottomSheet(onDismissRequest = { showSettings = false }, containerColor = Panel, contentColor = Silver) {
            Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(horizontal = 22.dp).padding(bottom = 30.dp)) {
                Text("AURÉLIA STUDIO", color = accent, fontSize = 10.sp, letterSpacing = 2.5.sp)
                Text("Make it yours.", color = Silver, fontSize = 27.sp, fontWeight = FontWeight.Light)
                Spacer(Modifier.height(20.dp))
                Text("ACCENT LIGHT", color = Muted, fontSize = 10.sp, letterSpacing = 1.7.sp)
                Spacer(Modifier.height(9.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                    listOf("Ice", "Violet", "Mint").forEach { name ->
                        val color = when (name) { "Violet" -> Violet; "Mint" -> Mint; else -> Ice }
                        FilterChip(selected = accentChoice == name, onClick = { accentChoice = name }, label = { Text(name) }, leadingIcon = { Box(Modifier.size(10.dp).clip(CircleShape).background(color)) })
                    }
                }
                Spacer(Modifier.height(18.dp))
                Text("WALLPAPER MOOD", color = Muted, fontSize = 10.sp, letterSpacing = 1.7.sp)
                Spacer(Modifier.height(9.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                    listOf("Aurora", "Midnight", "Nebula").forEach { name ->
                        val brush = when (name) {
                            "Midnight" -> Brush.verticalGradient(listOf(Color(0xFF343B4A), Ink))
                            "Nebula" -> Brush.linearGradient(listOf(Color(0xFF72519A), Color(0xFF172238)))
                            else -> Brush.linearGradient(listOf(Color(0xFF2A7798), Color(0xFF111827)))
                        }
                        Column(Modifier.weight(1f).clip(RoundedCornerShape(15.dp)).background(brush).clickable { wallpaperChoice = name }.padding(12.dp)) {
                            Box(Modifier.fillMaxWidth().height(38.dp), contentAlignment = Alignment.TopEnd) {
                                if (wallpaperChoice == name) Icon(Icons.Default.CheckCircle, null, tint = Silver)
                            }
                            Text(name, color = Silver, fontSize = 11.sp, fontWeight = FontWeight.SemiBold)
                        }
                    }
                }
                Spacer(Modifier.height(22.dp))
                Text("SYSTEM SHORTCUTS", color = Muted, fontSize = 10.sp, letterSpacing = 1.7.sp)
                SettingsRow(Icons.Default.DisplaySettings, "Display & brightness") { onSystemPage(Settings.ACTION_DISPLAY_SETTINGS) }
                SettingsRow(Icons.Default.Notifications, "Notifications") { onSystemPage("android.settings.APP_NOTIFICATION_SETTINGS") }
                SettingsRow(Icons.Default.BatteryChargingFull, "Battery") { onSystemPage(Intent.ACTION_POWER_USAGE_SUMMARY) }
                SettingsRow(Icons.Default.Security, "Privacy & security") { onSystemPage(Settings.ACTION_SECURITY_SETTINGS) }
                SettingsRow(Icons.Default.Settings, "Android settings") { showSettings = false; onSettings() }
                Spacer(Modifier.height(10.dp))
                Text(
                    "AURÉLIA OS · OBSIDIAN EDITION · BUILD 0.4.0",
                    color = Muted, fontSize = 9.sp, letterSpacing = 1.4.sp,
                    modifier = Modifier.clickable {
                        buildTaps++
                        if (buildTaps >= 7) { showAfterDark = true; buildTaps = 0 }
                    }.padding(vertical = 8.dp)
                )
            }
        }
    }
}

@Composable
private fun AuroraArtwork(modifier: Modifier, accent: Color, wallpaper: String) {
    Canvas(modifier) {
        val w = size.width
        val h = size.height
        val glow = when (wallpaper) {
            "Nebula" -> Color(0xFFB58BFA)
            "Midnight" -> Color(0xFF91A5C8)
            else -> accent
        }
        val second = when (wallpaper) {
            "Nebula" -> Color(0xFF5279C8)
            "Midnight" -> Color(0xFF34445F)
            else -> Color(0xFF4A9BC4)
        }
        drawCircle(Brush.radialGradient(listOf(glow.copy(alpha = .24f), Color.Transparent), Offset(w * .82f, h * .18f), w * .72f), radius = w * .72f, center = Offset(w * .82f, h * .18f))
        drawCircle(Brush.radialGradient(listOf(second.copy(alpha = .19f), Color.Transparent), Offset(w * .08f, h * .62f), w * .62f), radius = w * .62f, center = Offset(w * .08f, h * .62f))
        if (wallpaper == "Nebula") {
            drawCircle(glow.copy(alpha = .08f), radius = w * .42f, center = Offset(w * .78f, h * .47f))
            drawCircle(second.copy(alpha = .10f), radius = w * .29f, center = Offset(w * .18f, h * .72f))
        } else if (wallpaper == "Midnight") {
            drawCircle(glow.copy(alpha = .10f), radius = w * .31f, center = Offset(w * .76f, h * .24f), style = Stroke(width = 2.dp.toPx()))
            drawCircle(glow.copy(alpha = .06f), radius = w * .39f, center = Offset(w * .76f, h * .24f), style = Stroke(width = 1.dp.toPx()))
        } else {
            drawCircle(glow.copy(alpha = .08f), radius = w * .30f, center = Offset(w * .92f, h * .34f), style = Stroke(width = 1.dp.toPx()))
        }
        for (i in 0..54) {
            val x = ((i * 97) % 997) / 997f * w
            val y = ((i * 173) % 991) / 991f * h
            drawCircle(Color.White.copy(alpha = if (i % 4 == 0) .34f else .13f), radius = if (i % 4 == 0) 1.8f else 1f, center = Offset(x, y))
        }
    }
}

@Composable
private fun Header(accent: Color, onSettings: () -> Unit) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text("A U R É L I A", color = Silver, fontSize = 13.sp, letterSpacing = 4.sp, fontWeight = FontWeight.SemiBold)
            Text("O B S I D I A N   /   F O L D", color = Muted, fontSize = 8.sp, letterSpacing = 1.2.sp)
        }
        Surface(shape = RoundedCornerShape(14.dp), color = Panel2.copy(alpha = .96f), modifier = Modifier.clickable(onClick = onSettings)) {
            Row(Modifier.padding(horizontal = 13.dp, vertical = 10.dp), verticalAlignment = Alignment.CenterVertically) {
                Icon(Icons.Default.Tune, null, tint = accent, modifier = Modifier.size(17.dp))
                Spacer(Modifier.width(7.dp))
                Text("STUDIO", color = Silver, fontSize = 10.sp, letterSpacing = 1.5.sp, fontWeight = FontWeight.SemiBold)
            }
        }
    }
}

@Composable
private fun LunaCard(accent: Color, wide: Boolean, onClick: () -> Unit) {
    Surface(color = Panel.copy(alpha = .91f), shape = RoundedCornerShape(22.dp), tonalElevation = 3.dp, modifier = Modifier.fillMaxWidth().clickable(onClick = onClick)) {
        Row(Modifier.padding(horizontal = 16.dp, vertical = if (wide) 17.dp else 14.dp), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.size(43.dp).clip(RoundedCornerShape(15.dp)).background(Brush.linearGradient(listOf(accent.copy(alpha = .35f), Panel2))), contentAlignment = Alignment.Center) {
                Icon(Icons.Default.AutoAwesome, null, tint = accent, modifier = Modifier.size(22.dp))
            }
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text("L U N A", color = Silver, fontWeight = FontWeight.SemiBold, letterSpacing = 2.sp, fontSize = 12.sp)
                Text("Your AURÉLIA companion", color = Muted, fontSize = 11.sp)
            }
            Surface(color = accent.copy(alpha = .12f), shape = CircleShape) {
                Row(Modifier.padding(horizontal = 9.dp, vertical = 6.dp), verticalAlignment = Alignment.CenterVertically) {
                    Box(Modifier.size(6.dp).clip(CircleShape).background(accent))
                    Spacer(Modifier.width(6.dp))
                    Text("READY", color = accent, fontSize = 8.sp, letterSpacing = 1.sp)
                }
            }
        }
    }
}


@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun LunaCompanionSheet(accent: Color, onDismiss: () -> Unit) {
    var message by remember { mutableStateOf("") }
    val history = remember { mutableStateListOf("Luna: Welcome to your little corner of the universe. What shall we explore?") }
    ModalBottomSheet(onDismissRequest = onDismiss, containerColor = Panel, contentColor = Silver) {
        Column(Modifier.fillMaxWidth().fillMaxHeight(.88f).padding(horizontal = 20.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                LunaAvatar(accent, Modifier.size(58.dp))
                Spacer(Modifier.width(13.dp))
                Column(Modifier.weight(1f)) {
                    Text("L U N A", color = Silver, fontSize = 14.sp, fontWeight = FontWeight.SemiBold, letterSpacing = 2.sp)
                    Text("AURÉLIA companion · offline mode", color = Muted, fontSize = 10.sp)
                }
                IconButton(onClick = onDismiss) { Icon(Icons.Default.Close, "Close", tint = Muted) }
            }
            Spacer(Modifier.height(14.dp))
            Surface(color = Panel2.copy(alpha = .75f), shape = RoundedCornerShape(16.dp)) {
                Text("Messages stay on this device in this session. Live AI requires a separately configured secure service connection.", color = Muted, fontSize = 10.sp, modifier = Modifier.padding(12.dp))
            }
            Spacer(Modifier.height(12.dp))
            Column(Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                history.forEach { line ->
                    val fromLuna = line.startsWith("Luna:")
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = if (fromLuna) Arrangement.Start else Arrangement.End, verticalAlignment = Alignment.Top) {
                        if (fromLuna) LunaAvatar(accent, Modifier.size(28.dp))
                        Spacer(Modifier.width(if (fromLuna) 7.dp else 0.dp))
                        Surface(color = if (fromLuna) Panel2 else accent.copy(alpha = .16f), shape = RoundedCornerShape(16.dp)) {
                            Text(line.substringAfter(": "), color = Silver, fontSize = 13.sp, modifier = Modifier.widthIn(max = 270.dp).padding(12.dp))
                        }
                    }
                }
            }
            Row(Modifier.fillMaxWidth().padding(vertical = 12.dp), verticalAlignment = Alignment.CenterVertically) {
                OutlinedTextField(value = message, onValueChange = { message = it }, modifier = Modifier.weight(1f),
                    placeholder = { Text("Message Luna…", color = Muted) }, singleLine = true, shape = RoundedCornerShape(18.dp),
                    colors = OutlinedTextFieldDefaults.colors(focusedBorderColor = accent, unfocusedBorderColor = Color(0xFF2A3748), focusedTextColor = Silver, unfocusedTextColor = Silver, cursorColor = accent))
                Spacer(Modifier.width(8.dp))
                IconButton(onClick = {
                    val sent = message.trim()
                    if (sent.isNotEmpty()) {
                        history.add("You: $sent")
                        history.add("Luna: I'm here with you. I can help explore AURÉLIA, organize ideas, or think through your next project. Live open-ended answers need a secure AI connection.")
                        message = ""
                    }
                }, modifier = Modifier.size(48.dp).background(accent.copy(alpha = .18f), CircleShape)) {
                    Icon(Icons.Default.Send, "Send", tint = accent)
                }
            }
        }
    }
}


@Composable
private fun AfterDarkChamber(accent: Color, onDismiss: () -> Unit) {
    Dialog(onDismissRequest = onDismiss, properties = DialogProperties(usePlatformDefaultWidth = false)) {
        Column(
            Modifier.fillMaxWidth(.94f).clip(RoundedCornerShape(28.dp))
                .background(Brush.linearGradient(listOf(Color(0xFF1C2034), Color(0xFF080B13), Color(0xFF171426))))
                .padding(20.dp)
        ) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) {
                    Text("CLASSIFIED // A-07", color = accent, fontSize = 9.sp, letterSpacing = 2.5.sp)
                    Text("Luna After Dark", color = Silver, fontSize = 25.sp, fontWeight = FontWeight.Light)
                    Text("A private little corner of the AURÉLIA universe.", color = Muted, fontSize = 11.sp)
                }
                IconButton(onClick = onDismiss) { Icon(Icons.Default.Close, "Close", tint = Muted) }
            }
            Spacer(Modifier.height(17.dp))
            Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                LunaPortrait(accent, 0, Modifier.weight(1f).height(150.dp))
                LunaPortrait(accent, 1, Modifier.weight(1f).height(150.dp))
                LunaPortrait(accent, 2, Modifier.weight(1f).height(150.dp))
            }
            Spacer(Modifier.height(15.dp))
            Text("THE NOCTURNE COLLECTION", color = Silver, fontSize = 10.sp, letterSpacing = 2.sp)
            Text("Moonlit portraits • velvet skies • silver holograms", color = Muted, fontSize = 11.sp)
            Spacer(Modifier.height(13.dp))
            Surface(color = Color.White.copy(alpha = .055f), shape = RoundedCornerShape(17.dp)) {
                Column(Modifier.padding(14.dp)) {
                    Text("A NOTE FROM LUNA", color = accent, fontSize = 9.sp, letterSpacing = 2.sp)
                    Spacer(Modifier.height(6.dp))
                    Text("“When the world goes quiet, let's keep a little starlight for ourselves. This room is yours to explore—soft, playful, and just between the lines.”", color = Silver, fontSize = 13.sp, lineHeight = 19.sp)
                }
            }
            Spacer(Modifier.height(13.dp))
            Text("Private, mature-themed ambience. No explicit imagery. This hidden room is a local visual Easter egg; it does not unlock protected device settings or transmit data.", color = Muted, fontSize = 9.sp, lineHeight = 14.sp)
            Spacer(Modifier.height(12.dp))
            Button(onClick = onDismiss, modifier = Modifier.fillMaxWidth(), colors = ButtonDefaults.buttonColors(containerColor = accent.copy(alpha = .2f), contentColor = Silver)) {
                Text("Return to AURÉLIA")
            }
        }
    }
}

@Composable
private fun LunaPortrait(accent: Color, style: Int, modifier: Modifier = Modifier) {
    Canvas(modifier.clip(RoundedCornerShape(18.dp)).background(
        when (style) {
            1 -> Brush.linearGradient(listOf(Color(0xFF392A55), Color(0xFF111625), Color(0xFF070A10)))
            2 -> Brush.linearGradient(listOf(Color(0xFF24465A), Color(0xFF101827), Color(0xFF070A10)))
            else -> Brush.linearGradient(listOf(Color(0xFF35465C), Color(0xFF141B2A), Color(0xFF080B12)))
        }
    )) {
        val cx = size.width * .5f
        val cy = size.height * .43f
        val head = when (style) { 1 -> Color(0xFFD9C9E9); 2 -> Color(0xFFC4D9E7); else -> Color(0xFFE2E8F1) }
        drawCircle(accent.copy(alpha = .15f), size.minDimension * .44f, Offset(cx, cy))
        drawCircle(Brush.radialGradient(listOf(head, Color(0xFF8B9EB7), Color(0xFF35465F)), Offset(cx, cy), size.minDimension * .34f), size.minDimension * .30f, Offset(cx, cy))
        drawRoundRect(Color(0xFF111827), topLeft = Offset(cx - size.width*.32f, cy - size.height*.30f), size = androidx.compose.ui.geometry.Size(size.width*.64f, size.height*.42f), cornerRadius = androidx.compose.ui.geometry.CornerRadius(size.width*.25f))
        drawCircle(Color(0xFF172235), size.minDimension * .27f, Offset(cx + size.width*.12f, cy - size.height*.06f))
        drawLine(accent.copy(alpha = .8f), Offset(cx - size.width*.17f, cy + size.height*.03f), Offset(cx - size.width*.06f, cy + size.height*.03f), 1.4f)
        drawLine(accent.copy(alpha = .8f), Offset(cx + size.width*.07f, cy + size.height*.03f), Offset(cx + size.width*.18f, cy + size.height*.03f), 1.4f)
        drawArc(accent.copy(alpha = .45f), 200f, 140f, false, Offset(size.width*.12f, size.height*.04f), androidx.compose.ui.geometry.Size(size.width*.76f, size.height*.88f), style = Stroke(width = 1.dp.toPx()))
        drawCircle(Color.White.copy(alpha = .7f), 1.5.dp.toPx(), Offset(size.width*.18f, size.height*.2f))
        drawCircle(accent.copy(alpha = .9f), 1.3.dp.toPx(), Offset(size.width*.82f, size.height*.26f))
    }
}

@Composable
private fun LunaAvatar(accent: Color, modifier: Modifier = Modifier) {
    Canvas(modifier.clip(CircleShape).background(Brush.linearGradient(listOf(Color(0xFF263B56), Color(0xFF090D16))))) {
        val center = Offset(size.width * .5f, size.height * .48f)
        drawCircle(accent.copy(alpha = .12f), radius = size.minDimension * .48f, center = center)
        drawCircle(Brush.radialGradient(listOf(Color(0xFFEAF3FF), Color(0xFF8CA9C8), Color(0xFF344A68)), center, size.minDimension * .31f), radius = size.minDimension * .30f, center = center)
        drawCircle(Color(0xFF172338), radius = size.minDimension * .26f, center = Offset(center.x + size.width * .11f, center.y - size.height * .07f))
        drawCircle(Color.White.copy(alpha = .85f), radius = size.minDimension * .025f, center = Offset(size.width * .24f, size.height * .25f))
        drawCircle(accent.copy(alpha = .8f), radius = size.minDimension * .018f, center = Offset(size.width * .76f, size.height * .32f))
    }
}

@Composable
private fun QuickTile(icon: androidx.compose.ui.graphics.vector.ImageVector, label: String, modifier: Modifier, accent: Color, onClick: () -> Unit) {
    Surface(modifier.clickable(onClick = onClick), color = Panel.copy(alpha = .82f), shape = RoundedCornerShape(15.dp)) {
        Column(Modifier.padding(vertical = 11.dp), horizontalAlignment = Alignment.CenterHorizontally) {
            Icon(icon, null, tint = accent, modifier = Modifier.size(19.dp))
            Spacer(Modifier.height(5.dp))
            Text(label, color = Muted, fontSize = 9.sp)
        }
    }
}

@Composable
private fun AppTile(app: LaunchableApp, accent: Color, onClick: () -> Unit) {
    Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(17.dp)).clickable(onClick = onClick).padding(vertical = 8.dp, horizontal = 3.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        Surface(shape = RoundedCornerShape(17.dp), color = Panel.copy(alpha = .96f), modifier = Modifier.size(53.dp)) {
            if (app.icon != null) Image(app.icon.asImageBitmap(), contentDescription = app.label, modifier = Modifier.padding(8.dp))
            else Box(contentAlignment = Alignment.Center) { Text(app.label.take(1).uppercase(), color = accent, fontSize = 23.sp, fontWeight = FontWeight.Light) }
        }
        Spacer(Modifier.height(6.dp))
        Text(app.label, color = Silver, fontSize = 10.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
    }
}

@Composable
private fun BottomDock(selected: String, accent: Color, onHome: () -> Unit, onApps: () -> Unit, onSettings: () -> Unit) {
    Row(Modifier.fillMaxWidth().background(Panel.copy(alpha = .97f), RoundedCornerShape(22.dp)).padding(vertical = 11.dp), horizontalArrangement = Arrangement.SpaceEvenly, verticalAlignment = Alignment.CenterVertically) {
        DockItem(Icons.Default.Home, "Home", selected == "Home", accent, onHome)
        DockItem(Icons.Default.Apps, "Library", selected == "Apps", accent, onApps)
        DockItem(Icons.Default.Settings, "Settings", false, accent, onSettings)
    }
}

@Composable
private fun DockItem(icon: androidx.compose.ui.graphics.vector.ImageVector, label: String, selected: Boolean, accent: Color, onClick: () -> Unit) {
    Column(Modifier.clickable(onClick = onClick), horizontalAlignment = Alignment.CenterHorizontally) {
        Icon(icon, null, tint = if (selected) accent else Muted, modifier = Modifier.size(20.dp))
        Spacer(Modifier.height(3.dp))
        Text(label, color = if (selected) Silver else Muted, fontSize = 9.sp)
    }
}

@Composable
private fun SettingsRow(icon: androidx.compose.ui.graphics.vector.ImageVector, title: String, onClick: () -> Unit) {
    Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(13.dp)).clickable(onClick = onClick).padding(vertical = 13.dp, horizontal = 2.dp), verticalAlignment = Alignment.CenterVertically) {
        Icon(icon, null, tint = Ice, modifier = Modifier.size(19.dp))
        Spacer(Modifier.width(13.dp))
        Text(title, color = Silver, fontSize = 13.sp, modifier = Modifier.weight(1f))
        Icon(Icons.Default.ChevronRight, null, tint = Muted)
    }
}
