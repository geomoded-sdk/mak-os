"""Testes do módulo de voz do Pineapple AI (sem exigir mic/áudio)."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "AI"))
from pineapple_ai import Agent  # noqa: E402
import voice  # noqa: E402


class FakeClient:
    def available(self):
        return False


class TestVoiceAssistant(unittest.TestCase):
    def test_run_once_no_speech(self):
        agent = Agent(FakeClient())
        va = voice.VoiceAssistant(agent)

        class FakeSTT:
            def listen(self, seconds):
                return ""

        class FakeTTS:
            def speak(self, text):
                raise AssertionError("não deve falar sem texto")

        va.stt = FakeSTT()
        va.tts = FakeTTS()
        self.assertEqual(va.run_once(5), "não escutei nada")

    def test_run_once_with_speech_and_tts(self):
        agent = Agent(FakeClient())

        class FakeSTT:
            def listen(self, seconds):
                return "abrir a calculadora"

        class FakeTTS:
            def __init__(self):
                self.spoken = []

            def speak(self, text):
                self.spoken.append(text)

        va = voice.VoiceAssistant(agent)
        va.stt = FakeSTT()
        tts = FakeTTS()
        va.tts = tts

        reply = va.run_once(5)
        self.assertTrue(reply)
        self.assertTrue(tts.spoken)

    def test_tts_detects_missing_engine(self):
        with patch("shutil.which", return_value=None):
            self.assertFalse(voice.TTS.available())

    def test_piper_generates_and_plays_wav_from_stdin(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            model = home / ".local/share/piper-voices/pt_BR/onix/pt_BR-onix-medium.onnx"
            model.parent.mkdir(parents=True)
            model.write_bytes(b"fake model")
            found = {"piper": "/usr/bin/piper", "pw-play": "/usr/bin/pw-play"}

            def which(name):
                return found.get(name)

            calls = []

            def run(command, **kwargs):
                calls.append((command, kwargs))
                if "--output_file" in command:
                    output = Path(command[command.index("--output_file") + 1])
                    output.write_bytes(b"fake wav")
                return None

            with patch("voice.Path.home", return_value=home), \
                 patch("voice.TTS_ENGINE", "piper"), \
                 patch("voice.shutil.which", side_effect=which), \
                 patch("voice.subprocess.run", side_effect=run):
                voice.TTS().speak("teste do abacaxi")

            self.assertEqual(len(calls), 2)
            self.assertEqual(calls[0][1]["input"], "teste do abacaxi")
            self.assertTrue(calls[0][1]["text"])
            self.assertEqual(calls[1][0][0], "/usr/bin/pw-play")

    def test_stt_detects_arecord_without_sox(self):
        with patch("voice._prepare_optional_voice_venv"), \
             patch("voice.shutil.which", side_effect=lambda name: "/usr/bin/arecord" if name == "arecord" else None), \
             patch("voice.importlib.util.find_spec", return_value=object()):
            self.assertTrue(voice.STT.available())

    def test_stt_returns_nested_model_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            model = Path(tmp) / voice.STT.MODEL_NAME
            model.mkdir()
            with patch.object(voice, "VOSK_MODEL_DIR", tmp):
                self.assertEqual(voice.STT()._ensure_model(), model)


if __name__ == "__main__":
    unittest.main()
