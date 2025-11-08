"""
Offline debug mode for testing without Twitch
"""
import asyncio
import tkinter as tk
from tkinter import ttk, scrolledtext
from typing import Optional
from command_parser import CommandParser, DrawingCommand
from permissions import RateLimiter, UserPermission
from state_manager import StateManager


class DebugMode:
    """Debug mode interface for offline testing"""
    
    def __init__(self, command_handler, parent_root=None, loop=None):
        self.command_handler = command_handler
        self.rate_limiter = RateLimiter()
        self.parser = CommandParser()
        self.state_manager = StateManager()
        self.running = False
        self.loop = loop or asyncio.get_event_loop()
        self.parent_root = parent_root  # Store reference to main window
        
        # Create debug GUI as Toplevel window
        if parent_root:
            self.root = tk.Toplevel(parent_root)
        else:
            self.root = tk.Tk()
        self.root.title("Twitch Plays Paint - Debug Mode")
        self.root.geometry("600x400")
        
        # Input frame
        input_frame = ttk.Frame(self.root, padding="10")
        input_frame.pack(fill=tk.X)
        
        ttk.Label(input_frame, text="Command:").pack(side=tk.LEFT, padx=5)
        self.command_entry = ttk.Entry(input_frame, width=50)
        self.command_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.command_entry.bind("<Return>", lambda e: self.process_command())
        
        ttk.Button(input_frame, text="Execute", command=self.process_command).pack(side=tk.LEFT, padx=5)
        
        # Permission selector and control buttons
        perm_frame = ttk.Frame(self.root, padding="10")
        perm_frame.pack(fill=tk.X)
        
        ttk.Label(perm_frame, text="User Role:").pack(side=tk.LEFT, padx=5)
        self.perm_var = tk.StringVar(value="default")
        perm_combo = ttk.Combobox(
            perm_frame,
            textvariable=self.perm_var,
            values=["default", "subscriber", "vip", "moderator", "broadcaster"],
            state="readonly",
            width=15
        )
        perm_combo.pack(side=tk.LEFT, padx=5)
        
        # Control buttons frame
        control_frame = ttk.Frame(perm_frame)
        control_frame.pack(side=tk.RIGHT, padx=5)
        
        ttk.Button(control_frame, text="Clear Log", command=self.clear_log).pack(side=tk.LEFT, padx=2)
        ttk.Button(control_frame, text="Clear Canvas", command=self.clear_canvas).pack(side=tk.LEFT, padx=2)
        ttk.Button(control_frame, text="Close", command=self.close_application).pack(side=tk.LEFT, padx=2)
        
        # Log output
        log_frame = ttk.Frame(self.root, padding="10")
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(log_frame, text="Command Log:").pack(anchor=tk.W)
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready - Enter commands in format: #FF0000 100 400")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.log("Debug GUI initialized. You can inject commands here.")
        self.log("Examples:")
        self.log("  #FF0000 100 400  (pixel)")
        self.log("  fill #00FF00 200 300  (flood fill)")
        self.log("  rect #0000FF 50 50 150 150  (rectangle)")
        self.log("  circle #FFFF00 400 300 50  (circle)")
    
    def log(self, message: str):
        """Add message to log"""
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def get_permission(self) -> UserPermission:
        """Get current permission level"""
        level = self.perm_var.get()
        return UserPermission(
            level=level,
            is_subscriber=level in ["subscriber", "vip", "moderator", "broadcaster"],
            is_vip=level in ["vip", "moderator", "broadcaster"],
            is_moderator=level in ["moderator", "broadcaster"],
            is_broadcaster=level == "broadcaster"
        )
    
    def process_command(self):
        """Process a command from the input field"""
        command_text = self.command_entry.get().strip()
        if not command_text:
            return
        
        self.command_entry.delete(0, tk.END)
        self.log(f"> {command_text}")
        
        # Parse command
        command = self.parser.parse(command_text)
        if not command:
            error = "Invalid command format"
            self.log(f"ERROR: {error}")
            self.status_var.set(f"Error: {error}")
            return
        
        # Get permission
        username = "debug_user"
        permission = self.get_permission()
        self.rate_limiter.set_user_permission(username, permission)
        
        # Check rate limit
        command_type = command.command_type.value
        can_execute, error = self.rate_limiter.can_execute(username, command_type)
        
        if not can_execute:
            self.log(f"ERROR: {error}")
            self.status_var.set(f"Error: {error}")
            return
        
        # Execute command asynchronously
        try:
            # Schedule async execution
            asyncio.run_coroutine_threadsafe(
                self._execute_async(command, username, command_text),
                self.loop
            )
            self.status_var.set(f"Queued: {command_type}")
        except Exception as e:
            error_msg = f"Execution error: {e}"
            self.log(f"ERROR: {error_msg}")
            self.status_var.set(f"Error: {error_msg}")
    
    async def _execute_async(self, command: DrawingCommand, username: str, command_text: str):
        """Execute command asynchronously"""
        try:
            success = await self.command_handler.execute_command(command, username)
            if success:
                await self.state_manager.log_command(username, command_text, True, None)
                # Update UI from async context
                self.root.after(0, lambda: self.log(f"SUCCESS: {command.command_type.value} executed"))
                self.root.after(0, lambda: self.status_var.set(f"Success: {command.command_type.value}"))
            else:
                await self.state_manager.log_command(username, command_text, False, "Execution failed")
                self.root.after(0, lambda: self.log(f"ERROR: Execution failed"))
                self.root.after(0, lambda: self.status_var.set("Error: Execution failed"))
        except Exception as e:
            await self.state_manager.log_command(username, command_text, False, str(e))
            self.root.after(0, lambda: self.log(f"ERROR: {e}"))
            self.root.after(0, lambda: self.status_var.set(f"Error: {e}"))
    
    def clear_log(self):
        """Clear the command log"""
        self.log_text.delete(1.0, tk.END)
        self.log("Log cleared.")
    
    def clear_canvas(self):
        """Clear the canvas"""
        try:
            from config import CANVAS_BG_COLOR
            from PIL import Image, ImageDraw
            # Get the canvas from command handler
            canvas = self.command_handler.canvas
            # Clear by creating a new image
            canvas.image = Image.new("RGB", (canvas.width, canvas.height), CANVAS_BG_COLOR)
            canvas.draw = ImageDraw.Draw(canvas.image)
            canvas.update_display()
            self.log("Canvas cleared.")
            self.status_var.set("Canvas cleared")
        except Exception as e:
            self.log(f"ERROR clearing canvas: {e}")
            self.status_var.set(f"Error: {e}")
    
    def close_application(self):
        """Close the entire application"""
        # Quit the main application window (which will close everything)
        if self.parent_root:
            self.parent_root.quit()
        else:
            self.root.quit()
    
    def show(self):
        """Show the debug GUI window"""
        self.running = True
        if self.root.winfo_exists():
            self.root.deiconify()
            self.root.lift()
            self.root.focus_force()
    
    def stop(self):
        """Stop the debug mode"""
        self.running = False
        if self.root.winfo_exists():
            self.root.destroy()

