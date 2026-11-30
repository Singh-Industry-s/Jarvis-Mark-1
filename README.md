# JARVIS — Ultimate Edition

A low-latency desktop voice assistant and system automation suite built with Python, PyQt5, and OpenRouter streaming inference.

**Author:** Prabhnoor Singh  
**Repository:** https://github.com/cws2024/Jarvis-Mark-1

---

## Architecture Overview

JARVIS separates real-time audio capture, speech synthesis, LLM streaming, and UI rendering into non-blocking subsystems:

- **Audio Input & VAD (`AudioInputEngine`)**: PyAudio + NumPy capture pipeline with a 0.4s pre-roll ring buffer, adaptive noise-floor tracking, Zero-Crossing Rate (ZCR) speech-band gating (`0.012 <= ZCR <= 0.45`), SNR estimation, and real-time barge-in detection during TTS playback.
- **Listening Diagnostics (`ListeningAnalyzer`)**: Bounded per-session ring buffer (`deque(maxlen=100)`) recording STT confidence scores, SNR, interference flags, and failure reasons without exposing debug noise in conversation.
- **Streaming Inference & Speech (`JarvisAIInterface`, `EnhancedSpeechManager`)**: Server-Sent Events (SSE) UTF-8 streaming client feeding a sentence-boundary queue to a background TTS worker so the first sentence begins speaking immediately upon completion.
- **Multilingual Male-Only Voice Engine (`EnhancedLanguageDetector`, `EnhancedSpeechManager`)**: Automatic detection for English, Hindi, Hinglish, and Punjabi (Gurmukhi and Romanized), with strict male voice enforcement (`Daniel`, `Rishi`, `Alex`, `Fred`, `Thomas` on macOS; female voices blocked) and Devanagari/Gurmukhi-to-Roman phonetic transliteration for native `say` synthesis.
- **Clap Detection & Safety Gates (`ConfirmationClassifier`, `SafetyLayer`)**: Crest-factor single-clap detection stops active TTS and prompts `"Should I turn myself off?"` with multilingual positive/negative confirmation classification (`yes`/`haan ji` vs `no`/`nahi ji`). Critical OS actions require explicit confirmation.
- **Desktop HUD (`jarvisgui.py`)**: PyQt5 interface with animated core visualizer, live system telemetry (`psutil`), expandable conversation sidebar, and thread-safe Qt signals.

---

## Project Structure

```text
MAIN_JARVIS_SOFTWARE/
  jarvis.py            Core assistant engine, audio VAD, TTS/STT, controllers
  jarvisgui.py         PyQt5 desktop HUD and worker thread integration
  src/core/            Packaged module mirrors
src/
  jarvis.py            Top-level module mirror
  modules/             Launchers and installer build scripts
tests/
  test_jarvis.py       Automated unit & integration test suite (36 tests)
.github/workflows/
  macos-build.yml      CI workflow for macOS packaging
entitlements.plist     macOS audio/automation entitlements
requirements.txt       Python dependencies
setup.py               Package metadata and entry point
```

---

## Prerequisites

- **OS:** macOS 12+ (primary target), Windows 10/11, or Linux
- **Python:** 3.10+ (tested on 3.11.6)
- **System tools (macOS):** `say`, `afplay` (built-in); `yt-dlp` and VLC for YouTube audio streaming

---

## Installation

1. Clone the repository and create a virtual environment:

   ```bash
   git clone https://github.com/cws2024/Jarvis-Mark-1.git
   cd Jarvis-Mark-1
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Configure environment variables in `.env` (or `MAIN_JARVIS_SOFTWARE/.env`):

   ```env
   OPENROUTER_API_KEY=your_openrouter_api_key
   WEATHER_API_KEY=your_rapidapi_weather_key
   ```

   Do not commit `.env` files; they are excluded in `.gitignore`.

---

## Usage

Launch the desktop GUI:

```bash
python MAIN_JARVIS_SOFTWARE/jarvisgui.py
```

Run the automated test suite:

```bash
QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v
```

---

## Packaging (macOS)

Build the standalone `.app` bundle and `.dmg` / `.zip` distribution using PyInstaller:

```bash
pyinstaller --name "JARVIS Ultimate Edition" \
  --windowed --noconfirm --clean \
  --paths MAIN_JARVIS_SOFTWARE \
  MAIN_JARVIS_SOFTWARE/jarvisgui.py
```

Wrap into a compressed macOS disk image:

```bash
hdiutil create -volname "JARVIS Ultimate Edition" \
  -srcfolder "dist/JARVIS Ultimate Edition.app" \
  -ov -format UDZO "dist/JARVIS-Ultimate-Edition-macOS-x86_64.dmg"
```

---

## Security & Privacy

- API keys are loaded exclusively from environment variables (`OPENROUTER_API_KEY`, `WEATHER_API_KEY`).
- Runtime conversation logs and user data files are kept local and ignored by version control.
- Destructive system commands and clap-triggered shutdowns require explicit user confirmation.
