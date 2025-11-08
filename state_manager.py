"""
State persistence and replay log system
"""
import json
import os
import aiofiles
from datetime import datetime
from typing import Optional, List, Dict
from PIL import Image
from config import STATE_DIR, LOG_DIR, STATE_FILE, REPLAY_LOG


class StateManager:
    """Manages canvas state persistence and replay logs"""
    
    def __init__(self):
        # Ensure directories exist
        os.makedirs(STATE_DIR, exist_ok=True)
        os.makedirs(LOG_DIR, exist_ok=True)
    
    async def save_state(self, image: Image.Image, metadata: Optional[Dict] = None):
        """Save canvas state to file"""
        try:
            # Save image
            image_path = STATE_FILE.replace('.json', '.png')
            image.save(image_path)
            
            # Save metadata
            state_data = {
                "timestamp": datetime.now().isoformat(),
                "image_path": image_path,
                "metadata": metadata or {}
            }
            
            async with aiofiles.open(STATE_FILE, 'w') as f:
                await f.write(json.dumps(state_data, indent=2))
        except Exception as e:
            print(f"Error saving state: {e}")
    
    async def load_state(self) -> Optional[Image.Image]:
        """Load canvas state from file"""
        try:
            if not os.path.exists(STATE_FILE):
                return None
            
            async with aiofiles.open(STATE_FILE, 'r') as f:
                state_data = json.loads(await f.read())
            
            image_path = state_data.get("image_path", STATE_FILE.replace('.json', '.png'))
            if os.path.exists(image_path):
                return Image.open(image_path)
            return None
        except Exception as e:
            print(f"Error loading state: {e}")
            return None
    
    async def log_command(self, username: str, command: str, success: bool, error: Optional[str] = None):
        """Log a command to the replay log"""
        try:
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "username": username,
                "command": command,
                "success": success,
                "error": error
            }
            
            async with aiofiles.open(REPLAY_LOG, 'a') as f:
                await f.write(json.dumps(log_entry) + "\n")
        except Exception as e:
            print(f"Error logging command: {e}")
    
    async def get_replay_log(self, limit: Optional[int] = None) -> List[Dict]:
        """Get replay log entries"""
        try:
            if not os.path.exists(REPLAY_LOG):
                return []
            
            entries = []
            async with aiofiles.open(REPLAY_LOG, 'r') as f:
                async for line in f:
                    if line.strip():
                        entries.append(json.loads(line.strip()))
            
            if limit:
                entries = entries[-limit:]
            
            return entries
        except Exception as e:
            print(f"Error reading replay log: {e}")
            return []

