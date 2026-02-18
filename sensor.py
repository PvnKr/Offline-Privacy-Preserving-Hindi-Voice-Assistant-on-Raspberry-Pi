import os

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