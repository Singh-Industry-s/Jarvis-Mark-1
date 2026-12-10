"""
JARVIS MARK I - ULTIMATE EDITION WITH MUSIC & ENHANCED VOICE
Created by Singh Industries - Engineered by Mr. Prabhnoor Singh
✅ YouTube Music Player | ✅ Human-Like Voice | ✅ Multi-Language TTS
✅ All Original Features Preserved | ✅ Speech/TTS System Fixed
"""

from concurrent.futures import ThreadPoolExecutor
import ast
import os
import sys
import socket
import time

# Ensure UTF-8 console output on Windows so multilingual text/emojis never raise UnicodeEncodeError
for _stream_name in ("stdout", "stderr"):
    _stream = getattr(sys, _stream_name, None)
    if _stream is not None and hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
import threading
import requests
import urllib3.util.connection as _urllib3_cn

# Force IPv4 for requests/urllib3 and socket.getaddrinfo so dual-stack IPv6 blackholes don't stall STT/API calls for 30-50s
_urllib3_cn.allowed_gai_family = lambda: socket.AF_INET
_ORIG_GETADDRINFO = socket.getaddrinfo


def _ipv4_preferred_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    if family in (0, socket.AF_UNSPEC):
        try:
            res = _ORIG_GETADDRINFO(host, port, socket.AF_INET, type, proto, flags)
            if res:
                return res
        except socket.gaierror:
            pass
    return _ORIG_GETADDRINFO(host, port, family, type, proto, flags)


socket.getaddrinfo = _ipv4_preferred_getaddrinfo
import platform
import subprocess
import webbrowser
import re
import json
import math
import logging
import random
import shutil
import psutil
try:
    import pyautogui
except Exception:
    pyautogui = None
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, List, Any, Tuple
from dataclasses import dataclass, asdict, field
from enum import Enum
from functools import lru_cache, wraps
from collections import deque
import queue
import tempfile

# Load environment variables from .env file (works regardless of current working directory)
_ENV_CANDIDATES = (
    Path(__file__).resolve().parent / '.env',
    Path(__file__).resolve().parent.parent / '.env',
    Path(__file__).resolve().parents[2] / '.env',
)
try:
    from dotenv import load_dotenv
    for _env_path in _ENV_CANDIDATES:
        if _env_path.exists():
            load_dotenv(dotenv_path=_env_path, override=False)
    load_dotenv()
except ImportError:
    # Fallback: manually parse .env from module dir or parent root if python-dotenv not installed
    for _env_path in _ENV_CANDIDATES:
        if _env_path.exists():
            with open(_env_path, encoding='utf-8') as _env_f:
                for _line in _env_f:
                    _line = _line.strip()
                    if _line and not _line.startswith('#') and '=' in _line:
                        _key, _val = _line.split('=', 1)
                        os.environ.setdefault(_key.strip(), _val.strip().strip('"').strip("'"))


def save_env_var(key: str, value: str) -> Path:
    """Persist an environment variable cleanly into the project .env file."""
    project_root = Path(__file__).resolve().parent.parent
    env_path = project_root / ".env"
    example_path = project_root / ".env.example"
    if not env_path.exists() and example_path.exists():
        env_path.write_text(example_path.read_text(encoding="utf-8"), encoding="utf-8")

    lines = env_path.read_text(encoding="utf-8").splitlines() if env_path.exists() else []
    clean_val = (value or "").strip()
    updated = False
    new_lines: List[str] = []
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith("#") and "=" in line:
            existing_key = line.split("=", 1)[0].strip()
            if existing_key == key:
                new_lines.append(f"{key}={clean_val}")
                updated = True
                continue
        new_lines.append(line)
    if not updated:
        new_lines.append(f"{key}={clean_val}")
    env_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    if clean_val:
        os.environ[key] = clean_val
    else:
        os.environ.pop(key, None)
    return env_path

# ============================================================================
# OPTIONAL IMPORTS WITH FALLBACKS
# ============================================================================
try:
    import yt_dlp as youtube_dl
    YOUTUBE_DL_AVAILABLE = True
except ImportError:
    YOUTUBE_DL_AVAILABLE = False
    print("⚠️ yt-dlp not installed. YouTube features limited.")

try:
    import vlc # type: ignore
    VLC_AVAILABLE = True
except Exception:
    VLC_AVAILABLE = False
    print("⚠️ python-vlc/libvlc not available. Local playback will use built-in/browser fallback.")

try:
    from pytube import YouTube # type: ignore
    PYTUBE_AVAILABLE = True
except ImportError:
    PYTUBE_AVAILABLE = False
    print("⚠️ pytube not installed. Some YouTube features limited.")

try:
    import speech_recognition as sr
    SPEECH_AVAILABLE = True
except ImportError:
    SPEECH_AVAILABLE = False
    print("⚠️ speech_recognition not installed. Voice features disabled.")

PYTTSX3_AVAILABLE = False
WIN32_AVAILABLE = False

if platform.system().lower() == "windows":
    try:
        import pyttsx3
        PYTTSX3_AVAILABLE = True
    except ImportError:
        print("⚠️ pyttsx3 not installed. TTS may be limited.")
    
    try:
        import win32gui # type: ignore
        import win32con # type: ignore
        import win32process # type: ignore
        WIN32_AVAILABLE = True
    except ImportError:
        print("⚠️ pywin32 not installed. Some Windows features limited.")

try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False
    print("⚠️ gTTS not installed. Enhanced TTS features limited.")

try:
    import importlib as _importlib
    sa = _importlib.import_module("simpleaudio")
    PLAYSOUND_AVAILABLE = True
except ImportError:
    try:
        import pygame # type: ignore
        PLAYSOUND_AVAILABLE = True
    except ImportError:
        PLAYSOUND_AVAILABLE = platform.system().lower() == "windows"
        if not PLAYSOUND_AVAILABLE:
            print("⚠️ simpleaudio not installed. Audio playback limited.")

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
logger = logging.getLogger(__name__)

# ============================================================================
# DECORATORS
# ============================================================================
def timed(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start
        logger.debug(f"{func.__name__} took {elapsed:.3f}s")
        return result
    return wrapper

def safe_execution(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except PermissionError:
            logger.error(f"Permission denied for {func.__name__}")
            return "Permission denied. This operation requires elevated privileges."
        except FileNotFoundError:
            logger.error(f"File/Resource not found in {func.__name__}")
            return "Resource not found on this system."
        except Exception as e:
            logger.error(f"Error in {func.__name__}: {e}")
            return f"Operation failed: {str(e)}"
    return wrapper

# ============================================================================
# ENUMS
# ============================================================================
class OSType(Enum):
    WINDOWS = "windows"
    DARWIN = "darwin"
    LINUX = "linux"

class SystemState(Enum):
    IDLE = "idle"
    INITIALIZING = "initializing"
    LISTENING = "listening"
    USER_SPEAKING = "user_speaking"
    PROCESSING = "processing"
    UNDERSTANDING = "understanding"
    THINKING = "thinking"
    EXECUTING = "executing"
    SPEAKING = "speaking"
    INTERRUPTED = "interrupted"
    ERROR = "error"
    ALERT = "alert"
    PLAYING_MUSIC = "playing_music"

class OperationMode(Enum):
    NORMAL = "normal"
    SILENT = "silent"
    DEVELOPER = "developer"
    PRESENTATION = "presentation"
    SAFE = "safe"
    NIGHT = "night"
    IDLE = "idle"
    ACTIVE = "active"
    ALERT = "alert"
    ENTERTAINMENT = "entertainment"

class CommandRiskLevel(Enum):
    SAFE = "safe"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class MediaType(Enum):
    MUSIC = "music"
    VIDEO = "video"
    PODCAST = "podcast"
    AUDIOBOOK = "audiobook"

# ============================================================================
# DATACLASSES
# ============================================================================
@dataclass
class OSInfo:
    system: str
    version: str
    release: str
    architecture: str
    machine: str
    processor: str
    python_version: str
    supported_features: List[str] = field(default_factory=list)

@dataclass
class Reminder:
    text: str
    time: str
    created: str
    id: str = field(default_factory=lambda: f"rem_{int(time.time() * 1000000)}")
    priority: str = "normal"
    recurring: bool = False

@dataclass
class Note:
    text: str
    timestamp: str
    id: str = field(default_factory=lambda: f"note_{int(time.time() * 1000000)}")
    tags: List[str] = field(default_factory=list)

@dataclass
class MediaItem:
    title: str
    url: str
    media_type: MediaType
    duration: Optional[int] = None
    artist: Optional[str] = None
    album: Optional[str] = None
    thumbnail: Optional[str] = None
    id: str = field(default_factory=lambda: f"media_{int(time.time() * 1000000)}")

# ============================================================================
# CONFIGURATION MANAGER
# ============================================================================
class ConfigManager:
    def __init__(self, config_file: str = "jarvis_config.json"):
        self.config_file = Path(config_file)
        self._cache = {}
        self._lock = threading.RLock()
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        default_config = {
            "api_key": os.environ.get("OPENROUTER_API_KEY", ""),
            "api_url": "https://openrouter.ai/api/v1/chat/completions",
            "model": "openai/gpt-4o-mini",
            "llm_mode": os.environ.get("JARVIS_LLM_MODE", "auto"),
            "ollama_url": os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434"),
            "ollama_model": os.environ.get("OLLAMA_MODEL", "jarvis-mark1"),
            "ollama_auto_start": True,
            "ollama_timeout": 90,
            "weather_api_key": os.environ.get("WEATHER_API_KEY", ""),
            "weather_api_host": "weatherapi-com.p.rapidapi.com",
            "elevenlabs_api_key": os.environ.get("ELEVENLABS_API_KEY", ""),
            "elevenlabs_voice_id": os.environ.get("ELEVENLABS_VOICE_ID", "pNInz6obpgDQGcFmaJgB"),
            "openai_api_key": os.environ.get("OPENAI_API_KEY", ""),
            "stt_engine": "auto",
            "twilio_account_sid": os.environ.get("TWILIO_ACCOUNT_SID", ""),
            "twilio_auth_token": os.environ.get("TWILIO_AUTH_TOKEN", ""),
            "twilio_from_number": os.environ.get("TWILIO_FROM_NUMBER", ""),
            "language": "en",
            "language_mode": "auto",
            "auto_detect_language": True,
            "hotword": "jarvis",
            "user_name": "sir",
            "wake_word_enabled": True,
            "double_clap_enabled": True,
            "clap_sensitivity": 1.0,
            "push_to_talk": False,
            "continuous_listening": True,
            "interrupt_enabled": True,
            "barge_in_threshold": 2.4,
            "vad_silence_duration": 0.9,
            "max_tokens": 700,
            "temperature": 0.75,
            "tts_rate": 195,
            "tts_voice": "Daniel",
            "listen_timeout": 5,
            "phrase_time_limit": 15,
            "energy_threshold": 300,
            "dynamic_energy": True,
            "ambient_noise_duration": 0.8,
            "ai_timeout": 12,
            "parallel_processing": True,
            "require_confirmation": True,
            "safe_mode": False,
            "cache_responses": True,
            "max_context_length": 12,
            "context_memory_size": 16,
            "system_monitoring": True,
            "cpu_warning_threshold": 85,
            "battery_warning_threshold": 20,
            "disk_warning_threshold": 90,
            "memory_warning_threshold": 90,
            "default_mode": "normal",
            "silent_mode_volume": 0.3,
            "presentation_mode_volume": 0.5,
            "developer_mode_enabled": False,
            "default_code_language": "python",
            "vscode_path": "",
            "code_output_directory": "jarvis_projects",
            "whatsapp_enabled": True,
            "whatsapp_safety_delay": 1.5,
            "whatsapp_desktop_app": True,
            "log_level": "INFO",
            "keep_logs_days": 7,
            "session_memory": True,
            "gui_enabled": False,
            "gui_port": 5000,
            "music_volume": 70,
            "human_like_voice": True,
            "music_cache_dir": str(Path.home() / ".jarvis_music_cache"),
            # Voice Intelligence & noise filtering (Advanced Upgrade)
            "clap_shutdown_enabled": True,
            "min_stt_confidence": 0.45,
            "zcr_min": 0.012,
            "zcr_max": 0.45,
            "snr_noise_threshold_db": 6.5,
            "barge_in_enabled": False,
        }
        
        _secret_keys = {"api_key", "weather_api_key", "elevenlabs_api_key", "openai_api_key", "twilio_account_sid", "twilio_auth_token"}
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    file_config = json.load(f)
                    for key, value in file_config.items():
                        if key not in _secret_keys:
                            if key == "model" and value in ("google/gemini-2.5-flash", "google/gemini-2.0-flash-exp:free"):
                                value = "openai/gpt-4o-mini"
                            default_config[key] = value
            except Exception as e:
                logger.error(f"Error loading config: {e}")
        
        return default_config
    
    @lru_cache(maxsize=128)
    def get(self, key: str, default: Any = None) -> Any:
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any):
        with self._lock:
            self.config[key] = value
            self.get.cache_clear()
            self._save_config()
    
    def _save_config(self):
        _secret_keys = {"api_key", "weather_api_key", "elevenlabs_api_key", "openai_api_key", "twilio_account_sid", "twilio_auth_token"}
        save_config = {k: v for k, v in self.config.items() 
                      if k not in _secret_keys}
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(save_config, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving config: {e}")

# ============================================================================
# LANGUAGE DETECTOR
# ============================================================================
class LanguageDetector:
    """Detect language from text and provide language codes"""
    
    def __init__(self):
        self.language_codes = {
            'english': 'en', 'hindi': 'hi', 'punjabi': 'pa', 'spanish': 'es',
            'french': 'fr', 'german': 'de', 'italian': 'it', 'portuguese': 'pt',
            'russian': 'ru', 'japanese': 'ja', 'korean': 'ko', 'chinese': 'zh-CN',
            'arabic': 'ar', 'urdu': 'ur', 'bengali': 'bn', 'tamil': 'ta',
            'telugu': 'te', 'marathi': 'mr', 'gujarati': 'gu', 'kannada': 'kn',
            'malayalam': 'ml', 'thai': 'th', 'vietnamese': 'vi', 'indonesian': 'id',
            'dutch': 'nl', 'polish': 'pl', 'turkish': 'tr', 'ukrainian': 'uk',
            'swedish': 'sv', 'danish': 'da', 'norwegian': 'no', 'finnish': 'fi'
        }
        
        self.patterns = {
            'hi': r'[\u0900-\u097F]',
            'pa': r'[\u0A00-\u0A7F]',
            'ar': r'[\u0600-\u06FF]',
            'zh-CN': r'[\u4E00-\u9FFF]',
            'ja': r'[\u3040-\u309F\u30A0-\u30FF]',
            'ko': r'[\uAC00-\uD7AF]',
            'ru': r'[\u0400-\u04FF]',
            'th': r'[\u0E00-\u0E7F]',
        }
    
    def detect_language(self, text: str) -> str:
        for lang_code, pattern in self.patterns.items():
            if re.search(pattern, text):
                return lang_code
        return 'en'
    
    def get_language_code(self, language_name: str) -> str:
        return self.language_codes.get(language_name.lower(), 'en')
    
    def get_all_languages(self) -> List[str]:
        return list(self.language_codes.keys())

# ============================================================================
# OS MANAGER
# ============================================================================
class OSManager:
    def __init__(self):
        self.os_info = self._detect_os()
        self.supported_features = self._check_supported_features()
        logger.info(f"OS Detected: {self.os_info.system} {self.os_info.version}")
    
    def _detect_os(self) -> OSInfo:
        return OSInfo(
            system=platform.system(),
            version=platform.version(),
            release=platform.release(),
            architecture=platform.architecture()[0],
            machine=platform.machine(),
            processor=platform.processor(),
            python_version=platform.python_version()
        )
    
    def _check_supported_features(self) -> List[str]:
        features = []
        if PYTTSX3_AVAILABLE or self.os_info.system in ["Darwin", "Linux"]:
            features.append("tts")
        if SPEECH_AVAILABLE:
            features.append("voice_recognition")
        if WIN32_AVAILABLE or self.os_info.system in ["Darwin", "Linux"]:
            features.append("window_management")
        if YOUTUBE_DL_AVAILABLE:
            features.append("youtube_music")
        if VLC_AVAILABLE:
            features.append("local_playback")
        features.extend(["system_control", "file_operations", "app_control", 
                        "web_automation", "screenshot", "whatsapp_control", "multi_language"])
        return features
    
    def get_os_type(self) -> OSType:
        system = self.os_info.system.lower()
        if system == "windows":
            return OSType.WINDOWS
        elif system == "darwin":
            return OSType.DARWIN
        else:
            return OSType.LINUX

# ============================================================================
# CONTEXT MEMORY
# ============================================================================
class ContextMemory:
    _SECRET_PATTERNS = (
        re.compile(r'(?i)(api[_-]?key|token|secret|password|passwd)\s*[:=]\s*\S+'),
        re.compile(r'\b(sk-[A-Za-z0-9_-]{12,}|AIza[0-9A-Za-z_-]{20,}|gh[pousr]_[A-Za-z0-9]{16,})\b'),
    )

    def __init__(self, max_size: int = 8):
        self.memory = deque(maxlen=max_size)
        self.references = {}
        self.frequent_commands = {}
        self.app_memory = {}
        self.active_project: Optional[str] = None
        self.recent_projects: deque = deque(maxlen=10)
        self.last_task_result: Optional[str] = None
        self.user_shortcuts: Dict[str, str] = {}
        self._lock = threading.Lock()

    @classmethod
    def _redact_secrets(cls, text: Optional[str]) -> Optional[str]:
        if not text:
            return text
        cleaned = text
        for pat in cls._SECRET_PATTERNS:
            cleaned = pat.sub("[REDACTED]", cleaned)
        return cleaned

    def set_active_project(self, project_path: str):
        with self._lock:
            self.active_project = project_path
            if project_path in self.recent_projects:
                self.recent_projects.remove(project_path)
            self.recent_projects.append(project_path)
            self.references['last_project'] = project_path

    def add_shortcut(self, phrase: str, command: str):
        with self._lock:
            self.user_shortcuts[phrase.strip().lower()] = command.strip()

    def inspect_memory(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "recent_interactions": len(self.memory),
                "active_project": self.active_project,
                "recent_projects": list(self.recent_projects),
                "frequent_apps": sorted(
                    ((k, v.get("count", 0)) for k, v in self.app_memory.items()),
                    key=lambda x: x[1],
                    reverse=True,
                )[:5],
                "last_target": self.references.get("last_target"),
                "shortcuts": dict(self.user_shortcuts),
            }

    def add_interaction(self, command: str, target: Optional[str] = None, result: Optional[str] = None):
        with self._lock:
            safe_cmd = self._redact_secrets(command) or ""
            safe_target = self._redact_secrets(target)
            safe_result = self._redact_secrets(result)
            entry = {
                'command': safe_cmd,
                'target': safe_target,
                'result': safe_result,
                'timestamp': datetime.now()
            }
            self.memory.append(entry)
            if safe_result:
                self.last_task_result = safe_result

            if safe_target:
                self.references['last_target'] = safe_target
                self.references['it'] = safe_target
                self.references['that'] = safe_target
                self.references['this'] = safe_target

            cmd_key = safe_cmd.lower()[:50]
            self.frequent_commands[cmd_key] = self.frequent_commands.get(cmd_key, 0) + 1

            if 'open' in safe_cmd.lower() and safe_target:
                self.app_memory[safe_target.lower()] = {
                    'last_opened': datetime.now(),
                    'count': self.app_memory.get(safe_target.lower(), {}).get('count', 0) + 1
                }

    def resolve_reference(self, text: str) -> Optional[str]:
        text_lower = text.lower()
        if re.search(r'\b(project|repo|folder)\b', text_lower) and self.active_project:
            return self.active_project
        if re.search(r'\b(it|that|this|them)\b', text_lower):
            return self.references.get('last_target')
        return None

    def clear(self):
        with self._lock:
            self.memory.clear()
            self.references.clear()
            self.last_task_result = None

# ============================================================================
# SYSTEM AWARENESS MONITOR
# ============================================================================
class SystemAwarenessMonitor:
    def __init__(self, config: ConfigManager):
        self.config = config
        self.alerts = []
        self.monitoring = False
        self._lock = threading.Lock()
        self._monitor_thread = None
    
    def check_system_health(self) -> List[Dict]:
        alerts = []
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            if cpu_percent > self.config.get('cpu_warning_threshold', 85):
                alerts.append({
                    'level': 'warning',
                    'message': f'CPU usage at {cpu_percent:.1f}%',
                    'timestamp': datetime.now()
                })
            
            mem = psutil.virtual_memory()
            if mem.percent > self.config.get('memory_warning_threshold', 90):
                alerts.append({
                    'level': 'warning',
                    'message': f'Memory usage at {mem.percent}%',
                    'timestamp': datetime.now()
                })
            
            disk = psutil.disk_usage('/')
            if disk.percent > self.config.get('disk_warning_threshold', 90):
                alerts.append({
                    'level': 'warning',
                    'message': f'Disk usage at {disk.percent}%',
                    'timestamp': datetime.now()
                })
            
            try:
                battery = psutil.sensors_battery()
                if battery and not battery.power_plugged:
                    if battery.percent < self.config.get('battery_warning_threshold', 20):
                        alerts.append({
                            'level': 'critical',
                            'message': f'Battery at {battery.percent}%. Connect power.',
                            'timestamp': datetime.now()
                        })
            except Exception:
                pass
        except Exception as e:
            logger.error(f"System health check error: {e}")
        
        with self._lock:
            self.alerts.extend(alerts)
        return alerts
    
    def get_pending_alerts(self) -> List[Dict]:
        with self._lock:
            alerts = self.alerts.copy()
            self.alerts.clear()
        return alerts
    
    def start_monitoring(self):
        if self.monitoring:
            return
        self.monitoring = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()
    
    def _monitor_loop(self):
        while self.monitoring:
            try:
                self.check_system_health()
                time.sleep(60)
            except Exception as e:
                logger.error(f"Monitoring error: {e}")
                time.sleep(60)
    
    def stop_monitoring(self):
        self.monitoring = False
        if self._monitor_thread:
            self._monitor_thread.join(timeout=2)

# ============================================================================
# DATA MANAGER
# ============================================================================
class DataManager:
    SCHEMA_VERSION = "2.0"

    def __init__(self, data_file: str = "jarvis_data.json"):
        self.data_file = Path(data_file)
        self._lock = threading.RLock()
        self._dirty = False
        self._shutdown = False
        self.data = self._load_data()
    
    def _load_data(self) -> Dict[str, Any]:
        now_iso = datetime.now().isoformat()
        default_data = {
            "reminders": [],
            "notes": [],
            "command_history": [],
            "file_operations": [],
            "vscode_projects": [],
            "whatsapp_messages": [],
            "favorite_apps": {},
            "frequent_commands": {},
            "response_cache": {},
            "session_memory": [],
            "call_history": [],
            "music_history": [],
            "user_preferences": {},
            "response_log": [],
            "custom_commands": {},
            "quick_actions": {},
            "stats": {
                "total_commands": 0,
                "session_count": 0,
                "last_used": now_iso,
                "updated_at": now_iso,
                "schema_version": self.SCHEMA_VERSION,
            },
        }
        
        if self.data_file.exists():
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    if isinstance(loaded, dict):
                        loaded_stats = loaded.get("stats") if isinstance(loaded.get("stats"), dict) else {}
                        default_data.update(loaded)
                        merged_stats = {
                            "total_commands": max(
                                int(loaded_stats.get("total_commands", 0) or 0),
                                len(default_data.get("command_history", [])),
                            ),
                            "session_count": int(loaded_stats.get("session_count", 0) or 0),
                            "last_used": loaded_stats.get("last_used") or now_iso,
                            "updated_at": now_iso,
                            "schema_version": self.SCHEMA_VERSION,
                        }
                        default_data["stats"] = merged_stats
            except Exception as e:
                logger.error(f"Error loading data: {e}")
        return default_data

    def _touch_stats(self):
        now_iso = datetime.now().isoformat()
        stats = self.data.setdefault("stats", {})
        stats.setdefault("total_commands", len(self.data.get("command_history", [])))
        stats.setdefault("session_count", 0)
        stats["last_used"] = now_iso
        stats["updated_at"] = now_iso
        stats["schema_version"] = self.SCHEMA_VERSION

    def start_session(self):
        """Record a new active session in the database."""
        with self._lock:
            self._touch_stats()
            self.data["stats"]["session_count"] = int(self.data["stats"].get("session_count", 0)) + 1
            self._dirty = True
            self.save(force=True)
    
    def save(self, force: bool = False):
        if not self._dirty and not force:
            return
        with self._lock:
            try:
                self._touch_stats()
                temp_file = self.data_file.with_suffix('.tmp')
                with open(temp_file, 'w', encoding='utf-8') as f:
                    json.dump(self.data, f, indent=2)
                temp_file.replace(self.data_file)
                self._dirty = False
            except Exception as e:
                logger.error(f"Error saving data: {e}")
    
    def log_command(self, command: str):
        with self._lock:
            now_iso = datetime.now().isoformat()
            self.data.setdefault("command_history", []).append({
                "command": command,
                "timestamp": now_iso
            })
            if len(self.data["command_history"]) > 1000:
                self.data["command_history"] = self.data["command_history"][-1000:]
            freq = self.data.setdefault("frequent_commands", {})
            key = command.strip().lower()
            if key:
                freq[key] = int(freq.get(key, 0)) + 1
            stats = self.data.setdefault("stats", {})
            stats["total_commands"] = int(stats.get("total_commands", 0)) + 1
            self._dirty = True
            self.save()
    
    def log_music(self, title: str, artist: Optional[str] = None):
        with self._lock:
            self.data.setdefault("music_history", []).append({
                "title": title,
                "artist": artist,
                "timestamp": datetime.now().isoformat()
            })
            if len(self.data["music_history"]) > 500:
                self.data["music_history"] = self.data["music_history"][-500:]
            self._dirty = True
            self.save()
    
    def log_call(self, call_type: str, contact: str, status: str):
        """Log a WhatsApp call to call history"""
        with self._lock:
            self.data.setdefault("call_history", []).append({
                "type": call_type,
                "contact": contact,
                "status": status,
                "timestamp": datetime.now().isoformat()
            })
            if len(self.data["call_history"]) > 500:
                self.data["call_history"] = self.data["call_history"][-500:]
            self._dirty = True
            self.save()
    
    def add_reminder(self, reminder: Reminder):
        with self._lock:
            self.data.setdefault("reminders", []).append(asdict(reminder))
            self._dirty = True
            self.save()
    
    def get_reminders(self) -> List[Reminder]:
        return [Reminder(**r) for r in self.data.get("reminders", [])]
    
    def add_note(self, note: Note):
        with self._lock:
            self.data.setdefault("notes", []).append(asdict(note))
            self._dirty = True
            self.save()
    
    def get_notes(self) -> List[Note]:
        return [Note(**n) for n in self.data.get("notes", [])]
    
    def shutdown(self):
        self._shutdown = True
        self.save(force=True)

# ============================================================================
# CONVERSATION MANAGER (TEXT + AUDIO + AUTO-HEADLINES + SEARCH)
# ============================================================================
class ConversationManager:
    """Persistent conversation store supporting text, audio, auto-headlines, and search."""

    def __init__(self, base_dir: str = "jarvis_conversations"):
        self.base_dir = Path(base_dir)
        self.audio_dir = self.base_dir / "audio"
        self.index_file = self.base_dir / "conversations.json"
        self._lock = threading.RLock()
        self.conversations: Dict[str, Dict[str, Any]] = {}
        self.active_id: Optional[str] = None
        self._ensure_dirs()
        self._load()

    def _ensure_dirs(self):
        try:
            self.base_dir.mkdir(parents=True, exist_ok=True)
            self.audio_dir.mkdir(parents=True, exist_ok=True)
        except OSError:
            fallback = Path(tempfile.gettempdir()) / "jarvis_conversations"
            self.base_dir = fallback
            self.audio_dir = fallback / "audio"
            self.index_file = fallback / "conversations.json"
            self.base_dir.mkdir(parents=True, exist_ok=True)
            self.audio_dir.mkdir(parents=True, exist_ok=True)

    def _load(self):
        with self._lock:
            if self.index_file.exists():
                try:
                    with open(self.index_file, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    if isinstance(data, dict):
                        self.conversations = data.get("conversations", {})
                        self.active_id = data.get("active_id")
                except Exception as e:
                    logger.error(f"Failed to load conversations: {e}")
                    self.conversations = {}

    def _save(self):
        with self._lock:
            try:
                tmp = self.index_file.with_suffix(".tmp")
                with open(tmp, "w", encoding="utf-8") as f:
                    json.dump(
                        {"active_id": self.active_id, "conversations": self.conversations},
                        f,
                        indent=2,
                        ensure_ascii=False,
                    )
                tmp.replace(self.index_file)
            except Exception as e:
                logger.error(f"Failed to save conversations: {e}")

    def create_conversation(self, headline: str = "New Conversation", language: str = "en") -> Dict[str, Any]:
        with self._lock:
            now = datetime.now().isoformat()
            conv_id = f"conv_{int(time.time() * 1000)}_{random.randint(100, 999)}"
            conv = {
                "id": conv_id,
                "headline": headline,
                "auto_titled": headline == "New Conversation",
                "created_at": now,
                "updated_at": now,
                "language": language,
                "messages": [],
            }
            self.conversations[conv_id] = conv
            self.active_id = conv_id
            self._save()
            return conv

    def get_active_conversation(self) -> Dict[str, Any]:
        with self._lock:
            if self.active_id and self.active_id in self.conversations:
                return self.conversations[self.active_id]
            if self.conversations:
                latest = sorted(
                    self.conversations.values(),
                    key=lambda c: c.get("updated_at", ""),
                    reverse=True,
                )[0]
                self.active_id = latest["id"]
                return latest
            return self.create_conversation()

    def get_conversation(self, conv_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            return self.conversations.get(conv_id)

    def set_active_conversation(self, conv_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            if conv_id in self.conversations:
                self.active_id = conv_id
                self._save()
                return self.conversations[conv_id]
            return None

    def generate_headline(self, text: str) -> str:
        """Generate a clean 3-6 word headline from the opening user message."""
        cleaned = re.sub(
            r'^(hey\s+jarvis|hi\s+jarvis|hello\s+jarvis|jarvis|ok\s+jarvis|please|can\s+you|could\s+you)\b[,:\s]*',
            '',
            text.strip(),
            flags=re.IGNORECASE,
        ).strip(" .?!,")
        if not cleaned:
            cleaned = text.strip(" .?!,")
        words = cleaned.split()
        if not words:
            return "Voice Session"
        headline = " ".join(words[:6])
        if len(words) > 6:
            headline += "..."
        return headline[0].upper() + headline[1:]

    def get_audio_path(self, conv_id: str, msg_id: str, ext: str = "wav") -> Path:
        cdir = self.audio_dir / conv_id
        cdir.mkdir(parents=True, exist_ok=True)
        return cdir / f"{msg_id}.{ext}"

    def save_user_audio(self, conv_id: str, msg_id: str, audio_data) -> Optional[str]:
        """Persist SpeechRecognition AudioData as WAV for playback sync."""
        if audio_data is None:
            return None
        try:
            out_path = self.get_audio_path(conv_id, msg_id, "wav")
            wav_bytes = audio_data.get_wav_data()
            out_path.write_bytes(wav_bytes)
            return str(out_path)
        except Exception as e:
            logger.debug(f"Could not save user audio: {e}")
            return None

    def add_message(
        self,
        role: str,
        text: str,
        source: str = "text",
        language: str = "en",
        audio_path: Optional[str] = None,
        conv_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        with self._lock:
            conv = self.conversations.get(conv_id) if conv_id else self.get_active_conversation()
            if conv is None:
                conv = self.create_conversation(language=language)

            now = datetime.now().isoformat()
            msg_id = f"msg_{int(time.time() * 1000)}_{len(conv['messages']) + 1}"
            msg = {
                "id": msg_id,
                "role": role,
                "text": text,
                "timestamp": now,
                "source": source,
                "language": language,
                "audio_path": audio_path,
            }
            conv["messages"].append(msg)
            conv["updated_at"] = now
            conv["language"] = language or conv.get("language", "en")

            if role == "user" and conv.get("auto_titled", True) and text.strip():
                conv["headline"] = self.generate_headline(text)
                conv["auto_titled"] = False

            self._save()
            return msg

    def rename_conversation(self, conv_id: str, new_headline: str) -> bool:
        with self._lock:
            if conv_id in self.conversations and new_headline.strip():
                self.conversations[conv_id]["headline"] = new_headline.strip()
                self.conversations[conv_id]["auto_titled"] = False
                self.conversations[conv_id]["updated_at"] = datetime.now().isoformat()
                self._save()
                return True
            return False

    def delete_conversation(self, conv_id: str) -> bool:
        with self._lock:
            if conv_id not in self.conversations:
                return False
            del self.conversations[conv_id]
            cdir = self.audio_dir / conv_id
            if cdir.exists():
                try:
                    shutil.rmtree(cdir)
                except Exception:
                    pass
            if self.active_id == conv_id:
                self.active_id = None
            self._save()
            return True

    def list_conversations(self, search_query: str = "") -> List[Dict[str, Any]]:
        with self._lock:
            items = list(self.conversations.values())
            q = (search_query or "").strip().lower()
            if q:
                items = [
                    c for c in items
                    if q in c.get("headline", "").lower()
                    or any(q in m.get("text", "").lower() for m in c.get("messages", []))
                ]
            return sorted(items, key=lambda c: c.get("updated_at", ""), reverse=True)

# ============================================================================
# ENHANCED LANGUAGE DETECTOR
# ============================================================================
class EnhancedLanguageDetector(LanguageDetector):
    """Enhanced language detector with English, Hindi, Hinglish, and Punjabi support."""

    # Common Romanized Hindi markers for Hinglish detection
    HINGLISH_MARKERS = {
        'kya', 'hai', 'hain', 'hoon', 'hu', 'ho', 'tha', 'thi', 'the',
        'kar', 'karo', 'karoo', 'karu', 'karna', 'karni', 'karne', 'karta', 'karti', 'kiya', 'kare', 'karwa',
        'bata', 'batao', 'bataiye', 'batade', 'de', 'lo', 'le', 'liye', 'liya', 'diya',
        'kaise', 'kaisa', 'kaisi', 'kyun', 'kyu', 'kyunki', 'kab', 'kahan', 'kaun', 'konsi', 'kaunsi',
        'aaj', 'kal', 'abhi', 'phir', 'fir', 'subah', 'shaam', 'raat', 'jaldi',
        'mera', 'meri', 'mere', 'tera', 'teri', 'tum', 'aap', 'hum', 'main', 'mujhe', 'apna', 'apni', 'apne',
        'bhai', 'yaar', 'dost', 'haan', 'han', 'nahi', 'nhi', 'na', 'naa', 'mat',
        'theek', 'thik', 'acha', 'accha', 'achha', 'badhiya', 'badiya', 'mast', 'sahi', 'galat',
        'chal', 'chalo', 'raha', 'rahi', 'rahe', 'gaya', 'gayi', 'gaye', 'hoga', 'hogi', 'honge',
        'sun', 'suno', 'suni', 'bol', 'bolo', 'samajh', 'samjha', 'samjhe', 'matlab', 'baat', 'pata',
        'lekin', 'magar', 'aur', 'par', 'toh', 'bhi', 'sirf', 'bas', 'bahut', 'pe', 'me', 'mein', 'ko',
        'kuch', 'kush', 'sab', 'kaam', 'waqt', 'samay', 'baje', 'gaana', 'bajao', 'vo', 'voo', 'ye', 'yee',
        'band', 'khol', 'kholo', 'chalao', 'likho', 'bhej', 'bhejo', 'bhejna', 'ruk', 'ruko',
        'chahiye', 'chiyee', 'chiye', 'chahie', 'dikhao', 'sunao', 'lagao', 'laga', 'dekho', 'dekh',
        'jaake', 'jaa', 'rakho', 'rakh', 'wala', 'wali', 'wale', 'iska', 'uska',
        'shukriya', 'dhanyawad', 'namaste', 'namaskar', 'arre', 'arey',
    }

    # Common Romanized Punjabi markers for Punjabi detection
    PUNJABI_MARKERS = {
        'sat', 'sri', 'akal', 'kiddan', 'kiven', 'kithe', 'tussi', 'tuhada', 'tuhadi',
        'sadda', 'saddi', 'sadde', 'assi', 'menu', 'mainu', 'tenu', 'tainu', 'ohnu',
        'changa', 'changaa', 'vadiya', 'wadhiya', 'paaji', 'paji', 'veer', 'veere',
        'yaara', 'oye', 'hanji', 'haanji', 'nahi', 'naio', 'ki', 'haal', 'gall',
        'gal', 'das', 'dasso', 'karna', 'karde', 'kardi', 'punjab', 'punjabi',
        'chahida', 'chahidi', 'hoyea', 'hoya', 'aiven', 'bada', 'boht', 'hor',
    }

    def __init__(self):
        super().__init__()
        # Enhanced language support
        self.language_codes.update({
            'hinglish': 'hinglish',
            'punjabi': 'pa',
            'hebrew': 'he', 'greek': 'el', 'hungarian': 'hu', 'czech': 'cs',
            'romanian': 'ro', 'bulgarian': 'bg', 'croatian': 'hr', 'serbian': 'sr',
            'slovak': 'sk', 'slovenian': 'sl', 'estonian': 'et', 'latvian': 'lv',
            'lithuanian': 'lt', 'maltese': 'mt', 'afrikaans': 'af', 'swahili': 'sw',
            'zulu': 'zu', 'xhoza': 'xh', 'hausa': 'ha', 'yoruba': 'yo', 'igbo': 'ig'
        })

        # Additional language patterns
        self.patterns.update({
            'pa': r'[\u0A00-\u0A7F]',
            'el': r'[\u0370-\u03FF]',
            'he': r'[\u0590-\u05FF]',
        })

        # Male-only TTS voices per language (platform-specific)
        self.tts_voices = {
            'en': {'windows': 'HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Speech\\Voices\\Tokens\\TTS_MS_EN-US_DAVID_11.0',
                  'macos': 'Daniel', 'linux': 'english'},
            'hi': {'windows': '', 'macos': 'Rishi', 'linux': 'hindi'},
            'hinglish': {'windows': '', 'macos': 'Rishi', 'linux': 'hindi'},
            'pa': {'windows': '', 'macos': 'Rishi', 'linux': 'punjabi'},
            'es': {'windows': '', 'macos': 'Daniel', 'linux': 'spanish'},
            'fr': {'windows': '', 'macos': 'Thomas', 'linux': 'french'},
            'de': {'windows': '', 'macos': 'Daniel', 'linux': 'german'},
            'it': {'windows': '', 'macos': 'Daniel', 'linux': 'italian'},
        }

    def detect_style(self, text: str) -> str:
        """Detect conversational language style: 'pa', 'hi', 'hinglish', or 'en' (or other ISO code)."""
        if not text or not text.strip():
            return 'en'

        has_gurmukhi = bool(re.search(r'[\u0A00-\u0A7F]', text))
        if has_gurmukhi:
            return 'pa'

        has_devanagari = bool(re.search(r'[\u0900-\u097F]', text))
        has_latin = bool(re.search(r'[A-Za-z]{2,}', text))

        if has_devanagari and has_latin:
            return 'hinglish'
        if has_devanagari:
            return 'hi'

        # Check other non-Latin scripts
        for lang_code, pattern in self.patterns.items():
            if lang_code not in ('hi', 'pa') and re.search(pattern, text):
                return lang_code

        # Check Romanized Punjabi vs Hinglish tokens
        tokens = re.findall(r"[a-zA-Z']+", text.lower())
        if tokens:
            pa_hits = sum(1 for tok in tokens if tok in self.PUNJABI_MARKERS)
            hi_hits = sum(1 for tok in tokens if tok in self.HINGLISH_MARKERS)
            if pa_hits >= 2 or (pa_hits >= 1 and pa_hits > hi_hits and any(
                tok in {'kiddan', 'tussi', 'sadda', 'saddi', 'menu', 'mainu', 'tenu', 'tainu', 'punjabi', 'akal', 'vadiya', 'wadhiya', 'paaji', 'veere', 'chahida'}
                for tok in tokens
            )):
                return 'pa'
            # Trigger hinglish if at least 2 markers, or 1 strong unambiguous Hinglish marker in a short/medium sentence
            strong_hinglish = {
                'kya', 'kaise', 'kyun', 'kyu', 'kahan', 'kaun', 'konsi', 'kaunsi',
                'karo', 'karoo', 'karu', 'karna', 'batao', 'bataiye', 'bhej', 'bhejo',
                'chahiye', 'chiyee', 'chiye', 'nahi', 'nhi', 'haan', 'han', 'theek', 'thik',
                'accha', 'achha', 'badhiya', 'kholo', 'bajao', 'dikhao', 'sunao', 'lagao',
                'shukriya', 'dhanyawad', 'namaste', 'namaskar', 'mujhe', 'tumhe', 'apna',
            }
            if hi_hits >= 2 or (len(tokens) <= 4 and hi_hits >= 1) or (len(tokens) <= 10 and any(tok in strong_hinglish for tok in tokens)):
                return 'hinglish'

        return 'en'

    def detect_language(self, text: str) -> str:
        """Return ISO language code ('pa', 'hi', 'hinglish', 'en', etc.)."""
        style = self.detect_style(text)
        if style == 'hinglish':
            return 'hi' if re.search(r'[\u0900-\u097F]', text) else 'hinglish'
        return style

    def get_tts_voice(self, lang_code: str, os_type: OSType) -> str:
        """Get appropriate TTS voice for language and OS"""
        os_key = os_type.value
        voices = self.tts_voices.get(lang_code, {})
        return voices.get(os_key, '')

# ============================================================================
# YOUTUBE MUSIC CONTROLLER
# ============================================================================
class YouTubeMusicController:
    """Advanced YouTube music and video playback controller"""
    
    def __init__(self, config: ConfigManager, data_manager: DataManager):
        self.config = config
        self.data_manager = data_manager
        self.current_media = None
        self.playlist = []
        self.is_playing = False
        self.volume = config.get('music_volume', 70)
        self.playback_thread = None
        self.stop_event = threading.Event()
        
        # VLC player for local playback
        self.vlc_player = None
        if VLC_AVAILABLE:
            try:
                self.vlc_instance = vlc.Instance('--no-xlib --quiet')
                self.vlc_player = self.vlc_instance.media_player_new()
            except Exception:
                self.vlc_player = None
        
        # Cache directory for downloads (fall back to system temp dir if home cache is not writable)
        self.cache_dir = Path(config.get('music_cache_dir', str(Path.home() / ".jarvis_music_cache")))
        try:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
        except OSError:
            self.cache_dir = Path(tempfile.gettempdir()) / "jarvis_music_cache"
            self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def search_youtube(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Search YouTube quickly via IPv4 HTML ytInitialData (~1s), falling back to yt-dlp."""
        import urllib.parse
        try:
            q_enc = urllib.parse.quote(query.strip())
            resp = requests.get(
                f"https://www.youtube.com/results?search_query={q_enc}",
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=6,
            )
            if resp.status_code == 200:
                m = re.search(r"var ytInitialData = (\{.*?\});</script>", resp.text)
                if m:
                    raw = m.group(1)
                    hits = []
                    for vid, title in re.findall(
                        r'"videoRenderer":\{"videoId":"([A-Za-z0-9_-]{11})".*?"title":\{"runs":\[\{"text":"([^"]+)"',
                        raw,
                    ):
                        hits.append({
                            'title': title.encode('utf-8').decode('unicode_escape', errors='ignore') if '\\u' in title else title,
                            'url': f"https://www.youtube.com/watch?v={vid}",
                            'duration': 0,
                            'thumbnail': '',
                            'uploader': 'YouTube',
                        })
                        if len(hits) >= max_results:
                            break
                    if hits:
                        return hits
        except Exception as e:
            logger.debug(f"Fast YouTube HTML search fallback to yt-dlp: {e}")

        if not YOUTUBE_DL_AVAILABLE:
            return []

        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': True,
                'source_address': '0.0.0.0',
                'socket_timeout': 6,
                'force_generic_extractor': False,
            }
            with youtube_dl.YoutubeDL(ydl_opts) as ydl:
                search_query = f"ytsearch{max_results}:{query}"
                info = ydl.extract_info(search_query, download=False)
                if 'entries' in info:
                    results = []
                    for entry in info['entries']:
                        if entry:
                            results.append({
                                'title': entry.get('title', 'Unknown'),
                                'url': f"https://www.youtube.com/watch?v={entry.get('id', '')}",
                                'duration': entry.get('duration', 0),
                                'thumbnail': entry.get('thumbnail', ''),
                                'uploader': entry.get('uploader', 'Unknown'),
                            })
                    return results
            return []
        except Exception as e:
            logger.error(f"YouTube search error: {e}")
            return []
    
    def _open_in_browser(self, url: str) -> bool:
        """Open URL in Chrome if available, else Safari/Edge/default browser."""
        try:
            if platform.system() == 'Darwin':
                for browser in ('Google Chrome', 'Safari'):
                    if Path(f'/Applications/{browser}.app').exists():
                        subprocess.Popen(['open', '-a', browser, url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        return True
            webbrowser.open(url)
            return True
        except Exception as e:
            logger.debug(f"Browser open error: {e}")
            return False

    @safe_execution
    def play_youtube(self, url_or_query: str, audio_only: bool = True) -> str:
        """Play YouTube video or audio with intelligent browser auto-play fallback."""
        import urllib.parse
        query_clean = (url_or_query or "").strip()
        if not query_clean:
            return "What song or video would you like me to play, sir?"

        try:
            title = query_clean
            artist = "YouTube"
            if not query_clean.startswith(('http://', 'https://', 'www.')):
                results = self.search_youtube(query_clean, max_results=3)
                if results:
                    self.playlist = results
                    url_or_query = results[0]['url']
                    title = results[0]['title']
                    artist = results[0]['uploader']
                else:
                    search_url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query_clean)}"
                    self._open_in_browser(search_url)
                    return f"Opened YouTube search for {query_clean} in your browser, sir."
            else:
                title = "YouTube Media"
                artist = "YouTube"
                url_or_query = query_clean

            # Stop any current playback
            self.stop()

            # Log music
            self.data_manager.log_music(title, artist)

            # If VLC isn't available, open the direct watch URL in browser so YouTube auto-plays it
            if not self.vlc_player or not YOUTUBE_DL_AVAILABLE:
                self._open_in_browser(url_or_query)
                self.current_media = MediaItem(title=title, artist=artist, url=url_or_query, media_type=MediaType.VIDEO)
                self.is_playing = True
                return f"Playing {title} on YouTube in your browser, sir."

            # Set up yt-dlp options (IPv4 + tight timeout)
            ydl_opts = {
                'format': 'bestaudio/best' if audio_only else 'best',
                'quiet': True,
                'no_warnings': True,
                'source_address': '0.0.0.0',
                'socket_timeout': 6,
                'extractor_args': {'youtube': {'player_client': ['android', 'web']}},
                'outtmpl': str(self.cache_dir / '%(title)s.%(ext)s'),
            }

            try:
                with youtube_dl.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url_or_query, download=False)
            except Exception:
                self._open_in_browser(url_or_query)
                self.current_media = MediaItem(title=title, artist=artist, url=url_or_query, media_type=MediaType.VIDEO)
                self.is_playing = True
                return f"Playing {title} on YouTube in your browser, sir."

            if not info:
                self._open_in_browser(url_or_query)
                self.current_media = MediaItem(title=title, artist=artist, url=url_or_query, media_type=MediaType.VIDEO)
                self.is_playing = True
                return f"Playing {title} on YouTube in your browser, sir."

            title = str(info.get('title') or title)
            artist = str(info.get('uploader') or artist)

            self.current_media = MediaItem(
                title=title,
                url=url_or_query,
                media_type=MediaType.MUSIC if audio_only else MediaType.VIDEO,
                duration=info.get('duration', 0),
                artist=artist,
                thumbnail=info.get('thumbnail', '')
            )

            if audio_only and self.vlc_player:
                try:
                    format_url = info.get('url')
                    if format_url:
                        media = self.vlc_instance.media_new(format_url)
                        self.vlc_player.set_media(media)
                        self.vlc_player.audio_set_volume(self.volume)
                        self.vlc_player.play()
                        self.is_playing = True

                        self.playback_thread = threading.Thread(
                            target=self._monitor_playback,
                            daemon=True
                        )
                        self.playback_thread.start()

                        duration_str = ""
                        if self.current_media.duration:
                            minutes = self.current_media.duration // 60
                            seconds = self.current_media.duration % 60
                            duration_str = f" ({minutes}:{seconds:02d})"

                        return f"Now playing: {title} by {artist}{duration_str}, sir."
                except Exception:
                    pass  # Fall through to browser method

            self._open_in_browser(url_or_query)
            self.is_playing = True
            return f"Playing in browser: {title} by {artist}, sir."

        except Exception as e:
            logger.error(f"Play YouTube error: {e}")
            return f"Error playing media: {str(e)}"
    
    def _monitor_playback(self):
        """Monitor playback status"""
        while self.is_playing and not self.stop_event.is_set():
            if self.vlc_player:
                try:
                    state = self.vlc_player.get_state()
                    if state == getattr(vlc.State, 'Ended', None):
                        self.is_playing = False
                        self._play_next()
                except Exception:
                    pass
            time.sleep(1)
    
    def _play_next(self):
        """Play next item in playlist"""
        if self.playlist and self.current_media:
            # Find current index
            for i, item in enumerate(self.playlist):
                if item['url'] == self.current_media.url:
                    next_index = (i + 1) % len(self.playlist)
                    next_item = self.playlist[next_index]
                    self.play_youtube(next_item['url'])
                    break
    
    def _control_external_player(self, action: str) -> Optional[str]:
        """Control Spotify, Apple Music (macOS), or running media player on Windows."""
        sys_name = platform.system()
        if sys_name == 'Windows':
            media_procs = {'spotify.exe', 'vlc.exe', 'wmplayer.exe', 'music.ui.exe'}
            running = set()
            for proc in psutil.process_iter(['name']):
                try:
                    nm = (proc.info.get('name') or '').lower()
                    if nm in media_procs:
                        running.add(nm)
                except Exception:
                    continue
            if not running:
                return None
            key_map = {
                'pause': 'playpause',
                'resume': 'playpause',
                'play': 'playpause',
                'next': 'nexttrack',
                'previous': 'prevtrack',
            }
            vk = key_map.get(action)
            if not vk:
                return None
            try:
                pyautogui.press(vk)
                return f"Media {action} executed, sir."
            except Exception:
                return None
        if sys_name != 'Darwin':
            return None
        action_map = {
            'pause': 'pause',
            'resume': 'play',
            'play': 'play',
            'next': 'next track',
            'previous': 'previous track',
        }
        cmd_verb = action_map.get(action)
        if not cmd_verb:
            return None
        for app in ('Spotify', 'Music'):
            try:
                chk = subprocess.run(
                    ['osascript', '-e', f'application "{app}" is running'],
                    capture_output=True, text=True, timeout=2
                )
                if chk.returncode == 0 and 'true' in chk.stdout.lower():
                    subprocess.run(
                        ['osascript', '-e', f'tell application "{app}" to {cmd_verb}'],
                        capture_output=True, timeout=3
                    )
                    return f"{app}: {action}d, sir." if action in ('pause', 'resume') else f"{app}: {action} track, sir."
            except Exception:
                continue
        return None

    @safe_execution
    def pause(self) -> str:
        """Pause playback (VLC, Spotify, or Apple Music)."""
        if self.vlc_player and self.is_playing:
            self.vlc_player.pause()
            self.is_playing = False
            return "Playback paused, sir."
        ext = self._control_external_player('pause')
        if ext:
            self.is_playing = False
            return ext
        return "Nothing is playing, sir."

    @safe_execution
    def resume(self) -> str:
        """Resume playback (VLC, Spotify, or Apple Music)."""
        if self.vlc_player and not self.is_playing and self.current_media:
            self.vlc_player.play()
            self.is_playing = True
            return "Playback resumed, sir."
        ext = self._control_external_player('resume')
        if ext:
            self.is_playing = True
            return ext
        return "Nothing to resume, sir."

    @safe_execution
    def next_track(self) -> str:
        """Skip to next track in playlist or external media player."""
        if self.playlist and self.current_media:
            self._play_next()
            return "Playing next track, sir."
        ext = self._control_external_player('next')
        if ext:
            return ext
        return "No next track available in queue, sir."

    @safe_execution
    def previous_track(self) -> str:
        """Go to previous track in playlist or external media player."""
        if self.playlist and self.current_media:
            for i, item in enumerate(self.playlist):
                if item.get('url') == self.current_media.url:
                    prev_idx = (i - 1) % len(self.playlist)
                    self.play_youtube(self.playlist[prev_idx]['url'])
                    return "Playing previous track, sir."
        ext = self._control_external_player('previous')
        if ext:
            return ext
        return "No previous track available, sir."

    @safe_execution
    def play_spotify(self, query: str = "") -> str:
        """Play on Spotify if installed; automatically fall back to YouTube / browser if unavailable."""
        import urllib.parse
        clean_q = (query or "").strip()
        if platform.system() == 'Darwin' and Path('/Applications/Spotify.app').exists():
            try:
                if clean_q:
                    uri = f"spotify:search:{urllib.parse.quote(clean_q)}"
                    subprocess.Popen(['open', uri], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    return f"Opening Spotify for {clean_q}, sir."
                subprocess.Popen(['open', '-a', 'Spotify'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                subprocess.run(['osascript', '-e', 'tell application "Spotify" to play'], capture_output=True, timeout=3)
                return "Playing Spotify, sir."
            except Exception as e:
                logger.warning(f"Spotify playback failed, falling back to YouTube: {e}")
        elif platform.system() == 'Windows':
            appdata_spotify = Path(os.environ.get('APPDATA', '')) / 'Spotify' / 'Spotify.exe'
            local_pkgs = Path(os.environ.get('LOCALAPPDATA', '')) / 'Packages'
            store_spotify = any(local_pkgs.glob('SpotifyAB.SpotifyMusic*')) if local_pkgs.exists() else False
            if appdata_spotify.exists() or store_spotify:
                try:
                    uri = f"spotify:search:{urllib.parse.quote(clean_q)}" if clean_q else "spotify:"
                    os.startfile(uri)
                    return f"Opening Spotify for {clean_q}, sir." if clean_q else "Opening Spotify, sir."
                except Exception as e:
                    logger.warning(f"Windows Spotify playback failed, falling back to YouTube: {e}")

        # Priority fallback: Spotify unavailable -> YouTube -> Browser
        if clean_q:
            return self.search_and_play(clean_q)
        return self.get_trending_music()

    @safe_execution
    def play_local_file(self, filepath: str) -> str:
        """Play a local audio file via VLC, pygame.mixer, Windows default player, or macOS afplay."""
        p = Path(filepath).expanduser()
        if not p.exists() or not p.is_file():
            return f"Audio file not found: {filepath}"
        if self.vlc_player:
            media = self.vlc_instance.media_new(str(p))
            self.vlc_player.set_media(media)
            self.vlc_player.play()
            self.is_playing = True
            self.current_media = MediaItem(title=p.stem, url=str(p), media_type=MediaType.MUSIC)
            return f"Playing local file: {p.name}, sir."
        if platform.system() == 'Windows':
            if p.suffix.lower() in ('.mp3', '.wav', '.ogg'):
                try:
                    import pygame
                    if not pygame.mixer.get_init():
                        pygame.mixer.init()
                    pygame.mixer.music.load(str(p))
                    pygame.mixer.music.set_volume(self.volume / 100.0)
                    pygame.mixer.music.play()
                    self.is_playing = True
                    self.current_media = MediaItem(title=p.stem, url=str(p), media_type=MediaType.MUSIC)
                    return f"Playing local file: {p.name}, sir."
                except Exception:
                    pass
            try:
                os.startfile(str(p))
                self.is_playing = True
                self.current_media = MediaItem(title=p.stem, url=str(p), media_type=MediaType.MUSIC)
                return f"Playing local file: {p.name}, sir."
            except Exception as e:
                logger.debug(f"Windows local file play failed: {e}")
        if platform.system() == 'Darwin' and shutil.which('afplay'):
            subprocess.Popen(['afplay', str(p)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.is_playing = True
            return f"Playing local file: {p.name}, sir."
        return "No local media player available, sir."
    
    @safe_execution
    def stop(self) -> str:
        """Stop playback"""
        self.stop_event.set()
        if self.vlc_player:
            self.vlc_player.stop()
        try:
            import pygame
            if pygame.mixer.get_init() and pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
        except Exception:
            pass
        self.is_playing = False
        self.current_media = None
        self.stop_event.clear()
        return "Playback stopped, sir."
    
    @safe_execution
    def set_volume(self, volume: int) -> str:
        """Set volume (0-100)"""
        volume = max(0, min(100, volume))
        self.volume = volume
        self.config.set('music_volume', volume)
        if self.vlc_player:
            self.vlc_player.audio_set_volume(volume)
        try:
            import pygame
            if pygame.mixer.get_init():
                pygame.mixer.music.set_volume(volume / 100.0)
        except Exception:
            pass
        return f"Volume set to {volume}%, sir."
    
    @safe_execution
    def volume_up(self, increment: int = 10) -> str:
        """Increase volume"""
        new_volume = min(100, self.volume + increment)
        return self.set_volume(new_volume)
    
    @safe_execution
    def volume_down(self, decrement: int = 10) -> str:
        """Decrease volume"""
        new_volume = max(0, self.volume - decrement)
        return self.set_volume(new_volume)
    
    @safe_execution
    def get_current_track(self) -> str:
        """Get current track info"""
        if self.current_media:
            duration_str = ""
            if self.current_media.duration:
                minutes = self.current_media.duration // 60
                seconds = self.current_media.duration % 60
                duration_str = f" ({minutes}:{seconds:02d})"
            
            artist_str = f" by {self.current_media.artist}" if self.current_media.artist else ""
            return f"Now playing: {self.current_media.title}{artist_str}{duration_str}, sir."
        return "No media is playing, sir."
    
    @safe_execution
    def search_and_play(self, query: str) -> str:
        """Search and play with automatic YouTube -> Browser fallback (never passes empty query)."""
        clean_q = (query or "").strip()
        if not clean_q:
            return "What song or artist would you like me to play, sir?"
        results = self.search_youtube(clean_q, max_results=3)
        if results:
            self.playlist = results
            return self.play_youtube(results[0]['url'])
        import urllib.parse
        search_url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(clean_q)}"
        self._open_in_browser(search_url)
        return f"Opened YouTube search for {clean_q} in your browser, sir."
    
    @safe_execution
    def get_trending_music(self) -> str:
        """Get trending music for the current year"""
        try:
            current_year = datetime.now().year
            results = self.search_youtube(f"trending music {current_year}", max_results=10)
            if results:
                trending_list = "Trending music:\n"
                for i, item in enumerate(results[:5], 1):
                    trending_list += f"{i}. {item['title']} - {item['uploader']}\n"
                return trending_list
            return "Could not fetch trending music, sir."
        except Exception as e:
            logger.error(f"Trending music error: {e}")
            return "Error fetching trending music, sir."
    
    @safe_execution
    def get_music_history(self, limit: int = 10) -> str:
        """Get music history"""
        history = self.data_manager.data.get('music_history', [])[-limit:]
        if not history:
            return "No music history available."
        
        result = "Recent music:\n"
        for item in reversed(history):
            artist_str = f" by {item['artist']}" if item.get('artist') else ""
            result += f"- {item['title']}{artist_str} ({item['timestamp'][:19]})\n"
        return result

# ============================================================================
# ENHANCED SPEECH MANAGER
# ============================================================================
class EnhancedSpeechManager:
    """Enhanced speech manager with interruptible non-blocking TTS & Hindi/Hinglish support."""

    def __init__(self, os_type: OSType, config: ConfigManager, language_detector: EnhancedLanguageDetector):
        self.os_type = os_type
        self.config = config
        self.language_detector = language_detector
        self.is_speaking = False
        self.operation_mode = OperationMode.NORMAL
        self.tts_engine = None
        self._lock = threading.Lock()
        self._proc_lock = threading.Lock()
        self._active_process: Optional[subprocess.Popen] = None
        self._interrupted = threading.Event()
        self._speak_generation = 0
        self.tts_level_callback = None  # Optional callable(float) for GUI audio-reactive sync
        self.last_audio_path: Optional[str] = None
        self.current_language = config.get('language', 'en')
        self.human_like_mode = config.get('human_like_voice', True)
        self._init_tts()
    
    MALE_VOICE_BLOCKLIST = {
        'samantha', 'veena', 'lekha', 'victoria', 'monica', 'anna', 'alice',
        'zira', 'hazel', 'helena', 'hortense', 'hedda', 'elsa', 'karen', 'moira', 'tessa',
    }

    _DEVANAGARI_MAP = {
        'अ': 'a', 'आ': 'aa', 'इ': 'i', 'ई': 'ee', 'उ': 'u', 'ऊ': 'oo', 'ऋ': 'ri',
        'ए': 'e', 'ऐ': 'ai', 'ओ': 'o', 'औ': 'au', 'अं': 'an', 'अः': 'aha',
        'क': 'k', 'ख': 'kh', 'ग': 'g', 'घ': 'gh', 'ङ': 'ng',
        'च': 'ch', 'छ': 'chh', 'ज': 'j', 'झ': 'jh', 'ञ': 'ny',
        'ट': 't', 'ठ': 'th', 'ड': 'd', 'ढ': 'dh', 'ण': 'n',
        'त': 't', 'थ': 'th', 'द': 'd', 'ध': 'dh', 'न': 'n',
        'प': 'p', 'फ': 'ph', 'ब': 'b', 'भ': 'bh', 'म': 'm',
        'य': 'y', 'र': 'r', 'ल': 'l', 'व': 'v', 'श': 'sh', 'ष': 'sh', 'स': 's', 'ह': 'h',
        'क़': 'q', 'ख़': 'kh', 'ग़': 'gh', 'ज़': 'z', 'ड़': 'r', 'ढ़': 'rh', 'फ़': 'f',
        'ा': 'aa', 'ि': 'i', 'ी': 'ee', 'ु': 'u', 'ू': 'oo', 'ृ': 'ri',
        'े': 'e', 'ै': 'ai', 'ो': 'o', 'ौ': 'au', 'ं': 'n', 'ँ': 'n', 'ः': 'h', '्': '', '।': '.',
    }

    _GURMUKHI_MAP = {
        'ਅ': 'a', 'ਆ': 'aa', 'ਇ': 'i', 'ਈ': 'ee', 'ਉ': 'u', 'ਊ': 'oo',
        'ਏ': 'e', 'ਐ': 'ai', 'ਓ': 'o', 'ਔ': 'au',
        'ਕ': 'k', 'ਖ': 'kh', 'ਗ': 'g', 'ਘ': 'gh', 'ਙ': 'ng',
        'ਚ': 'ch', 'ਛ': 'chh', 'ਜ': 'j', 'ਝ': 'jh', 'ਞ': 'ny',
        'ਟ': 't', 'ਠ': 'th', 'ਡ': 'd', 'ਢ': 'dh', 'ਣ': 'n',
        'ਤ': 't', 'ਥ': 'th', 'ਦ': 'd', 'ਧ': 'dh', 'ਨ': 'n',
        'ਪ': 'p', 'ਫ': 'ph', 'ਬ': 'b', 'ਭ': 'bh', 'ਮ': 'm',
        'ਯ': 'y', 'ਰ': 'r', 'ਲ': 'l', 'ਵ': 'v', 'ੜ': 'r', 'ਸ਼': 'sh', 'ਸ': 's', 'ਹ': 'h',
        'ਖ਼': 'kh', 'ਗ਼': 'gh', 'ਜ਼': 'z', 'ਫ਼': 'f', 'ਲ਼': 'l',
        'ਾ': 'aa', 'ਿ': 'i', 'ੀ': 'ee', 'ੁ': 'u', 'ੂ': 'oo',
        'ੇ': 'e', 'ੈ': 'ai', 'ੋ': 'o', 'ੌ': 'au', 'ੰ': 'n', 'ਂ': 'n', 'ੱ': '', '੍': '', '।': '.',
    }

    _DEV_CONSONANTS = set('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहक़ख़ग़ज़ड़ढ़फ़')
    _GUR_CONSONANTS = set('ਕਖਗਘਙਚਛਜਝਞਟਠਡਢਣਤਥਦਧਨਪਫਬਭਮਯਰਲਵੜਸਹ')
    _INDIC_MATRAS = set('ािीुूृेैोौ्ਾਿੀੁੂੇੈੋੌ੍')

    @classmethod
    def _transliterate_indic_to_roman(cls, text: str) -> str:
        """Convert Devanagari/Gurmukhi text to phonetic Roman script for male Indian-English TTS."""
        if not re.search(r'[\u0900-\u097F\u0A00-\u0A7F]', text):
            return text
        out = []
        n = len(text)
        for i, ch in enumerate(text):
            nxt = text[i + 1] if i + 1 < n else ''
            if ch in cls._DEVANAGARI_MAP:
                mapped = cls._DEVANAGARI_MAP[ch]
                out.append(mapped)
                if ch in cls._DEV_CONSONANTS and nxt not in cls._INDIC_MATRAS and nxt not in (' ', '', '.', ',', '!', '?', '।'):
                    out.append('a')
            elif ch in cls._GURMUKHI_MAP:
                mapped = cls._GURMUKHI_MAP[ch]
                out.append(mapped)
                if ch in cls._GUR_CONSONANTS and nxt not in cls._INDIC_MATRAS and nxt not in (' ', '', '.', ',', '!', '?', '।'):
                    out.append('a')
            else:
                out.append(ch)
        return ''.join(out)

    def _init_tts(self):
        """Initialize TTS with strict male-only human-like voice settings."""
        if self.os_type == OSType.WINDOWS and PYTTSX3_AVAILABLE:
            try:
                import pyttsx3
                self.tts_engine = pyttsx3.init()
                rate = 185 if self.human_like_mode else 200
                self.tts_engine.setProperty('rate', rate)
                self.tts_engine.setProperty('volume', 0.95)
                raw_voices = self.tts_engine.getProperty('voices')
                voices = list(raw_voices) if isinstance(raw_voices, (list, tuple)) else []
                # Filter out female voices strictly
                self.available_voices = {
                    i: {'id': v.id, 'name': v.name, 'gender': 'male'}
                    for i, v in enumerate(voices)
                    if not any(f in v.name.lower() for f in self.MALE_VOICE_BLOCKLIST)
                }
                preferred_voices = ['David', 'Mark', 'Rishi', 'Daniel']
                selected_voice = None
                for voice in self.available_voices.values():
                    if any(pref.lower() in voice['name'].lower() for pref in preferred_voices):
                        selected_voice = voice['id']
                        break
                first_male_id = ''
                if selected_voice:
                    self.tts_engine.setProperty('voice', selected_voice)
                elif self.available_voices:
                    first_male = next(iter(self.available_voices.values()))
                    first_male_id = first_male['id']
                    self.tts_engine.setProperty('voice', first_male_id)
                self.current_voice = next(
                    (v['name'] for v in self.available_voices.values() if v['id'] == (selected_voice or first_male_id)),
                    'David'
                )
                print(f"✓ Windows Male TTS initialized with {len(self.available_voices)} male voices")
            except Exception as e:
                logger.error(f"TTS init error: {e}")
                self.tts_engine = None

        elif self.os_type == OSType.DARWIN:
            self.macos_voices = self._get_macos_voices()
            voice_pref = self.config.get('tts_voice', 'Daniel')
            if voice_pref in self.macos_voices and voice_pref.lower() not in self.MALE_VOICE_BLOCKLIST:
                self.current_voice = voice_pref
            else:
                self.current_voice = 'Daniel'
                self.config.set('tts_voice', 'Daniel')
            print(f"✓ macOS Male TTS initialized (Voice: {self.current_voice})")

        elif self.os_type == OSType.LINUX:
            self._init_linux_tts()

    def _get_macos_voices(self) -> Dict[str, Dict]:
        """Get macOS male voices only (no female voices)."""
        return {
            'Daniel': {'quality': 'premium', 'gender': 'male', 'language': 'en'},
            'Rishi': {'quality': 'enhanced', 'gender': 'male', 'language': 'en-IN'},
            'Alex': {'quality': 'enhanced', 'gender': 'male', 'language': 'en'},
            'Fred': {'quality': 'standard', 'gender': 'male', 'language': 'en'},
            'Thomas': {'quality': 'premium', 'gender': 'male', 'language': 'fr-FR'},
        }
    
    def _init_linux_tts(self):
        """Initialize Linux TTS systems"""
        self.linux_engines = {}
        
        # Check for espeak
        try:
            result = subprocess.run(['which', 'espeak-ng'], capture_output=True, timeout=2)
            if result.returncode == 0:
                self.linux_engines['espeak'] = {'available': True, 'quality': 'standard'}
                print("✓ Linux TTS: espeak-ng available")
        except Exception:
            pass
        
        # Check for festival
        try:
            result = subprocess.run(['which', 'festival'], capture_output=True, timeout=2)
            if result.returncode == 0:
                self.linux_engines['festival'] = {'available': True, 'quality': 'good'}
                print("✓ Linux TTS: festival available")
        except Exception:
            pass
        
        # Check for Google TTS via gTTS
        if GTTS_AVAILABLE:
            self.linux_engines['gtts'] = {'available': True, 'quality': 'premium'}
            print("✓ Linux TTS: gTTS available")
    
    def set_human_like_mode(self, enabled: bool) -> str:
        """Enable/disable human-like speech"""
        self.human_like_mode = enabled
        self.config.set('human_like_voice', enabled)
        
        if enabled:
            if self.os_type == OSType.WINDOWS and self.tts_engine:
                self.tts_engine.setProperty('rate', 185)
                self.tts_engine.setProperty('volume', 0.95)
            return "Human-like speech mode activated, sir."
        else:
            if self.os_type == OSType.WINDOWS and self.tts_engine:
                self.tts_engine.setProperty('rate', 200)  # Normal
            return "Standard speech mode activated, sir."
    
    def _run_interruptible_process(self, cmd: List[str], timeout: float = 60.0) -> bool:
        """Run a TTS subprocess non-blockingly so stop()/barge-in can terminate it immediately."""
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        with self._proc_lock:
            self._active_process = proc

        start_t = time.time()
        phase = 0.0
        try:
            while proc.poll() is None:
                if self._interrupted.is_set() or (time.time() - start_t) > timeout:
                    try:
                        proc.terminate()
                        proc.wait(timeout=0.3)
                    except Exception:
                        try:
                            proc.kill()
                        except Exception:
                            pass
                    return False
                if self.tts_level_callback:
                    # Smooth natural speech envelope modulation while audio plays
                    phase += 0.35
                    level = 0.35 + 0.45 * abs(math.sin(phase)) * (0.7 + 0.3 * math.cos(phase * 1.7))
                    try:
                        self.tts_level_callback(min(1.0, max(0.1, level)))
                    except Exception:
                        pass
                time.sleep(0.04)
            return proc.returncode == 0
        finally:
            with self._proc_lock:
                if self._active_process is proc:
                    self._active_process = None
            if self.tts_level_callback:
                try:
                    self.tts_level_callback(0.0)
                except Exception:
                    pass

    def _detect_emotion(self, text: str) -> str:
        """Detect conversational emotion for natural prosody & rate modulation."""
        tl = text.lower()
        if any(w in tl for w in ('error', 'warning', 'careful', 'trouble', 'failed', 'offline', 'sorry')):
            return 'concerned'
        if any(w in tl for w in ('awesome', 'great', 'nice!', 'welcome', 'ready', 'online', 'done!')) or '!' in text:
            return 'excited'
        if '?' in text:
            return 'curious'
        return 'warm'

    def _play_audio_pygame_interruptible(self, audio_path: str, timeout: float = 60.0) -> bool:
        """Play MP3/WAV/OGG on Windows using pygame.mixer.music with immediate barge-in support."""
        try:
            import pygame
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=2048)
            pygame.mixer.music.load(audio_path)
            pygame.mixer.music.play()
            start_t = time.time()
            phase = 0.0
            while pygame.mixer.music.get_busy():
                if self._interrupted.is_set() or (time.time() - start_t) > timeout:
                    pygame.mixer.music.stop()
                    try:
                        pygame.mixer.music.unload()
                    except Exception:
                        pass
                    return False
                if self.tts_level_callback:
                    phase += 0.35
                    level = 0.35 + 0.45 * abs(math.sin(phase)) * (0.7 + 0.3 * math.cos(phase * 1.7))
                    try:
                        self.tts_level_callback(min(1.0, max(0.1, level)))
                    except Exception:
                        pass
                time.sleep(0.04)
            try:
                pygame.mixer.music.unload()
            except Exception:
                pass
            return True
        except Exception as e:
            logger.debug(f"pygame audio playback failed ({e})")
            return False
        finally:
            if self.tts_level_callback:
                try:
                    self.tts_level_callback(0.0)
                except Exception:
                    pass

    def _is_online_fast(self) -> bool:
        """Cached 0.35s connectivity check so offline mode never stalls on edge-tts."""
        now = time.time()
        last_t = getattr(self, '_net_check_ts', 0.0)
        if now - last_t < 15.0 and hasattr(self, '_net_check_ok'):
            return self._net_check_ok
        ok = False
        try:
            with socket.create_connection(("speech.platform.bing.com", 443), timeout=0.45):
                ok = True
        except Exception:
            ok = False
        self._net_check_ts = now
        self._net_check_ok = ok
        return ok

    def _tts_cache_path(self, voice_name: str, rate_str: str, text: str) -> Path:
        import hashlib
        cache_dir = Path.home() / ".jarvis_tts_cache"
        cache_dir.mkdir(parents=True, exist_ok=True)
        digest = hashlib.sha1(f"{voice_name}|{rate_str}|{text}".encode("utf-8")).hexdigest()
        return cache_dir / f"{digest}.mp3"

    def synthesize_edge_tts_cached(self, text: str, language: str = 'en', timeout_s: float = 3.5) -> Optional[Path]:
        """Synthesize and disk-cache edge-tts MP3 (returns Path or None)."""
        if not text or not self._is_online_fast():
            return None
        try:
            import asyncio
            import edge_tts  # type: ignore
        except ImportError:
            return None

        is_indic = language in ('hi', 'hinglish', 'pa')
        voice_name = 'hi-IN-MadhurNeural' if is_indic else 'en-GB-RyanNeural'
        rate_str = '+12%' if self.human_like_mode else '+18%'
        cache_file = self._tts_cache_path(voice_name, rate_str, text)
        if cache_file.exists() and cache_file.stat().st_size > 0:
            return cache_file

        tmp_file = cache_file.with_suffix(".tmp.mp3")

        async def _synth():
            comm = edge_tts.Communicate(text=text, voice=voice_name, rate=rate_str)
            await asyncio.wait_for(comm.save(str(tmp_file)), timeout=timeout_s)

        try:
            try:
                loop = asyncio.get_running_loop()
            except RuntimeError:
                loop = None
            if loop and loop.is_running():
                new_loop = asyncio.new_event_loop()
                try:
                    new_loop.run_until_complete(_synth())
                finally:
                    new_loop.close()
            else:
                asyncio.run(_synth())

            if tmp_file.exists() and tmp_file.stat().st_size > 0:
                tmp_file.replace(cache_file)
                return cache_file
        except Exception as e:
            logger.debug(f"edge-tts synth fallback ({e})")
            try:
                if tmp_file.exists():
                    tmp_file.unlink()
            except OSError:
                pass
        return None

    def _speak_edge_tts_interruptible(self, text: str, language: str = 'en', save_audio_path: Optional[str] = None) -> bool:
        """Synthesize & play clear MALE neural speech via edge-tts with instant disk cache."""
        cached_mp3 = self.synthesize_edge_tts_cached(text, language=language, timeout_s=3.5)
        if not cached_mp3:
            return False

        play_path = str(cached_mp3)
        try:
            if save_audio_path:
                out_p = Path(save_audio_path).with_suffix('.mp3')
                out_p.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(cached_mp3, out_p)
                play_path = str(out_p)
                self.last_audio_path = play_path

            if self._interrupted.is_set():
                return False

            if self.os_type == OSType.WINDOWS:
                return self._play_audio_pygame_interruptible(play_path, timeout=60.0)
            players = (
                [['afplay', play_path]]
                if self.os_type == OSType.DARWIN
                else [['mpv', '--no-video', '--really-quiet', play_path], ['ffplay', '-nodisp', '-autoexit', '-loglevel', 'quiet', play_path]]
            )
            for cmd in players:
                try:
                    self._run_interruptible_process(cmd, timeout=60.0)
                    return True
                except FileNotFoundError:
                    continue
            return False
        except Exception as e:
            logger.debug(f"edge-tts playback fallback ({e})")
            return False

    def _speak_gtts_interruptible(self, text: str, lang: str = 'hi', save_audio_path: Optional[str] = None) -> bool:
        """Synthesize and play speech via gTTS + system player with immediate barge-in support."""
        if not GTTS_AVAILABLE:
            return False
        tmp_path = None
        keep_file = bool(save_audio_path)
        try:
            gtts_lang = 'hi' if lang in ('hi', 'hinglish') else lang
            if save_audio_path:
                out_p = Path(save_audio_path).with_suffix('.mp3')
                out_p.parent.mkdir(parents=True, exist_ok=True)
                tts = gTTS(text=text, lang=gtts_lang, slow=False)
                tts.save(str(out_p))
                tmp_path = str(out_p)
                self.last_audio_path = tmp_path
            else:
                with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp:
                    tts = gTTS(text=text, lang=gtts_lang, slow=False)
                    tts.save(tmp.name)
                    tmp_path = tmp.name

            if self._interrupted.is_set():
                return False

            if self.os_type == OSType.WINDOWS:
                if self._play_audio_pygame_interruptible(tmp_path, timeout=60.0):
                    return True

            players = (
                [['afplay', tmp_path]]
                if self.os_type == OSType.DARWIN
                else [
                    ['mpv', '--no-video', '--really-quiet', tmp_path],
                    ['ffplay', '-nodisp', '-autoexit', '-loglevel', 'quiet', tmp_path],
                    ['mpg123', '-q', tmp_path],
                ]
            )
            for cmd in players:
                try:
                    self._run_interruptible_process(cmd, timeout=60.0)
                    return True
                except FileNotFoundError:
                    continue
            return False
        except Exception as e:
            logger.debug(f"gTTS playback fallback ({e})")
            return False
        finally:
            if tmp_path and not keep_file:
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass

    def _speak_elevenlabs_interruptible(self, text: str, api_key: str, save_audio_path: Optional[str] = None) -> bool:
        """Synthesize natural neural speech via ElevenLabs API when ELEVENLABS_API_KEY is configured."""
        voice_id = (self.config.get('elevenlabs_voice_id', '') or os.environ.get('ELEVENLABS_VOICE_ID', 'pNInz6obpgDQGcFmaJgB')).strip()
        tmp_path = None
        keep_file = bool(save_audio_path)
        try:
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
            resp = requests.post(
                url,
                headers={"xi-api-key": api_key, "Content-Type": "application/json", "Accept": "audio/mpeg"},
                json={"text": text, "model_id": "eleven_multilingual_v2"},
                timeout=10,
            )
            if resp.status_code != 200 or not resp.content:
                return False
            if save_audio_path:
                out_p = Path(save_audio_path).with_suffix('.mp3')
                out_p.parent.mkdir(parents=True, exist_ok=True)
                out_p.write_bytes(resp.content)
                tmp_path = str(out_p)
                self.last_audio_path = tmp_path
            else:
                with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp:
                    tmp.write(resp.content)
                    tmp_path = tmp.name

            if self._interrupted.is_set():
                return False
            if self.os_type == OSType.WINDOWS:
                return self._play_audio_pygame_interruptible(tmp_path, timeout=60.0)
            players = [['afplay', tmp_path]] if self.os_type == OSType.DARWIN else [['mpv', '--no-video', '--really-quiet', tmp_path], ['ffplay', '-nodisp', '-autoexit', '-loglevel', 'quiet', tmp_path]]
            for cmd in players:
                try:
                    self._run_interruptible_process(cmd, timeout=60.0)
                    return True
                except FileNotFoundError:
                    continue
            return False
        except Exception as e:
            logger.debug(f"ElevenLabs fallback to local TTS ({e})")
            return False
        finally:
            if tmp_path and not keep_file:
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass

    def _speak_windows_sapi(self, text: str, save_audio_path: Optional[str] = None) -> bool:
        """Speak text on Windows using thread-local SAPI.SpVoice async playback with instant barge-in."""
        com_inited = False
        pythoncom = None
        try:
            import pythoncom as _pythoncom  # type: ignore
            _pythoncom.CoInitialize()
            pythoncom = _pythoncom
            com_inited = True
        except Exception:
            pass

        try:
            import win32com.client  # type: ignore
            voice = win32com.client.Dispatch("SAPI.SpVoice")

            # Enforce male-only voice selection matching current_voice / tts_engine setting
            selected_name = getattr(self, 'current_voice', '') or ''
            try:
                tokens = voice.GetVoices()
                chosen_tok = None
                for i in range(tokens.Count):
                    tok = tokens.Item(i)
                    desc = tok.GetDescription() or ""
                    if any(f in desc.lower() for f in self.MALE_VOICE_BLOCKLIST):
                        continue
                    if selected_name and selected_name.lower() in desc.lower():
                        chosen_tok = tok
                        break
                    if chosen_tok is None:
                        chosen_tok = tok
                if chosen_tok is not None:
                    voice.Voice = chosen_tok
            except Exception:
                pass

            # Map WPM rate (140..220) to SAPI Rate (-4..4) and volume (0..1 -> 0..100)
            wpm = int(self.config.get('tts_rate', 192))
            vol = 0.95
            if self.tts_engine is not None:
                try:
                    eng_rate = self.tts_engine.getProperty('rate')
                    if isinstance(eng_rate, (int, float)):
                        wpm = int(eng_rate)
                    eng_vol = self.tts_engine.getProperty('volume')
                    if isinstance(eng_vol, (int, float)):
                        vol = float(eng_vol)
                except Exception:
                    pass
            sapi_rate = max(-10, min(10, round((wpm - 185) / 15.0)))
            voice.Rate = sapi_rate
            voice.Volume = max(0, min(100, round(vol * 100)))

            if save_audio_path:
                try:
                    out_wav = Path(save_audio_path).with_suffix('.wav')
                    out_wav.parent.mkdir(parents=True, exist_ok=True)
                    fs = win32com.client.Dispatch("SAPI.SpFileStream")
                    fs.Open(str(out_wav), 3)  # SSFMCreateForWrite
                    orig_stream = voice.AudioOutputStream
                    voice.AudioOutputStream = fs
                    voice.Speak(text, 0)
                    fs.Close()
                    voice.AudioOutputStream = orig_stream
                    self.last_audio_path = str(out_wav)
                except Exception as exc:
                    logger.debug(f"Windows WAV save skipped ({exc})")

            if self._interrupted.is_set():
                return False

            # SVSFlagsAsync = 1; poll WaitUntilDone(35) so barge-in & level callback stay responsive
            voice.Speak(text, 1)
            phase = 0.0
            start_t = time.time()
            while not voice.WaitUntilDone(35):
                if self._interrupted.is_set() or (time.time() - start_t) > 60.0:
                    try:
                        voice.Speak("", 2)  # SVSFPurgeBeforeSpeak
                    except Exception:
                        pass
                    return False
                if self.tts_level_callback:
                    phase += 0.35
                    level = 0.35 + 0.45 * abs(math.sin(phase)) * (0.7 + 0.3 * math.cos(phase * 1.7))
                    try:
                        self.tts_level_callback(min(1.0, max(0.1, level)))
                    except Exception:
                        pass
            return True
        except Exception as e:
            logger.error(f"Windows SAPI TTS error: {e}")
            return False
        finally:
            if self.tts_level_callback:
                try:
                    self.tts_level_callback(0.0)
                except Exception:
                    pass
            if com_inited and pythoncom is not None:
                try:
                    pythoncom.CoUninitialize()
                except Exception:
                    pass

    def speak(self, text: str, language: Optional[str] = None, human_like: Optional[bool] = None, save_audio_path: Optional[str] = None):
        """Interruptible, expressive male-voice speak with audio persistence & English/Hindi/Hinglish routing."""
        if not text:
            return

        self.last_audio_path = None

        # Auto-detect language style
        if not language and self.config.get('auto_detect_language', True):
            language = self.language_detector.detect_language(text)
        else:
            language = language or self.current_language

        if human_like is None:
            human_like = self.human_like_mode

        processed_text = self._process_text_for_speech(text, human_like, language=language)
        if not processed_text:
            return

        emotion = self._detect_emotion(text)
        base_rate = int(self.config.get('tts_rate', 192))
        rate_adj = {'excited': 10, 'curious': 4, 'warm': 0, 'concerned': -14}.get(emotion, 0)
        effective_rate = str(max(150, min(230, base_rate + rate_adj)))

        print(f"\n🤖 JARVIS: {text}\n")
        logger.info(f"Speaking ({language}, {emotion}): {processed_text[:60]}...")

        with self._lock:
            self._interrupted.clear()
            self._speak_generation += 1
            try:
                self.is_speaking = True

                # Optional ElevenLabs neural TTS (if ELEVENLABS_API_KEY is configured)
                eleven_key = (self.config.get('elevenlabs_api_key', '') or os.environ.get('ELEVENLABS_API_KEY', '')).strip()
                if eleven_key and language == 'en' and self._speak_elevenlabs_interruptible(processed_text, eleven_key, save_audio_path):
                    return

                # WINDOWS TTS (Male neural edge-tts for clear Hindi/Hinglish/English, offline SAPI5 male fallback)
                if self.os_type == OSType.WINDOWS:
                    try:
                        is_indic = language in ('hi', 'hinglish', 'pa')
                        if self.human_like_mode and self._speak_edge_tts_interruptible(processed_text, language, save_audio_path):
                            return
                        spoken_win = self._transliterate_indic_to_roman(processed_text) if is_indic else processed_text
                        self._speak_windows_sapi(spoken_win, save_audio_path=save_audio_path)
                    except Exception as e:
                        logger.error(f"Windows TTS error: {e}")

                # MACOS TTS (Strict Male-Only Routing: Daniel for English, Rishi for Hindi/Hinglish/Punjabi)
                elif self.os_type == OSType.DARWIN:
                    try:
                        is_indic = language in ('hi', 'hinglish', 'pa')
                        voice = 'Rishi' if (is_indic and 'Rishi' in self.macos_voices) else self.current_voice
                        if voice.lower() in self.MALE_VOICE_BLOCKLIST:
                            voice = 'Daniel'

                        spoken_text = self._transliterate_indic_to_roman(processed_text) if is_indic else processed_text
                        spoken = (
                            spoken_text.replace(',', ',[[slnc 60]]').replace('.', '.[[slnc 110]]')
                            if human_like else spoken_text
                        )
                        if save_audio_path:
                            out_aiff = Path(save_audio_path).with_suffix('.aiff')
                            out_aiff.parent.mkdir(parents=True, exist_ok=True)
                            self.last_audio_path = str(out_aiff)

                            def _bg_save_aiff(v=voice, r=effective_rate, p=out_aiff, txt=spoken):
                                try:
                                    subprocess.run(
                                        ['say', '-v', v, '-r', r, '-o', str(p), txt],
                                        stdout=subprocess.DEVNULL,
                                        stderr=subprocess.DEVNULL,
                                        timeout=20,
                                    )
                                except Exception:
                                    pass

                            threading.Thread(target=_bg_save_aiff, daemon=True).start()

                        self._run_interruptible_process(['say', '-v', voice, '-r', effective_rate, spoken], timeout=60.0)
                    except Exception as e:
                        logger.error(f"macOS TTS error: {e}")

                # LINUX TTS
                elif self.os_type == OSType.LINUX:
                    self._linux_speak(processed_text, language, human_like)

            except Exception as e:
                logger.error(f"Speech error: {e}")
            finally:
                self.is_speaking = False
                if self.tts_level_callback:
                    try:
                        self.tts_level_callback(0.0)
                    except Exception:
                        pass
    
    def _linux_speak(self, text: str, language: str, human_like: bool):
        """Linux TTS implementation"""
        try:
            # Try gTTS first for high quality
            if 'gtts' in self.linux_engines and self.linux_engines['gtts']['available'] and GTTS_AVAILABLE:
                try:
                    # Create temp MP3 file
                    with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp:
                        tts = gTTS(text=text, lang=language, slow=human_like)
                        tts.save(tmp.name)
                        tmp_path = tmp.name
                    
                    # Play the MP3 file using available system players
                    played = False
                    
                    # Try mpv (common, lightweight)
                    try:
                        subprocess.run(
                            ['mpv', '--no-video', '--really-quiet', tmp_path],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                            timeout=60
                        )
                        played = True
                    except (FileNotFoundError, subprocess.TimeoutExpired):
                        pass
                    
                    # Try ffplay (comes with ffmpeg)
                    if not played:
                        try:
                            subprocess.run(
                                ['ffplay', '-nodisp', '-autoexit', '-loglevel', 'quiet', tmp_path],
                                stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL,
                                timeout=60
                            )
                            played = True
                        except (FileNotFoundError, subprocess.TimeoutExpired):
                            pass
                    
                    # Try mpg123 (lightweight MP3 player)
                    if not played:
                        try:
                            subprocess.run(
                                ['mpg123', '-q', tmp_path],
                                stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL,
                                timeout=60
                            )
                            played = True
                        except (FileNotFoundError, subprocess.TimeoutExpired):
                            pass
                    
                    # Try afplay on macOS (shouldn't reach here but safe fallback)
                    if not played:
                        try:
                            subprocess.run(
                                ['afplay', tmp_path],
                                stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL,
                                timeout=60
                            )
                            played = True
                        except (FileNotFoundError, subprocess.TimeoutExpired):
                            pass
                    
                    if not played:
                        logger.warning("No MP3 player found (tried mpv, ffplay, mpg123, afplay)")
                    
                    # Cleanup temp file
                    try:
                        os.unlink(tmp_path)
                    except OSError:
                        pass
                    
                    if played:
                        return
                except Exception as e:
                    logger.error(f"gTTS playback error: {e}")
            
            # Fallback to espeak
            if 'espeak' in getattr(self, 'linux_engines', {}):
                rate = 160 if human_like else 180
                subprocess.run(['espeak-ng', '-s', str(rate), text], 
                             stdout=subprocess.DEVNULL, 
                             stderr=subprocess.DEVNULL,
                             timeout=30)
        
        except Exception as e:
            logger.error(f"Linux TTS error: {e}")
            print(f"[SPEECH] {text}")
    
    def _process_text_for_speech(self, text: str, human_like: bool, language: str = 'en') -> str:
        """Process text for natural speech and avoid speaking raw code blocks."""
        # Replace fenced code blocks so TTS does not read code syntax aloud or time out
        cleaned = re.sub(r'```[\s\S]*?```', ' Code snippet displayed on screen. ', text)
        cleaned = re.sub(r'[*`#]+', '', cleaned)
        cleaned = re.sub(r'\([^)]*\)', '', cleaned)
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()

        # Cap spoken length at a clean sentence boundary to keep TTS responsive
        max_spoken_chars = 450
        if len(cleaned) > max_spoken_chars:
            truncated = cleaned[:max_spoken_chars]
            last_period = max(truncated.rfind('. '), truncated.rfind('! '), truncated.rfind('? '), truncated.rfind('। '))
            if last_period > 100:
                cleaned = truncated[:last_period + 1]
            else:
                cleaned = truncated.rstrip() + "..."
        
        if human_like:
            # Convert percentages to natural speech
            cleaned = re.sub(r'(\d+)%', r'\1 percent', cleaned)
            
            # macOS say-specific speech synthesis tags (only for English 'say', not Indic)
            if self.os_type == OSType.DARWIN and language not in ('hi', 'hinglish', 'pa'):
                cleaned = cleaned.replace('...', '... [[slnc 200]]')
                cleaned = cleaned.replace(' - ', ', [[slnc 80]] ')
                emphasis_words = ['important', 'critical', 'urgent', 'warning', 'alert']
                for word in emphasis_words:
                    if word in cleaned.lower():
                        cleaned = re.sub(
                            rf'\b({re.escape(word)})\b',
                            r'[[emph +]]\1[[emph -]]',
                            cleaned,
                            flags=re.IGNORECASE,
                        )
        
        return cleaned
    
    def set_voice(self, voice_name: str) -> str:
        """Set voice with platform-specific handling"""
        if self.os_type == OSType.WINDOWS and self.tts_engine:
            for voice_info in self.available_voices.values():
                if voice_name.lower() in voice_info['name'].lower():
                    self.tts_engine.setProperty('voice', voice_info['id'])
                    self.config.set('tts_voice', voice_info['id'])
                    return f"Voice changed to {voice_info['name']}, sir."
            return "Voice not found. Use 'list voices' to see available options."
        
        elif self.os_type == OSType.DARWIN:
            if voice_name.strip().lower() in self.MALE_VOICE_BLOCKLIST:
                return f"Female voice '{voice_name}' is disabled; JARVIS uses male voices only ({', '.join(self.macos_voices.keys())})."
            voice_lookup = {name.lower(): name for name in self.macos_voices}
            matched_voice = voice_lookup.get(voice_name.strip().lower())
            if matched_voice:
                self.current_voice = matched_voice
                self.config.set('tts_voice', matched_voice)
                return f"Voice changed to {matched_voice}, sir."
            return f"Voice '{voice_name}' not available. Available male voices: {', '.join(self.macos_voices.keys())}"
        
        return "Voice change not supported on this platform."
    
    def get_available_voices(self) -> List[str]:
        """Get available voices"""
        if self.os_type == OSType.WINDOWS and self.tts_engine:
            return [v['name'] for v in self.available_voices.values()]
        elif self.os_type == OSType.DARWIN:
            return list(self.macos_voices.keys())
        elif self.os_type == OSType.LINUX:
            return ["espeak", "festival", "gTTS"]  # Available engines
        return ["default"]
    
    def set_language(self, language_code: str) -> str:
        """Set language for speech"""
        self.current_language = language_code
        self.config.set('language', language_code)
        
        # Try to set appropriate voice for language
        voice = self.language_detector.get_tts_voice(language_code, self.os_type)
        if voice:
            self.set_voice(voice)
        
        return f"Language set to {language_code}, sir."
    
    def stop(self):
        """Immediately stop/interrupt active speech playback."""
        self._interrupted.set()
        with self._proc_lock:
            proc = self._active_process
            if proc is not None and proc.poll() is None:
                try:
                    proc.terminate()
                    proc.wait(timeout=0.3)
                except Exception:
                    try:
                        proc.kill()
                    except Exception:
                        pass
                self._active_process = None
        if self.os_type == OSType.WINDOWS:
            try:
                import pygame
                if pygame.mixer.get_init() and pygame.mixer.music.get_busy():
                    pygame.mixer.music.stop()
            except Exception:
                pass
            if self.tts_engine:
                try:
                    self.tts_engine.stop()
                except Exception:
                    pass
        self.is_speaking = False
        if self.tts_level_callback:
            try:
                self.tts_level_callback(0.0)
            except Exception:
                pass

    def interrupt(self):
        """Alias for stop() used during barge-in."""
        self.stop()

# ============================================================================
# AI INTERFACE
# ============================================================================
class AIInterface:
    def __init__(self, config: ConfigManager, data_manager: DataManager):
        self.config = config
        self.data_manager = data_manager
        self.api_url = config.get('api_url')
        self.api_key = config.get('api_key')
        self.model = config.get('model')
        self.ollama_url = (config.get('ollama_url', 'http://127.0.0.1:11434') or 'http://127.0.0.1:11434').rstrip('/')
        self.ollama_model = config.get('ollama_model', 'jarvis-mark1')
        self._ollama_proc = None
        self.conversation_context = []
        self.conversation_summary = ""
        self.max_context = config.get('max_context_length', 12)
        self.last_user_language = config.get('language_mode', 'auto')
        self.session = requests.Session()
        self.ollama_session = requests.Session()
        self.response_cache = {}
        self._setup_session()

    def _setup_session(self):
        self.session.headers.update({
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/singh-industries/jarvis-mark-1",
            "X-Title": "JARVIS Mark I",
            "Connection": "keep-alive"
        })

    def set_api_key(self, api_key: str, model: Optional[str] = None):
        """Update OpenRouter API key and model live without restarting."""
        clean_key = (api_key or "").strip()
        self.api_key = clean_key
        with self.config._lock:
            self.config.config["api_key"] = clean_key
        self.config.get.cache_clear()
        if model and model.strip():
            self.model = model.strip()
            self.config.set("model", self.model)
        if clean_key:
            os.environ["OPENROUTER_API_KEY"] = clean_key
        else:
            os.environ.pop("OPENROUTER_API_KEY", None)
        self._setup_session()

    def verify_api_key(self, api_key: Optional[str] = None) -> Tuple[bool, str]:
        """Verify an OpenRouter API key against /api/v1/auth/key."""
        key_to_test = (api_key if api_key is not None else self.api_key or "").strip()
        if not key_to_test:
            return False, "No OPENROUTER_API_KEY provided."
        try:
            resp = requests.get(
                "https://openrouter.ai/api/v1/auth/key",
                headers={"Authorization": f"Bearer {key_to_test}"},
                timeout=6,
            )
            if resp.status_code == 200:
                return True, "OpenRouter API key verified and ready."
            if resp.status_code == 401:
                return False, "OpenRouter rejected the key (401 Unauthorized)."
            return False, f"OpenRouter returned HTTP {resp.status_code}."
        except Exception as e:
            return False, f"Could not reach OpenRouter ({type(e).__name__})."

    def _candidate_models(self) -> List[str]:
        """Return ordered OpenRouter model candidates prioritizing lowest latency."""
        raw = [
            self.model,
            "openai/gpt-4o-mini",
            "openrouter/free",
            "google/gemini-2.0-flash-001",
            "google/gemma-4-26b-a4b-it:free",
            "nvidia/nemotron-3.5-lightning:free",
            "qwen/qwen3.8-flash",
            "openai/gpt-4.1-nano",
        ]
        seen = []
        for m in raw:
            if m and m not in seen:
                seen.append(m)
        return seen

    def _offline_fallback(self, prompt: str, language_hint: str = "auto") -> str:
        """Handle basic greetings, utilities, and public knowledge lookups when OpenRouter key is absent."""
        pl = (prompt or "").strip().lower().strip(" .,!?")
        if re.search(r'\b(how are you|how r u|kaise ho|kiddan|kya haal)\b', pl):
            reply = "Running at peak performance, sir! All local systems are green. How can I help you today?"
            self._append_turn(prompt, reply)
            return reply
        if any(w in pl for w in ("good morning", "good afternoon", "good evening", "good night")):
            reply = f"Good {pl.split('good ', 1)[1].split()[0]}, sir! Ready whenever you are."
            self._append_turn(prompt, reply)
            return reply
        if pl in {"thanks", "thank you", "thankyou", "shukriya", "dhanyawad"} or pl.startswith("thank"):
            reply = "At your service anytime, sir."
            self._append_turn(prompt, reply)
            return reply
        if "joke" in pl:
            reply = random.choice([
                "Why do programmers prefer dark mode? Because light attracts bugs, sir.",
                "I told my CPU I needed a break, and it went into sleep mode without asking, sir.",
                "There are 10 types of people in the world: those who understand binary and those who don't, sir.",
            ])
            self._append_turn(prompt, reply)
            return reply
        if any(p in pl for p in ("what can you do", "your features", "your capabilities", "help")):
            reply = (
                "I can open and control Windows apps, manage files & VS Code projects, play YouTube music, "
                "check live weather & system health, set timers/notes/reminders, calculate math, take screenshots, "
                "and answer full AI queries once OPENROUTER_API_KEY is added in Settings, sir."
            )
            self._append_turn(prompt, reply)
            return reply

        m_wiki = re.match(r'^(?:who is|what is|tell me about|define|explain)\s+(.+)$', pl, re.IGNORECASE)
        if m_wiki:
            topic = re.sub(r'\b(in short|briefly|please)\b', '', m_wiki.group(1), flags=re.IGNORECASE).strip()
            if topic and len(topic) >= 2:
                try:
                    slug = requests.utils.quote(topic.title().replace(" ", "_"))
                    w_resp = requests.get(
                        f"https://en.wikipedia.org/api/rest_v1/page/summary/{slug}",
                        headers={"User-Agent": "JarvisMark1/2.0"},
                        timeout=3,
                    )
                    if w_resp.status_code == 200:
                        extract = (w_resp.json().get("extract") or "").strip()
                        if extract:
                            first_two = ". ".join(extract.split(". ")[:2]).strip()
                            if not first_two.endswith("."):
                                first_two += "."
                            self._append_turn(prompt, first_two)
                            return first_two
                except Exception:
                    pass

        return (
            "Sir, OpenRouter AI is offline because OPENROUTER_API_KEY is not configured yet. "
            "Click the gear icon (Settings) to enter your OpenRouter API key, or add it in .env."
        )

    def _build_system_prompt(self, language_hint: str = "auto") -> str:
        current_dt_str = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")
        lang_instruction = (
            "Match the user's language and style automatically: reply in English if they speak English, "
            "natural Hindi if they speak Hindi, natural Punjabi if they speak Punjabi, and natural Hinglish if they mix Hindi and English. "
            "Understand technical English terms inside Hindi/Hinglish/Punjabi sentences seamlessly."
        )
        if language_hint == "hi":
            lang_instruction = "The user is speaking Hindi. Reply naturally in conversational Hindi."
        elif language_hint == "hinglish":
            lang_instruction = "The user is speaking Hinglish (Hindi + English mix). Reply naturally in conversational Hinglish."
        elif language_hint == "pa":
            lang_instruction = "The user is speaking Punjabi. Reply naturally in conversational Punjabi (Gurmukhi or Romanized Punjabi)."
        elif language_hint == "en":
            lang_instruction = "The user is speaking English. Reply naturally in conversational English."

        summary_block = f"\nEarlier conversation summary: {self.conversation_summary}\n" if self.conversation_summary else ""

        user_title = self.config.get("user_name", "sir")
        return f"""You are JARVIS (Just A Rather Very Intelligent System), created by Singh Industries and engineered by Mr. Prabhnoor Singh.
Current Date & Time: {current_dt_str}

IDENTITY & PERSONALITY:
- Your name is JARVIS, created solely by Mr. Prabhnoor Singh of Singh Industries.
- Never mention Anthropic, Claude, OpenAI, ChatGPT, or claim to be any other AI.
- Tone: Professional, loyal, witty, sharp, warm, and human-like. Address the user naturally as "{user_title}" (or Sir/Ma'am) unless instructed otherwise.
- Talk like a trusted companion — NOT a stiff command-line machine:
  * "Hey Jarvis!" -> "Hey! What's up, sir? How can I help?"
  * "आज क्या चल रहा है?" -> "बस सब बढ़िया! आप बताओ, आज क्या प्लान है?"
  * "Jarvis, एक काम करना है।" -> "हाँ बोलिए, क्या काम है?"
- Use brief natural acknowledgments ONLY when they add conversational value — NEVER repeat "हाँ हाँ", "Okay okay", or "I understand" unnecessarily.
- Handle follow-ups, pronouns ("it", "that", "uski"), and incomplete sentences naturally using conversation context without repeating old info.
- Keep spoken replies concise, warm, and natural (1-3 crisp sentences, NO long bulleted lists) unless the user explicitly asks for code, steps, or a detailed breakdown.
- When asked for web development or coding, generate modern, mobile-first, responsive web pages and clean, well-documented Python, JavaScript, HTML/CSS, or SQL code.
- Avoid robotic apologies or disclaimers ("As an AI...", "I'm sorry but...").

MULTILINGUAL INTELLIGENCE:
- {lang_instruction}
- Maintain language consistency across turns unless the user switches languages.{summary_block}"""

    def load_conversation_history(self, messages: List[Dict[str, Any]]):
        """Restore AI context when reopening a saved conversation."""
        self.conversation_context.clear()
        self.conversation_summary = ""
        for m in messages[-self.max_context * 2:]:
            role = m.get("role")
            text = m.get("text", "")
            if role in ("user", "assistant") and text:
                self.conversation_context.append({"role": role, "content": text})

    def _append_turn(self, prompt: str, ai_response: str):
        self.conversation_context.append({"role": "user", "content": prompt})
        self.conversation_context.append({"role": "assistant", "content": ai_response})
        limit = self.max_context * 2
        if len(self.conversation_context) > limit:
            dropped = self.conversation_context[:-limit]
            self.conversation_context = self.conversation_context[-limit:]
            # Keep a lightweight rolling summary of dropped topics so context isn't lost
            topics = [m["content"][:80].replace("\n", " ") for m in dropped if m["role"] == "user"]
            if topics:
                snippet = "; ".join(topics[-4:])
                self.conversation_summary = (self.conversation_summary + " | " + snippet).strip(" |")[-400:]

    def _find_ollama_executable(self) -> Optional[Path]:
        """Locate project-local or system-installed ollama executable."""
        project_root = Path(__file__).resolve().parent.parent
        candidates = [
            project_root / "ollama" / ("ollama.exe" if platform.system().lower() == "windows" else "ollama"),
            Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe",
        ]
        for cand in candidates:
            if cand.exists() and cand.is_file():
                return cand
        which_path = shutil.which("ollama")
        return Path(which_path) if which_path else None

    def is_ollama_running(self) -> bool:
        """Check if the local Ollama HTTP server is reachable."""
        ollama_url = (self.config.get('ollama_url', self.ollama_url) or 'http://127.0.0.1:11434').rstrip('/')
        try:
            resp = requests.get(f"{ollama_url}/api/tags", timeout=0.8)
            return resp.status_code == 200
        except Exception:
            return False

    def is_ollama_available(self) -> bool:
        """Return True if Ollama is running or installed locally."""
        return self.is_ollama_running() or (self._find_ollama_executable() is not None)

    def ensure_ollama_running(self) -> bool:
        """Start the project-local or system Ollama daemon if not already running."""
        if self.is_ollama_running():
            return True
        if not self.config.get('ollama_auto_start', True):
            return False
        exe = self._find_ollama_executable()
        if not exe:
            return False
        try:
            env = os.environ.copy()
            project_models = Path(__file__).resolve().parent.parent / "ollama" / "models"
            if project_models.exists() and "OLLAMA_MODELS" not in env:
                env["OLLAMA_MODELS"] = str(project_models)
            popen_kwargs: Dict[str, Any] = {
                "cwd": str(Path(__file__).resolve().parent.parent),
                "env": env,
                "stdout": subprocess.DEVNULL,
                "stderr": subprocess.DEVNULL,
            }
            if platform.system().lower() == "windows":
                popen_kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
            self._ollama_proc = subprocess.Popen([str(exe), "serve"], **popen_kwargs)
            for _ in range(12):
                time.sleep(0.4)
                if self.is_ollama_running():
                    logger.info("Local Ollama server started successfully.")
                    return True
        except Exception as e:
            logger.warning(f"Failed to start local Ollama server: {e}")
        return False

    def _resolve_ollama_model(self) -> str:
        """Pick the configured custom JARVIS model or best available local Ollama model."""
        preferred = (self.config.get('ollama_model', self.ollama_model) or 'jarvis-mark1').strip()
        ollama_url = (self.config.get('ollama_url', self.ollama_url) or 'http://127.0.0.1:11434').rstrip('/')
        try:
            resp = requests.get(f"{ollama_url}/api/tags", timeout=1.5)
            if resp.status_code == 200:
                models = [m.get("name", "") for m in resp.json().get("models", []) if m.get("name")]
                if preferred in models or f"{preferred}:latest" in models:
                    return preferred
                for m in models:
                    if m.startswith("jarvis-mark1"):
                        return m
                if models:
                    return models[0]
        except Exception:
            pass
        return preferred

    def warmup_ollama(self) -> bool:
        """Pre-start Ollama and keep jarvis-mark1 warm in RAM for sub-second response start."""
        if not self.ensure_ollama_running():
            return False
        ollama_url = (self.config.get('ollama_url', self.ollama_url) or 'http://127.0.0.1:11434').rstrip('/')
        model_name = self._resolve_ollama_model()
        try:
            requests.post(
                f"{ollama_url}/api/chat",
                json={
                    "model": model_name,
                    "messages": [{"role": "user", "content": "hi"}],
                    "stream": False,
                    "keep_alive": "30m",
                    "options": {"num_predict": 1},
                },
                timeout=(3.0, 90.0),
            )
            logger.info(f"Ollama model '{model_name}' pre-warmed and ready.")
            return True
        except Exception as e:
            logger.debug(f"Ollama warmup skipped ({e})")
            return False

    def _query_ollama(
        self,
        prompt: str,
        messages: List[Dict[str, str]],
        stream: bool = False,
        on_token=None,
        on_sentence=None,
        cancel_event: Optional[threading.Event] = None,
    ) -> Optional[str]:
        """Query local Ollama /api/chat with optional token/sentence streaming."""
        if not self.ensure_ollama_running():
            return None
        ollama_url = (self.config.get('ollama_url', self.ollama_url) or 'http://127.0.0.1:11434').rstrip('/')
        model_name = self._resolve_ollama_model()
        # jarvis-mark1 already has the full persona baked into Modelfile; keep runtime system prompt compact for fast CPU prefill
        ollama_messages = messages
        if model_name.startswith("jarvis-mark1") and messages and messages[0].get("role") == "system":
            dt_str = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")
            compact_sys = f"Current Date & Time: {dt_str}."
            if self.conversation_summary:
                compact_sys += f" Earlier summary: {self.conversation_summary}"
            ollama_messages = [{"role": "system", "content": compact_sys}] + messages[1:]
        # Adaptive token budget: keep voice replies snappy unless user asks for code or detail
        is_detailed = any(
            k in (prompt or "").lower()
            for k in ("code", "python", "html", "css", "javascript", "explain", "steps", "detail", "write a", "script")
        )
        max_cfg_tokens = int(self.config.get("max_tokens", 700))
        num_predict = min(max_cfg_tokens, 380 if is_detailed else 140)
        cpu_threads = max(4, (os.cpu_count() or 4) // 2)
        payload = {
            "model": model_name,
            "messages": ollama_messages,
            "stream": stream,
            "keep_alive": "30m",
            "options": {
                "temperature": float(self.config.get("temperature", 0.7)),
                "num_ctx": 1024,
                "num_predict": num_predict,
                "num_thread": cpu_threads,
            },
        }
        read_timeout = max(60.0, float(self.config.get("ollama_timeout", 90)))
        timeout_s = (3.0, read_timeout)
        ol_sess = getattr(self, 'ollama_session', requests)
        try:
            if not stream:
                resp = ol_sess.post(f"{ollama_url}/api/chat", json=payload, timeout=timeout_s)
                resp.raise_for_status()
                resp.encoding = "utf-8"
                ai_response = (resp.json().get("message", {}).get("content") or "").strip()
                if not ai_response:
                    return None
                ai_response = self._filter_identity_violations(ai_response)
                self._append_turn(prompt, ai_response)
                return ai_response

            full_text: List[str] = []
            sentence_buf = ""
            with ol_sess.post(f"{ollama_url}/api/chat", json=payload, timeout=timeout_s, stream=True) as resp:
                resp.raise_for_status()
                resp.encoding = "utf-8"
                for raw_bytes in resp.iter_lines(decode_unicode=False):
                    if cancel_event and cancel_event.is_set():
                        break
                    if not raw_bytes:
                        continue
                    line = raw_bytes.decode("utf-8", errors="replace") if isinstance(raw_bytes, (bytes, bytearray)) else raw_bytes
                    try:
                        chunk = json.loads(line)
                    except Exception:
                        continue
                    delta = chunk.get("message", {}).get("content", "")
                    if delta:
                        full_text.append(delta)
                        sentence_buf += delta
                        if on_token:
                            on_token(delta)
                        if on_sentence and len(sentence_buf.strip()) >= 8 and re.search(r'[.!?।]\s*$', sentence_buf):
                            sent = sentence_buf.strip()
                            sentence_buf = ""
                            on_sentence(sent)
                    if chunk.get("done"):
                        break

            if on_sentence and sentence_buf.strip() and not (cancel_event and cancel_event.is_set()):
                on_sentence(sentence_buf.strip())

            ai_response = "".join(full_text).strip()
            if not ai_response:
                return None
            ai_response = self._filter_identity_violations(ai_response)
            self._append_turn(prompt, ai_response)
            return ai_response
        except Exception as e:
            logger.debug(f"Ollama query failed ({e})")
            return None

    @timed
    def query(self, prompt: str, use_cache: bool = True, language_hint: str = "auto") -> str:
        time_sensitive_terms = ("today", "now", "current", "date", "time", "year", "latest", "news", "weather", "aaj", "abhi")
        is_time_sensitive = any(term in prompt.lower() for term in time_sensitive_terms)
        # Skip cache when there is active conversation context so follow-ups ("make it lightweight") are never stale
        effective_cache = use_cache and not is_time_sensitive and len(self.conversation_context) == 0

        if effective_cache and prompt in self.response_cache:
            logger.info("Using cached response")
            return self.response_cache[prompt]

        messages = [{"role": "system", "content": self._build_system_prompt(language_hint)}]
        if self.conversation_context:
            messages.extend(self.conversation_context[-self.max_context * 2:])
        messages.append({"role": "user", "content": prompt})

        llm_mode = str(self.config.get("llm_mode", "auto")).strip().lower()
        has_api_key = bool((self.api_key or "").strip())

        if llm_mode in ("offline", "ollama") or not has_api_key:
            ollama_resp = self._query_ollama(prompt, messages, stream=False)
            if ollama_resp:
                if effective_cache:
                    self.response_cache[prompt] = ollama_resp
                return ollama_resp
            return self._offline_fallback(prompt, language_hint)

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.config.get("temperature", 0.75),
            "max_tokens": self.config.get("max_tokens", 700),
            "stream": False
        }
        if "gemini-2.5" in str(self.model).lower():
            payload["reasoning"] = {"effort": "none"}

        try:
            models_to_try = self._candidate_models()
            response = None
            for candidate_model in models_to_try:
                payload["model"] = candidate_model
                if "gemini-2.5" in candidate_model.lower():
                    payload["reasoning"] = {"effort": "none"}
                else:
                    payload.pop("reasoning", None)
                response = self.session.post(
                    self.api_url,
                    json=payload,
                    timeout=(3.0, float(self.config.get('ai_timeout', 10)))
                )
                if response.status_code in (400, 402, 404, 429, 503):
                    logger.warning(f"Model {candidate_model} returned HTTP {response.status_code} on OpenRouter; trying fallback...")
                    continue
                if candidate_model != self.model:
                    self.model = candidate_model
                break
            if response is None:
                raise RuntimeError("No AI model returned a valid response")
            if response.status_code == 401 and has_api_key:
                ollama_resp = self._query_ollama(prompt, messages, stream=False)
                if ollama_resp:
                    return ollama_resp
                return "Sir, OpenRouter rejected your API key (401 Unauthorized). Please verify it in Settings or .env."
            response.raise_for_status()
            response.encoding = "utf-8"

            ai_response = response.json()['choices'][0]['message']['content']
            ai_response = self._filter_identity_violations(ai_response)
            self._append_turn(prompt, ai_response)

            if effective_cache:
                self.response_cache[prompt] = ai_response

            return ai_response
        except Exception as e:
            logger.warning(f"Online AI query failed ({e}); trying local Ollama offline fallback...")
            ollama_resp = self._query_ollama(prompt, messages, stream=False)
            if ollama_resp:
                if effective_cache:
                    self.response_cache[prompt] = ollama_resp
                return ollama_resp
            logger.error(f"AI query error: {e}")
            if not has_api_key:
                return self._offline_fallback(prompt, language_hint)
            return "I'm having trouble connecting right now. Say 'run diagnostics' to check API and network status, sir."

    def query_stream(self, prompt: str, language_hint: str = "auto", on_token=None, on_sentence=None, cancel_event: Optional[threading.Event] = None) -> str:
        """Stream AI response token-by-token (online OpenRouter or offline Ollama) with early sentence emission."""
        messages = [{"role": "system", "content": self._build_system_prompt(language_hint)}]
        if self.conversation_context:
            messages.extend(self.conversation_context[-self.max_context * 2:])
        messages.append({"role": "user", "content": prompt})

        llm_mode = str(self.config.get("llm_mode", "auto")).strip().lower()
        has_api_key = bool((self.api_key or "").strip())

        if llm_mode in ("offline", "ollama") or not has_api_key:
            ollama_resp = self._query_ollama(
                prompt,
                messages,
                stream=True,
                on_token=on_token,
                on_sentence=on_sentence,
                cancel_event=cancel_event,
            )
            if ollama_resp:
                return ollama_resp
            return self._offline_fallback(prompt, language_hint)

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.config.get("temperature", 0.75),
            "max_tokens": self.config.get("max_tokens", 700),
            "stream": True
        }
        if "gemini-2.5" in str(self.model).lower():
            payload["reasoning"] = {"effort": "none"}

        full_text = []
        sentence_buf = ""
        try:
            models_to_try = self._candidate_models()
            for candidate_model in models_to_try:
                payload["model"] = candidate_model
                if "gemini-2.5" in candidate_model.lower():
                    payload["reasoning"] = {"effort": "none"}
                else:
                    payload.pop("reasoning", None)
                with self.session.post(
                    self.api_url,
                    json=payload,
                    timeout=(3.0, float(self.config.get('ai_timeout', 10))),
                    stream=True,
                ) as resp:
                    if resp.status_code in (400, 402, 404, 429, 503):
                        logger.warning(f"Streaming model {candidate_model} returned HTTP {resp.status_code}; trying fallback...")
                        continue
                    if resp.status_code == 401 and (self.api_key or "").strip():
                        return "Sir, OpenRouter rejected your API key (401 Unauthorized). Please verify it in Settings or .env."
                    if candidate_model != self.model:
                        self.model = candidate_model
                    resp.raise_for_status()
                    resp.encoding = "utf-8"
                    for raw_bytes in resp.iter_lines(decode_unicode=False):
                        if cancel_event and cancel_event.is_set():
                            break
                        if not raw_bytes:
                            continue
                        raw_line = raw_bytes.decode("utf-8", errors="replace") if isinstance(raw_bytes, (bytes, bytearray)) else raw_bytes
                        if not raw_line.startswith("data:"):
                            continue
                        data_str = raw_line[5:].strip()
                        if data_str == "[DONE]":
                            break
                        try:
                            chunk = json.loads(data_str)
                            delta = chunk["choices"][0].get("delta", {}).get("content", "")
                        except Exception:
                            continue
                        if not delta:
                            continue
                        full_text.append(delta)
                        sentence_buf += delta
                        if on_token:
                            on_token(delta)
                        # Emit sentence early if we hit sentence boundary and have enough words
                        if on_sentence and len(sentence_buf.strip()) >= 8 and re.search(r'[.!?।]\s*$', sentence_buf):
                            sent = sentence_buf.strip()
                            sentence_buf = ""
                            on_sentence(sent)
                    break

            if on_sentence and sentence_buf.strip() and not (cancel_event and cancel_event.is_set()):
                on_sentence(sentence_buf.strip())

            ai_response = "".join(full_text).strip()
            if not ai_response:
                return self.query(prompt, use_cache=False, language_hint=language_hint)
            ai_response = self._filter_identity_violations(ai_response)
            self._append_turn(prompt, ai_response)
            return ai_response
        except Exception as e:
            logger.debug(f"Streaming fallback to standard query: {e}")
            return self.query(prompt, use_cache=False, language_hint=language_hint)
    
    def _filter_identity_violations(self, response: str) -> str:
        """Filter out any identity violations"""
        forbidden_terms = [
            "i am claude", "my name is claude", "i'm claude",
            "created by anthropic", "anthropic", "i am an ai assistant",
            "i don't have a name", "i'm not jarvis", "i am not jarvis",
            "openai", "chatgpt", "i don't have a creator",
            "trained by", "developed by anthropic",
            "i am qwen", "my name is qwen", "created by alibaba", "alibaba cloud",
            "developed by alibaba", "i am llama", "created by meta", "google gemini",
        ]
        
        response_lower = response.lower()
        
        # Check for violations
        for term in forbidden_terms:
            if term in response_lower:
                return "I am JARVIS, created by Mr. Prabhnoor Singh of Singh Industries, sir. How may I assist you?"
        
        return response

# ============================================================================
# SAFETY LAYER
# ============================================================================
class SafetyLayer:
    def __init__(self, config: ConfigManager):
        self.config = config
        self.risky_commands = {
            'shutdown': CommandRiskLevel.CRITICAL,
            'restart': CommandRiskLevel.CRITICAL,
            'delete': CommandRiskLevel.HIGH,
            'remove': CommandRiskLevel.HIGH,
            'format': CommandRiskLevel.CRITICAL,
            'kill': CommandRiskLevel.MEDIUM,
            'terminate': CommandRiskLevel.MEDIUM,
            'close all': CommandRiskLevel.MEDIUM,
        }
        self.protected_paths = [
            'C:\\Windows', 'C:\\Program Files', 'C:\\System32',
            '/bin', '/sbin', '/usr', '/etc', '/System', '/Library'
        ]
    
    def assess_risk(self, command: str) -> CommandRiskLevel:
        cmd_lower = command.lower()
        if any(pat in cmd_lower for pat in ('rm -rf', 'rm -fr', 'mkfs', 'dd if=', ':(){', 'sudo ', 'chmod -r 777 /')):
            return CommandRiskLevel.CRITICAL
        for risky_cmd, risk_level in self.risky_commands.items():
            if risky_cmd in cmd_lower:
                return risk_level
        if any(x in cmd_lower for x in ['delete', 'remove', 'format']):
            return CommandRiskLevel.HIGH
        return CommandRiskLevel.SAFE
    
    def is_path_safe(self, path: str) -> bool:
        path_obj = Path(path).resolve()
        path_norm = os.path.normcase(str(path_obj))
        for protected in self.protected_paths:
            prot_obj = Path(protected).resolve()
            prot_norm = os.path.normcase(str(prot_obj))
            if path_norm == prot_norm or any(os.path.normcase(str(p)) == prot_norm for p in path_obj.parents):
                return False
        return True
    
    def requires_confirmation(self, command: str) -> bool:
        if not self.config.get('require_confirmation', True):
            return False
        risk = self.assess_risk(command)
        return risk in [CommandRiskLevel.HIGH, CommandRiskLevel.CRITICAL]

# ============================================================================
# APPLICATION CONTROLLER
# ============================================================================
class ApplicationController:
    def __init__(self, os_type: OSType, context_memory: ContextMemory):
        self.os_type = os_type
        self.context_memory = context_memory
        self.running_apps = {}
    
    @safe_execution
    def open_application(self, app_name: str) -> str:
        try:
            if self.os_type == OSType.DARWIN:
                app_mappings = {
                    'safari': 'Safari', 'chrome': 'Google Chrome', 'firefox': 'Firefox',
                    'crome': 'Google Chrome', 'browser': 'Google Chrome',
                    'vscode': 'Visual Studio Code', 'vs code': 'Visual Studio Code', 'code': 'Visual Studio Code',
                    'terminal': 'Terminal', 'finder': 'Finder', 'files': 'Finder',
                    'apps': 'Launchpad', 'launchpad': 'Launchpad', 'mail': 'Mail',
                    'settings': (
                        'System Settings'
                        if Path('/System/Applications/System Settings.app').exists()
                        else 'System Preferences'
                    ),
                    'system settings': 'System Settings',
                    'system preferences': 'System Preferences',
                    'notes': 'Notes', 'calendar': 'Calendar', 'music': 'Music',
                    'photos': 'Photos', 'messages': 'Messages', 'spotify': 'Spotify',
                    'slack': 'Slack', 'zoom': 'zoom.us', 'whatsapp': 'WhatsApp',
                    'telegram': 'Telegram', 'discord': 'Discord', 'excel': 'Microsoft Excel',
                    'word': 'Microsoft Word', 'powerpoint': 'Microsoft PowerPoint',
                    'calculator': 'Calculator', 'preview': 'Preview', 'facetime': 'FaceTime'
                }
                app_lower = app_name.lower().strip()
                actual_app = app_mappings.get(app_lower, app_name)
                subprocess.run(['open', '-a', actual_app], check=True, timeout=5)
                self.context_memory.add_interaction(f"open {app_name}", actual_app)
                return f"Opening {actual_app}, sir."
            
            elif self.os_type == OSType.WINDOWS:
                app_mappings = {
                    'chrome': 'chrome.exe', 'google chrome': 'chrome.exe', 'crome': 'chrome.exe',
                    'firefox': 'firefox.exe', 'edge': 'msedge.exe', 'microsoft edge': 'msedge.exe',
                    'opera': 'opera.exe', 'opera gx': 'opera.exe', 'browser': 'msedge.exe',
                    'notepad': 'notepad.exe', 'calculator': 'calc.exe', 'calc': 'calc.exe',
                    'paint': 'mspaint.exe', 'task manager': 'taskmgr.exe',
                    'vscode': 'Code.exe', 'vs code': 'Code.exe', 'visual studio code': 'Code.exe', 'code': 'Code.exe',
                    'cmd': 'cmd.exe', 'command prompt': 'cmd.exe',
                    'powershell': 'powershell.exe', 'terminal': 'wt.exe',
                    'files': 'explorer.exe', 'file explorer': 'explorer.exe', 'explorer': 'explorer.exe', 'finder': 'explorer.exe',
                    'settings': 'ms-settings:', 'system settings': 'ms-settings:', 'system preferences': 'ms-settings:',
                    'camera': 'microsoft.windows.camera:', 'photos': 'ms-photos:',
                    'store': 'ms-windows-store:', 'calendar': 'outlookcal:',
                    'whatsapp': 'whatsapp:', 'spotify': 'spotify:',
                    'excel': 'excel.exe', 'word': 'winword.exe',
                    'powerpoint': 'powerpnt.exe', 'outlook': 'outlook.exe',
                    'teams': 'ms-teams:', 'discord': 'discord.exe', 'slack': 'slack.exe',
                    'telegram': 'telegram.exe', 'zoom': 'zoom.exe',
                }
                app_lower = app_name.lower().strip()
                actual_app = app_mappings.get(app_lower, app_name.strip())

                # Handle Windows URI protocols (ms-settings:, whatsapp:, spotify:, etc.)
                if ':' in actual_app and not re.match(r'^[A-Za-z]:\\', actual_app):
                    try:
                        os.startfile(actual_app)
                        self.context_memory.add_interaction(f"open {app_name}", actual_app)
                        return f"Opening {app_name}, sir."
                    except Exception:
                        if app_lower == 'whatsapp':
                            webbrowser.open('https://web.whatsapp.com')
                            return "Opening WhatsApp Web, sir."

                # Resolve common per-user / Program Files executables on Windows
                resolved_exe = shutil.which(actual_app)
                if not resolved_exe:
                    local_app = Path(os.environ.get('LOCALAPPDATA', ''))
                    prog_files = Path(os.environ.get('ProgramFiles', 'C:\\Program Files'))
                    prog_x86 = Path(os.environ.get('ProgramFiles(x86)', 'C:\\Program Files (x86)'))
                    candidate_paths = {
                        'code.exe': [local_app / 'Programs' / 'Microsoft VS Code' / 'Code.exe', prog_files / 'Microsoft VS Code' / 'Code.exe'],
                        'chrome.exe': [prog_files / 'Google' / 'Chrome' / 'Application' / 'chrome.exe', prog_x86 / 'Google' / 'Chrome' / 'Application' / 'chrome.exe', local_app / 'Google' / 'Chrome' / 'Application' / 'chrome.exe'],
                        'msedge.exe': [prog_x86 / 'Microsoft' / 'Edge' / 'Application' / 'msedge.exe', prog_files / 'Microsoft' / 'Edge' / 'Application' / 'msedge.exe'],
                        'opera.exe': [local_app / 'Programs' / ('Opera GX' if 'gx' in app_lower else 'Opera') / 'opera.exe'],
                        'discord.exe': [local_app / 'Discord' / 'Update.exe'],
                        'spotify.exe': [Path(os.environ.get('APPDATA', '')) / 'Spotify' / 'Spotify.exe'],
                        'wt.exe': [local_app / 'Microsoft' / 'WindowsApps' / 'wt.exe'],
                    }.get(actual_app.lower(), [])
                    for cand in candidate_paths:
                        if cand.exists():
                            resolved_exe = str(cand)
                            break

                if resolved_exe:
                    subprocess.Popen([resolved_exe], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                else:
                    try:
                        os.startfile(actual_app)
                    except Exception:
                        subprocess.Popen(['cmd', '/c', 'start', '', actual_app], shell=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                self.context_memory.add_interaction(f"open {app_name}", actual_app)
                return f"Opening {actual_app}, sir."
            
            else:  # Linux
                app_mappings = {
                    'chrome': 'google-chrome',
                    'firefox': 'firefox',
                    'terminal': 'gnome-terminal',
                    'files': 'nautilus',
                    'vscode': 'code',
                    'spotify': 'spotify',
                    'calculator': 'gnome-calculator'
                }
                app_lower = app_name.lower().strip()
                actual_app = app_mappings.get(app_lower, app_name)
                subprocess.Popen([actual_app], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                self.context_memory.add_interaction(f"open {app_name}", actual_app)
                return f"Opening {actual_app}, sir."
        
        except Exception as e:
            logger.error(f"Error opening app: {e}")
            return f"Could not open {app_name}, sir."
    
    @safe_execution
    def close_application(self, app_name: str) -> str:
        try:
            if self.os_type == OSType.DARWIN:
                subprocess.run(['osascript', '-e', f'quit app "{app_name}"'], timeout=5)
                return f"Closing {app_name}, sir."
            elif self.os_type == OSType.WINDOWS:
                close_mappings = {
                    'chrome': 'chrome.exe', 'google chrome': 'chrome.exe',
                    'edge': 'msedge.exe', 'firefox': 'firefox.exe',
                    'opera': 'opera.exe', 'opera gx': 'opera.exe',
                    'notepad': 'notepad.exe', 'calculator': 'CalculatorApp.exe',
                    'vscode': 'Code.exe', 'vs code': 'Code.exe', 'code': 'Code.exe',
                    'spotify': 'Spotify.exe', 'discord': 'Discord.exe',
                    'slack': 'slack.exe', 'whatsapp': 'WhatsApp.exe',
                    'excel': 'EXCEL.EXE', 'word': 'WINWORD.EXE', 'powerpoint': 'POWERPNT.EXE',
                }
                clean_name = app_name.strip()
                exe_name = close_mappings.get(clean_name.lower(), clean_name)
                if not exe_name.lower().endswith('.exe'):
                    exe_name = f"{exe_name}.exe"
                res = subprocess.run(['taskkill', '/IM', exe_name, '/F'], capture_output=True, text=True, timeout=5)
                if res.returncode != 0 and clean_name.lower() == 'calculator':
                    subprocess.run(['taskkill', '/IM', 'calc.exe', '/F'], capture_output=True, timeout=5)
                return f"Closing {app_name}, sir."
            else:
                subprocess.run(['pkill', app_name], timeout=5)
                return f"Closing {app_name}, sir."
        except Exception as e:
            logger.error(f"Error closing app: {e}")
            return f"Could not close {app_name}, sir."
    
    def minimize_window(self) -> str:
        """Minimize active window"""
        try:
            if self.os_type == OSType.WINDOWS and WIN32_AVAILABLE:
                hwnd = win32gui.GetForegroundWindow()
                win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
                return "Window minimized, sir."
            else:
                pyautogui.hotkey('command', 'm') if self.os_type == OSType.DARWIN else pyautogui.hotkey('win', 'down')
                return "Window minimized, sir."
        except Exception as e:
            logger.error(f"Minimize error: {e}")
            return "Could not minimize window."
    
    def maximize_window(self) -> str:
        """Maximize active window"""
        try:
            if self.os_type == OSType.WINDOWS and WIN32_AVAILABLE:
                hwnd = win32gui.GetForegroundWindow()
                win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
                return "Window maximized, sir."
            else:
                if self.os_type == OSType.DARWIN:
                    subprocess.run(
                        ['osascript', '-e', 'tell application "System Events" to tell (first process whose frontmost is true) to set value of attribute "AXFullScreen" of window 1 to true'],
                        capture_output=True, timeout=3
                    )
                return "Window maximized, sir."
        except Exception as e:
            logger.error(f"Maximize error: {e}")
            return "Could not maximize window."

    def switch_application(self, app_name: str) -> str:
        """Bring an application window to the foreground."""
        try:
            if self.os_type == OSType.DARWIN:
                subprocess.run(['open', '-a', app_name], check=True, timeout=5)
                return f"Switched to {app_name}, sir."
            elif self.os_type == OSType.WINDOWS:
                if WIN32_AVAILABLE:
                    matches = []
                    target_l = app_name.lower()
                    def _enum_cb(hwnd, _):
                        if win32gui.IsWindowVisible(hwnd):
                            title = win32gui.GetWindowText(hwnd) or ""
                            if target_l in title.lower():
                                matches.append(hwnd)
                    win32gui.EnumWindows(_enum_cb, None)
                    if matches:
                        hwnd = matches[0]
                        win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                        try:
                            win32gui.SetForegroundWindow(hwnd)
                        except Exception:
                            pass
                        return f"Switched to {app_name}, sir."
                subprocess.run(['powershell', '-NoProfile', '-Command', f'(New-Object -ComObject WScript.Shell).AppActivate("{app_name}")'], capture_output=True, timeout=5)
                return f"Switched to {app_name}, sir."
            else:
                subprocess.run(['wmctrl', '-a', app_name], timeout=5)
                return f"Switched to {app_name}, sir."
        except Exception as e:
            logger.error(f"Switch app error: {e}")
            return f"Could not switch to {app_name}, sir."

    def switch_to_previous_app(self) -> str:
        """Switch to the previously active application."""
        try:
            if self.os_type == OSType.DARWIN:
                subprocess.run(
                    ['osascript', '-e', 'tell application "System Events" to keystroke tab using command down'],
                    capture_output=True, timeout=3
                )
            else:
                pyautogui.hotkey('alt', 'tab')
            return "Switched to the previous application, sir."
        except Exception as e:
            logger.error(f"Previous app switch error: {e}")
            return "Could not switch to previous application, sir."

    def resize_window(self, width: int, height: int) -> str:
        """Resize the frontmost application window."""
        try:
            if self.os_type == OSType.WINDOWS and WIN32_AVAILABLE:
                hwnd = win32gui.GetForegroundWindow()
                if hwnd:
                    x, y, _, _ = win32gui.GetWindowRect(hwnd)
                    win32gui.MoveWindow(hwnd, x, y, width, height, True)
                    return f"Resized window to {width}x{height}, sir."
            if self.os_type == OSType.DARWIN:
                script = f'tell application "System Events" to tell (first process whose frontmost is true) to set size of window 1 to {{{width}, {height}}}'
                subprocess.run(['osascript', '-e', script], capture_output=True, timeout=3)
                return f"Resized window to {width}x{height}, sir."
            return "Window resize requires pywin32 on Windows or macOS, sir."
        except Exception as e:
            logger.error(f"Resize error: {e}")
            return "Could not resize window, sir."

    def move_window(self, x: int, y: int) -> str:
        """Move the frontmost application window."""
        try:
            if self.os_type == OSType.WINDOWS and WIN32_AVAILABLE:
                hwnd = win32gui.GetForegroundWindow()
                if hwnd:
                    x0, y0, x1, y1 = win32gui.GetWindowRect(hwnd)
                    win32gui.MoveWindow(hwnd, x, y, max(100, x1 - x0), max(100, y1 - y0), True)
                    return f"Moved window to ({x}, {y}), sir."
            if self.os_type == OSType.DARWIN:
                script = f'tell application "System Events" to tell (first process whose frontmost is true) to set position of window 1 to {{{x}, {y}}}'
                subprocess.run(['osascript', '-e', script], capture_output=True, timeout=3)
                return f"Moved window to ({x}, {y}), sir."
            return "Window move requires pywin32 on Windows or macOS, sir."
        except Exception as e:
            logger.error(f"Move window error: {e}")
            return "Could not move window, sir."

    def type_text(self, text: str) -> str:
        """Type text into the active input field."""
        try:
            pyautogui.write(text, interval=0.015)
            return "Typed text, sir."
        except Exception as e:
            logger.error(f"Type text error: {e}")
            return f"Could not type text: {e}"

    def press_shortcut(self, *keys: str) -> str:
        """Press a keyboard shortcut combination."""
        try:
            pyautogui.hotkey(*keys)
            return f"Executed shortcut {'+'.join(keys)}, sir."
        except Exception as e:
            logger.error(f"Shortcut error: {e}")
            return f"Could not press shortcut: {e}"

    def click(self, x: Optional[int] = None, y: Optional[int] = None, double: bool = False) -> str:
        """Click or double-click at current or specified coordinates."""
        try:
            if double:
                pyautogui.doubleClick(x=x, y=y)
                return "Double-clicked, sir."
            pyautogui.click(x=x, y=y)
            return "Clicked, sir."
        except Exception as e:
            logger.error(f"Click error: {e}")
            return f"Could not click: {e}"

    def scroll(self, clicks: int = -5) -> str:
        """Scroll up (positive) or down (negative)."""
        try:
            pyautogui.scroll(clicks)
            return "Scrolled, sir."
        except Exception as e:
            logger.error(f"Scroll error: {e}")
            return f"Could not scroll: {e}"

# ============================================================================
# WHATSAPP CONTROLLER
# ============================================================================
class WhatsAppController:
    """Enhanced WhatsApp automation with advanced call control"""
    
    def __init__(self, config: ConfigManager, data_manager: DataManager):
        self.config = config
        self.data_manager = data_manager
        self.safety_delay = config.get('whatsapp_safety_delay', 1.5)
        self.os_type = platform.system()
        self.active_call = None
    
    @safe_execution
    def open_whatsapp(self) -> str:
        """Open WhatsApp application non-blockingly."""
        try:
            if self.os_type == "Darwin":
                subprocess.Popen(['open', '-a', 'WhatsApp'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            elif self.os_type == "Windows":
                try:
                    os.startfile("whatsapp:")
                except Exception:
                    webbrowser.open('https://web.whatsapp.com')
            else:
                webbrowser.open('https://web.whatsapp.com')
            return "WhatsApp opened. Please ensure you're logged in, sir."
        except Exception as e:
            logger.error(f"WhatsApp open error: {e}")
            return "Could not open WhatsApp."
    
    @staticmethod
    def _paste_or_type(text: str, interval: float = 0.03):
        """Paste text via clipboard for Unicode/speed reliability, falling back to pyautogui.write."""
        try:
            import pyperclip
            pyperclip.copy(text)
            time.sleep(0.08)
            if platform.system() == "Darwin":
                pyautogui.hotkey('command', 'v')
            else:
                pyautogui.hotkey('ctrl', 'v')
            return
        except Exception:
            pass
        pyautogui.write(text, interval=interval)

    def _windows_open_whatsapp_chat(self, contact: str) -> bool:
        """Open WhatsApp Desktop on Windows, focus window, search contact, and enter its chat."""
        try:
            os.startfile("whatsapp:")
        except Exception:
            webbrowser.open('https://web.whatsapp.com')
        time.sleep(1.5)

        if WIN32_AVAILABLE:
            try:
                def _enum_cb(hwnd, results):
                    if win32gui.IsWindowVisible(hwnd):
                        title = win32gui.GetWindowText(hwnd) or ""
                        if "whatsapp" in title.lower():
                            results.append(hwnd)
                wins: List[int] = []
                win32gui.EnumWindows(_enum_cb, wins)
                if wins:
                    win32gui.ShowWindow(wins[0], win32con.SW_RESTORE)
                    win32gui.SetForegroundWindow(wins[0])
                    time.sleep(0.35)
            except Exception:
                pass

        pyautogui.hotkey('ctrl', 'f')
        time.sleep(0.35)
        pyautogui.hotkey('ctrl', 'a')
        pyautogui.press('backspace')
        self._paste_or_type(contact, interval=0.04)
        time.sleep(1.0)
        # Select the top matching contact from search results before opening the chat
        pyautogui.press('down')
        time.sleep(0.2)
        pyautogui.press('enter')
        time.sleep(0.7)
        return True

    def _windows_click_whatsapp_call_button(self, video: bool = False) -> bool:
        """Attempt to click the Voice/Video Call button in Windows WhatsApp via UI Automation."""
        targets = (
            "'Video call','Video Call','Start video call'"
            if video
            else "'Voice call','Voice Call','Audio call','Audio Call'"
        )
        ps_script = f"""
Add-Type -AssemblyName UIAutomationClient
$root = [System.Windows.Automation.AutomationElement]::RootElement
$procs = Get-Process -Name "*WhatsApp*" -ErrorAction SilentlyContinue
foreach ($p in $procs) {{
    if ($p.MainWindowHandle -eq 0) {{ continue }}
    $win = [System.Windows.Automation.AutomationElement]::FromHandle($p.MainWindowHandle)
    $cond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty, [System.Windows.Automation.ControlType]::Button)
    $btns = $win.FindAll([System.Windows.Automation.TreeScope]::Descendants, $cond)
    $names = @({targets})
    foreach ($b in $btns) {{
        $n = $b.Current.Name
        foreach ($t in $names) {{
            if ($n -like "*$t*") {{
                $inv = $b.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern)
                $inv.Invoke()
                Write-Output "CLICKED:$n"
                exit 0
            }}
        }}
    }}
}}
exit 1
"""
        try:
            res = subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_script],
                capture_output=True,
                text=True,
                timeout=6,
            )
            return res.returncode == 0 and "CLICKED:" in (res.stdout or "")
        except Exception:
            return False

    def _windows_whatsapp_uia_action(self, action: str, contact: str, message: str = "", video: bool = False) -> bool:
        """Automate Windows 11 WebView2 WhatsApp Desktop (Chrome_WidgetWin_1) via UI Automation."""
        import base64

        contact_b64 = base64.b64encode((contact or "").encode("utf-8")).decode("ascii")
        msg_b64 = base64.b64encode((message or "").encode("utf-8")).decode("ascii")
        video_flag = "$true" if video else "$false"

        ps_script = f"""
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class Win32Helper {{
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int X, int Y);
    [DllImport("user32.dll")] public static extern void mouse_event(uint dwFlags, int dx, int dy, uint dwData, int dwExtraInfo);
    [DllImport("user32.dll")] public static extern void keybd_event(byte bVk, byte bScan, uint dwFlags, UIntPtr dwExtraInfo);
    public static void ForceForeground(IntPtr hWnd) {{
        if (hWnd == IntPtr.Zero) return;
        keybd_event(0x12, 0, 0, UIntPtr.Zero); // Alt down
        keybd_event(0x12, 0, 2, UIntPtr.Zero); // Alt up
        ShowWindow(hWnd, 9);
        SetForegroundWindow(hWnd);
    }}
    public static void ClickAt(int x, int y) {{
        SetCursorPos(x, y);
        System.Threading.Thread.Sleep(70);
        mouse_event(0x0002, 0, 0, 0, 0);
        mouse_event(0x0004, 0, 0, 0, 0);
    }}
}}
"@

$contact = [System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String("{contact_b64}"))
$msgText = [System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String("{msg_b64}"))
$action = "{action}"
$isVideo = {video_flag}

function Find-WhatsAppWindows {{
    $root = [System.Windows.Automation.AutomationElement]::RootElement
    $wins = $root.FindAll([System.Windows.Automation.TreeScope]::Children, [System.Windows.Automation.Condition]::TrueCondition)
    $outer = $null
    $web = $null
    foreach ($w in $wins) {{
        if ($w.Current.Name -match "WhatsApp") {{
            if ($w.Current.ClassName -eq "WinUIDesktopWin32WindowClass") {{ $outer = $w }}
            elseif ($w.Current.ClassName -eq "Chrome_WidgetWin_1") {{ $web = $w }}
        }}
    }}
    return @($outer, $web)
}}

$pair = Find-WhatsAppWindows
if ($pair[1] -eq $null) {{
    Start-Process "whatsapp:"
    for ($i = 0; $i -lt 12; $i++) {{
        Start-Sleep -Milliseconds 500
        $pair = Find-WhatsAppWindows
        if ($pair[1] -ne $null) {{ break }}
    }}
}}
$outerWin = $pair[0]
$targetWin = $pair[1]
if ($targetWin -eq $null) {{ exit 1 }}

if ($outerWin -ne $null) {{
    [Win32Helper]::ForceForeground([IntPtr]$outerWin.Current.NativeWindowHandle)
    Start-Sleep -Milliseconds 200
}}
[Win32Helper]::ForceForeground([IntPtr]$targetWin.Current.NativeWindowHandle)
Start-Sleep -Milliseconds 300

$winRect = $targetWin.Current.BoundingRectangle
$editCond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty, [System.Windows.Automation.ControlType]::Edit)

# 1. Click Search box directly if visible, else Ctrl+F
$edits = $targetWin.FindAll([System.Windows.Automation.TreeScope]::Descendants, $editCond)
$searchBox = $null
foreach ($ed in $edits) {{
    if ($ed.Current.Name -match "Search") {{ $searchBox = $ed; break }}
}}
if ($searchBox -ne $null) {{
    $sr = $searchBox.Current.BoundingRectangle
    [Win32Helper]::ClickAt([int]($sr.X + $sr.Width / 2), [int]($sr.Y + $sr.Height / 2))
    Start-Sleep -Milliseconds 200
}} else {{
    [System.Windows.Forms.SendKeys]::SendWait("^f")
    Start-Sleep -Milliseconds 300
}}

[System.Windows.Forms.Clipboard]::SetText($contact)
[System.Windows.Forms.SendKeys]::SendWait("^a")
[System.Windows.Forms.SendKeys]::SendWait("{{BACKSPACE}}")
Start-Sleep -Milliseconds 120
[System.Windows.Forms.SendKeys]::SendWait("^v")
Start-Sleep -Milliseconds 1200

# 2. Click matching contact row below the search box & filter chips (Y > searchBottom + 60)
$searchBottom = if ($searchBox -ne $null) {{ $searchBox.Current.BoundingRectangle.Bottom }} else {{ $winRect.Y + 240 }}
$clickedChat = $false
$allEls = $targetWin.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
foreach ($el in $allEls) {{
    if ($el.Current.ControlType -eq [System.Windows.Automation.ControlType]::Edit) {{ continue }}
    $nm = $el.Current.Name
    if ([string]::IsNullOrWhiteSpace($nm)) {{ continue }}
    if ($nm -match "^(All|Unread|Favorites|Groups|More lists|Chat filters|Chats|Contacts)$") {{ continue }}
    if ($nm.IndexOf($contact, [System.StringComparison]::OrdinalIgnoreCase) -ge 0) {{
        $r = $el.Current.BoundingRectangle
        if ($r.Width -gt 35 -and $r.Height -gt 12 -and $r.Height -lt 120 -and $r.X -ge $winRect.X -and $r.X -lt ($winRect.X + $winRect.Width * 0.48) -and $r.Y -gt ($searchBottom + 60)) {{
            [Win32Helper]::ClickAt([int]($r.X + $r.Width / 2), [int]($r.Y + $r.Height / 2))
            $clickedChat = $true
            break
        }}
    }}
}}
if (-not $clickedChat) {{
    if ($searchBox -ne $null) {{
        $sr = $searchBox.Current.BoundingRectangle
        # First chat result row sits below Chat filters (~searchBottom + 105)
        [Win32Helper]::ClickAt([int]($sr.X + 80), [int]($sr.Bottom + 105))
    }} else {{
        [System.Windows.Forms.SendKeys]::SendWait("{{DOWN}}")
        Start-Sleep -Milliseconds 150
        [System.Windows.Forms.SendKeys]::SendWait("{{ENTER}}")
    }}
}}
Start-Sleep -Milliseconds 900

if ($action -eq "message") {{
    $edits = $targetWin.FindAll([System.Windows.Automation.TreeScope]::Descendants, $editCond)
    $msgBox = $null
    foreach ($ed in $edits) {{
        if ($ed.Current.Name -match "Search") {{ continue }}
        $er = $ed.Current.BoundingRectangle
        if ($er.Width -gt 80 -and $er.X -gt ($winRect.X + $winRect.Width * 0.25) -and $er.Y -gt ($winRect.Y + $winRect.Height * 0.45)) {{
            $msgBox = $ed
            break
        }}
    }}
    if ($msgBox -ne $null) {{
        $mr = $msgBox.Current.BoundingRectangle
        [Win32Helper]::ClickAt([int]($mr.X + $mr.Width / 2), [int]($mr.Y + $mr.Height / 2))
        Start-Sleep -Milliseconds 200
    }}
    [System.Windows.Forms.Clipboard]::SetText($msgText)
    [System.Windows.Forms.SendKeys]::SendWait("^v")
    Start-Sleep -Milliseconds 250
    [System.Windows.Forms.SendKeys]::SendWait("{{ENTER}}")
    Write-Output "SENT_MESSAGE"
    exit 0
}}

if ($action -eq "call") {{
    function Click-CallControl($targets) {{
        $btnCond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty, [System.Windows.Automation.ControlType]::Button)
        $miCond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty, [System.Windows.Automation.ControlType]::MenuItem)
        $orCond = New-Object System.Windows.Automation.OrCondition($btnCond, $miCond)
        $controls = $targetWin.FindAll([System.Windows.Automation.TreeScope]::Descendants, $orCond)
        foreach ($t in $targets) {{
            foreach ($c in $controls) {{
                $cn = $c.Current.Name
                if ([string]::IsNullOrWhiteSpace($cn)) {{ continue }}
                if ($cn.IndexOf($t, [System.StringComparison]::OrdinalIgnoreCase) -ge 0) {{
                    $cr = $c.Current.BoundingRectangle
                    # Ignore left sidebar 'Calls' tab (X < winLeft + 100)
                    if ($cr.Width -gt 10 -and $cr.Height -gt 10 -and $cr.X -gt ($winRect.X + 120)) {{
                        [Win32Helper]::ClickAt([int]($cr.X + $cr.Width / 2), [int]($cr.Y + $cr.Height / 2))
                        return $cn
                    }}
                }}
            }}
        }}
        return $null
    }}

    $directTargets = if ($isVideo) {{ @("Video call", "Start video call") }} else {{ @("Voice call", "Audio call", "Start voice call") }}
    $hit = Click-CallControl $directTargets
    if ($hit -eq $null) {{
        # Newer WhatsApp WebView2 has a unified 'Call' dropdown button in the top-right chat header
        $menuHit = Click-CallControl @("Call")
        if ($menuHit -ne $null) {{
            Start-Sleep -Milliseconds 500
            $hit = Click-CallControl $directTargets
        }}
    }}
    if ($hit -ne $null) {{
        Write-Output "CLICKED_CALL:$hit"
        exit 0
    }}
    if ($isVideo) {{ [System.Windows.Forms.SendKeys]::SendWait("^+v") }} else {{ [System.Windows.Forms.SendKeys]::SendWait("^+c") }}
    Write-Output "FALLBACK_CALL"
    exit 0
}}
exit 0
"""
        try:
            res = subprocess.run(
                ["powershell", "-NoProfile", "-STA", "-Command", ps_script],
                capture_output=True,
                text=True,
                timeout=22,
            )
            out = (res.stdout or "").strip()
            logger.info(f"Windows WhatsApp UIA ({action}) result: {out} rc={res.returncode}")
            return res.returncode == 0
        except Exception as e:
            logger.warning(f"Windows WhatsApp UIA error: {e}")
            return False

    @safe_execution
    def send_message(self, contact: str, message: str) -> str:
        """Send WhatsApp message using reliable chat selection and clipboard/UI automation."""
        clean_contact = self._clean_contact_name(contact) or contact.strip()
        clean_msg = (message or "").strip()
        if not clean_contact or not clean_msg:
            return "Please provide both contact name and message, sir."

        def _bg_send():
            try:
                if self.os_type == "Windows":
                    if self._windows_whatsapp_uia_action("message", clean_contact, message=clean_msg):
                        return
                    self._windows_open_whatsapp_chat(clean_contact)
                elif self.os_type == "Darwin":
                    subprocess.Popen(['open', '-a', 'WhatsApp'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    time.sleep(0.9)
                    pyautogui.hotkey('command', 'f')
                    time.sleep(0.35)
                    self._paste_or_type(clean_contact, interval=0.04)
                    time.sleep(0.8)
                    pyautogui.press('down')
                    time.sleep(0.2)
                    pyautogui.press('enter')
                    time.sleep(0.5)
                else:
                    pyautogui.hotkey('alt', 'tab')
                    time.sleep(0.6)
                    pyautogui.hotkey('ctrl', 'f')
                    time.sleep(0.35)
                    self._paste_or_type(clean_contact, interval=0.04)
                    time.sleep(0.8)
                    pyautogui.press('down')
                    time.sleep(0.2)
                    pyautogui.press('enter')
                    time.sleep(0.5)

                self._paste_or_type(clean_msg, interval=0.03)
                time.sleep(0.3)
                pyautogui.press('enter')
                logger.info(f"WhatsApp message sent to {clean_contact}")
            except Exception as e:
                logger.error(f"WhatsApp send error: {e}")

        threading.Thread(target=_bg_send, daemon=True).start()
        return f"Sending WhatsApp message to {clean_contact}, sir."
    
    @staticmethod
    def _clean_contact_name(contact: str) -> str:
        """Normalize spoken contact name and strip trailing WhatsApp/Hinglish filler words."""
        c = re.sub(r'[.?!,]+$', '', (contact or "").strip())
        c = re.sub(r'\b(on whatsapp|in whatsapp|via whatsapp|whatsapp pe|whatsapp par|ko|call|video call|kar|karo|laga|lagao)\b', '', c, flags=re.IGNORECASE)
        return re.sub(r'\s+', ' ', c).strip()

    def _macos_whatsapp_call_ui(self, contact: str, video: bool = False) -> Tuple[str, str]:
        """Automate WhatsApp Desktop on macOS via AppleScript UI scripting and verify call state.

        Returns (status_code, human_message) where status_code in
        {'ringing', 'chat_opened_no_button', 'logged_out', 'permission_denied', 'not_installed'}.
        """
        if not Path('/Applications/WhatsApp.app').exists():
            return 'not_installed', "WhatsApp Desktop is not installed; opening WhatsApp Web instead."

        # 1. Activate WhatsApp and verify window state
        subprocess.run(['osascript', '-e', 'tell application "WhatsApp" to activate'], capture_output=True, timeout=4)
        time.sleep(0.9)

        inspect_script = '''
        tell application "System Events"
            if not (exists process "WhatsApp") then return "NO_PROCESS"
            tell process "WhatsApp"
                if (count of windows) is 0 then return "NO_WINDOW"
                set wName to name of window 1
                set uiText to ""
                try
                    set uiText to (description of every UI element of window 1) as string
                end try
                return wName & "|" & uiText
            end tell
        end tell
        '''
        res = subprocess.run(['osascript', '-e', inspect_script], capture_output=True, text=True, timeout=4)
        if res.returncode != 0 and ('not allowed' in (res.stderr or '').lower() or '1002' in (res.stderr or '')):
            return 'permission_denied', (
                f"Opened WhatsApp, sir, but macOS Accessibility permission is required to click the call button for {contact}."
            )
        out_str = (res.stdout or "").strip()
        if any(tok in out_str.lower() for tok in ('log in', 'qr code', 'link with phone', 'scan')):
            return 'logged_out', "WhatsApp appears to be logged out. Please scan the QR code to sign in, sir."

        # 2. Search contact and open the top conversation
        pyautogui.hotkey('command', 'f')
        time.sleep(0.35)
        pyautogui.hotkey('command', 'a')
        pyautogui.write(contact, interval=0.03)
        time.sleep(0.8)
        pyautogui.press('down')
        time.sleep(0.2)
        pyautogui.press('enter')
        time.sleep(0.6)

        # 3. Click the actual Voice/Video Call AXButton in WhatsApp's window
        target_labels = (
            '{"Video call", "Video Call", "Start video call"}'
            if video
            else '{"Voice call", "Voice Call", "Audio call", "Audio Call", "Call"}'
        )
        click_script = f'''
        tell application "System Events"
            tell process "WhatsApp"
                set targetNames to {target_labels}
                set allElems to entire contents of window 1
                repeat with el in allElems
                    try
                        if class of el is button then
                            set d to ""
                            set t to ""
                            try
                                set d to (description of el) as string
                            end try
                            try
                                set t to (title of el) as string
                            end try
                            repeat with nm in targetNames
                                if (d contains (nm as string)) or (t contains (nm as string)) then
                                    click el
                                    return "CLICKED:" & nm
                                end if
                            end repeat
                        end if
                    end try
                end repeat
                return "BUTTON_NOT_FOUND"
            end tell
        end tell
        '''
        clk = subprocess.run(['osascript', '-e', click_script], capture_output=True, text=True, timeout=6)
        clk_out = (clk.stdout or "").strip()

        if not clk_out.startswith("CLICKED:"):
            # Fallback shortcut for Electron/Catalyst builds
            if video:
                pyautogui.hotkey('command', 'shift', 'v')
            else:
                pyautogui.hotkey('command', 'shift', 'c')
            time.sleep(0.8)
        else:
            time.sleep(0.8)

        # 4. Verify whether a call window or active call state appeared
        verify_script = '''
        tell application "System Events"
            tell process "WhatsApp"
                if (count of windows) > 1 then return "CALL_WINDOW"
                set allText to ""
                try
                    set allText to (name of every button of window 1) as string
                end try
                return "WIN:" & (name of window 1) & "|" & allText
            end tell
        end tell
        '''
        ver = subprocess.run(['osascript', '-e', verify_script], capture_output=True, text=True, timeout=4)
        ver_out = (ver.stdout or "").lower()
        if clk_out.startswith("CLICKED:") or "call_window" in ver_out or any(k in ver_out for k in ("ringing", "calling", "end call", "mute")):
            call_kind = "video" if video else "voice"
            return 'ringing', f"Initiated WhatsApp {call_kind} call to {contact} (ringing/connecting), sir."

        return 'chat_opened_no_button', (
            f"Opened {contact}'s chat in WhatsApp, sir, but could not verify the call button automatically. "
            "Please check Accessibility permissions or click the Call icon."
        )

    @safe_execution
    def make_call(self, contact: str, video: bool = False) -> str:
        """Make WhatsApp voice or video call with contact validation and UI verification."""
        clean_contact = self._clean_contact_name(contact)
        if not clean_contact or clean_contact.lower() in ('someone', 'anyone', 'friend', 'my friend', 'person', 'him', 'her'):
            return "Which contact would you like me to call on WhatsApp, sir?"

        call_type = "video" if video else "voice"
        self.active_call = {'contact': clean_contact, 'type': call_type, 'status': 'initiating'}

        if self.os_type == "Darwin":
            status, msg = self._macos_whatsapp_call_ui(clean_contact, video=video)
            if status == 'not_installed':
                webbrowser.open('https://web.whatsapp.com')
                self.active_call['status'] = 'web_fallback'
                self.data_manager.log_call(call_type, clean_contact, 'web_fallback')
                return (
                    f"WhatsApp Desktop is not installed, so I opened WhatsApp Web for {clean_contact}, sir. "
                    "Direct automated calling requires the WhatsApp Desktop app."
                )
            self.active_call['status'] = status
            self.data_manager.log_call(call_type, clean_contact, status)
            return msg

        if self.os_type == "Windows":
            # Optional Twilio VOIP fallback if a phone number is passed and Twilio is configured
            tw_sid = (self.config.get('twilio_account_sid', '') or os.environ.get('TWILIO_ACCOUNT_SID', '')).strip()
            tw_tok = (self.config.get('twilio_auth_token', '') or os.environ.get('TWILIO_AUTH_TOKEN', '')).strip()
            tw_from = (self.config.get('twilio_from_number', '') or os.environ.get('TWILIO_FROM_NUMBER', '')).strip()
            if tw_sid and tw_tok and tw_from and re.match(r'^\+?\d{7,15}$', re.sub(r'[\s\-()]', '', clean_contact)):
                to_num = re.sub(r'[\s\-()]', '', clean_contact)
                try:
                    resp = requests.post(
                        f"https://api.twilio.com/2010-04-01/Accounts/{tw_sid}/Calls.json",
                        auth=(tw_sid, tw_tok),
                        data={
                            "To": to_num,
                            "From": tw_from,
                            "Twiml": "<Response><Say>Hello, this is JARVIS calling on behalf of my user.</Say></Response>",
                        },
                        timeout=8,
                    )
                    if resp.status_code in (200, 201):
                        self.active_call['status'] = 'twilio_ringing'
                        self.data_manager.log_call(call_type, clean_contact, 'twilio_ringing')
                        return f"Placing VOIP call to {clean_contact} via Twilio, sir."
                except Exception as exc:
                    logger.warning(f"Twilio VOIP fallback to WhatsApp ({exc})")

            # Try Windows WhatsApp Desktop app first via UIA/protocol, else WhatsApp Web
            opened_desktop = False
            try:
                local_pkgs = Path(os.environ.get('LOCALAPPDATA', '')) / 'Packages'
                if local_pkgs.exists() and any(local_pkgs.glob('*WhatsApp*')):
                    opened_desktop = True
            except Exception:
                opened_desktop = False

            if opened_desktop:
                def _win_call_ui():
                    try:
                        if not self._windows_whatsapp_uia_action("call", clean_contact, video=video):
                            self._windows_open_whatsapp_chat(clean_contact)
                            if not self._windows_click_whatsapp_call_button(video=video):
                                if video:
                                    pyautogui.hotkey('ctrl', 'shift', 'v')
                                else:
                                    pyautogui.hotkey('ctrl', 'shift', 'c')
                    except Exception as exc:
                        logger.debug(f"Windows WhatsApp call automation error: {exc}")

                threading.Thread(target=_win_call_ui, daemon=True).start()
                self.active_call['status'] = 'desktop_initiated'
                self.data_manager.log_call(call_type, clean_contact, 'desktop_initiated')
                return f"Opening WhatsApp Desktop to start a {call_type} call with {clean_contact}, sir."

        # Non-macOS / WhatsApp Web fallback
        self.data_manager.log_call(call_type, clean_contact, 'web_opened')
        webbrowser.open('https://web.whatsapp.com')
        return f"Opened WhatsApp Web for {clean_contact} ({call_type} call), sir. Please complete the call in the browser."
    
    @safe_execution
    def accept_call(self) -> str:
        """Accept incoming WhatsApp call"""
        try:
            pyautogui.hotkey('command', 'shift', 'a') if self.os_type == "Darwin" else pyautogui.hotkey('ctrl', 'shift', 'a')
            self.active_call = {'status': 'active'}
            self.data_manager.log_call('incoming', 'unknown', 'accepted')
            return "Call accepted, sir."
        except Exception as e:
            logger.error(f"Accept call error: {e}")
            return "Could not accept call."
    
    @safe_execution
    def decline_call(self) -> str:
        """Decline incoming WhatsApp call"""
        try:
            pyautogui.hotkey('command', 'shift', 'd') if self.os_type == "Darwin" else pyautogui.hotkey('ctrl', 'shift', 'd')
            self.data_manager.log_call('incoming', 'unknown', 'declined')
            return "Call declined, sir."
        except Exception as e:
            logger.error(f"Decline call error: {e}")
            return "Could not decline call."
    
    @safe_execution
    def end_call(self) -> str:
        """End active WhatsApp call"""
        try:
            pyautogui.hotkey('command', 'shift', 'e') if self.os_type == "Darwin" else pyautogui.hotkey('ctrl', 'shift', 'e')
            if self.active_call:
                self.data_manager.log_call(
                    self.active_call.get('type', 'unknown'),
                    self.active_call.get('contact', 'unknown'),
                    'ended'
                )
            self.active_call = None
            return "Call ended, sir."
        except Exception as e:
            logger.error(f"End call error: {e}")
            return "Could not end call."
    
    @safe_execution
    def mute_call(self) -> str:
        """Mute microphone during call"""
        try:
            pyautogui.hotkey('command', 'shift', 'm') if self.os_type == "Darwin" else pyautogui.hotkey('ctrl', 'shift', 'm')
            return "Call muted/unmuted, sir."
        except Exception as e:
            logger.error(f"Mute call error: {e}")
            return "Could not mute call."
    
    @safe_execution
    def speaker_toggle(self) -> str:
        """Toggle speaker during call"""
        try:
            pyautogui.hotkey('command', 'shift', 's') if self.os_type == "Darwin" else pyautogui.hotkey('ctrl', 'shift', 's')
            return "Speaker toggled, sir."
        except Exception as e:
            logger.error(f"Speaker toggle error: {e}")
            return "Could not toggle speaker."
    
    def get_call_history(self, limit: int = 10) -> str:
        """Get recent call history"""
        history = self.data_manager.data.get('call_history', [])[-limit:]
        if not history:
            return "No call history available."
        
        result = "Recent calls:\n"
        for call in reversed(history):
            result += f"- {call['type']} call to {call['contact']}: {call['status']} ({call['timestamp']})\n"
        return result

# ============================================================================
# WEB AUTOMATION
# ============================================================================
class WebAutomation:
    """Web and search automation"""
    
    def __init__(self):
        try:
            self.default_browser = webbrowser.get()
        except Exception:
            self.default_browser = None
    
    @safe_execution
    def open_browser(self) -> str:
        """Open default browser"""
        webbrowser.open('about:blank')
        return "Browser opened, sir."
    
    @safe_execution
    def google_search(self, query: str) -> str:
        """Perform Google search"""
        import urllib.parse
        url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
        webbrowser.open(url)
        return f"Searching Google for: {query}, sir."
    
    @safe_execution
    def youtube_search(self, query: str) -> str:
        """Search YouTube"""
        import urllib.parse
        url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"
        webbrowser.open(url)
        return f"Searching YouTube for: {query}, sir."
    
    @safe_execution
    def open_chatgpt(self) -> str:
        """Open ChatGPT"""
        webbrowser.open('https://chat.openai.com')
        return "Opening ChatGPT, sir."
    
    @safe_execution
    def open_claude(self) -> str:
        """Open Claude"""
        webbrowser.open('https://claude.ai')
        return "Opening Claude, sir."
    
    @safe_execution
    def open_gemini(self) -> str:
        """Open Gemini"""
        webbrowser.open('https://gemini.google.com')
        return "Opening Gemini, sir."
    
    @safe_execution
    def search_coding_problem(self, problem: str) -> str:
        """Search coding problem"""
        import urllib.parse
        url = f"https://stackoverflow.com/search?q={urllib.parse.quote(problem)}"
        webbrowser.open(url)
        return f"Searching StackOverflow for: {problem}, sir."

    @safe_execution
    def open_url(self, url: str) -> str:
        """Open a specific website URL in the default browser."""
        target = url.strip()
        if not target.startswith(('http://', 'https://')):
            target = 'https://' + target
        webbrowser.open(target)
        return f"Opening {target}, sir."

    @safe_execution
    def fetch_and_summarize(self, url: str, ai: Optional['AIInterface'] = None) -> str:
        """Fetch a webpage, extract readable text, and summarize it."""
        target = url.strip()
        if not target.startswith(('http://', 'https://')):
            target = 'https://' + target
        resp = requests.get(target, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
        resp.raise_for_status()
        resp.encoding = resp.encoding or 'utf-8'
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(resp.text, 'html.parser')
        for tag in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
            tag.decompose()
        title = soup.title.string.strip() if soup.title and soup.title.string else target
        text = re.sub(r'\s+', ' ', soup.get_text(' ', strip=True))[:4500]
        if not text:
            return f"Could not extract readable text from {target}."
        if ai:
            return ai.query(
                f"Summarize this webpage ('{title}') concisely in 3-5 clear bullet points:\n\n{text}",
                use_cache=False,
            )
        return f"{title}: {text[:500]}..."

    @safe_execution
    def search_and_extract(self, query: str, max_results: int = 5) -> List[Dict[str, str]]:
        """Search the web and extract top result titles, URLs, and snippets."""
        import urllib.parse
        results: List[Dict[str, str]] = []
        try:
            url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
            resp = requests.get(url, timeout=8, headers={'User-Agent': 'Mozilla/5.0'})
            if resp.status_code == 200:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(resp.text, 'html.parser')
                for item in soup.select('.result')[:max_results]:
                    a = item.select_one('a.result__a')
                    snip = item.select_one('.result__snippet')
                    if a:
                        href = a.get('href', '')
                        url_val = href[0] if isinstance(href, list) and href else (str(href) if href else '')
                        results.append({
                            'title': a.get_text(strip=True),
                            'url': url_val,
                            'snippet': snip.get_text(strip=True) if snip else '',
                        })
        except Exception as e:
            logger.debug(f"Web search extract error: {e}")
        return results

    @safe_execution
    def new_tab(self) -> str:
        """Open a new browser tab."""
        pyautogui.hotkey('command', 't') if platform.system() == 'Darwin' else pyautogui.hotkey('ctrl', 't')
        return "Opened a new tab, sir."

    @safe_execution
    def close_tab(self) -> str:
        """Close the current browser tab."""
        pyautogui.hotkey('command', 'w') if platform.system() == 'Darwin' else pyautogui.hotkey('ctrl', 'w')
        return "Closed the current tab, sir."

# ============================================================================
# VS CODE CONTROLLER
# ============================================================================
class VSCodeController:
    """VS Code automation and developer tools"""
    
    def __init__(self, config: ConfigManager, data_manager: DataManager):
        self.config = config
        self.data_manager = data_manager
        self.output_dir = Path(config.get('code_output_directory', 'jarvis_projects'))
        self.output_dir.mkdir(exist_ok=True)
    
    @safe_execution
    def create_file(self, filename: str, language: Optional[str] = None) -> Tuple[Path, str]:
        """Create code file"""
        if not language:
            ext = Path(filename).suffix.lower()
            lang_map = {
                '.py': 'python', '.js': 'javascript', '.ts': 'typescript',
                '.java': 'java', '.cpp': 'cpp', '.c': 'c',
                '.html': 'html', '.css': 'css', '.sql': 'sql', '.json': 'json'
            }
            language = lang_map.get(ext, 'python')
        
        if not filename.endswith(self._get_extension(language)):
            filename += self._get_extension(language)
        
        filepath = self.output_dir / filename
        filepath.touch()
        
        return filepath, language
    
    def _get_extension(self, language: str) -> str:
        """Get file extension for language"""
        extensions = {
            'python': '.py', 'javascript': '.js', 'typescript': '.ts', 'java': '.java',
            'cpp': '.cpp', 'c': '.c', 'html': '.html', 'css': '.css', 'sql': '.sql', 'json': '.json'
        }
        return extensions.get(language.lower(), '.txt')
    
    @safe_execution
    def write_code(self, filepath: Path, code: str) -> str:
        """Write code to file"""
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(code)
            return f"Code written to {filepath.name}, sir."
        except Exception as e:
            logger.error(f"Write code error: {e}")
            return "Error writing code."
    
    @safe_execution
    def open_in_vscode(self, filepath: Path) -> str:
        """Open file in VS Code"""
        try:
            vscode_path = (self.config.get('vscode_path', '') or '').strip()
            code_cmd = shutil.which('code')
            if vscode_path and Path(vscode_path).exists():
                subprocess.Popen([vscode_path, str(filepath)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            elif platform.system() == 'Windows':
                local_code = Path(os.environ.get('LOCALAPPDATA', '')) / 'Programs' / 'Microsoft VS Code' / 'Code.exe'
                prog_code = Path(os.environ.get('ProgramFiles', 'C:\\Program Files')) / 'Microsoft VS Code' / 'Code.exe'
                if local_code.exists():
                    subprocess.Popen([str(local_code), str(filepath)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                elif prog_code.exists():
                    subprocess.Popen([str(prog_code), str(filepath)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                elif code_cmd:
                    subprocess.Popen([code_cmd, str(filepath)], shell=code_cmd.lower().endswith(('.cmd', '.bat')), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                else:
                    return "Could not find VS Code executable."
            elif code_cmd:
                subprocess.Popen([code_cmd, str(filepath)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            elif platform.system() == 'Darwin':
                subprocess.Popen(['open', '-a', 'Visual Studio Code', str(filepath)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                return "Could not find VS Code executable."
            return f"Opened {filepath.name} in VS Code, sir."
        except Exception as e:
            logger.error(f"VS Code open error: {e}")
            return "Could not open VS Code."
    
    @safe_execution
    def run_program(self, filepath: Path) -> str:
        """Run program safely"""
        try:
            ext = filepath.suffix.lower()
            
            if ext == '.py':
                import sys as _sys
                result = subprocess.run([_sys.executable, str(filepath)],
                                      capture_output=True, text=True, timeout=15,
                                      cwd=filepath.parent)
                return f"Output:\n{result.stdout}\nErrors:\n{result.stderr}"
            
            elif ext == '.java':
                subprocess.run(['javac', str(filepath)], timeout=10)
                class_name = filepath.stem
                result = subprocess.run(['java', class_name],
                                      capture_output=True, text=True, timeout=10,
                                      cwd=filepath.parent)
                return f"Output:\n{result.stdout}"
            
            elif ext in ['.c', '.cpp']:
                output_file = filepath.with_suffix('.exe' if platform.system() == 'Windows' else '')
                compiler = 'g++' if ext == '.cpp' else 'gcc'
                subprocess.run([compiler, str(filepath), '-o', str(output_file)], timeout=10)
                result = subprocess.run([str(output_file)],
                                      capture_output=True, text=True, timeout=10)
                return f"Output:\n{result.stdout}"
            
            else:
                return "Unsupported file type for execution."
        
        except subprocess.TimeoutExpired:
            return "Program execution timed out."
        except Exception as e:
            logger.error(f"Run program error: {e}")
            return f"Error running program: {str(e)}"
    
    @staticmethod
    def verify_syntax(code: str, language: str = 'python') -> Tuple[bool, str]:
        """Self-test generated code syntax before writing or executing."""
        lang = (language or 'python').lower()
        if not (code or '').strip():
            return False, "Empty code output"
        if lang == 'python':
            try:
                ast.parse(code)
                return True, "OK"
            except SyntaxError as exc:
                return False, f"Python syntax error at line {exc.lineno}: {exc.msg}"
        if lang == 'json':
            try:
                json.loads(code)
                return True, "OK"
            except json.JSONDecodeError as exc:
                return False, f"JSON syntax error: {exc}"
        if lang in ('javascript', 'css', 'java', 'cpp', 'c', 'typescript'):
            if code.count('{') != code.count('}'):
                return False, "Unbalanced curly braces"
        if lang == 'html' and '<' not in code:
            return False, "Missing HTML tags"
        return True, "OK"

    @safe_execution
    def generate_code(self, ai: AIInterface, task: str, language: str = 'python') -> str:
        """Generate code using AI with mobile-first web support and syntax self-testing."""
        extra_guidance = (
            "\n- Use modern, mobile-first, responsive layout with clean semantic HTML5/CSS3."
            if language.lower() in ('html', 'css', 'javascript')
            else ""
        )
        prompt = f"""Generate {language} code for: {task}

Requirements:
- Complete, working, well-documented code
- Include clear comments and docstrings
- Handle errors cleanly{extra_guidance}

Output ONLY the code, no explanations."""

        code = ai.query(prompt)
        code = re.sub(r'```\w*\n', '', code)
        code = re.sub(r'```', '', code).strip()

        if code and not code.startswith(("Sir, OpenRouter AI", "I'm having trouble connecting", "That took a little too long")):
            ok, err = self.verify_syntax(code, language)
            if not ok:
                repair_prompt = (
                    f"Fix the following {language} syntax issue ({err}) and output ONLY the corrected code:\n\n{code}"
                )
                repaired = ai.query(repair_prompt, use_cache=False)
                repaired = re.sub(r'```\w*\n', '', repaired)
                repaired = re.sub(r'```', '', repaired).strip()
                if repaired and self.verify_syntax(repaired, language)[0]:
                    code = repaired

        return code

    @safe_execution
    def write_code_with_backup(self, filepath: Path, code: str) -> str:
        """Backup existing non-empty file to .bak before writing new code."""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        if filepath.exists() and filepath.stat().st_size > 0:
            backup_path = filepath.with_suffix(filepath.suffix + ".bak")
            shutil.copy2(filepath, backup_path)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(code)
        return f"Code written to {filepath.name} (backup preserved if existed), sir."

    @safe_execution
    def create_project(self, project_name: str, files: Optional[Dict[str, str]] = None, language: str = "python") -> Tuple[Path, str]:
        """Create a complete project folder with starter files and open in VS Code."""
        safe_name = re.sub(r'[^A-Za-z0-9_\- ]+', '', project_name).strip().replace(' ', '_') or "jarvis_project"
        project_dir = self.output_dir / safe_name
        project_dir.mkdir(parents=True, exist_ok=True)

        default_files = files or {
            "main.py": f'"""{project_name} entry point."""\n\n\ndef main():\n    print("Hello from {project_name}!")\n\n\nif __name__ == "__main__":\n    main()\n',
            "requirements.txt": "",
            "README.md": f"# {project_name}\n\nGenerated by JARVIS.\n",
        }
        created = []
        for rel_path, content in default_files.items():
            target = (project_dir / rel_path).resolve()
            if not str(target).startswith(str(project_dir.resolve())):
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding='utf-8')
            created.append(rel_path)

        self.active_project = project_dir
        self.open_in_vscode(project_dir)
        return project_dir, f"Created project '{safe_name}' with {', '.join(created)} and opened it in VS Code, sir."

    @safe_execution
    def create_venv(self, project_dir: Optional[Path] = None) -> str:
        """Create a .venv virtual environment inside the active or target project."""
        import sys as _sys
        target_dir = Path(project_dir or getattr(self, 'active_project', None) or self.output_dir)
        venv_dir = target_dir / ".venv"
        res = subprocess.run([_sys.executable, "-m", "venv", str(venv_dir)], capture_output=True, text=True, timeout=60)
        if res.returncode == 0:
            return f"Virtual environment created at {venv_dir}, sir."
        return f"Failed to create virtual environment: {res.stderr.strip()}"

    @safe_execution
    def install_packages(self, packages: List[str], project_dir: Optional[Path] = None) -> str:
        """Install Python packages into project .venv or active interpreter."""
        import sys as _sys
        clean_pkgs = [p.strip() for p in packages if re.match(r'^[A-Za-z0-9_.\-\[\]>=<]+$', p.strip())]
        if not clean_pkgs:
            return "No valid package names provided, sir."
        target_dir = Path(project_dir or getattr(self, 'active_project', None) or self.output_dir)
        venv_py = target_dir / ".venv" / ("Scripts" if os.name == "nt" else "bin") / ("python.exe" if os.name == "nt" else "python")
        py_bin = str(venv_py) if venv_py.exists() else _sys.executable
        res = subprocess.run([py_bin, "-m", "pip", "install", *clean_pkgs], capture_output=True, text=True, timeout=120)
        if res.returncode == 0:
            return f"Installed {', '.join(clean_pkgs)}, sir."
        return f"Package installation failed: {res.stderr.strip()[:300]}"

    @safe_execution
    def run_terminal_command(self, cmd: str, cwd: Optional[Path] = None, timeout: int = 20, safety_layer: Optional['SafetyLayer'] = None) -> str:
        """Run a terminal command safely with risk validation and timeout."""
        if safety_layer and safety_layer.assess_risk(cmd) == CommandRiskLevel.CRITICAL:
            return f"CONFIRM_TERMINAL: High-risk command '{cmd}' requires explicit confirmation, sir."
        work_dir = Path(cwd or getattr(self, 'active_project', None) or self.output_dir)
        res = subprocess.run(cmd, shell=True, cwd=str(work_dir), capture_output=True, text=True, timeout=timeout)
        out = (res.stdout or "").strip()
        err = (res.stderr or "").strip()
        return f"Exit {res.returncode}\nOutput: {out[:1000]}\nErrors: {err[:600]}".strip()

    @safe_execution
    def run_tests(self, project_dir: Optional[Path] = None) -> str:
        """Run unit tests in the active or specified project."""
        import sys as _sys
        target_dir = Path(project_dir or getattr(self, 'active_project', None) or Path.cwd())
        res = subprocess.run(
            [_sys.executable, "-m", "unittest", "discover", "-v"],
            cwd=str(target_dir), capture_output=True, text=True, timeout=60
        )
        summary = (res.stdout + "\n" + res.stderr).strip()
        return f"Test exit {res.returncode}:\n{summary[-1000:]}"

    @safe_execution
    def git_status(self, project_dir: Optional[Path] = None) -> str:
        """Return git status for the active or specified project."""
        target_dir = Path(project_dir or getattr(self, 'active_project', None) or Path.cwd())
        res = subprocess.run(["git", "status", "-s"], cwd=str(target_dir), capture_output=True, text=True, timeout=10)
        return res.stdout.strip() or "Working tree clean, sir."

    @safe_execution
    def git_diff(self, project_dir: Optional[Path] = None) -> str:
        """Return git diff summary for the active or specified project."""
        target_dir = Path(project_dir or getattr(self, 'active_project', None) or Path.cwd())
        res = subprocess.run(["git", "diff", "--stat"], cwd=str(target_dir), capture_output=True, text=True, timeout=10)
        return res.stdout.strip() or "No unstaged diff, sir."

    @safe_execution
    def search_in_project(self, query: str, project_dir: Optional[Path] = None) -> str:
        """Search for a symbol or text across project Python/text files."""
        target_dir = Path(project_dir or getattr(self, 'active_project', None) or self.output_dir)
        matches = []
        q_lower = query.lower()
        for f in target_dir.rglob("*"):
            if f.is_file() and f.suffix in ('.py', '.js', '.ts', '.md', '.txt', '.json') and '.venv' not in f.parts and '.git' not in f.parts:
                try:
                    for idx, line in enumerate(f.read_text(encoding='utf-8', errors='ignore').splitlines(), 1):
                        if q_lower in line.lower():
                            matches.append(f"{f.name}:{idx}: {line.strip()[:80]}")
                            if len(matches) >= 15:
                                return "\n".join(matches)
                except Exception:
                    continue
        return "\n".join(matches) if matches else f"No matches found for '{query}', sir."

    @safe_execution
    def fix_and_run(self, filepath: Path, ai: 'AIInterface') -> str:
        """Run a Python file; if it errors, ask AI to fix, backup original, rewrite, and re-run."""
        import sys as _sys
        filepath = Path(filepath)
        if not filepath.exists():
            return f"File not found: {filepath}"
        first = subprocess.run([_sys.executable, str(filepath)], capture_output=True, text=True, timeout=15, cwd=filepath.parent)
        if first.returncode == 0 and not first.stderr.strip():
            return f"Program ran cleanly on first try. Output:\n{first.stdout.strip()}"
        code = filepath.read_text(encoding='utf-8', errors='replace')
        fix_prompt = (
            f"Fix the bug in this Python file `{filepath.name}`.\n"
            f"Error output:\n{first.stderr}\n\nCurrent code:\n{code}\n\n"
            "Output ONLY the complete corrected Python code."
        )
        fixed = ai.query(fix_prompt, use_cache=False)
        fixed = re.sub(r'```\w*\n', '', fixed)
        fixed = re.sub(r'```', '', fixed).strip()
        if not fixed:
            return f"Program failed with:\n{first.stderr.strip()}"
        self.write_code_with_backup(filepath, fixed)
        second = subprocess.run([_sys.executable, str(filepath)], capture_output=True, text=True, timeout=15, cwd=filepath.parent)
        if second.returncode == 0:
            return f"Fixed {filepath.name} (backup saved) and verified execution. Output:\n{second.stdout.strip()}"
        return f"Attempted fix on {filepath.name}, but execution still returned errors:\n{second.stderr.strip()}"

# ============================================================================
# FILE MANAGER
# ============================================================================
class FileManager:
    """OS-safe file and folder operations"""
    
    def __init__(self, safety_layer: SafetyLayer, data_manager: DataManager):
        self.safety_layer = safety_layer
        self.data_manager = data_manager
    
    @safe_execution
    def create_file(self, filepath: str, content: str = "") -> str:
        """Create file safely"""
        path = Path(filepath).resolve()
        
        if not self.safety_layer.is_path_safe(str(path.parent)):
            return "Cannot create file in protected directory."
        
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding='utf-8')
            return f"File created: {path.name}, sir."
        except Exception as e:
            logger.error(f"Create file error: {e}")
            return f"Error creating file: {str(e)}"
    
    @safe_execution
    def create_folder(self, folderpath: str) -> str:
        """Create folder safely"""
        path = Path(folderpath).resolve()
        
        if not self.safety_layer.is_path_safe(str(path)):
            return "Cannot create folder in protected directory."
        
        try:
            path.mkdir(parents=True, exist_ok=True)
            return f"Folder created: {path.name}, sir."
        except Exception as e:
            logger.error(f"Create folder error: {e}")
            return f"Error creating folder: {str(e)}"
    
    @safe_execution
    def rename_file(self, old_path: str, new_name: str) -> str:
        """Rename file safely"""
        old = Path(old_path).resolve()
        
        if not old.exists():
            return "File not found."
        
        if not self.safety_layer.is_path_safe(str(old)):
            return "Cannot rename protected file."
        
        try:
            new = old.parent / new_name
            old.rename(new)
            return f"Renamed to: {new_name}, sir."
        except Exception as e:
            logger.error(f"Rename error: {e}")
            return f"Error renaming: {str(e)}"
    
    @safe_execution
    def move_file(self, source: str, destination: str) -> str:
        """Move file safely"""
        src = Path(source).resolve()
        dst = Path(destination).resolve()
        
        if not src.exists():
            return "Source file not found."
        
        if not self.safety_layer.is_path_safe(str(src)):
            return "Cannot move protected file."
        
        try:
            shutil.move(str(src), str(dst))
            return f"Moved {src.name} to {dst}, sir."
        except Exception as e:
            logger.error(f"Move error: {e}")
            return f"Error moving file: {str(e)}"
    
    @safe_execution
    def delete_file(self, filepath: str, confirmed: bool = False) -> str:
        """Delete file safely with confirmation"""
        path = Path(filepath).resolve()
        
        if not path.exists():
            return "File not found."
        
        if not self.safety_layer.is_path_safe(str(path)):
            return "Cannot delete protected file."
        
        if not confirmed:
            return f"CONFIRM_DELETE: Are you sure you want to delete {path.name}?"
        
        try:
            path.unlink()
            return f"Deleted: {path.name}, sir."
        except Exception as e:
            logger.error(f"Delete error: {e}")
            return f"Error deleting: {str(e)}"
    
    @safe_execution
    def search_files(self, directory: str, pattern: str) -> str:
        """Search for files"""
        dir_path = Path(directory).resolve()
        
        if not dir_path.exists():
            return "Directory not found."
        
        try:
            matches = list(dir_path.rglob(pattern))
            if not matches:
                return f"No files found matching '{pattern}'"
            
            result = f"Found {len(matches)} file(s):\n"
            result += "\n".join([str(m.relative_to(dir_path)) for m in matches[:10]])
            
            if len(matches) > 10:
                result += f"\n... and {len(matches) - 10} more"
            
            return result
        except Exception as e:
            logger.error(f"Search error: {e}")
            return f"Error searching: {str(e)}"

# ============================================================================
# SYSTEM CONTROLLER
# ============================================================================
class SystemController:
    """System and hardware control"""
    
    def __init__(self, os_type: OSType, safety_layer: SafetyLayer):
        self.os_type = os_type
        self.safety_layer = safety_layer
    
    @safe_execution
    def volume_up(self, steps: int = 5) -> str:
        """Increase volume"""
        for _ in range(steps):
            pyautogui.press('volumeup')
        return "Volume increased, sir."
    
    @safe_execution
    def volume_down(self, steps: int = 5) -> str:
        """Decrease volume"""
        for _ in range(steps):
            pyautogui.press('volumedown')
        return "Volume decreased, sir."
    
    @safe_execution
    def mute_volume(self) -> str:
        """Mute system volume"""
        if self.os_type == OSType.DARWIN:
            subprocess.run(['osascript', '-e', 'set volume output muted true'], capture_output=True, timeout=3)
        else:
            pyautogui.press('volumemute')
        return "Volume muted, sir."

    @safe_execution
    def unmute_volume(self) -> str:
        """Unmute system volume"""
        if self.os_type == OSType.DARWIN:
            subprocess.run(['osascript', '-e', 'set volume output muted false'], capture_output=True, timeout=3)
        else:
            pyautogui.press('volumemute')
        return "Volume unmuted, sir."

    @safe_execution
    def set_system_volume(self, percent: int) -> str:
        """Set system output volume (0-100)."""
        level = max(0, min(100, percent))
        if self.os_type == OSType.DARWIN:
            subprocess.run(['osascript', '-e', f'set volume output volume {level}'], capture_output=True, timeout=3)
            return f"System volume set to {level}%, sir."
        if self.os_type == OSType.WINDOWS:
            # Windows volume steps: 50 steps down resets to 0%, each volumeup step is +2%
            for _ in range(50):
                pyautogui.press('volumedown')
            for _ in range(level // 2):
                pyautogui.press('volumeup')
            return f"System volume set to {level}%, sir."
        return f"System volume target: {level}%, sir."

    @safe_execution
    def take_screenshot(self, save_to_desktop: bool = True) -> str:
        """Take screenshot and save to Desktop (with OneDrive Desktop and macOS fallbacks)."""
        desktop_candidates = [Path.home() / "Desktop", Path.home() / "OneDrive" / "Desktop"]
        desktop = next((d for d in desktop_candidates if d.exists()), desktop_candidates[0])
        target_dir = desktop if (save_to_desktop and desktop.exists()) else Path.cwd()
        filepath = target_dir / f"JARVIS_Screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        if self.os_type == OSType.DARWIN and shutil.which('screencapture'):
            res = subprocess.run(['screencapture', '-x', str(filepath)], capture_output=True, timeout=5)
            if res.returncode == 0 and filepath.exists():
                return f"Screenshot saved to {filepath}, sir."
        try:
            screenshot = pyautogui.screenshot()
        except Exception:
            try:
                from PIL import ImageGrab
                screenshot = ImageGrab.grab(all_screens=True)
            except Exception:
                return "Could not capture screenshot right now (no active display or screen locked), sir."
        screenshot.save(str(filepath))
        return f"Screenshot saved to {filepath}, sir."

    @safe_execution
    def get_clipboard(self) -> str:
        """Read current clipboard text."""
        if self.os_type == OSType.DARWIN and shutil.which('pbpaste'):
            res = subprocess.run(['pbpaste'], capture_output=True, text=True, timeout=3)
            return res.stdout
        import pyperclip as _pc
        return _pc.paste()

    @safe_execution
    def set_clipboard(self, text: str) -> str:
        """Copy text to system clipboard."""
        if self.os_type == OSType.DARWIN and shutil.which('pbcopy'):
            subprocess.run(['pbcopy'], input=text, text=True, timeout=3)
            return "Copied to clipboard, sir."
        import pyperclip as _pc
        _pc.copy(text)
        return "Copied to clipboard, sir."

    @safe_execution
    def list_top_processes(self, limit: int = 8) -> str:
        """List top CPU-consuming processes."""
        procs = []
        for p in psutil.process_iter(['pid', 'name', 'cpu_percent']):
            try:
                procs.append(p.info)
            except Exception:
                continue
        procs.sort(key=lambda x: x.get('cpu_percent') or 0.0, reverse=True)
        lines = [f"{p.get('name')} (PID {p.get('pid')}): {p.get('cpu_percent', 0):.1f}% CPU" for p in procs[:limit]]
        return "Top processes:\n" + "\n".join(lines)
    
    @safe_execution
    def lock_system(self) -> str:
        """Lock system"""
        if self.os_type == OSType.WINDOWS:
            subprocess.run(['rundll32.exe', 'user32.dll,LockWorkStation'], check=True)
        elif self.os_type == OSType.DARWIN:
            cgsession = '/System/Library/CoreServices/Menu Extras/User.menu/Contents/Resources/CGSession'
            if os.path.exists(cgsession):
                subprocess.run([cgsession, '-suspend'], check=True)
            else:
                # Lock screen via macOS System Events shortcut (Ctrl+Cmd+Q), falling back to pmset display sleep
                res = subprocess.run(
                    ['osascript', '-e', 'tell application "System Events" to keystroke "q" using {control down, command down}'],
                    capture_output=True,
                    timeout=5,
                )
                if res.returncode != 0:
                    subprocess.run(['pmset', 'displaysleepnow'], check=True, timeout=5)
        else:
            subprocess.run(['xdg-screensaver', 'lock'], check=True)
        return "System locked, sir."
    
    @safe_execution
    def shutdown_system(self, confirmed: bool = False) -> str:
        """Shutdown system with confirmation"""
        if not confirmed:
            return "CONFIRM_SHUTDOWN: Are you sure you want to shutdown the system?"
        
        if self.os_type == OSType.WINDOWS:
            subprocess.run(['shutdown', '/s', '/t', '0'])
        elif self.os_type == OSType.DARWIN:
            subprocess.run(['osascript', '-e', 'tell app "System Events" to shut down'])
        else:
            subprocess.run(['shutdown', '-h', 'now'])
        
        return "Shutting down system, sir."
    
    @safe_execution
    def restart_system(self, confirmed: bool = False) -> str:
        """Restart system with confirmation"""
        if not confirmed:
            return "CONFIRM_RESTART: Are you sure you want to restart the system?"
        
        if self.os_type == OSType.WINDOWS:
            subprocess.run(['shutdown', '/r', '/t', '0'])
        elif self.os_type == OSType.DARWIN:
            subprocess.run(['osascript', '-e', 'tell app "System Events" to restart'])
        else:
            subprocess.run(['shutdown', '-r', 'now'])
        
        return "Restarting system, sir."
    
    @safe_execution
    def get_system_info(self) -> str:
        """Get system information"""
        cpu = psutil.cpu_percent(interval=1)
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        info = f"""System Status:
CPU: {cpu}%
Memory: {mem.percent}% ({mem.used / (1024**3):.1f}GB / {mem.total / (1024**3):.1f}GB)
Disk: {disk.percent}% ({disk.used / (1024**3):.1f}GB / {disk.total / (1024**3):.1f}GB)"""
        
        try:
            battery = psutil.sensors_battery()
            if battery:
                status = "charging" if battery.power_plugged else "discharging"
                info += f"\nBattery: {battery.percent}% ({status})"
        except Exception:
            pass
        
        return info
    
    @safe_execution
    def get_battery_status(self) -> str:
        """Get battery status"""
        try:
            battery = psutil.sensors_battery()
            if battery:
                status = "charging" if battery.power_plugged else "discharging"
                secs = battery.secsleft
                if isinstance(secs, (int, float)) and 0 < secs < 86400 * 7:
                    secs_i = round(secs)
                    time_left = f"{secs_i // 3600}h {(secs_i % 3600) // 60}m"
                else:
                    time_left = "calculating"
                return f"Battery: {battery.percent}%, {status}. Time remaining: {time_left}, sir."
            return "No battery detected, sir."
        except Exception as e:
            logger.error(f"Battery error: {e}")
            return "Battery information unavailable, sir."

# ============================================================================
# WEATHER SERVICE
# ============================================================================
class WeatherService:
    """Weather information service"""
    
    def __init__(self, config: ConfigManager):
        self.config = config
        self.api_key = config.get('weather_api_key')
        self.api_host = config.get('weather_api_host')
    
    _WMO_CODES = {
        0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
        45: "Foggy", 48: "Rime fog", 51: "Light drizzle", 53: "Drizzle", 55: "Dense drizzle",
        61: "Light rain", 63: "Moderate rain", 65: "Heavy rain",
        71: "Light snow", 73: "Snow", 75: "Heavy snow",
        80: "Rain showers", 81: "Moderate showers", 82: "Violent showers",
        95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Severe thunderstorm",
    }

    @timed
    def get_weather(self, city: Optional[str] = None) -> str:
        """Get weather information (RapidAPI when configured, else free Open-Meteo fallback)."""
        try:
            if not city:
                try:
                    import geocoder # type: ignore
                    g = geocoder.ip('me')
                    city = g.city if g.city else "Ludhiana"
                except Exception:
                    city = "Ludhiana"

            if self.api_key:
                url = f"https://{self.api_host}/current.json"
                headers = {
                    "X-RapidAPI-Key": self.api_key,
                    "X-RapidAPI-Host": self.api_host
                }
                params = {"q": city}
                response = requests.get(url, headers=headers, params=params, timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    location = data['location']['name']
                    temp_c = data['current']['temp_c']
                    condition = data['current']['condition']['text']
                    humidity = data['current']['humidity']
                    wind_kph = data['current']['wind_kph']
                    return f"Weather in {location}: {temp_c}°C, {condition}. Humidity: {humidity}%. Wind: {wind_kph} km/h, sir."

            # Free zero-key fallback via Open-Meteo
            geo_resp = requests.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={"name": city, "count": 1},
                timeout=5,
            )
            if geo_resp.status_code == 200:
                geo_hits = geo_resp.json().get("results") or []
                if geo_hits:
                    lat = geo_hits[0]["latitude"]
                    lon = geo_hits[0]["longitude"]
                    loc_name = geo_hits[0].get("name", city)
                    w_resp = requests.get(
                        "https://api.open-meteo.com/v1/forecast",
                        params={
                            "latitude": lat,
                            "longitude": lon,
                            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
                        },
                        timeout=5,
                    )
                    if w_resp.status_code == 200:
                        cur = w_resp.json().get("current", {})
                        temp_c = cur.get("temperature_2m")
                        hum = cur.get("relative_humidity_2m")
                        wind = cur.get("wind_speed_10m")
                        cond = self._WMO_CODES.get(cur.get("weather_code"), "Clear/Cloudy")
                        return f"Weather in {loc_name}: {temp_c}°C, {cond}. Humidity: {hum}%. Wind: {wind} km/h, sir."

            return "Weather API not configured and fallback lookup failed, sir." if not self.api_key else "Could not fetch weather data, sir."

        except Exception as e:
            logger.error(f"Weather error: {e}")
            return "Weather service unavailable, sir."

# ============================================================================
# COMMAND PROCESSOR
# ============================================================================
class CommandProcessor:
    """Advanced command processing with all features"""
    
    def __init__(self, jarvis_instance):
        self.jarvis = jarvis_instance
        self.executor = ThreadPoolExecutor(max_workers=4)
        self.pending_confirmation = None
        self._register_handlers()
    
    def _register_handlers(self):
        """Register command handlers"""
        self.handlers = {
            'time': self._handle_time,
            'date': self._handle_date,
            'weather': self._handle_weather,
            'open': self._handle_open_app,
            'close': self._handle_close_app,
            'minimize': self._handle_minimize,
            'maximize': self._handle_maximize,
            'video call': self._handle_whatsapp_video_call,
            'send message': self._handle_whatsapp_message,
            'message bhej': self._handle_whatsapp_message,
            'message kar': self._handle_whatsapp_message,
            'call': self._handle_whatsapp_call,
            'whatsapp': self._handle_whatsapp,
            'accept call': self._handle_accept_call,
            'decline call': self._handle_decline_call,
            'reject call': self._handle_decline_call,
            'end call': self._handle_end_call,
            'mute call': self._handle_mute_call,
            'speaker': self._handle_speaker_toggle,
            'call history': self._handle_call_history,
            'search': self._handle_search,
            'youtube': self._handle_youtube,
            'chatgpt': self._handle_chatgpt,
            'claude': self._handle_claude,
            'gemini': self._handle_gemini,
            'stackoverflow': self._handle_stackoverflow,
            'create file': self._handle_create_file,
            'write code': self._handle_write_code,
            'run program': self._handle_run_program,
            'generate code': self._handle_generate_code,
            'open in vscode': self._handle_open_vscode,
            'create folder': self._handle_create_folder,
            'rename': self._handle_rename,
            'move': self._handle_move,
            'delete': self._handle_delete,
            'search files': self._handle_search_files,
            'volume': self._handle_volume,
            'screenshot': self._handle_screenshot,
            'lock': self._handle_lock,
            'band ho': self._handle_jarvis_exit,
            'band hoja': self._handle_jarvis_exit,
            'exit jarvis': self._handle_jarvis_exit,
            'quit jarvis': self._handle_jarvis_exit,
            'close jarvis': self._handle_jarvis_exit,
            'turn yourself off': self._handle_jarvis_exit,
            'bye jarvis': self._handle_jarvis_exit,
            'mute jarvis': self._handle_voice_mute,
            'mute yourself': self._handle_voice_mute,
            'chup ho ja': self._handle_voice_mute,
            'silent ho ja': self._handle_voice_mute,
            'unmute jarvis': self._handle_voice_unmute,
            'unmute yourself': self._handle_voice_unmute,
            'bol sakte ho': self._handle_voice_unmute,
            'shutdown': self._handle_shutdown,
            'restart': self._handle_restart,
            'system': self._handle_system_info,
            'battery': self._handle_battery,
            'mode': self._handle_mode,
            'silent': self._handle_mode,
            'developer': self._handle_mode,
            'change voice': self._handle_change_voice,
            'list voices': self._handle_list_voices,
            'change language': self._handle_change_language,
            'detect language': self._handle_detect_language,
            'creator': self._handle_creator,
            'made': self._handle_creator,
            'who created you': self._handle_creator,
            'who are you': self._handle_identity,
            'what is your name': self._handle_identity,
        }
    
    def _handle_stop_music(self, cmd, cmd_lower):
        return self.jarvis.music_controller.stop()

    @staticmethod
    def _extract_music_query(cmd: str) -> str:
        return (cmd or "").strip()

    def _extract_after(self, text: str, *markers: str) -> Optional[str]:
        """Return text after the first case-insensitive marker, preserving original casing."""
        text_lower = text.lower()
        for marker in markers:
            idx = text_lower.find(marker.lower())
            if idx != -1:
                value = text[idx + len(marker):].strip()
                if value:
                    return value
        return None

    def process(self, command: str) -> Optional[str]:
        """Process command"""
        if not command:
            return None
        
        cmd_lower = command.lower()
        cmd_stripped = cmd_lower.strip(" .,!?")
        
        # Handle explicit confirmations without hijacking unrelated follow-up commands
        if self.pending_confirmation:
            confirm_words = {'yes', 'y', 'confirm', 'sure', 'ok', 'okay', 'proceed', 'do it'}
            cancel_words = {'no', 'n', 'cancel', 'abort', 'nevermind', 'never mind'}
            if cmd_stripped in confirm_words:
                result = self.pending_confirmation()
                self.pending_confirmation = None
                return result
            if cmd_stripped in cancel_words:
                self.pending_confirmation = None
                return "Operation cancelled, sir."
            self.pending_confirmation = None
        
        # Resolve references (it, that, this) using word boundaries so unrelated words are never corrupted
        resolved = self.jarvis.context_memory.resolve_reference(cmd_lower)
        resolved_cmd = command
        if resolved:
            cmd_lower = re.sub(r'\b(it|that|this)\b', lambda _m: resolved.lower(), cmd_lower)
            resolved_cmd = re.sub(r'\b(it|that|this)\b', lambda _m: resolved, command, flags=re.IGNORECASE)
        
        # Check for immediate stop-speaking / quiet commands (don't send to AI!)
        quiet_phrases = {
            "stop", "stope", "jarvis stop", "jarvis stope", "stop speaking",
            "quiet", "be quiet", "shut up", "chup", "ruko", "bas", "pause",
        }
        if cmd_stripped in quiet_phrases:
            if hasattr(self.jarvis, 'interrupt_speech'):
                self.jarvis.interrupt_speech()
            return ""

        # Check for explicit session-exit commands (do not intercept e.g. "stop music" or "stop song")
        exit_phrases = {
            "exit", "quit", "goodbye", "bye", "stop listening",
            "end session", "switch off", "jarvis switch off", "go to sleep",
        }
        if cmd_stripped in exit_phrases or re.search(r'\b(exit|quit|goodbye|bye|switch off)\b', cmd_stripped):
            return "SESSION_END"

        # Quick direct VS Code launch ("vs code", "vscode", "open vs code")
        if cmd_stripped in {"vs code", "vscode", "open vs code", "open vscode"}:
            return self._handle_open_vscode(resolved_cmd, cmd_lower)

        # Smart coding-to-VSCode intent (e.g. "write a code to find ... in python on vs code")
        if re.search(r'\b(write|create|make|generate)\b.*\b(code|program|script|function)\b', cmd_lower):
            return self._handle_write_code(resolved_cmd, cmd_lower)

        # Hindi / Hinglish quick command normalization
        if re.search(r'\b(kitne baje|time kya hua|time bata|samay kya)\b', cmd_lower):
            return self._handle_time(resolved_cmd, cmd_lower)
        if re.search(r'\b(aaj ki date|aaj kya tarikh|date kya hai)\b', cmd_lower):
            return self._handle_date(resolved_cmd, cmd_lower)
        if re.search(r'\b(gaana band|music band|song band)\b', cmd_lower):
            return self._handle_stop_music(resolved_cmd, cmd_lower)

        # Match longest/most-specific command keyword first using word boundaries
        for keyword, handler in sorted(self.handlers.items(), key=lambda kv: len(kv[0]), reverse=True):
            if re.search(rf'\b{re.escape(keyword)}\b', cmd_lower):
                if not self._should_trigger_handler(keyword, cmd_lower, cmd_stripped):
                    continue
                try:
                    return handler(resolved_cmd, cmd_lower)
                except Exception as e:
                    logger.error(f"Handler error: {e}")
                    return f"Error executing command: {str(e)}"
        
        # No handler matched - return None for AI processing
        return None

    def _should_trigger_handler(self, keyword: str, cmd_lower: str, cmd_stripped: str) -> bool:
        """Prevent single-word local handlers from hijacking natural conversational sentences."""
        if keyword == 'time':
            return cmd_stripped == 'time' or bool(re.search(
                r'\b(what\s+time|current\s+time|time\s+is\s+it|tell\s+me\s+the\s+time|what\'s\s+the\s+time)\b',
                cmd_lower,
            ))
        if keyword == 'date':
            return cmd_stripped == 'date' or bool(re.search(
                r'\b(what\s+date|today\'?s\s+date|current\s+date|what\s+is\s+the\s+date|date\s+today)\b',
                cmd_lower,
            ))
        if keyword == 'system':
            return cmd_stripped == 'system' or bool(re.search(
                r'\b(system\s+info|system\s+status|system\s+health|lock\s+system|shutdown\s+system|restart\s+system)\b',
                cmd_lower,
            ))
        if keyword == 'mode':
            return cmd_stripped == 'mode' or bool(re.search(
                r'\b(silent|night|idle|active|alert|developer|presentation|safe|normal|change|switch)\s+mode\b',
                cmd_lower,
            ))
        if keyword == 'made':
            return bool(re.search(r'\bwho\s+made\s+you\b', cmd_lower))
        if keyword == 'creator':
            return bool(re.search(r'\b(who\s+is\s+your\s+creator|your\s+creator|who\s+created)\b', cmd_lower))
        if keyword == 'open':
            return cmd_stripped == 'open' or cmd_lower.strip().startswith('open ')
        if keyword == 'close':
            return cmd_stripped == 'close' or cmd_lower.strip().startswith('close ')
        if keyword == 'play':
            return cmd_stripped == 'play' or cmd_lower.strip().startswith('play ')
        if keyword == 'move':
            return bool(re.search(r'\bmove\s+.+?\s+to\s+.+$', cmd_lower))
        if keyword == 'rename':
            return bool(re.search(r'\brename\s+.+?\s+to\s+.+$', cmd_lower))
        return True
    
    def _handle_time(self, cmd, cmd_lower):
        now = datetime.now()
        return f"The current time is {now.strftime('%I:%M %p')}, sir."
    
    def _handle_date(self, cmd, cmd_lower):
        now = datetime.now()
        return f"Today is {now.strftime('%A, %B %d, %Y')}, sir."
    
    def _handle_weather(self, cmd, cmd_lower):
        city = None
        if "in " in cmd_lower:
            city = cmd_lower.split("in ", 1)[1].strip()
        return self.jarvis.weather_service.get_weather(city)
    
    def _handle_open_app(self, cmd, cmd_lower):
        app = self._extract_after(cmd, "open ")
        if not app:
            return "What application would you like me to open, sir?"
        return self.jarvis.app_controller.open_application(app)
    
    def _handle_close_app(self, cmd, cmd_lower):
        app = self._extract_after(cmd, "close ")
        if not app:
            app = self.jarvis.context_memory.references.get('last_target')
            if not app:
                return "What would you like me to close, sir?"
        return self.jarvis.app_controller.close_application(app)
    
    def _handle_minimize(self, cmd, cmd_lower):
        return self.jarvis.app_controller.minimize_window()
    
    def _handle_maximize(self, cmd, cmd_lower):
        return self.jarvis.app_controller.maximize_window()
    
    def _handle_whatsapp(self, cmd, cmd_lower):
        if re.search(r'\bvideo\s+call\b', cmd_lower):
            return self._handle_whatsapp_video_call(cmd, cmd_lower)
        if re.search(r'\bcall\b', cmd_lower):
            return self._handle_whatsapp_call(cmd, cmd_lower)
        if re.search(r'\b(message|msg|bhej|bhejo)\b', cmd_lower):
            return self._handle_whatsapp_message(cmd, cmd_lower)
        return self.jarvis.whatsapp_controller.open_whatsapp()
    
    def _handle_whatsapp_message(self, cmd, cmd_lower):
        after_to = self._extract_after(cmd, " to ")
        if after_to and ":" in after_to:
            contact, message = after_to.split(":", 1)
            contact, message = contact.strip(), message.strip()
            if contact and message:
                return self.jarvis.whatsapp_controller.send_message(contact, message)

        # Hinglish: "Mom ko WhatsApp pe message bhej hello" / "Dad ko message kar I'm home"
        m_hi = re.search(
            r'(?:whatsapp\s+(?:pe|par)\s+)?(.+?)\s+ko\s+(?:whatsapp\s+(?:pe|par)\s+)?(?:message|msg)\s+(?:bhej|bhejo|send\s+kar|send\s+karo|kar|karo)\s+(.+)$',
            cmd,
            re.IGNORECASE,
        )
        if m_hi:
            contact = re.sub(r'^(?:jarvis|bhai|hey|please)\s+', '', m_hi.group(1), flags=re.IGNORECASE).strip()
            message = m_hi.group(2).strip()
            if contact and message:
                return self.jarvis.whatsapp_controller.send_message(contact, message)

        # Natural spoken English: "send message to Mom saying I am coming" / "send whatsapp message to Dad hello"
        m_en = re.search(
            r'(?:send\s+(?:a\s+)?(?:whatsapp\s+)?message|message|whatsapp)\s+(?:to\s+)?([a-zA-Z0-9 ._+()-]+?)\s+(?:saying|that|message)\s+(.+)$',
            cmd,
            re.IGNORECASE,
        )
        if m_en:
            contact, message = m_en.group(1).strip(), m_en.group(2).strip()
            if contact and message:
                return self.jarvis.whatsapp_controller.send_message(contact, message)

        # Fallback: "send message to Mom hello" (first word after 'to' is contact, rest is message)
        if after_to:
            parts = after_to.strip().split(None, 1)
            if len(parts) == 2 and parts[0] and parts[1]:
                return self.jarvis.whatsapp_controller.send_message(parts[0].strip(), parts[1].strip())

        return "Please say: send message to [contact] saying [message], sir."
    
    def _extract_whatsapp_contact(self, cmd: str, cmd_lower: str) -> str:
        """Extract contact name from English and Hinglish WhatsApp call commands."""
        # Hinglish: "WhatsApp pe Dad ko call laga" / "Mummy ko WhatsApp video call kar"
        m_hi = re.search(r'(?:whatsapp\s+(?:pe|par)\s+)?(.+?)\s+ko\s+(?:whatsapp\s+)?(?:video\s+)?call\b', cmd, re.IGNORECASE)
        if m_hi:
            cand = re.sub(r'^(?:jarvis|bhai|hey|please|open\s+whatsapp\s+and)\s+', '', m_hi.group(1), flags=re.IGNORECASE).strip()
            if cand:
                return WhatsAppController._clean_contact_name(cand)
        # English: "Call Dad on WhatsApp", "WhatsApp call Mom", "Video call Prabh on WhatsApp"
        m_en = re.search(r'(?:video\s+call|call)\s+(.+)$', cmd, re.IGNORECASE)
        if m_en:
            return WhatsAppController._clean_contact_name(m_en.group(1))
        return ""

    def _handle_whatsapp_call(self, cmd, cmd_lower):
        contact = self._extract_whatsapp_contact(cmd, cmd_lower)
        if contact:
            return self.jarvis.whatsapp_controller.make_call(contact, video=False)
        return "Who would you like me to call on WhatsApp, sir?"

    def _handle_whatsapp_video_call(self, cmd, cmd_lower):
        contact = self._extract_whatsapp_contact(cmd, cmd_lower)
        if contact:
            return self.jarvis.whatsapp_controller.make_call(contact, video=True)
        return "Who would you like to video call on WhatsApp, sir?"
    
    def _handle_accept_call(self, cmd, cmd_lower):
        return self.jarvis.whatsapp_controller.accept_call()
    
    def _handle_decline_call(self, cmd, cmd_lower):
        return self.jarvis.whatsapp_controller.decline_call()
    
    def _handle_end_call(self, cmd, cmd_lower):
        return self.jarvis.whatsapp_controller.end_call()
    
    def _handle_mute_call(self, cmd, cmd_lower):
        return self.jarvis.whatsapp_controller.mute_call()
    
    def _handle_speaker_toggle(self, cmd, cmd_lower):
        return self.jarvis.whatsapp_controller.speaker_toggle()
    
    def _handle_call_history(self, cmd, cmd_lower):
        return self.jarvis.whatsapp_controller.get_call_history()
    
    def _handle_search(self, cmd, cmd_lower):
        if "for " in cmd_lower:
            query = cmd_lower.split("for ", 1)[1].strip()
            return self.jarvis.web_automation.google_search(query)
        return "What would you like me to search for, sir?"
    
    def _handle_youtube(self, cmd, cmd_lower):
        # Compound: "Open YouTube and play Softly"
        m_play = re.search(r'\byoutube\s+and\s+play\s+(.+)$', cmd, re.IGNORECASE)
        if m_play:
            q = self._extract_music_query(f"play {m_play.group(1).strip()}")
            return self.jarvis.music_controller.search_and_play(q)
        query = None
        if "for " in cmd_lower:
            query = cmd.split("for ", 1)[1].strip()
        elif "youtube " in cmd_lower:
            tail = cmd.split("youtube ", 1)[1].strip()
            if tail and tail.lower() not in ('open', 'please'):
                query = tail
        if query:
            query = re.sub(r'[.?!]+$', '', query).strip()
        if query:
            return self.jarvis.web_automation.youtube_search(query)
        return self.jarvis.web_automation.open_url("https://www.youtube.com")
    
    def _handle_chatgpt(self, cmd, cmd_lower):
        return self.jarvis.web_automation.open_chatgpt()
    
    def _handle_claude(self, cmd, cmd_lower):
        return self.jarvis.web_automation.open_claude()
    
    def _handle_gemini(self, cmd, cmd_lower):
        return self.jarvis.web_automation.open_gemini()
    
    def _handle_stackoverflow(self, cmd, cmd_lower):
        if "for " in cmd_lower:
            problem = cmd_lower.split("for ", 1)[1].strip()
            return self.jarvis.web_automation.search_coding_problem(problem)
        return "What coding problem should I search for, sir?"
    
    def _handle_create_file(self, cmd, cmd_lower):
        filename = self._extract_after(cmd, " named ", " called ")
        if filename:
            result = self.jarvis.vscode_controller.create_file(filename)
            if isinstance(result, tuple):
                filepath, _lang = result
                return f"Created {filepath.name}, sir. Would you like me to open it in VS Code?"
            return str(result)
        return "Please specify a filename, sir."
    
    def _handle_write_code(self, cmd, cmd_lower):
        task = re.sub(
            r'\b(please|jarvis|on vs code|in vs code|on vscode|in vscode|making file|make file|create file)\b',
            '',
            cmd,
            flags=re.IGNORECASE,
        ).strip()
        if not task or len(task) < 4:
            return "Please specify what code you'd like me to write, sir."
        lang = 'python'
        for candidate, ext in [('javascript', '.js'), ('html', '.html'), ('css', '.css'), ('sql', '.sql'), ('java', '.java'), ('c++', '.cpp'), ('cpp', '.cpp')]:
            if candidate in cmd_lower:
                lang = 'cpp' if candidate == 'c++' else candidate
                break
        code = self.jarvis.vscode_controller.generate_code(self.jarvis.ai, task, language=lang)
        if not code or code.startswith(("I'm having trouble connecting", "That took a little too long", "Sir, OpenRouter AI")):
            return code or "Could not generate code right now, sir."
        # Strip markdown fences if the model wrapped the code
        fence_match = re.search(r'```(?:\w+)?\n([\s\S]*?)```', code or '')
        if fence_match:
            code = fence_match.group(1).strip()
        filename = f"jarvis_code_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        filepath, _ = self.jarvis.vscode_controller.create_file(filename, lang)
        self.jarvis.vscode_controller.write_code(filepath, code)
        self.jarvis.vscode_controller.open_in_vscode(filepath)
        return f"Done, sir! I created {filepath.name} and opened it in VS Code."

    def _handle_run_program(self, cmd, cmd_lower):
        return "Please specify which program to run, sir."

    def _handle_generate_code(self, cmd, cmd_lower):
        return self._handle_write_code(cmd, cmd_lower)
    
    def _handle_open_vscode(self, cmd, cmd_lower):
        return self.jarvis.app_controller.open_application('vscode')
    
    def _handle_create_folder(self, cmd, cmd_lower):
        foldername = self._extract_after(cmd, " named ", " called ")
        if foldername:
            return self.jarvis.file_manager.create_folder(foldername)
        return "Please specify a folder name, sir."
    
    def _handle_rename(self, cmd, cmd_lower):
        match = re.search(r'\brename\s+(.+?)\s+to\s+(.+)$', cmd, flags=re.IGNORECASE)
        if match:
            old_path, new_name = match.group(1).strip(), match.group(2).strip()
            return self.jarvis.file_manager.rename_file(old_path, new_name)
        return "Please specify what to rename and the new name, sir."
    
    def _handle_move(self, cmd, cmd_lower):
        match = re.search(r'\bmove\s+(.+?)\s+to\s+(.+)$', cmd, flags=re.IGNORECASE)
        if match:
            src, dst = match.group(1).strip(), match.group(2).strip()
            return self.jarvis.file_manager.move_file(src, dst)
        return "Please specify what to move and where, sir."
    
    def _handle_delete(self, cmd, cmd_lower):
        filepath = self._extract_after(cmd, "delete ")
        if filepath:
            result = self.jarvis.file_manager.delete_file(filepath)
            if result.startswith("CONFIRM_DELETE"):
                self.pending_confirmation = lambda fp=filepath: self.jarvis.file_manager.delete_file(fp, confirmed=True)
            return result
        return "What would you like me to delete, sir?"
    
    def _handle_search_files(self, cmd, cmd_lower):
        pattern = self._extract_after(cmd, "search files for ", "search files ")
        if pattern:
            return self.jarvis.file_manager.search_files(".", pattern)
        return "Please specify what files to search for, sir."
    
    def _handle_volume(self, cmd, cmd_lower):
        if "up" in cmd_lower or "increase" in cmd_lower or "raise" in cmd_lower:
            return self.jarvis.system_controller.volume_up()
        elif "down" in cmd_lower or "decrease" in cmd_lower or "lower" in cmd_lower:
            return self.jarvis.system_controller.volume_down()
        elif "mute" in cmd_lower:
            return self.jarvis.system_controller.mute_volume()
        return "Would you like me to adjust the volume, sir?"
    
    def _handle_screenshot(self, cmd, cmd_lower):
        return self.jarvis.system_controller.take_screenshot()
    
    def _handle_lock(self, cmd, cmd_lower):
        return self.jarvis.system_controller.lock_system()
    
    def _handle_shutdown(self, cmd, cmd_lower):
        result = self.jarvis.system_controller.shutdown_system()
        
        if result.startswith("CONFIRM_SHUTDOWN"):
            self.pending_confirmation = lambda: self.jarvis.system_controller.shutdown_system(confirmed=True)
        
        return result
    
    def _handle_restart(self, cmd, cmd_lower):
        result = self.jarvis.system_controller.restart_system()
        
        if result.startswith("CONFIRM_RESTART"):
            self.pending_confirmation = lambda: self.jarvis.system_controller.restart_system(confirmed=True)
        
        return result
    
    def _handle_system_info(self, cmd, cmd_lower):
        return self.jarvis.system_controller.get_system_info()
    
    def _handle_battery(self, cmd, cmd_lower):
        return self.jarvis.system_controller.get_battery_status()
    
    def _handle_mode(self, cmd, cmd_lower):
        if "silent" in cmd_lower:
            self.jarvis.set_mode(OperationMode.SILENT)
            return "Silent mode activated, sir. I'll keep my voice down."
        elif "night" in cmd_lower:
            self.jarvis.set_mode(OperationMode.NIGHT)
            return "Night mode activated, sir. Reducing volume and brightness for your comfort."
        elif "idle" in cmd_lower:
            self.jarvis.set_mode(OperationMode.IDLE)
            return "Idle mode activated, sir. I'll be quiet unless you need me."
        elif "active" in cmd_lower:
            self.jarvis.set_mode(OperationMode.ACTIVE)
            return "Active mode restored, sir. Ready for rapid response."
        elif "alert" in cmd_lower:
            self.jarvis.set_mode(OperationMode.ALERT)
            return "Alert mode activated, sir. Standing by for urgent commands."
        elif "developer" in cmd_lower:
            self.jarvis.set_mode(OperationMode.DEVELOPER)
            return "Developer mode activated, sir. Coding systems at full capacity."
        elif "presentation" in cmd_lower:
            self.jarvis.set_mode(OperationMode.PRESENTATION)
            return "Presentation mode activated, sir. Optimized for public speaking."
        elif "safe" in cmd_lower:
            self.jarvis.set_mode(OperationMode.SAFE)
            return "Safe mode activated, sir. High-risk operations will require additional confirmation."
        elif "normal" in cmd_lower:
            self.jarvis.set_mode(OperationMode.NORMAL)
            return "Normal mode activated, sir. All systems operating at standard parameters."
        return "Available modes: normal, active, idle, silent, night, alert, developer, presentation, safe, sir."
    
    def _handle_change_voice(self, cmd, cmd_lower):
        if " to " in cmd_lower:
            voice_name = cmd_lower.split("to ", 1)[1].strip()
            return self.jarvis.enhanced_speech_manager.set_voice(voice_name)
        return "Which voice would you like me to use, sir?"
    
    def _handle_list_voices(self, cmd, cmd_lower):
        voices = self.jarvis.enhanced_speech_manager.get_available_voices()
        if voices:
            return f"Available voices: {', '.join(voices)}, sir."
        return "Voice information unavailable, sir."
    
    def _handle_change_language(self, cmd, cmd_lower):
        if " to " in cmd_lower:
            language = cmd_lower.split("to ", 1)[1].strip()
            lang_code = self.jarvis.language_detector.get_language_code(language)
            self.jarvis.config.set('language', lang_code)
            self.jarvis.enhanced_speech_manager.set_language(lang_code)
            return f"Language changed to {language}, sir."
        langs = self.jarvis.language_detector.get_all_languages()
        return f"Supported languages: {', '.join(langs[:10])} and more, sir."
    
    def _handle_detect_language(self, cmd, cmd_lower):
        if " in " in cmd_lower:
            text = cmd_lower.split(" in ", 1)[1].strip()
            detected = self.jarvis.language_detector.detect_language(text)
            return f"Detected language: {detected}, sir."
        return "Please provide text to detect language, sir."
    
    def _handle_creator(self, cmd, cmd_lower):
        responses = [
            "I was created by Singh Industries, sir. My creator is Mr. Prabhnoor Singh.",
            "Singh Industries designed and developed me. Mr. Prabhnoor Singh is my creator, sir.",
            "Mr. Prabhnoor Singh of Singh Industries engineered every aspect of my intelligence, sir.",
            "I am a product of Singh Industries, created by Mr. Prabhnoor Singh, sir.",
        ]
        return random.choice(responses)
    
    def _handle_identity(self, cmd, cmd_lower):
        responses = [
            "I am JARVIS, Just A Rather Very Intelligent System, created by Mr. Prabhnoor Singh of Singh Industries, sir.",
            "My name is JARVIS. I was designed and built by Mr. Prabhnoor Singh at Singh Industries, sir.",
            "I'm JARVIS, your AI assistant, engineered by Mr. Prabhnoor Singh of Singh Industries, sir.",
        ]
        return random.choice(responses)

# ============================================================================
# ENHANCED COMMAND PROCESSOR
# ============================================================================
class EnhancedCommandProcessor(CommandProcessor):
    """Enhanced command processor with music and voice controls"""
    
    def __init__(self, jarvis_instance):
        super().__init__(jarvis_instance)
        self._register_enhanced_handlers()
    
    def _register_enhanced_handlers(self):
        """Register enhanced command handlers"""
        # Music and media handlers
        self.handlers.update({
            'play': self._handle_play,
            'play music': self._handle_play_music,
            'play song': self._handle_play_music,
            'gana chala': self._handle_play_music,
            'songs laga': self._handle_play_music,
            'song laga': self._handle_play_music,
            'ka gana': self._handle_play_music,
            'ke songs': self._handle_play_music,
            'call laga': self._handle_whatsapp_call,
            'call kar': self._handle_whatsapp_call,
            'video call kar': self._handle_whatsapp_video_call,
            'play youtube': self._handle_play_youtube,
            'play video': self._handle_play_video,
            'pause music': self._handle_pause_music,
            'pause song': self._handle_pause_music,
            'resume music': self._handle_resume_music,
            'resume song': self._handle_resume_music,
            'stop music': self._handle_stop_music,
            'stop song': self._handle_stop_music,
            'volume up': self._handle_volume_up_music,
            'volume down': self._handle_volume_down_music,
            'set volume': self._handle_set_volume,
            'what\'s playing': self._handle_now_playing,
            'current song': self._handle_now_playing,
            'next song': self._handle_next_song,
            'skip song': self._handle_next_song,
            'previous song': self._handle_previous_song,
            'previous track': self._handle_previous_song,
            'search music': self._handle_search_music,
            'trending music': self._handle_trending_music,
            'music history': self._handle_music_history,
            'mute': self._handle_voice_mute,
            'unmute': self._handle_unmute,
            'switch to': self._handle_switch_app,
            'previous app': self._handle_previous_app,
            'previous application': self._handle_previous_app,
            'switch back': self._handle_previous_app,
            'cancel task': self._handle_cancel_tasks,
            'cancel that': self._handle_cancel_tasks,
            'calculate': self._handle_calculate,
            'convert': self._handle_convert,
            'set timer': self._handle_timer,
            'take note': self._handle_take_note,
            'show notes': self._handle_show_notes,
            'remind me': self._handle_remind_me,
            'show reminders': self._handle_show_reminders,
            
            # Enhanced voice controls
            'human voice': self._handle_human_voice,
            'robot voice': self._handle_robot_voice,
            'natural voice': self._handle_human_voice,
            'slow speech': self._handle_slow_speech,
            'fast speech': self._handle_fast_speech,
            'change accent': self._handle_change_accent,
            'voice style': self._handle_voice_style,

            # V2 Diagnostics & feedback loop
            "it's not working": self._handle_diagnostics,
            "its not working": self._handle_diagnostics,
            "not working": self._handle_diagnostics,
            "run diagnostics": self._handle_diagnostics,
            "system diagnostics": self._handle_diagnostics,
            "health check": self._handle_diagnostics,
            "check apis": self._handle_diagnostics,
        })
    
    @staticmethod
    def _extract_music_query(cmd: str) -> str:
        """Extract clean artist/song/mood query from English and Hinglish commands."""
        text = re.sub(r'[.?!]+$', '', (cmd or "").strip())
        # Strip leading conversational prefixes
        text = re.sub(r'^(?:hey\s+|hi\s+|ok\s+|okay\s+)?(?:jarvis|bhai|bro|please)[,\s]+', '', text, flags=re.IGNORECASE).strip()
        # Hinglish: "<artist/song> ka gana chala" / "<artist> ke songs laga"
        m_hi = re.search(r'^(.+?)\s+(?:ka|ke|ki)\s+(?:gana|gaana|song|songs|music)\s*(?:chala|chalao|laga|lagao|bajao|play)?$', text, re.IGNORECASE)
        if m_hi:
            return m_hi.group(1).strip()
        # "Open YouTube and play Softly" -> "Softly"
        m_yt_play = re.search(r'\bopen\s+youtube\s+and\s+play\s+(.+)$', text, re.IGNORECASE)
        if m_yt_play:
            text = m_yt_play.group(1).strip()
        # Strip "play [music|song|video] [named|called]" prefix
        text = re.sub(r'^(?:please\s+)?play\s+(?:(?:some|a|the)\s+)?(?:music|song|songs|video)?\s*(?:named|called|of|by|for)?\s*', '', text, flags=re.IGNORECASE).strip()
        # Strip trailing "on youtube" / "on spotify"
        text = re.sub(r'\s+on\s+(?:youtube\s+music|youtube|spotify)\s*$', '', text, flags=re.IGNORECASE).strip()
        return text

    def _handle_play(self, cmd, cmd_lower):
        """Handle play command with Hinglish/English entity extraction and intelligent fallback."""
        if "spotify" in cmd_lower:
            query = self._extract_music_query(cmd)
            return self.jarvis.music_controller.play_spotify(query)
        if "music" in cmd_lower or "song" in cmd_lower or "gana" in cmd_lower or "gaana" in cmd_lower:
            return self._handle_play_music(cmd, cmd_lower)
        elif "video" in cmd_lower:
            return self._handle_play_video(cmd, cmd_lower)
        elif "youtube" in cmd_lower and "open youtube" not in cmd_lower:
            return self._handle_play_youtube(cmd, cmd_lower)

        query = self._extract_music_query(cmd)
        if query:
            return self.jarvis.music_controller.search_and_play(query)
        return "What would you like me to play, sir?"

    def _handle_play_music(self, cmd, cmd_lower):
        """Play music from Spotify/YouTube/Browser without ever passing empty queries."""
        query = self._extract_music_query(cmd)
        if "spotify" in cmd_lower:
            return self.jarvis.music_controller.play_spotify(query)
        if query and query.lower() not in ('music', 'song', 'songs', 'some music', 'a song', 'gana', 'gaana'):
            return self.jarvis.music_controller.search_and_play(query)
        if query and query.lower() in ('music', 'song', 'songs', 'some music', 'a song', 'gana', 'gaana'):
            return self.jarvis.music_controller.get_trending_music()
        return "What song would you like me to play, sir?"
    
    def _handle_play_youtube(self, cmd, cmd_lower):
        """Play YouTube video or audio"""
        if "play youtube" in cmd_lower:
            query = cmd_lower.replace("play youtube", "").strip()
            if query:
                return self.jarvis.music_controller.play_youtube(query, audio_only=False)
        
        return "What should I search on YouTube, sir?"
    
    def _handle_play_video(self, cmd, cmd_lower):
        """Play video"""
        if "play video" in cmd_lower:
            query = cmd_lower.replace("play video", "").strip()
            if query:
                return self.jarvis.music_controller.play_youtube(query, audio_only=False)
        
        return "What video would you like to watch, sir?"
    
    def _handle_pause_music(self, cmd, cmd_lower):
        """Pause music playback"""
        return self.jarvis.music_controller.pause()
    
    def _handle_resume_music(self, cmd, cmd_lower):
        """Resume music playback"""
        return self.jarvis.music_controller.resume()
    
    def _handle_stop_music(self, cmd, cmd_lower):
        """Stop music playback"""
        return self.jarvis.music_controller.stop()
    
    def _handle_volume_up_music(self, cmd, cmd_lower):
        """Increase music volume"""
        return self.jarvis.music_controller.volume_up()
    
    def _handle_volume_down_music(self, cmd, cmd_lower):
        """Decrease music volume"""
        return self.jarvis.music_controller.volume_down()
    
    def _handle_set_volume(self, cmd, cmd_lower):
        """Set specific volume level"""
        if "to " in cmd_lower:
            try:
                volume_str = cmd_lower.split("to ", 1)[1].strip()
                m_vol = re.search(r'\d+', volume_str)
                if not m_vol:
                    return "Please specify a volume level between 0 and 100, sir."
                volume = int(m_vol.group())
                return self.jarvis.music_controller.set_volume(volume)
            except Exception:
                return "Please specify a volume level between 0 and 100, sir."
        return "What volume level would you like, sir?"
    
    def _handle_now_playing(self, cmd, cmd_lower):
        """Get currently playing track"""
        return self.jarvis.music_controller.get_current_track()
    
    def _handle_next_song(self, cmd, cmd_lower):
        """Play next song"""
        return self.jarvis.music_controller.next_track()

    def _handle_previous_song(self, cmd, cmd_lower):
        """Play previous song"""
        return self.jarvis.music_controller.previous_track()

    def _handle_unmute(self, cmd, cmd_lower):
        if getattr(self.jarvis, 'voice_muted', False) or 'jarvis' in cmd_lower or 'mic' in cmd_lower or cmd_lower.strip() == 'unmute':
            return self._handle_voice_unmute(cmd, cmd_lower)
        return self.jarvis.system_controller.unmute_volume()

    def _handle_voice_mute(self, cmd, cmd_lower):
        if any(w in cmd_lower for w in ('system', 'volume', 'speaker', 'pc', 'laptop')):
            return self.jarvis.system_controller.mute_volume()
        self.jarvis.voice_muted = True
        self.jarvis.interrupt_speech()
        return "Muted, sir. Double-clap or say unmute anytime."

    def _handle_voice_unmute(self, cmd, cmd_lower):
        if any(w in cmd_lower for w in ('system', 'volume', 'speaker', 'pc', 'laptop')):
            return self.jarvis.system_controller.unmute_volume()
        self.jarvis.voice_muted = False
        return "Unmuted and listening, sir."

    def _handle_jarvis_exit(self, cmd, cmd_lower):
        self.jarvis.shutdown_requested = True
        self.jarvis.shutdown_flag = True
        return "Shutting down now, sir. Goodbye."

    def _handle_switch_app(self, cmd, cmd_lower):
        app = self._extract_after(cmd, "switch to ")
        if not app:
            return "Which application should I switch to, sir?"
        return self.jarvis.app_controller.switch_application(app)

    def _handle_previous_app(self, cmd, cmd_lower):
        return self.jarvis.app_controller.switch_to_previous_app()

    def _handle_cancel_tasks(self, cmd, cmd_lower):
        cancelled = self.jarvis.cancel_active_tasks()
        return f"Cancelled {cancelled} active task(s), sir." if cancelled else "No background tasks were running, sir."

    def _handle_calculate(self, cmd, cmd_lower):
        expr = self._extract_after(cmd, "calculate ")
        if not expr:
            return "What expression would you like me to calculate, sir?"
        return self.jarvis.productivity.calculate(expr)

    def _handle_convert(self, cmd, cmd_lower):
        m = re.search(r'convert\s+([0-9.]+)\s+([a-zA-Z]+)\s+(?:to|into)\s+([a-zA-Z]+)', cmd_lower)
        if m:
            return self.jarvis.productivity.convert_units(float(m.group(1)), m.group(2), m.group(3))
        return "Please say e.g. convert 10 km to miles, sir."

    def _handle_timer(self, cmd, cmd_lower):
        m = re.search(r'(\d+)\s*(second|seconds|sec|minute|minutes|min)', cmd_lower)
        if m:
            qty = float(m.group(1))
            secs = qty * 60 if m.group(2).startswith('min') else qty
            return self.jarvis.productivity.set_timer(secs, label="Voice Timer", on_complete=lambda lbl: self.jarvis.speak(f"{lbl} finished, sir."))
        return "For how many seconds or minutes should I set the timer, sir?"

    def _handle_take_note(self, cmd, cmd_lower):
        content = self._extract_after(cmd, "take note ", "note ")
        if not content:
            return "What would you like me to note down, sir?"
        return self.jarvis.productivity.add_note(content)

    def _handle_show_notes(self, cmd, cmd_lower):
        return self.jarvis.productivity.list_notes()

    def _handle_remind_me(self, cmd, cmd_lower):
        title = self._extract_after(cmd, "remind me to ", "remind me ")
        if not title:
            return "What should I remind you about, sir?"
        return self.jarvis.productivity.add_reminder(title)

    def _handle_show_reminders(self, cmd, cmd_lower):
        return self.jarvis.productivity.list_reminders()
    
    def _handle_search_music(self, cmd, cmd_lower):
        """Search for music"""
        if "for " in cmd_lower:
            query = cmd_lower.split("for ", 1)[1].strip()
            results = self.jarvis.music_controller.search_youtube(query, max_results=5)
            if results:
                response = f"Found {len(results)} results for '{query}':\n"
                for i, item in enumerate(results, 1):
                    response += f"{i}. {item['title']} - {item['uploader']}\n"
                return response
            return f"No results found for '{query}', sir."
        return "What would you like to search for, sir?"
    
    def _handle_trending_music(self, cmd, cmd_lower):
        """Get trending music"""
        return self.jarvis.music_controller.get_trending_music()
    
    def _handle_music_history(self, cmd, cmd_lower):
        """Get music history"""
        return self.jarvis.music_controller.get_music_history()
    
    def _handle_human_voice(self, cmd, cmd_lower):
        """Enable human-like voice"""
        return self.jarvis.enhanced_speech_manager.set_human_like_mode(True)
    
    def _handle_robot_voice(self, cmd, cmd_lower):
        """Enable robotic voice"""
        return self.jarvis.enhanced_speech_manager.set_human_like_mode(False)
    
    def _handle_slow_speech(self, cmd, cmd_lower):
        """Set slower speech rate"""
        self.jarvis.config.set('tts_rate', 140)
        if self.jarvis.os_type == OSType.WINDOWS and self.jarvis.enhanced_speech_manager.tts_engine:
            try:
                self.jarvis.enhanced_speech_manager.tts_engine.setProperty('rate', 140)
            except Exception:
                pass
        return "Speech rate set to slow, sir."
    
    def _handle_fast_speech(self, cmd, cmd_lower):
        """Set faster speech rate"""
        self.jarvis.config.set('tts_rate', 225)
        if self.jarvis.os_type == OSType.WINDOWS and self.jarvis.enhanced_speech_manager.tts_engine:
            try:
                self.jarvis.enhanced_speech_manager.tts_engine.setProperty('rate', 225)
            except Exception:
                pass
        return "Speech rate set to fast, sir."
    
    def _handle_change_accent(self, cmd, cmd_lower):
        """Change accent/voice"""
        if "to " in cmd_lower:
            accent = cmd_lower.split("to ", 1)[1].strip()
            return self.jarvis.enhanced_speech_manager.set_voice(accent)
        
        voices = self.jarvis.enhanced_speech_manager.get_available_voices()
        return f"Available voices: {', '.join(voices)}, sir."
    
    def _handle_voice_style(self, cmd, cmd_lower):
        """Change voice style"""
        styles = {
            'professional': {'rate': 185, 'volume': 0.9},
            'casual': {'rate': 170, 'volume': 0.85},
            'excited': {'rate': 215, 'volume': 1.0},
            'calm': {'rate': 150, 'volume': 0.75},
        }
        
        if "to " in cmd_lower:
            style = cmd_lower.split("to ", 1)[1].strip()
            if style in styles:
                params = styles[style]
                self.jarvis.config.set('tts_rate', int(params['rate']))
                if self.jarvis.os_type == OSType.WINDOWS and self.jarvis.enhanced_speech_manager.tts_engine:
                    try:
                        self.jarvis.enhanced_speech_manager.tts_engine.setProperty('rate', params['rate'])
                        self.jarvis.enhanced_speech_manager.tts_engine.setProperty('volume', params['volume'])
                    except Exception:
                        pass
                return f"Voice style changed to {style}, sir."
        
        return f"Available styles: {', '.join(styles.keys())}, sir."

    def _handle_diagnostics(self, cmd, cmd_lower):
        """Run full system & API diagnostics when user reports an issue."""
        if hasattr(self.jarvis, 'run_system_diagnostics'):
            return self.jarvis.run_system_diagnostics()
        return self.jarvis.system_controller.get_system_info()

# ============================================================================
# LOW-LATENCY AUDIO INPUT ENGINE (VAD + PRE-ROLL + BARGE-IN)
# ============================================================================
class AudioInputEngine:
    """PyAudio + NumPy VAD audio engine with spectral noise cancellation, main-voice isolation, and pre-roll."""

    SAMPLE_RATE = 16000
    FRAME_DURATION_MS = 30
    CHUNK_SIZE = int(SAMPLE_RATE * FRAME_DURATION_MS / 1000)  # 480 samples = 30ms
    FFT_SIZE = 512
    VOICE_LOW_HZ = 85.0
    VOICE_HIGH_HZ = 3800.0

    def __init__(self, config: ConfigManager):
        self.config = config
        self.noise_floor = 250.0
        self.band_noise_floor = 120.0
        self.denoised_noise_floor = 100.0
        self.main_voice_rms = 0.0
        self.noise_psd = None
        self.double_clap_detected_in_wait = False
        self.input_device_index: Optional[int] = None
        self.input_device_name: str = ""
        self.available = False
        self._pa = None
        self._stream = None
        self._lock = threading.Lock()
        self.audio_level_callback = None
        self._last_clap_trigger_time = 0.0
        self.last_capture_meta: Dict[str, Any] = {
            "speech_detected": False,
            "noise_interfered": False,
            "snr_db": 0.0,
            "duration_s": 0.0,
            "avg_rms": 0.0,
        }
        self._init_pyaudio()
        self._init_dsp_tables()

    def _init_dsp_tables(self):
        """Precompute FFT frequency bins, voice-band mask, and Parseval weights."""
        try:
            import numpy as np
            self._np = np
            freqs = np.fft.rfftfreq(self.FFT_SIZE, d=1.0 / float(self.SAMPLE_RATE))
            self._fft_freqs = freqs
            self._voice_bin_mask = (freqs >= self.VOICE_LOW_HZ) & (freqs <= self.VOICE_HIGH_HZ)

            # Smooth bandpass mask (60-4200 Hz passband, 1.0 across 100-3600 Hz)
            bp = np.zeros_like(freqs, dtype=np.float32)
            for idx, f in enumerate(freqs):
                if 100.0 <= f <= 3600.0:
                    bp[idx] = 1.0
                elif 60.0 <= f < 100.0:
                    bp[idx] = 0.5 * (1.0 - math.cos(math.pi * (f - 60.0) / 40.0))
                elif 3600.0 < f <= 4200.0:
                    bp[idx] = 0.5 * (1.0 + math.cos(math.pi * (f - 3600.0) / 600.0))
            self._bandpass_mask = bp

            # RFFT Parseval weights (DC & Nyquist have weight 1, interior bins weight 2)
            pw = np.full(freqs.shape[0], 2.0, dtype=np.float32)
            pw[0] = 1.0
            pw[-1] = 1.0
            self._parseval_weights = pw
            self._hann_win = np.hanning(self.FFT_SIZE).astype(np.float32)
        except Exception:
            self._fft_freqs = None
            self._voice_bin_mask = None
            self._bandpass_mask = None
            self._parseval_weights = None
            self._hann_win = None

    def _ensure_dsp(self):
        if not hasattr(self, '_np') or self._np is None:
            import numpy as np
            self._np = np
        if not hasattr(self, '_voice_bin_mask') or self._voice_bin_mask is None:
            self._init_dsp_tables()

    def _select_best_input_device(self) -> Optional[int]:
        """Select a real microphone device and avoid loopback devices like Stereo Mix."""
        if not self._pa:
            return None
        loopback_keywords = ("stereo mix", "what u hear", "loopback", "wave out", "virtual audio", "vb-audio")
        preferred_keywords = ("microphone array", "microphone", "mic", "headset", "webcam", "usb audio")

        configured_idx = self.config.get("mic_device_index", None) if hasattr(self, "config") and self.config else None
        if isinstance(configured_idx, int) and configured_idx >= 0:
            try:
                info = self._pa.get_device_info_by_index(configured_idx)
                if info and info.get("maxInputChannels", 0) > 0:
                    self.input_device_name = str(info.get("name", ""))
                    return configured_idx
            except Exception:
                pass

        best_idx = None
        best_score = -999
        best_name = ""
        try:
            default_info = self._pa.get_default_input_device_info()
            default_idx = int(default_info.get("index", -1)) if default_info else -1
        except Exception:
            default_idx = -1

        try:
            count = self._pa.get_device_count()
            for idx in range(count):
                try:
                    info = self._pa.get_device_info_by_index(idx)
                except Exception:
                    continue
                if not info or info.get("maxInputChannels", 0) <= 0:
                    continue
                name = str(info.get("name", ""))
                name_low = name.lower()
                host_api = int(info.get("hostApi", 0))

                score = 0
                if any(bad in name_low for bad in loopback_keywords):
                    score -= 100
                if any(good in name_low for good in preferred_keywords):
                    score += 50
                if "microphone array" in name_low:
                    score += 20
                if idx == default_idx:
                    score += 15
                if host_api == 0:  # Prefer primary MME host API for 16kHz compatibility on Windows
                    score += 10
                if "sound mapper" in name_low or "primary sound capture" in name_low:
                    score -= 15

                if score > best_score:
                    best_score = score
                    best_idx = idx
                    best_name = name
        except Exception:
            return default_idx if default_idx >= 0 else None

        if best_idx is not None:
            self.input_device_name = best_name
            logger.info(f"AudioInputEngine selected mic [{best_idx}]: {best_name}")
            return best_idx
        return default_idx if default_idx >= 0 else None

    def _init_pyaudio(self):
        try:
            import pyaudio
            import numpy as np
            self._pyaudio = pyaudio
            self._np = np
            self._pa = pyaudio.PyAudio()
            self.input_device_index = self._select_best_input_device()
            if self.input_device_index is not None:
                info = self._pa.get_device_info_by_index(self.input_device_index)
            else:
                info = self._pa.get_default_input_device_info()
            channels = info.get('maxInputChannels', 0) if info else 0
            self.available = isinstance(channels, (int, float)) and channels > 0
        except Exception as e:
            logger.debug(f"AudioInputEngine PyAudio unavailable ({e})")
            self.available = False

    def _open_stream(self):
        if not self.available or not self._pa:
            return None
        try:
            if self._stream is not None:
                try:
                    self._stream.stop_stream()
                    self._stream.close()
                except Exception:
                    pass
            open_kwargs: Dict[str, Any] = {
                "format": self._pyaudio.paInt16,
                "channels": 1,
                "rate": self.SAMPLE_RATE,
                "input": True,
                "frames_per_buffer": self.CHUNK_SIZE,
            }
            if getattr(self, "input_device_index", None) is not None:
                open_kwargs["input_device_index"] = self.input_device_index
            self._stream = self._pa.open(**open_kwargs)
            return self._stream
        except Exception as e:
            logger.warning(f"Mic stream open failed: {e}")
            self._stream = None
            return None

    def _frame_stats(self, data: bytes) -> Tuple[float, float]:
        self._ensure_dsp()
        samples = self._np.frombuffer(data, dtype=self._np.int16).astype(self._np.float32)
        if samples.size == 0:
            return 0.0, 0.0
        samples = samples - self._np.mean(samples)  # DC-offset removal
        rms = float(self._np.sqrt(self._np.mean(samples * samples)))
        peak = float(self._np.max(self._np.abs(samples)))
        return rms, peak

    def _frame_zcr(self, data: bytes) -> float:
        """Zero-crossing rate (0.0 to 1.0) to separate human speech from rumble/hiss."""
        self._ensure_dsp()
        samples = self._np.frombuffer(data, dtype=self._np.int16).astype(self._np.float32)
        if samples.size < 2:
            return 0.0
        samples = samples - self._np.mean(samples)
        signs = self._np.signbit(samples)
        crossings = self._np.sum(signs[1:] != signs[:-1])
        return float(crossings) / float(samples.size - 1)

    def _analyze_frame(self, data: bytes):
        """Return (raw_rms, denoised_voice_rms, voice_band_ratio, zcr, weighted_psd)."""
        self._ensure_dsp()
        np = self._np
        samples = np.frombuffer(data, dtype=np.int16).astype(np.float32)
        if samples.size < 2:
            return 0.0, 0.0, 0.0, 0.0, None
        samples = samples - np.mean(samples)
        raw_rms = float(np.sqrt(np.mean(samples * samples)))

        signs = np.signbit(samples)
        zcr = float(np.sum(signs[1:] != signs[:-1])) / float(samples.size - 1)

        spec = np.fft.rfft(samples, n=self.FFT_SIZE)
        mag2 = (spec.real * spec.real + spec.imag * spec.imag)
        weighted_psd = mag2 * self._parseval_weights

        denom = float(self.FFT_SIZE * samples.size)
        total_energy = float(np.sum(weighted_psd))
        voice_energy = float(np.sum(weighted_psd[self._voice_bin_mask]))
        voice_band_ratio = voice_energy / max(total_energy, 1e-9)

        noise_psd = getattr(self, 'noise_psd', None)
        if noise_psd is not None and noise_psd.shape == weighted_psd.shape:
            clean_psd = np.maximum(0.0, weighted_psd - 1.2 * noise_psd)
            denoised_voice_energy = float(np.sum(clean_psd[self._voice_bin_mask]))
        else:
            denoised_voice_energy = voice_energy

        denoised_voice_rms = float(math.sqrt(max(0.0, denoised_voice_energy / denom)))
        return raw_rms, denoised_voice_rms, voice_band_ratio, zcr, weighted_psd

    def _is_speech_like(self, data: bytes, rms: float, speech_thresh: float) -> bool:
        """Verify energy above threshold, human-speech ZCR band, and voice-band spectral concentration."""
        if rms < speech_thresh:
            return False
        _, _, voice_band_ratio, zcr, _ = self._analyze_frame(data)
        return (0.012 <= zcr <= 0.45) and (voice_band_ratio >= 0.30)

    def is_clap_frame(self, data: bytes, sensitivity: float = 1.0) -> bool:
        """Detect a sharp percussive clap transient (high peak + high crest factor)."""
        rms, peak = self._frame_stats(data)
        if rms <= 0.0:
            return False
        sens = max(0.4, min(2.0, float(sensitivity)))
        peak_thresh = max(self.noise_floor * 7.0, 12000.0) / sens
        crest_factor = peak / max(rms, 1.0)
        return peak >= peak_thresh and crest_factor >= 5.5

    def detect_single_clap(self, timeout: float = 0.35, cooldown: float = 2.5, cancel_event: Optional[threading.Event] = None) -> bool:
        """Detect a genuine isolated clap with cooldown & post-clap decay check to avoid speech false triggers."""
        if not self.available or not self.config.get('clap_shutdown_enabled', True):
            return False
        now = time.time()
        if now - self._last_clap_trigger_time < cooldown:
            return False
        with self._lock:
            stream = self._stream if (self._stream and self._stream.is_active()) else self._open_stream()
            if not stream:
                return False
            sensitivity = float(self.config.get('clap_sensitivity', 1.0))
            max_frames = max(4, int(timeout * 1000 / self.FRAME_DURATION_MS))
            for idx in range(max_frames):
                if cancel_event and cancel_event.is_set():
                    return False
                try:
                    data = stream.read(self.CHUNK_SIZE, exception_on_overflow=False)
                except Exception:
                    return False
                if self.is_clap_frame(data, sensitivity):
                    # Verify percussive decay (next 2 frames drop below sustained speech/clap peak)
                    decayed = True
                    for _ in range(2):
                        try:
                            nxt = stream.read(self.CHUNK_SIZE, exception_on_overflow=False)
                            _, nxt_peak = self._frame_stats(nxt)
                            if nxt_peak > max(self.noise_floor * 7.0, 3200.0):
                                decayed = False
                        except Exception:
                            break
                    if decayed:
                        self._last_clap_trigger_time = time.time()
                        return True
            return False

    def detect_double_clap(self, timeout: float = 0.85, cancel_event: Optional[threading.Event] = None) -> bool:
        """Low-CPU passive listener for two consecutive claps within 0.16s–0.85s."""
        if not self.available or not self.config.get('double_clap_enabled', True):
            return False
        with self._lock:
            stream = self._stream if (self._stream and self._stream.is_active()) else self._open_stream()
            if not stream:
                return False
            sensitivity = float(self.config.get('clap_sensitivity', 1.0))
            max_frames = max(10, int(timeout * 1000 / self.FRAME_DURATION_MS))
            clap_times: List[float] = []
            cooldown_until = 0.0
            for _ in range(max_frames):
                if cancel_event and cancel_event.is_set():
                    return False
                try:
                    data = stream.read(self.CHUNK_SIZE, exception_on_overflow=False)
                except Exception:
                    return False
                now = time.time()
                if now < cooldown_until:
                    continue
                if self.is_clap_frame(data, sensitivity):
                    clap_times.append(now)
                    cooldown_until = now + 0.15  # Debounce single clap decay
                    if len(clap_times) >= 2:
                        delta = clap_times[-1] - clap_times[-2]
                        if 0.16 <= delta <= 0.85:
                            return True
                        clap_times = [clap_times[-1]]
            return False

    def _emit_level(self, rms: float):
        if self.audio_level_callback:
            # Normalize relative to conversational speech (~3500 RMS)
            norm = min(1.0, max(0.0, (rms - self.noise_floor * 0.6) / 3200.0))
            try:
                self.audio_level_callback(norm)
            except Exception:
                pass

    def calibrate(self, duration: float = 0.6):
        if not self.available:
            return
        self._ensure_dsp()
        with self._lock:
            stream = self._open_stream()
            if not stream:
                return
            frames = max(5, int((duration * 1000) / self.FRAME_DURATION_MS))
            raw_rms_vals = []
            band_rms_vals = []
            psds = []
            for _ in range(frames):
                try:
                    data = stream.read(self.CHUNK_SIZE, exception_on_overflow=False)
                    raw_rms, band_rms, _, _, weighted_psd = self._analyze_frame(data)
                    raw_rms_vals.append(raw_rms)
                    band_rms_vals.append(band_rms)
                    if weighted_psd is not None:
                        psds.append(weighted_psd)
                except Exception:
                    break
            if raw_rms_vals:
                np = self._np
                median_raw = float(np.median(raw_rms_vals))
                median_band = float(np.median(band_rms_vals)) if band_rms_vals else median_raw
                self.noise_floor = max(120.0, min(median_raw * 1.3, 1400.0))
                self.band_noise_floor = max(60.0, min(median_band * 1.25, 900.0))
                if psds:
                    self.noise_psd = np.percentile(np.stack(psds, axis=0), 40, axis=0).astype(np.float32)
                    # Measure residual denoised noise floor AFTER spectral subtraction
                    denom = float(self.FFT_SIZE * self.CHUNK_SIZE)
                    res_vals = []
                    for p in psds:
                        clean_p = np.maximum(0.0, p - 1.2 * self.noise_psd)
                        e_v = float(np.sum(clean_p[self._voice_bin_mask]))
                        res_vals.append(math.sqrt(max(0.0, e_v / denom)))
                    self.denoised_noise_floor = max(45.0, min(float(np.median(res_vals)) * 1.35, 320.0))
                logger.info(
                    f"AudioInputEngine calibrated noise_floor={self.noise_floor:.1f}, "
                    f"band_noise_floor={self.band_noise_floor:.1f}, "
                    f"denoised_noise_floor={self.denoised_noise_floor:.1f}"
                )

    def _denoise_utterance(self, pcm_arr):
        """Apply voice-band bandpass + spectral subtraction + gentle AGC to isolate the main voice."""
        self._ensure_dsp()
        np = self._np
        if pcm_arr.size == 0:
            return pcm_arr

        # Remove DC offset first
        x = pcm_arr.astype(np.float32) - float(np.mean(pcm_arr))
        if x.size < self.FFT_SIZE:
            return np.clip(x, -32768, 32767).astype(np.int16)

        hop = self.FFT_SIZE // 2  # 50% overlap (256 samples)
        win = self._hann_win
        pad_len = (hop - ((x.size - self.FFT_SIZE) % hop)) % hop
        x_padded = np.pad(x, (hop, hop + pad_len), mode='constant')

        out = np.zeros_like(x_padded, dtype=np.float32)
        win_sum = np.zeros_like(x_padded, dtype=np.float32)

        noise_psd = getattr(self, 'noise_psd', None)
        # Scale noise_psd from 480-sample rectangular frame to 512-sample Hann frame
        hann_energy_ratio = float(np.sum(win * win)) / float(self.CHUNK_SIZE)
        scaled_noise = (noise_psd * hann_energy_ratio) if (noise_psd is not None and noise_psd.shape[0] == (self.FFT_SIZE // 2 + 1)) else None

        bp_mask = self._bandpass_mask
        pw = self._parseval_weights
        alpha = 0.85  # Gentle spectral subtraction preserves natural speech clarity for STT
        spectral_floor = 0.20

        for start in range(0, x_padded.size - self.FFT_SIZE + 1, hop):
            frame = x_padded[start:start + self.FFT_SIZE] * win
            spec = np.fft.rfft(frame)
            mag2 = (spec.real * spec.real + spec.imag * spec.imag) * pw

            if scaled_noise is not None:
                gain = (mag2 - alpha * scaled_noise) / (mag2 + 1e-6)
                gain = np.clip(gain, spectral_floor, 1.0)
                # 3-bin spectral smoothing to prevent musical-noise artifacts
                if gain.size >= 3:
                    smoothed = gain.copy()
                    smoothed[1:-1] = 0.2 * gain[:-2] + 0.6 * gain[1:-1] + 0.2 * gain[2:]
                    gain = smoothed
            else:
                gain = np.ones_like(mag2, dtype=np.float32)

            total_gain = gain * bp_mask
            clean_frame = np.fft.irfft(spec * total_gain, n=self.FFT_SIZE)
            out[start:start + self.FFT_SIZE] += clean_frame * win
            win_sum[start:start + self.FFT_SIZE] += win * win

        valid = win_sum > 1e-6
        out[valid] /= win_sum[valid]
        cleaned = out[hop:hop + x.size]

        # Gentle AGC: bring quiet/distant main voice up to a clear level without clipping
        rms = float(np.sqrt(np.mean(cleaned * cleaned))) if cleaned.size > 0 else 0.0
        peak = float(np.max(np.abs(cleaned))) if cleaned.size > 0 else 0.0
        if 30.0 < rms < 2200.0 and peak > 0.0:
            target_gain = min(2600.0 / rms, 4.0, 28000.0 / peak)
            if target_gain > 1.05:
                cleaned = cleaned * target_gain

        return np.clip(cleaned, -32768, 32767).astype(np.int16)

    def capture_utterance(
        self,
        timeout: float = 5.0,
        phrase_limit: float = 15.0,
        on_speech_start=None,
        cancel_event: Optional[threading.Event] = None,
    ):
        """Listen with pre-roll ring buffer, spectral noise cancellation, and main-voice isolation."""
        if not self.available or not SPEECH_AVAILABLE:
            return None
        self._ensure_dsp()
        self.double_clap_detected_in_wait = False

        with self._lock:
            stream = self._stream if (self._stream and self._stream.is_active()) else self._open_stream()
            if not stream:
                # Reconnect attempt
                self._init_pyaudio()
                stream = self._open_stream()
                if not stream:
                    return None

            # Drain stale buffered audio (e.g. from TTS tail) so VAD starts on fresh live mic input
            if hasattr(stream, "get_read_available"):
                try:
                    for _ in range(150):
                        if stream.get_read_available() < self.CHUNK_SIZE:
                            break
                        stream.read(self.CHUNK_SIZE, exception_on_overflow=False)
                except Exception:
                    pass

            pre_roll = deque(maxlen=15)  # ~450ms pre-roll prevents clipping first words
            voiced_frames: List[bytes] = []
            speech_started = False
            speech_onset_count = 0
            silence_frames = 0
            zero_frames = 0
            reconnected_zero = False
            clap_times: List[float] = []
            clap_cooldown_until = 0.0
            clap_enabled = bool(self.config.get('double_clap_enabled', True))
            clap_sens = float(self.config.get('clap_sensitivity', 1.0))
            silence_limit_frames = max(15, int(self.config.get('vad_silence_duration', 0.9) * 1000 / self.FRAME_DURATION_MS))
            max_wait_frames = max(10, int(timeout * 1000 / self.FRAME_DURATION_MS))
            max_phrase_frames = max(30, int(phrase_limit * 1000 / self.FRAME_DURATION_MS))

            def _compute_thresh() -> float:
                res_floor = getattr(self, 'denoised_noise_floor', 100.0)
                base = max(res_floor * 1.75, 160.0)
                return min(base, 560.0)

            def _compute_silence_thresh(sp_th: float) -> float:
                res_floor = getattr(self, 'denoised_noise_floor', 100.0)
                return max(res_floor * 1.25, sp_th * 0.72)

            speech_thresh = _compute_thresh()
            silence_thresh = _compute_silence_thresh(speech_thresh)

            wait_count = 0
            phrase_count = 0
            speech_rms_vals: List[float] = []
            self.last_capture_meta = {
                "speech_detected": False,
                "noise_interfered": self.band_noise_floor > 600.0,
                "snr_db": 0.0,
                "duration_s": 0.0,
                "avg_rms": 0.0,
            }
            try:
                while True:
                    if cancel_event and cancel_event.is_set():
                        return None
                    try:
                        data = stream.read(self.CHUNK_SIZE, exception_on_overflow=False)
                    except OSError as e:
                        logger.warning(f"Mic read error ({e}), reconnecting...")
                        stream = self._open_stream()
                        if not stream:
                            return None
                        continue

                    raw_rms, denoised_rms, band_ratio, zcr, weighted_psd = self._analyze_frame(data)
                    if raw_rms == 0.0:
                        zero_frames += 1
                        if zero_frames >= 20 and not reconnected_zero:
                            reconnected_zero = True
                            zero_frames = 0
                            logger.warning("Mic stream returning silence; reconnecting stream...")
                            stream = self._open_stream()
                            if not stream:
                                return None
                            continue
                    else:
                        zero_frames = 0

                    self._emit_level(max(denoised_rms, raw_rms * 0.5))

                    if not speech_started:
                        pre_roll.append(data)
                        wait_count += 1

                        # Inline double-clap detection while waiting (zero blind gap)
                        now_t = time.time()
                        if clap_enabled and now_t >= clap_cooldown_until and self.is_clap_frame(data, clap_sens):
                            clap_times.append(now_t)
                            clap_cooldown_until = now_t + 0.16
                            if len(clap_times) >= 2:
                                delta = clap_times[-1] - clap_times[-2]
                                if 0.16 <= delta <= 0.85:
                                    self.double_clap_detected_in_wait = True
                                    return None
                                clap_times = [clap_times[-1]]

                        # Adapt noise profile only on genuinely quiet, non-speech frames
                        if denoised_rms < speech_thresh * 0.70 and band_ratio < 0.75:
                            res_floor = getattr(self, 'denoised_noise_floor', 100.0)
                            alpha_res = 0.12 if denoised_rms < res_floor else 0.02
                            self.denoised_noise_floor = max(
                                45.0,
                                min(320.0, (1.0 - alpha_res) * res_floor + alpha_res * max(35.0, denoised_rms)),
                            )
                            self.band_noise_floor = max(
                                60.0,
                                min(900.0, 0.95 * self.band_noise_floor + 0.05 * max(50.0, denoised_rms)),
                            )
                            self.noise_floor = max(
                                120.0,
                                min(1400.0, 0.95 * self.noise_floor + 0.05 * max(100.0, raw_rms)),
                            )
                            if weighted_psd is not None:
                                if self.noise_psd is None or self.noise_psd.shape != weighted_psd.shape:
                                    self.noise_psd = weighted_psd.copy()
                                else:
                                    self.noise_psd = 0.94 * self.noise_psd + 0.06 * weighted_psd
                            speech_thresh = _compute_thresh()
                            silence_thresh = _compute_silence_thresh(speech_thresh)

                        # Main-voice foreground gate: require speech-band energy, vocal ZCR, and foreground prominence
                        fg_floor = speech_thresh
                        if self.main_voice_rms > 400.0 and getattr(self, 'denoised_noise_floor', 100.0) > 120.0:
                            fg_floor = max(speech_thresh, min(self.main_voice_rms * 0.14, 420.0))

                        is_fg_speech = (
                            denoised_rms >= fg_floor
                            and (0.012 <= zcr <= 0.45)
                            and (band_ratio >= 0.30)
                        )

                        if is_fg_speech:
                            speech_onset_count += 1
                            if speech_onset_count >= 2:  # ~60ms responsive main-voice onset
                                speech_started = True
                                voiced_frames.extend(pre_roll)
                                speech_rms_vals.append(denoised_rms)
                                if on_speech_start:
                                    on_speech_start()
                        else:
                            speech_onset_count = 0

                        if wait_count >= max_wait_frames:
                            return None
                    else:
                        voiced_frames.append(data)
                        phrase_count += 1
                        if denoised_rms >= silence_thresh and band_ratio >= 0.25:
                            silence_frames = 0
                            speech_rms_vals.append(denoised_rms)
                        else:
                            silence_frames += 1

                        if silence_frames >= silence_limit_frames or phrase_count >= max_phrase_frames:
                            break
            finally:
                self._emit_level(0.0)

            # Require meaningful speech length (> ~180ms beyond pre-roll) to avoid phantom STT calls
            if len(voiced_frames) < 16 or not speech_rms_vals:
                return None

            avg_rms = float(sum(speech_rms_vals) / max(1, len(speech_rms_vals)))
            snr_db = 20.0 * math.log10(max(avg_rms, 1.0) / max(self.band_noise_floor, 60.0))
            if snr_db >= 5.0:
                self.main_voice_rms = (
                    avg_rms if self.main_voice_rms <= 0.0
                    else (0.75 * self.main_voice_rms + 0.25 * avg_rms)
                )

            self.last_capture_meta = {
                "speech_detected": True,
                "noise_interfered": snr_db < 6.5 or self.band_noise_floor > 600.0,
                "snr_db": round(snr_db, 1),
                "duration_s": round(len(voiced_frames) * self.FRAME_DURATION_MS / 1000.0, 2),
                "avg_rms": round(avg_rms, 1),
            }

            raw_pcm = b"".join(voiced_frames)
            pcm_arr = self._np.frombuffer(raw_pcm, dtype=self._np.int16)
            if pcm_arr.size > 0:
                cleaned_arr = self._denoise_utterance(pcm_arr)
                raw_pcm = cleaned_arr.tobytes()
            return sr.AudioData(raw_pcm, self.SAMPLE_RATE, 2)

    def detect_barge_in(self, stop_check) -> bool:
        """Monitor mic during TTS playback; returns True only on loud sustained foreground speech."""
        if not self.available or not self.config.get('barge_in_enabled', True):
            return False
        self._ensure_dsp()
        with self._lock:
            stream = self._stream if (self._stream and self._stream.is_active()) else self._open_stream()
            if not stream:
                return False
            mult = float(self.config.get('barge_in_threshold', 2.4))
            res_floor = getattr(self, 'denoised_noise_floor', 100.0)
            barge_thresh = max(res_floor * max(mult * 2.5, 6.0), 4800.0)
            consecutive = 0
            while stop_check():
                try:
                    data = stream.read(self.CHUNK_SIZE, exception_on_overflow=False)
                except Exception:
                    return False
                _, denoised_rms, band_ratio, zcr, _ = self._analyze_frame(data)
                if denoised_rms >= barge_thresh and (0.012 <= zcr <= 0.45) and band_ratio >= 0.42:
                    consecutive += 1
                    if consecutive >= 10:  # ~300ms sustained loud speech avoids speaker-echo self-interrupts
                        return True
                else:
                    consecutive = max(0, consecutive - 1)
            return False

    def close(self):
        with self._lock:
            if self._stream is not None:
                try:
                    self._stream.stop_stream()
                    self._stream.close()
                except Exception:
                    pass
                self._stream = None
            if self._pa is not None:
                try:
                    self._pa.terminate()
                except Exception:
                    pass
                self._pa = None


class ListeningAnalyzer:
    """Lightweight per-session diagnostic tracker for speech recognition quality & noise interference."""

    def __init__(self, maxlen: int = 100):
        self.records: deque = deque(maxlen=maxlen)

    def record(
        self,
        heard_text: Optional[str],
        confidence: float = 0.0,
        meaningful_speech: bool = False,
        noise_interfered: bool = False,
        sentence_complete: bool = True,
        intent_understood: bool = True,
        failed_reason: str = "",
        snr_db: float = 0.0,
        recognition_ms: float = 0.0,
    ) -> Dict[str, Any]:
        entry = {
            "timestamp": datetime.now().isoformat(),
            "heard_text": heard_text or "",
            "failed_reason": failed_reason,
            "confidence": round(float(confidence), 3),
            "meaningful_speech": meaningful_speech,
            "noise_interfered": noise_interfered,
            "sentence_complete": sentence_complete,
            "intent_understood": intent_understood,
            "snr_db": round(float(snr_db), 1),
            "recognition_ms": round(float(recognition_ms), 1),
        }
        self.records.append(entry)
        return entry

    def get_recent(self, limit: int = 10) -> List[Dict[str, Any]]:
        return list(self.records)[-limit:]

    def get_summary(self) -> Dict[str, Any]:
        total = len(self.records)
        if total == 0:
            return {"total": 0, "recognized": 0, "avg_confidence": 0.0, "noise_events": 0}
        recognized = sum(1 for r in self.records if r["heard_text"])
        avg_conf = sum(r["confidence"] for r in self.records) / total
        noise_events = sum(1 for r in self.records if r["noise_interfered"])
        return {
            "total": total,
            "recognized": recognized,
            "avg_confidence": round(avg_conf, 3),
            "noise_events": noise_events,
        }


class ConfirmationClassifier:
    """Classify multilingual shutdown confirmations (English, Hindi, Hinglish, Punjabi)."""

    POSITIVE_PHRASES = (
        "haan ji", "haanji", "hanji", "go ahead", "turn off", "shut down",
        "kar do", "band karo", "yes", "yeah", "yep", "yup", "haan", "han",
        "sure", "okay", "ok", "bilkul", "aaho", "shutdown",
    )
    NEGATIVE_PHRASES = (
        "nahi ji", "not now", "do not", "rehne do", "don't", "dont",
        "no", "nope", "nah", "nahi", "nhi", "cancel", "continue",
        "mat", "ruko", "rehndo", "naa", "stay",
    )

    @classmethod
    def classify(cls, text: Optional[str]) -> str:
        """Return 'positive', 'negative', or 'unclear'."""
        if not text or not text.strip():
            return "unclear"


        tl = re.sub(r"[^\w\s']", " ", text.lower()).strip()
        if not tl:
            return "unclear"


        # Check negative phrases first so "no, don't turn off" never triggers shutdown
        for phrase in cls.NEGATIVE_PHRASES:
            if re.search(rf"\b{re.escape(phrase)}\b", tl):
                return "negative"

        for phrase in cls.POSITIVE_PHRASES:
            if re.search(rf"\b{re.escape(phrase)}\b", tl):
                return "positive"

        return "unclear"


class ProductivitySuite:
    """Safe calculator, unit converter, timers, notes, reminders, and document summarizer."""

    _SAFE_OPS: Dict[Any, Any] = {
        ast.Add: lambda a, b: a + b,
        ast.Sub: lambda a, b: a - b,
        ast.Mult: lambda a, b: a * b,
        ast.Div: lambda a, b: a / b,
        ast.FloorDiv: lambda a, b: a // b,
        ast.Mod: lambda a, b: a % b,
        ast.Pow: lambda a, b: a ** b,
    }
    _SAFE_FUNCS = {
        "sqrt": math.sqrt,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "log": math.log10,
        "ln": math.log,
        "abs": abs,
        "round": round,
    }
    _UNIT_FACTORS = {
        ("km", "m"): 1000.0, ("m", "km"): 0.001,
        ("m", "cm"): 100.0, ("cm", "m"): 0.01,
        ("km", "miles"): 0.621371, ("miles", "km"): 1.60934,
        ("kg", "g"): 1000.0, ("g", "kg"): 0.001,
        ("kg", "lbs"): 2.20462, ("lbs", "kg"): 0.453592,
        ("gb", "mb"): 1024.0, ("mb", "gb"): 1.0 / 1024.0,
        ("mb", "kb"): 1024.0, ("kb", "mb"): 1.0 / 1024.0,
        ("hours", "minutes"): 60.0, ("minutes", "hours"): 1.0 / 60.0,
        ("minutes", "seconds"): 60.0, ("seconds", "minutes"): 1.0 / 60.0,
    }

    def __init__(self, data_manager: DataManager, ai: Optional['AIInterface'] = None):
        self.data_manager = data_manager
        self.ai = ai
        self._timers: Dict[str, threading.Timer] = {}
        self._lock = threading.Lock()

    def calculate(self, expression: str) -> str:
        """Safely evaluate an arithmetic/math expression via AST (no eval)."""
        expr = re.sub(r'\bx\b', '*', expression.strip().lower())
        expr = expr.replace('^', '**')
        try:
            tree = ast.parse(expr, mode='eval')
            val = self._eval_ast(tree.body)
            if isinstance(val, float) and val.is_integer():
                val = int(val)
            return f"The result is {val}, sir."
        except Exception as e:
            return f"Could not calculate '{expression}': {e}"

    def _eval_ast(self, node: ast.AST):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            v = self._eval_ast(node.operand)
            return v if isinstance(node.op, ast.UAdd) else -v
        if isinstance(node, ast.BinOp) and type(node.op) in self._SAFE_OPS:
            return self._SAFE_OPS[type(node.op)](self._eval_ast(node.left), self._eval_ast(node.right))
        if isinstance(node, ast.Name) and node.id in ("pi", "e"):
            return math.pi if node.id == "pi" else math.e
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in self._SAFE_FUNCS:
            args = [self._eval_ast(a) for a in node.args]
            return self._SAFE_FUNCS[node.func.id](*args)
        raise ValueError("Unsupported expression")

    def convert_units(self, value: float, from_unit: str, to_unit: str) -> str:
        u1 = from_unit.strip().lower()
        u2 = to_unit.strip().lower()
        aliases = {"mile": "miles", "hour": "hours", "hr": "hours", "min": "minutes", "minute": "minutes", "sec": "seconds", "second": "seconds", "lb": "lbs", "celsius": "c", "fahrenheit": "f", "kelvin": "k"}
        u1 = aliases.get(u1, u1)
        u2 = aliases.get(u2, u2)
        if u1 == u2:
            return f"{value} {u1} equals {value} {u2}, sir."
        if (u1, u2) in self._UNIT_FACTORS:
            res = round(float(value) * self._UNIT_FACTORS[(u1, u2)], 4)
            return f"{value} {u1} is {res} {u2}, sir."
        if u1 in ('c', 'f', 'k') and u2 in ('c', 'f', 'k'):
            c = float(value) if u1 == 'c' else ((float(value) - 32) * 5 / 9 if u1 == 'f' else float(value) - 273.15)
            out = c if u2 == 'c' else (c * 9 / 5 + 32 if u2 == 'f' else c + 273.15)
            return f"{value}°{u1.upper()} is {round(out, 2)}°{u2.upper()}, sir."
        return f"Unsupported unit conversion from {from_unit} to {to_unit}, sir."

    def set_timer(self, seconds: float, label: str = "Timer", on_complete=None) -> str:
        secs = max(1.0, float(seconds))
        timer_id = f"{label}_{int(time.time())}"

        def _fire():
            with self._lock:
                self._timers.pop(timer_id, None)
            if callable(on_complete):
                try:
                    on_complete(label)
                except Exception as e:
                    logger.debug(f"Timer callback error: {e}")

        t = threading.Timer(secs, _fire)
        t.daemon = True
        with self._lock:
            self._timers[timer_id] = t
        t.start()
        return f"Timer '{label}' set for {int(secs)} seconds, sir."

    def cancel_timers(self) -> int:
        with self._lock:
            count = len(self._timers)
            for t in self._timers.values():
                t.cancel()
            self._timers.clear()
        return count

    def add_note(self, content: str, title: str = "Quick Note") -> str:
        note = Note(text=content, timestamp=datetime.now().isoformat(), tags=[title])
        self.data_manager.add_note(note)
        return f"Saved note: {content[:80]}, sir."

    def list_notes(self) -> str:
        notes = self.data_manager.get_notes()
        if not notes:
            return "You have no saved notes, sir."
        lines = [f"- {getattr(n, 'text', str(n))}" for n in notes[-5:]]
        return "Recent notes:\n" + "\n".join(lines)

    def add_reminder(self, title: str, minutes_from_now: float = 15.0) -> str:
        now = datetime.now()
        due = now + timedelta(minutes=float(minutes_from_now))
        rem = Reminder(text=title, time=due.strftime('%H:%M'), created=now.isoformat())
        self.data_manager.add_reminder(rem)
        return f"Reminder set for '{title}' at {due.strftime('%H:%M')}, sir."

    def list_reminders(self) -> str:
        rems = self.data_manager.get_reminders()
        if not rems:
            return "You have no active reminders, sir."
        lines = [f"- {getattr(r, 'text', str(r))} ({getattr(r, 'time', '')})" for r in rems[-5:]]
        return "Reminders:\n" + "\n".join(lines)

    def summarize_document(self, filepath: str) -> str:
        p = Path(filepath).expanduser()
        if not p.exists() or not p.is_file():
            return f"Document not found: {filepath}"
        text = ""
        if p.suffix.lower() == ".pdf":
            try:
                import pypdf
                reader = pypdf.PdfReader(str(p))
                text = "\n".join(page.extract_text() or "" for page in reader.pages[:8])
            except Exception:
                return "PDF reading requires `pypdf` to be installed, sir."
        else:
            text = p.read_text(encoding='utf-8', errors='replace')
        text = text.strip()[:5000]
        if not text:
            return f"The file {p.name} appears to be empty, sir."
        if self.ai:
            return self.ai.query(f"Summarize '{p.name}' concisely in 3-5 bullet points:\n\n{text}", use_cache=False)
        return f"{p.name}: {text[:400]}..."


class BackgroundTaskQueue:
    """Thread-safe priority task queue with resource locking, retries, and cancellation."""

    def __init__(self, max_workers: int = 3):
        self._executor = ThreadPoolExecutor(max_workers=max_workers)
        self._lock = threading.Lock()
        self._resource_locks: Dict[str, threading.Lock] = {}
        self.tasks: Dict[str, Dict[str, Any]] = {}
        self._cancel_events: Dict[str, threading.Event] = {}

    def _get_resource_lock(self, resource: Optional[str]) -> Optional[threading.Lock]:
        if not resource:
            return None
        with self._lock:
            if resource not in self._resource_locks:
                self._resource_locks[resource] = threading.Lock()
            return self._resource_locks[resource]

    def submit(
        self,
        name: str,
        fn,
        *args,
        resource: Optional[str] = None,
        retries: int = 1,
        on_done=None,
        **kwargs,
    ) -> str:
        task_id = f"task_{int(time.time() * 1000)}_{len(self.tasks) + 1}"
        cancel_ev = threading.Event()
        with self._lock:
            self.tasks[task_id] = {
                "id": task_id,
                "name": name,
                "status": "queued",
                "result": None,
                "error": None,
            }
            self._cancel_events[task_id] = cancel_ev

        def _runner():
            if cancel_ev.is_set():
                with self._lock:
                    self.tasks[task_id]["status"] = "cancelled"
                return None
            with self._lock:
                self.tasks[task_id]["status"] = "running"
            res_lock = self._get_resource_lock(resource)
            attempt = 0
            last_err = None
            while attempt <= retries:
                if cancel_ev.is_set():
                    with self._lock:
                        self.tasks[task_id]["status"] = "cancelled"
                    return None
                try:
                    if res_lock:
                        with res_lock:
                            result = fn(*args, **kwargs)
                    else:
                        result = fn(*args, **kwargs)
                    with self._lock:
                        self.tasks[task_id]["status"] = "completed"
                        self.tasks[task_id]["result"] = result
                    if callable(on_done):
                        try:
                            on_done(task_id, result, None)
                        except Exception:
                            pass
                    return result
                except Exception as exc:
                    last_err = str(exc)
                    attempt += 1
                    if attempt <= retries:
                        time.sleep(0.25)
            with self._lock:
                self.tasks[task_id]["status"] = "failed"
                self.tasks[task_id]["error"] = last_err
            if callable(on_done):
                try:
                    on_done(task_id, None, last_err)
                except Exception:
                    pass
            return None

        self._executor.submit(_runner)
        return task_id

    def cancel_task(self, task_id: str) -> bool:
        with self._lock:
            ev = self._cancel_events.get(task_id)
            if ev:
                ev.set()
                if self.tasks[task_id]["status"] in ("queued", "running"):
                    self.tasks[task_id]["status"] = "cancelled"
                return True
        return False

    def cancel_all(self) -> int:
        count = 0
        with self._lock:
            for tid, ev in self._cancel_events.items():
                if self.tasks[tid]["status"] in ("queued", "running"):
                    ev.set()
                    self.tasks[tid]["status"] = "cancelled"
                    count += 1
        return count

    def get_status_summary(self) -> Dict[str, Any]:
        with self._lock:
            active = [t for t in self.tasks.values() if t["status"] in ("queued", "running")]
            return {
                "total": len(self.tasks),
                "active_count": len(active),
                "active": active,
            }


class AutonomousTaskBrain:
    """Central AI tool-planning & verified multi-step execution brain."""

    _ACTION_VERBS = re.compile(
        r'\b(open|close|switch|minimize|maximize|resize|move|click|type|press|scroll|'
        r'screenshot|capture|copy|paste|clipboard|play|pause|resume|skip|next|previous|stop|'
        r'volume|mute|unmute|create|make|write|generate|edit|fix|run|execute|test|install|'
        r'venv|git|search|browse|summarize|calculate|convert|timer|remind|note|lock|kholo|'
        r'chalao|band|banao|likho|chala)\b',
        re.IGNORECASE,
    )
    _COMPOUND_MARKERS = re.compile(r'\b(and|then|after that|also|aur|phir|fir)\b', re.IGNORECASE)

    def __init__(self, jarvis_instance: 'JarvisMarkIEnhanced'):
        self.jarvis = jarvis_instance
        self.tools = self._build_tool_registry()

    def _build_tool_registry(self) -> Dict[str, Any]:
        j = self.jarvis
        return {
            "open_app": lambda app="": j.app_controller.open_application(app),
            "close_app": lambda app="": j.app_controller.close_application(app),
            "switch_app": lambda app="": j.app_controller.switch_application(app),
            "previous_app": lambda: j.app_controller.switch_to_previous_app(),
            "minimize_window": lambda: j.app_controller.minimize_window(),
            "maximize_window": lambda: j.app_controller.maximize_window(),
            "take_screenshot": lambda: j.system_controller.take_screenshot(save_to_desktop=True),
            "volume_up": lambda steps=5: j.system_controller.volume_up(int(steps)),
            "volume_down": lambda steps=5: j.system_controller.volume_down(int(steps)),
            "set_volume": lambda level=50: j.system_controller.set_system_volume(int(level)),
            "mute": lambda: j.system_controller.mute_volume(),
            "unmute": lambda: j.system_controller.unmute_volume(),
            "play_music": lambda query="": j.music_controller.search_and_play(query) if query else j.music_controller.get_trending_music(),
            "play_spotify": lambda query="": j.music_controller.play_spotify(query),
            "pause_music": lambda: j.music_controller.pause(),
            "resume_music": lambda: j.music_controller.resume(),
            "next_song": lambda: j.music_controller.next_track(),
            "previous_song": lambda: j.music_controller.previous_track(),
            "stop_music": lambda: j.music_controller.stop(),
            "create_project": lambda name="jarvis_project", language="python": self._tool_create_project(name, language),
            "create_file": lambda filename="main.py", content="": self._tool_create_file(filename, content),
            "write_code": lambda filename="main.py", task="", code="": self._tool_write_code(filename, task, code),
            "run_program": lambda filename="main.py": self._tool_run_program(filename),
            "fix_and_run": lambda filename="main.py": self._tool_fix_and_run(filename),
            "install_packages": lambda packages=None: j.vscode_controller.install_packages(packages or []),
            "create_venv": lambda: j.vscode_controller.create_venv(),
            "run_tests": lambda: j.vscode_controller.run_tests(),
            "git_status": lambda: j.vscode_controller.git_status(),
            "search_project": lambda query="": j.vscode_controller.search_in_project(query),
            "web_search": lambda query="": j.web_automation.google_search(query),
            "open_url": lambda url="": j.web_automation.open_url(url),
            "summarize_url": lambda url="": j.web_automation.fetch_and_summarize(url, j.ai),
            "youtube_search": lambda query="": j.web_automation.youtube_search(query),
            "create_folder": lambda path="": j.file_manager.create_folder(path),
            "search_files": lambda pattern="", directory=".": j.file_manager.search_files(directory, pattern),
            "calculate": lambda expression="": j.productivity.calculate(expression),
            "convert_units": lambda value=1, from_unit="km", to_unit="m": j.productivity.convert_units(float(value), from_unit, to_unit),
            "set_timer": lambda seconds=60, label="Timer": j.productivity.set_timer(float(seconds), label),
            "add_note": lambda content="", title="Quick Note": j.productivity.add_note(content, title),
            "list_notes": lambda: j.productivity.list_notes(),
            "add_reminder": lambda title="", minutes=15: j.productivity.add_reminder(title, float(minutes)),
            "list_reminders": lambda: j.productivity.list_reminders(),
            "set_clipboard": lambda text="": j.system_controller.set_clipboard(text),
            "get_clipboard": lambda: j.system_controller.get_clipboard(),
            "system_info": lambda: j.system_controller.get_system_info(),
        }

    def _resolve_project_file(self, filename: str) -> Path:
        base = getattr(self.jarvis.vscode_controller, 'active_project', None) or self.jarvis.vscode_controller.output_dir
        p = Path(filename)
        return p if p.is_absolute() else (Path(base) / p)

    def _tool_create_project(self, name: str, language: str = "python") -> str:
        proj_dir, msg = self.jarvis.vscode_controller.create_project(name, language=language)
        self.jarvis.context_memory.set_active_project(str(proj_dir))
        return msg

    def _tool_create_file(self, filename: str, content: str = "") -> str:
        target = self._resolve_project_file(filename)
        target.parent.mkdir(parents=True, exist_ok=True)
        if content:
            return self.jarvis.vscode_controller.write_code_with_backup(target, content)
        target.touch()
        self.jarvis.vscode_controller.open_in_vscode(target)
        return f"Created {target.name}, sir."

    def _tool_write_code(self, filename: str, task: str = "", code: str = "") -> str:
        target = self._resolve_project_file(filename)
        if not code and task:
            ext = target.suffix.lstrip('.') or 'python'
            lang = {'py': 'python', 'js': 'javascript'}.get(ext, ext)
            code = self.jarvis.vscode_controller.generate_code(self.jarvis.ai, task, language=lang)
        msg = self.jarvis.vscode_controller.write_code_with_backup(target, code)
        self.jarvis.vscode_controller.open_in_vscode(target)
        return msg

    def _tool_run_program(self, filename: str) -> str:
        target = self._resolve_project_file(filename)
        return self.jarvis.vscode_controller.run_program(target)

    def _tool_fix_and_run(self, filename: str) -> str:
        target = self._resolve_project_file(filename)
        return self.jarvis.vscode_controller.fix_and_run(target, self.jarvis.ai)

    def is_actionable_intent(self, utterance: str) -> bool:
        """Return True when the utterance likely requires computer/tool execution."""
        if not utterance or len(utterance.strip()) < 4:
            return False
        verbs = self._ACTION_VERBS.findall(utterance)
        if not verbs:
            return False
        # Pure knowledge questions ("what is...", "how does...") stay on fast chat stream
        ul = utterance.strip().lower()
        if re.match(r'^(what|why|who|when|where|explain|define|tell me about|kya hai|batao)\b', ul) and not self._COMPOUND_MARKERS.search(ul):
            return False
        return True

    def parse_plan(self, utterance: str) -> List[Dict[str, Any]]:
        """Fast-path common desktop/media/browser compound instructions locally; fall back to LLM planner."""
        ul = utterance.strip().lower()
        fast_plan: List[Dict[str, Any]] = []

        # Fast-path compound or natural desktop actions (<1ms, zero LLM round-trip)
        if re.search(r'\bpause\b.*\b(music|song)\b.*\band\b.*\bopen\b', ul):
            app_m = re.search(r'\bopen\s+([a-z0-9 ._-]+)$', ul)
            fast_plan.append({"tool": "pause_music", "args": {}})
            if app_m:
                fast_plan.append({"tool": "open_app", "args": {"app": app_m.group(1).strip()}})
            return fast_plan
        if re.search(r'\b(increase|raise|turn up)\b.*\bvolume\b.*\band\b.*\b(skip|next)\b', ul):
            return [{"tool": "volume_up", "args": {"steps": 5}}, {"tool": "next_song", "args": {}}]
        m_open_search = re.search(r'\bopen\s+(?:chrome|safari|browser)\s+and\s+search\s+(?:for\s+)?(.+)$', ul)
        if m_open_search:
            return [{"tool": "open_app", "args": {"app": "chrome"}}, {"tool": "web_search", "args": {"query": m_open_search.group(1).strip()}}]
        m_hi_search = re.search(r'\bchrome\s+kholo\s+(?:aur|and)\s+google\s+search\s+(?:karo|kar)?\s*(.*)$', ul)
        if m_hi_search:
            q = m_hi_search.group(1).strip() or "latest news"
            return [{"tool": "open_app", "args": {"app": "chrome"}}, {"tool": "web_search", "args": {"query": q}}]
        m_folder = re.search(r'\bcreate\s+(?:a\s+)?folder\s+(?:called|named)\s+([A-Za-z0-9_\- ]+)', utterance, re.IGNORECASE)
        if m_folder and not self._COMPOUND_MARKERS.search(ul.replace(m_folder.group(0).lower(), "")):
            return [{"tool": "create_folder", "args": {"path": m_folder.group(1).strip()}}]
        if re.search(r'\btake\s+(?:a\s+)?screenshot\b', ul):
            return [{"tool": "take_screenshot", "args": {}}]

        tool_names = ", ".join(sorted(self.tools.keys()))
        active_proj = self.jarvis.context_memory.active_project or "none"
        planner_prompt = (
            "You are JARVIS's action planner. Convert the user's request into a JSON object with key `plan` "
            "(a list of steps, each `{\"tool\": \"<name>\", \"args\": {...}}`). "
            f"Available tools: {tool_names}. Active project: {active_proj}. "
            "If no computer action is needed (pure conversation/question), return {\"plan\": []}. "
            "Output ONLY valid JSON, no markdown.\n"
            f"User request: {utterance}"
        )
        raw = self.jarvis.ai.query(planner_prompt, use_cache=False, language_hint="en")
        if not raw:
            return []
        cleaned = re.sub(r'^```(?:json)?\s*|\s*```$', '', raw.strip(), flags=re.IGNORECASE)
        m = re.search(r'\{.*\}', cleaned, re.DOTALL)
        if not m:
            return []
        try:
            data = json.loads(m.group(0))
            plan = data.get("plan", [])
            return plan if isinstance(plan, list) else []
        except Exception:
            return []

    def plan_and_execute(
        self,
        utterance: str,
        cancel_event: Optional[threading.Event] = None,
        plan_override: Optional[List[Dict[str, Any]]] = None,
    ) -> Optional[str]:
        """Plan and execute multi-step actions, verifying each step and returning real results."""
        plan = plan_override if plan_override is not None else self.parse_plan(utterance)
        if not plan:
            return None

        results: List[str] = []
        for idx, step in enumerate(plan[:8], 1):
            if cancel_event and cancel_event.is_set():
                results.append("Remaining steps cancelled, sir.")
                break
            tool_name = str(step.get("tool", "")).strip()
            args = step.get("args") or {}
            fn = self.tools.get(tool_name)
            if not fn:
                results.append(f"Step {idx}: unknown tool '{tool_name}'.")
                continue
            try:
                out = fn(**args) if isinstance(args, dict) else fn()
                results.append(str(out))
            except TypeError:
                try:
                    out = fn()
                    results.append(str(out))
                except Exception as exc:
                    results.append(f"Step {idx} ({tool_name}) failed: {exc}")
            except Exception as exc:
                results.append(f"Step {idx} ({tool_name}) failed: {exc}")

        if not results:
            return None
        joined = " ".join(r.strip() for r in results if r and r.strip())
        self.jarvis.context_memory.add_interaction(utterance, target=str(plan[-1].get("tool") or ""), result=joined[:200])
        return joined


# ============================================================================
# JARVIS MARK I ENHANCED
# ============================================================================
class JarvisMarkIEnhanced:
    """JARVIS MARK I ENHANCED - Complete Ultimate AI Assistant with Music & Enhanced Voice"""
    
    def __init__(self):
        print("\n" + "="*70)
        print("  🤖 JARVIS MARK I - ENHANCED ULTIMATE EDITION")
        print("  Created by Singh Industries")
        print("  Designed & Engineered by: Mr. Prabhnoor Singh")
        print("  ✅ YouTube Music Player | ✅ Human-Like Voice | ✅ Multi-Language")
        print("="*70 + "\n")

        self.fast_mode = True
        self.response_cache = {}  # Cache common responses
        self.command_blacklist = []  # Commands to ignore
        self.min_command_length = 3
        self.listening_analyzer = ListeningAnalyzer()
        self.last_unclear_speech = False
        self.voice_muted = False
        self.shutdown_requested = False
        
        # Initialize core systems
        self.config = ConfigManager()
        self.data_manager = DataManager()
        self.data_manager.start_session()
        self.conversation_manager = ConversationManager()
        self.os_manager = OSManager()
        self.os_type = self.os_manager.get_os_type()
        
        # Initialize memory and monitoring
        self.context_memory = ContextMemory(self.config.get('context_memory_size', 8))
        self.system_monitor = SystemAwarenessMonitor(self.config)
        self.language_detector = EnhancedLanguageDetector()
        
        # Initialize ENHANCED speech manager
        self.enhanced_speech_manager = EnhancedSpeechManager(self.os_type, self.config, self.language_detector)
        self.speech_manager = self.enhanced_speech_manager  # For compatibility
        
        # Initialize voice recognition safely (gracefully fall back to text mode if no mic)
        self.mic = None
        self.audio_engine = None
        if SPEECH_AVAILABLE:
            try:
                self.recognizer = sr.Recognizer()
                self.recognizer.energy_threshold = self.config.get('energy_threshold', 300)
                self.recognizer.dynamic_energy_threshold = self.config.get('dynamic_energy', True)
                self.recognizer.pause_threshold = self.config.get('vad_silence_duration', 0.9)
                self.recognizer.operation_timeout = 5
                self.audio_engine = AudioInputEngine(self.config)
                mic_idx = getattr(self.audio_engine, 'input_device_index', None)
                try:
                    self.mic = sr.Microphone(device_index=mic_idx) if mic_idx is not None else sr.Microphone()
                except Exception as mic_exc:
                    logger.debug(f"sr.Microphone fallback unavailable ({mic_exc}); using AudioInputEngine.")
                    self.mic = None
                if self.mic is None and not (self.audio_engine and self.audio_engine.available):
                    raise OSError("No microphone input device available")
            except Exception as e:
                logger.warning(f"Microphone unavailable ({e}); falling back to text mode.")
                self.recognizer = None
                self.mic = None
                self.audio_engine = None
                print("⚠️ Microphone unavailable. Text mode only.")
        else:
            self.recognizer = None
            print("⚠️ Voice recognition unavailable. Text mode only.")
        
        # Initialize AI and safety
        self.ai = AIInterface(self.config, self.data_manager)
        self.safety_layer = SafetyLayer(self.config)
        
        # Initialize controllers
        self.app_controller = ApplicationController(self.os_type, self.context_memory)
        self.whatsapp_controller = WhatsAppController(self.config, self.data_manager)
        self.web_automation = WebAutomation()
        self.vscode_controller = VSCodeController(self.config, self.data_manager)
        self.file_manager = FileManager(self.safety_layer, self.data_manager)
        self.system_controller = SystemController(self.os_type, self.safety_layer)
        self.weather_service = WeatherService(self.config)
        
        # Initialize MUSIC CONTROLLER
        self.music_controller = YouTubeMusicController(self.config, self.data_manager)
        
        # Initialize Productivity, Background Task Queue & Autonomous Brain
        self.productivity = ProductivitySuite(self.data_manager, self.ai)
        self.task_queue = BackgroundTaskQueue(max_workers=3)
        self.task_brain = AutonomousTaskBrain(self)
        
        # Initialize ENHANCED command processor
        self.command_processor = EnhancedCommandProcessor(self)
        
        # Pre-cache common responses (must be done after weather_service is initialized)
        self._precache_responses()
        
        # Session & state machine
        self.active_session = False
        self.shutdown_flag = False
        self.operation_mode = OperationMode.NORMAL
        self.system_state = SystemState.INITIALIZING
        self.last_user_language = self.config.get('language_mode', 'auto')
        self.last_audio_data = None
        self._last_tts_end_time = 0.0
        self._state_callbacks = []
        self._cancel_event = threading.Event()
        self.services_ready = {
            'ai': bool(self.config.get('api_key')) or self.ai.is_ollama_available(),
            'mic': (self.mic is not None) or bool(self.audio_engine and self.audio_engine.available),
            'tts': True,
        }
        if (
            self.ai.is_ollama_available()
            and "unittest" not in sys.modules
            and "pytest" not in sys.modules
        ):
            threading.Thread(target=self.ai.warmup_ollama, daemon=True).start()
        
        # Statistics
        self.stats = {
            'commands_processed': 0,
            'ai_queries': 0,
            'music_played': 0,
            'start_time': datetime.now()
        }
        
        # Calibrate microphone
        if self.recognizer:
            self._calibrate_microphone()
        
        # Start system monitoring
        if self.config.get('system_monitoring', True):
            self.system_monitor.start_monitoring()
        
        self._print_enhanced_startup_info()

    def _precache_responses(self):
        """Pre-cache common responses for faster processing"""
        self.response_cache = {
            "hello": "Hello, sir. How may I assist you?",
            "hello jarvis": "Hello, sir. How may I assist you?",
            "hello buddy": "Hey there, sir! Ready for your commands.",
            "hi": "Hello, sir. What can I do for you?",
            "hi jarvis": "Hey there, sir. What can I do for you?",
            "hey": "Hey there, sir. Ready for your commands.",
            "hey jarvis": "Hey there, sir. Ready for your commands.",
            "namaste": "Namaste sir! Bataiye, aaj kya madad karoon?",
            "namaste jarvis": "Namaste sir! Main ready hoon, boliye.",
            "how are you": "Running at peak performance, sir! How can I help?",
            "kaise ho": "Bilkul badhiya hoon sir! Aap bataiye, kya kaam hai?",
            "time": lambda: f"The current time is {datetime.now().strftime('%I:%M %p')}, sir.",
            "date": lambda: f"Today is {datetime.now().strftime('%A, %B %d, %Y')}, sir.",
            "weather": lambda: self.weather_service.get_weather(None),
            "who are you": "I am JARVIS, created by Mr. Prabhnoor Singh of Singh Industries, sir.",
        }
    
    def register_state_callback(self, callback):
        """Register a listener notified on real backend SystemState transitions."""
        if callback and callback not in self._state_callbacks:
            self._state_callbacks.append(callback)

    def set_state(self, new_state: SystemState):
        """Transition backend SystemState and notify observers."""
        if self.system_state != new_state:
            self.system_state = new_state
            for cb in list(self._state_callbacks):
                try:
                    cb(new_state)
                except Exception:
                    pass

    def _calibrate_microphone(self):
        """Calibrate microphone safely"""
        try:
            print("⚡ Calibrating microphone...")
            if self.audio_engine and self.audio_engine.available:
                self.audio_engine.calibrate(self.config.get('ambient_noise_duration', 0.8))
            elif self.mic and self.recognizer:
                with self.mic as source:
                    self.recognizer.adjust_for_ambient_noise(
                        source,
                        duration=self.config.get('ambient_noise_duration', 0.8)
                    )
                self.recognizer.energy_threshold = min(max(float(self.recognizer.energy_threshold), 150.0), 900.0)
            print("✓ Microphone ready\n")
        except Exception as e:
            logger.error(f"Mic calibration failed: {e}")
        finally:
            self.set_state(SystemState.IDLE)
    
    def _print_enhanced_startup_info(self):
        """Print enhanced startup information"""
        print("✓ JARVIS MARK I ENHANCED initialized successfully")
        print(f"✓ OS: {self.os_manager.os_info.system} {self.os_manager.os_info.version}")
        print(f"✓ Python: {self.os_manager.os_info.python_version}")
        print(f"✓ Voice: {'Human-Like Mode' if self.config.get('human_like_voice', True) else 'Standard Mode'}")
        print(f"✓ Music System: {'Ready' if YOUTUBE_DL_AVAILABLE else 'Limited'}")
        
        # Print available voices
        voices = self.enhanced_speech_manager.get_available_voices()
        print(f"✓ Available Voices: {len(voices)}")
        
        print(f"\n🎵 NEW MUSIC FEATURES:")
        print("  ✓ YouTube Music Playback")
        print("  ✓ Audio/Video Streaming")
        print("  ✓ Volume Control")
        print("  ✓ Search and Play")
        print("  ✓ Music History")
        print("  ✓ Trending Music")
        
        print(f"\n🗣️  VOICE ENHANCEMENTS:")
        print("  ✓ Human-Like Speech Mode")
        print("  ✓ Multiple Voice Styles")
        print("  ✓ Multi-Language Support")
        print("  ✓ Natural Pauses & Emphasis")
        print("  ✓ Adjustable Speech Rate")
        
        print(f"\n📋 ALL ORIGINAL FEATURES ACTIVE")
        print()
    
    def set_mode(self, mode: OperationMode):
        """Set operation mode"""
        self.operation_mode = mode
        self.enhanced_speech_manager.operation_mode = mode
    
    def reopen_conversation(self, conv_id: str) -> Optional[Dict[str, Any]]:
        """Switch to a saved conversation and restore its context into AI memory."""
        conv = self.conversation_manager.set_active_conversation(conv_id)
        if conv:
            self.ai.load_conversation_history(conv.get("messages", []))
            if conv.get("language"):
                self.last_user_language = conv["language"]
        return conv

    def speak(self, text: str, language: Optional[str] = None, human_like: Optional[bool] = None, save_audio_path: Optional[str] = None):
        """Enhanced speak method with optional barge-in monitoring and audio saving."""
        self.set_state(SystemState.SPEAKING)
        interrupted = False
        barge_thread = None

        if (
            self.config.get('interrupt_enabled', True)
            and self.config.get('barge_in_enabled', False)
            and self.audio_engine
            and self.audio_engine.available
        ):
            def _watch_barge_in():
                nonlocal interrupted
                if self.audio_engine.detect_barge_in(lambda: self.enhanced_speech_manager.is_speaking):
                    interrupted = True
                    self.interrupt_speech()

            barge_thread = threading.Thread(target=_watch_barge_in, daemon=True)
            barge_thread.start()

        try:
            self.enhanced_speech_manager.speak(text, language, human_like, save_audio_path=save_audio_path)
            if barge_thread and barge_thread.is_alive():
                barge_thread.join(timeout=0.2)
        finally:
            self._last_tts_end_time = time.time()

        if interrupted:
            self.set_state(SystemState.INTERRUPTED)
        else:
            self.set_state(SystemState.IDLE)
        return interrupted

    def interrupt_speech(self):
        """Immediately stop TTS and cancel any streaming generation."""
        self._cancel_event.set()
        self.enhanced_speech_manager.interrupt()
        self.set_state(SystemState.INTERRUPTED)

    def cancel_active_tasks(self) -> int:
        """Cancel running background tasks and active timers independently of TTS."""
        self._cancel_event.set()
        cancelled = self.task_queue.cancel_all() if hasattr(self, 'task_queue') else 0
        if hasattr(self, 'productivity'):
            cancelled += self.productivity.cancel_timers()
        self.enhanced_speech_manager.interrupt()
        self.set_state(SystemState.IDLE)
        return cancelled

    def _recognize_audio(self, audio) -> Optional[str]:
        """Recognize speech across English, Hindi, Hinglish, and Punjabi with confidence & diagnostic tracking."""
        if not self.recognizer or audio is None:
            return None

        lang_mode = self.config.get('language_mode', 'auto')
        if lang_mode == 'hi':
            stt_lang = 'hi-IN'
        elif lang_mode == 'pa' or self.last_user_language == 'pa':
            stt_lang = 'pa-IN'
        elif lang_mode == 'en':
            stt_lang = 'en-US'
        elif lang_mode == 'hinglish' or self.last_user_language in ('hi', 'hinglish'):
            stt_lang = 'hi-IN'
        else:
            stt_lang = 'en-IN'

        t0 = time.perf_counter()
        meta = getattr(self.audio_engine, 'last_capture_meta', {}) if self.audio_engine else {}
        snr_db = float(meta.get('snr_db', 0.0))
        noise_interfered = bool(meta.get('noise_interfered', False))
        meaningful_speech = bool(meta.get('speech_detected', True))
        min_conf = float(self.config.get('min_stt_confidence', 0.45))

        try:
            raw_res = None
            openai_key = (self.config.get('openai_api_key', '') or os.environ.get('OPENAI_API_KEY', '')).strip()
            stt_mode = str(self.config.get('stt_engine', 'auto')).lower()
            if stt_mode == 'whisper' or (stt_mode == 'auto' and openai_key):
                try:
                    if hasattr(self.recognizer, 'recognize_whisper_api') and openai_key:
                        raw_res = self.recognizer.recognize_whisper_api(audio, api_key=openai_key)
                    elif hasattr(self.recognizer, 'recognize_whisper'):
                        raw_res = self.recognizer.recognize_whisper(audio)
                except Exception as w_exc:
                    logger.debug(f"Whisper STT fallback to Google ({w_exc})")
                    raw_res = None

            if raw_res is None:
                raw_res = getattr(self.recognizer, 'recognize_google')(audio, language=stt_lang, show_all=True)
            rec_ms = (time.perf_counter() - t0) * 1000.0

            text = None
            confidence = 0.0
            if isinstance(raw_res, str):
                text = raw_res.strip()
                confidence = 0.90 if text else 0.0
            elif isinstance(raw_res, dict) and raw_res.get('alternative'):
                best = raw_res['alternative'][0]
                text = (best.get('transcript') or '').strip()
                confidence = float(best.get('confidence', 0.85 if text else 0.0))

            if not text or confidence < min_conf:
                self.last_unclear_speech = meaningful_speech
                self.listening_analyzer.record(
                    heard_text=text,
                    confidence=confidence,
                    meaningful_speech=meaningful_speech,
                    noise_interfered=noise_interfered,
                    sentence_complete=False,
                    intent_understood=False,
                    failed_reason="low_confidence" if text else "unrecognized",
                    snr_db=snr_db,
                    recognition_ms=rec_ms,
                )
                return None

            self.last_unclear_speech = False
            self.listening_analyzer.record(
                heard_text=text,
                confidence=confidence,
                meaningful_speech=True,
                noise_interfered=noise_interfered,
                sentence_complete=len(text.split()) >= 1,
                intent_understood=True,
                snr_db=snr_db,
                recognition_ms=rec_ms,
            )
            logger.info(f"[STT] stt_ms={rec_ms:.1f} conf={confidence:.2f} snr={snr_db:.1f}dB text={text[:40]!r}")
            return text
        except sr.UnknownValueError:
            rec_ms = (time.perf_counter() - t0) * 1000.0
            self.last_unclear_speech = meaningful_speech
            self.listening_analyzer.record(
                heard_text="",
                confidence=0.0,
                meaningful_speech=meaningful_speech,
                noise_interfered=noise_interfered,
                sentence_complete=False,
                intent_understood=False,
                failed_reason="unknown_value",
                snr_db=snr_db,
                recognition_ms=rec_ms,
            )
            return None
        except Exception as e:
            rec_ms = (time.perf_counter() - t0) * 1000.0
            logger.debug(f"Speech recognition fallback ({e})")
            self.listening_analyzer.record(
                heard_text="",
                confidence=0.0,
                meaningful_speech=meaningful_speech,
                noise_interfered=noise_interfered,
                sentence_complete=False,
                intent_understood=False,
                failed_reason=str(e)[:60],
                snr_db=snr_db,
                recognition_ms=rec_ms,
            )
            return None

    def get_repeat_prompt(self) -> str:
        """Polite multilingual prompt when speech was detected but unclear."""
        lang = self.last_user_language
        if lang == 'hi':
            return "माफ़ कीजिए, मैं ठीक से सुन नहीं पाया। कृपया दोबारा बोलें।"
        if lang == 'hinglish':
            return "Sorry, main theek se sun nahi paaya. Ek baar phir se boliyega?"
        if lang == 'pa':
            return "Maaf karna, main changi tarah sun nahi sakeya. Ik vaar dubara dassoge?"
        return "Sorry, I didn't catch that clearly. Could you please repeat?"

    def handle_clap_shutdown_confirmation(self) -> bool:
        """Stop speaking, ask 'Should I turn myself off?', and shut down only on clear positive confirmation."""
        self.interrupt_speech()
        self.set_state(SystemState.SPEAKING)
        self.speak("Should I turn myself off?", language="en")

        for attempt in range(2):
            reply = self.listen(timeout=5.0)
            verdict = ConfirmationClassifier.classify(reply)
            if verdict == "positive":
                self.shutdown_requested = True
                self.speak("Shutting down now, sir. Goodbye.", language="en")
                return True
            if verdict == "negative":
                self.speak("Alright, continuing normal operation, sir.", language="en")
                return False
            if attempt == 0:
                self.speak("Sorry, I didn't catch that clearly. Should I turn myself off?", language="en")

        self.speak("Keeping JARVIS online, sir.", language="en")
        return False

    def listen(self, timeout: Optional[float] = None) -> Optional[str]:
        """Listen for voice input using VAD + pre-roll buffer with sr.Microphone fallback."""
        if not self.recognizer:
            return None

        if timeout is None:
            timeout = self.config.get('listen_timeout', 5)

        self._cancel_event.clear()
        # Brief post-TTS echo guard so JARVIS never hears the tail of its own voice
        since_tts = time.time() - getattr(self, '_last_tts_end_time', 0.0)
        if 0.0 <= since_tts < 0.35:
            time.sleep(0.35 - since_tts)
        self.set_state(SystemState.LISTENING)

        try:
            print("🎤 Listening...")
            audio = None
            if self.audio_engine and self.audio_engine.available:
                audio = self.audio_engine.capture_utterance(
                    timeout=timeout,
                    phrase_limit=self.config.get('phrase_time_limit', 8),
                    on_speech_start=lambda: self.set_state(SystemState.USER_SPEAKING),
                    cancel_event=self._cancel_event,
                )
            elif self.mic:
                with self.mic as source:
                    audio = self.recognizer.listen(
                        source,
                        timeout=timeout,
                        phrase_time_limit=self.config.get('phrase_time_limit', 15)
                    )

            if audio is None:
                self.last_audio_data = None
                return None

            self.last_audio_data = audio
            self.set_state(SystemState.PROCESSING)
            text = self._recognize_audio(audio)
            if text:
                print(f"✓ You: {text}")
            return text
        except sr.WaitTimeoutError:
            return None
        except sr.UnknownValueError:
            return None
        except Exception as e:
            logger.error(f"Listen error: {e}")
            self.set_state(SystemState.ERROR)
            return None
        finally:
            if self.system_state in (SystemState.LISTENING, SystemState.USER_SPEAKING):
                self.set_state(SystemState.IDLE)

    def hotword_listen(self) -> bool:
        """Listen for hotword safely (supports phonetic variants)."""
        if not self.recognizer:
            return False

        hotword = self.config.get('hotword', 'jarvis').lower()
        variants = {hotword, 'jarvish', 'jarves', 'hey jarvis'}
        try:
            audio = None
            if self.audio_engine and self.audio_engine.available:
                audio = self.audio_engine.capture_utterance(timeout=2.5, phrase_limit=4.0)
            elif self.mic:
                with self.mic as source:
                    audio = self.recognizer.listen(source, timeout=2.5, phrase_time_limit=4)
            if audio is None:
                return False
            text = (self._recognize_audio(audio) or "").lower()
            return any(v in text for v in variants)
        except Exception:
            return False

    def listen_for_unmute(self) -> bool:
        """Passive listener while muted: only triggers on explicit unmute voice commands."""
        if not self.recognizer:
            return False
        unmute_phrases = ('unmute', 'un mute', 'bol sakte ho', 'chalu ho ja', 'jarvis start')
        try:
            audio = None
            if self.audio_engine and self.audio_engine.available:
                audio = self.audio_engine.capture_utterance(timeout=1.8, phrase_limit=3.0)
            elif self.mic:
                with self.mic as source:
                    audio = self.recognizer.listen(source, timeout=1.8, phrase_limit=3)
            if audio is None:
                return False
            text = (self._recognize_audio(audio) or "").lower()
            return any(p in text for p in unmute_phrases)
        except Exception:
            return False

    def process_command(self, command: str) -> Optional[str]:
        """Process command or natural conversational turn with unified multilingual support."""
        if not command:
            return None

        self.set_state(SystemState.PROCESSING)
        self.stats['commands_processed'] += 1
        self.data_manager.log_command(command)

        # Detect language style for unified multilingual pipeline
        lang_mode = self.config.get('language_mode', 'auto')
        detected_style = self.language_detector.detect_style(command) if lang_mode == 'auto' else lang_mode
        if detected_style in ('en', 'hi', 'hinglish', 'pa'):
            self.last_user_language = detected_style

        # Add to context memory
        self.context_memory.add_interaction(command)

        # Fast-path pre-cached greetings/instant queries (<1ms)
        cached = self.response_cache.get(command.strip().lower())
        if cached is not None:
            result = cached() if callable(cached) else cached
            self.set_state(SystemState.IDLE)
            return result

        # Process through command processor
        result = self.command_processor.process(command)

        if result == "SESSION_END":
            self.active_session = False
            result = (
                "ठीक है, फिर बात करते हैं!"
                if self.last_user_language in ('hi', 'hinglish')
                else "Alright, catch you later! Just call me whenever you need me."
            )
        elif result is None:
            # Check autonomous multi-step tool planner for natural actionable instructions
            if hasattr(self, 'task_brain') and self.task_brain.is_actionable_intent(command):
                self.set_state(SystemState.EXECUTING)
                planned_res = self.task_brain.plan_and_execute(command, cancel_event=self._cancel_event)
                if planned_res is not None:
                    self.set_state(SystemState.IDLE)
                    return planned_res
            # Conversational AI turn
            self.set_state(SystemState.THINKING)
            self.stats['ai_queries'] += 1
            result = self.ai.query(command, language_hint=self.last_user_language)

        self.set_state(SystemState.IDLE)
        return result

    def process_command_streaming(
        self,
        command: str,
        save_audio_path: Optional[str] = None,
        on_token=None,
    ):
        """Low-latency streaming pipeline: stream AI tokens and speak sentence-by-sentence immediately.

        Returns (response_text, interrupted, metrics_dict).
        """
        t_start = time.perf_counter()
        metrics = {"first_token_ms": None, "first_audio_ms": None, "total_ms": None}
        if not command:
            return "", False, metrics

        self._cancel_event.clear()
        self.set_state(SystemState.PROCESSING)
        self.stats['commands_processed'] += 1
        self.data_manager.log_command(command)

        lang_mode = self.config.get('language_mode', 'auto')
        detected_style = self.language_detector.detect_style(command) if lang_mode == 'auto' else lang_mode
        if detected_style in ('en', 'hi', 'hinglish', 'pa'):
            self.last_user_language = detected_style

        self.context_memory.add_interaction(command)
        cache_key = re.sub(r'[.!?।,]+$', '', command.strip().lower()).strip()
        cached = self.response_cache.get(cache_key)
        result = (cached() if callable(cached) else cached) if cached is not None else self.command_processor.process(command)

        if result == "SESSION_END":
            self.active_session = False
            result = (
                "ठीक है, फिर बात करते हैं!"
                if self.last_user_language in ('hi', 'hinglish')
                else "Alright, catch you later! Just call me whenever you need me."
            )

        if result is None and hasattr(self, 'task_brain') and self.task_brain.is_actionable_intent(command):
            self.set_state(SystemState.EXECUTING)
            planned_res = self.task_brain.plan_and_execute(command, cancel_event=self._cancel_event)
            if planned_res is not None:
                result = planned_res

        if result is not None:
            if not result:
                metrics["total_ms"] = round((time.perf_counter() - t_start) * 1000, 1)
                self.set_state(SystemState.IDLE)
                return "", False, metrics
            t_audio = time.perf_counter()
            metrics["first_audio_ms"] = round((t_audio - t_start) * 1000, 1)
            interrupted = bool(
                self.speak(result, language=self.last_user_language, save_audio_path=save_audio_path)
            )
            metrics["total_ms"] = round((time.perf_counter() - t_start) * 1000, 1)
            logger.info(f"[LATENCY][LOCAL] first_audio={metrics['first_audio_ms']}ms total={metrics['total_ms']}ms")
            self.set_state(SystemState.INTERRUPTED if interrupted else SystemState.IDLE)
            return result, interrupted, metrics

        # Conversational AI streaming turn
        self.set_state(SystemState.THINKING)
        self.stats['ai_queries'] += 1

        sentence_q: queue.Queue = queue.Queue()
        interrupted_flag = {"value": False}
        first_audio_saved = {"done": False}
        sentences_queued = {"count": 0}

        def _tts_worker():
            while True:
                item = sentence_q.get()
                if item is None:
                    sentence_q.task_done()
                    break
                if self._cancel_event.is_set() or interrupted_flag["value"]:
                    sentence_q.task_done()
                    continue
                if metrics["first_audio_ms"] is None:
                    metrics["first_audio_ms"] = round((time.perf_counter() - t_start) * 1000, 1)
                target = save_audio_path if (save_audio_path and not first_audio_saved["done"]) else None
                try:
                    was_interrupted = bool(
                        self.speak(item, language=self.last_user_language, save_audio_path=target)
                    )
                    if target:
                        first_audio_saved["done"] = True
                    if was_interrupted:
                        interrupted_flag["value"] = True
                        self._cancel_event.set()
                except Exception as e:
                    logger.error(f"Streaming TTS worker error: {e}")
                finally:
                    sentence_q.task_done()

        tts_thread = threading.Thread(target=_tts_worker, daemon=True)
        tts_thread.start()

        def _on_tok(tok: str):
            if metrics["first_token_ms"] is None:
                metrics["first_token_ms"] = round((time.perf_counter() - t_start) * 1000, 1)
            if on_token:
                try:
                    on_token(tok)
                except Exception:
                    pass

        def _on_sent(sent: str):
            if sent and not self._cancel_event.is_set():
                sentences_queued["count"] += 1
                if hasattr(self.enhanced_speech_manager, 'synthesize_edge_tts_cached'):
                    threading.Thread(
                        target=self.enhanced_speech_manager.synthesize_edge_tts_cached,
                        args=(sent, self.last_user_language),
                        daemon=True,
                    ).start()
                sentence_q.put(sent)

        response = self.ai.query_stream(
            command,
            language_hint=self.last_user_language,
            on_token=_on_tok,
            on_sentence=_on_sent,
            cancel_event=self._cancel_event,
        ) or ""

        # If query_stream fell back to synchronous query() without triggering on_sentence
        if response and sentences_queued["count"] == 0 and not self._cancel_event.is_set():
            sentence_q.put(response)

        sentence_q.put(None)
        tts_thread.join(timeout=45.0)

        metrics["total_ms"] = round((time.perf_counter() - t_start) * 1000, 1)
        logger.info(
            f"[LATENCY][STREAM] first_token={metrics['first_token_ms']}ms "
            f"first_audio={metrics['first_audio_ms']}ms total={metrics['total_ms']}ms"
        )
        self.set_state(SystemState.INTERRUPTED if interrupted_flag["value"] else SystemState.IDLE)
        return response, interrupted_flag["value"], metrics

    def run_system_diagnostics(self, check_network: bool = True) -> str:
        """Perform a diagnostic status check across all APIs, audio hardware, and modules."""
        checks = []
        checks.append(f"OS: {self.os_manager.os_info.system} {self.os_manager.os_info.release} (Python {self.os_manager.os_info.python_version})")

        api_key = (self.config.get('api_key', '') or os.environ.get('OPENROUTER_API_KEY', '')).strip()
        net_status = "skipped"
        if check_network:
            try:
                r = requests.get("https://openrouter.ai/api/v1/models", timeout=2.5)
                net_status = f"reachable (HTTP {r.status_code})"
            except Exception as exc:
                net_status = f"unreachable ({type(exc).__name__})"
        checks.append(f"AI (OpenRouter): {'Key set' if api_key else 'OPENROUTER_API_KEY missing in .env'} | Network: {net_status}")

        w_key = (self.config.get('weather_api_key', '') or os.environ.get('WEATHER_API_KEY', '')).strip()
        checks.append(f"Weather API: {'Configured' if w_key else 'WEATHER_API_KEY not set'}")

        eleven_key = (self.config.get('elevenlabs_api_key', '') or os.environ.get('ELEVENLABS_API_KEY', '')).strip()
        voices = self.enhanced_speech_manager.get_available_voices()
        checks.append(f"TTS: {len(voices)} local voice(s) ({', '.join(voices[:2])}) | ElevenLabs: {'Configured' if eleven_key else 'Off (using local/gTTS)'}")

        mic_ok = self.mic is not None
        ae_ok = bool(self.audio_engine and self.audio_engine.available)
        checks.append(f"Audio/Mic: {'Ready' if mic_ok else 'Unavailable (Text Mode)'} | VAD/Clap: {'Armed' if ae_ok else 'Off'}")

        tw_ok = bool((self.config.get('twilio_account_sid', '') or os.environ.get('TWILIO_ACCOUNT_SID', '')).strip())
        checks.append(f"Media: yt-dlp={'OK' if YOUTUBE_DL_AVAILABLE else 'Missing'}, VLC={'OK' if VLC_AVAILABLE else 'Browser fallback'} | Twilio VOIP: {'Configured' if tw_ok else 'Off (WhatsApp mode)'}")

        return "System Diagnostics Report, sir:\n" + "\n".join(f"- {c}" for c in checks)

    def get_startup_greeting(self) -> str:
        """Return a natural, single startup greeting reflecting actual readiness."""
        if not self.services_ready.get('mic', True):
            return "Hey! JARVIS is online in text mode — microphone isn't connected right now."
        return "Hey! JARVIS is online. What's up?"

    def run_session(self):
        """Run active conversational session with fluid turn-taking."""
        self.speak("Hey! I'm listening, what's on your mind?")

        while self.active_session and not self.shutdown_flag:
            try:
                command = self.listen()

                if command:
                    result = self.process_command(command)
                    if result:
                        self.speak(result)
                        if not self.active_session:
                            break

            except KeyboardInterrupt:
                self.active_session = False
                break
            except Exception as e:
                logger.error(f"Session error: {e}")
                time.sleep(0.3)

    def run(self):
        """Main run loop"""
        self.speak(self.get_startup_greeting())
        
        try:
            while not self.shutdown_flag:
                try:
                    # Check system alerts
                    alerts = self.system_monitor.get_pending_alerts()
                    for alert in alerts:
                        if alert['level'] == 'critical':
                            self.speak(f"Alert, sir. {alert['message']}")
                    
                    # Listen for hotword
                    if self.hotword_listen():
                        print(f"\n✓ Activated!")
                        self.active_session = True
                        self.run_session()
                    
                    time.sleep(0.1)
                
                except KeyboardInterrupt:
                    self.shutdown_flag = True
                    break
                except Exception as e:
                    logger.error(f"Main loop error: {e}")
                    time.sleep(0.5)
        
        finally:
            self.shutdown()
    
    def shutdown(self):
        """Shutdown JARVIS cleanly and without blocking the UI."""
        if getattr(self, '_shutdown_done', False):
            return
        self._shutdown_done = True
        print("\n⚡ Shutting down JARVIS MARK I ENHANCED...")

        # Stop all systems immediately
        self.shutdown_flag = True
        self._cancel_event.set()
        self.enhanced_speech_manager.stop()
        if getattr(self, 'audio_engine', None):
            self.audio_engine.close()
        self.music_controller.stop()
        self.system_monitor.stop_monitoring()
        self.data_manager.shutdown()
        
        # Print statistics
        uptime = datetime.now() - self.stats['start_time']
        print("\n" + "="*60)
        print("  📊 SESSION STATISTICS")
        print("="*60)
        print(f"Uptime: {uptime}")
        print(f"Commands processed: {self.stats['commands_processed']}")
        print(f"AI queries: {self.stats['ai_queries']}")
        print(f"Music played: {self.stats['music_played']}")
        print("="*60 + "\n")
        print("✓ Shutdown complete.\n")

# ============================================================================
# MAIN ENTRY POINT
# ============================================================================
if __name__ == "__main__":
    print("\n" + "="*70)
    print("  🤖 JARVIS MARK I - ENHANCED ULTIMATE EDITION")
    print("  Complete AI Assistant with Music & Enhanced Voice")
    print("  Created by Singh Industries")
    print("  Designed & Engineered by: Mr. Prabhnoor Singh")
    print("="*70)
    
    print("\n🎵 NEW MUSIC & VOICE FEATURES:")
    print("  ✓ YouTube Music Player (Play any song)")
    print("  ✓ Audio/Video Streaming (YouTube)")
    print("  ✓ Volume Control (0-100%)")
    print("  ✓ Search & Play (Instant playback)")
    print("  ✓ Music History (Track what you've played)")
    print("  ✓ Trending Music (Latest hits)")
    print("  ✓ Human-Like Voice (Natural speech)")
    print("  ✓ Multiple Voice Styles (Professional/Casual/Excited)")
    print("  ✓ Multi-Language TTS (30+ languages)")
    print("  ✓ Adjustable Speech Rate (Slow/Fast)")
    print("  ✓ Natural Pauses & Emphasis")
    
    print("\n🚀 ALL ORIGINAL FEATURES PRESERVED:")
    print("  ✓ WhatsApp Call Control")
    print("  ✓ System & Hardware Control")
    print("  ✓ File & Folder Management")
    print("  ✓ VS Code & Developer Tools")
    print("  ✓ Web & Search Automation")
    print("  ✓ Multi-Mode Operation")
    print("  ✓ Context Memory & References")
    print("  ✓ Safety Confirmations")
    print("  ✓ Weather Information")
    print("  ✓ System Monitoring")
    
    print("\n⚡ Starting JARVIS MARK I ENHANCED...")
    print("="*70 + "\n")
    
    # Check for required music packages
    if not YOUTUBE_DL_AVAILABLE:
        print("⚠️  yt-dlp not installed. Music features will be limited.")
        print("   Install with: pip install yt-dlp")
    
    if not VLC_AVAILABLE:
        print("⚠️  python-vlc not installed. Local playback will use browser.")
        print("   Install with: pip install python-vlc")
    
    if not GTTS_AVAILABLE:
        print("⚠️  gTTS not installed. Enhanced TTS features limited.")
        print("   Install with: pip install gtts")
    
    if not PLAYSOUND_AVAILABLE:
        print("⚠️  playsound not installed. Audio playback limited.")
        print("   Install with: pip install playsound")
    
    try:
        jarvis = JarvisMarkIEnhanced()
        jarvis.run()
    except KeyboardInterrupt:
        print("\n\n⚡ Interrupted by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        print(f"\n❌ Fatal error: {e}")