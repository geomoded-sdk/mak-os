# =============================================================================
#  pineapple voice — síntese e reconhecimento de voz locais para o Pineapple AI
#
#  TTS: espeak-ng (padrão) ou piper (qualidade, opcional)
#  STT: Vosk (offline) — gravação via arecord
# =============================================================================
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

TTS_ENGINE = os.environ.get("PINEAPPLE_TTS", "espeak").lower()
VOSK_MODEL_DIR = os.environ.get("VOSK_MODEL_DIR", str(Path.home() / ".local/share/vosk"))
LANG = os.environ.get("PINEAPPLE_LANG", "pt-BR")
VOSK_VENV_DIR = Path.home() / ".local/share/pineapple-voice/venv"


def _prepare_optional_voice_venv():
    """Expose optional venv packages to the system-Python voice module."""
    venv_bin = VOSK_VENV_DIR / "bin"
    if venv_bin.is_dir():
        os.environ["PATH"] = str(venv_bin) + os.pathsep + os.environ.get("PATH", "")
    for site_packages in VOSK_VENV_DIR.glob("lib/python*/site-packages"):
        if site_packages.is_dir() and str(site_packages) not in sys.path:
            sys.path.insert(0, str(site_packages))


class TTS:
    """Síntese de voz local com fallback entre Piper e espeak-ng."""

    @staticmethod
    def available():
        return shutil.which("espeak-ng") is not None or shutil.which("piper") is not None

    @staticmethod
    def _player():
        for name in ("pw-play", "paplay", "aplay"):
            player = shutil.which(name)
            if player:
                return player
        return None

    def speak(self, text: str):
        piper = shutil.which("piper")
        player = self._player()
        model = (
            Path.home() / ".local/share/piper-voices" / "pt_BR"
            / "onix" / "pt_BR-onix-medium.onnx"
        )

        prefer_piper = TTS_ENGINE == "piper"
        if piper and player and model.is_file() and (prefer_piper or TTS_ENGINE != "espeak"):
            try:
                with tempfile.TemporaryDirectory() as tmp:
                    audio = Path(tmp) / "speech.wav"
                    subprocess.run(
                        [piper, "--model", str(model), "--output_file", str(audio)],
                        input=text, text=True, check=True,
                    )
                    if audio.is_file() and audio.stat().st_size:
                        subprocess.run([player, str(audio)], check=True)
                        return
            except (OSError, subprocess.SubprocessError):
                # Piper/model/player may fail; use the installed fallback below.
                pass

        espeak = shutil.which("espeak-ng")
        if espeak:
            subprocess.run([espeak, "-v", "pt-br", "-s", "150", text], check=True)
            return

        if piper and player and model.is_file():
            with tempfile.TemporaryDirectory() as tmp:
                audio = Path(tmp) / "speech.wav"
                subprocess.run(
                    [piper, "--model", str(model), "--output_file", str(audio)],
                    input=text, text=True, check=True,
                )
                subprocess.run([player, str(audio)], check=True)
                return
        raise RuntimeError("TTS indisponível: instale espeak-ng ou configure Piper com modelo e player de áudio")


class STT:
    """Reconhecimento de voz offline com Vosk."""

    MODEL_URL = "https://alphacephei.com/vosk/models/vosk-model-small-pt-0.3.zip"
    MODEL_NAME = "vosk-model-small-pt-0.3"

    @staticmethod
    def available():
        _prepare_optional_voice_venv()\n        return shutil.which("arecord") is not None and importlib.util.find_spec("vosk") is not None

    def _ensure_model(self):
        model_root = Path(VOSK_MODEL_DIR)
        model_path = model_root / self.MODEL_NAME
        if model_path.is_dir():
            return model_path
        # Also support a user-specified path that already points at the model.
        if (model_root / "am").is_dir() and (model_root / "conf").is_dir():
            return model_root

        print("Baixando modelo de voz (pt-BR)...")
        model_root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "vosk.zip"
            subprocess.run(["wget", "-q", self.MODEL_URL, "-O", str(archive)], check=True)
            subprocess.run(["unzip", "-q", "-o", str(archive), "-d", str(model_root)], check=True)
        if not model_path.is_dir():
            raise RuntimeError("download do modelo Vosk terminou, mas a pasta esperada não existe")
        return model_path

    def listen(self, seconds: int = 5) -> str:
        if not self.available():
            raise RuntimeError("instale arecord e Vosk para usar reconhecimento de voz")
        seconds = max(1, min(int(seconds), 30))
        from vosk import KaldiRecognizer, Model

        model = Model(str(self._ensure_model()))
        with tempfile.TemporaryDirectory() as tmp:
            wav_path = Path(tmp) / "capture.wav"
            subprocess.run(
                ["arecord", "-f", "S16_LE", "-r", "16000", "-c", "1",
                 "-d", str(seconds), str(wav_path)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            with wave.open(str(wav_path), "rb") as wf:
                rec = KaldiRecognizer(model, 16000)
                while True:
                    data = wf.readframes(4000)
                    if not data:
                        break
                    rec.AcceptWaveform(data)
                return json.loads(rec.FinalResult()).get("text", "")


class VoiceAssistant:
    """Liga voz -> agente -> resposta falada."""

    def __init__(self, agent, tts=None, stt=None):
        self.agent = agent
        self.tts = tts or TTS()
        self.stt = stt or STT()

    def run_once(self, seconds: int = 5) -> str:
        text = self.stt.listen(seconds)
        if not text:
            return "não escutei nada"
        print(f"[voz->texto] {text}")
        reply = self.agent.handle(text)
        print(f"[resposta] {reply}")
        try:
            self.tts.speak(reply)
        except RuntimeError as e:
            print(f"[tts] {e}")
        return reply


def cli() -> int:
    import sys

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from pineapple_ai import Agent, OllamaClient

    agent = Agent(OllamaClient())
    va = VoiceAssistant(agent)
    seconds = 5
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        seconds = int(sys.argv[1])
    try:
        va.run_once(seconds)
    except RuntimeError as e:
        print(f"erro: {e}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(cli())
