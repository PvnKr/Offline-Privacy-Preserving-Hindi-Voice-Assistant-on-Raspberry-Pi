import subprocess
from config import TTS_VOICE

def speak(text: str):
    if not text:
        return

    # Direct playback via ALSA (works reliably on Pi)
    subprocess.run(
        [
            "espeak-ng",
            "-v", TTS_VOICE,
            "-a", "200",   # volume
            "-s", "120",   # speed
            text
        ],
        check=False
    )