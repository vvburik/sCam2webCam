import json
import os

SETTINGS_FILE = "settings.json"

DEFAULT_SETTINGS = {
    "username": "admin",
    "password": "",
    "ip_address": "192.168.1.64",
    "channel": 1,
    "reconnect_delay": 2,
    "preview_title": "sCam2webCam",
    "log_level": "INFO",
    "theme": "dark",
    "virtual_device": "OBS Virtual Camera",
    "language": "en"
}

settings = {}

def load_settings():
    global settings
    if not os.path.exists(SETTINGS_FILE):
        settings = DEFAULT_SETTINGS.copy()
        write_to_disk()
    else:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            try:
                loaded = json.load(f)
                settings = DEFAULT_SETTINGS.copy()
                settings.update(loaded)
            except Exception:
                settings = DEFAULT_SETTINGS.copy()

def write_to_disk():
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=4)

def save_settings(new_settings):
    global settings
    settings.update(new_settings)
    write_to_disk()

def get_rtsp_url():
    return f"rtsp://{settings['username']}:{settings['password']}@{settings['ip_address']}:554/Streaming/Channels/{settings['channel']}01"

load_settings()

PREVIEW_TITLE = settings["preview_title"]
LOG_LEVEL = settings["log_level"]