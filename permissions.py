"""
Permission and rate limiting system
"""
import time
from collections import defaultdict
from typing import Dict, Optional
from dataclasses import dataclass
from config import RATE_LIMITS, COMMAND_PERMISSIONS


@dataclass
class UserPermission:
    """User permission level"""
    level: str
    is_subscriber: bool = False
    is_vip: bool = False
    is_moderator: bool = False
    is_broadcaster: bool = False

    def get_effective_level(self) -> str:
        """Get the effective permission level"""
        if self.is_broadcaster:
            return "broadcaster"
        elif self.is_moderator:
            return "moderator"
        elif self.is_vip:
            return "vip"
        elif self.is_subscriber:
            return "subscriber"
        else:
            return "default"

    def can_use_command(self, command: str) -> bool:
        """Check if user can use a specific command"""
        level = self.get_effective_level()
        return COMMAND_PERMISSIONS.get(command, {}).get(level, False)

    def get_rate_limit(self) -> int:
        """Get rate limit for this user"""
        level = self.get_effective_level()
        return RATE_LIMITS.get(level, RATE_LIMITS["default"])


class RateLimiter:
    """Rate limiter for user commands"""
    
    def __init__(self):
        self.user_commands: Dict[str, list] = defaultdict(list)
        self.user_permissions: Dict[str, UserPermission] = {}
    
    def set_user_permission(self, username: str, permission: UserPermission):
        """Set permission level for a user"""
        self.user_permissions[username.lower()] = permission
    
    def get_user_permission(self, username: str) -> UserPermission:
        """Get permission level for a user"""
        return self.user_permissions.get(
            username.lower(),
            UserPermission(level="default")
        )
    
    def can_execute(self, username: str, command: str) -> tuple[bool, Optional[str]]:
        """
        Check if user can execute a command
        Returns: (can_execute, error_message)
        """
        username_lower = username.lower()
        permission = self.get_user_permission(username_lower)
        
        # Check command permission
        if not permission.can_use_command(command):
            return False, f"Command '{command}' requires higher permissions"
        
        # Check rate limit
        rate_limit = permission.get_rate_limit()
        now = time.time()
        minute_ago = now - 60
        
        # Clean old commands
        self.user_commands[username_lower] = [
            cmd_time for cmd_time in self.user_commands[username_lower]
            if cmd_time > minute_ago
        ]
        
        # Check if under rate limit
        if len(self.user_commands[username_lower]) >= rate_limit:
            return False, f"Rate limit exceeded ({rate_limit} commands/minute)"
        
        # Record command
        self.user_commands[username_lower].append(now)
        return True, None

