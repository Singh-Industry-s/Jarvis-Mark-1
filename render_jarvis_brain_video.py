import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import imageio

# Configuration
WIDTH = 1920
HEIGHT = 1080
FPS = 30
DURATION_SEC = 25  # 25 seconds total for rich animation sequence
TOTAL_FRAMES = FPS * DURATION_SEC
OUTPUT_FILENAME = "jarvis_neurological_brain_architecture.mp4"

# Color Palette (Iron Man Dark Sci-Fi Aesthetic)
BG_COLOR = (8, 12, 22)  # Deep midnight sci-fi background
CYAN = (0, 240, 255)
GLOW_CYAN = (0, 180, 255, 120)
GOLD = (255, 215, 0)
GREEN = (0, 255, 136)
PURPLE = (170, 0, 255)
ORANGE = (255, 140, 0)
RED = (255, 50, 80)
WHITE = (240, 245, 255)
GRAY = (90, 110, 140)
DARK_PANEL = (15, 23, 40, 200)

# Nodes setup representing Jarvis Neurological Brain Structure
# (x_rel, y_rel, label, class_name, cluster_id, color)
NODE_DEFS = [
    # Cluster 1: Sensory Input (Top-Left)
    {"id": "voice_in", "pos": (260, 260), "title": "Voice Input Stream", "sub": "SpeechRecognition / Mic", "cluster": "SENSORY INPUT", "color": CYAN},
    {"id": "gui_in", "pos": (260, 380), "title": "GUI Input Terminal", "sub": "IronManHUD / jarvisgui.py", "cluster": "SENSORY INPUT", "color": CYAN},
    {"id": "wake_word", "pos": (260, 500), "title": "Hotword Engine", "sub": "Wake-Word Listener ('JARVIS')", "cluster": "SENSORY INPUT", "color": CYAN},

    # Cluster 2: Neural Bridge & Memory (Center-Left)
    {"id": "bridge", "pos": (620, 330), "title": "Jarvis Backend Integrator", "sub": "QThread Async Gateway", "cluster": "NEURAL BRIDGE", "color": GREEN},
    {"id": "memory", "pos": (620, 470), "title": "Context Memory Core", "sub": "Pronoun & History Buffer", "cluster": "NEURAL BRIDGE", "color": GREEN},
    {"id": "lang_det", "pos": (620, 610), "title": "Language & Intent Detector", "sub": "EnhancedLanguageDetector", "cluster": "NEURAL BRIDGE", "color": GREEN},

    # Cluster 3: Central Brain & AI Core (Center)
    {"id": "ai_engine", "pos": (980, 310), "title": "AI Cognitive Core", "sub": "OpenRouter LLM Gateway", "cluster": "CENTRAL BRAIN", "color": GOLD},
    {"id": "cmd_proc", "pos": (980, 480), "title": "Enhanced Command Processor", "sub": "Intent Parser & Tool Classifier", "cluster": "CENTRAL BRAIN", "color": GOLD},
    {"id": "sys_monitor", "pos": (980, 650), "title": "System Awareness Monitor", "sub": "CPU / RAM / Disk Telemetry", "cluster": "CENTRAL BRAIN", "color": GOLD},

    # Cluster 4: Safety Synapse Gateway (Center-Right)
    {"id": "safety", "pos": (1340, 480), "title": "Safety Neural Firewall", "sub": "SafetyLayer (Risk Assessor)", "cluster": "SAFETY SYNAPSE", "color": ORANGE},

    # Cluster 5: Executive Controllers (Right Top/Bottom)
    {"id": "sys_ctrl", "pos": (1660, 240), "title": "System Controller", "sub": "OS Commands / Volume / Lock", "cluster": "EXECUTIVE CONTROLLERS", "color": PURPLE},
    {"id": "media_ctrl", "pos": (1660, 370), "title": "YouTube Media Engine", "sub": "YouTubeMusicController", "cluster": "EXECUTIVE CONTROLLERS", "color": PURPLE},
    {"id": "whatsapp_ctrl", "pos": (1660, 500), "title": "WhatsApp & Web Automation", "sub": "WhatsAppController / Web", "cluster": "EXECUTIVE CONTROLLERS", "color": PURPLE},
    {"id": "vscode_ctrl", "pos": (1660, 630), "title": "VS Code Automation", "sub": "VSCodeController (Code Gen)", "cluster": "EXECUTIVE CONTROLLERS", "color": PURPLE},
    {"id": "file_ctrl", "pos": (1660, 760), "title": "File & Weather Controller", "sub": "FileManager / WeatherService", "cluster": "EXECUTIVE CONTROLLERS", "color": PURPLE},

    # Cluster 6: Sensory Output (Bottom-Left)
    {"id": "tts_output", "pos": (440, 840), "title": "Human-Like Voice Synthesis", "sub": "EnhancedSpeechManager (TTS)", "cluster": "SENSORY OUTPUT", "color": CYAN},
    {"id": "arc_reactor", "pos": (1140, 840), "title": "Arc Reactor HUD Visualizer", "sub": "ArcReactorWidget (GUI Waves)", "cluster": "SENSORY OUTPUT", "color": CYAN},
]

# Connections (Synapses) between nodes
SYNAPSES = [
    ("voice_in", "bridge"), ("gui_in", "bridge"), ("wake_word", "bridge"),
    ("bridge", "memory"), ("bridge", "lang_det"),
    ("memory", "cmd_proc"), ("lang_det", "cmd_proc"),
    ("cmd_proc", "ai_engine"), ("cmd_proc", "sys_monitor"),
    ("ai_engine", "safety"), ("cmd_proc", "safety"),
    ("safety", "sys_ctrl"), ("safety", "media_ctrl"), ("safety", "whatsapp_ctrl"), ("safety", "vscode_ctrl"), ("safety", "file_ctrl"),
    ("sys_ctrl", "tts_output"), ("media_ctrl", "tts_output"), ("ai_engine", "tts_output"),
    ("tts_output", "arc_reactor"), ("sys_monitor", "arc_reactor")
]

# Time timeline for command execution visual walkthrough
TIMELINE = [
    (0.0, 4.0, "NEURAL NETWORK TOPOLOGY INITIALIZED", "System standby. Brain clusters interconnected via high-speed neural synapses.", "NONE", []),
    (4.0, 8.5, "SENSORY SIGNAL DETECTED", "User Command: 'JARVIS, search YouTube for music and report system CPU load'", "INPUT", ["voice_in", "gui_in", "bridge"]),
    (8.5, 13.0, "COGNITIVE REASONING & INTENT PARSING", "Processing command via ContextMemory & LanguageDetector. Dispatching to AI Core.", "PROCESSING", ["bridge", "memory", "lang_det", "cmd_proc", "ai_engine"]),
    (13.0, 17.5, "SAFETY LAYER & RISK EVALUATION", "SafetyLayer evaluating risk score... Status: SAFE (Level 0). Clearance Granted.", "SAFETY", ["ai_engine", "cmd_proc", "safety"]),
    (17.5, 21.5, "MULTI-THREADED EXECUTIVE EXECUTION", "Executing YouTubeMusicController (Media playback) + SystemAwarenessMonitor (CPU stats).", "EXECUTION", ["safety", "media_ctrl", "sys_ctrl", "sys_monitor"]),
    (21.5, 25.0, "SENSORY OUTPUT & HUD FEEDBACK", "Synthesizing voice response ('Playing music now, sir. CPU is at 14%') & Arc Reactor pulse.", "OUTPUT", ["media_ctrl", "sys_ctrl", "tts_output", "arc_reactor"])
]


def load_fonts():
    try:
        font_title = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
        font_sub = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 16)
        font_small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 13)
        font_header = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 32)
        font_banner = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
    except Exception:
        font_title = font_sub = font_small = font_header = font_banner = ImageFont.load_default()
    return font_title, font_sub, font_small, font_header, font_banner


def draw_grid_and_bg(draw, frame_idx):
    # Dark radial backdrop
    cx, cy = WIDTH // 2, HEIGHT // 2
    for r in range(800, 0, -80):
        alpha = int(15 * (1 - r / 800))
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=None, outline=(0, 120, 180, alpha), width=2)
    
    # Grid lines
    grid_spacing = 80
    shift = (frame_idx * 2) % grid_spacing
    for x in range(0, WIDTH, grid_spacing):
        draw.line([(x, 0), (x, HEIGHT)], fill=(15, 25, 45), width=1)
    for y in range(0, HEIGHT, grid_spacing):
        y_pos = (y + shift) % HEIGHT
        draw.line([(0, y_pos), (WIDTH, y_pos)], fill=(12, 22, 40), width=1)


def draw_arc_reactor_core(draw, cx, cy, frame_idx, t):
    # Rotating outer Arc Reactor Ring
    num_petals = 10
    angle_offset = t * 1.5
    for i in range(num_petals):
        a = angle_offset + (i * (2 * math.pi / num_petals))
        x1 = cx + int(60 * math.cos(a))
        y1 = cy + int(60 * math.sin(a))
        x2 = cx + int(85 * math.cos(a))
        y2 = cy + int(85 * math.sin(a))
        draw.line([(x1, y1), (x2, y2)], fill=CYAN, width=3)
    
    pulse_r = int(45 + 8 * math.sin(t * 6))
    draw.ellipse([cx - pulse_r, cy - pulse_r, cx + pulse_r, cy + pulse_r], outline=GOLD, width=3)
    draw.ellipse([cx - 25, cy - 25, cx + 25, cy + 25], fill=(0, 200, 255))
    draw.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=WHITE)


def render_frame(frame_idx):
    t = frame_idx / FPS
    img = Image.new("RGBA", (WIDTH, HEIGHT), BG_COLOR + (255,))
    draw = ImageDraw.Draw(img)

    font_title, font_sub, font_small, font_header, font_banner = load_fonts()

    # 1. Background Grid & Ambient Glow
    draw_grid_and_bg(draw, frame_idx)

    # Determine current timeline phase
    curr_phase = TIMELINE[0]
    for phase in TIMELINE:
        if phase[0] <= t <= phase[1]:
            curr_phase = phase
            break
        elif t > phase[1]:
            curr_phase = phase

    active_node_ids = curr_phase[5]

    # 2. Draw Synapses (Connections) with Pulsing Energy Signals
    node_map = {n["id"]: n for n in NODE_DEFS}

    for src_id, dst_id in SYNAPSES:
        src = node_map[src_id]
        dst = node_map[dst_id]
        x1, y1 = src["pos"]
        x2, y2 = dst["pos"]

        is_synapse_active = (src_id in active_node_ids and dst_id in active_node_ids) or (curr_phase[2] == "NONE")
        line_color = CYAN if is_synapse_active else (30, 50, 75)
        line_width = 2 if is_synapse_active else 1

        draw.line([(x1, y1), (x2, y2)], fill=line_color, width=line_width)

        # Signal particle animation down synapse
        if is_synapse_active:
            num_particles = 2
            for p_i in range(num_particles):
                speed_t = (t * 1.5 + p_i / num_particles) % 1.0
                px = int(x1 + (x2 - x1) * speed_t)
                py = int(y1 + (y2 - y1) * speed_t)
                p_color = GOLD if (src["color"] == GOLD or dst["color"] == GOLD) else CYAN
                draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=p_color)

    # 3. Draw Nodes (Neurological Modules)
    for node in NODE_DEFS:
        nx, ny = node["pos"]
        is_active = node["id"] in active_node_ids
        color = node["color"] if is_active else GRAY

        # Node card dimensions
        w, h = 260, 65
        x_min, y_min = nx - w // 2, ny - h // 2
        x_max, y_max = nx + w // 2, ny + h // 2

        # Outer Glow if active
        if is_active:
            glow_r = int(5 + 3 * math.sin(t * 8))
            draw.rectangle([x_min - glow_r, y_min - glow_r, x_max + glow_r, y_max + glow_r], fill=None, outline=color, width=2)

        # Main Box
        box_fill = (15, 25, 45, 230) if is_active else (10, 16, 28, 180)
        draw.rectangle([x_min, y_min, x_max, y_max], fill=box_fill, outline=color, width=2)

        # Status Light Pill
        status_color = GREEN if is_active else (60, 75, 95)
        draw.ellipse([x_min + 12, y_min + 16, x_min + 22, y_min + 26], fill=status_color)

        # Text labels
        draw.text((x_min + 30, y_min + 8), node["title"], font=font_sub, fill=WHITE if is_active else (160, 175, 195))
        draw.text((x_min + 30, y_min + 34), node["sub"], font=font_small, fill=color if is_active else (100, 120, 140))

    # 4. Top Header & Title Bar
    draw.rectangle([0, 0, WIDTH, 85], fill=(10, 16, 30, 240), outline=CYAN, width=1)
    draw.text((30, 15), "JARVIS MARK I — NEUROLOGICAL BRAIN ARCHITECTURE", font=font_header, fill=CYAN)
    draw.text((30, 52), "Multi-Threaded Cognitive Pipeline & Autonomous Command Execution Engine", font=font_banner, fill=GOLD)

    draw.text((WIDTH - 480, 20), "ENGINEERED BY: MR. PRABHNOOR SINGH", font=font_banner, fill=WHITE)
    draw.text((WIDTH - 480, 48), "SINGH INDUSTRIES | CORE VER: 1.0.4", font=font_small, fill=GREEN)

    # 5. Central Animated Arc Reactor Core (Top Center)
    draw_arc_reactor_core(draw, 1100, 42, frame_idx, t)

    # 6. Bottom Console / Real-time Execution Telemetry Log
    console_y = HEIGHT - 140
    draw.rectangle([30, console_y, WIDTH - 30, HEIGHT - 20], fill=(10, 18, 32, 240), outline=CYAN, width=2)

    # Header for Console
    draw.text((50, console_y + 10), "LIVE COMMAND EXECUTION PIPELINE TELEMETRY:", font=font_sub, fill=GOLD)

    # Status Phase Banner
    phase_title = f"PHASE: {curr_phase[2]} | {curr_phase[3]}"
    draw.text((50, console_y + 36), phase_title, font=font_banner, fill=CYAN)

    # Time indicator & details
    draw.text((50, console_y + 70), f"TIMESTAMP: {t:.2f}s / {DURATION_SEC}.00s  |  ACTIVE SYNApSES: {len(active_node_ids)}  |  SYSTEM RISK: SAFE", font=font_small, fill=WHITE)
    draw.text((50, console_y + 92), f"LOG: {curr_phase[3]}", font=font_small, fill=GREEN)

    # Watermark / Footer
    draw.text((WIDTH - 420, HEIGHT - 45), "PROJECT: JARVIS-MARK-1 (cws2024)", font=font_small, fill=GRAY)

    # Convert PIL Image to RGB Numpy array for Video Writer
    return np.array(img.convert("RGB"))


def main():
    print(f"Starting video render: {WIDTH}x{HEIGHT} @ {FPS} fps, {DURATION_SEC} sec ({TOTAL_FRAMES} frames total)")
    writer = imageio.get_writer(OUTPUT_FILENAME, fps=FPS, codec='libx264', quality=8)

    for i in range(TOTAL_FRAMES):
        frame = render_frame(i)
        writer.append_data(frame)
        if (i + 1) % 30 == 0 or i == TOTAL_FRAMES - 1:
            print(f"Rendered {i + 1}/{TOTAL_FRAMES} frames ({int((i + 1)/TOTAL_FRAMES*100)}%)")

    writer.close()
    print(f"Video successfully rendered and saved to: {os.path.abspath(OUTPUT_FILENAME)}")


if __name__ == "__main__":
    main()
