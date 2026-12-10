# JARVIS Mark-I — Jarvis Mark One Beta (v1.1.0)

An offline/online hybrid AI desktop operating system assistant with real-time background noise cancellation, main-voice isolation, custom-trained local Ollama LLM (`jarvis-mark1`), ultra-low-latency disk TTS caching + parallel sentence prefetching, Windows/Linux/macOS support, YouTube Music playback, and a PyQt5 Arc Reactor HUD.

**Engineered by:** Mr. Prabhnoor Singh (Singh Industries)  
**Version:** Jarvis Mark One Beta `v1.1.0`  
**Repository:** https://github.com/Singh-Industry-s/Jarvis-Mark-1

### What's New in Jarvis Mark One Beta `v1.1.0`
- **72x Faster Speech Recognition (STT)**: IPv4-preferred DNS resolution (`_ipv4_preferred_getaddrinfo`) eliminates dual-stack IPv6 SYN stalls on Windows, cutting Google STT latency from ~50s to ~530ms.
- **Instant Cached TTS & Parallel Sentence Prefetching**: Disk-backed `edge-tts` MP3 cache (`~/.jarvis_tts_cache`) delivers ~6ms first-audio latency on startup greetings and common phrases, with background prefetching for multi-sentence streaming replies.
- **Zero-Race Startup & Clean VAD**: Synced startup greeting before opening the mic and drained stale OS audio buffers before VAD onset.
- **Cross-Platform Builds**: Automated GitHub Releases for **Windows**, **Linux**, and **macOS**.

---

## Table of Contents

1. [Key Capabilities](#key-capabilities)
2. [Architecture Overview](#architecture-overview)
3. [Project Structure](#project-structure)
4. [Prerequisites](#prerequisites)
5. [Installation & Setup](#installation--setup)
6. [Custom Local LLM Training (`jarvis-mark1`)](#custom-local-llm-training-jarvis-mark1)
7. [Online & Offline Hybrid AI Modes](#online--offline-hybrid-ai-modes)
8. [Voice Hearing, Noise Cancellation & Anti-Interrupt System](#voice-hearing-noise-cancellation--anti-interrupt-system)
9. [Running JARVIS](#running-jarvis)
10. [Configuration Reference](#configuration-reference)
11. [Testing](#testing)
12. [Troubleshooting](#troubleshooting)
13. [Security & Privacy](#security--privacy)

---

## Key Capabilities

- **Online + Offline Hybrid AI (`AIInterface`)**:
  - **Online**: Streams responses token-by-token from OpenRouter (`openai/gpt-4o-mini`, `google/gemini-2.0-flash-001`, `openrouter/free`, and automatic model fallbacks).
  - **Offline**: Runs a project-local Ollama daemon (`./ollama/ollama.exe`) with the custom-trained `jarvis-mark1` model, pre-warmed in RAM on startup for fast responses with zero internet required.
  - **Automatic Fallback**: In `auto` mode, if internet is down or OpenRouter fails/times out, JARVIS seamlessly falls back to local `jarvis-mark1`.
- **Background Noise Cancellation & Main-Voice Isolation (`AudioInputEngine`)**:
  - Automatically skips loopback/virtual audio devices (such as `Stereo Mix`) and selects the real hardware microphone (e.g., `Microphone Array`).
  - Learns the room's spectral noise profile (`noise_psd`) and filters audio to the human voice band (`85–3800 Hz`) using 512-point overlap-add STFT spectral subtraction + gentle Auto-Gain Control (AGC).
  - Isolates the primary foreground speaker while rejecting fan/AC rumble, high-frequency hiss, and distant chatter.
- **Anti-Interrupt & Post-TTS Echo Guard**:
  - Enforces a `0.35s` post-TTS echo cooldown after JARVIS finishes speaking so it never hears its own voice tail.
  - Requires sustained foreground voice-band energy (`~240ms`) for barge-in, preventing speaker echo or keyboard clicks from interrupting JARVIS mid-sentence.
- **Multilingual Intelligence (`EnhancedLanguageDetector`, `EnhancedSpeechManager`)**:
  - Automatic detection and response across **English**, **Hindi**, **Hinglish**, and **Punjabi** (Gurmukhi & Romanized), with strict male voice enforcement and sentence-boundary streaming TTS.
- **Double-Clap Activation & Clap Shutdown Confirmation**:
  - Hands-free double-clap wake activation (`0.16s–0.85s` window) and crest-factor single-clap interrupt with `"Should I turn myself off?"` confirmation (`ConfirmationClassifier`).
- **System, Productivity & Media Controllers**:
  - Windows app launch/close/focus, file management, VS Code project scaffolding, system stats (`psutil`), timers/notes/reminders, calculator/unit conversion, weather, WhatsApp messaging, and YouTube Music streaming (`yt-dlp` / VLC / browser fallback).
- **PyQt5 Arc Reactor HUD (`jarvisgui.py`)**:
  - Audio-reactive Arc Reactor visualizer, live system telemetry, expandable conversation sidebar with saved audio playback, standby screen, and in-app Settings dialog.

---

## Architecture Overview

```text
Microphone Array ──▶ AudioInputEngine (STFT Bandpass 85–3800 Hz + Spectral Subtraction + AGC)
                           │
                           ▼
                    STT (_recognize_audio) ──▶ EnhancedCommandProcessor (Local OS / Music / Apps)
                                                       │ (Conversational / AI queries)
                                                       ▼
                                                 AIInterface
                                          ┌────────────┴────────────┐
                                          ▼                         ▼
                             Online: OpenRouter SSE       Offline: Local Ollama
                           (fast model fallback chain)   (jarvis-mark1 + keep_alive)
                                          └────────────┬────────────┘
                                                       ▼
                                         Sentence-Boundary Queue ──▶ EnhancedSpeechManager (TTS)
                                                       │
                                                       ▼
                                         Post-TTS Echo Guard (0.35s) ──▶ PyQt5 HUD
```

---

## Project Structure

```text
Jarvis-Mark-1-main/
├── MAIN_JARVIS_SOFTWARE/
│   ├── jarvis.py                 Core engine: AudioInputEngine, AIInterface, TTS/STT, controllers
│   ├── jarvisgui.py              PyQt5 Arc Reactor HUD, SettingsDialog, BackendIntegrator
│   └── install.bat               Windows virtual environment installer
├── ollama/                       Project-local Ollama runtime & models (self-contained)
│   ├── ollama.exe                Local Ollama binary
│   └── models/                   Stored GGUF/manifest layers (qwen2.5:1.5b + jarvis-mark1)
├── tests/
│   └── test_jarvis.py            Automated unit & integration test suite (52 tests)
├── Modelfile                     Custom Ollama model definition for jarvis-mark1
├── jarvis_training_data.jsonl    Curated multi-turn JARVIS behavioral training pairs
├── train_jarvis_model.py         Script to rebuild/retrain jarvis-mark1 in Ollama
├── jarvis_config.json            Persisted runtime configuration
├── requirements.txt              Python dependencies
├── run_jarvis.bat                Windows GUI launcher
├── run_jarvis_cli.bat            Windows CLI launcher
└── README.md                     This documentation
```

---

## Prerequisites

- **OS:** Windows 10/11 (primary), macOS 12+, or Linux
- **Python:** 3.10+ (tested on Python 3.11)
- **Hardware:** Working microphone (`Microphone Array` or external mic) and speakers/headphones; 8+ GB RAM recommended for local Ollama (`jarvis-mark1` uses ~1 GB)

---

## Installation & Setup

1. **Clone and set up the virtual environment:**

   ```powershell
   git clone https://github.com/cws2024/Jarvis-Mark-1.git
   cd Jarvis-Mark-1
   python -m venv .venv
   .\.venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure `.env` (optional for offline mode, required for OpenRouter online / Weather):**

   ```env
   OPENROUTER_API_KEY=your_openrouter_api_key
   WEATHER_API_KEY=your_rapidapi_weather_key
   JARVIS_LLM_MODE=auto
   OLLAMA_MODEL=jarvis-mark1
   ```

   > `.env` is excluded by `.gitignore` and never committed.

---

## Custom Local LLM Training (`jarvis-mark1`)

JARVIS uses a custom-built Ollama model (`jarvis-mark1`) defined by [Modelfile](file:///c:/Users/hp/OneDrive/Documents/Downloads/Jarvis-Mark-1-main/Jarvis-Mark-1-main/Modelfile) and [jarvis_training_data.jsonl](file:///c:/Users/hp/OneDrive/Documents/Downloads/Jarvis-Mark-1-main/Jarvis-Mark-1-main/jarvis_training_data.jsonl), trained on top of `qwen2.5:1.5b` with:
- Baked-in **JARVIS Mark-I** identity (Singh Industries / Mr. Prabhnoor Singh)
- Multi-turn `MESSAGE user` / `MESSAGE assistant` behavioral examples in English, Hindi, Hinglish, and Punjabi
- Tuned inference parameters (`num_ctx 2048`, `temperature 0.7`, `repeat_penalty 1.1`)

To retrain or update `jarvis-mark1` after adding examples to `jarvis_training_data.jsonl`:

```powershell
.\.venv\Scripts\python.exe train_jarvis_model.py
```

The script automatically locates `./ollama/ollama.exe`, merges `jarvis_training_data.jsonl` + clean recent turns from `jarvis_conversations/`, regenerates `Modelfile`, and runs `ollama create jarvis-mark1 -f Modelfile`.

---

## Online & Offline Hybrid AI Modes

Set `llm_mode` in `jarvis_config.json`, `.env` (`JARVIS_LLM_MODE`), or the GUI **Settings** dialog:

| Mode | Behavior |
| :--- | :--- |
| `auto` *(default)* | Uses OpenRouter when `OPENROUTER_API_KEY` is set and reachable (3s fast connect timeout); automatically falls back to local `jarvis-mark1` via Ollama if offline or if an API call fails. |
| `offline` | Always uses local `jarvis-mark1` via `./ollama/ollama.exe` (`http://127.0.0.1:11434/api/chat`) with zero internet dependency. |
| `online` | Prefers OpenRouter, with local Ollama fallback on network/API errors. |

**Performance Optimizations:**
- **Startup Warmup**: `JarvisMarkIEnhanced` pre-warms `jarvis-mark1` in a background thread (`warmup_ollama()`) with `keep_alive: "30m"`, eliminating cold-load delays on the first command.
- **Compact Runtime Prompt**: When running `jarvis-mark1`, runtime system prompts stay compact so CPU prefill is fast.
- **Adaptive Token Budget**: Conversational voice turns cap at `200` tokens for fast replies, expanding to `512` tokens when code or detailed explanations are requested.

---

## Voice Hearing, Noise Cancellation & Anti-Interrupt System

1. **Smart Microphone Selection (`_select_best_input_device`)**:
   - Scans PyAudio input devices and explicitly deprioritizes loopback devices (`Stereo Mix`, `What U Hear`, `Loopback`, `Virtual Audio`) so JARVIS never captures system output instead of your voice.
   - Automatically picks your real microphone (e.g., `Microphone Array`) and passes its `device_index` to both PyAudio and `speech_recognition.Microphone`.
2. **Spectral Noise Cancellation (`_analyze_frame`, `_denoise_utterance`)**:
   - Calibrates per-frequency background noise power (`noise_psd`) and voice-band floor (`band_noise_floor`) without ratcheting upward during speech.
   - Applies a `60–4200 Hz` smooth bandpass filter (`100–3600 Hz` passband), 512-point Hann overlap-add spectral subtraction, and gentle AGC before STT.
3. **Main-Voice Isolation & Anti-Interrupt**:
   - Gates VAD on denoised voice-band RMS, human ZCR (`0.012 <= zcr <= 0.45`), and `voice_band_ratio >= 0.30`.
   - Tracks foreground speaker level (`main_voice_rms`) to ignore faint distant chatter.
   - Enforces a `0.35s` post-TTS echo guard and `~240ms` sustained speech requirement for barge-in so speaker echo never self-interrupts.

---

## Running JARVIS

**Launch the Desktop HUD (recommended):**
```powershell
.\run_jarvis.bat
```
or directly:
```powershell
.\.venv\Scripts\python.exe MAIN_JARVIS_SOFTWARE\jarvisgui.py
```

**Launch CLI Mode:**
```powershell
.\run_jarvis_cli.bat
```

---

## Configuration Reference

Key settings in `jarvis_config.json`:

| Key | Default | Description |
| :--- | :--- | :--- |
| `llm_mode` | `"auto"` | `"auto"`, `"offline"`, or `"online"` |
| `ollama_url` | `"http://127.0.0.1:11434"` | Local Ollama server URL |
| `ollama_model` | `"jarvis-mark1"` | Custom local Ollama model name |
| `ollama_auto_start` | `true` | Auto-start `./ollama/ollama.exe serve` if not running |
| `ollama_timeout` | `90` | Read timeout (seconds) for local Ollama inference |
| `continuous_listening` | `true` | Keep listening for follow-up commands |
| `interrupt_enabled` | `true` | Allow sustained foreground voice barge-in during TTS |
| `barge_in_threshold` | `2.4` | Barge-in sensitivity multiplier |
| `vad_silence_duration` | `0.65` | Seconds of silence before ending an utterance |
| `double_clap_enabled` | `true` | Enable double-clap hands-free activation |
| `clap_shutdown_enabled` | `true` | Enable single-clap shutdown confirmation |
| `mic_device_index` | *(auto)* | Optional manual PyAudio input device index override |

---

## Testing

Run the full automated unit & integration test suite:

```powershell
.\.venv\Scripts\python.exe -m unittest tests\test_jarvis.py -v
```

For headless environments:
```powershell
$env:QT_QPA_PLATFORM="offscreen"
.\.venv\Scripts\python.exe -m unittest tests\test_jarvis.py -v
```

---

## Troubleshooting

- **JARVIS doesn't hear me / hears its own voice:**
  - Check `jarvis_ultimate.log` for `AudioInputEngine selected mic [...]` — confirm it selected `Microphone Array` (not `Stereo Mix`).
  - You can also force a specific device index by setting `"mic_device_index": 2` in `jarvis_config.json`.
- **Offline AI feels slow on the first message:**
  - `jarvis-mark1` pre-warms in the background on startup; wait a few seconds after launch, or keep `num_ctx 2048` in `Modelfile`.
- **OpenRouter returns 401/402/offline:**
  - Open **Settings** (gear icon) in the HUD to test/update your `OPENROUTER_API_KEY`, or switch **AI Mode** to `offline` to run purely on `jarvis-mark1`.

---

## Security & Privacy

- API keys (`OPENROUTER_API_KEY`, `WEATHER_API_KEY`, etc.) are stored only in `.env` / environment variables and stripped from `jarvis_config.json`.
- Offline mode processes LLM inference 100% locally via `./ollama/ollama.exe`.
- Destructive system commands and clap-triggered shutdowns require explicit user confirmation via `SafetyLayer` and `ConfirmationClassifier`.
