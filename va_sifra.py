import json
import time
import pyaudio
from vosk import Model, KaldiRecognizer

from config import MODEL_PATH, SAMPLE_RATE, BUFFER_SIZE
from intent import detect_intent
from commands import execute_intent
from tts import speak

# Wake words (Hindi + English)
WAKE_WORDS = ["शिप्रा", "सिफ्रा", "सिफरा"]


def run_voice_assistant():
    model = Model(MODEL_PATH)
    recognizer = KaldiRecognizer(model, SAMPLE_RATE)

    audio = pyaudio.PyAudio()
    stream = audio.open(
        format=pyaudio.paInt16,
        channels=1,
        rate=SAMPLE_RATE,
        input=True,
        frames_per_buffer=BUFFER_SIZE
    )

    stream.start_stream()

    print("🎤 हिंदी वॉयस असिस्टेंट चालू है...")
    print(f"Wake words: {WAKE_WORDS}")

    awake = False
    last_active = time.time()

    try:
        while True:
            data = stream.read(BUFFER_SIZE, exception_on_overflow=False)

            # Auto-sleep after 10s
            if awake and time.time() - last_active > 10:
                print("⏳ Going to sleep...")
                awake = False

            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                text = result.get("text", "").strip().lower()

                recognizer.Reset()

                if not text:
                    continue

                print("\nHeard:", text)

                # -----------------------------
                # WAKE WORD DETECTION
                # -----------------------------
                if any(w in text for w in WAKE_WORDS):
                    awake = True
                    last_active = time.time()

                    print("✅ Wake word detected")

                    # Jarvis-style acknowledgement
                    speak("हाँ")

                    # If only wake word spoken → wait for next command
                    if text in WAKE_WORDS:
                        continue

                if not awake:
                    continue

                # -----------------------------
                # COMMAND PROCESSING
                # -----------------------------
                print("User Command:", text)

                intent = detect_intent(text)
                print("Detected Intent:", intent)

                response = execute_intent(intent)
                print("Assistant:", response)

                speak(response)

                last_active = time.time()

                if intent == "shutdown":
                    break

    except KeyboardInterrupt:
        print("\nAssistant stopped by user")

    finally:
        stream.stop_stream()
        stream.close()
        audio.terminate()


if __name__ == "__main__":
    run_voice_assistant()