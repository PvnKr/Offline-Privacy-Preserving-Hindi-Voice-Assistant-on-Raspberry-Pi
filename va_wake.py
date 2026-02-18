import json
import pyaudio
from vosk import Model, KaldiRecognizer

from config import MODEL_PATH, SAMPLE_RATE, BUFFER_SIZE
from intent import detect_intent
from commands import execute_intent
from tts import speak


# ---------- SETTINGS ----------
WAKE_WORDS = ["राज"]
awake = False


# ---------- HELPERS ----------
def contains_wake_word(text):
    return any(w in text for w in WAKE_WORDS)




# ---------- MAIN ----------
def run_voice_assistant():
    global awake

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
    print("🎤 हिंदी वॉयस असिस्टेंट चालू है")
    print("Wake word बोलें: 'आर्या '")

    try:
        while True:
            data = stream.read(BUFFER_SIZE, exception_on_overflow=False)

            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                text = result.get("text", "").strip().lower()

                recognizer.Reset()

                if not text:
                    continue

                print("\nसुना:", text)

                # ---------- WAKE MODE ----------
                if not awake:
                    if contains_wake_word(text):
                        print("Wake word detected ✅")
                        speak("जी बोलिए")
                        awake = True
                    continue

                # ---------- HINDI CHECK ----------
               

                # ---------- COMMAND ----------
                intent = detect_intent(text)
                print("Detected Intent:", intent)

                response = execute_intent(intent)
                print("Assistant:", response)

                speak(response)

                # Sleep again
                awake = False

                if intent == "shutdown":
                    break

    except KeyboardInterrupt:
        print("\nAssistant बंद किया गया")

    finally:
        stream.stop_stream()
        stream.close()
        audio.terminate()


if __name__ == "__main__":
    run_voice_assistant()