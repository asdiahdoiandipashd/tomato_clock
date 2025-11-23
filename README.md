# Tomato Clock - Pomodoro Timer

A modern, feature-rich Pomodoro timer application built with Python and CustomTkinter.

## Features

- **Customizable Time Intervals**
  - Work session: 25 minutes (default)
  - Short break: 5 minutes (default)
  - Long break: 30 minutes (default)
  - Adjustable pomodoros before long break (default 4)

- **Timer Controls**
  - Start/Stop button
  - Pause/Resume functionality
  - Reset button
  - Settings dialog for customization

- **Visual Design**
  - Modern dark theme with CustomTkinter
  - Color-coded sessions (red for work, green for short break, blue for long break)
  - Large, readable timer display
  - Progress bar for session progress
  - Visual flash notification when session completes

- **Notifications**
  - Sound alert when timer completes
  - Visual feedback with flashing display
  - Smooth transitions between sessions

- **Statistics & Tracking**
  - Track completed pomodoros in current session
  - Display daily pomodoro count
  - Persistent statistics (saved to JSON file)
  - Total pomodoro counter

- **Technical Features**
  - Threading-based timer (non-blocking UI)
  - Session cycling logic
  - Graceful error handling
  - Clean, modular code structure

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd tomato_clock
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the application:
```bash
python app.py
```

Or use the main module:
```bash
python -m pomodoro_timer
```

## Settings

Click the "Settings" button to customize:
- Work session duration (minutes)
- Short break duration (minutes)
- Long break duration (minutes)
- Number of pomodoros before long break

Settings are applied immediately when saved.

## Session Cycle

The default cycle works as follows:
1. Work session (25 minutes) - Red display
2. Short break (5 minutes) - Green display
3. Work session (25 minutes)
4. Short break (5 minutes)
5. Work session (25 minutes)
6. Short break (5 minutes)
7. Work session (25 minutes)
8. Long break (30 minutes) - Blue display
9. Cycle repeats

After every 4 pomodoros, a long break is triggered instead of a short break.

## File Structure

- `app.py` - Main application GUI
- `timer.py` - Timer logic and session management
- `stats.py` - Statistics and persistence module
- `sound_manager.py` - Sound notification management
- `pomodoro_stats.json` - Persistent statistics (auto-generated)

## Dependencies

- **customtkinter** >= 5.0.0 - Modern GUI framework
- **Pillow** >= 9.0.0 - Image processing
- **playsound** >= 1.2.2 - Sound notification

## Statistics

The application automatically saves statistics to `pomodoro_stats.json`:
- Total pomodoros completed
- Current session progress
- Session history with timestamps

Statistics persist across application restarts.

## Keyboard Shortcuts

While the full keyboard navigation is supported by CustomTkinter, main functions can be accessed via buttons:
- Click "Start" to begin
- Click "Pause" to pause (if running)
- Click "Resume" to resume (if paused)
- Click "Reset" to restart the current session
- Click "Settings" to configure durations

## Tips for Productivity

1. **The Pomodoro Technique**: Work focused for 25 minutes, then take a short break
2. **Use the long break**: After 4 pomodoros, take a longer break to recharge
3. **Track progress**: Monitor your daily pomodoro count to build consistency
4. **Minimize distractions**: During work sessions, close unnecessary applications
5. **Customize timing**: Adjust durations based on your personal productivity patterns

## Troubleshooting

### No sound notification
If sound notifications don't work:
- On Windows: Ensure speakers are enabled
- On macOS: Check system volume and sound settings
- On Linux: Install `pulseaudio` or `alsa`

### UI scaling issues
If the UI appears too small or large:
- CustomTkinter should auto-detect DPI settings
- Restart the application if needed

### Statistics file issues
If `pomodoro_stats.json` gets corrupted:
- The app will recreate it automatically
- Previous statistics may be lost

## Development

To contribute or modify the application:

1. Install development dependencies:
```bash
pip install -r requirements.txt
```

2. Follow PEP 8 style guidelines
3. Keep modules focused and single-purpose
4. Add proper docstrings to functions and classes

## License

This project is provided as-is for personal and educational use.

## Version

Version: 1.0.0
