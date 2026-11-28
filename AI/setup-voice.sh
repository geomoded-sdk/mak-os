#!/bin/bash
# =============================================================================
#  setup-voice.sh — dependências opcionais de voz do Pineapple Assistant
# =============================================================================
set -euo pipefail

VENV="$HOME/.local/share/pineapple-voice/venv"
MODEL_DIR="$HOME/.local/share/vosk"
MODEL_NAME="vosk-model-small-pt-0.3"
MODEL_URL="https://alphacephei.com/vosk/models/vosk-model-small-pt-0.3.zip"

echo "==> Instalando TTS e captura de áudio"
sudo apt install -y espeak-ng alsa-utils python3-venv wget unzip

echo "==> Criando ambiente virtual para o Vosk (sem alterar o Python do sistema)"
mkdir -p "$(dirname "$VENV")"
python3 -m venv "$VENV"
"$VENV/bin/python" -m pip install --upgrade pip
"$VENV/bin/python" -m pip install vosk

echo "==> Baixando modelo de reconhecimento pt-BR"
mkdir -p "$MODEL_DIR"
if [ ! -d "$MODEL_DIR/$MODEL_NAME" ]; then
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' EXIT
  wget -q "$MODEL_URL" -O "$tmp/vosk.zip"
  unzip -q -o "$tmp/vosk.zip" -d "$MODEL_DIR"
fi

echo "==> Opcional: instalar o mecanismo Piper"
read -r -p "Instalar Piper (voz alternativa)? [s/N] " resp
if [[ "$resp" =~ ^[sS]$ ]]; then
  "$VENV/bin/python" -m pip install piper-tts
  echo "Piper instalado. Para usá-lo, configure PINEAPPLE_TTS=piper e instale uma voz compatível em ~/.local/share/piper-voices/pt_BR/onix/"
fi

echo "==> Pronto! Teste: pineapple-voice 5"
