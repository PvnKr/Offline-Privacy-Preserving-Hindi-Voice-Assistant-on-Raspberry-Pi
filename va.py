import json
import pyaudio
from vosk import Model, KaldiRecognizer

from config import MODEL_PATH, SAMPLE_RATE, BUFFER_SIZE
from intent import detect_intent
from commands import execute_intent
from tts import speak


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
    print("🎤 हिंदी वॉयस असिस्टेंट चालू है (Ctrl+C से बंद करें)")

    try:
        while True:
            data = stream.read(BUFFER_SIZE, exception_on_overflow=False)

            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                text = result.get("text", "").strip()

                # Reset recognizer state for next utterance
                recognizer.Reset()

                if not text:
                    continue

                print("\nUser:", text)

                intent = detect_intent(text)
                print("Detected Intent:", intent)

                response = execute_intent(intent)
                print("Assistant:", response)

                speak(response)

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
