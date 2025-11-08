"""
Canvas drawing engine
"""
import tkinter as tk
from typing import Optional, List, Tuple
from PIL import Image, ImageDraw, ImageTk
from config import (
    CANVAS_WIDTH, CANVAS_HEIGHT, CANVAS_BG_COLOR,
    DISPLAY_WIDTH, DISPLAY_HEIGHT, SCALE_FACTOR
)
from command_parser import DrawingCommand, CommandType


class DrawingCanvas:
    """MS Paint-like canvas for drawing"""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        # Logical canvas size (what users input)
        self.width = CANVAS_WIDTH
        self.height = CANVAS_HEIGHT
        # Display size (what's shown on screen)
        self.display_width = DISPLAY_WIDTH
        self.display_height = DISPLAY_HEIGHT
        self.scale_factor = SCALE_FACTOR
        
        # Create PIL image for drawing (logical size)
        self.image = Image.new("RGB", (self.width, self.height), CANVAS_BG_COLOR)
        self.draw = ImageDraw.Draw(self.image)
        
        # Create tkinter canvas (display size)
        self.canvas = tk.Canvas(
            root,
            width=self.display_width,
            height=self.display_height,
            bg="white",
            cursor="crosshair"
        )
        self.canvas.pack(padx=0, pady=0)
        
        # Display initial image
        self.update_display()
        
        # History for undo (optional future feature)
        self.history: List[Image.Image] = []
    
    def hex_to_rgb(self, hex_color: str) -> Tuple[int, int, int]:
        """Convert hex color to RGB tuple"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def draw_pixel(self, x: int, y: int, color: str):
        """Draw a single pixel (logical coordinates, scales to 2x2 block on display)"""
        if 0 <= x < self.width and 0 <= y < self.height:
            rgb = self.hex_to_rgb(color)
            # Use putpixel for direct, reliable pixel setting at all coordinates including (0,0)
            # This will be scaled up to 2x2 (4 pixels) on display in update_display()
            self.image.putpixel((x, y), rgb)
            # Recreate ImageDraw object to keep it in sync
            self.draw = ImageDraw.Draw(self.image)
            self.update_display()
    
    def flood_fill(self, x: int, y: int, color: str):
        """Flood fill from a point"""
        if not (0 <= x < self.width and 0 <= y < self.height):
            return
        
        rgb = self.hex_to_rgb(color)
        target_color = self.image.getpixel((x, y))
        
        # If already the target color, do nothing
        if target_color == rgb:
            return
        
        # Use PIL's floodfill
        ImageDraw.floodfill(self.image, (x, y), rgb, thresh=0)
        self.draw = ImageDraw.Draw(self.image)
        self.update_display()
    
    def draw_rectangle(self, x1: int, y1: int, x2: int, y2: int, color: str):
        """Draw a rectangle"""
        # Ensure coordinates are within bounds
        x1 = max(0, min(x1, self.width - 1))
        y1 = max(0, min(y1, self.height - 1))
        x2 = max(0, min(x2, self.width - 1))
        y2 = max(0, min(y2, self.height - 1))
        
        rgb = self.hex_to_rgb(color)
        self.draw.rectangle([x1, y1, x2, y2], outline=rgb, fill=rgb)
        # Recreate ImageDraw object to ensure changes are committed
        self.draw = ImageDraw.Draw(self.image)
        self.update_display()
    
    def draw_circle(self, x: int, y: int, radius: int, color: str):
        """Draw a circle (allows partial drawing at edges by not clamping center coordinates)"""
        if radius <= 0:
            return
        
        # Calculate bounding box - allow it to extend beyond image bounds for partial circles
        x1 = x - radius
        y1 = y - radius
        x2 = x + radius
        y2 = y + radius
        
        rgb = self.hex_to_rgb(color)
        # Draw ellipse - PIL will automatically clip to image boundaries
        # If coordinates are negative or extend beyond bounds, PIL handles the clipping
        # This allows partial circles when center is outside or near edges
        try:
            self.draw.ellipse([x1, y1, x2, y2], outline=rgb, fill=rgb)
        except (ValueError, TypeError):
            # PIL might not handle very negative coordinates, so clip to reasonable bounds
            # Clip to image area but allow partial drawing at edges
            clipped_x1 = max(0, min(x1, self.width - 1))
            clipped_y1 = max(0, min(y1, self.height - 1))
            clipped_x2 = max(0, min(x2, self.width - 1))
            clipped_y2 = max(0, min(y2, self.height - 1))
            if clipped_x2 > clipped_x1 and clipped_y2 > clipped_y1:
                self.draw.ellipse([clipped_x1, clipped_y1, clipped_x2, clipped_y2], outline=rgb, fill=rgb)
        
        # Recreate ImageDraw object to ensure changes are committed
        self.draw = ImageDraw.Draw(self.image)
        self.update_display()
    
    def execute_command(self, command: DrawingCommand):
        """Execute a drawing command"""
        # Shift coordinates: user input 0-958 maps to canvas 1-959 (avoiding borders)
        # This prevents drawing at the very edges (0 and max) which have issues
        # Exception: Circles allow negative/out-of-bounds coordinates for partial shapes
        if command.command_type == CommandType.PIXEL:
            # Validate and shift coordinates
            # Reject negative or out-of-bounds coordinates
            if (command.x >= 0 and command.x < self.width - 1 and 
                command.y >= 0 and command.y < self.height - 1):
                canvas_x = command.x + 1
                canvas_y = command.y + 1
                self.draw_pixel(canvas_x, canvas_y, command.color)
        elif command.command_type == CommandType.FILL:
            # Reject negative or out-of-bounds coordinates
            if (command.x >= 0 and command.x < self.width - 1 and 
                command.y >= 0 and command.y < self.height - 1):
                canvas_x = command.x + 1
                canvas_y = command.y + 1
                self.flood_fill(canvas_x, canvas_y, command.color)
        elif command.command_type == CommandType.RECT:
            # Reject negative or out-of-bounds coordinates
            if (command.x >= 0 and command.x < self.width - 1 and 
                command.y >= 0 and command.y < self.height - 1 and
                command.x2 >= 0 and command.x2 < self.width - 1 and 
                command.y2 >= 0 and command.y2 < self.height - 1):
                canvas_x1 = command.x + 1
                canvas_y1 = command.y + 1
                canvas_x2 = command.x2 + 1
                canvas_y2 = command.y2 + 1
                self.draw_rectangle(canvas_x1, canvas_y1, canvas_x2, canvas_y2, command.color)
        elif command.command_type == CommandType.CIRCLE:
            # Circles allow negative and out-of-bounds coordinates for partial shapes
            # Only validate radius is positive
            if command.radius > 0:
                # Shift coordinates (but allow negatives for partial circles at edges)
                # Negative user coordinates will become negative canvas coordinates
                canvas_x = command.x + 1
                canvas_y = command.y + 1
                self.draw_circle(canvas_x, canvas_y, command.radius, command.color)
    
    def update_display(self):
        """Update the tkinter canvas display"""
        # Manually scale by creating display-sized image and expanding each pixel to 2x2
        # This ensures perfect pixel-perfect scaling without resize artifacts
        display_image = Image.new("RGB", (self.display_width, self.display_height), CANVAS_BG_COLOR)
        display_draw = ImageDraw.Draw(display_image)
        
        # Copy each logical pixel to a 2x2 block in the display image
        for y in range(self.height):
            for x in range(self.width):
                pixel_color = self.image.getpixel((x, y))
                # Calculate display coordinates (each logical pixel becomes 2x2)
                display_x = x * self.scale_factor
                display_y = y * self.scale_factor
                # Draw 2x2 rectangle in display image
                display_draw.rectangle([
                    display_x, 
                    display_y, 
                    display_x + self.scale_factor - 1, 
                    display_y + self.scale_factor - 1
                ], fill=pixel_color)
        
        # Convert PIL image to PhotoImage
        self.photo = ImageTk.PhotoImage(display_image)
        # Clear canvas and redraw
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.photo)
    
    def get_image(self) -> Image.Image:
        """Get the current image"""
        return self.image.copy()
    
    def load_image(self, image: Image.Image):
        """Load an image into the canvas"""
        self.image = image.copy()
        self.draw = ImageDraw.Draw(self.image)
        self.update_display()

