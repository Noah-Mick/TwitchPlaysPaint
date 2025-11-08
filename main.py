"""
Main application entry point
"""
import asyncio
import argparse
import sys
import tkinter as tk
from config import TWITCH_TOKEN, TWITCH_CHANNEL
from canvas import DrawingCanvas
from command_handler import CommandHandler
from state_manager import StateManager
from twitch_bot import TwitchPlaysPaintBot
from debug_mode import DebugMode


class TwitchPlaysPaintApp:
    """Main application class"""
    
    def __init__(self, debug_mode: bool = False):
        self.debug_mode = debug_mode
        self.root = tk.Tk()
        self.root.title("Twitch Plays Paint")
        
        # Remove window decorations (title bar, borders) for true fullscreen
        self.root.overrideredirect(True)
        
        # Set window to fullscreen
        self.root.state('zoomed')  # Windows fullscreen
        # Alternative for other platforms: self.root.attributes('-fullscreen', True)
        
        # Bind Escape key to exit fullscreen (optional)
        self.root.bind('<Escape>', lambda e: self.root.quit())
        
        # Create canvas
        self.canvas = DrawingCanvas(self.root)
        
        # Create command handler
        self.command_handler = CommandHandler(self.canvas)
        
        # Create state manager
        self.state_manager = StateManager()
        
        # Debug GUI always available (will be initialized after loop is created)
        self.debug = None
        
        # Bot only starts if not in debug mode
        self.bot = None
        if not debug_mode:
            if not TWITCH_TOKEN or not TWITCH_CHANNEL:
                print("WARNING: TWITCH_TOKEN and TWITCH_CHANNEL not set")
                print("Running in debug mode (Twitch disabled)")
                print("Set environment variables to enable Twitch integration")
            else:
                self.bot = TwitchPlaysPaintBot(self.command_handler)
    
    async def initialize(self):
        """Initialize the application"""
        # Load saved state
        saved_image = await self.state_manager.load_state()
        if saved_image:
            self.canvas.load_image(saved_image)
            print("Loaded saved canvas state")
        
        # Start command handler
        await self.command_handler.start()
        
        # Start bot if available
        if self.bot:
            print("Starting Twitch bot...")
            asyncio.create_task(self.bot.start())
        else:
            print("Running without Twitch integration (debug mode)")
    
    async def save_state_periodically(self):
        """Periodically save canvas state"""
        while True:
            await asyncio.sleep(30)  # Save every 30 seconds
            try:
                image = self.canvas.get_image()
                await self.state_manager.save_state(image)
            except Exception as e:
                print(f"Error saving state: {e}")
    
    def run(self):
        """Run the application"""
        # Create async event loop
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        # Always initialize debug GUI (for command injection)
        self.debug = DebugMode(self.command_handler, self.root, loop)
        
        # Initialize
        loop.run_until_complete(self.initialize())
        
        # Start periodic state saving
        loop.create_task(self.save_state_periodically())
        
        # Schedule async tasks to run periodically in tkinter
        def process_async_tasks():
            """Process async tasks from tkinter"""
            try:
                loop.call_soon(loop.stop)
                loop.run_forever()
            except Exception:
                pass
            # Schedule next check
            self.root.after(10, process_async_tasks)
        
        # Start processing async tasks
        self.root.after(10, process_async_tasks)
        
        # Run tkinter main loop
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            print("\nShutting down...")
        finally:
            # Cleanup
            loop.run_until_complete(self.command_handler.stop())
            if self.debug:
                self.debug.stop()
            loop.close()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Twitch Plays Paint")
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Disable Twitch integration (debug GUI still available)"
    )
    args = parser.parse_args()
    
    app = TwitchPlaysPaintApp(debug_mode=args.debug)
    app.run()


if __name__ == "__main__":
    main()

