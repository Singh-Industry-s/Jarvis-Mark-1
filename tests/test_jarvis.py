import importlib
import importlib.util
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from typing import Any, Optional
from unittest.mock import MagicMock, patch

REPO_ROOT = Path(__file__).resolve().parents[1]
MAIN_DIR = REPO_ROOT / "MAIN_JARVIS_SOFTWARE"
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(MAIN_DIR) not in sys.path:
    sys.path.insert(0, str(MAIN_DIR))

from MAIN_JARVIS_SOFTWARE import jarvis  # noqa: E402
sys.modules.setdefault("jarvis", jarvis)


def _make_speak_stub(spoken: list[str]):
    """Build a test stub matching JarvisMarkIEnhanced.speak's signature."""
    def _fake_speak(
        text: str,
        language: Optional[str] = None,
        human_like: Optional[bool] = None,
        save_audio_path: Optional[str] = None,
    ):
        spoken.append(text)
        return False

    return _fake_speak


class TestJarvisBackend(unittest.TestCase):
    def setUp(self):
        self._orig_cwd = os.getcwd()
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmpdir.name)
        os.chdir(self.tmp_path)

        self.cfg = jarvis.ConfigManager(str(self.tmp_path / "jarvis_config.json"))
        self.cfg.config["music_cache_dir"] = str(self.tmp_path / "music_cache")
        self.cfg.get.cache_clear()

        self.dm = jarvis.DataManager(str(self.tmp_path / "jarvis_data.json"))
        self.osm = jarvis.OSManager()
        self.cm = jarvis.ContextMemory()
        self.sl = jarvis.SafetyLayer(self.cfg)
        self.ld = jarvis.EnhancedLanguageDetector()

        class DummyJarvis:
            config: Any
            data_manager: Any
            os_manager: Any
            os_type: Any
            context_memory: Any
            language_detector: Any
            enhanced_speech_manager: Any
            ai: Any
            safety_layer: Any
            app_controller: Any
            whatsapp_controller: Any
            web_automation: Any
            vscode_controller: Any
            file_manager: Any
            system_controller: Any
            weather_service: Any
            music_controller: Any
            set_mode: Any

        self.dj = DummyJarvis()
        self.dj.config = self.cfg
        self.dj.data_manager = self.dm
        self.dj.os_manager = self.osm
        self.dj.os_type = jarvis.OSType.DARWIN
        self.dj.context_memory = self.cm
        self.dj.language_detector = self.ld
        self.dj.enhanced_speech_manager = jarvis.EnhancedSpeechManager(
            self.dj.os_type, self.cfg, self.ld
        )
        self.dj.ai = jarvis.AIInterface(self.cfg, self.dm)
        self.dj.safety_layer = self.sl
        self.dj.app_controller = jarvis.ApplicationController(self.dj.os_type, self.cm)
        self.dj.whatsapp_controller = jarvis.WhatsAppController(self.cfg, self.dm)
        self.dj.web_automation = jarvis.WebAutomation()
        self.dj.vscode_controller = jarvis.VSCodeController(self.cfg, self.dm)
        self.dj.file_manager = jarvis.FileManager(self.sl, self.dm)
        self.dj.system_controller = jarvis.SystemController(self.dj.os_type, self.sl)
        self.dj.weather_service = jarvis.WeatherService(self.cfg)
        self.dj.music_controller = jarvis.YouTubeMusicController(self.cfg, self.dm)
        self.dj.set_mode = MagicMock()

        self.proc = jarvis.EnhancedCommandProcessor(self.dj)

    def tearDown(self):
        self.dm.shutdown()
        os.chdir(self._orig_cwd)
        self._tmpdir.cleanup()

    def test_speech_sanitizes_code_blocks_and_caps_length(self):
        long_text = (
            "Certainly, sir. Here is **important** code.\n"
            "```python\n" + ("x = 1\n" * 200) + "```\n"
            + ("More explanation follows. " * 40)
        )
        spoken = self.dj.enhanced_speech_manager._process_text_for_speech(
            long_text, human_like=True
        )
        self.assertNotIn("```", spoken)
        self.assertNotIn("x = 1", spoken)
        self.assertIn("important", spoken.lower())
        self.assertLessEqual(len(spoken), 550)

    def test_speech_slnc_tags_only_on_darwin(self):
        linux_mgr = jarvis.EnhancedSpeechManager(jarvis.OSType.LINUX, self.cfg, self.ld)
        spoken_linux = linux_mgr._process_text_for_speech("Wait... - important", human_like=True)
        self.assertNotIn("[[slnc", spoken_linux)
        self.assertNotIn("[[emph", spoken_linux)

    def test_set_voice_case_insensitive_macos(self):
        res = self.dj.enhanced_speech_manager.set_voice("rishi")
        self.assertIn("Rishi", res)
        self.assertEqual(self.dj.enhanced_speech_manager.current_voice, "Rishi")
        # Female voices must be strictly rejected
        rejected = self.dj.enhanced_speech_manager.set_voice("samantha")
        self.assertIn("disabled", rejected.lower())
        self.assertEqual(self.dj.enhanced_speech_manager.current_voice, "Rishi")

    def test_stop_music_not_intercepted_as_session_end(self):
        self.dj.music_controller.stop = MagicMock(return_value="Playback stopped, sir.")
        self.assertEqual(self.proc.process("stop music"), "Playback stopped, sir.")
        self.dj.music_controller.stop.assert_called_once()
        # "stop" silences speech without ending the session; "switch off" / "quit" ends it
        self.assertEqual(self.proc.process("stop"), "")
        self.assertEqual(self.proc.process("switch off"), "SESSION_END")

    def test_longest_keyword_routing(self):
        self.dj.app_controller.open_application = MagicMock(return_value="Opening Visual Studio Code, sir.")
        res = self.proc.process("open in vscode")
        self.assertEqual(res, "Opening Visual Studio Code, sir.")
        self.dj.app_controller.open_application.assert_called_once_with("vscode")

        self.dj.whatsapp_controller.make_call = MagicMock(return_value="Calling alex (video call), sir...")
        res = self.proc.process("video call Alex")
        self.assertEqual(res, "Calling alex (video call), sir...")
        self.dj.whatsapp_controller.make_call.assert_called_once_with("Alex", video=True)

        self.dj.whatsapp_controller.get_call_history = MagicMock(return_value="No call history available.")
        self.assertEqual(self.proc.process("call history"), "No call history available.")

    def test_pronoun_resolution_uses_word_boundaries(self):
        self.cm.add_interaction("open Chrome", target="Chrome")
        self.assertEqual(self.proc.process("quit"), "SESSION_END")

        self.dj.app_controller.close_application = MagicMock(return_value="Closing Chrome, sir.")
        res = self.proc.process("close it")
        self.assertEqual(res, "Closing Chrome, sir.")
        self.dj.app_controller.close_application.assert_called_once_with("Chrome")

    def test_macos_app_mappings_and_lock_fallback(self):
        with patch("jarvis.subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(returncode=0)
            res_files = self.dj.app_controller.open_application("files")
            self.assertEqual(res_files, "Opening Finder, sir.")
            mock_run.assert_any_call(["open", "-a", "Finder"], check=True, timeout=5)

            res_apps = self.dj.app_controller.open_application("apps")
            self.assertEqual(res_apps, "Opening Launchpad, sir.")

            with patch("jarvis.os.path.exists", return_value=False):
                res_lock = self.dj.system_controller.lock_system()
                self.assertEqual(res_lock, "System locked, sir.")
                self.assertTrue(mock_run.called)

    def test_safety_layer_and_confirmation(self):
        self.assertEqual(self.sl.assess_risk("delete foo.txt"), jarvis.CommandRiskLevel.HIGH)
        self.assertTrue(self.sl.requires_confirmation("delete foo.txt"))
        self.assertFalse(self.sl.is_path_safe("/System"))

    def test_trending_music_uses_current_year(self):
        current_year = str(datetime.now().year)
        self.dj.music_controller.search_youtube = MagicMock(
            return_value=[{"title": "Hit Song", "uploader": "Artist"}]
        )
        res = self.dj.music_controller.get_trending_music()
        self.assertIn("Hit Song", res)
        self.dj.music_controller.search_youtube.assert_called_once_with(
            f"trending music {current_year}", max_results=10
        )

    def test_ai_query_includes_current_date_and_bypasses_stale_cache(self):
        today_str = datetime.now().strftime("%A, %B %d, %Y")
        mock_resp = MagicMock()
        mock_resp.json.return_value = {
            "choices": [{"message": {"content": "Today is Monday, sir."}}]
        }
        mock_resp.raise_for_status = MagicMock()
        self.dj.ai.api_key = "test-openrouter-key"
        self.dj.ai.session.post = MagicMock(return_value=mock_resp)

        reply = self.dj.ai.query("what is today's date?")
        self.assertEqual(reply, "Today is Monday, sir.")
        sent_payload = self.dj.ai.session.post.call_args.kwargs["json"]
        system_msg = sent_payload["messages"][0]["content"]
        self.assertIn(today_str, system_msg)
        self.assertNotIn("what is today's date?", self.dj.ai.response_cache)

    def test_data_manager_v2_stats_and_persistence(self):
        self.dm.start_session()
        self.dm.log_command("system info")
        with open(self.tmp_path / "jarvis_data.json", "r") as f:
            saved = json.load(f)
        stats = saved["stats"]
        self.assertEqual(stats["schema_version"], "2.0")
        self.assertEqual(stats["session_count"], 1)
        self.assertEqual(stats["total_commands"], 1)
        self.assertEqual(saved["frequent_commands"]["system info"], 1)
        self.assertTrue(stats["last_used"].startswith(datetime.now().strftime("%Y-%m-%d")))

    def test_word_boundary_keyword_matching_avoids_false_positives(self):
        self.dj.system_controller.lock_system = MagicMock(return_value="System locked, sir.")
        self.dj.app_controller.open_application = MagicMock(return_value="Opening ai, sir.")
        self.dj.music_controller.search_and_play = MagicMock(return_value="Playing...")
        self.dj.whatsapp_controller.make_call = MagicMock(return_value="Calling...")

        for query in [
            "what is blockchain",
            "what is openai",
            "how to update python",
            "what is a runtime error",
            "recommend a good movie",
            "how to fix display issue",
            "what is a callback in python",
            "what is the best AI model",
        ]:
            self.assertIsNone(self.proc.process(query), msg=f"False handler match for: {query}")

        self.dj.system_controller.lock_system.assert_not_called()
        self.dj.app_controller.open_application.assert_not_called()
        self.dj.music_controller.search_and_play.assert_not_called()
        self.dj.whatsapp_controller.make_call.assert_not_called()

    def test_open_without_target_and_play_song_extracts_title(self):
        self.assertEqual(
            self.proc.process("open"),
            "What application would you like me to open, sir?",
        )
        self.dj.music_controller.search_and_play = MagicMock(return_value="Now playing: Despacito")
        res = self.proc.process("play song Despacito")
        self.assertEqual(res, "Now playing: Despacito")
        self.dj.music_controller.search_and_play.assert_called_once_with("Despacito")

    def test_pending_confirmation_does_not_fire_on_unrelated_command(self):
        target_file = self.tmp_path / "important.txt"
        target_file.write_text("keep me")
        res = self.proc.process(f"delete {target_file}")
        assert res is not None
        self.assertTrue(res.startswith("CONFIRM_DELETE"))

        # Unrelated command containing 'ok' or 'yes' must not execute pending delete
        time_res = self.proc.process("ok what time is it")
        assert time_res is not None
        self.assertIn("The current time is", time_res)
        self.assertTrue(target_file.exists())
        self.assertIsNone(self.proc.pending_confirmation)

    def test_preserves_case_for_filenames_and_whatsapp_messages(self):
        self.dj.whatsapp_controller.send_message = MagicMock(return_value="Message sent")
        self.proc.process("send message to John Doe: Meet at 5 PM")
        self.dj.whatsapp_controller.send_message.assert_called_once_with("John Doe", "Meet at 5 PM")

        res = self.proc.process("create file named MyScript.py")
        assert res is not None
        self.assertIn("MyScript.py", res)
        self.assertTrue((self.tmp_path / "jarvis_projects" / "MyScript.py").exists())

    def test_file_manager_rename_move_search_handlers(self):
        src_file = self.tmp_path / "Alpha.txt"
        src_file.write_text("hello")
        renamed = self.tmp_path / "Beta.txt"
        res_rename = self.proc.process(f"rename {src_file} to Beta.txt")
        assert res_rename is not None
        self.assertIn("Beta.txt", res_rename)
        self.assertTrue(renamed.exists())

        res_search = self.proc.process("search files for Beta*")
        assert res_search is not None
        self.assertIn("Beta.txt", res_search)

        dest_dir = self.tmp_path / "archive"
        dest_dir.mkdir()
        res_move = self.proc.process(f"move {renamed} to {dest_dir}")
        assert res_move is not None
        self.assertIn("Moved", res_move)
        self.assertTrue((dest_dir / "Beta.txt").exists())

    def test_context_memory_resolve_reference_word_boundary(self):
        self.cm.add_interaction("open Chrome", target="Chrome")
        self.assertIsNone(self.cm.resolve_reference("quit"))
        self.assertEqual(self.cm.resolve_reference("close it"), "Chrome")

    def test_sound_system_waveforms_within_int16_range(self):
        import numpy as np
        gui_mod = importlib.import_module("MAIN_JARVIS_SOFTWARE.jarvisgui")
        ss = gui_mod.IronManSoundSystem()
        for gen in (ss.generate_boot_sound, ss.generate_arc_reactor_sound):
            arr = gen()
            self.assertEqual(arr.dtype, np.int16)
            # Peak should be substantial (> 1000) and cleanly bounded by int16 without wraparound
            self.assertGreater(int(np.max(np.abs(arr))), 1000)
            self.assertLessEqual(int(np.max(arr)), 32767)
            self.assertGreaterEqual(int(np.min(arr)), -32767)

    def test_jarvis_core_graceful_mic_fallback(self):
        with patch("jarvis.sr.Microphone", side_effect=OSError("No Default Input Device Available")), \
             patch("jarvis.AudioInputEngine._init_pyaudio", return_value=None):
            core = jarvis.JarvisMarkIEnhanced()
            try:
                self.assertIsNone(core.recognizer)
                self.assertIsNone(core.mic)
                time_reply = core.process_command("what time is it")
                assert time_reply is not None
                self.assertIn("The current time is", time_reply)
            finally:
                core.system_monitor.stop_monitoring()
                core.data_manager.shutdown()

    def test_multilingual_hindi_english_hinglish_detection(self):
        self.assertEqual(self.ld.detect_style("Hey Jarvis, what's up?"), "en")
        self.assertEqual(self.ld.detect_style("आज क्या चल रहा है?"), "hi")
        self.assertEqual(self.ld.detect_style("Jarvis, आज मेरा schedule बता दे।"), "hinglish")
        self.assertEqual(self.ld.detect_style("bhai aaj ka weather kaisa hai?"), "hinglish")
        self.assertEqual(self.ld.detect_language("आज क्या चल रहा है?"), "hi")

    def test_conversational_sentences_not_hijacked_by_local_handlers(self):
        for conv in [
            "I need some time to think about it",
            "How much time do we have to build it?",
            "I want to create a project",
            "Make it lightweight",
            "What is the best mode of transport?",
        ]:
            self.assertIsNone(self.proc.process(conv), msg=f"Hijacked conversational turn: {conv}")

        hindi_time = self.proc.process("kitne baje hain")
        assert hindi_time is not None
        self.assertIn("The current time is", hindi_time)
        hindi_date = self.proc.process("aaj ki date kya hai")
        assert hindi_date is not None
        self.assertIn("Today is", hindi_date)

    def test_system_state_enum_and_speech_interrupt(self):
        expected = {
            "IDLE", "INITIALIZING", "LISTENING", "USER_SPEAKING",
            "PROCESSING", "THINKING", "SPEAKING", "INTERRUPTED", "ERROR",
        }
        actual = {s.name for s in jarvis.SystemState}
        self.assertTrue(expected.issubset(actual))

        fake_proc = MagicMock()
        fake_proc.poll.return_value = None
        mgr = self.dj.enhanced_speech_manager
        mgr._active_process = fake_proc
        mgr.is_speaking = True
        mgr.interrupt()
        fake_proc.terminate.assert_called_once()
        self.assertFalse(mgr.is_speaking)
        self.assertTrue(mgr._interrupted.is_set())

    def test_ai_interface_multiturn_context_and_language_prompt(self):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {"choices": [{"message": {"content": "Got it, lightweight AI."}}]}
        mock_resp.raise_for_status = MagicMock()
        self.dj.ai.api_key = "test-openrouter-key"
        self.dj.ai.session.post = MagicMock(return_value=mock_resp)

        self.dj.ai.query("I want to create an AI project", language_hint="hinglish")
        self.dj.ai.query("Make it lightweight", language_hint="hinglish")
        sent_payload = self.dj.ai.session.post.call_args.kwargs["json"]
        msgs = sent_payload["messages"]
        self.assertIn("Hinglish", msgs[0]["content"])
        self.assertTrue(any("I want to create an AI project" in m["content"] for m in msgs))

    def test_conversation_manager_text_audio_headlines_and_reopen(self):
        cm = jarvis.ConversationManager(str(self.tmp_path / "convs"))
        conv = cm.create_conversation()
        cid = conv["id"]

        cm.add_message("user", "Hey Jarvis, help me plan my AI project", source="voice", language="en")
        cm.add_message("assistant", "Sure! What kind of AI project?", source="voice", language="en")

        saved = cm.get_conversation(cid)
        assert saved is not None
        self.assertEqual(saved["headline"], "Help me plan my AI project")
        self.assertEqual(len(saved["messages"]), 2)

        # Search by message text
        hits = cm.list_conversations("plan")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["id"], cid)

        # Rename & reload from disk
        self.assertTrue(cm.rename_conversation(cid, "AI Architecture Plan"))
        cm2 = jarvis.ConversationManager(str(self.tmp_path / "convs"))
        reloaded = cm2.get_conversation(cid)
        assert reloaded is not None
        self.assertEqual(reloaded["headline"], "AI Architecture Plan")

        # Restore into AI context
        self.dj.ai.load_conversation_history(reloaded["messages"])
        self.assertEqual(len(self.dj.ai.conversation_context), 2)

        # Delete
        self.assertTrue(cm2.delete_conversation(cid))
        self.assertIsNone(cm2.get_conversation(cid))

    def test_clap_detection_and_emotional_voice_detection(self):
        import numpy as np
        eng = jarvis.AudioInputEngine.__new__(jarvis.AudioInputEngine)
        eng.noise_floor = 200.0
        eng._np = np

        # Quiet room noise should not trigger clap
        quiet = (np.ones(480, dtype=np.int16) * 150).tobytes()
        self.assertFalse(eng.is_clap_frame(quiet, sensitivity=1.0))

        # Sharp percussive spike (high peak, high crest factor) should trigger clap
        spike = np.zeros(480, dtype=np.int16)
        spike[100:106] = 18000
        self.assertTrue(eng.is_clap_frame(spike.tobytes(), sensitivity=1.0))

        mgr = self.dj.enhanced_speech_manager
        self.assertEqual(mgr._detect_emotion("Awesome, everything is ready!"), "excited")
        self.assertEqual(mgr._detect_emotion("What would you like to build?"), "curious")
        self.assertEqual(mgr._detect_emotion("Warning: microphone offline."), "concerned")
        self.assertEqual(mgr._detect_emotion("Let us get started."), "warm")


class TestGuiAndPackaging(unittest.TestCase):
    def test_entry_points_importable(self):
        gui_mod = importlib.import_module("MAIN_JARVIS_SOFTWARE.jarvisgui")
        self.assertTrue(callable(getattr(gui_mod, "main", None)))

        core_main = importlib.import_module("MAIN_JARVIS_SOFTWARE.src.core.__main__")
        self.assertTrue(callable(getattr(core_main, "main", None)))

        mod_path = REPO_ROOT / "src" / "modules" / "jarvisgui.py"
        spec = importlib.util.spec_from_file_location("root_src_modules_jarvisgui", mod_path)
        assert spec is not None and spec.loader is not None
        alt_gui_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(alt_gui_mod)
        self.assertTrue(callable(getattr(alt_gui_mod, "main", None)))

    def test_backend_integrator_handles_none_response(self):
        gui_mod = importlib.import_module("MAIN_JARVIS_SOFTWARE.jarvisgui")
        integrator = gui_mod.JarvisBackendIntegrator()
        dummy = MagicMock()
        dummy.process_command.return_value = None
        integrator.connect_to_jarvis(dummy)

        emitted = []
        integrator.response_ready.connect(emitted.append)
        integrator._process_command_thread_safe("hello")
        self.assertEqual(emitted, [""])
        self.assertEqual(integrator.current_state, "ONLINE")

    def test_hud_toggle_voice_syncs_backend(self):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        gui_mod = importlib.import_module("MAIN_JARVIS_SOFTWARE.jarvisgui")
        app = gui_mod.QApplication.instance() or gui_mod.QApplication([])

        backend = gui_mod.JarvisBackendIntegrator()
        sound = gui_mod.IronManSoundSystem()
        hud = gui_mod.IronManHUD(backend, sound)
        try:
            self.assertTrue(hud.voice_active)
            self.assertTrue(backend.voice_active)

            hud.toggle_voice()
            self.assertFalse(hud.voice_active)
            self.assertFalse(backend.voice_active)

            hud.toggle_voice()
            self.assertTrue(hud.voice_active)
            self.assertTrue(backend.voice_active)
        finally:
            hud.close()
            app.processEvents()

    def test_render_brain_video_frame(self):
        video_mod = importlib.import_module("render_jarvis_brain_video")
        frame = video_mod.render_frame(0)
        self.assertEqual(frame.shape, (1080, 1920, 3))
        self.assertEqual(str(frame.dtype), "uint8")

    def test_ai_core_widget_and_hud_state_sync(self):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        gui_mod = importlib.import_module("MAIN_JARVIS_SOFTWARE.jarvisgui")
        app = gui_mod.QApplication.instance() or gui_mod.QApplication([])

        backend = gui_mod.JarvisBackendIntegrator()
        sound = gui_mod.IronManSoundSystem()
        hud = gui_mod.IronManHUD(backend, sound)
        try:
            for st in ("LISTENING", "USER_SPEAKING", "THINKING", "SPEAKING", "INTERRUPTED", "ERROR", "ONLINE"):
                hud.handle_state_change(st)
                self.assertEqual(hud.arc_reactor.state, st)
                self.assertEqual(hud.mini_reactor.core.state, st)
            hud.handle_audio_level(0.75)
            self.assertAlmostEqual(hud.arc_reactor.audio_level, 0.75, places=2)
            self.assertAlmostEqual(hud.mini_reactor.core.audio_level, 0.75, places=2)
            hud.minimize_to_mini()
            self.assertTrue(hud.mini_reactor.isVisible())
            hud.restore_from_mini()
            self.assertFalse(hud.mini_reactor.isVisible())
            hud.handle_language_detected("hinglish")
            self.assertEqual(hud.lang_badge.text(), "HINGLISH")
        finally:
            hud.close()
            app.processEvents()

    def test_streaming_voice_pipeline_and_standby_ui(self):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        gui_mod = importlib.import_module("MAIN_JARVIS_SOFTWARE.jarvisgui")
        app = gui_mod.QApplication.instance() or gui_mod.QApplication([])

        # Test splash, permission dialog, and standby screen instantiate cleanly
        sound = gui_mod.IronManSoundSystem()
        splash = gui_mod.StarkSplashScreen(sound, service_status={"mic": True, "ai": True})
        standby = gui_mod.StandbyScreen(sound)
        perm = gui_mod.PermissionSetupDialog(mic_available=True)
        try:
            activated_sources = []
            standby.activated.connect(activated_sources.append)
            standby.trigger_activate("clap")
            self.assertEqual(activated_sources, ["clap"])
        finally:
            splash.close()
            standby.close()
            perm.close()
            app.processEvents()


class TestStreamingPipeline(unittest.TestCase):
    def setUp(self):
        self._orig_cwd = os.getcwd()
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmp_dir.name)
        os.chdir(self.tmp_path)
        with patch.object(jarvis.EnhancedSpeechManager, "speak", return_value=None):
            self.dj = jarvis.JarvisMarkIEnhanced()

    def tearDown(self):
        os.chdir(self._orig_cwd)
        self.tmp_dir.cleanup()

    def test_process_command_streaming_speaks_sentences_early_and_logs_metrics(self):
        spoken = []
        setattr(self.dj, "speak", _make_speak_stub(spoken))

        def fake_stream(prompt, language_hint="auto", on_token=None, on_sentence=None, cancel_event=None):
            if on_token:
                on_token("Hello ")
            if on_sentence:
                on_sentence("Hello there, I am doing great!")
                on_sentence("How can I help you today?")
            return "Hello there, I am doing great! How can I help you today?"

        self.dj.ai.query_stream = fake_stream
        resp, interrupted, metrics = self.dj.process_command_streaming("How are you doing today?")
        self.assertFalse(interrupted)
        self.assertIn("doing great", resp)
        self.assertEqual(len(spoken), 2)
        self.assertIsNotNone(metrics["first_token_ms"])
        self.assertIsNotNone(metrics["first_audio_ms"])
        self.assertIsNotNone(metrics["total_ms"])

    def test_male_only_voices_and_punjabi_detection_and_transliteration(self):
        avail = self.dj.enhanced_speech_manager.get_available_voices()
        female_names = ("samantha", "veena", "lekha", "victoria", "monica", "anna", "alice", "zira", "hazel")
        for voice in avail:
            for female in female_names:
                self.assertNotIn(female, voice.lower())

        # Verify macOS male voices specifically
        darwin_mgr = jarvis.EnhancedSpeechManager(jarvis.OSType.DARWIN, self.dj.config, self.dj.language_detector)
        darwin_avail = darwin_mgr.get_available_voices()
        self.assertIn("Daniel", darwin_avail)
        self.assertIn("Rishi", darwin_avail)

        ld = self.dj.language_detector
        self.assertEqual(ld.detect_style("Hello, open VS Code please"), "en")
        self.assertEqual(ld.detect_style("आज मौसम कैसा है"), "hi")
        self.assertEqual(ld.detect_style("kya haal hai bhai aaj kya plan hai"), "hinglish")
        self.assertEqual(ld.detect_style("ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ, ਕੀ ਹਾਲ ਹੈ?"), "pa")
        self.assertEqual(ld.detect_style("Sat sri akal paaji kiddan tussi"), "pa")

        roman_hi = jarvis.EnhancedSpeechManager._transliterate_indic_to_roman("नमस्ते")
        self.assertTrue(len(roman_hi) >= 4 and roman_hi.isascii())
        roman_pa = jarvis.EnhancedSpeechManager._transliterate_indic_to_roman("ਸਤਿ ਸ੍ਰੀ")
        self.assertTrue(len(roman_pa) >= 4 and roman_pa.isascii())

    def test_audio_zcr_noise_rejection_and_listening_analyzer(self):
        import numpy as np

        eng = jarvis.AudioInputEngine(self.dj.config)
        eng.noise_floor = 200.0
        # 1. Low-frequency DC/rumble (ZCR ~ 0.0) should be rejected even with high RMS
        rumble = (np.ones(480, dtype=np.int16) * 2000).tobytes()
        self.assertFalse(eng._is_speech_like(rumble, 2000.0, 560.0))

        # 2. Extreme high-frequency Nyquist buzz (ZCR ~ 1.0) should be rejected
        alternating = np.array([2000 if i % 2 == 0 else -2000 for i in range(480)], dtype=np.int16).tobytes()
        self.assertFalse(eng._is_speech_like(alternating, 2000.0, 560.0))

        # 3. Speech-band sine wave (~1kHz at 16kHz -> ZCR ~ 0.125) should be accepted
        t = np.arange(480) / 16000.0
        speech_wave = (np.sin(2 * np.pi * 1000 * t) * 2200).astype(np.int16).tobytes()
        self.assertTrue(eng._is_speech_like(speech_wave, 1555.0, 560.0))

        # 4. ListeningAnalyzer tracks low-confidence vs recognized sessions
        self.dj.recognizer = MagicMock()
        self.dj.recognizer.recognize_google.return_value = {"alternative": [{"transcript": "um", "confidence": 0.25}]}
        # Patch audio_engine (may be None in sandbox with no mic)
        if not self.dj.audio_engine:
            self.dj.audio_engine = MagicMock()
        self.dj.audio_engine.last_capture_meta = {"speech_detected": True, "noise_interfered": True, "snr_db": 4.2}
        self.assertIsNone(self.dj._recognize_audio(object()))
        self.assertTrue(self.dj.last_unclear_speech)
        self.assertEqual(self.dj.listening_analyzer.get_recent(1)[0]["failed_reason"], "low_confidence")

        self.dj.recognizer.recognize_google.return_value = {"alternative": [{"transcript": "open chrome", "confidence": 0.94}]}
        self.assertEqual(self.dj._recognize_audio(object()), "open chrome")
        self.assertFalse(self.dj.last_unclear_speech)

    def test_background_noise_cancellation_and_main_voice_isolation(self):
        import numpy as np

        eng = jarvis.AudioInputEngine.__new__(jarvis.AudioInputEngine)
        eng.config = self.dj.config
        eng.noise_floor = 250.0
        eng.band_noise_floor = 120.0
        eng.main_voice_rms = 0.0
        eng.noise_psd = None
        eng.available = True
        eng._pa = None
        eng._stream = None
        eng._lock = jarvis.threading.Lock()
        eng.audio_level_callback = None
        eng._last_clap_trigger_time = 0.0
        eng.last_capture_meta = {}
        eng._init_dsp_tables()

        sr_rate = 16000
        # 1. Calibrate on loud 50Hz fan hum + 6kHz hiss (no voice) -> should NOT lock out speech
        t_frame = np.arange(480) / float(sr_rate)
        fan_hum = (np.sin(2 * np.pi * 50 * t_frame) * 3000 + np.sin(2 * np.pi * 6000 * t_frame) * 1200).astype(np.int16).tobytes()
        speech_1k = (np.sin(2 * np.pi * 1000 * t_frame) * 1600 + np.sin(2 * np.pi * 50 * t_frame) * 2000).astype(np.int16).tobytes()

        fake_stream = MagicMock()
        fake_stream.is_active.return_value = True
        # 20 calibration frames of fan hum + hiss
        fake_stream.read.side_effect = [fan_hum] * 25
        eng._open_stream = MagicMock(return_value=fake_stream)
        eng.calibrate(duration=0.6)
        self.assertLess(eng.band_noise_floor, 900.0)

        # 2. capture_utterance: 10 frames fan hum, then 20 frames main voice + hum, then 35 frames fan hum (silence tail)
        eng._stream = fake_stream
        fake_stream.read.side_effect = [fan_hum] * 10 + [speech_1k] * 20 + [fan_hum] * 40
        audio = eng.capture_utterance(timeout=3.0, phrase_limit=5.0)
        self.assertIsNotNone(audio)
        self.assertTrue(eng.last_capture_meta["speech_detected"])
        self.assertGreater(eng.main_voice_rms, 500.0)

        # 3. Verify _denoise_utterance suppresses 50Hz hum & preserves 1kHz voice energy
        t_utt = np.arange(16000) / float(sr_rate)
        noisy_utt = (
            np.sin(2 * np.pi * 1000 * t_utt) * 1800
            + np.sin(2 * np.pi * 50 * t_utt) * 3200
            + np.sin(2 * np.pi * 6000 * t_utt) * 1500
        ).astype(np.int16)
        cleaned = eng._denoise_utterance(noisy_utt)
        freqs = np.fft.rfftfreq(cleaned.size, d=1.0 / sr_rate)
        spec = np.abs(np.fft.rfft(cleaned.astype(np.float32)))
        e_50 = float(np.max(spec[(freqs >= 40) & (freqs <= 60)]))
        e_1k = float(np.max(spec[(freqs >= 950) & (freqs <= 1050)]))
        self.assertGreater(e_1k, e_50 * 5.0)

        # 4. Verify _select_best_input_device skips Stereo Mix and picks Microphone Array
        fake_pa = MagicMock()
        fake_pa.get_default_input_device_info.return_value = {"index": 1, "name": "Stereo Mix (Realtek(R) Audio)", "maxInputChannels": 2, "hostApi": 0}
        fake_pa.get_device_count.return_value = 3
        fake_pa.get_device_info_by_index.side_effect = [
            {"index": 0, "name": "Microsoft Sound Mapper - Input", "maxInputChannels": 2, "hostApi": 0},
            {"index": 1, "name": "Stereo Mix (Realtek(R) Audio)", "maxInputChannels": 2, "hostApi": 0},
            {"index": 2, "name": "Microphone Array (Intel Smart Sound)", "maxInputChannels": 2, "hostApi": 0},
        ]
        eng._pa = fake_pa
        self.assertEqual(eng._select_best_input_device(), 2)

    def test_clap_shutdown_confirmation_positive_negative_unclear(self):
        C = jarvis.ConfirmationClassifier
        for pos in ("yes", "yeah", "haan", "haan ji", "hanji", "sure", "okay", "go ahead", "turn off", "shut down"):
            self.assertEqual(C.classify(pos), "positive", msg=pos)
        for neg in ("no", "nahi", "nahi ji", "don't", "not now", "cancel", "continue", "no, don't turn off"):
            self.assertEqual(C.classify(neg), "negative", msg=neg)
        for unc in ("", "maybe", "hmm", "what"):
            self.assertEqual(C.classify(unc), "unclear", msg=unc)

        spoken = []
        setattr(self.dj, "speak", _make_speak_stub(spoken))
        self.dj.listen = MagicMock(side_effect=["nahi ji"])
        self.assertFalse(self.dj.handle_clap_shutdown_confirmation())
        self.assertIn("Should I turn myself off?", spoken[0])

        self.dj.listen = MagicMock(side_effect=["unclear gibberish", "still unclear"])
        self.assertFalse(self.dj.handle_clap_shutdown_confirmation())
        self.assertFalse(self.dj.shutdown_requested)

        self.dj.listen = MagicMock(side_effect=["haan ji"])
        self.assertTrue(self.dj.handle_clap_shutdown_confirmation())
        self.assertTrue(self.dj.shutdown_requested)

    def test_query_stream_utf8_hindi_punjabi_no_mojibake(self):
        import json

        # Includes Devanagari chars with UTF-8 0x85 byte (अ, उ, ए) and Gurmukhi Punjabi
        chunks_text = [
            "हाँ बिल्कुल! ",
            "ERP एक सॉफ्टवेयर सिस्टम है। ",
            "अच्छा उदहारण और एक शेड्यूल: ",
            "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ!",
        ]
        raw_sse_lines = [
            f"data: {json.dumps({'choices': [{'delta': {'content': txt}}]}, ensure_ascii=False)}".encode("utf-8")
            for txt in chunks_text
        ] + [b"data: [DONE]"]

        fake_resp = MagicMock()
        fake_resp.encoding = "ISO-8859-1"  # Requests default for text/event-stream without charset
        fake_resp.raise_for_status = MagicMock()
        fake_resp.iter_lines.side_effect = lambda decode_unicode=False: raw_sse_lines
        fake_ctx = MagicMock()
        fake_ctx.__enter__.return_value = fake_resp
        fake_ctx.__exit__.return_value = False
        self.dj.ai.session.post = MagicMock(return_value=fake_ctx)

        out = self.dj.ai.query_stream("ERP बताओ", language_hint="hi")
        self.assertEqual(out, "".join(chunks_text).strip())
        self.assertNotIn("à¤", out)

    def test_ollama_offline_and_online_fallback_streaming(self):
        import json as _json

        # 1. Offline mode (no OpenRouter key) routes to local Ollama /api/chat
        self.dj.ai.set_api_key("")
        self.dj.config.set("llm_mode", "auto")
        self.dj.ai.ensure_ollama_running = MagicMock(return_value=True)
        self.dj.ai._resolve_ollama_model = MagicMock(return_value="jarvis-mark1")

        fake_post_resp = MagicMock()
        fake_post_resp.status_code = 200
        fake_post_resp.raise_for_status = MagicMock()
        fake_post_resp.json.return_value = {"message": {"content": "Offline JARVIS Mark-I online, sir."}}

        with patch.object(self.dj.ai.ollama_session, "post", return_value=fake_post_resp) as mock_post:
            res = self.dj.ai.query("status report", use_cache=False)
            self.assertEqual(res, "Offline JARVIS Mark-I online, sir.")
            self.assertIn("/api/chat", mock_post.call_args[0][0])

        # 2. Online mode with network failure automatically falls back to local Ollama
        self.dj.ai.set_api_key("test-key")
        self.dj.config.set("llm_mode", "auto")
        self.dj.ai.session.post = MagicMock(side_effect=jarvis.requests.ConnectionError("offline"))
        with patch.object(self.dj.ai.ollama_session, "post", return_value=fake_post_resp):
            res2 = self.dj.ai.query("who made you", use_cache=False)
            self.assertEqual(res2, "Offline JARVIS Mark-I online, sir.")

        # 3. Streaming in offline mode emits tokens and sentences cleanly
        self.dj.config.set("llm_mode", "offline")
        stream_lines = [
            _json.dumps({"message": {"content": "Yes sir, "}, "done": False}).encode("utf-8"),
            _json.dumps({"message": {"content": "running locally."}, "done": True}).encode("utf-8"),
        ]
        fake_stream_resp = MagicMock()
        fake_stream_resp.raise_for_status = MagicMock()
        fake_stream_resp.iter_lines.side_effect = lambda decode_unicode=False: stream_lines
        fake_ctx = MagicMock()
        fake_ctx.__enter__.return_value = fake_stream_resp
        fake_ctx.__exit__.return_value = False

        tokens = []
        sentences = []
        with patch.object(self.dj.ai.ollama_session, "post", return_value=fake_ctx):
            streamed = self.dj.ai.query_stream(
                "hello jarvis",
                on_token=tokens.append,
                on_sentence=sentences.append,
            )
        self.assertEqual(streamed, "Yes sir, running locally.")
        self.assertEqual(tokens, ["Yes sir, ", "running locally."])
        self.assertTrue(len(sentences) >= 1)

    def test_autonomous_task_brain_multi_step_and_cancellation(self):
        import threading

        brain = self.dj.task_brain
        self.assertTrue(brain.is_actionable_intent("Pause the music and open VS Code"))
        self.assertFalse(brain.is_actionable_intent("what is enterprise resource planning"))

        self.dj.music_controller.pause = MagicMock(return_value="Playback paused, sir.")
        self.dj.app_controller.open_application = MagicMock(return_value="Opening Visual Studio Code, sir.")
        self.dj.ai.query = MagicMock(return_value='{"plan": [{"tool": "pause_music", "args": {}}, {"tool": "open_app", "args": {"app": "vscode"}}]}')

        res = brain.plan_and_execute("Pause the music and open VS Code")
        assert res is not None
        self.assertIn("Playback paused", res)
        self.assertIn("Visual Studio Code", res)

        ev = threading.Event()
        ev.set()
        cancelled = brain.plan_and_execute("open chrome", cancel_event=ev, plan_override=[{"tool": "open_app", "args": {"app": "chrome"}}])
        assert cancelled is not None
        self.assertIn("cancelled", cancelled.lower())

    def test_vscode_create_project_backup_and_fix_and_run(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as tmp:
            old_dir = self.dj.vscode_controller.output_dir
            try:
                self.dj.vscode_controller.output_dir = Path(tmp)
                self.dj.vscode_controller.open_in_vscode = MagicMock(return_value="Opened")
                proj_dir, msg = self.dj.vscode_controller.create_project("DemoBot")
                proj_path = Path(proj_dir)
                self.assertTrue((proj_path / "main.py").exists())
                self.assertIn("DemoBot", msg)

                buggy = proj_path / "buggy.py"
                buggy.write_text("print(1 / 0)\n", encoding="utf-8")
                self.dj.ai.query = MagicMock(return_value="print('fixed_ok')\n")
                res = self.dj.vscode_controller.fix_and_run(buggy, self.dj.ai)
                self.assertIn("fixed_ok", res)
                self.assertTrue((proj_path / "buggy.py.bak").exists())

                search_res = self.dj.vscode_controller.search_in_project("fixed_ok", proj_path)
                self.assertIn("buggy.py", search_res)

                blocked = self.dj.vscode_controller.run_terminal_command("rm -rf /", cwd=proj_dir, safety_layer=self.dj.safety_layer)
                self.assertIn("CONFIRM_TERMINAL", blocked)
            finally:
                self.dj.vscode_controller.output_dir = old_dir

    def test_productivity_suite_calculator_units_notes_timers(self):
        p = self.dj.productivity
        self.assertIn("20", p.calculate("sqrt(144) + 2^3"))
        self.assertIn("6.2137", p.convert_units(10, "km", "miles"))
        self.assertIn("212.0", p.convert_units(100, "c", "f"))
        self.assertIn("Saved note", p.add_note("Buy milk"))
        self.assertIn("Buy milk", p.list_notes())
        self.assertIn("Reminder set", p.add_reminder("Standup", 10))
        self.assertIn("Standup", p.list_reminders())
        self.assertIn("Timer", p.set_timer(30, "Tea"))
        self.assertEqual(p.cancel_timers(), 1)

    def test_background_task_queue_retry_and_cancel(self):
        import time

        q = self.dj.task_queue
        attempts = {"n": 0}

        def _flaky():
            attempts["n"] += 1
            if attempts["n"] == 1:
                raise RuntimeError("transient")
            return "done_ok"

        tid = q.submit("flaky", _flaky, resource="fs", retries=1)
        for _ in range(30):
            if q.tasks[tid]["status"] == "completed":
                break
            time.sleep(0.05)
        self.assertEqual(q.tasks[tid]["status"], "completed")
        self.assertEqual(q.tasks[tid]["result"], "done_ok")
        self.assertEqual(self.dj.cancel_active_tasks(), 0)

    def test_context_memory_project_and_secret_redaction(self):
        cm = self.dj.context_memory
        cm.set_active_project("/tmp/my_ai_app")
        self.assertEqual(cm.resolve_reference("open that project again"), "/tmp/my_ai_app")
        cm.add_interaction("set api_key=sk-1234567890abcdef12345", target="config")
        self.assertNotIn("sk-1234567890abcdef12345", cm.memory[-1]["command"])
        self.assertIn("[REDACTED]", cm.memory[-1]["command"])
        info = cm.inspect_memory()
        self.assertEqual(info["active_project"], "/tmp/my_ai_app")

    def test_music_extraction_hinglish_and_fallback(self):
        cp = self.dj.command_processor
        self.assertEqual(cp._extract_music_query("Play Karan Aujla."), "Karan Aujla")
        self.assertEqual(cp._extract_music_query("Play Karan Aujla songs on YouTube."), "Karan Aujla songs")
        self.assertEqual(cp._extract_music_query("Play Softly by Karan Aujla."), "Softly by Karan Aujla")
        self.assertEqual(cp._extract_music_query("JARVIS, Karan Aujla ka gana chala."), "Karan Aujla")
        self.assertEqual(cp._extract_music_query("Bhai, Diljit ke songs laga."), "Diljit")
        self.assertEqual(cp._extract_music_query("Open YouTube and play Softly."), "Softly")

        # Spotify unavailable -> automatic fallback to search_and_play
        self.dj.music_controller.search_and_play = MagicMock(return_value="Playing Karan Aujla on YouTube")
        with patch("jarvis.Path.exists", return_value=False):
            res = self.dj.music_controller.play_spotify("Karan Aujla")
        self.assertIn("YouTube", res)
        self.dj.music_controller.search_and_play.assert_called_once_with("Karan Aujla")

        # Empty query never hits search_youtube; open_youtube never passes empty query
        self.dj.web_automation.open_url = MagicMock(return_value="Opening https://www.youtube.com, sir.")
        yt_res = self.dj.process_command("open youtube")
        assert yt_res is not None
        self.assertIn("youtube.com", yt_res)

    def test_whatsapp_contact_extraction_hinglish_and_call_verification(self):
        cp = self.dj.command_processor
        self.assertEqual(cp._extract_whatsapp_contact("Call Dad on WhatsApp.", "call dad on whatsapp."), "Dad")
        self.assertEqual(cp._extract_whatsapp_contact("WhatsApp call Mom.", "whatsapp call mom."), "Mom")
        self.assertEqual(cp._extract_whatsapp_contact("Open WhatsApp and call Prabh.", "open whatsapp and call prabh."), "Prabh")
        self.assertEqual(cp._extract_whatsapp_contact("WhatsApp pe Dad ko call laga.", "whatsapp pe dad ko call laga."), "Dad")
        self.assertEqual(cp._extract_whatsapp_contact("Mummy ko WhatsApp video call kar.", "mummy ko whatsapp video call kar."), "Mummy")

        # Vague contact asks for clarification instead of randomly calling
        vague = self.dj.whatsapp_controller.make_call("my friend")
        self.assertIn("Which contact", vague)

        # Verified ringing vs logged_out vs not_installed
        wc = self.dj.whatsapp_controller
        wc.os_type = "Darwin"
        wc._macos_whatsapp_call_ui = MagicMock(return_value=("ringing", "Initiated WhatsApp voice call to Dad (ringing/connecting), sir."))
        self.assertIn("ringing", wc.make_call("Dad"))

        wc._macos_whatsapp_call_ui = MagicMock(return_value=("logged_out", "WhatsApp appears to be logged out."))
        self.assertIn("logged out", wc.make_call("Dad"))

        # Natural spoken WhatsApp message formats (without colon)
        wc.send_message = MagicMock(side_effect=lambda c, m: f"Sending WhatsApp message to {c}, sir.")
        self.assertIn("Mom", self.dj.process_command("send message to Mom saying I am on my way"))
        wc.send_message.assert_called_with("Mom", "I am on my way")
        self.assertIn("Dad", self.dj.process_command("Dad ko WhatsApp pe message bhej hello"))
        wc.send_message.assert_called_with("Dad", "hello")

    def test_language_detection_and_male_hindi_hinglish_tts(self):
        # 1. Language detection across English, Hinglish, Hindi, Punjabi
        ld = self.dj.language_detector
        self.assertEqual(ld.detect_style("do it properly please"), "en")
        self.assertEqual(ld.detect_style("Mom ko WhatsApp pe message bhej"), "hinglish")
        self.assertEqual(ld.detect_style("hindi me clear male voice chahiye"), "hinglish")
        self.assertEqual(ld.detect_style("नमस्ते जार्विस, क्या हाल है?"), "hi")
        self.assertEqual(ld.detect_style("sat sri akal paaji kiddan"), "pa")

        # 2. Windows TTS routes Hindi/Hinglish through male neural edge-tts (not female gTTS) with SAPI5 fallback
        esm = jarvis.EnhancedSpeechManager(jarvis.OSType.WINDOWS, self.dj.config, ld)
        esm._speak_edge_tts_interruptible = MagicMock(return_value=True)
        esm._speak_windows_sapi = MagicMock(return_value=True)
        esm.speak("Namaste sir, main ready hoon.", language="hinglish", human_like=True)
        esm._speak_edge_tts_interruptible.assert_called_once()
        esm._speak_windows_sapi.assert_not_called()

        # When offline (edge-tts returns False), falls back to male SAPI5 with Roman transliteration
        esm._speak_edge_tts_interruptible.return_value = False
        esm.speak("नमस्ते सर", language="hi", human_like=True)
        esm._speak_windows_sapi.assert_called_once()

    def test_voice_mute_unmute_and_band_ho_shutdown(self):
        # 1. Voice mute & unmute commands
        self.dj.voice_muted = False
        r_mute = self.dj.process_command("chup ho ja")
        self.assertTrue(self.dj.voice_muted)
        self.assertIn("Muted", r_mute)

        r_unmute = self.dj.process_command("unmute")
        self.assertFalse(self.dj.voice_muted)
        self.assertIn("Unmuted", r_unmute)

        # 2. Voice exit / "band ho ja" shuts down JARVIS
        self.dj.shutdown_requested = False
        r_exit = self.dj.process_command("jarvis band ho ja")
        self.assertTrue(self.dj.shutdown_requested)
        self.assertIn("Shutting down", r_exit)


class TestWindowsFeatures(unittest.TestCase):
    def setUp(self):
        self._orig_cwd = os.getcwd()
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmpdir.name)
        os.chdir(self.tmp_path)
        self.cfg = jarvis.ConfigManager(str(self.tmp_path / "jarvis_config.json"))
        self.cfg.config["music_cache_dir"] = str(self.tmp_path / "music_cache")
        self.cfg.get.cache_clear()
        self.dm = jarvis.DataManager(str(self.tmp_path / "jarvis_data.json"))
        self.cm = jarvis.ContextMemory()
        self.sl = jarvis.SafetyLayer(self.cfg)
        self.ld = jarvis.EnhancedLanguageDetector()

    def tearDown(self):
        self.dm.shutdown()
        os.chdir(self._orig_cwd)
        self._tmpdir.cleanup()

    @unittest.skipUnless(sys.platform.startswith("win"), "Windows-only test")
    def test_windows_safety_paths(self):
        self.assertFalse(self.sl.is_path_safe("C:\\Windows\\System32\\cmd.exe"))
        self.assertFalse(self.sl.is_path_safe("c:\\windows\\explorer.exe"))
        self.assertFalse(self.sl.is_path_safe("C:\\Program Files\\SomeApp"))
        self.assertTrue(self.sl.is_path_safe(str(self.tmp_path / "safe_note.txt")))

    @unittest.skipUnless(sys.platform.startswith("win"), "Windows-only test")
    def test_windows_app_controller_open_close_and_window_ops(self):
        ac = jarvis.ApplicationController(jarvis.OSType.WINDOWS, self.cm)
        with patch("jarvis.os.startfile") as mock_start, patch("jarvis.subprocess.Popen") as mock_popen:
            res_settings = ac.open_application("settings")
            self.assertIn("Opening settings", res_settings)
            mock_start.assert_called_with("ms-settings:")

            with patch("jarvis.shutil.which", return_value="C:\\Windows\\System32\\notepad.exe"):
                res_np = ac.open_application("notepad")
                self.assertIn("notepad.exe", res_np)
                mock_popen.assert_called()

        with patch("jarvis.subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(returncode=0)
            res_close = ac.close_application("vscode")
            self.assertIn("Closing vscode", res_close)
            mock_run.assert_called_with(["taskkill", "/IM", "Code.exe", "/F"], capture_output=True, text=True, timeout=5)

    @unittest.skipUnless(sys.platform.startswith("win"), "Windows-only test")
    def test_windows_system_controller_lock_volume_and_info(self):
        sc = jarvis.SystemController(jarvis.OSType.WINDOWS, self.sl)
        with patch("jarvis.subprocess.run") as mock_run:
            res_lock = sc.lock_system()
            self.assertEqual(res_lock, "System locked, sir.")
            mock_run.assert_called_with(["rundll32.exe", "user32.dll,LockWorkStation"], check=True)

        with patch("jarvis.pyautogui.press") as mock_press:
            res_vol = sc.set_system_volume(40)
            self.assertEqual(res_vol, "System volume set to 40%, sir.")
            self.assertEqual(mock_press.call_count, 70)

        info = sc.get_system_info()
        self.assertIn("CPU:", info)
        self.assertIn("Memory:", info)

        fake_bat = MagicMock(percent=55, power_plugged=False, secsleft=4294967295)
        with patch("jarvis.psutil.sensors_battery", return_value=fake_bat):
            bat_str = sc.get_battery_status()
            self.assertIn("calculating", bat_str)
            self.assertNotIn("1193046", bat_str)

    @unittest.skipUnless(sys.platform.startswith("win"), "Windows-only test")
    def test_windows_whatsapp_and_music_browser_fallback(self):
        wc = jarvis.WhatsAppController(self.cfg, self.dm)
        wc.os_type = "Windows"
        with patch("jarvis.os.startfile") as mock_start:
            res_open = wc.open_whatsapp()
            self.assertIn("WhatsApp opened", res_open)
            mock_start.assert_called_once_with("whatsapp:")

        mc = jarvis.YouTubeMusicController(self.cfg, self.dm)
        mc.vlc_player = None
        mc.search_youtube = MagicMock(return_value=[{"title": "Test Track", "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ", "uploader": "Artist"}])
        with patch.object(mc, "_open_in_browser", return_value=True) as mock_browser:
            res_play = mc.play_youtube("Test Track")
            self.assertIn("Playing Test Track on YouTube in your browser", res_play)
            mock_browser.assert_called_once_with("https://www.youtube.com/watch?v=dQw4w9WgXcQ")

    @unittest.skipUnless(sys.platform.startswith("win"), "Windows-only test")
    def test_windows_vscode_venv_and_gtts_pygame_path(self):
        vc = jarvis.VSCodeController(self.cfg, self.dm)
        proj = self.tmp_path / "win_proj"
        scripts_py = proj / ".venv" / "Scripts" / "python.exe"
        scripts_py.parent.mkdir(parents=True)
        scripts_py.write_text("", encoding="utf-8")
        with patch("jarvis.subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(returncode=0, stdout="", stderr="")
            res = vc.install_packages(["requests"], project_dir=proj)
            self.assertIn("Installed requests", res)
            called_cmd = mock_run.call_args.args[0]
            self.assertEqual(called_cmd[0], str(scripts_py))

        mgr = jarvis.EnhancedSpeechManager(jarvis.OSType.WINDOWS, self.cfg, self.ld)
        with patch.object(mgr, "_play_audio_pygame_interruptible", return_value=True) as mock_pg, patch("jarvis.gTTS") as mock_gtts:
            ok = mgr._speak_gtts_interruptible("Namaste", lang="hi")
            self.assertTrue(ok)
            mock_gtts.assert_called_once()
            mock_pg.assert_called_once()

    def test_v2_diagnostics_feedback_loop_and_syntax_self_test(self):
        with patch("jarvis.sr.Microphone", side_effect=OSError("No Mic")):
            core = jarvis.JarvisMarkIEnhanced()
            try:
                with patch("jarvis.requests.get", side_effect=OSError("offline")):
                    diag = core.process_command("it's not working")
                assert diag is not None
                self.assertIn("System Diagnostics Report", diag)
                self.assertIn("AI (OpenRouter)", diag)

                ok_py, _ = core.vscode_controller.verify_syntax("def f():\n    return 1\n", "python")
                self.assertTrue(ok_py)
                bad_py, err = core.vscode_controller.verify_syntax("def f(:\n", "python")
                self.assertFalse(bad_py)
                self.assertIn("syntax error", err.lower())
                fp, lang = core.vscode_controller.create_file("schema", "sql")
                self.assertEqual(lang, "sql")
                self.assertEqual(Path(fp).suffix, ".sql")
            finally:
                core.system_monitor.stop_monitoring()
                core.data_manager.shutdown()

    def test_openrouter_free_fallback_key_management_and_offline_fallback(self):
        ai = jarvis.AIInterface(self.cfg, self.dm)
        ai.set_api_key("sk-or-test-key", model="openai/gpt-4o-mini")
        self.assertEqual(ai.api_key, "sk-or-test-key")
        self.assertEqual(ai.session.headers["Authorization"], "Bearer sk-or-test-key")

        # 402/404 on paid model automatically falls back to openrouter/free
        resp_402 = MagicMock(status_code=402)
        resp_ok = MagicMock(status_code=200)
        resp_ok.raise_for_status = MagicMock()
        resp_ok.json.return_value = {"choices": [{"message": {"content": "OpenRouter works cleanly, sir."}}]}
        ai.session.post = MagicMock(side_effect=[resp_402, resp_ok])
        reply = ai.query("say hello", use_cache=False)
        self.assertEqual(reply, "OpenRouter works cleanly, sir.")
        self.assertEqual(ai.session.post.call_count, 2)
        self.assertEqual(ai.session.post.call_args_list[1].kwargs["json"]["model"], "openrouter/free")

        # Key verification helper
        with patch("jarvis.requests.get", return_value=MagicMock(status_code=200)):
            ok, msg = ai.verify_api_key("sk-or-test-key")
            self.assertTrue(ok)
            self.assertIn("verified", msg.lower())

        # Empty-key fallback handles conversational turns cleanly when Ollama is unavailable
        ai.set_api_key("")
        ai.ensure_ollama_running = MagicMock(return_value=False)
        ai.session.post = MagicMock(side_effect=RuntimeError("offline"))
        joke = ai.query("tell me a joke", use_cache=False)
        self.assertIn("sir", joke.lower())


if __name__ == "__main__":
    unittest.main()
