package dev.veyra.studio

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.text.input.TransformedText
import androidx.compose.ui.text.input.OffsetMapping
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform

private val bg = Color(0xFF101016)
private val panel = Color(0xFF1B1B25)
private val fg = Color(0xFFE7E7F0)
private val accent = Color(0xFFB99BFF)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (!Python.isStarted()) Python.start(AndroidPlatform(this))
        setContent { VeyraStudio() }
    }
}

@Composable
private fun VeyraStudio() {
    var code by remember { mutableStateOf("let name = \\"world\\"\\nsay \\"Hello, \\" + name + \\"!\\n") }
    var output by remember { mutableStateOf("Ready. Press Run to execute your VEYRA program.") }
    var command by remember { mutableStateOf("") }

    MaterialTheme(colorScheme = darkColorScheme(
        background = bg, surface = panel, primary = accent, onBackground = fg, onSurface = fg
    )) {
        Column(Modifier.fillMaxSize().background(bg).padding(12.dp)) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Column {
                    Text("VEYRA", color = fg, fontSize = 23.sp, fontWeight = FontWeight.Bold)
                    Text("Studio • .vy", color = Color(0xFF9B9BAA), fontSize = 12.sp)
                }
                Button(onClick = {
                    try {
                        val result = Python.getInstance().getModule("mobile_bridge")
                            .callAttr("run_code", code)
                            .toJava(Array<String>::class.java)
                        output = listOf(result[0], result[1]).filter { it.isNotBlank() }.joinToString("\n")
                        if (output.isBlank()) output = "Program finished with no output."
                    } catch (e: Exception) {
                        output = "Could not start VEYRA runtime: ${e.message}"
                    }
                }) { Text("▶ Run") }
            }
            Spacer(Modifier.height(10.dp))
            Text("EDITOR", color = Color(0xFF9B9BAA), fontSize = 11.sp)
            Box(Modifier.weight(1f).fillMaxWidth().background(panel).padding(10.dp)) {
                BasicTextField(
                    value = code,
                    onValueChange = { code = it },
                    modifier = Modifier.fillMaxSize().verticalScroll(rememberScrollState()),
                    textStyle = androidx.compose.ui.text.TextStyle(
                        color = fg, fontSize = 14.sp, fontFamily = FontFamily.Monospace, lineHeight = 21.sp
                    ),
                    visualTransformation = VeyraHighlight
                )
            }
            Spacer(Modifier.height(10.dp))
            Text("TERMINAL / OUTPUT", color = Color(0xFF9B9BAA), fontSize = 11.sp)
            Column(Modifier.fillMaxWidth().height(170.dp).background(Color(0xFF09090D)).padding(10.dp)) {
                Text(output, color = Color(0xFFC9F5D2), fontFamily = FontFamily.Monospace, fontSize = 12.sp,
                    modifier = Modifier.weight(1f).verticalScroll(rememberScrollState()))
                Row(verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                    Text("vy> ", color = accent, fontFamily = FontFamily.Monospace)
                    BasicTextField(
                        value = command,
                        onValueChange = { command = it },
                        modifier = Modifier.weight(1f),
                        textStyle = androidx.compose.ui.text.TextStyle(color = fg, fontFamily = FontFamily.Monospace, fontSize = 12.sp),
                        singleLine = true
                    )
                    TextButton(onClick = {
                        if (command.isNotBlank()) {
                            try {
                                val result = Python.getInstance().getModule("mobile_bridge")
                                    .callAttr("run_code", command)
                                    .toJava(Array<String>::class.java)
                                output = listOf(result[0], result[1]).filter { it.isNotBlank() }.joinToString("\n")
                            } catch (e: Exception) { output = e.message ?: "Runtime error" }
                            command = ""
                        }
                    }) { Text("Send") }
                }
            }
        }
    }
}

private object VeyraHighlight : VisualTransformation {
    private val keywords = Regex("\\b(let|say|when|then|else|end|repeat|times|while|each|in|fn|return|true|false|nil|and|or|not)\\b")
    private val strings = Regex("\"(?:\\\\.|[^\"\\\\])*\"")
    private val numbers = Regex("\\b\\d+(?:\\.\\d+)?\\b")
    private val comments = Regex("#[^\\n]*")

    override fun filter(text: AnnotatedString): TransformedText {
        val styled = buildAnnotatedString {
            append(text)
            fun colorMatches(regex: Regex, color: Color, bold: Boolean = false) {
                regex.findAll(text).forEach { match ->
                    addStyle(SpanStyle(color = color, fontWeight = if (bold) FontWeight.Bold else FontWeight.Normal),
                        match.range.first, match.range.last + 1)
                }
            }
            colorMatches(comments, Color(0xFF777787))
            colorMatches(strings, Color(0xFFC3E88D))
            colorMatches(numbers, Color(0xFFF78C6C))
            colorMatches(keywords, Color(0xFFC792EA), true)
        }
        return TransformedText(styled, OffsetMapping.Identity)
    }
}
