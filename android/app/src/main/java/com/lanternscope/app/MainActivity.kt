package com.lanternscope.app

import android.os.Bundle
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Notification
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.ui.platform.LocalContext
import org.json.JSONArray
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.foundation.Canvas
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

class MainActivity : ComponentActivity() {
    private var activityVisible by mutableStateOf(false)
    override fun onStart() { super.onStart(); activityVisible = true }
    override fun onStop() { activityVisible = false; super.onStop() }
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val prefs = getSharedPreferences("connection", MODE_PRIVATE)
        setContent {
            MaterialTheme(colorScheme = darkColorScheme()) {
                ControlScreen(prefs.getString("url", "") ?: "", activityVisible) { address ->
                    prefs.edit().putString("url", address).apply()
                }
            }
        }
    }
}

private suspend fun fetchText(address: String, path: String): String = withContext(Dispatchers.IO) {
    val url = URL(address.trimEnd('/') + path)
    require(url.protocol == "https") { "Use an HTTPS server address" }
    val connection = url.openConnection() as HttpURLConnection
    connection.connectTimeout = 5000
    connection.readTimeout = if (path == "/api/v1/docker/resources") 15000 else 5000
    try {
        require(connection.responseCode == 200) { "Server returned " + connection.responseCode }
        connection.inputStream.bufferedReader().use { it.readText() }
    } finally { connection.disconnect() }
}

private suspend fun fetch(address: String, path: String = "/api/v1/system/overview"): JSONObject =
    JSONObject(fetchText(address, path))

private suspend fun saveThresholds(address: String, values: JSONObject) = withContext(Dispatchers.IO) {
    val url = URL(address.trimEnd('/') + "/api/v1/monitoring/thresholds")
    require(url.protocol == "https")
    val connection = url.openConnection() as HttpURLConnection
    connection.requestMethod = "PUT"
    connection.connectTimeout = 5000
    connection.readTimeout = 5000
    connection.doOutput = true
    connection.setRequestProperty("Content-Type", "application/json")
    try {
        connection.outputStream.use { it.write(values.toString().toByteArray(Charsets.UTF_8)) }
        require(connection.responseCode == 200)
    } finally { connection.disconnect() }
}

private fun showAlert(context: Context, id: Int, message: String) {
    val manager = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
    if (Build.VERSION.SDK_INT >= 26) {
        manager.createNotificationChannel(NotificationChannel("resources", "Resource alerts", NotificationManager.IMPORTANCE_DEFAULT))
    }
    if (Build.VERSION.SDK_INT >= 33 && context.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) return
    val notification = Notification.Builder(context, "resources")
        .setSmallIcon(android.R.drawable.ic_dialog_info)
        .setContentTitle("Orbisentry").setContentText(message).setAutoCancel(true).build()
    manager.notify(id, notification)
}

internal fun sizeText(n: Double): String = String.format(java.util.Locale.US, "%.1f GiB", n / 1073741824.0)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ControlScreen(initial: String, visible: Boolean, save: (String) -> Unit) {
    var address by remember { mutableStateOf(initial) }
    var draft by remember { mutableStateOf(initial) }
    var page by remember { mutableStateOf("Dashboard") }
    var snapshot by remember { mutableStateOf<JSONObject?>(null) }
    var status by remember { mutableStateOf("Disconnected") }
    var lastOs by remember { mutableStateOf("") }
    var apps by remember { mutableStateOf<JSONObject?>(null) }
    var appsError by remember { mutableStateOf(false) }
    val context = LocalContext.current
    val prefs = remember { context.getSharedPreferences("alerts", Context.MODE_PRIVATE) }
    var notifications by remember { mutableStateOf(prefs.getBoolean("enabled", false)) }
    var events by remember { mutableStateOf<JSONArray?>(null) }
    var eventError by remember { mutableStateOf(false) }
    var history by remember { mutableStateOf<JSONArray?>(null) }
    var resources by remember { mutableStateOf<JSONObject?>(null) }
    var resourceError by remember { mutableStateOf(false) }
    var resourceTab by remember { mutableStateOf("stats") }
    var detail by remember { mutableStateOf<JSONObject?>(null) }
    var detailError by remember { mutableStateOf(false) }
    var logKind by remember { mutableStateOf("container") }
    var logTarget by remember { mutableStateOf("") }
    var followLogs by remember { mutableStateOf(true) }
    var services by remember { mutableStateOf<JSONObject?>(null) }
    var serviceError by remember { mutableStateOf(false) }
    var thresholdValues by remember { mutableStateOf<JSONObject?>(null) }
    var thresholdMessage by remember { mutableStateOf("") }
    val scope = rememberCoroutineScope()
    val permission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        notifications = granted
        prefs.edit().putBoolean("enabled", granted).apply()
    }
    LaunchedEffect(address, visible, notifications) {
        if (address.isBlank() || !visible) return@LaunchedEffect
        while (true) {
            try {
                history = JSONArray(fetchText(address, "/api/v1/monitoring/history?hours=1"))
                val result = JSONArray(fetchText(address, "/api/v1/monitoring/events"))
                events = result; eventError = false
                if (result.length() > 0) {
                    val newest = result.getJSONObject(0).getInt("id")
                    val previous = prefs.getInt("lastId", 0)
                    if (notifications && previous > 0) {
                        for (i in result.length()-1 downTo 0) {
                            val event = result.getJSONObject(i)
                            if (event.getInt("id") > previous && event.getBoolean("active")) {
                                showAlert(context, event.getInt("id"), event.getString("message"))
                            }
                        }
                    }
                    prefs.edit().putInt("lastId", newest).apply()
                }
            } catch (e: Exception) { events = null; history = null; eventError = true }
            delay(30000)
        }
    }
    LaunchedEffect(page, address, visible) {
        services = null; serviceError = false
        resources = null; resourceError = false
        if (page == "Docker" && address.isNotBlank() && visible) {
            try { resources = fetch(address, "/api/v1/docker/resources") }
            catch (e: Exception) { resourceError = true }
        }
        if (page == "Services" && address.isNotBlank() && visible) {
            try { services = fetch(address, "/api/v1/system/services") }
            catch (e: Exception) { serviceError = true }
        }
        if (page == "Settings" && address.isNotBlank() && visible) {
            try { thresholdValues = fetch(address, "/api/v1/monitoring/thresholds") }
            catch (e: Exception) { thresholdMessage = "Thresholds unavailable" }
        }
    }
    LaunchedEffect(page, address, visible, logKind, logTarget, followLogs) {
        detail = null; detailError = false
        if (!visible || address.isBlank()) return@LaunchedEffect
        val path = when (page) {
            "Interfaces" -> "/api/v1/interfaces"
            "Boot entries" -> "/api/v1/os/boot-entries"
            "Tailscale" -> "/api/v1/system/tailscale"
            "Logs" -> if (logTarget.isNotBlank()) "/api/v1/logs?kind=" + Uri.encode(logKind) + "&target=" + Uri.encode(logTarget) else ""
            else -> ""
        }
        if (path.isEmpty()) return@LaunchedEffect
        do {
            try { detail = fetch(address, path); detailError = false }
            catch (e: Exception) { detailError = true; detail = null }
            if (page != "Logs" || !followLogs) break
            delay(5000)
        } while (true)
    }
    val pages = listOf("Dashboard", "System", "Apps", "Storage", "Network", "Settings")
    LaunchedEffect(page, address) {
        apps = null
        appsError = false
        if (page == "Apps" && address.isNotBlank()) {
            try { apps = fetch(address, "/api/v1/applications") }
            catch (e: Exception) { appsError = true }
        }
    }
    LaunchedEffect(address, visible) {
        if (!visible) return@LaunchedEffect
        snapshot = null
        if (address.isBlank()) { status = "Not configured"; return@LaunchedEffect }
        while (true) {
            try {
                val result = fetch(address)
                snapshot = result
                lastOs = result.getJSONObject("os").optString("pretty_name")
                status = "Connected"
            } catch (e: Exception) {
                snapshot = null
                status = "Disconnected"
            }
            delay(5000)
        }
    }
    Scaffold(bottomBar = {
        NavigationBar {
            pages.forEachIndexed { index, name ->
                NavigationBarItem(selected = page == name, onClick = { page = name },
                    icon = { Text(listOf("▦", "▣", "◇", "▤", "⇄", "⚙")[index]) }, label = { Text(name) })
            }
        }
    }) { padding ->
        Column(Modifier.fillMaxSize().padding(padding).verticalScroll(rememberScrollState()).padding(18.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Text("Orbisentry", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.primary)
            Text(page, style = MaterialTheme.typography.headlineLarge)
            Text(status, color = MaterialTheme.colorScheme.secondary)
            if (page == "Settings") {
                OutlinedTextField(value = draft, onValueChange = { draft = it }, label = { Text("Server HTTPS address") }, modifier = Modifier.fillMaxWidth())
                val thresholds = thresholdValues
                if (thresholds != null) {
                    Text("Alert thresholds", style = MaterialTheme.typography.titleLarge)
                    for ((key, label) in listOf("cpu" to "CPU %", "memory" to "Memory %", "disk" to "Disk %", "temperature" to "Temperature °C")) {
                        OutlinedTextField(value = thresholds.optString(key), onValueChange = { value ->
                            thresholdValues = JSONObject(thresholds.toString()).put(key, value)
                        }, label = { Text(label) }, modifier = Modifier.fillMaxWidth(),
                            keyboardOptions = androidx.compose.foundation.text.KeyboardOptions(keyboardType = androidx.compose.ui.text.input.KeyboardType.Decimal))
                    }
                    Button(enabled = listOf("cpu", "memory", "disk", "temperature").all { key ->
                        val number = thresholds.optString(key).toDoubleOrNull()
                        number != null && number >= 1 && number <= (if (key == "temperature") 120 else 100)
                    }, onClick = {
                        scope.launch {
                            try { saveThresholds(address, thresholds); thresholdMessage = "Thresholds saved" }
                            catch (e: Exception) { thresholdMessage = "Unable to save thresholds" }
                        }
                    }) { Text("Save thresholds") }
                    Text(thresholdMessage)
                }
                Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                    Text("Resource notifications", Modifier.weight(1f))
                    Switch(checked = notifications, onCheckedChange = { enabled ->
                        if (enabled && Build.VERSION.SDK_INT >= 33 &&
                            context.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
                            permission.launch(Manifest.permission.POST_NOTIFICATIONS)
                        } else {
                            notifications = enabled
                            prefs.edit().putBoolean("enabled", enabled).apply()
                        }
                    })
                }
                Button(onClick = {
                    if (draft.trim().startsWith("https://")) {
                        address = draft.trim().trimEnd('/'); save(address); page = "Dashboard"
                    }
                }, enabled = draft.trim().startsWith("https://")) { Text("Save connection") }
            } else if (page in listOf("Interfaces", "Boot entries", "Tailscale", "Logs")) {
                Button(onClick = { page = when (page) {
                    "Boot entries" -> "System"
                    "Tailscale" -> "Network"
                    else -> "Apps"
                } }) { Text("Back") }
                if (page == "Logs") {
                    Text("Read-only application logs. Output may contain sensitive data.")
                    Row { Text("Follow", Modifier.weight(1f)); Switch(checked = followLogs, onCheckedChange = { followLogs = it }) }
                }
                val item = detail
                if (detailError) Text("Information unavailable")
                else if (item == null) Text("Loading…")
                else when (page) {
                    "Interfaces" -> {
                        val list = item.getJSONArray("interfaces")
                        for (i in 0 until list.length()) {
                            val entry = list.getJSONObject(i)
                            Card(Modifier.fillMaxWidth()) {
                                Column(Modifier.padding(16.dp)) {
                                    Text(entry.optString("name"), style = MaterialTheme.typography.titleMedium)
                                    Text(when {
                                        entry.isNull("observed") -> "Discovery unavailable"
                                        entry.optBoolean("observed") -> "Installation or runtime observed"
                                        else -> "Not observed"
                                    })
                                    val urls = entry.getJSONArray("urls")
                                    for (j in 0 until urls.length()) {
                                        val url = urls.getString(j)
                                        Button(onClick = {
                                            val uri = Uri.parse(url)
                                            if (uri.scheme in listOf("https", "http") && uri.host != null) {
                                                try { context.startActivity(Intent(Intent.ACTION_VIEW, uri)) }
                                                catch (e: Exception) { }
                                            }
                                        }) { Text("Open " + entry.optString("name")) }
                                    }
                                    if (urls.length() == 0) Text("No URL configured")
                                }
                            }
                        }
                    }
                    "Boot entries" -> {
                        if (!item.optBoolean("available")) Text(item.optString("reason"))
                        else {
                            val entries = item.getJSONArray("entries")
                            for (i in 0 until entries.length()) Text(entries.getString(i))
                        }
                        val commands = item.optJSONObject("switch_commands")
                        if (commands != null) {
                            val keys = commands.keys()
                            while (keys.hasNext()) {
                                val key = keys.next()
                                Text(key + ": " + if (commands.isNull(key)) "Not found" else commands.optString(key))
                            }
                        }
                    }
                    "Tailscale" -> {
                        if (!item.optBoolean("available")) Text(item.optString("reason"))
                        else {
                            Text("State: " + item.optString("state"))
                            Text(item.optString("dns_name"))
                            Text(item.optJSONArray("addresses")?.toString() ?: "No addresses reported")
                        }
                    }
                    "Logs" -> {
                        if (!item.optBoolean("available")) Text(item.optString("reason"))
                        else {
                            val lines = item.getJSONArray("lines")
                            for (i in 0 until lines.length()) Text(lines.getString(i), style = MaterialTheme.typography.bodySmall)
                        }
                    }
                }
            } else if (page == "Docker") {
                Button(onClick = { page = "Apps" }) { Text("Back to applications") }
                val data = resources
                if (resourceError) Text("Docker inventory unavailable")
                else if (data == null) Text("Loading Docker resources…")
                else if (!data.optBoolean("available")) Text(data.optString("reason"))
                else {
                    for (tab in listOf("stats", "projects", "images", "networks", "volumes")) {
                        TextButton(onClick = { resourceTab = tab }) {
                            Text(tab.replaceFirstChar { it.uppercase() } + if (resourceTab == tab) " ✓" else "")
                        }
                    }
                    val category = data.getJSONObject("resources").optJSONObject(resourceTab)
                    if (category == null || !category.optBoolean("available")) Text("Category unavailable")
                    else {
                        val rows = category.getJSONArray("rows")
                        if (rows.length() == 0) Text("No entries reported")
                        for (i in 0 until rows.length()) {
                            val row = rows.getJSONObject(i)
                            Card(Modifier.fillMaxWidth()) {
                                Column(Modifier.padding(12.dp)) {
                                    val keys = row.keys()
                                    while (keys.hasNext()) {
                                        val key = keys.next()
                                        if (!row.isNull(key)) Text(key + ": " + row.optString(key))
                                    }
                                }
                            }
                        }
                    }
                }
            } else if (page == "Services") {
                Button(onClick = { page = "System" }) { Text("Back to system") }
                val inventory = services
                if (serviceError) Text("Service inventory unavailable")
                else if (inventory == null) Text("Loading services…")
                else if (!inventory.optBoolean("available")) Text(inventory.optString("reason"))
                else {
                    val list = inventory.getJSONArray("services")
                    for (i in 0 until list.length()) {
                        val service = list.getJSONObject(i)
                        Card(Modifier.fillMaxWidth()) {
                            Column(Modifier.padding(12.dp)) {
                                Text(service.optString("name"), style = MaterialTheme.typography.titleMedium)
                                Text(service.optString("active") + " · " + service.optString("substate"))
                                Text(service.optString("description"))
                            }
                        }
                    }
                }
            } else if (page == "Notifications") {
                Button(onClick = { page = "Dashboard" }) { Text("Back to dashboard") }
                val list = events
                if (eventError) Text("Alert history unavailable")
                else if (list == null) Text("Loading alert history…")
                else if (list.length() == 0) Text("No alert transitions recorded")
                else for (i in 0 until list.length()) {
                    val event = list.getJSONObject(i)
                    Card(Modifier.fillMaxWidth()) {
                        Column(Modifier.padding(16.dp)) {
                            Text(event.optString("message"))
                            Text(java.text.DateFormat.getDateTimeInstance().format(java.util.Date(event.optLong("timestamp").times(1000))))
                        }
                    }
                }
            } else {
                val data = snapshot
                if (data == null) {
                    Text("Server disconnected")
                    if (lastOs.isNotEmpty()) Text("Last reported OS: " + lastOs)
                    if (address.isBlank()) Button(onClick = { page = "Settings" }) { Text("Configure server") }
                } else when (page) {
                    "Dashboard", "System" -> {
                        val os = data.getJSONObject("os")
                        val cpu = data.getJSONObject("cpu")
                        val mem = data.getJSONObject("memory")
                        Card(Modifier.fillMaxWidth()) {
                            Column(Modifier.padding(16.dp)) {
                                Text("CURRENT OPERATING SYSTEM", style = MaterialTheme.typography.labelSmall)
                                Text(os.optString("pretty_name"), style = MaterialTheme.typography.titleLarge)
                                Text(os.optString("hostname") + " · " + os.optString("kernel"))
                            }
                        }
                        MetricCard("CPU", cpu.optDouble("percent").toFloat(), cpu.optString("model", "Unavailable"))
                        MetricCard("Memory", mem.optDouble("percent").toFloat(), sizeText(mem.optDouble("available")) + " available")
                        if (page == "Dashboard") HistoryChart(history)
                        if (page == "System") Button(onClick = { page = "Boot entries" }) { Text("Boot entries") }
                        if (page == "System") Button(onClick = { page = "Services" }) { Text("System services") }
                        if (page == "Dashboard") Button(onClick = { page = "Notifications" }) { Text("Alert history") }
                        if (page == "System") Text("Architecture: " + os.optString("architecture"))
                    }
                    "Apps" -> {
                        Button(onClick = { page = "Interfaces" }) { Text("Existing web interfaces") }
                        Button(onClick = { page = "Docker" }) { Text("Docker resources") }
                        val inventory = apps
                        if (appsError) Text("Application inventory unavailable")
                        else if (inventory == null) Text("Loading applications…")
                        else if (!inventory.optBoolean("available")) Text(inventory.optString("reason"))
                        else {
                            val list = inventory.getJSONArray("applications")
                            if (list.length() == 0) Text("No applications discovered")
                            for (i in 0 until list.length()) {
                                val item = list.getJSONObject(i)
                                Card(Modifier.fillMaxWidth()) {
                                    Column(Modifier.padding(16.dp)) {
                                        Text(item.optString("name"), style = MaterialTheme.typography.titleMedium)
                                        Text(if (item.optBoolean("registered")) "Registered" else "Discovered")
                                        if (item.optString("description").isNotBlank()) Text(item.optString("description"))
                                        val members = item.getJSONArray("containers")
                                        for (j in 0 until members.length()) {
                                            val c = members.getJSONObject(j)
                                            Text(c.optString("name") + " · " + c.optString("status") + " · " + c.optString("health", "Health not reported"))
                                            TextButton(onClick = { logKind = "container"; logTarget = c.optString("id"); page = "Logs" }) { Text("View logs") }
                                        }
                                        val processes = item.optJSONArray("processes")
                                        if (processes != null) for (j in 0 until processes.length()) {
                                            val process = processes.getJSONObject(j)
                                            Text(process.optString("name") + " · PID " + process.optInt("pid"))
                                            Text("No managed log source reported", style = MaterialTheme.typography.bodySmall)
                                        }
                                        val units = item.optJSONArray("services")
                                        if (units != null) for (j in 0 until units.length()) {
                                            val u = units.getJSONObject(j)
                                            Text(u.optString("name") + " · " + u.optString("active"))
                                            TextButton(onClick = { logKind = "service"; logTarget = u.optString("name"); page = "Logs" }) { Text("View logs") }
                                        }
                                    }
                                }
                            }
                        }
                    }
                    "Storage" -> {
                        val items = data.getJSONArray("disks")
                        for (i in 0 until items.length()) {
                            val d = items.getJSONObject(i)
                            MetricCard(d.optString("mount"), d.optDouble("percent").toFloat(), sizeText(d.optDouble("free")) + " free")
                        }
                        if (items.length() == 0) Text("No mounted filesystems reported")
                    }
                    "Network" -> {
                        Button(onClick = { page = "Tailscale" }) { Text("Tailscale status") }
                        val items = data.getJSONArray("network")
                        for (i in 0 until items.length()) {
                            val n = items.getJSONObject(i)
                            Card(Modifier.fillMaxWidth()) {
                                Column(Modifier.padding(16.dp)) {
                                    Text(n.optString("name"), style = MaterialTheme.typography.titleMedium)
                                    Text(if (n.optBoolean("up")) "Up" else "Down or unavailable")
                                    Text(n.getJSONArray("addresses").toString())
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun MetricCard(title: String, percent: Float, detail: String) {
    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {
            Text(title, style = MaterialTheme.typography.titleMedium)
            Text("%.1f%%".format(percent), style = MaterialTheme.typography.headlineMedium)
            LinearProgressIndicator(progress = { (percent / 100f).coerceIn(0f, 1f) }, modifier = Modifier.fillMaxWidth())
            Text(detail, style = MaterialTheme.typography.bodySmall)
        }
    }
}

@Composable
private fun HistoryChart(history: JSONArray?) {
    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("Resource history", style = MaterialTheme.typography.titleMedium)
            if (history == null || history.length() < 2) Text("Collecting samples…")
            else {
                Canvas(Modifier.fillMaxWidth().height(110.dp)) {
                    for ((key, color) in listOf("cpu" to Color(0xff76b7ff), "memory" to Color(0xff57d6a0))) {
                        for (i in 1 until history.length()) {
                            val x1 = (i-1).toFloat() / (history.length()-1) * size.width
                            val x2 = i.toFloat() / (history.length()-1) * size.width
                            val y1 = (1f - history.getJSONObject(i-1).optDouble(key).toFloat()/100f) * size.height
                            val y2 = (1f - history.getJSONObject(i).optDouble(key).toFloat()/100f) * size.height
                            drawLine(color, Offset(x1,y1), Offset(x2,y2), strokeWidth = 2.dp.toPx())
                        }
                    }
                }
                Text("CPU · blue     Memory · green", style = MaterialTheme.typography.bodySmall)
            }
        }
    }
}
