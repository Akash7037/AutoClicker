import random
import threading
import time

AFK_ACTIONS = ("wasd", "click", "wiggle")
_WASD_KEYS = ("w", "a", "s", "d")


def xp_delay(rng=random.random):
    """Return a random XP-farm delay in seconds (1.0-1.5)."""
    return 1.0 + rng() * 0.5


def afk_delay_seconds(rng=random.random):
    """Return a random AFK interval in seconds (300-360)."""
    return 300.0 + rng() * 60.0


def mob_burst_count(rng=random):
    """Return a random mob-farm burst size (4-6)."""
    return rng.randint(4, 6)


def choose_afk_action(rng=random):
    """Pick a random AFK action name."""
    return rng.choice(AFK_ACTIONS)


def _wait_while_clicking(clicking, shutdown, seconds):
    """Sleep up to `seconds`, returning early if shutdown or clicking is cleared."""
    end = time.monotonic() + seconds
    while not shutdown.is_set() and clicking.is_set():
        remaining = end - time.monotonic()
        if remaining <= 0:
            return True
        shutdown.wait(min(0.1, remaining))
    return False


def _do_afk_action(action, mouse_controller, keyboard_controller):
    from pynput import keyboard

    if action == "click":
        mouse_controller.click(_left_button())
        return

    if action == "wasd":
        key = random.choice(_WASD_KEYS)
        keyboard_controller.press(key)
        time.sleep(random.uniform(0.1, 0.3))
        keyboard_controller.release(key)
        return

    if action == "wiggle":
        dx = random.randint(-30, 30) or 10
        dy = random.randint(-30, 30) or -10
        mouse_controller.move(dx, dy)
        time.sleep(0.05)
        mouse_controller.move(-dx, -dy)


def _left_button():
    from pynput.mouse import Button

    return Button.left


def run_xp(clicking, shutdown, mouse_controller, keyboard_controller=None):
    while not shutdown.is_set():
        if not clicking.wait(timeout=0.1):
            continue
        if shutdown.is_set() or not clicking.is_set():
            continue
        mouse_controller.click(_left_button())
        shutdown.wait(xp_delay())


def run_afk(clicking, shutdown, mouse_controller, keyboard_controller):
    while not shutdown.is_set():
        if not clicking.wait(timeout=0.1):
            continue
        if shutdown.is_set() or not clicking.is_set():
            continue
        action = choose_afk_action()
        _do_afk_action(action, mouse_controller, keyboard_controller)
        print(f"AFK action: {action}. Next in ~5-6 min.")
        # Interruptible wait so Esc/toggle stays responsive.
        total = afk_delay_seconds()
        end = time.monotonic() + total
        while not shutdown.is_set() and clicking.is_set():
            remaining = end - time.monotonic()
            if remaining <= 0:
                break
            shutdown.wait(min(0.5, remaining))


def run_mob(clicking, shutdown, mouse_controller, keyboard_controller=None, hits_per_burst=5, cooldown_seconds=30.0):
    while not shutdown.is_set():
        if not clicking.wait(timeout=0.1):
            continue
        if shutdown.is_set() or not clicking.is_set():
            continue
        hits = max(1, int(hits_per_burst))
        cooldown = max(0.0, float(cooldown_seconds))
        print(f"Mob farm: {hits} hits, then {cooldown:g}s cooldown.")
        for i in range(hits):
            if shutdown.is_set() or not clicking.is_set():
                break
            mouse_controller.click(_left_button())
            if i < hits - 1:
                # 1 second between hits, interruptible.
                if shutdown.wait(1.0):
                    break
                if not clicking.is_set():
                    break
        if shutdown.is_set() or not clicking.is_set():
            continue
        # Cooldown after burst, interruptible.
        end = time.monotonic() + cooldown
        while not shutdown.is_set() and clicking.is_set():
            remaining = end - time.monotonic()
            if remaining <= 0:
                break
            shutdown.wait(min(0.5, remaining))


def _mode_runner(mode):
    runners = {
        "1": run_xp,
        "2": run_afk,
        "3": run_mob,
    }
    return runners[mode]


def _mode_name(mode):
    names = {
        "1": "XP farm",
        "2": "AFK",
        "3": "Mob farm",
    }
    return names[mode]


def main():
    try:
        from pynput import keyboard, mouse
    except ImportError:
        print("Missing dependency: pynput")
        print("Install it with: pip install pynput")
        return

    print("Select mode:")
    print("  1) XP farm (attack every 1-1.5s)")
    print("  2) AFK (random action every 5-6 min)")
    print("  3) Mob farm (custom hits, 1s apart, custom cooldown)")
    mode = input("Enter 1/2/3: ").strip()
    if mode not in {"1", "2", "3"}:
        print("Invalid mode. Please enter 1, 2, or 3.")
        return

    mob_hits = 5
    mob_cooldown = 30.0
    if mode == "3":
        try:
            mob_hits = int(input("How many hits per burst? ").strip())
            mob_cooldown = float(input("Cooldown seconds after a burst? ").strip())
        except ValueError:
            print("Please enter valid numbers.")
            return
        if mob_hits < 1 or mob_cooldown < 0:
            print("Hits must be >= 1 and cooldown must be >= 0.")
            return

    clicking = threading.Event()
    shutdown = threading.Event()
    mouse_controller = mouse.Controller()
    keyboard_controller = keyboard.Controller()
    held_keys = set()
    shortcut_latched = False

    runner = _mode_runner(mode)

    def click_worker():
        try:
            if mode == "3":
                runner(clicking, shutdown, mouse_controller, keyboard_controller, mob_hits, mob_cooldown)
            else:
                runner(clicking, shutdown, mouse_controller, keyboard_controller)
        except Exception as exc:
            print(f"Worker error: {exc}")
            shutdown.set()

    def on_press(key):
        nonlocal shortcut_latched
        held_keys.add(key)
        ctrl = keyboard.Key.ctrl_l in held_keys or keyboard.Key.ctrl_r in held_keys
        shift = keyboard.Key.shift_l in held_keys or keyboard.Key.shift_r in held_keys
        one = isinstance(key, keyboard.KeyCode) and (
            key.char in ("1", "!") or key.vk == 49
        )
        if ctrl and shift and one and not shortcut_latched:
            shortcut_latched = True
            if clicking.is_set():
                clicking.clear()
                print("Auto-clicking stopped.")
            else:
                clicking.set()
                print(f"Auto-clicking started ({_mode_name(mode)} mode).")

    def on_release(key):
        nonlocal shortcut_latched
        held_keys.discard(key)
        if key == keyboard.Key.esc:
            clicking.clear()
            shutdown.set()
            print("Exiting.")
            return False
        ctrl = keyboard.Key.ctrl_l in held_keys or keyboard.Key.ctrl_r in held_keys
        shift = keyboard.Key.shift_l in held_keys or keyboard.Key.shift_r in held_keys
        if not (ctrl and shift):
            shortcut_latched = False

    threading.Thread(target=click_worker, daemon=True).start()
    print(f"Mode: {_mode_name(mode)}")
    print("Press Ctrl+Shift+1 to toggle clicking; press Esc to quit.")
    try:
        with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
            listener.join()
    except KeyboardInterrupt:
        clicking.clear()
        shutdown.set()
        print("Exiting.")


if __name__ == "__main__":
    main()
