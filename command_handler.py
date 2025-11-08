"""
Command handler for executing drawing commands
"""
import asyncio
from typing import Optional
from command_parser import DrawingCommand
from canvas import DrawingCanvas


class CommandHandler:
    """Handles execution of drawing commands"""
    
    def __init__(self, canvas: DrawingCanvas):
        self.canvas = canvas
        self.command_queue = asyncio.Queue()
        self.running = False
    
    async def start(self):
        """Start the command handler"""
        self.running = True
        asyncio.create_task(self._process_queue())
    
    async def stop(self):
        """Stop the command handler"""
        self.running = False
    
    async def execute_command(self, command: DrawingCommand, username: str) -> bool:
        """
        Queue a command for execution
        Returns True if queued successfully
        """
        try:
            await self.command_queue.put((command, username))
            return True
        except Exception as e:
            print(f"Error queueing command: {e}")
            return False
    
    async def _process_queue(self):
        """Process commands from the queue"""
        while self.running:
            try:
                # Get command with timeout
                command, username = await asyncio.wait_for(
                    self.command_queue.get(),
                    timeout=0.1
                )
                
                # Execute on main thread (tkinter requires main thread)
                self.canvas.root.after(0, lambda: self.canvas.execute_command(command))
                
                # Small delay to prevent overwhelming the GUI
                await asyncio.sleep(0.01)
                
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                print(f"Error processing command: {e}")

