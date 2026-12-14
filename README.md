# Minecraft Clicker

A small cross-platform (Windows + Linux) command-line auto-clicker for Minecraft, with three modes. It uses `pynput` to simulate mouse/keyboard input.

> Use responsibly and only where automation is allowed.

## Modes

1. **XP farm** – left-clicks (attack) every **1.0–1.5 seconds** (randomized) to match sword-sweep cooldown pacing.
2. **AFK** – every **5–6 minutes** (randomized) performs one random action: a short **WASD** key tap, a **left click**, or a small **mouse wiggle**.
3. **Mob farm** – asks how many hits per burst and how many seconds to cool down after each burst, then repeats (hits are **1 second apart**).

## Controls

- **Ctrl + Shift + 1** – toggle clicking on/off
- **Esc** – quit

## Requirements

- Python 3.9+
- `pynput` (installed automatically via `pip install -e .` or from `requirements.txt`)

## Install (recommended, gives the `clicker` command)

### Windows (PowerShell)

```powershell
cd clicker
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
clicker
```

### Linux (bash)

```bash
cd clicker
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
clicker
```

After installation, the `clicker` command is available in the activated virtual environment (on both Windows and Linux).

## Run without installing

```bash
pip install pynput
python -m clicker
```

Run the command from inside the `clicker/` project folder (the one containing the `clicker` package).

## Linux notes

- `pynput` works best on **X11**. On Wayland, global input hooks/simulation may be limited depending on your desktop environment.
- You may need the X11 Python bindings/packages (e.g. `python3-xlib`) and appropriate input permissions.
- If hotkeys don’t work, try running in an X11 session or check your desktop’s accessibility/input permissions.

## Development / smoke check

```bash
python -m unittest discover -s tests -v
```
"# AutoClicker" 
