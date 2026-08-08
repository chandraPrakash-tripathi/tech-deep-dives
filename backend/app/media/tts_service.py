"""
TTS abstraction. Tries Piper first (higher quality). If Piper is not installed
or fails, falls back automatically to eSpeak-NG. This keeps setup unblocked —
per project rule #27 (fallback rule) TTS must never stop the pipeline.

To swap in a different engine later (e.g. ElevenLabs, Azure), implement a new
`synthesize()` and change ENGINE_ORDER below.
"""
import shutil
import subprocess
from app.config import settings

PIPER_MODEL_ENV_HINT = (
    "Piper needs a voice model (.onnx). Set PIPER_MODEL_PATH in backend/.env "
    "and download a voice from https://github.com/rhasspy/piper/releases "
    "if you want higher quality narration. Falling back to eSpeak otherwise."
)


def _piper_available() -> bool:
    import os
    piper_bin = shutil.which("piper")
    model_path = os.environ.get("PIPER_MODEL_PATH", "")
    return bool(piper_bin) and bool(model_path) and os.path.exists(model_path)


def _synthesize_piper(text: str, out_wav_path: str) -> bool:
    import os
    model_path = os.environ.get("PIPER_MODEL_PATH", "")
    try:
        proc = subprocess.run(
            ["piper", "--model", model_path, "--output_file", out_wav_path],
            input=text.encode("utf-8"),
            capture_output=True,
            timeout=60,
        )
        return proc.returncode == 0
    except Exception:
        return False


def _espeak_available() -> bool:
    return shutil.which("espeak") is not None or shutil.which("espeak-ng") is not None


def _synthesize_espeak(text: str, out_wav_path: str) -> bool:
    binary = shutil.which("espeak-ng") or shutil.which("espeak")
    if not binary:
        return False
    try:
        # -s 165 (words/min) is a natural-ish pace for narration
        proc = subprocess.run(
            [binary, "-s", "165", "-w", out_wav_path, text],
            capture_output=True,
            timeout=60,
        )
        return proc.returncode == 0
    except Exception:
        return False


def synthesize(text: str, out_wav_path: str) -> dict:
    """
    Returns {"engine": "piper"|"espeak"|"none", "path": out_wav_path, "ok": bool}
    """
    if _piper_available():
        if _synthesize_piper(text, out_wav_path):
            return {"engine": "piper", "path": out_wav_path, "ok": True}

    if _espeak_available():
        if _synthesize_espeak(text, out_wav_path):
            return {"engine": "espeak", "path": out_wav_path, "ok": True}

    return {
        "engine": "none",
        "path": out_wav_path,
        "ok": False,
        "error": (
            "No TTS engine available. Install eSpeak-NG "
            "(https://github.com/espeak-ng/espeak-ng/releases) and ensure it's on PATH, "
            "or install Piper and set PIPER_MODEL_PATH. " + PIPER_MODEL_ENV_HINT
        ),
    }
