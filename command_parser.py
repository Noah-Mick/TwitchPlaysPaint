"""
Command parser for drawing commands
"""
import re
from typing import Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class CommandType(Enum):
    PIXEL = "pixel"
    FILL = "fill"
    RECT = "rect"
    CIRCLE = "circle"


@dataclass
class DrawingCommand:
    """Parsed drawing command"""
    command_type: CommandType
    color: str  # Hex color like "#FF0000"
    x: int
    y: int
    x2: Optional[int] = None  # For rectangle
    y2: Optional[int] = None  # For rectangle
    radius: Optional[int] = None  # For circle
    
    def __post_init__(self):
        """Validate color format"""
        if not re.match(r'^#[0-9A-Fa-f]{6}$', self.color):
            raise ValueError(f"Invalid color format: {self.color}")


class CommandParser:
    """Parser for chat commands"""
    
    # Regex patterns
    # Allow negative numbers for circle commands (for partial circles at edges)
    PIXEL_PATTERN = re.compile(r'^#([0-9A-Fa-f]{6})\s+(-?\d+)\s+(-?\d+)$')
    FILL_PATTERN = re.compile(r'^fill\s+#([0-9A-Fa-f]{6})\s+(-?\d+)\s+(-?\d+)$', re.IGNORECASE)
    RECT_PATTERN = re.compile(r'^rect\s+#([0-9A-Fa-f]{6})\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)$', re.IGNORECASE)
    CIRCLE_PATTERN = re.compile(r'^circle\s+#([0-9A-Fa-f]{6})\s+(-?\d+)\s+(-?\d+)\s+(\d+)$', re.IGNORECASE)
    
    @staticmethod
    def parse(message: str) -> Optional[DrawingCommand]:
        """
        Parse a chat message into a drawing command
        Returns None if message doesn't match any command format
        """
        message = message.strip()
        
        # Try pixel command: #RRGGBB X Y
        match = CommandParser.PIXEL_PATTERN.match(message)
        if match:
            color = f"#{match.group(1).upper()}"
            x, y = int(match.group(2)), int(match.group(3))
            return DrawingCommand(CommandType.PIXEL, color, x, y)
        
        # Try fill command: fill #RRGGBB X Y
        match = CommandParser.FILL_PATTERN.match(message)
        if match:
            color = f"#{match.group(1).upper()}"
            x, y = int(match.group(2)), int(match.group(3))
            return DrawingCommand(CommandType.FILL, color, x, y)
        
        # Try rectangle command: rect #RRGGBB X1 Y1 X2 Y2
        match = CommandParser.RECT_PATTERN.match(message)
        if match:
            color = f"#{match.group(1).upper()}"
            x1, y1 = int(match.group(2)), int(match.group(3))
            x2, y2 = int(match.group(4)), int(match.group(5))
            return DrawingCommand(CommandType.RECT, color, x1, y1, x2, y2)
        
        # Try circle command: circle #RRGGBB X Y RADIUS
        match = CommandParser.CIRCLE_PATTERN.match(message)
        if match:
            color = f"#{match.group(1).upper()}"
            x, y = int(match.group(2)), int(match.group(3))
            radius = int(match.group(4))
            return DrawingCommand(CommandType.CIRCLE, color, x, y, radius=radius)
        
        return None

