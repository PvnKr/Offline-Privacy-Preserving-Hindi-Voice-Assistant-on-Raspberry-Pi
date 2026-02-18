import datetime
import os
import psutil
import random
import subprocess

# ==============================
# DHT11 SENSOR CONFIG
# ==============================

DEVICE_PATH = "/sys/bus/iio/devices/iio:device0"

def read_dht11():
    try:
        with open(os.path.join(DEVICE_PATH, "in_temp_input"), "r") as f:
            temp = float(f.read().strip()) / 1000.0

        with open(os.path.join(DEVICE_PATH, "in_humidityrelative_input"), "r") as f:
            hum = float(f.read().strip()) / 1000.0

        return temp, hum

    except Exception:
        return None, None


# ==============================
# MUSIC CONFIG
# ==============================

MUSIC_DIR = "/home/pavan/hindi-voice-agent/hindi-voice-agent/songs"

playlist = []
current_index = -1
player_process = None


# ==============================
# MAIN INTENT EXECUTION
# ==============================

def execute_intent(intent: str) -> str:

    global playlist, current_index, player_process

    if intent == "greet":
        return "नमस्ते! मैं आपकी सहायता के लिए तैयार हूँ।"

    elif intent == "time":
        now = datetime.datetime.now()
        return f"अभी समय है {now.hour} बजकर {now.minute} मिनट।"

    elif intent == "date":
        today = datetime.date.today()
        return f"आज की तारीख है {today.day}-{today.month}-{today.year}।"
    
    elif intent == "day":
        today = datetime.datetime.now().strftime("%A")

        # Optional: Hindi translation
        days_hindi = {
            "Monday": "सोमवार",
            "Tuesday": "मंगलवार",
            "Wednesday": "बुधवार",
            "Thursday": "गुरुवार",
            "Friday": "शुक्रवार",
            "Saturday": "शनिवार",
            "Sunday": "रविवार"
        }

        hindi_day = days_hindi.get(today, today)

        return f"आज {hindi_day} है।"

    elif intent == "temperature":
        temp, hum = read_dht11()

        if temp is not None:
            return f"अभी का तापमान {temp:.1f} डिग्री सेल्सियस है और नमी {hum:.1f} प्रतिशत है।"
        else:
            return "सेंसर से तापमान पढ़ने में समस्या आ रही है।"

    # ==============================
    # 🎵 PLAY MUSIC
    # ==============================

    elif intent == "play_music":

        if not os.path.exists(MUSIC_DIR):
            return "म्यूजिक फोल्डर नहीं मिला।"

        playlist = [f for f in os.listdir(MUSIC_DIR)
                    if f.endswith((".mp3", ".wav"))]

        if not playlist:
            return "म्यूजिक फोल्डर में कोई गाना नहीं है।"

        current_index = 0

        os.system("pkill mpg123")

        song_path = os.path.join(MUSIC_DIR, playlist[current_index])
        player_process = subprocess.Popen(["mpg123", song_path])

        return f"{playlist[current_index]} चला रहा हूँ।"

    # ==============================
    # ⏭ NEXT SONG
    # ==============================

    elif intent == "next_song":

        if not playlist:
            return "कोई प्लेलिस्ट उपलब्ध नहीं है।"

        current_index = (current_index + 1) % len(playlist)

        os.system("pkill mpg123")

        song_path = os.path.join(MUSIC_DIR, playlist[current_index])
        player_process = subprocess.Popen(["mpg123", song_path])

        return f"{playlist[current_index]} चला रहा हूँ।"

    # ==============================
    # ⏮ PREVIOUS SONG
    # ==============================

    elif intent == "previous_song":

        if not playlist:
            return "कोई प्लेलिस्ट उपलब्ध नहीं है।"

        current_index = (current_index - 1) % len(playlist)

        os.system("pkill mpg123")

        song_path = os.path.join(MUSIC_DIR, playlist[current_index])
        player_process = subprocess.Popen(["mpg123", song_path])

        return f"{playlist[current_index]} चला रहा हूँ।"

    # ==============================
    # 🛑 STOP MUSIC
    # ==============================

    elif intent == "stop_music":

        os.system("pkill mpg123")
        player_process = None
        return "गाना बंद कर दिया गया है।"

    # ==============================
    # 📃 LIST SONGS
    # ==============================

    elif intent == "list_songs":

        if not os.path.exists(MUSIC_DIR):
            return "म्यूजिक फोल्डर नहीं मिला।"

        songs = [f.replace(".mp3", "").replace(".wav", "")
                 for f in os.listdir(MUSIC_DIR)
                 if f.endswith((".mp3", ".wav"))]

        if not songs:
            return "म्यूजिक फोल्डर में कोई गाना नहीं है।"

        song_list = ", ".join(songs)

        return f"आपके पास ये गाने उपलब्ध हैं: {song_list}"

    # ==============================
    # 🔊 VOLUME CONTROL
    # ==============================

    elif intent == "volume_up":
        os.system("amixer set Master 10%+")
        return "आवाज़ बढ़ा दी गई है।"

    elif intent == "volume_down":
        os.system("amixer set Master 10%-")
        return "आवाज़ कम कर दी गई है।"


    # ==============================
    # SYSTEM INFO
    # ==============================

    elif intent == "cpu_usage":
        usage = psutil.cpu_percent(interval=1)
        return f"सीपीयू का उपयोग {usage} प्रतिशत है।"

    elif intent == "memory":
        mem = psutil.virtual_memory()
        free_mb = int(mem.available / (1024 * 1024))
        return f"उपलब्ध मेमोरी {free_mb} मेगाबाइट है।"

    elif intent == "shutdown":
        return "सिस्टम बंद किया जा रहा है।"
    
    elif intent == "good_morning":
        return "सुप्रभात! आपका दिन शुभ और मंगलमय हो।"
    
    elif intent == "good_night":
        return "शुभ रात्रि, कल मिलते हैं।"

    else:
        return "मुझे यह कमांड समझ नहीं आई।"