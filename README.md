# Study Companion App

A friendly, offline-first productivity app built with Python, Kivy, and KivyMD.

## Features
- **Dashboard**: Overview of tasks, habits, and goals.
- **Tasks**: Check off daily to-dos.
- **Habits**: Track streaks daily/weekly.
- **Goals**: Progress bars for your big objectives.
- **Notes**: Simple note-taking.
- **Pomodoro**: Focus timer.
- **Themes**: Switch between light/dark and color palettes.

## Running Locally

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *Note: Ensure you have `kivy` installed properly for your OS (may require extra system dependencies).*

2. Run the app:
   ```bash
   python main.py
   ```

## Building for Android (APK)

This project uses [Buildozer](https://github.com/kivy/buildozer) to package the application.
**Note:** Buildozer runs best on Linux (or WSL on Windows).

1. **Install Buildozer:**
   ```bash
   pip install buildozer
   ```

2. **Initialize Buildozer:**
   (Already configured, but if you need to regenerate)
   ```bash
   buildozer init
   ```
   *Modify `buildozer.spec` to add `kivymd`, `sqlite3`, `plyer` to `requirements`.*

3. **Build the APK:**
   Connect your Android device (optional, for deploy) or just build:
   ```bash
   buildozer android debug
   ```
   
   This will create a `bin/` directory with your `.apk` file.

### Critical Buildozer Spec Changes
Ensure your `buildozer.spec` has these lines:
```ini
requirements = python3,kivy==2.3.0,kivymd==1.2.0,sqlite3,plyer,pillow
permissions = INTERNET,WRITE_EXTERNAL_STORAGE
orientation = portrait
```

## Credits
Made for you, with love.
