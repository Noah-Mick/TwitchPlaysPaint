# Twitch Plays Paint

A Python application that creates an MS Paint-like interface controlled entirely by Twitch chat.

## Features

- **Drawing Commands**: Pixel painting, flood fill, rectangles, and circles
- **Permission System**: Different rate limits and command access based on user roles (subscriber, moderator, etc.)
- **State Persistence**: Save and replay drawing sessions
- **Offline Debug Mode**: Test without Twitch connection using GUI input
- **Async Architecture**: Built with asyncio and twitchio for scalability

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure Twitch credentials:
   - Set environment variables:
     ```bash
     export TWITCH_TOKEN="your_oauth_token"
     export TWITCH_CHANNEL="your_channel_name"
     ```
   - Or edit `config.py` directly (copy from `config.py.example` first)
   
   To get a Twitch OAuth token:
   - Visit https://twitchtokengenerator.com/
   - Select the scopes: `chat:read`, `chat:edit`
   - Copy the generated token

3. Run the application:
```bash
# Normal mode (with Twitch integration, if credentials are set)
python main.py

# Debug mode (Twitch disabled, but debug GUI still available)
python main.py --debug
```

**Note:** The debug GUI always launches, allowing you to inject commands manually even when Twitch is running.

## Command Format

Chat commands in Twitch chat:

- **Pixel**: `#RRGGBB X Y` (e.g., `#FF0000 100 400` - paints pixel at x:100, y:400 red)
- **Flood Fill**: `fill #RRGGBB X Y` (requires subscriber+)
- **Rectangle**: `rect #RRGGBB X1 Y1 X2 Y2` (requires VIP+)
- **Circle**: `circle #RRGGBB X Y RADIUS` (requires VIP+)

**Coordinate Range:** 
- **Pixel, Fill, Rectangle**: Valid X coordinates: 0 to 958 (for 960px width), Valid Y coordinates: 0 to 538 (for 540px height)
- **Circle**: Allows negative and out-of-bounds coordinates for partial shapes at edges (e.g., `circle #FF0000 -10 50 30` creates a partial circle)
- Coordinates are automatically shifted to avoid border drawing issues (user 0 → canvas 1, user max-1 → canvas max-2)
- Circles can be partially drawn at edges by using negative coordinates or coordinates beyond canvas bounds

## Permission Levels

- **Default**: 30 commands/min, pixel only
- **Subscriber**: 120 commands/min, pixel + fill
- **VIP**: 120 commands/min, all commands
- **Moderator**: 120 commands/min, all commands
- **Broadcaster**: 120 commands/min, all commands

## Debug GUI

The debug GUI is always available, even when Twitch integration is enabled. It allows you to:
- **Inject commands manually** for testing or moderation
- Select user role from dropdown to test different permission levels
- Enter commands in the input field
- View command log and execution status
- Test rate limiting and permissions
- Clear the canvas or command log
- Close the application

**Control Buttons:**
- **Clear Log**: Clears the command log display
- **Clear Canvas**: Resets the canvas to white
- **Close**: Exits the entire application

The `--debug` flag now only controls whether Twitch integration is enabled. The debug GUI always launches.

## State Persistence

- Canvas state is automatically saved every 30 seconds to `state/canvas_state.png`
- All commands are logged to `logs/replay.log` for replay functionality
- State is automatically loaded on startup

## Canvas Resolution

The canvas uses a logical resolution of 960x540 pixels, which is displayed at 1920x1080 (full HD). Each logical pixel that users input becomes a 2x2 block (4 pixels) on the display, providing a pixelated, retro aesthetic while maintaining full-screen display.

- **Logical Canvas**: 960x540 (user input coordinates)
- **Display Resolution**: 1920x1080 (what's shown on screen)
- **Scaling**: 2x (each logical pixel = 2x2 display pixels)

## Project Structure

- `main.py` - Application entry point
- `canvas.py` - Drawing canvas and GUI
- `command_parser.py` - Command parsing logic
- `command_handler.py` - Command execution queue
- `permissions.py` - Permission and rate limiting system
- `twitch_bot.py` - Twitch chat integration
- `state_manager.py` - State persistence and logging
- `debug_mode.py` - Offline debug interface
- `config.py` - Configuration settings

