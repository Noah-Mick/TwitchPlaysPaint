"""
Configuration file for Twitch Plays Paint
"""
import os
from typing import Dict

# Twitch Configuration
TWITCH_TOKEN = os.getenv("TWITCH_TOKEN", "")
TWITCH_CHANNEL = os.getenv("TWITCH_CHANNEL", "")
TWITCH_CLIENT_ID = os.getenv("TWITCH_CLIENT_ID", "")
TWITCH_CLIENT_SECRET = os.getenv("TWITCH_CLIENT_SECRET", "")

# Canvas Configuration
# Logical canvas size (what users input coordinates for)
CANVAS_WIDTH = 960
CANVAS_HEIGHT = 540
# Display resolution (full screen)
DISPLAY_WIDTH = 1920
DISPLAY_HEIGHT = 1080
CANVAS_BG_COLOR = "#FFFFFF"
# Scale factor (display / logical)
SCALE_FACTOR = DISPLAY_WIDTH // CANVAS_WIDTH  # Should be 2

# Rate Limits (commands per minute)
RATE_LIMITS: Dict[str, int] = {
    "default": 5,      # Regular users
    "subscriber": 10,  # Subscribers
    "vip": 15,         # VIPs
    "moderator": 20,   # Moderators
    "broadcaster": 30  # Streamer
}

# Command Permissions
# True = allowed, False = restricted
COMMAND_PERMISSIONS: Dict[str, Dict[str, bool]] = {
    "pixel": {
        "default": True,
        "subscriber": True,
        "vip": True,
        "moderator": True,
        "broadcaster": True
    },
    "fill": {
        "default": False,
        "subscriber": True,
        "vip": True,
        "moderator": True,
        "broadcaster": True
    },
    "rect": {
        "default": False,
        "subscriber": False,
        "vip": True,
        "moderator": True,
        "broadcaster": True
    },
    "circle": {
        "default": False,
        "subscriber": False,
        "vip": True,
        "moderator": True,
        "broadcaster": True
    }
}

# State Persistence
STATE_DIR = "state"
LOG_DIR = "logs"
STATE_FILE = os.path.join(STATE_DIR, "canvas_state.json")
REPLAY_LOG = os.path.join(LOG_DIR, "replay.log")

