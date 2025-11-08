"""
Twitch bot integration using twitchio
"""
import asyncio
from typing import Optional
from twitchio.ext import commands
from config import TWITCH_TOKEN, TWITCH_CHANNEL
from permissions import RateLimiter, UserPermission
from command_parser import CommandParser, DrawingCommand
from state_manager import StateManager


class TwitchPlaysPaintBot(commands.Bot):
    """Twitch bot for handling chat commands"""
    
    def __init__(self, command_handler):
        super().__init__(
            token=TWITCH_TOKEN,
            prefix='!',
            initial_channels=[TWITCH_CHANNEL]
        )
        self.command_handler = command_handler
        self.rate_limiter = RateLimiter()
        self.parser = CommandParser()
        self.state_manager = StateManager()
    
    async def event_ready(self):
        """Called when bot is ready"""
        print(f'Logged in as | {self.nick}')
        print(f'User id is | {self.user_id}')
    
    async def event_message(self, message):
        """Handle incoming messages"""
        # Ignore messages from the bot itself
        if message.echo:
            return
        
        # Process message
        await self.handle_chat_message(message)
        await self.handle_commands(message)
    
    async def handle_chat_message(self, message):
        """Process chat messages for drawing commands"""
        # Parse command
        command = self.parser.parse(message.content)
        if not command:
            return
        
        # Get user permission
        username = message.author.name
        permission = self._get_user_permission(message)
        self.rate_limiter.set_user_permission(username, permission)
        
        # Determine command type string for rate limiting
        command_type = command.command_type.value
        
        # Check rate limit and permissions
        can_execute, error = self.rate_limiter.can_execute(username, command_type)
        
        if can_execute:
            # Execute command
            success = await self.command_handler.execute_command(command, username)
            await self.state_manager.log_command(
                username,
                message.content,
                success,
                None if success else "Execution failed"
            )
        else:
            # Log failed attempt
            await self.state_manager.log_command(
                username,
                message.content,
                False,
                error
            )
    
    def _get_user_permission(self, message) -> UserPermission:
        """Extract user permission from message"""
        badges = message.author.badges or {}
        
        return UserPermission(
            level="default",
            is_subscriber=badges.get("subscriber") is not None or badges.get("founder") is not None,
            is_vip=badges.get("vip") is not None,
            is_moderator=message.author.is_mod or badges.get("moderator") is not None,
            is_broadcaster=message.author.is_broadcaster or badges.get("broadcaster") is not None
        )
    
    @commands.command(name='help')
    async def help_command(self, ctx: commands.Context):
        """Help command"""
        help_text = (
            "Commands: "
            "#RRGGBB X Y (pixel), "
            "fill #RRGGBB X Y, "
            "rect #RRGGBB X1 Y1 X2 Y2, "
            "circle #RRGGBB X Y RADIUS"
        )
        await ctx.send(help_text)

