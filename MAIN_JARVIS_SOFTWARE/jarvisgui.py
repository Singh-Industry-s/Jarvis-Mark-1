"""
JARVIS MARK-I - PREMIUM DYNAMIC AI OPERATING SYSTEM INTERFACE
Dynamic ARC Reactor | Double-Clap Activation | Expandable Audio+Text Conversation Sidebar
Created by Singh Industries | Engineered by: Mr. Prabhnoor Singh
"""

import os
import sys
import html
import logging

if (
    sys.platform.startswith("win")
    and os.environ.get("QT_QPA_PLATFORM", "").strip().lower() == "offscreen"
    and "unittest" not in sys.modules
    and "pytest" not in sys.modules
):
    os.environ["QT_QPA_PLATFORM"] = "windows"
    try:
        import ctypes
        ctypes.windll.kernel32.SetEnvironmentVariableW("QT_QPA_PLATFORM", "windows")
    except Exception:
        pass

for _stream_name in ("stdout", "stderr"):
    _stream = getattr(sys, _stream_name, None)
    if _stream is not None and hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
import random
import math
import subprocess
import threading
import queue
import time
from pathlib import Path
from datetime import datetime
from typing import Any, Optional, cast
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QFrame, QLabel, QPushButton, QLineEdit, QTextBrowser, QDialog,
    QComboBox, QCheckBox, QFormLayout, QDialogButtonBox,
    QScrollArea, QInputDialog,
)
from PyQt5.QtCore import (
    Qt, QEvent, QTimer, QThread, pyqtSignal, pyqtBoundSignal,
    QRect, QRectF, QPointF, QUrl,
)
from PyQt5.QtGui import (
    QPainter, QColor, QPen, QBrush, QLinearGradient, QRadialGradient,
    QFont, QPolygonF,
)
import psutil
import pygame
import numpy as np

try:
    from jarvis import YOUTUBE_DL_AVAILABLE, JarvisMarkIEnhanced, SystemState, save_env_var
except ImportError:
    try:
        from .jarvis import YOUTUBE_DL_AVAILABLE, JarvisMarkIEnhanced, SystemState, save_env_var
    except ImportError:
        _fallback_dir = Path(__file__).resolve().parents[2] / "MAIN_JARVIS_SOFTWARE"
        if _fallback_dir.exists() and str(_fallback_dir) not in sys.path:
            sys.path.insert(0, str(_fallback_dir))
        from jarvis import YOUTUBE_DL_AVAILABLE, JarvisMarkIEnhanced, SystemState, save_env_var

# ============================================================================
# LOGGING SETUP
# ============================================================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('jarvis_ultimate.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('JARVIS_ULTIMATE')


def _qt_signal(*types: Any) -> pyqtBoundSignal:
    """Create a Qt signal typed as pyqtBoundSignal for static analysis."""
    return cast(pyqtBoundSignal, pyqtSignal(*types))


def _primary_screen_geometry() -> QRect:
    """Return primary screen geometry with a safe fallback."""
    screen = QApplication.primaryScreen()
    return screen.geometry() if screen is not None else QRect(0, 0, 1920, 1080)


_WA_TRANSLUCENT_BG = cast(Qt.WidgetAttribute, Qt.WidgetAttribute.WA_TranslucentBackground)
_ROUND_CAP = cast(Qt.PenCapStyle, Qt.PenCapStyle.RoundCap)
_ALIGN_CENTER_FLAG: int = cast(int, Qt.AlignmentFlag.AlignCenter)
_ECHO_NORMAL = cast(QLineEdit.EchoMode, QLineEdit.EchoMode.Normal)
_ECHO_PASSWORD = cast(QLineEdit.EchoMode, QLineEdit.EchoMode.Password)


def _connect_signal(signal: Any, slot: Any) -> None:
    """Connect a Qt built-in or bound signal in a type-checker-friendly way."""
    cast(pyqtBoundSignal, signal).connect(slot)

# Initialize pygame mixer for subtle UI audio cues
try:
    pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=2048)
    pygame.mixer.set_num_channels(16)
    SOUND_ENABLED = True
except Exception:
    SOUND_ENABLED = False
    logger.warning("Sound system not available")


# ============================================================================
# MODERN SLEEK SPLASH SCREEN
# ============================================================================
class StarkSplashScreen(QWidget):
    """Full-screen anime-inspired futuristic ARC Reactor boot screen for JARVIS."""

    finished = _qt_signal()

    def __init__(self, sound_system, service_status: Optional[dict] = None):
        super().__init__()
        self.sound = sound_system
        self.service_status = service_status or {}
        self.start_time = time.time()

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.SplashScreen
        )
        self.setAttribute(_WA_TRANSLUCENT_BG)

        screen = _primary_screen_geometry()
        self.setGeometry(screen)

        self.pulse = 0.0
        self.reactor_glow = 0.0
        self.opacity_val = 1.0
        self.boot_complete = False
        self._finishing = False
        self._finished_emitted = False
        self.boot_texts = [
            "IGNITING ARC REACTOR CORE",
            "INITIALIZING VOICE & DOUBLE-CLAP",
            "LOADING CONVERSATION MEMORY",
            "SYSTEM ONLINE",
            "SYNCHRONIZING VOICE & DOUBLE-CLAP SENSORS",
            "MOUNTING CONVERSATION & MEMORY VAULT",
            "ALL SYSTEMS NOMINAL — READY",
        ]
        self.current_text = self.boot_texts[0]

        # Anime-style drifting energy particles
        self.particles = [
            {
                "angle": random.uniform(0, 2 * math.pi),
                "dist": random.uniform(90, max(screen.width(), screen.height()) * 0.48),
                "speed": random.uniform(0.35, 1.25),
                "size": random.uniform(1.5, 4.0),
                "alpha": random.randint(90, 220),
                "hue": random.choice([(56, 189, 248), (129, 140, 248), (186, 230, 253)]),
            }
            for _ in range(44)
        ]

        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self.update_animation)
        self.animation_timer.start(25)

        if SOUND_ENABLED:
            self.sound.play_sound("boot", volume=0.45)

    def update_animation(self):
        elapsed = time.time() - self.start_time
        self.pulse = 0.5 + 0.5 * math.sin(elapsed * 5.2)
        self.reactor_glow = min(1.0, elapsed / 1.0)

        idx = min(len(self.boot_texts) - 1, int(elapsed / 0.55))
        self.current_text = self.boot_texts[idx]

        if elapsed >= 1.9:
            # Advance particles inward toward the core
            for p in self.particles:
                p["dist"] -= p["speed"] * 2.2
                p["angle"] += 0.008 * p["speed"]
                if p["dist"] < 35:
                    p["dist"] = random.uniform(260, max(self.width(), self.height()) * 0.48)

        if elapsed >= 2.2 and not self._finishing:
            self.boot_complete = True
            self._finishing = True

        if self._finishing:
            self.opacity_val = max(0.0, self.opacity_val - 0.12)
            self.setWindowOpacity(self.opacity_val)
            if self.opacity_val <= 0.02:
                self.finish()
                return

        self.update()

    def finish(self):
        if getattr(self, "_finished_emitted", False):
            return
        self._finished_emitted = True
        if self.animation_timer.isActive():
            self.animation_timer.stop()
        # Hide and close the always-on-top splash before notifying listeners so
        # subsequent windows/dialogs are never trapped beneath an invisible overlay.
        self.hide()
        self.close()
        QTimer.singleShot(0, self.finished.emit)

    def paintEvent(self, a0):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)

        rect = QRectF(self.rect()).adjusted(8, 8, -8, -8)
        bg = QLinearGradient(0, 0, 0, self.height())
        bg.setColorAt(0, QColor(7, 11, 22, 248))
        bg.setColorAt(1, QColor(12, 18, 34, 248))
        painter.setPen(QPen(QColor(56, 189, 248, 95), 1.5))
        painter.setBrush(QBrush(bg))
        painter.drawRoundedRect(rect, 22, 22)

        w, h = float(self.width()), float(self.height())
        cx, cy = w / 2.0, h / 2.0 - 24.0
        t = time.time() - self.start_time

        # Deep cinematic gradient backdrop
        bg = QRadialGradient(cx, cy, max(w, h) * 0.72)
        bg.setColorAt(0, QColor(12, 22, 46, 250))
        bg.setColorAt(0.55, QColor(7, 11, 24, 252))
        bg.setColorAt(1, QColor(3, 5, 12, 255))
        painter.fillRect(self.rect(), QBrush(bg))

        # Subtle HUD grid & corner brackets
        painter.setPen(QPen(QColor(56, 189, 248, 18), 1))
        step = 64
        for gx in range(0, int(w), step):
            painter.drawLine(gx, 0, gx, int(h))
        for gy in range(0, int(h), step):
            painter.drawLine(0, gy, int(w), gy)

        margin = 36
        blen = 34
        painter.setPen(QPen(QColor(56, 189, 248, 130), 2))
        for bx, by, dx, dy in [
            (margin, margin, 1, 1),
            (w - margin, margin, -1, 1),
            (margin, h - margin, 1, -1),
            (w - margin, h - margin, -1, -1),
        ]:
            painter.drawLine(QPointF(bx, by), QPointF(bx + blen * dx, by))
            painter.drawLine(QPointF(bx, by), QPointF(bx, by + blen * dy))

        # Converging anime energy particles
        painter.setPen(Qt.PenStyle.NoPen)
        for p in self.particles:
            px = cx + math.cos(p["angle"]) * p["dist"]
            py = cy + math.sin(p["angle"]) * p["dist"]
            r, g, b = p["hue"]
            painter.setBrush(QColor(r, g, b, int(p["alpha"] * self.reactor_glow)))
            painter.drawEllipse(QPointF(px, py), p["size"], p["size"])

        # Core bloom
        glow_r = 220 * self.reactor_glow
        if glow_r > 1:
            grad = QRadialGradient(cx, cy, glow_r)
            grad.setColorAt(0, QColor(56, 189, 248, int(130 * self.reactor_glow)))
            grad.setColorAt(0.45, QColor(14, 165, 233, int(55 * self.reactor_glow)))
            grad.setColorAt(1, Qt.GlobalColor.transparent)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(grad))
            painter.drawEllipse(QPointF(cx, cy), glow_r, glow_r)

        # Multi-ring counter-rotating orbital arcs
        for i, (r, speed, span, width) in enumerate([
            (58, 95, 230, 3.0),
            (84, -68, 175, 2.4),
            (114, 42, 130, 1.8),
            (142, -30, 95, 1.2),
        ]):
            pen = QPen(QColor(56, 189, 248, max(60, 220 - i * 40)), width)
            pen.setCapStyle(_ROUND_CAP)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            start_angle = int((t * speed) % 360) * 16
            painter.drawArc(QRectF(cx - r, cy - r, r * 2, r * 2), start_angle, span * 16)

        # Luminous core
        core_r = 18 + 5 * self.pulse
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(224, 242, 254, 245))
        painter.drawEllipse(QPointF(cx, cy), core_r, core_r)

        # Branding & boot status
        painter.setPen(QColor(241, 245, 249))
        painter.setFont(QFont("Helvetica Neue", 32, QFont.Bold))
        painter.drawText(QRect(0, int(cy + 168), int(w), 44), _ALIGN_CENTER_FLAG, "J.A.R.V.I.S")

        painter.setPen(QColor(56, 189, 248))
        painter.setFont(QFont("Helvetica Neue", 12, QFont.Medium))
        painter.drawText(QRect(0, int(cy + 216), int(w), 26), _ALIGN_CENTER_FLAG, self.current_text)

        # Service status pills
        mic_ok = self.service_status.get("mic", True)
        ai_ok = self.service_status.get("ai", True)
        status_line = (
            f"AUDIO: {'ONLINE' if mic_ok else 'TEXT MODE'}   •   "
            f"AI STREAM: {'READY' if ai_ok else 'OFFLINE'}   •   "
            f"DOUBLE-CLAP: ARMED"
        )
        painter.setPen(QColor(148, 163, 184))
        painter.setFont(QFont("Helvetica Neue", 10))
        painter.drawText(QRect(0, int(cy + 252), int(w), 22), _ALIGN_CENTER_FLAG, status_line)

        painter.setPen(QColor(100, 116, 139))
        painter.setFont(QFont("Helvetica Neue", 10))
        painter.drawText(
            QRect(0, int(h) - 44, int(w), 24),
            _ALIGN_CENTER_FLAG,
            f"© {datetime.now().year} Singh Industries • Engineered by Mr. Prabhnoor Singh (Click to skip)"
        )

    def mousePressEvent(self, a0):
        if self.boot_complete:
            self.finish()

    def keyPressEvent(self, a0):
        if a0 is not None and a0.key() in (Qt.Key.Key_Escape, Qt.Key.Key_Space, Qt.Key.Key_Return):
            self.finish()


class PermissionSetupDialog(QDialog):
    """First-launch permission explanation and check dialog."""

    def __init__(self, mic_available: bool, parent=None):
        super().__init__(parent)
        self.setWindowTitle("JARVIS System Permissions")
        self.setFixedSize(460, 290)
        self.setStyleSheet("""
            QDialog { background-color: #0B1120; color: #E2E8F0; border: 1px solid #1E3A5F; }
            QLabel { color: #CBD5E1; font-size: 12px; }
            QPushButton {
                background-color: #0EA5E9; color: #0B1120; font-weight: 700;
                border-radius: 8px; padding: 8px 18px;
            }
            QPushButton:hover { background-color: #38BDF8; }
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 20)
        layout.setSpacing(12)

        title = QLabel("SYSTEM PERMISSIONS & PRIVACY")
        title.setStyleSheet("color: #38BDF8; font-size: 15px; font-weight: 700; letter-spacing: 1px;")
        layout.addWidget(title)

        mic_status = "✓ Microphone Ready" if mic_available else "⚠ Microphone Unavailable (Text Mode Active)"
        mic_color = "#34D399" if mic_available else "#FBBF24"

        info = QLabel(
            f"• <b>Microphone</b> (<span style='color:{mic_color};'>{mic_status}</span>): "
            "Used only for voice commands, natural conversation, and local double-clap detection. "
            "JARVIS never silently records you.<br><br>"
            "• <b>Accessibility / Automation</b>: Used when you ask JARVIS to open apps, "
            "control VS Code, or automate desktop tasks."
        )
        info.setWordWrap(True)
        layout.addWidget(info)

        layout.addStretch()
        btn = QPushButton("CONTINUE TO JARVIS")
        _connect_signal(btn.clicked, self.accept)
        layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignRight)


class StandbyScreen(QWidget):
    """Double-Clap Standby Activation Screen."""

    activated = _qt_signal(str)

    def __init__(self, sound_system):
        super().__init__()
        self.sound = sound_system
        self.start_time = time.time()
        self.pulse = 0.0

        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(_WA_TRANSLUCENT_BG)
        screen = _primary_screen_geometry()
        self.setGeometry(screen)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(33)

        self.activate_btn = QPushButton("ACTIVATE MANUALLY", self)
        self.activate_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.activate_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(14, 165, 233, 0.18);
                color: #7DD3FC;
                border: 1px solid rgba(56, 189, 248, 0.55);
                border-radius: 18px;
                padding: 10px 26px;
                font-size: 12px;
                font-weight: 600;
                letter-spacing: 1px;
            }
            QPushButton:hover {
                background-color: rgba(14, 165, 233, 0.35);
                color: #F0F9FF;
            }
        """)
        _connect_signal(self.activate_btn.clicked, lambda: self.trigger_activate("manual"))
        self.activate_btn.setGeometry((screen.width() - 220) // 2, int(screen.height() * 0.78), 220, 40)

    def _tick(self):
        self.pulse = 0.5 + 0.5 * math.sin((time.time() - self.start_time) * 2.6)
        self.update()

    def trigger_activate(self, source: str = "clap"):
        if self.timer.isActive():
            self.timer.stop()
        self.activated.emit(source)
        self.close()

    def paintEvent(self, a0):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        w, h = float(self.width()), float(self.height())
        cx, cy = w / 2.0, h / 2.0 - 40.0
        t = time.time() - self.start_time

        bg = QRadialGradient(cx, cy, max(w, h) * 0.7)
        bg.setColorAt(0, QColor(10, 18, 38, 250))
        bg.setColorAt(1, QColor(4, 7, 16, 255))
        painter.fillRect(self.rect(), QBrush(bg))

        glow_r = 140 + 28 * self.pulse
        grad = QRadialGradient(cx, cy, glow_r)
        grad.setColorAt(0, QColor(56, 189, 248, int(85 + 45 * self.pulse)))
        grad.setColorAt(1, Qt.GlobalColor.transparent)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(grad))
        painter.drawEllipse(QPointF(cx, cy), glow_r, glow_r)

        pen = QPen(QColor(56, 189, 248, 175), 2.5)
        pen.setCapStyle(_ROUND_CAP)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawArc(QRectF(cx - 64, cy - 64, 128, 128), int((t * 36) % 360) * 16, 240 * 16)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(186, 230, 253, int(190 + 50 * self.pulse)))
        painter.drawEllipse(QPointF(cx, cy), 18 + 4 * self.pulse, 18 + 4 * self.pulse)

        painter.setPen(QColor(226, 232, 240))
        painter.setFont(QFont("Helvetica Neue", 22, QFont.Bold))
        painter.drawText(QRect(0, int(cy + 105), int(w), 34), _ALIGN_CENTER_FLAG, "JARVIS IS STANDBY")

        painter.setPen(QColor(56, 189, 248))
        painter.setFont(QFont("Helvetica Neue", 13, QFont.Medium))
        painter.drawText(QRect(0, int(cy + 145), int(w), 28), _ALIGN_CENTER_FLAG, "CLAP TWICE TO ACTIVATE")

    def keyPressEvent(self, a0):
        if a0 is not None and a0.key() in (Qt.Key.Key_Space, Qt.Key.Key_Return, Qt.Key.Key_Escape):
            self.trigger_activate("manual")


# ============================================================================
# AUDIO CUES (NORMALIZED, NON-CLIPPING)
# ============================================================================
class IronManSoundSystem:
    """Lightweight synthesized UI audio cues."""

    def __init__(self):
        self.sounds = {}
        if SOUND_ENABLED:
            self.load_iron_man_sounds()
        logger.info("Sound System initialized")

    def load_iron_man_sounds(self):
        sound_presets = {
            "boot": self.generate_boot_sound(),
            "arc_reactor": self.generate_arc_reactor_sound(),
            "hud_activate": self.generate_hud_sound(),
            "success": self.generate_success_sound(),
            "error": self.generate_error_sound()
        }
        for name, data in sound_presets.items():
            if data is not None:
                try:
                    self.sounds[name] = pygame.sndarray.make_sound(data)
                except Exception:
                    pass

    def generate_boot_sound(self):
        duration = 1.4
        sample_rate = 44100
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        freq1 = 0.55 * np.exp(-t * 1.3) * np.sin(2 * np.pi * 65 * t)
        freq2 = 0.45 * np.exp(-t / 1.5) * np.sin(2 * np.pi * 130 * t)
        sound = np.clip(0.75 * (freq1 + 0.65 * freq2), -1.0, 1.0)
        sound = np.int16(sound * 32767)
        return np.vstack((sound, sound)).T

    def generate_arc_reactor_sound(self):
        duration = 1.8
        sample_rate = 44100
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        base = 0.50 * np.sin(2 * np.pi * 60 * t)
        harmonic1 = 0.30 * np.sin(2 * np.pi * 180 * t + 0.5)
        pulse = 0.20 * np.exp(-np.mod(t, 0.5) * 10) * np.sin(2 * np.pi * 240 * t)
        sound = np.clip(0.7 * (base + harmonic1 + pulse), -1.0, 1.0)
        sound = np.int16(sound * 32767)
        return np.vstack((sound, sound)).T

    def generate_hud_sound(self):
        duration = 0.22
        sample_rate = 44100
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        sweep = np.linspace(520, 880, len(t))
        sound = np.clip(0.32 * np.sin(2 * np.pi * sweep * t) * np.exp(-t * 8), -1.0, 1.0)
        sound = np.int16(sound * 32767)
        return np.vstack((sound, sound)).T

    def generate_success_sound(self):
        duration = 0.24
        sample_rate = 44100
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        sound = np.clip(0.25 * np.sin(2 * np.pi * 740 * t) * np.exp(-t * 9), -1.0, 1.0)
        sound = np.int16(sound * 32767)
        return np.vstack((sound, sound)).T

    def generate_error_sound(self):
        duration = 0.35
        sample_rate = 44100
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        sweep = np.linspace(600, 280, len(t))
        sound = np.clip(0.38 * np.sin(2 * np.pi * sweep * t) * np.exp(-t * 5), -1.0, 1.0)
        sound = np.int16(sound * 32767)
        return np.vstack((sound, sound)).T

    def play_sound(self, name, volume=0.45):
        if not SOUND_ENABLED or name not in self.sounds:
            return
        try:
            channel = pygame.mixer.find_channel()
            if channel:
                self.sounds[name].set_volume(volume)
                channel.play(self.sounds[name])
        except Exception as e:
            logger.debug(f"Sound play error: {e}")


# ============================================================================
# REAL-TIME STATE-SYNCHRONIZED BACKEND INTEGRATOR
# ============================================================================
class JarvisBackendIntegrator(QThread):
    """Synchronizes real backend states, VAD listening, double-clap activation, and conversation saving."""

    state_changed = _qt_signal(str)
    command_received = _qt_signal(str, str)       # (text, audio_path)
    response_ready = _qt_signal(str, str)         # (text, audio_path)
    error_occurred = _qt_signal(str)
    hotword_detected = _qt_signal()
    double_clap_detected = _qt_signal()
    audio_level_changed = _qt_signal(float)
    tts_level_changed = _qt_signal(float)
    language_detected = _qt_signal(str)
    conversations_updated = _qt_signal()
    mute_state_changed = _qt_signal(bool)
    shutdown_requested = _qt_signal()

    def __init__(self):
        super().__init__()
        self.jarvis_instance = None
        self.running = True
        self.voice_active = True
        self.auto_listen = True
        self.command_queue = queue.Queue()
        self.current_state = "INITIALIZING"
        self.last_command_time = 0.0
        self.state_lock = threading.Lock()
        self.active_listening = False
        self._speaking_lock = threading.Lock()
        self._greeted = False
        self._greeting_done = False
        self._startup_wait_deadline = time.time() + 8.0
        self._clap_activated = False
        self.standby_mode = False
        logger.info("Backend Integrator initialized")

    def connect_to_jarvis(self, jarvis_instance):
        self.jarvis_instance = jarvis_instance

        if hasattr(jarvis_instance, 'register_state_callback'):
            jarvis_instance.register_state_callback(self._on_core_state_change)

        if getattr(jarvis_instance, 'audio_engine', None):
            jarvis_instance.audio_engine.audio_level_callback = self._on_mic_level

        if hasattr(jarvis_instance, 'enhanced_speech_manager'):
            jarvis_instance.enhanced_speech_manager.tts_level_callback = self._on_tts_level

        logger.info("✅ JARVIS instance connected to backend")
        self.set_state("ONLINE")

    def _on_core_state_change(self, sys_state):
        mapping = {
            "idle": "ONLINE",
            "initializing": "INITIALIZING",
            "listening": "LISTENING",
            "user_speaking": "USER_SPEAKING",
            "processing": "PROCESSING",
            "understanding": "UNDERSTANDING",
            "thinking": "THINKING",
            "executing": "EXECUTING",
            "speaking": "SPEAKING",
            "interrupted": "INTERRUPTED",
            "error": "ERROR",
        }
        val = sys_state.value if hasattr(sys_state, 'value') else str(sys_state).lower()
        gui_state = mapping.get(val, val.upper())
        self.set_state(gui_state)

    def _on_mic_level(self, level: float):
        self.audio_level_changed.emit(float(level))

    def _on_tts_level(self, level: float):
        self.tts_level_changed.emit(float(level))

    def set_state(self, new_state: str):
        with self.state_lock:
            if self.current_state != new_state:
                logger.info(f"State change: {self.current_state} -> {new_state}")
                self.current_state = new_state
                self.state_changed.emit(new_state)

    def interrupt(self):
        if self.jarvis_instance and hasattr(self.jarvis_instance, 'interrupt_speech'):
            self.jarvis_instance.interrupt_speech()
        self.set_state("INTERRUPTED")

    def _save_message(self, role: str, text: str, source: str = "text", audio_data=None, audio_path: Optional[str] = None) -> str:
        """Persist a message (+ optional audio) to ConversationManager and return saved audio_path."""
        cm = getattr(self.jarvis_instance, 'conversation_manager', None)
        if not cm:
            return audio_path or ""
        conv = cm.get_active_conversation()
        conv_id = conv["id"]
        lang = getattr(self.jarvis_instance, 'last_user_language', 'en')
        if not isinstance(lang, str):
            lang = 'en'

        saved_audio = audio_path
        if audio_data is not None:
            temp_msg_id = f"msg_{int(time.time() * 1000)}_{len(conv['messages']) + 1}"
            saved_audio = cm.save_user_audio(conv_id, temp_msg_id, audio_data)

        cm.add_message(
            role=role,
            text=text,
            source=source,
            language=lang,
            audio_path=saved_audio,
            conv_id=conv_id,
        )
        self.conversations_updated.emit()
        return saved_audio or ""

    def emit_startup_greeting(self):
        if self._greeted or not self.jarvis_instance:
            return
        self._greeted = True

        def _greet():
            try:
                greeting = (
                    self.jarvis_instance.get_startup_greeting()
                    if hasattr(self.jarvis_instance, 'get_startup_greeting')
                    else "Hey! JARVIS is online. What's up?"
                )
                audio_target = self._next_assistant_audio_target()
                if hasattr(self.jarvis_instance, 'speak'):
                    self.set_state("SPEAKING")
                    self.jarvis_instance.speak(greeting, save_audio_path=audio_target)
                actual_audio = getattr(
                    getattr(self.jarvis_instance, 'enhanced_speech_manager', None),
                    'last_audio_path',
                    None,
                )
                self._save_message("assistant", greeting, source="voice", audio_path=actual_audio)
                self.response_ready.emit(greeting, actual_audio or "")
                self.set_state("ONLINE")
            finally:
                self._greeting_done = True

        threading.Thread(target=_greet, daemon=True).start()

    def _next_assistant_audio_target(self) -> Optional[str]:
        cm = getattr(self.jarvis_instance, 'conversation_manager', None)
        if not cm:
            return None
        conv = cm.get_active_conversation()
        msg_id = f"msg_{int(time.time() * 1000)}_{len(conv['messages']) + 1}_jarvis"
        return str(cm.get_audio_path(conv["id"], msg_id, "aiff").with_suffix(""))

    def safe_listen(self, timeout: float = 4.5):
        if not self.jarvis_instance or not hasattr(self.jarvis_instance, 'listen'):
            return None
        if not getattr(self.jarvis_instance, 'recognizer', None):
            return None
        try:
            self.active_listening = True
            return self.jarvis_instance.listen(timeout=timeout)
        except Exception as e:
            logger.error(f"Listen error: {e}")
            return None
        finally:
            self.active_listening = False

    def _handle_double_clap_activation(self):
        logger.info("👏 Double-clap activation detected!")
        self._greeted = True
        self.double_clap_detected.emit()
        if not self.jarvis_instance:
            return
        self.jarvis_instance.active_session = True
        greeting = "Yes, I'm here! What can I do for you?"
        audio_target = self._next_assistant_audio_target()
        self.set_state("SPEAKING")
        if hasattr(self.jarvis_instance, 'speak'):
            self.jarvis_instance.speak(greeting, save_audio_path=audio_target)
        actual_audio = getattr(
            getattr(self.jarvis_instance, 'enhanced_speech_manager', None),
            'last_audio_path',
            None,
        )
        self._save_message("assistant", greeting, source="voice", audio_path=actual_audio)
        self.response_ready.emit(greeting, actual_audio or "")
        self.set_state("LISTENING")

    def run(self):
        logger.info("Starting backend thread")
        while self.running:
            try:
                if not self.jarvis_instance:
                    time.sleep(0.2)
                    continue

                self.process_queued_commands_safe()

                # Wait until startup greeting finishes so mic never records JARVIS's own greeting
                if not self._greeting_done and (self._greeted or time.time() < self._startup_wait_deadline):
                    time.sleep(0.05)
                    continue

                if (
                    self.current_state in ("ONLINE", "INTERRUPTED")
                    and not self.voice_active
                    and getattr(self.jarvis_instance, 'recognizer', None) is not None
                ):
                    cfg = getattr(self.jarvis_instance, 'config', None)
                    clap_enabled = bool(cfg.get('double_clap_enabled', True)) if cfg else True
                    audio_eng = getattr(self.jarvis_instance, 'audio_engine', None)
                    unmuted = False
                    if clap_enabled and audio_eng and audio_eng.available:
                        if audio_eng.detect_double_clap(timeout=0.55):
                            unmuted = True
                    if not unmuted and hasattr(self.jarvis_instance, 'listen_for_unmute'):
                        if self.jarvis_instance.listen_for_unmute():
                            unmuted = True
                    if unmuted:
                        self.voice_active = True
                        self.jarvis_instance.voice_muted = False
                        self.mute_state_changed.emit(True)
                        self.set_state("SPEAKING")
                        self.jarvis_instance.speak("Unmuted and listening, sir.", language="en")
                        self.response_ready.emit("Unmuted and listening, sir.", "")
                        self.set_state("ONLINE")
                        continue

                if (
                    self.current_state in ("ONLINE", "INTERRUPTED")
                    and self.voice_active
                    and getattr(self.jarvis_instance, 'recognizer', None) is not None
                ):
                    cfg = getattr(self.jarvis_instance, 'config', None)
                    continuous = bool(cfg.get('continuous_listening', True)) if cfg else True
                    clap_enabled = bool(cfg.get('double_clap_enabled', True)) if cfg else True
                    audio_eng = getattr(self.jarvis_instance, 'audio_engine', None)

                    if not self.standby_mode and (continuous or getattr(self.jarvis_instance, 'active_session', False)):
                        command = self.safe_listen(timeout=8.0)
                        if command and len(command.strip()) >= 2:
                            audio_data = getattr(self.jarvis_instance, 'last_audio_data', None)
                            saved_wav = self._save_message("user", command, source="voice", audio_data=audio_data)
                            self.command_received.emit(command, saved_wav)
                            self.process_command_safe(command)
                        else:
                            if getattr(audio_eng, 'double_clap_detected_in_wait', False) if audio_eng else False:
                                audio_eng.double_clap_detected_in_wait = False
                                self.voice_active = False
                                self.jarvis_instance.voice_muted = True
                                self.jarvis_instance.interrupt_speech()
                                self.mute_state_changed.emit(False)
                                self.jarvis_instance.speak("Muted, sir.", language="en")
                                self.response_ready.emit("Muted via double-clap. Double-clap or say 'unmute' anytime.", "")
                            elif getattr(self.jarvis_instance, 'last_unclear_speech', False):
                                self.jarvis_instance.last_unclear_speech = False
                                meta = getattr(audio_eng, 'last_capture_meta', {}) if audio_eng else {}
                                if float(meta.get('snr_db', 0.0)) >= 7.0 and float(meta.get('duration_s', 0.0)) >= 0.65:
                                    repeat_msg = self.jarvis_instance.get_repeat_prompt()
                                    self.set_state("SPEAKING")
                                    self.jarvis_instance.speak(repeat_msg, language=getattr(self.jarvis_instance, 'last_user_language', 'en'))
                                    self.response_ready.emit(repeat_msg, "")
                            if self.current_state != "ONLINE":
                                self.set_state("ONLINE")
                    else:
                        # Standby mode: wait for Double-Clap or Hotword
                        if clap_enabled and audio_eng and audio_eng.available:
                            if audio_eng.detect_double_clap(timeout=0.8):
                                self._handle_double_clap_activation()
                                continue
                        if self.jarvis_instance.hotword_listen():
                            self.hotword_detected.emit()
                            self.jarvis_instance.active_session = True
                            command = self.safe_listen(timeout=5.0)
                            if command and len(command.strip()) >= 2:
                                audio_data = getattr(self.jarvis_instance, 'last_audio_data', None)
                                saved_wav = self._save_message("user", command, source="voice", audio_data=audio_data)
                                self.command_received.emit(command, saved_wav)
                                self.process_command_safe(command)
                            else:
                                self.set_state("ONLINE")

                time.sleep(0.05)
            except Exception as e:
                logger.error(f"Backend thread error: {e}")
                self.error_occurred.emit(str(e))
                self.set_state("ONLINE")
                time.sleep(0.5)

    def process_command_safe(self, command: str):
        if not command or len(command.strip()) < 1:
            self.set_state("ONLINE")
            return
        logger.info(f"Processing command: {command}")
        self.last_command_time = time.time()
        self.set_state("PROCESSING")
        threading.Thread(
            target=self._process_command_thread_safe,
            args=(command,),
            daemon=True
        ).start()

    def _process_command_thread_safe(self, command: str):
        try:
            if not self.jarvis_instance:
                self.set_state("ONLINE")
                return

            if hasattr(self.jarvis_instance, 'process_command_streaming') or hasattr(self.jarvis_instance, 'process_command'):
                audio_target = self._next_assistant_audio_target()
                used_streaming = False
                response = ""
                interrupted = False

                stream_fn = getattr(self.jarvis_instance, 'process_command_streaming', None)
                if callable(stream_fn) and not getattr(stream_fn, '_mock_name', None):
                    with self._speaking_lock:
                        res = stream_fn(command, save_audio_path=audio_target)
                    if isinstance(res, tuple) and len(res) >= 2:
                        response = res[0] or ""
                        interrupted = bool(res[1])
                        used_streaming = True

                if not used_streaming and hasattr(self.jarvis_instance, 'process_command'):
                    response = self.jarvis_instance.process_command(command) or ""

                lang = getattr(self.jarvis_instance, 'last_user_language', None)
                if isinstance(lang, str) and lang:
                    self.language_detected.emit(lang)
                else:
                    lang = None

                if response == "SESSION_END":
                    self._save_message("assistant", response, source="text")
                    self.response_ready.emit(response, "")
                    self.set_state("ONLINE")
                    return

                muted_now = getattr(self.jarvis_instance, 'voice_muted', False) is True
                if self.voice_active == muted_now:
                    self.voice_active = not muted_now
                    self.mute_state_changed.emit(self.voice_active)

                if getattr(self.jarvis_instance, 'shutdown_requested', False) is True:
                    if response and not used_streaming and hasattr(self.jarvis_instance, 'speak'):
                        self.jarvis_instance.speak(response)
                    self.response_ready.emit(response or "Shutting down now, sir. Goodbye.", "")
                    self.shutdown_requested.emit()
                    self.running = False
                    return

                actual_audio = ""
                if used_streaming:
                    actual_audio = getattr(
                        getattr(self.jarvis_instance, 'enhanced_speech_manager', None),
                        'last_audio_path',
                        None,
                    ) or ""
                    if response:
                        self._save_message("assistant", response, source="voice" if actual_audio else "text", audio_path=actual_audio or None)
                    self.response_ready.emit(response, actual_audio)
                    if interrupted:
                        self.set_state("INTERRUPTED")
                        time.sleep(0.1)
                elif (
                    hasattr(self.jarvis_instance, 'speak')
                    and response
                    and len(response.strip()) > 0
                ):
                    audio_target = self._next_assistant_audio_target()
                    with self._speaking_lock:
                        self.set_state("SPEAKING")
                        try:
                            interrupted = self.jarvis_instance.speak(
                                response, language=lang, save_audio_path=audio_target
                            )
                            actual_audio = getattr(
                                getattr(self.jarvis_instance, 'enhanced_speech_manager', None),
                                'last_audio_path',
                                None,
                            ) or ""
                            self._save_message("assistant", response, source="voice", audio_path=actual_audio or None)
                            self.response_ready.emit(response, actual_audio)
                            if interrupted:
                                self.set_state("INTERRUPTED")
                                time.sleep(0.1)
                        except Exception as e:
                            logger.error(f"Speak error: {e}")
                            self._save_message("assistant", response, source="text")
                            self.response_ready.emit(response, "")
                else:
                    if response:
                        self._save_message("assistant", response, source="text")
                    self.response_ready.emit(response, "")

                self.set_state("ONLINE")
            else:
                self.response_ready.emit("System error: Processing unavailable", "")
                self.set_state("ONLINE")
        except Exception as e:
            logger.error(f"Command processing error: {e}")
            self.error_occurred.emit(str(e))
            self.response_ready.emit(f"Error: {str(e)[:80]}", "")
            self.set_state("ONLINE")

    def process_queued_commands_safe(self):
        try:
            if not self.command_queue.empty():
                command = self.command_queue.get_nowait()
                if self.current_state == "SPEAKING":
                    self.interrupt()
                self._save_message("user", command, source="text")
                self.process_command_safe(command)
        except queue.Empty:
            pass
        except Exception as e:
            logger.error(f"Queue processing error: {e}")

    def send_command(self, command: str):
        logger.info(f"Queueing command: {command}")
        if self.current_state == "SPEAKING":
            self.interrupt()
        self.command_queue.put(command)
        if self.current_state in ("ONLINE", "IDLE", "INTERRUPTED"):
            self.process_queued_commands_safe()

    def stop(self):
        self.running = False
        if self.jarvis_instance and hasattr(self.jarvis_instance, 'interrupt_speech'):
            try:
                self.jarvis_instance.interrupt_speech()
            except Exception:
                pass
        self.wait(1500)


# ============================================================================
# CENTRAL ANIMATED DYNAMIC ARC REACTOR VISUALIZER
# ============================================================================
class AICoreWidget(QWidget):
    """Futuristic Dynamic ARC Reactor with smooth state transitions & audio-reactive energy rings."""

    clicked = _qt_signal()

    STATE_PALETTES = {
        "INITIALIZING": (QColor(56, 189, 248), QColor(14, 165, 233), "INITIALIZING"),
        "ONLINE":       (QColor(56, 189, 248), QColor(37, 99, 235),  "READY"),
        "IDLE":         (QColor(56, 189, 248), QColor(37, 99, 235),  "READY"),
        "LISTENING":    (QColor(16, 185, 129), QColor(56, 189, 248), "LISTENING"),
        "USER_SPEAKING":(QColor(52, 211, 153), QColor(34, 211, 238), "HEARING YOU"),
        "PROCESSING":   (QColor(245, 158, 11), QColor(251, 191, 36), "PROCESSING"),
        "UNDERSTANDING":(QColor(245, 158, 11), QColor(251, 191, 36), "UNDERSTANDING"),
        "THINKING":     (QColor(139, 92, 246), QColor(56, 189, 248), "THINKING"),
        "EXECUTING":    (QColor(14, 165, 233), QColor(16, 185, 129), "EXECUTING"),
        "SPEAKING":     (QColor(34, 211, 238), QColor(56, 189, 248), "SPEAKING"),
        "INTERRUPTED":  (QColor(251, 146, 60), QColor(244, 63, 94),  "INTERRUPTED"),
        "ERROR":        (QColor(244, 63, 94),  QColor(225, 29, 72),  "ERROR"),
    }

    def __init__(self):
        super().__init__()
        self.state = "ONLINE"
        self.phase = 0.0
        self.rotation = 0.0
        self.audio_level = 0.0
        self.smooth_level = 0.0
        self.target_primary = QColor(56, 189, 248)
        self.current_primary = QColor(56, 189, 248)
        self.target_secondary = QColor(37, 99, 235)
        self.current_secondary = QColor(37, 99, 235)
        self.setMinimumSize(250, 250)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(33)

    def set_state(self, state: str):
        self.state = state.upper() if state else "ONLINE"
        p, s, _ = self.STATE_PALETTES.get(self.state, self.STATE_PALETTES["ONLINE"])
        self.target_primary = p
        self.target_secondary = s

    def set_audio_level(self, level: float):
        self.audio_level = max(0.0, min(1.0, float(level)))

    def _lerp_color(self, c1: QColor, c2: QColor, t: float) -> QColor:
        return QColor(
            int(c1.red() + (c2.red() - c1.red()) * t),
            int(c1.green() + (c2.green() - c1.green()) * t),
            int(c1.blue() + (c2.blue() - c1.blue()) * t),
        )

    def _tick(self):
        self.phase += 0.065
        speed = 2.5 if self.state in ("PROCESSING", "THINKING") else 0.85
        self.rotation = (self.rotation + speed) % 360.0
        self.smooth_level += (self.audio_level - self.smooth_level) * 0.35
        self.current_primary = self._lerp_color(self.current_primary, self.target_primary, 0.14)
        self.current_secondary = self._lerp_color(self.current_secondary, self.target_secondary, 0.14)
        self.update()

    def mousePressEvent(self, a0):
        self.clicked.emit()
        super().mousePressEvent(a0)

    def paintEvent(self, a0):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)

        w, h = self.width(), self.height()
        cx, cy = w / 2.0, h / 2.0
        base_r = min(w, h) * 0.27
        breathe = math.sin(self.phase) * 0.05
        reactive = self.smooth_level * (0.26 if self.state in ("LISTENING", "USER_SPEAKING", "SPEAKING") else 0.06)
        core_r = base_r * (1.0 + breathe + reactive)

        primary = self.current_primary
        secondary = self.current_secondary

        # 1. Ambient ARC Reactor Halo
        halo_r = core_r * 2.2
        halo = QRadialGradient(cx, cy, halo_r)
        halo.setColorAt(0.0, QColor(primary.red(), primary.green(), primary.blue(), 75))
        halo.setColorAt(0.45, QColor(secondary.red(), secondary.green(), secondary.blue(), 26))
        halo.setColorAt(1.0, Qt.GlobalColor.transparent)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(halo))
        painter.drawEllipse(QPointF(cx, cy), halo_r, halo_r)

        # 2. Segmented Reactor Coils (10 precision coils around the ring)
        coil_r_in = core_r * 0.94
        coil_r_out = core_r * 1.12
        for i in range(10):
            angle = math.radians(i * 36.0 + self.rotation * 0.4)
            x1, y1 = cx + math.cos(angle) * coil_r_in, cy + math.sin(angle) * coil_r_in
            x2, y2 = cx + math.cos(angle) * coil_r_out, cy + math.sin(angle) * coil_r_out
            pen = QPen(QColor(primary.red(), primary.green(), primary.blue(), 195), 3.0)
            pen.setCapStyle(_ROUND_CAP)
            painter.setPen(pen)
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

        # 3. Audio-reactive radial waveform ring during active speech/listening
        if self.state in ("LISTENING", "USER_SPEAKING", "SPEAKING", "INTERRUPTED"):
            bars = 44
            ring_r = core_r * 1.30
            for i in range(bars):
                angle = (2.0 * math.pi * i) / bars + self.phase * 0.2
                wave = 0.5 + 0.5 * math.sin(i * 0.65 + self.phase * 3.0)
                amp = (3.5 + 24.0 * self.smooth_level) * (0.4 + 0.6 * wave)
                x1, y1 = cx + math.cos(angle) * ring_r, cy + math.sin(angle) * ring_r
                x2, y2 = cx + math.cos(angle) * (ring_r + amp), cy + math.sin(angle) * (ring_r + amp)
                pen = QPen(QColor(primary.red(), primary.green(), primary.blue(), 185), 2.0)
                pen.setCapStyle(_ROUND_CAP)
                painter.setPen(pen)
                painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

        # 4. Rotating precision orbital arcs
        arc_specs = [
            (core_r * 1.18, self.rotation * 1.1, 105, 2.2, 185),
            (core_r * 1.40, -self.rotation * 1.5, 80, 1.8, 135),
        ]
        if self.state in ("PROCESSING", "THINKING"):
            arc_specs.append((core_r * 1.58, self.rotation * 2.4, 65, 2.2, 165))

        for r, rot, span, width_px, alpha in arc_specs:
            pen = QPen(QColor(secondary.red(), secondary.green(), secondary.blue(), alpha), width_px)
            pen.setCapStyle(_ROUND_CAP)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            rect = QRectF(cx - r, cy - r, r * 2.0, r * 2.0)
            painter.drawArc(rect, int(rot * 16), span * 16)
            painter.drawArc(rect, int((rot + 180) * 16), span * 16)

        # 5. Inner ARC Reactor Triangle & Luminous Core
        inner_grad = QRadialGradient(cx, cy, core_r * 0.85)
        inner_grad.setColorAt(0.0, QColor(240, 249, 255, 240))
        inner_grad.setColorAt(0.35, QColor(primary.red(), primary.green(), primary.blue(), 210))
        inner_grad.setColorAt(0.85, QColor(secondary.red(), secondary.green(), secondary.blue(), 145))
        inner_grad.setColorAt(1.0, QColor(15, 23, 42, 190))
        painter.setPen(QPen(QColor(224, 242, 254, 95), 1.4))
        painter.setBrush(QBrush(inner_grad))
        painter.drawEllipse(QPointF(cx, cy), core_r * 0.76, core_r * 0.76)

        # Subtle inverted reactor triangle inside core
        tri_r = core_r * 0.42
        pts = [
            QPointF(
                cx + tri_r * math.cos(math.radians(90 + k * 120 + self.rotation * 0.25)),
                cy + tri_r * math.sin(math.radians(90 + k * 120 + self.rotation * 0.25)),
            )
            for k in range(3)
        ]
        painter.setPen(QPen(QColor(255, 255, 255, 130), 1.5))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPolygon(QPolygonF(pts))


ArcReactorWidget = AICoreWidget


class FloatingMiniReactorWidget(QWidget):
    """Siri-style always-on-top top-left floating Arc Reactor shown when HUD is minimized."""

    restore_requested = _qt_signal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S Mini Reactor")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(_WA_TRANSLUCENT_BG)
        self.setFixedSize(116, 126)
        self._drag_offset = None
        self._dragged = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(2)

        self.core = AICoreWidget()
        self.core.setMinimumSize(84, 84)
        self.core.setFixedSize(84, 84)
        self.core.setToolTip("JARVIS Active — Click to open HUD")
        _connect_signal(self.core.clicked, self._on_core_clicked)
        layout.addWidget(self.core, alignment=Qt.AlignmentFlag.AlignCenter)

        self.state_pill = QLabel("READY")
        self.state_pill.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.state_pill.setStyleSheet("""
            QLabel {
                color: #38BDF8;
                background: rgba(10, 15, 28, 220);
                border: 1px solid rgba(56, 189, 248, 120);
                border-radius: 9px;
                padding: 2px 8px;
                font-size: 9px;
                font-weight: 700;
                letter-spacing: 1px;
            }
        """)
        layout.addWidget(self.state_pill, alignment=Qt.AlignmentFlag.AlignCenter)
        self.dock_top_left()

    def dock_top_left(self):
        """Position the mini reactor at the top-left corner of the primary screen."""
        screen = _primary_screen_geometry()
        self.move(screen.left() + 18, screen.top() + 18)

    def set_state(self, state: str):
        self.core.set_state(state)
        p, _, label = AICoreWidget.STATE_PALETTES.get(
            (state or "ONLINE").upper(),
            AICoreWidget.STATE_PALETTES["ONLINE"],
        )
        self.state_pill.setText(label)
        self.state_pill.setStyleSheet(f"""
            QLabel {{
                color: rgb({p.red()}, {p.green()}, {p.blue()});
                background: rgba(10, 15, 28, 225);
                border: 1px solid rgba({p.red()}, {p.green()}, {p.blue()}, 145);
                border-radius: 9px;
                padding: 2px 8px;
                font-size: 9px;
                font-weight: 700;
                letter-spacing: 1px;
            }}
        """)

    def set_audio_level(self, level: float):
        self.core.set_audio_level(level)

    def _on_core_clicked(self):
        if not self._dragged:
            self.restore_requested.emit()

    def mousePressEvent(self, a0):
        if a0 is not None and a0.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = a0.globalPos() - self.frameGeometry().topLeft()
            self._dragged = False
            a0.accept()

    def mouseMoveEvent(self, a0):
        if a0 is not None and (a0.buttons() & Qt.MouseButton.LeftButton) and self._drag_offset is not None:
            self._dragged = True
            self.move(a0.globalPos() - self._drag_offset)
            a0.accept()

    def mouseReleaseEvent(self, a0):
        if a0 is not None and a0.button() == Qt.MouseButton.LeftButton:
            if not self._dragged:
                self.restore_requested.emit()
            self._drag_offset = None
            self._dragged = False
            a0.accept()


# ============================================================================
# EXPANDABLE CONVERSATION HISTORY ITEM CARD
# ============================================================================
class ConversationItemWidget(QFrame):
    """Expandable sidebar item showing headline, timestamp, audio badge, preview, and actions."""

    open_requested = _qt_signal(str)
    rename_requested = _qt_signal(str)
    delete_requested = _qt_signal(str)

    def __init__(self, conv: dict, is_active: bool = False):
        super().__init__()
        self.conv_id = conv["id"]
        self.expanded = False

        border_col = "rgba(56, 189, 248, 140)" if is_active else "rgba(148, 163, 184, 30)"
        bg_col = "rgba(30, 41, 59, 200)" if is_active else "rgba(15, 23, 42, 160)"
        self.setStyleSheet(f"""
            QFrame {{
                background: {bg_col};
                border: 1px solid {border_col};
                border-radius: 10px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(6)

        top_row = QHBoxLayout()
        top_row.setSpacing(6)

        self.expand_btn = QPushButton("▸")
        self.expand_btn.setFixedSize(20, 20)
        self.expand_btn.setStyleSheet("background: transparent; color: #94A3B8; border: none; font-size: 11px;")
        _connect_signal(self.expand_btn.clicked, self.toggle_expand)

        headline = conv.get("headline", "New Conversation")
        self.title_btn = QPushButton(headline[:28] + ("..." if len(headline) > 28 else ""))
        self.title_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: #F1F5F9;
                border: none;
                text-align: left;
                font-size: 12px;
                font-weight: 600;
            }
            QPushButton:hover { color: #38BDF8; }
        """)
        _connect_signal(self.title_btn.clicked, lambda: self.open_requested.emit(self.conv_id))

        top_row.addWidget(self.expand_btn)
        top_row.addWidget(self.title_btn, 1)
        layout.addLayout(top_row)

        msgs = conv.get("messages", [])
        has_audio = any(m.get("audio_path") for m in msgs)
        updated = conv.get("updated_at", "")[:16].replace("T", " ")
        meta_txt = f"{len(msgs)} msgs • {updated}" + (" • Audio" if has_audio else "")
        meta = QLabel(meta_txt)
        meta.setStyleSheet("color: #64748B; font-size: 10px; background: transparent; border: none; padding-left: 22px;")
        layout.addWidget(meta)

        # Expandable details container
        self.details_box = QWidget()
        self.details_box.setVisible(False)
        d_layout = QVBoxLayout(self.details_box)
        d_layout.setContentsMargins(22, 4, 0, 2)
        d_layout.setSpacing(4)

        preview_lines = []
        for m in msgs[:3]:
            who = "You" if m.get("role") == "user" else "JARVIS"
            snippet = m.get("text", "").replace("\n", " ")[:55]
            preview_lines.append(f"{who}: {snippet}")
        preview_lbl = QLabel("\n".join(preview_lines) if preview_lines else "Empty conversation")
        preview_lbl.setWordWrap(True)
        preview_lbl.setStyleSheet("color: #94A3B8; font-size: 10px; background: transparent; border: none;")
        d_layout.addWidget(preview_lbl)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(6)
        for label, sig in [("Open", self.open_requested), ("Rename", self.rename_requested), ("Delete", self.delete_requested)]:
            b = QPushButton(label)
            b.setFixedHeight(22)
            col = "#FDA4AF" if label == "Delete" else "#CBD5E1"
            b.setStyleSheet(f"""
                QPushButton {{
                    background: rgba(30, 41, 59, 180);
                    color: {col};
                    border: 1px solid rgba(148, 163, 184, 40);
                    border-radius: 5px;
                    font-size: 10px;
                    padding: 2px 8px;
                }}
                QPushButton:hover {{ background: rgba(56, 189, 248, 60); color: #FFFFFF; }}
            """)
            _connect_signal(b.clicked, lambda _=False, s=sig: s.emit(self.conv_id))
            btn_row.addWidget(b)
        d_layout.addLayout(btn_row)
        layout.addWidget(self.details_box)

    def toggle_expand(self):
        self.expanded = not self.expanded
        self.expand_btn.setText("▾" if self.expanded else "▸")
        self.details_box.setVisible(self.expanded)


# ============================================================================
# SETTINGS MODAL
# ============================================================================
class SettingsDialog(QDialog):
    """Minimal dark settings dialog for voice, language mode, double-clap, and barge-in."""

    def __init__(self, jarvis_core, parent=None):
        super().__init__(parent)
        self.jarvis_core = jarvis_core
        self.setWindowTitle("JARVIS Settings")
        self.setModal(True)
        self.setFixedWidth(480)
        self.setStyleSheet("""
            QDialog {
                background-color: #0B1120;
                color: #E2E8F0;
                border: 1px solid rgba(56, 189, 248, 80);
                border-radius: 12px;
            }
            QLabel { color: #CBD5E1; font-size: 13px; }
            QLineEdit {
                background-color: #131C31;
                color: #F8FAFC;
                border: 1px solid rgba(148, 163, 184, 60);
                border-radius: 6px;
                padding: 6px 10px;
            }
            QComboBox {
                background-color: #131C31;
                color: #F8FAFC;
                border: 1px solid rgba(148, 163, 184, 60);
                border-radius: 6px;
                padding: 6px 10px;
            }
            QCheckBox { color: #E2E8F0; spacing: 8px; font-size: 13px; }
            QPushButton {
                background-color: #1E293B;
                color: #F8FAFC;
                border: 1px solid rgba(56, 189, 248, 90);
                border-radius: 6px;
                padding: 6px 16px;
            }
            QPushButton:hover { background-color: #0284C7; }
        """)

        layout = QFormLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(22, 22, 22, 22)

        cfg = getattr(jarvis_core, 'config', None)
        ai_iface = getattr(jarvis_core, 'ai', None)

        # OpenRouter API Key & Model configuration
        existing_key = (
            (getattr(ai_iface, 'api_key', '') if ai_iface else '')
            or (cfg.get('api_key', '') if cfg else '')
            or os.environ.get('OPENROUTER_API_KEY', '')
        ).strip()
        key_row = QHBoxLayout()
        self.api_key_input = QLineEdit()
        self.api_key_input.setEchoMode(_ECHO_PASSWORD)
        self.api_key_input.setPlaceholderText("sk-or-v1-... (paste OpenRouter API key)")
        if existing_key:
            self.api_key_input.setText(existing_key)
        self._toggle_key_btn = QPushButton("Show")
        self._toggle_key_btn.setFixedWidth(64)
        _connect_signal(self._toggle_key_btn.clicked, self._toggle_key_visibility)
        key_row.addWidget(self.api_key_input, 1)
        key_row.addWidget(self._toggle_key_btn)
        layout.addRow("OpenRouter Key:", key_row)

        self.model_combo = QComboBox()
        self.model_combo.setEditable(True)
        models = [
            "openai/gpt-4o-mini",
            "openrouter/free",
            "google/gemma-4-26b-a4b-it:free",
            "nvidia/nemotron-3.5-lightning:free",
            "meta-llama/llama-3.3-70b-instruct",
            "qwen/qwen3.8-flash",
        ]
        cur_model = (getattr(ai_iface, 'model', '') if ai_iface else '') or (cfg.get('model', 'openai/gpt-4o-mini') if cfg else 'openai/gpt-4o-mini')
        if cur_model and cur_model not in models:
            models.insert(0, cur_model)
        self.model_combo.addItems(models)
        if cur_model:
            self.model_combo.setCurrentText(cur_model)
        layout.addRow("OpenRouter Model:", self.model_combo)

        test_row = QHBoxLayout()
        self.test_ai_btn = QPushButton("Test OpenRouter")
        _connect_signal(self.test_ai_btn.clicked, self._test_openrouter_key)
        self.ai_test_status = QLabel("Connected" if existing_key else "Key needed for cloud AI")
        self.ai_test_status.setStyleSheet("color: #34D399; font-size: 11px;" if existing_key else "color: #FBBF24; font-size: 11px;")
        test_row.addWidget(self.test_ai_btn)
        test_row.addWidget(self.ai_test_status, 1)
        layout.addRow("API Status:", test_row)

        self.llm_mode_combo = QComboBox()
        self.llm_mode_combo.addItems(["auto", "offline", "online"])
        if cfg:
            self.llm_mode_combo.setCurrentText(cfg.get("llm_mode", "auto"))
        layout.addRow("AI Mode (Auto/Offline):", self.llm_mode_combo)

        self.ollama_model_input = QLineEdit()
        self.ollama_model_input.setText(cfg.get("ollama_model", "jarvis-mark1") if cfg else "jarvis-mark1")
        layout.addRow("Local Ollama Model:", self.ollama_model_input)

        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["auto", "en", "hi", "hinglish", "pa"])
        if cfg:
            self.lang_combo.setCurrentText(cfg.get("language_mode", "auto"))
        layout.addRow("Language Mode:", self.lang_combo)

        self.voice_combo = QComboBox()
        voices = ["Daniel", "Rishi", "Alex", "Fred"]
        if jarvis_core and hasattr(jarvis_core, 'enhanced_speech_manager'):
            voices = jarvis_core.enhanced_speech_manager.get_available_voices() or voices
        self.voice_combo.addItems(voices)
        if cfg:
            cur_voice = cfg.get("tts_voice", voices[0])
            idx = self.voice_combo.findText(cur_voice)
            if idx >= 0:
                self.voice_combo.setCurrentIndex(idx)
            elif voices:
                self.voice_combo.setCurrentIndex(0)
        layout.addRow("Male / Primary Voice:", self.voice_combo)

        self.continuous_cb = QCheckBox("Continuous voice conversation")
        self.continuous_cb.setChecked(cfg.get("continuous_listening", True) if cfg else True)
        layout.addRow("", self.continuous_cb)

        self.barge_in_cb = QCheckBox("Allow voice interruption (Barge-in)")
        self.barge_in_cb.setChecked(cfg.get("interrupt_enabled", True) if cfg else True)
        layout.addRow("", self.barge_in_cb)

        self.clap_cb = QCheckBox("Double-Clap hands-free activation")
        self.clap_cb.setChecked(cfg.get("double_clap_enabled", True) if cfg else True)
        layout.addRow("", self.clap_cb)

        self.clap_sens_combo = QComboBox()
        self.clap_sens_combo.addItems(["Low (0.7)", "Normal (1.0)", "High (1.4)"])
        cur_sens = float(cfg.get("clap_sensitivity", 1.0)) if cfg else 1.0
        self.clap_sens_combo.setCurrentIndex(0 if cur_sens < 0.85 else (2 if cur_sens > 1.2 else 1))
        layout.addRow("Clap Sensitivity:", self.clap_sens_combo)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        _connect_signal(buttons.accepted, self.accept)
        _connect_signal(buttons.rejected, self.reject)
        layout.addRow(buttons)

    def _toggle_key_visibility(self):
        showing = self.api_key_input.echoMode() == _ECHO_NORMAL
        self.api_key_input.setEchoMode(_ECHO_PASSWORD if showing else _ECHO_NORMAL)
        self._toggle_key_btn.setText("Show" if showing else "Hide")

    def _test_openrouter_key(self):
        key = self.api_key_input.text().strip()
        ai_iface = getattr(self.jarvis_core, 'ai', None) if self.jarvis_core else None
        if ai_iface and hasattr(ai_iface, 'verify_api_key'):
            ok, msg = ai_iface.verify_api_key(key)
        else:
            ok, msg = bool(key), ("Key entered." if key else "No key provided.")
        self.ai_test_status.setText(msg)
        self.ai_test_status.setStyleSheet(
            "color: #34D399; font-size: 11px;" if ok else "color: #F87171; font-size: 11px;"
        )

    def apply(self):
        if not self.jarvis_core or not hasattr(self.jarvis_core, 'config'):
            return
        cfg = self.jarvis_core.config
        cfg.set("language_mode", self.lang_combo.currentText())
        cfg.set("continuous_listening", self.continuous_cb.isChecked())
        cfg.set("interrupt_enabled", self.barge_in_cb.isChecked())
        cfg.set("double_clap_enabled", self.clap_cb.isChecked())
        sens_map = {0: 0.7, 1: 1.0, 2: 1.4}
        cfg.set("clap_sensitivity", sens_map.get(self.clap_sens_combo.currentIndex(), 1.0))
        voice = self.voice_combo.currentText()
        if hasattr(self.jarvis_core, 'enhanced_speech_manager'):
            self.jarvis_core.enhanced_speech_manager.set_voice(voice)
        new_key = self.api_key_input.text().strip()
        selected_model = self.model_combo.currentText().strip() or "openai/gpt-4o-mini"
        ai_iface = getattr(self.jarvis_core, 'ai', None)
        if ai_iface and hasattr(ai_iface, 'set_api_key'):
            ai_iface.set_api_key(new_key, model=selected_model)
        else:
            cfg.set("model", selected_model)
        cfg.set("llm_mode", self.llm_mode_combo.currentText())
        ollama_model_name = self.ollama_model_input.text().strip() or "jarvis-mark1"
        cfg.set("ollama_model", ollama_model_name)
        if ai_iface:
            ai_iface.ollama_model = ollama_model_name
        save_env_var("OPENROUTER_API_KEY", new_key)
        services = getattr(self.jarvis_core, 'services_ready', None)
        if isinstance(services, dict):
            ollama_ok = bool(ai_iface and hasattr(ai_iface, 'is_ollama_available') and ai_iface.is_ollama_available())
            services['ai'] = bool(new_key) or ollama_ok


# ============================================================================
# PREMIUM MINIMALISTIC AI OS HUD + EXPANDABLE CONVERSATION SIDEBAR
# ============================================================================
class IronManHUD(QMainWindow):
    """Futuristic AI OS HUD with Dynamic ARC Reactor & Expandable Audio/Text Conversation Sidebar."""

    def __init__(self, backend, sound_system):
        super().__init__()
        self.backend = backend
        self.sound = sound_system
        self.voice_active = True
        self.sidebar_visible = True
        self.last_state_change_time = time.time()
        self.mini_reactor = FloatingMiniReactorWidget()
        _connect_signal(self.mini_reactor.restore_requested, self.restore_from_mini)

        self.setup_hud_window()
        self.init_hud_components()
        self.connect_signals()
        self.start_monitoring()
        self.refresh_conversation_sidebar()
        self._refresh_connection_label()

        logger.info("Premium AI OS HUD initialized")

    def setup_hud_window(self):
        self.setWindowTitle("J.A.R.V.I.S — AI OS")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(_WA_TRANSLUCENT_BG)

        screen = _primary_screen_geometry()
        w = min(1320, int(screen.width() * 0.88))
        h = min(800, int(screen.height() * 0.86))
        self.setGeometry(
            (screen.width() - w) // 2,
            (screen.height() - h) // 2,
            w, h
        )

        self.central_widget = QWidget()
        self.central_widget.setObjectName("RootShell")
        self.central_widget.setStyleSheet("""
            #RootShell {
                background-color: rgba(7, 11, 21, 244);
                border: 1px solid rgba(56, 189, 248, 55);
                border-radius: 22px;
            }
        """)
        self.setCentralWidget(self.central_widget)

    def init_hud_components(self):
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(20, 16, 20, 18)
        self.main_layout.setSpacing(14)

        self.create_status_bar()
        self.create_main_content()
        self.create_control_panel()

    def create_status_bar(self):
        self.status_bar = QFrame()
        self.status_bar.setFixedHeight(48)
        self.status_bar.setStyleSheet("""
            QFrame {
                background: rgba(15, 23, 42, 165);
                border: 1px solid rgba(148, 163, 184, 30);
                border-radius: 14px;
            }
        """)

        layout = QHBoxLayout(self.status_bar)
        layout.setContentsMargins(14, 4, 12, 4)
        layout.setSpacing(10)

        self.sidebar_btn = QPushButton("☰")
        self.sidebar_btn.setToolTip("Toggle Conversation History")
        self.sidebar_btn.setFixedSize(30, 30)
        self.sidebar_btn.setStyleSheet("""
            QPushButton {
                background: rgba(30, 41, 59, 180);
                color: #CBD5E1;
                border: 1px solid rgba(148, 163, 184, 40);
                border-radius: 8px;
                font-size: 13px;
            }
            QPushButton:hover { background: rgba(56, 189, 248, 60); color: #FFFFFF; }
        """)
        _connect_signal(self.sidebar_btn.clicked, self.toggle_sidebar)

        brand = QLabel("J.A.R.V.I.S")
        brand.setStyleSheet("color: #F8FAFC; font-size: 14px; font-weight: 700; letter-spacing: 3px; background: transparent; border: none;")

        self.status_indicator = QLabel("ONLINE")
        self.status_indicator.setStyleSheet("""
            QLabel {
                color: #38BDF8;
                font-size: 11px;
                font-weight: 600;
                background: rgba(56, 189, 248, 25);
                padding: 4px 12px;
                border-radius: 10px;
                border: 1px solid rgba(56, 189, 248, 90);
            }
        """)

        self.lang_badge = QLabel("AUTO")
        self.lang_badge.setStyleSheet("""
            QLabel {
                color: #A5B4FC;
                font-size: 10px;
                font-weight: 600;
                background: rgba(99, 102, 241, 25);
                padding: 3px 9px;
                border-radius: 8px;
                border: 1px solid rgba(99, 102, 241, 70);
            }
        """)

        self.clap_badge = QLabel("CLAP: ON")
        self.clap_badge.setStyleSheet("color: #38BDF8; font-size: 10px; font-weight: 600; background: transparent; border: none;")

        self.mic_status_label = QLabel("MIC: READY")
        self.mic_status_label.setStyleSheet("color: #34D399; font-size: 11px; background: transparent; border: none;")

        self.cpu_label = QLabel("CPU 0%")
        self.ram_label = QLabel("RAM 0%")
        for lbl in (self.cpu_label, self.ram_label):
            lbl.setStyleSheet("color: #94A3B8; font-size: 11px; font-family: 'Menlo', 'Consolas'; background: transparent; border: none;")

        self.time_label = QLabel()
        self.time_label.setStyleSheet("color: #E2E8F0; font-size: 12px; font-weight: 600; background: transparent; border: none;")
        self.date_label = QLabel()
        self.date_label.setStyleSheet("color: #64748B; font-size: 11px; background: transparent; border: none;")

        settings_btn = QPushButton("⚙")
        settings_btn.setToolTip("Settings")
        settings_btn.setFixedSize(30, 30)
        settings_btn.setStyleSheet(self.sidebar_btn.styleSheet())
        _connect_signal(settings_btn.clicked, self.open_settings)

        self.mini_btn = QPushButton("—")
        self.mini_btn.setToolTip("Minimize to Top-Left Mini Reactor")
        self.mini_btn.setFixedSize(30, 30)
        self.mini_btn.setStyleSheet(self.sidebar_btn.styleSheet())
        _connect_signal(self.mini_btn.clicked, self.minimize_to_mini)

        close_btn = QPushButton("✕")
        close_btn.setToolTip("Close JARVIS")
        close_btn.setFixedSize(30, 30)
        close_btn.setStyleSheet("""
            QPushButton {
                background: rgba(244, 63, 94, 35);
                color: #FDA4AF;
                border: 1px solid rgba(244, 63, 94, 80);
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover { background: rgba(244, 63, 94, 180); color: #FFFFFF; }
        """)
        _connect_signal(close_btn.clicked, self.close)

        layout.addWidget(self.sidebar_btn)
        layout.addWidget(brand)
        layout.addWidget(self.status_indicator)
        layout.addWidget(self.lang_badge)
        layout.addWidget(self.clap_badge)
        layout.addStretch()
        layout.addWidget(self.mic_status_label)
        layout.addWidget(self.cpu_label)
        layout.addWidget(self.ram_label)
        layout.addWidget(self.time_label)
        layout.addWidget(self.date_label)
        layout.addWidget(settings_btn)
        layout.addWidget(self.mini_btn)
        layout.addWidget(close_btn)

        self.main_layout.addWidget(self.status_bar)

        self.time_timer = QTimer(self)
        self.time_timer.timeout.connect(self.update_time)
        self.time_timer.start(1000)
        self.update_time()

    def create_main_content(self):
        content = QWidget()
        layout = QHBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        # 1. Left Dynamic Conversation Sidebar
        self.sidebar_frame = QFrame()
        self.sidebar_frame.setMinimumWidth(260)
        self.sidebar_frame.setMaximumWidth(285)
        self.sidebar_frame.setStyleSheet("""
            QFrame {
                background: rgba(13, 20, 36, 185);
                border: 1px solid rgba(148, 163, 184, 28);
                border-radius: 18px;
            }
        """)
        sb_layout = QVBoxLayout(self.sidebar_frame)
        sb_layout.setContentsMargins(12, 14, 12, 12)
        sb_layout.setSpacing(10)

        sb_header = QHBoxLayout()
        sb_title = QLabel("CONVERSATIONS")
        sb_title.setStyleSheet("color: #94A3B8; font-size: 11px; font-weight: 700; letter-spacing: 1.5px; background: transparent; border: none;")
        new_btn = QPushButton("+ New")
        new_btn.setFixedHeight(26)
        new_btn.setStyleSheet("""
            QPushButton {
                background: rgba(56, 189, 248, 35);
                color: #7DD3FC;
                border: 1px solid rgba(56, 189, 248, 90);
                border-radius: 7px;
                font-size: 11px;
                font-weight: 600;
                padding: 2px 10px;
            }
            QPushButton:hover { background: rgba(56, 189, 248, 90); color: #FFFFFF; }
        """)
        _connect_signal(new_btn.clicked, self.create_new_conversation)
        sb_header.addWidget(sb_title)
        sb_header.addStretch()
        sb_header.addWidget(new_btn)
        sb_layout.addLayout(sb_header)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search history...")
        self.search_input.setStyleSheet("""
            QLineEdit {
                background: rgba(7, 11, 21, 180);
                border: 1px solid rgba(148, 163, 184, 35);
                border-radius: 8px;
                padding: 6px 10px;
                color: #E2E8F0;
                font-size: 11px;
            }
        """)
        _connect_signal(self.search_input.textChanged, self.refresh_conversation_sidebar)
        sb_layout.addWidget(self.search_input)

        self.conv_scroll = QScrollArea()
        self.conv_scroll.setWidgetResizable(True)
        self.conv_scroll.setStyleSheet("QScrollArea { background: transparent; border: none; }")
        self.conv_list_container = QWidget()
        self.conv_list_container.setStyleSheet("background: transparent;")
        self.conv_list_layout = QVBoxLayout(self.conv_list_container)
        self.conv_list_layout.setContentsMargins(0, 0, 2, 0)
        self.conv_list_layout.setSpacing(8)
        self.conv_list_layout.addStretch()
        self.conv_scroll.setWidget(self.conv_list_container)
        sb_layout.addWidget(self.conv_scroll, 1)

        # 2. Center Stage: Dynamic ARC Reactor
        core_card = QFrame()
        core_card.setMinimumWidth(300)
        core_card.setMaximumWidth(370)
        core_card.setStyleSheet("""
            QFrame {
                background: rgba(13, 20, 36, 175);
                border: 1px solid rgba(56, 189, 248, 40);
                border-radius: 18px;
            }
        """)
        core_layout = QVBoxLayout(core_card)
        core_layout.setContentsMargins(16, 20, 16, 20)
        core_layout.setSpacing(8)

        core_layout.addStretch(1)
        self.arc_reactor = AICoreWidget()
        self.arc_reactor.clicked.connect(self.on_core_clicked)
        core_layout.addWidget(self.arc_reactor, 0, Qt.AlignmentFlag.AlignCenter)

        self.core_state_title = QLabel("ONLINE")
        self.core_state_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.core_state_title.setStyleSheet(
            "color: #F8FAFC; font-size: 16px; font-weight: 600; letter-spacing: 2px; background: transparent; border: none;"
        )
        core_layout.addWidget(self.core_state_title)

        self.core_subtitle = QLabel("Double-clap or speak naturally")
        self.core_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.core_subtitle.setStyleSheet("color: #64748B; font-size: 11px; background: transparent; border: none;")
        core_layout.addWidget(self.core_subtitle)
        core_layout.addStretch(1)

        self.connection_label = QLabel("AI: Connected • Audio: Ready")
        self.connection_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.connection_label.setStyleSheet("color: #94A3B8; font-size: 11px; background: transparent; border: none;")
        core_layout.addWidget(self.connection_label)

        # 3. Right Stage: Synchronized Text + Audio Transcript
        chat_card = QFrame()
        chat_card.setStyleSheet("""
            QFrame {
                background: rgba(13, 20, 36, 175);
                border: 1px solid rgba(148, 163, 184, 28);
                border-radius: 18px;
            }
        """)
        chat_layout = QVBoxLayout(chat_card)
        chat_layout.setContentsMargins(16, 14, 16, 14)
        chat_layout.setSpacing(8)

        self.chat_header_label = QLabel("LIVE CONVERSATION")
        self.chat_header_label.setStyleSheet("color: #94A3B8; font-size: 11px; font-weight: 700; letter-spacing: 1.5px; background: transparent; border: none;")
        chat_layout.addWidget(self.chat_header_label)

        self.chat_display = QTextBrowser()
        self.chat_display.setOpenLinks(False)
        _connect_signal(self.chat_display.anchorClicked, self._on_transcript_link_clicked)
        self.chat_display.setStyleSheet("""
            QTextBrowser {
                background: transparent;
                border: none;
                color: #F1F5F9;
                font-family: 'Helvetica Neue', 'Arial';
                font-size: 13px;
                padding: 4px;
            }
        """)
        chat_layout.addWidget(self.chat_display, 1)

        layout.addWidget(self.sidebar_frame, 2)
        layout.addWidget(core_card, 2)
        layout.addWidget(chat_card, 3)
        self.main_layout.addWidget(content, 1)

    def create_control_panel(self):
        dock = QFrame()
        dock.setFixedHeight(60)
        dock.setStyleSheet("""
            QFrame {
                background: rgba(15, 23, 42, 200);
                border: 1px solid rgba(56, 189, 248, 45);
                border-radius: 16px;
            }
        """)
        layout = QHBoxLayout(dock)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(10)

        self.voice_btn = QPushButton("Mic On")
        self.voice_btn.setFixedSize(82, 42)
        self.voice_btn.setCheckable(True)
        self.voice_btn.setChecked(True)
        self._style_voice_btn(True)
        _connect_signal(self.voice_btn.clicked, self.toggle_voice)
        layout.addWidget(self.voice_btn)

        self.command_input = QLineEdit()
        self.command_input.setPlaceholderText("Talk naturally in English, Hindi, or Hinglish — or type here...")
        self.command_input.setStyleSheet("""
            QLineEdit {
                background: rgba(7, 11, 21, 180);
                border: 1px solid rgba(148, 163, 184, 40);
                border-radius: 12px;
                padding: 10px 14px;
                color: #F8FAFC;
                font-size: 13px;
            }
            QLineEdit:focus { border: 1px solid rgba(56, 189, 248, 150); }
        """)
        _connect_signal(self.command_input.returnPressed, self.send_command)
        layout.addWidget(self.command_input, 1)

        self.interrupt_btn = QPushButton("Stop")
        self.interrupt_btn.setToolTip("Interrupt JARVIS speech")
        self.interrupt_btn.setFixedSize(68, 42)
        self.interrupt_btn.setStyleSheet("""
            QPushButton {
                background: rgba(251, 146, 60, 28);
                border: 1px solid rgba(251, 146, 60, 90);
                border-radius: 12px;
                color: #FDBA74;
                font-size: 12px;
                font-weight: 600;
            }
            QPushButton:hover { background: rgba(251, 146, 60, 120); color: #FFFFFF; }
        """)
        _connect_signal(self.interrupt_btn.clicked, self.interrupt_jarvis)
        layout.addWidget(self.interrupt_btn)

        send_btn = QPushButton("Send")
        send_btn.setFixedSize(78, 42)
        send_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #0284C7, stop:1 #4F46E5);
                border: none;
                border-radius: 12px;
                color: #FFFFFF;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #0EA5E9, stop:1 #6366F1);
            }
        """)
        _connect_signal(send_btn.clicked, self.send_command)
        layout.addWidget(send_btn)

        self.main_layout.addWidget(dock)

    def _style_voice_btn(self, active: bool):
        if active:
            self.voice_btn.setText("Mic On")
            self.voice_btn.setStyleSheet("""
                QPushButton {
                    background: rgba(16, 185, 129, 35);
                    border: 1px solid rgba(16, 185, 129, 130);
                    border-radius: 12px;
                    color: #6EE7B7;
                    font-size: 12px;
                    font-weight: 600;
                }
                QPushButton:hover { background: rgba(16, 185, 129, 70); }
            """)
        else:
            self.voice_btn.setText("Mic Off")
            self.voice_btn.setStyleSheet("""
                QPushButton {
                    background: rgba(244, 63, 94, 30);
                    border: 1px solid rgba(244, 63, 94, 110);
                    border-radius: 12px;
                    color: #FDA4AF;
                    font-size: 12px;
                    font-weight: 600;
                }
                QPushButton:hover { background: rgba(244, 63, 94, 70); }
            """)

    def connect_signals(self):
        self.backend.state_changed.connect(self.handle_state_change)
        self.backend.command_received.connect(self.handle_voice_command)
        self.backend.response_ready.connect(self.handle_response)
        self.backend.hotword_detected.connect(self.handle_hotword)
        self.backend.double_clap_detected.connect(self.handle_double_clap)
        self.backend.error_occurred.connect(self.handle_error)
        self.backend.audio_level_changed.connect(self.handle_audio_level)
        self.backend.tts_level_changed.connect(self.handle_audio_level)
        self.backend.language_detected.connect(self.handle_language_detected)
        self.backend.conversations_updated.connect(self.refresh_conversation_sidebar)
        self.backend.mute_state_changed.connect(self.set_voice_active)

    def toggle_sidebar(self):
        self.sidebar_visible = not self.sidebar_visible
        self.sidebar_frame.setVisible(self.sidebar_visible)

    def refresh_conversation_sidebar(self):
        core = getattr(self.backend, 'jarvis_instance', None)
        cm = getattr(core, 'conversation_manager', None)
        if not cm:
            return

        while self.conv_list_layout.count() > 1:
            item = self.conv_list_layout.takeAt(0)
            if item is not None:
                widget = item.widget()
                if widget is not None:
                    widget.deleteLater()

        query = self.search_input.text() if hasattr(self, 'search_input') else ""
        convs = cm.list_conversations(query)
        active_id = cm.active_id

        for conv in convs[:40]:
            card = ConversationItemWidget(conv, is_active=(conv["id"] == active_id))
            card.open_requested.connect(self.open_conversation)
            card.rename_requested.connect(self.rename_conversation)
            card.delete_requested.connect(self.delete_conversation)
            self.conv_list_layout.insertWidget(self.conv_list_layout.count() - 1, card)

    def create_new_conversation(self):
        core = getattr(self.backend, 'jarvis_instance', None)
        cm = getattr(core, 'conversation_manager', None)
        if not cm:
            return
        conv = cm.create_conversation()
        if hasattr(core, 'ai'):
            core.ai.conversation_context.clear()
            core.ai.conversation_summary = ""
        self.chat_display.clear()
        self.chat_header_label.setText("LIVE CONVERSATION — NEW")
        self.refresh_conversation_sidebar()

    def open_conversation(self, conv_id: str):
        core = getattr(self.backend, 'jarvis_instance', None)
        if not core or not hasattr(core, 'reopen_conversation'):
            return
        conv = core.reopen_conversation(conv_id)
        if not conv:
            return
        self.chat_display.clear()
        self.chat_header_label.setText(f"CONVERSATION — {conv.get('headline', '').upper()[:28]}")
        for msg in conv.get("messages", []):
            ts = msg.get("timestamp", "")[11:16] or "--:--"
            audio_p = msg.get("audio_path") or ""
            if msg.get("role") == "user":
                self._render_bubble("You", msg.get("text", ""), "#10B981", "#6EE7B7", ts, audio_p)
            else:
                self._render_bubble("JARVIS", msg.get("text", ""), "#38BDF8", "#38BDF8", ts, audio_p)
        self.refresh_conversation_sidebar()

    def rename_conversation(self, conv_id: str):
        core = getattr(self.backend, 'jarvis_instance', None)
        cm = getattr(core, 'conversation_manager', None)
        if not cm:
            return
        conv = cm.get_conversation(conv_id)
        current = conv.get("headline", "") if conv else ""
        new_name, ok = QInputDialog.getText(self, "Rename Conversation", "Headline:", text=current)
        if ok and new_name.strip():
            cm.rename_conversation(conv_id, new_name.strip())
            self.refresh_conversation_sidebar()

    def delete_conversation(self, conv_id: str):
        core = getattr(self.backend, 'jarvis_instance', None)
        cm = getattr(core, 'conversation_manager', None)
        if not cm:
            return
        was_active = (cm.active_id == conv_id)
        cm.delete_conversation(conv_id)
        if was_active:
            self.chat_display.clear()
            cm.get_active_conversation()
        self.refresh_conversation_sidebar()

    def _on_transcript_link_clicked(self, url: QUrl):
        raw = url.toString()
        if raw.startswith("playaudio://"):
            path = raw[len("playaudio://"):]
            if path and Path(path).exists():
                def _play():
                    try:
                        if sys.platform == 'darwin':
                            subprocess.run(['afplay', path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        elif sys.platform.startswith('win'):
                            if SOUND_ENABLED:
                                pygame.mixer.music.load(path)
                                pygame.mixer.music.play()
                            elif path.lower().endswith('.wav'):
                                import winsound
                                winsound.PlaySound(path, winsound.SND_FILENAME)
                        else:
                            subprocess.run(['mpv', '--no-video', path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    except Exception as exc:
                        logger.debug(f"Transcript audio play error: {exc}")

                threading.Thread(target=_play, daemon=True).start()

    def handle_audio_level(self, level: float):
        if hasattr(self, 'arc_reactor'):
            self.arc_reactor.set_audio_level(level)
        if hasattr(self, 'mini_reactor'):
            self.mini_reactor.set_audio_level(level)

    def minimize_to_mini(self):
        """Minimize main HUD and show the Siri-style top-left floating Arc Reactor."""
        if hasattr(self, 'mini_reactor'):
            self.mini_reactor.dock_top_left()
            self.mini_reactor.show()
            self.mini_reactor.raise_()
        self.showMinimized()

    def restore_from_mini(self):
        """Hide top-left mini reactor and restore main HUD."""
        if hasattr(self, 'mini_reactor'):
            self.mini_reactor.hide()
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def changeEvent(self, a0):
        if a0 is not None and a0.type() == QEvent.Type.WindowStateChange and hasattr(self, 'mini_reactor'):
            if self.isMinimized():
                self.mini_reactor.dock_top_left()
                self.mini_reactor.show()
                self.mini_reactor.raise_()
            else:
                self.mini_reactor.hide()
        super().changeEvent(a0)

    def handle_language_detected(self, lang: str):
        label_map = {"en": "ENGLISH", "hi": "HINDI", "hinglish": "HINGLISH", "pa": "PUNJABI", "auto": "AUTO"}
        self.lang_badge.setText(label_map.get(lang.lower(), lang.upper()))

    def on_core_clicked(self):
        if getattr(self.backend, 'current_state', '') == "SPEAKING":
            self.interrupt_jarvis()
        else:
            self.toggle_voice()

    def interrupt_jarvis(self):
        if hasattr(self.backend, 'interrupt'):
            self.backend.interrupt()

    def _refresh_connection_label(self):
        if not hasattr(self, 'connection_label'):
            return
        jarvis_core = getattr(self.backend, 'jarvis_instance', None)
        ai_iface = getattr(jarvis_core, 'ai', None) if jarvis_core else None
        has_key = bool((getattr(ai_iface, 'api_key', '') or '').strip())
        mic_ok = bool(jarvis_core and getattr(jarvis_core, 'recognizer', None) is not None)
        ai_txt = "AI: OpenRouter Ready" if has_key else "AI: Offline/Wiki (Set Key in ⚙)"
        aud_txt = "Audio: Ready" if mic_ok else "Audio: Text Mode"
        self.connection_label.setText(f"{ai_txt} • {aud_txt}")

    def open_settings(self):
        jarvis_core = getattr(self.backend, 'jarvis_instance', None)
        dlg = SettingsDialog(jarvis_core, self)
        if dlg.exec_() == QDialog.Accepted:
            dlg.apply()
            clap_on = jarvis_core.config.get("double_clap_enabled", True) if jarvis_core else True
            self.clap_badge.setText("CLAP: ON" if clap_on else "CLAP: OFF")
            self._refresh_connection_label()
            self.add_chat_message("SYSTEM", "Preferences & OpenRouter settings updated.", "#38BDF8")

    def handle_state_change(self, state):
        self.last_state_change_time = time.time()

        palette = {
            "INITIALIZING": ("#38BDF8", "INITIALIZING", "Igniting ARC Reactor & audio systems..."),
            "ONLINE":       ("#38BDF8", "ONLINE",       "Ready — double-clap, speak, or type below"),
            "IDLE":         ("#38BDF8", "ONLINE",       "Ready — double-clap, speak, or type below"),
            "LISTENING":    ("#10B981", "LISTENING",    "Listening for your voice..."),
            "USER_SPEAKING":("#34D399", "HEARING YOU",  "Go ahead, I'm listening..."),
            "PROCESSING":   ("#F59E0B", "PROCESSING",   "Understanding your request..."),
            "UNDERSTANDING":("#F59E0B", "UNDERSTANDING","Analyzing intent & context..."),
            "THINKING":     ("#A855F7", "THINKING",     "Formulating response..."),
            "EXECUTING":    ("#0EA5E9", "EXECUTING",    "Running tasks & verifying output..."),
            "SPEAKING":     ("#22D3EE", "SPEAKING",     "Speaking — talk anytime to interrupt"),
            "INTERRUPTED":  ("#FB923C", "INTERRUPTED",  "Switching back to you..."),
            "ERROR":        ("#F43F5E", "ERROR",        "Audio/service warning — check mic or network"),
        }

        color, title, subtitle = palette.get(state, ("#38BDF8", state, ""))
        self.status_indicator.setText(title)
        self.status_indicator.setStyleSheet(f"""
            QLabel {{
                color: {color};
                font-size: 11px;
                font-weight: 600;
                background: rgba(15, 23, 42, 200);
                padding: 4px 12px;
                border-radius: 10px;
                border: 1px solid {color};
            }}
        """)
        self.core_state_title.setText(title)
        self.core_subtitle.setText(subtitle)

        if hasattr(self, 'arc_reactor'):
            self.arc_reactor.set_state(state)
        if hasattr(self, 'mini_reactor'):
            self.mini_reactor.set_state(state)

    def _format_chat_text(self, text):
        return html.escape(str(text)).replace('\n', '<br>')

    def _append_html_to_chat(self, markup):
        cursor = self.chat_display.textCursor()
        cursor.movePosition(cursor.End)
        self.chat_display.setTextCursor(cursor)
        self.chat_display.insertHtml(markup)
        cursor = self.chat_display.textCursor()
        cursor.movePosition(cursor.End)
        cursor.insertText("\n")
        self.scroll_chat()

    def _render_bubble(self, sender: str, text: str, border_col: str, name_col: str, timestamp: str, audio_path: str = ""):
        safe_txt = self._format_chat_text(text)
        audio_link = ""
        if audio_path and Path(audio_path).exists():
            safe_url = html.escape(f"playaudio://{audio_path}")
            audio_link = f"&nbsp;&nbsp;<a href='{safe_url}' style='color:#38BDF8; text-decoration:none; font-size:10px;'>[▶ Play Audio]</a>"

        bg_rgba = "rgba(16, 185, 129, 0.12)" if sender == "You" else "rgba(56, 189, 248, 0.10)"
        markup = f"""
        <div style='margin: 6px 0; padding: 10px 14px; background: {bg_rgba};
                    border-left: 3px solid {border_col}; border-radius: 10px;'>
            <span style='color: {name_col}; font-weight: 600;'>{sender}</span>
            <span style='color: #64748B; font-size: 10px;'> • {timestamp}</span>{audio_link}<br>
            <span style='color: #F8FAFC;'>{safe_txt}</span>
        </div>
        """
        self._append_html_to_chat(markup)

    def handle_hotword(self):
        if SOUND_ENABLED:
            self.sound.play_sound("hud_activate", volume=0.4)

    def handle_double_clap(self):
        if SOUND_ENABLED:
            self.sound.play_sound("hud_activate", volume=0.55)
        self.add_chat_message("SYSTEM", "Double-clap detected — ARC Reactor activated!", "#38BDF8")

    def handle_voice_command(self, command, audio_path: str = ""):
        timestamp = datetime.now().strftime("%H:%M")
        self._render_bubble("You", command, "#10B981", "#6EE7B7", timestamp, audio_path)

    def handle_response(self, response, audio_path: str = ""):
        if not response:
            return
        timestamp = datetime.now().strftime("%H:%M")
        self._render_bubble("JARVIS", response, "#38BDF8", "#38BDF8", timestamp, audio_path)

    def handle_error(self, error):
        self.add_chat_message("SYSTEM", error, "#F43F5E")

    def send_command(self):
        command = self.command_input.text().strip()
        if not command:
            return
        self.command_input.clear()
        self.handle_voice_command(command, "")
        self.backend.send_command(command)

    def set_voice_active(self, active: bool):
        self.voice_active = bool(active)
        if hasattr(self.backend, 'voice_active'):
            self.backend.voice_active = self.voice_active
        core = getattr(self.backend, 'jarvis_instance', None)
        if core is not None:
            core.voice_muted = not self.voice_active
        if hasattr(self, 'voice_btn'):
            self.voice_btn.setChecked(self.voice_active)
            self._style_voice_btn(self.voice_active)

        if self.voice_active:
            self.mic_status_label.setText("MIC: READY")
            self.mic_status_label.setStyleSheet("color: #34D399; font-size: 11px; background: transparent; border: none;")
        else:
            self.mic_status_label.setText("MIC: MUTED")
            self.mic_status_label.setStyleSheet("color: #FDA4AF; font-size: 11px; background: transparent; border: none;")

    def toggle_voice(self):
        self.set_voice_active(not self.voice_active)

    def update_time(self):
        now = datetime.now()
        self.time_label.setText(now.strftime("%I:%M %p"))
        self.date_label.setText(now.strftime("%a, %b %d"))

    def start_monitoring(self):
        self.monitor_timer = QTimer(self)
        self.monitor_timer.timeout.connect(self.update_system_info)
        self.monitor_timer.start(2500)
        self.update_system_info()

    def update_system_info(self):
        try:
            cpu = psutil.cpu_percent(interval=None)
            ram = psutil.virtual_memory().percent
            self.cpu_label.setText(f"CPU {cpu:.0f}%")
            self.ram_label.setText(f"RAM {ram:.0f}%")

            core = getattr(self.backend, 'jarvis_instance', None)
            if core:
                mic_ok = (getattr(core, 'mic', None) is not None) or bool(
                    getattr(getattr(core, 'audio_engine', None), 'available', False)
                )
                ai_iface = getattr(core, 'ai', None)
                ai_ok = bool(core.config.get('api_key')) if hasattr(core, 'config') else False
                if not ai_ok and ai_iface and hasattr(ai_iface, 'is_ollama_available'):
                    ai_ok = ai_iface.is_ollama_available()
                self.connection_label.setText(
                    f"AI: {'Connected' if ai_ok else 'Offline'} • Mic: {'Active' if mic_ok else 'Text Mode'}"
                )
                if not mic_ok:
                    self.mic_status_label.setText("MIC: TEXT MODE")
                    self.mic_status_label.setStyleSheet("color: #FBBF24; font-size: 11px; background: transparent; border: none;")
        except Exception as e:
            logger.debug(f"System monitor error: {e}")

    def scroll_chat(self):
        sb = self.chat_display.verticalScrollBar()
        if sb is not None:
            sb.setValue(sb.maximum())

    def add_chat_message(self, sender, message, color):
        timestamp = datetime.now().strftime("%H:%M")
        safe_sender = self._format_chat_text(sender)
        safe_message = self._format_chat_text(message)
        markup = f"""
        <div style='margin: 4px 0; padding: 6px 12px; background: rgba(30, 41, 59, 0.35); border-radius: 8px;'>
            <span style='color: {color}; font-size: 11px; font-weight: 600;'>{safe_sender}</span>
            <span style='color: #64748B; font-size: 10px;'> • {timestamp}</span>
            <span style='color: #CBD5E1; font-size: 12px;'> {safe_message}</span>
        </div>
        """
        self._append_html_to_chat(markup)

    def mousePressEvent(self, a0):
        if a0 is not None and a0.button() == Qt.MouseButton.LeftButton and a0.pos().y() < 60:
            self._drag_pos = a0.globalPos() - self.frameGeometry().topLeft()
            a0.accept()

    def mouseMoveEvent(self, a0):
        if a0 is not None and a0.buttons() == Qt.MouseButton.LeftButton and hasattr(self, '_drag_pos'):
            self.move(a0.globalPos() - self._drag_pos)
            a0.accept()

    def closeEvent(self, a0):
        if getattr(self, '_hud_closed', False):
            if a0 is not None:
                a0.accept()
            return
        self._hud_closed = True
        logger.info("Shutting down JARVIS HUD")
        if hasattr(self, 'mini_reactor'):
            self.mini_reactor.close()
        for timer_attr in ('time_timer', 'monitor_timer'):
            timer = getattr(self, timer_attr, None)
            if timer:
                timer.stop()
        self.backend.stop()
        if a0 is not None:
            a0.accept()


# ============================================================================
# MAIN APPLICATION
# ============================================================================
class JarvisUltimateApp:
    """Main JARVIS Application orchestrating splash, backend core, and dynamic HUD."""

    def __init__(self):
        self.app = QApplication(sys.argv)
        self.sound_system = IronManSoundSystem()

        logger.info("Initializing JARVIS MARK I ENHANCED core...")
        self.jarvis_core = JarvisMarkIEnhanced()
        logger.info("✅ JARVIS core initialized")

        self.backend_integrator = JarvisBackendIntegrator()
        self.backend_integrator.connect_to_jarvis(self.jarvis_core)

        services = getattr(self.jarvis_core, 'services_ready', {})
        cfg = getattr(self.jarvis_core, 'config', None)
        if cfg and cfg.get('standby_on_launch', False) and cfg.get('double_clap_enabled', True) and services.get('mic', False):
            self.backend_integrator.standby_mode = True
        self.backend_integrator.shutdown_requested.connect(self.app.quit)
        self.splash_screen = StarkSplashScreen(self.sound_system, service_status=services)
        self.splash_screen.finished.connect(self._after_splash)
        self.backend_integrator.start()

    def _after_splash(self):
        cfg = getattr(self.jarvis_core, 'config', None)
        mic_ready = getattr(self.jarvis_core, 'services_ready', {}).get('mic', False)
        first_run = bool(cfg and not cfg.get('permissions_checked', False))
        if cfg and first_run:
            cfg.set('permissions_checked', True)

        clap_enabled = bool(cfg.get('double_clap_enabled', True)) if cfg else True
        standby_on_launch = bool(cfg.get('standby_on_launch', False)) if cfg else False
        if standby_on_launch and clap_enabled and mic_ready:
            self.backend_integrator.standby_mode = True
            self.standby_screen = StandbyScreen(self.sound_system)
            self.backend_integrator.double_clap_detected.connect(
                lambda: self.standby_screen.trigger_activate("clap") if hasattr(self, 'standby_screen') and self.standby_screen.isVisible() else None
            )
            self.backend_integrator.hotword_detected.connect(
                lambda: self.standby_screen.trigger_activate("hotword") if hasattr(self, 'standby_screen') and self.standby_screen.isVisible() else None
            )
            self.standby_screen.activated.connect(self._activate_from_standby)
            self.standby_screen.show()
            self.standby_screen.raise_()
            self.standby_screen.activateWindow()
        else:
            self.start_hud()
            if first_run and hasattr(self, 'hud') and self.hud is not None:
                mic_msg = "Microphone ready (voice + double-clap armed)." if mic_ready else "Microphone unavailable — text mode active."
                self.hud.add_chat_message("SYSTEM", f"Permissions initialized: {mic_msg} Desktop automation active.", "#38BDF8")

    def _activate_from_standby(self, source: str):
        self.backend_integrator.standby_mode = False
        self.start_hud()

    def start_hud(self):
        if hasattr(self, 'hud') and self.hud is not None:
            return
        self.hud = IronManHUD(self.backend_integrator, self.sound_system)
        self.hud.show()
        self.hud.raise_()
        self.hud.activateWindow()

        if SOUND_ENABLED:
            self.sound_system.play_sound("hud_activate", volume=0.45)

        QTimer.singleShot(40, self.backend_integrator.emit_startup_greeting)

    def run(self):
        self.splash_screen.show()
        return self.app.exec_()

    def shutdown(self):
        logger.info("Shutting down JARVIS Ultimate")
        if hasattr(self, 'hud'):
            self.hud.close()
        if hasattr(self, 'splash_screen'):
            self.splash_screen.close()
        self.backend_integrator.stop()
        if hasattr(self.jarvis_core, 'shutdown'):
            self.jarvis_core.shutdown()
        if SOUND_ENABLED:
            pygame.mixer.quit()


# ============================================================================
# ENTRY POINT
# ============================================================================
def main() -> int:
    """Launch JARVIS Ultimate GUI application."""
    if (
        sys.platform.startswith("win")
        and os.environ.get("QT_QPA_PLATFORM", "").strip().lower() == "offscreen"
        and "unittest" not in sys.modules
        and "pytest" not in sys.modules
    ):
        os.environ["QT_QPA_PLATFORM"] = "windows"
        try:
            import ctypes
            ctypes.windll.kernel32.SetEnvironmentVariableW("QT_QPA_PLATFORM", "windows")
        except Exception:
            pass
    print(f"\n⚡ J.A.R.V.I.S AI OS — Singh Industries ({datetime.now().year})\n")
    try:
        jarvis_app = JarvisUltimateApp()
        exit_code = jarvis_app.run()
        jarvis_app.shutdown()
        return exit_code
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        print(f"\n❌ Error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
