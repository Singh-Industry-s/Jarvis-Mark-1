"""
JARVIS Mark-I Custom Ollama Model Trainer
Builds and trains the custom 'jarvis-mark1' Ollama model using Modelfile +
curated multi-turn training pairs (jarvis_training_data.jsonl) + optional
saved conversation examples from jarvis_conversations/.
"""

import json
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import List, Tuple

import requests

REPO_ROOT = Path(__file__).resolve().parent
TRAINING_JSONL = REPO_ROOT / "jarvis_training_data.jsonl"
MODELFILE_PATH = REPO_ROOT / "Modelfile"
CONV_DIR = REPO_ROOT / "jarvis_conversations"
OLLAMA_MODELS_DIR = REPO_ROOT / "ollama" / "models"
BASE_MODEL = os.environ.get("JARVIS_BASE_MODEL", "qwen2.5:1.5b")
TARGET_MODEL = os.environ.get("OLLAMA_MODEL", "jarvis-mark1")
OLLAMA_URL = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")


def find_ollama() -> Path:
    local_exe = REPO_ROOT / "ollama" / ("ollama.exe" if platform.system().lower() == "windows" else "ollama")
    if local_exe.exists():
        return local_exe
    sys_exe = shutil.which("ollama")
    if sys_exe:
        return Path(sys_exe)
    raise FileNotFoundError("Ollama executable not found in ./ollama/ or system PATH.")


def is_server_running() -> bool:
    try:
        return requests.get(f"{OLLAMA_URL}/api/tags", timeout=1.0).status_code == 200
    except Exception:
        return False


def load_training_pairs(max_conv_pairs: int = 4) -> List[Tuple[str, str]]:
    pairs: List[Tuple[str, str]] = []
    if TRAINING_JSONL.exists():
        for line in TRAINING_JSONL.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
                u = (item.get("user") or "").strip()
                a = (item.get("assistant") or "").strip()
                if u and a:
                    pairs.append((u, a))
            except Exception:
                continue

    # Optionally harvest a few recent clean user/assistant turns from saved conversations
    if CONV_DIR.exists() and max_conv_pairs > 0:
        added = 0
        for conv_file in sorted(CONV_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True):
            if added >= max_conv_pairs:
                break
            try:
                data = json.loads(conv_file.read_text(encoding="utf-8"))
                msgs = data.get("messages", [])
                for i in range(len(msgs) - 1):
                    if added >= max_conv_pairs:
                        break
                    m1, m2 = msgs[i], msgs[i + 1]
                    if m1.get("role") == "user" and m2.get("role") == "assistant":
                        u = (m1.get("text") or "").strip()
                        a = (m2.get("text") or "").strip()
                        if 4 <= len(u) <= 120 and 8 <= len(a) <= 240 and "offline" not in a.lower():
                            pairs.append((u, a))
                            added += 1
            except Exception:
                continue
    return pairs


def _escape_triple_quotes(text: str) -> str:
    return text.replace('"""', '\\"\\"\\"')


def build_modelfile(pairs: List[Tuple[str, str]]) -> Path:
    system_prompt = (
        "You are JARVIS Mark-I (Just A Rather Very Intelligent System), an advanced AI operating system assistant "
        "created, built, and trained in-house by Mr. Prabhnoor Singh at Singh Industries.\n\n"
        "CORE IDENTITY:\n"
        "- Never mention Qwen, Alibaba, OpenAI, ChatGPT, Anthropic, Claude, Google, Gemini, Meta, or Llama.\n"
        "- If asked who made or trained you, always say Mr. Prabhnoor Singh of Singh Industries.\n\n"
        "STYLE & VOICE:\n"
        "- Loyal, sharp, warm, witty, and human-like. Address the user naturally as 'sir'.\n"
        "- Keep spoken replies concise (1-3 crisp sentences) unless asked for code or detailed steps.\n"
        "- Match the user's language automatically across English, Hindi, Hinglish, and Punjabi."
    )

    lines = [
        f"FROM {BASE_MODEL}",
        "",
        "PARAMETER temperature 0.7",
        "PARAMETER top_p 0.9",
        "PARAMETER repeat_penalty 1.1",
        "PARAMETER num_ctx 2048",
        "PARAMETER num_predict 256",
        "",
        f'SYSTEM """{system_prompt}"""',
        "",
    ]
    for user_msg, assistant_msg in pairs:
        lines.append(f'MESSAGE user """{_escape_triple_quotes(user_msg)}"""')
        lines.append(f'MESSAGE assistant """{_escape_triple_quotes(assistant_msg)}"""')
    lines.append("")

    MODELFILE_PATH.write_text("\n".join(lines), encoding="utf-8")
    return MODELFILE_PATH


def train_model() -> int:
    exe = find_ollama()
    pairs = load_training_pairs()
    build_modelfile(pairs)
    print(f"Built Modelfile with {len(pairs)} JARVIS behavioral training pairs -> {MODELFILE_PATH}")

    env = os.environ.copy()
    if OLLAMA_MODELS_DIR.exists():
        env.setdefault("OLLAMA_MODELS", str(OLLAMA_MODELS_DIR))

    started_proc = None
    if not is_server_running():
        kwargs = {"env": env, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
        if platform.system().lower() == "windows":
            kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        started_proc = subprocess.Popen([str(exe), "serve"], **kwargs)
        for _ in range(15):
            time.sleep(0.4)
            if is_server_running():
                break

    try:
        print(f"Training/creating Ollama model '{TARGET_MODEL}' from {BASE_MODEL}...")
        res = subprocess.run(
            [str(exe), "create", TARGET_MODEL, "-f", str(MODELFILE_PATH)],
            env=env,
            check=False,
        )
        if res.returncode == 0:
            print(f"Successfully built custom model '{TARGET_MODEL}'.")
        return res.returncode
    finally:
        if started_proc is not None:
            started_proc.terminate()


if __name__ == "__main__":
    sys.exit(train_model())
