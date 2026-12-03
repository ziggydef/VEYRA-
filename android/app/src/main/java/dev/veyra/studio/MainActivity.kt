package dev.veyra.studio

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.ManagedActivityResultLauncher
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.animation.animateContentSize
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.runtime.LaunchedEffect
import kotlinx.coroutines.delay
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import java.util.function.Consumer
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.scale
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.OffsetMapping
import androidx.compose.ui.text.input.TransformedText
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform
import java.io.BufferedReader
import java.io.InputStreamReader
import java.io.OutputStreamWriter

private var bg by mutableStateOf(Color(0xFF08090B))
private var panel by mutableStateOf(Color(0xFF111318))
private var panel2 by mutableStateOf(Color(0xFF191C22))
private var stroke by mutableStateOf(Color(0xFF292D35))
private var fg by mutableStateOf(Color(0xFFF2F3F5))
private var muted by mutableStateOf(Color(0xFF8A909B))
private var orange by mutableStateOf(Color(0xFFFF762B))
private var orangeSoft by mutableStateOf(Color(0xFFFFA064))
private var green by mutableStateOf(Color(0xFF9BE7B1))
private var visualEffectsEnabled by mutableStateOf(true)
private fun applyPalette(name:String) {
 val p=when(name) {
 "Cyber Blue"->listOf(0xFF07111B,0xFF0D1A27,0xFF132536,0xFF294052,0xFFEAF5FF,0xFF8CA8BF,0xFF45B8FF,0xFF8BD7FF,0xFF9BE7B1)
 "Violet"->listOf(0xFF100B18,0xFF191225,0xFF241A33,0xFF3B2A50,0xFFF5EEFF,0xFFA99AB8,0xFFB77AFF,0xFFD5B0FF,0xFF9BE7B1)
 "Emerald"->listOf(0xFF07130F,0xFF0D1D16,0xFF14291F,0xFF294536,0xFFEAF8EF,0xFF91AA9A,0xFF42D392,0xFF8CE8B8,0xFF9BE7B1)
 "Rose"->listOf(0xFF180B10,0xFF24121A,0xFF321A25,0xFF50303D,0xFFFFF0F4,0xFFB99AA5,0xFFFF6B9A,0xFFFFA4BE,0xFF9BE7B1)
 "Mono"->listOf(0xFF090909,0xFF121212,0xFF1D1D1D,0xFF333333,0xFFF4F4F4,0xFF999999,0xFFE0E0E0,0xFFFFFFFF,0xFFB8E0C2)
 else->listOf(0xFF08090B,0xFF111318,0xFF191C22,0xFF292D35,0xFFF2F3F5,0xFF8A909B,0xFFFF762B,0xFFFFA064,0xFF9BE7B1)
 }
 bg=Color(p[0]);panel=Color(p[1]);panel2=Color(p[2]);stroke=Color(p[3]);fg=Color(p[4]);muted=Color(p[5]);orange=Color(p[6]);orangeSoft=Color(p[7]);green=Color(p[8])
}
private fun applyCustomAccent(hex:String) { val v=android.graphics.Color.parseColor(if(hex.startsWith("#"))hex else "#$hex");orange=Color(v);orangeSoft=Color(v).copy(alpha=.72f) }

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = android.graphics.Color.rgb(8, 9, 11)
        window.navigationBarColor = android.graphics.Color.rgb(8, 9, 11)
        if (!Python.isStarted()) Python.start(AndroidPlatform(this))
        setContent { VeyraStudio(
            openFile = { uri -> readText(uri) },
            saveFile = { uri, text -> writeText(uri, text) },
            runShell = { command -> shell(command) },
            contact = { openContact() },
            settingsPrefs = getSharedPreferences("veyra_settings", MODE_PRIVATE)
        ) }
    }

    private fun readText(uri: Uri): String = contentResolver.openInputStream(uri)?.bufferedReader()?.use { it.readText() } ?: ""
    private fun writeText(uri: Uri, text: String) {
        contentResolver.openOutputStream(uri, "wt")?.bufferedWriter()?.use { it.write(text) }
    }
    private fun shell(command: String): String {
        val root = getExternalFilesDir(null) ?: filesDir
        val workspace = java.io.File(root, "workspace")
        workspace.mkdirs()
        val process = ProcessBuilder("sh", "-c", command).directory(workspace).redirectErrorStream(true).start()
        val result = process.inputStream.bufferedReader().use { it.readText() }
        val code = process.waitFor()
        return "workspace: ${workspace.absolutePath}\n$ $command\n${result.ifBlank { "(no output)" }}\n[exit $code]"
    }
    private fun openContact() {
        startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://t.me/l_am_ziggy")))
    }
}

@Composable
private fun VeyraStudio(
    openFile: (Uri) -> String,
    saveFile: (Uri, String) -> Unit,
    runShell: (String) -> String,
    contact: () -> Unit,
    settingsPrefs: android.content.SharedPreferences
) {
    var code by remember { mutableStateOf("let total = 0\nfor i in range(1, 6)\n    total += i\nend\nsay total\n") }
    var output by remember { mutableStateOf("Ready. Press Run to execute your VEYRA program.") }
    var shellOutput by remember { mutableStateOf("VEYRA Shell • commands run inside the app workspace.\nTry: pwd  |  ls  |  mkdir project") }
    var shellCommand by remember { mutableStateOf("") }
    var fileName by remember { mutableStateOf("untitled.vy") }
    var consoleOpen by remember { mutableStateOf(false) }
    var terminalOpen by remember { mutableStateOf(false) }
    var status by remember { mutableStateOf("READY") }
    var showSplash by remember { mutableStateOf(true) }
    var showSettings by remember { mutableStateOf(false) }
    var themeChoice by remember { mutableStateOf(settingsPrefs.getString("theme","Ember") ?: "Ember") }
    var editorSize by remember { mutableFloatStateOf(settingsPrefs.getFloat("editor_size",14f)) }
    var customHex by remember { mutableStateOf(settingsPrefs.getString("custom_hex","#FF762B") ?: "#FF762B") }
    var effectsEnabled by remember { mutableStateOf(settingsPrefs.getBoolean("effects",true)) }
    LaunchedEffect(Unit) { applyPalette(themeChoice);visualEffectsEnabled=effectsEnabled;if(themeChoice=="Custom")runCatching{applyCustomAccent(customHex)} }
    LaunchedEffect(Unit) { delay(1900); showSplash = false }

    val openLauncher = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) try {
            code = openFile(uri)
            fileName = uri.lastPathSegment?.substringAfterLast('/') ?: "program.vy"
            status = "FILE OPENED"
        } catch (e: Exception) { status = "OPEN FAILED: ${e.message}" }
    }
    val saveLauncher = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("text/plain")) { uri ->
        if (uri != null) try {
            saveFile(uri, code)
            fileName = uri.lastPathSegment?.substringAfterLast('/') ?: fileName
            status = "SAVED"
        } catch (e: Exception) { status = "SAVE FAILED: ${e.message}" }
    }

    MaterialTheme(colorScheme = darkColorScheme(
        background = bg, surface = panel, primary = orange, onPrimary = Color.Black,
        onBackground = fg, onSurface = fg, secondary = orangeSoft
    )) {
        Box(Modifier.fillMaxSize().background(bg)) {
        Column(Modifier.fillMaxSize().padding(horizontal = 14.dp, vertical = 10.dp)) {
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                VeyraMark(Modifier.size(46.dp))
                Spacer(Modifier.width(11.dp))
                Column(Modifier.weight(1f)) {
                    Text("VEYRA", color = fg, fontSize = 23.sp, fontWeight = FontWeight.Black, letterSpacing = 2.sp)
                    Text("STUDIO  /  LANGUAGE WORKSPACE", color = muted, fontSize = 9.sp, letterSpacing = 1.4.sp)
                }
                Box(Modifier.background(Color(0xFF18221B), RoundedCornerShape(50)).border(1.dp, Color(0xFF2C4935), RoundedCornerShape(50)).padding(horizontal = 10.dp, vertical = 6.dp)) {
                    Text("● ONLINE", color = green, fontSize = 9.sp, fontWeight = FontWeight.Bold)
                }
                Spacer(Modifier.width(6.dp))
                SmallAction("⚙", Modifier.width(42.dp)) { showSettings = true }
            }

            Spacer(Modifier.height(16.dp))
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(7.dp)) {
                SmallAction("＋ New", Modifier.weight(0.85f)) { code = ""; fileName = "untitled.vy"; status = "NEW FILE" }
                SmallAction("Open", Modifier.weight(0.85f)) { openLauncher.launch(arrayOf("text/*", "application/octet-stream")) }
                SmallAction("Save ↓", Modifier.weight(1.05f), emphasized = true) { saveLauncher.launch(fileName.ifBlank { "program.vy" }) }
                SmallAction("Связаться с разработчиком", Modifier.weight(1.7f)) { contact() }
            }

            Spacer(Modifier.height(12.dp))
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) {
                    Text("SOURCE EDITOR", color = muted, fontSize = 10.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.4.sp)
                    Text(fileName, color = fg, fontSize = 12.sp)
                }
                Text("●  .VY", color = orangeSoft, fontSize = 10.sp, fontWeight = FontWeight.Bold)
            }
            Spacer(Modifier.height(7.dp))
            Column(Modifier.weight(1f).fillMaxWidth().background(panel, RoundedCornerShape(16.dp)).border(1.dp, stroke, RoundedCornerShape(16.dp)).padding(12.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                    repeat(3) { i -> Box(Modifier.size(7.dp).background(listOf(Color(0xFFFF6659), Color(0xFFFFC45B), Color(0xFF5FD49B))[i], CircleShape)) }
                    Spacer(Modifier.width(8.dp))
                    Text("main.vy", color = muted, fontSize = 10.sp, fontFamily = FontFamily.Monospace)
                }
                Spacer(Modifier.height(10.dp))
                BasicTextField(
                    value = code, onValueChange = { code = it },
                    modifier = Modifier.fillMaxSize().verticalScroll(rememberScrollState()),
                    textStyle = androidx.compose.ui.text.TextStyle(color = fg, fontSize = editorSize.sp, fontFamily = FontFamily.Monospace, lineHeight = (editorSize * 1.58f).sp),
                    visualTransformation = VeyraHighlight,
                    cursorBrush = androidx.compose.ui.graphics.SolidColor(orange)
                )
            }

            Spacer(Modifier.height(12.dp))
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                PrimaryRunButton(Modifier.weight(1.5f)) {
                    output = ""
                    status = "RUNNING"
                    consoleOpen = true
                    val source = code
                    Thread {
                        try {
                            val callback = Consumer<String> { chunk ->
                                android.os.Handler(android.os.Looper.getMainLooper()).post { output += chunk }
                            }
                            val result = Python.getInstance().getModule("mobile_bridge").callAttr("run_code", source, callback).toJava(Array<String>::class.java)
                            android.os.Handler(android.os.Looper.getMainLooper()).post {
                                status = if (result[1].isNullOrBlank()) "RUN COMPLETE" else "RUN WITH ERRORS"
                                if (output.isBlank()) output = "Program finished with no output."
                            }
                        } catch (e: Exception) {
                            android.os.Handler(android.os.Looper.getMainLooper()).post { output += "\nRuntime error: " + e.message; status = "RUNTIME ERROR" }
                        }
                    }.start()
                }
                SmallAction("Console", Modifier.weight(1f)) { consoleOpen = true }
                SmallAction("Shell  >_", Modifier.weight(1f)) { terminalOpen = true }
            }
            Spacer(Modifier.height(10.dp))
            Row(Modifier.fillMaxWidth().background(panel, RoundedCornerShape(10.dp)).padding(horizontal = 11.dp, vertical = 9.dp), verticalAlignment = Alignment.CenterVertically) {
                Text("●", color = orange, fontSize = 10.sp)
                Spacer(Modifier.width(7.dp))
                Text(status, color = muted, fontSize = 9.sp, letterSpacing = 1.sp, modifier = Modifier.weight(1f))
                Text("VEYRA 0.1", color = Color(0xFF555B65), fontSize = 9.sp)
            }
            Spacer(Modifier.height(5.dp))
            Text("BUILD WITH INTENT.", color = Color(0xFF414650), fontSize = 9.sp, letterSpacing = 2.sp, modifier = Modifier.align(Alignment.CenterHorizontally))
        }
        if (showSplash) VeyraSplash()
        }
    }

    if (showSettings) {
        ToolDialog(title="IDE SETTINGS",subtitle="PERSONALIZATION / SAVED ON DEVICE",onDismiss={showSettings=false}) {
            Text("COLOR PALETTE",color=orangeSoft,fontSize=10.sp,fontWeight=FontWeight.Bold)
            listOf("Ember","Cyber Blue","Violet","Emerald","Rose","Mono").forEach { p ->
                Row(Modifier.fillMaxWidth().clickable { themeChoice=p;applyPalette(p);settingsPrefs.edit().putString("theme",p).apply() }.padding(vertical=7.dp),verticalAlignment=Alignment.CenterVertically) {
                    Box(Modifier.size(18.dp).background(when(p){"Cyber Blue"->Color(0xFF45B8FF);"Violet"->Color(0xFFB77AFF);"Emerald"->Color(0xFF42D392);"Rose"->Color(0xFFFF6B9A);"Mono"->Color.LightGray;else->Color(0xFFFF762B)},CircleShape))
                    Spacer(Modifier.width(9.dp));Text(p,color=fg,modifier=Modifier.weight(1f),fontSize=13.sp)
                    if(themeChoice==p)Text("✓",color=orange)
                }
            }
            Divider(color=stroke)
            Text("CUSTOM ACCENT · HEX",color=orangeSoft,fontSize=10.sp,fontWeight=FontWeight.Bold)
            BasicTextField(value=customHex,onValueChange={customHex=it},modifier=Modifier.fillMaxWidth().background(panel2,RoundedCornerShape(8.dp)).padding(10.dp),textStyle=androidx.compose.ui.text.TextStyle(color=fg,fontFamily=FontFamily.Monospace),singleLine=true)
            SmallAction("Apply custom color",Modifier.fillMaxWidth(),emphasized=true) {
                runCatching { applyCustomAccent(customHex);themeChoice="Custom";settingsPrefs.edit().putString("theme","Custom").putString("custom_hex",customHex).apply() }.onFailure { status="INVALID HEX COLOR" }
            }
            Divider(color=stroke)
            Text("EDITOR FONT SIZE · ${editorSize.toInt()} SP",color=orangeSoft,fontSize=10.sp,fontWeight=FontWeight.Bold)
            Slider(value=editorSize,onValueChange={editorSize=it},valueRange=11f..22f,steps=10,onValueChangeFinished={settingsPrefs.edit().putFloat("editor_size",editorSize).apply()},colors=SliderDefaults.colors(thumbColor=orange,activeTrackColor=orange))
            Row(verticalAlignment=Alignment.CenterVertically) {
                Column(Modifier.weight(1f)){Text("Interface effects",color=fg,fontSize=13.sp);Text("Button motion and animated accents",color=muted,fontSize=10.sp)}
                Switch(checked=effectsEnabled,onCheckedChange={effectsEnabled=it;visualEffectsEnabled=it;settingsPrefs.edit().putBoolean("effects",it).apply()},colors=SwitchDefaults.colors(checkedThumbColor=bg,checkedTrackColor=orange))
            }
            SmallAction("Reset settings",Modifier.fillMaxWidth()) { themeChoice="Ember";editorSize=14f;customHex="#FF762B";effectsEnabled=true;applyPalette("Ember");visualEffectsEnabled=true;settingsPrefs.edit().clear().apply() }
            Text("Настройки сохраняются на устройстве.",color=muted,fontSize=10.sp)
        }
    }

    if (consoleOpen) {
        ToolDialog(title = "RUN CONSOLE", subtitle = "PROGRAM OUTPUT  /  EXECUTION", onDismiss = { consoleOpen = false }) {
            Text(output, color = if (status.contains("ERROR")) Color(0xFFFF927F) else green, fontFamily = FontFamily.Monospace, fontSize = 12.sp, lineHeight = 19.sp)
            Spacer(Modifier.height(12.dp))
            SmallAction("Close console", Modifier.fillMaxWidth()) { consoleOpen = false }
        }
    }
    if (terminalOpen) {
        ToolDialog(title = "VEYRA SHELL", subtitle = "LOCAL APP WORKSPACE  /  SH", onDismiss = { terminalOpen = false }) {
            Text(shellOutput, color = green, fontFamily = FontFamily.Monospace, fontSize = 11.sp, lineHeight = 17.sp)
            Spacer(Modifier.height(10.dp))
            BasicTextField(
                value = shellCommand, onValueChange = { shellCommand = it },
                modifier = Modifier.fillMaxWidth().background(Color(0xFF090A0C), RoundedCornerShape(9.dp)).padding(11.dp),
                textStyle = androidx.compose.ui.text.TextStyle(color = fg, fontFamily = FontFamily.Monospace, fontSize = 12.sp),
                singleLine = true, cursorBrush = androidx.compose.ui.graphics.SolidColor(orange),
                decorationBox = { inner -> Row { Text("$ ", color = orange, fontFamily = FontFamily.Monospace); Box(Modifier.weight(1f)) { if (shellCommand.isEmpty()) Text("Enter shell command…", color = muted, fontSize = 12.sp); inner() } } }
            )
            Spacer(Modifier.height(8.dp))
            PrimaryRunButton(Modifier.fillMaxWidth()) {
                val command = shellCommand.trim()
                if (command.isNotEmpty()) {
                    shellCommand = ""
                    Thread {
                        val result = try { runShell(command) } catch (e: Exception) { "Shell error: ${e.message}" }
                        android.os.Handler(android.os.Looper.getMainLooper()).post { shellOutput = result }
                    }.start()
                }
            }
            Spacer(Modifier.height(8.dp))
            Text("Commands use Android's sh (not Bash). Working directory is the app workspace; commands run with app permissions, not root.", color = muted, fontSize = 10.sp, lineHeight = 15.sp)
        }
    }
}

@Composable
private fun VeyraMark(modifier: Modifier = Modifier) {
    Box(modifier.background(Color(0xFF21140F), RoundedCornerShape(14.dp)).border(1.dp, Color(0xFF59301D), RoundedCornerShape(14.dp)), contentAlignment = Alignment.Center) {
        Text("ν", color = orange, fontSize = 35.sp, fontWeight = FontWeight.Light, fontFamily = FontFamily.SansSerif)
    }
}

@Composable
private fun SmallAction(label: String, modifier: Modifier = Modifier, emphasized: Boolean = false, onClick: () -> Unit) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val scale by animateFloatAsState(if (visualEffectsEnabled && pressed) 0.96f else 1f, label = "buttonScale")
    Box(modifier.scale(scale).height(42.dp).background(if (emphasized) Color(0xFF2A1A12) else panel2, RoundedCornerShape(11.dp)).border(1.dp, if (emphasized) Color(0xFF704023) else stroke, RoundedCornerShape(11.dp)).clickable(interactionSource = interaction, indication = null, onClick = onClick).padding(horizontal = 8.dp), contentAlignment = Alignment.Center) {
        Text(label, color = if (emphasized) orangeSoft else fg, fontSize = 11.sp, fontWeight = FontWeight.SemiBold)
    }
}

@Composable
private fun PrimaryRunButton(modifier: Modifier = Modifier, onClick: () -> Unit) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val scale by animateFloatAsState(if (visualEffectsEnabled && pressed) 0.97f else 1f, label = "runButtonScale")
    Box(modifier.scale(scale).height(46.dp).background(orange, RoundedCornerShape(12.dp)).clickable(interactionSource = interaction, indication = null, onClick = onClick).padding(horizontal = 14.dp), contentAlignment = Alignment.Center) {
        Text("▶  RUN", color = Color(0xFF140B05), fontSize = 13.sp, fontWeight = FontWeight.Black, letterSpacing = 1.2.sp)
    }
}

@Composable
private fun ToolDialog(title: String, subtitle: String, onDismiss: () -> Unit, content: @Composable ColumnScope.() -> Unit) {
    Dialog(onDismissRequest = onDismiss, properties = DialogProperties(usePlatformDefaultWidth = false)) {
        Column(Modifier.fillMaxWidth().padding(horizontal = 18.dp).background(panel, RoundedCornerShape(20.dp)).border(1.dp, stroke, RoundedCornerShape(20.dp)).padding(16.dp).animateContentSize()) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                VeyraMark(Modifier.size(36.dp))
                Spacer(Modifier.width(10.dp))
                Column(Modifier.weight(1f)) {
                    Text(title, color = fg, fontSize = 16.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.sp)
                    Text(subtitle, color = muted, fontSize = 9.sp, letterSpacing = 1.sp)
                }
                Text("×", color = muted, fontSize = 25.sp, modifier = Modifier.clickable { onDismiss() }.padding(4.dp))
            }
            Spacer(Modifier.height(14.dp))
            Column(Modifier.fillMaxWidth().heightIn(max = 420.dp).verticalScroll(rememberScrollState()).background(Color(0xFF090A0C), RoundedCornerShape(12.dp)).padding(12.dp), content = content)
        }
    }
}

private object VeyraHighlight : VisualTransformation {
    private val keywords = setOf(
        "let", "say", "when", "then", "else", "end", "repeat", "times", "while",
        "each", "for", "in", "fn", "return", "break", "continue", "pass",
        "use", "from", "import", "as", "python", "try", "catch", "finally", "raise"
    )
    private val constants = setOf("true", "false", "nil", "null")
    private val builtins = setOf(
        "range", "append", "remove", "pop", "sorted", "reversed", "join", "split",
        "contains", "index_of", "enumerate", "zip", "map", "filter", "sum", "all",
        "any", "min", "max", "abs", "round", "pow", "divmod", "sqrt", "sin", "cos",
        "tan", "floor", "ceil", "log", "log10", "random", "random_int", "choice",
        "shuffle", "clock", "sleep", "read_file", "write_file", "file_exists",
        "make_dir", "list_files", "python_eval", "python_exec", "type_of"
    )
    private val operators = setOf(
        "+", "-", "*", "/", "%", "=", "==", "!=", "<", ">", "<=", ">=",
        "+=", "-=", "*=", "/=", "%=", "++", "--", "**", "//"
    )

    override fun filter(text: AnnotatedString): TransformedText {
        val source = text.text
        val styled = buildAnnotatedString {
            append(source)
            var i = 0
            while (i < source.length) {
                val start = i
                val ch = source[i]
                var color: Color? = null
                var bold = false
                when {
                    ch == '#' -> {
                        while (i < source.length && source[i] != '\n') i++
                        color = Color(0xFF68727F)
                    }
                    ch == '"' || ch == '\'' -> {
                        val quote = ch
                        i++
                        while (i < source.length) {
                            if (source[i] == '\\' && i + 1 < source.length) i += 2
                            else if (source[i] == quote) { i++; break }
                            else i++
                        }
                        color = Color(0xFFB5E5A8)
                    }
                    ch.isDigit() -> {
                        i++
                        while (i < source.length && (source[i].isLetterOrDigit() || source[i] == '.' || source[i] == '_')) i++
                        color = Color(0xFFFFB36B)
                    }
                    ch.isLetter() || ch == '_' -> {
                        i++
                        while (i < source.length && (source[i].isLetterOrDigit() || source[i] == '_')) i++
                        val word = source.substring(start, i)
                        val next = source.substring(i).dropWhile { it.isWhitespace() }.firstOrNull()
                        when {
                            word in keywords -> { color = Color(0xFFFF8B45); bold = true }
                            word in constants -> { color = Color(0xFFFFA56B); bold = true }
                            word in builtins -> { color = Color(0xFFFFC078); bold = true }
                            next == '(' -> color = Color(0xFF78C7FF)
                        }
                    }
                    else -> {
                        val three = if (i + 2 < source.length) source.substring(i, i + 3) else ""
                        val two = if (i + 1 < source.length) source.substring(i, i + 2) else ""
                        val token = when {
                            three in operators -> three
                            two in operators -> two
                            ch.toString() in operators -> ch.toString()
                            else -> ""
                        }
                        if (token.isNotEmpty()) { i += token.length; color = Color(0xFFDC9BFF) }
                        else i++
                    }
                }
                if (color != null && i > start) {
                    addStyle(SpanStyle(color = color, fontWeight = if (bold) FontWeight.Bold else FontWeight.Normal), start, i)
                }
            }
        }
        return TransformedText(styled, OffsetMapping.Identity)
    }
}

@Composable
private fun VeyraSplash() {
    if (!visualEffectsEnabled) { Box(Modifier.fillMaxSize().background(bg),contentAlignment=Alignment.Center){VeyraMark(Modifier.size(118.dp))};return }
    val transition = rememberInfiniteTransition(label = "veyraSplash")
    val glow by transition.animateFloat(
        initialValue = 0.62f, targetValue = 1f,
        animationSpec = infiniteRepeatable(tween(900), RepeatMode.Reverse),
        label = "logoGlow"
    )
    val scale by transition.animateFloat(
        initialValue = 0.94f, targetValue = 1.035f,
        animationSpec = infiniteRepeatable(tween(1250), RepeatMode.Reverse),
        label = "logoScale"
    )
    val rotation by transition.animateFloat(
        initialValue = 0f, targetValue = 360f,
        animationSpec = infiniteRepeatable(tween(7000, easing = androidx.compose.animation.core.LinearEasing)),
        label = "ringRotation"
    )
    Box(Modifier.fillMaxSize().background(bg), contentAlignment = Alignment.Center) {
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Box(Modifier.size(154.dp), contentAlignment = Alignment.Center) {
                Box(
                    Modifier.fillMaxSize()
                        .graphicsLayer { rotationZ = rotation; alpha = glow }
                        .border(1.dp, orange.copy(alpha = 0.55f), CircleShape)
                )
                Box(
                    Modifier.size(118.dp)
                        .graphicsLayer { scaleX = scale; scaleY = scale; alpha = glow }
                        .background(Color(0xFF21140F), RoundedCornerShape(32.dp))
                        .border(1.dp, orange.copy(alpha = glow), RoundedCornerShape(32.dp)),
                    contentAlignment = Alignment.Center
                ) {
                    Text("V", color = orange, fontSize = 78.sp, fontWeight = FontWeight.Black, letterSpacing = (-5).sp)
                }
            }
            Spacer(Modifier.height(18.dp))
            Text("VEYRA", color = fg, fontSize = 25.sp, fontWeight = FontWeight.Black, letterSpacing = 5.sp)
            Spacer(Modifier.height(7.dp))
            Text("STUDIO  /  LANGUAGE WORKSPACE", color = orangeSoft, fontSize = 9.sp, letterSpacing = 2.sp)
        }
    }
}
