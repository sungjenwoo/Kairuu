package com.kairu.phone

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/** Kairu's colours, the same as the workspace's dark mode (WORKSPACE.md). */
object KairuColors {
    val Background = Color(0xFF262624)
    val Surface = Color(0xFF30302E)
    val Border = Color(0xFF3D3D3A)
    val Text = Color(0xFFECECEA)
    val Muted = Color(0xFFA6A39B)
    val Accent = Color(0xFF3B82F6)
    val Amber = Color(0xFFE0A43A)
    val Tile = Color(0xFF0B0B0B)
}

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            KairuTheme {
                HomeScreen(version = BuildConfig.VERSION_NAME)
            }
        }
    }
}

@Composable
fun KairuTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = darkColorScheme(
            background = KairuColors.Background,
            surface = KairuColors.Surface,
            primary = KairuColors.Accent,
            onBackground = KairuColors.Text,
            onSurface = KairuColors.Text,
        ),
        content = content,
    )
}

/** The logo from the owner's sketch: a black tile with a white pill ring. */
@Composable
fun KairuLogo(modifier: Modifier = Modifier, ring: Color = Color.White) {
    Canvas(modifier = modifier) {
        val side = size.minDimension
        drawRoundRect(color = KairuColors.Tile, cornerRadius = CornerRadius(side * 0.25f))
        val pillWidth = side * 0.56f
        val pillHeight = side * 0.31f
        drawRoundRect(
            color = ring,
            topLeft = Offset((size.width - pillWidth) / 2f, (size.height - pillHeight) / 2f),
            size = Size(pillWidth, pillHeight),
            cornerRadius = CornerRadius(pillHeight / 2f),
            style = Stroke(width = side * 0.075f),
        )
    }
}

@Composable
fun HomeScreen(version: String) {
    Surface(modifier = Modifier.fillMaxSize(), color = KairuColors.Background) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .safeDrawingPadding()
                .padding(horizontal = 24.dp, vertical = 32.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center,
        ) {
            KairuLogo(modifier = Modifier.size(76.dp))
            Spacer(modifier = Modifier.height(18.dp))
            Text(text = "Kairu", color = KairuColors.Text, fontSize = 34.sp, fontFamily = FontFamily.Serif)
            Spacer(modifier = Modifier.height(4.dp))
            Text(text = "Your Kairu, in your pocket", color = KairuColors.Muted, fontSize = 15.sp)
            Spacer(modifier = Modifier.height(36.dp))
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(16.dp),
                colors = CardDefaults.cardColors(containerColor = KairuColors.Surface),
            ) {
                Column(modifier = Modifier.padding(18.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Box(
                            modifier = Modifier
                                .size(9.dp)
                                .background(KairuColors.Amber, CircleShape),
                        )
                        Spacer(modifier = Modifier.width(10.dp))
                        Text(text = "Not paired yet", color = KairuColors.Text, fontSize = 16.sp, fontWeight = FontWeight.Medium)
                    }
                    Spacer(modifier = Modifier.height(8.dp))
                    Text(
                        text = "Next, you pair this phone with your PC by scanning a QR code. Then you can talk to Kairu from here.",
                        color = KairuColors.Muted,
                        fontSize = 14.sp,
                        lineHeight = 20.sp,
                    )
                }
            }
            Spacer(modifier = Modifier.height(28.dp))
            Text(
                text = "Version $version",
                color = KairuColors.Muted,
                fontSize = 12.sp,
                textAlign = TextAlign.Center,
            )
        }
    }
}
