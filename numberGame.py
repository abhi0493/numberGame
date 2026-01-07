import json
import os
import random
import sys

#!/usr/bin/env python3
"""
numberGame.py - Simple CLI Number Guessing Game with difficulty modes,
scoring, and customizable settings.

Usage: python numberGame.py
"""


CONFIG_PATH = "ng_settings.json"
HIGHSCORE_PATH = "ng_highscore.json"


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def prompt_int(prompt, minv=None, maxv=None, default=None):
    while True:
        try:
            s = input(f"{prompt}{' ['+str(default)+']' if default is not None else ''}: ").strip()
            if s == "" and default is not None:
                return default
            val = int(s)
            if (minv is not None and val < minv) or (maxv is not None and val > maxv):
                print(f"Enter a number between {minv} and {maxv}.")
                continue
            return val
        except ValueError:
            print("Please enter an integer.")


def yesno(prompt, default=True):
    d = "Y/n" if default else "y/N"
    while True:
        s = input(f"{prompt} ({d}): ").strip().lower()
        if not s:
            return default
        if s in ("y", "yes"):
            return True
        if s in ("n", "no"):
            return False
        print("Enter y or n.")


def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception:
        pass


def default_settings():
    return {
        "easy": {"min": 1, "max": 20, "attempts": 10, "hints": True, "mult": 0.6},
        "medium": {"min": 1, "max": 50, "attempts": 7, "hints": True, "mult": 1.0},
        "hard": {"min": 1, "max": 100, "attempts": 5, "hints": False, "mult": 1.5},
        "custom": {"min": 1, "max": 30, "attempts": 8, "hints": True, "mult": 1.0},
    }


def calc_score(range_size, attempts_allowed, attempts_used, mult):
    base = 1000
    ratio = max(0.0, 1.0 - (attempts_used - 1) / attempts_allowed)
    score = int(base * mult * ratio)
    return score


def play_round(settings):
    minv = settings["min"]
    maxv = settings["max"]
    attempts_allowed = settings["attempts"]
    hints = settings.get("hints", True)
    mult = settings.get("mult", 1.0)

    secret = random.randint(minv, maxv)
    attempts = 0

    print(f"Guess the number between {minv} and {maxv}. You have {attempts_allowed} attempts.")
    while attempts < attempts_allowed:
        attempts += 1
        guess = prompt_int(f"Attempt {attempts}/{attempts_allowed} - Your guess", minv, maxv)
        if guess == secret:
            score = calc_score(maxv - minv + 1, attempts_allowed, attempts, mult)
            print(f"Correct! The number was {secret}. Attempts: {attempts}. Score: {score}")
            return True, score
        else:
            if hints:
                print("Too low." if guess < secret else "Too high.")
            else:
                print("Incorrect.")
    print(f"Out of attempts. The number was {secret}.")
    return False, 0


def choose_difficulty(cfg):
    while True:
        print("Choose difficulty:")
        print("  1) Easy")
        print("  2) Medium")
        print("  3) Hard")
        print("  4) Custom")
        print("  5) Back")
        c = input("Select (1-5): ").strip()
        if c == "1":
            return cfg["easy"]
        if c == "2":
            return cfg["medium"]
        if c == "3":
            return cfg["hard"]
        if c == "4":
            return configure_custom(cfg["custom"])
        if c == "5":
            return None
        print("Invalid choice.")


def configure_custom(custom):
    print("Configure custom mode (leave blank to keep current):")
    minv = prompt_int("Minimum value", default=custom.get("min", 1))
    maxv = prompt_int("Maximum value", minv + 1, default=custom.get("max", minv + 29))
    attempts = prompt_int("Max attempts", 1, None, default=custom.get("attempts", 8))
    hints = yesno("Enable hints?", default=custom.get("hints", True))
    mult = float(input(f"Score multiplier [{custom.get('mult',1.0)}]: ").strip() or custom.get("mult", 1.0))
    new = {"min": minv, "max": maxv, "attempts": attempts, "hints": hints, "mult": mult}
    print("Custom mode updated.")
    return new


def show_settings(cfg):
    print("Current settings:")
    for k, v in cfg.items():
        print(f"  {k}: min={v['min']} max={v['max']} attempts={v['attempts']} hints={v.get('hints', True)} mult={v.get('mult',1.0)}")


def main():
    cfg = load_json(CONFIG_PATH, default_settings())
    hs = load_json(HIGHSCORE_PATH, {"name": None, "score": 0})

    try:
        while True:
            print("=== Number Guessing Game ===")
            print("1) Play")
            print("2) Settings")
            print("3) High Score")
            print("4) Quit")
            choice = input("Select (1-4): ").strip()
            clear()
            if choice == "1":
                mode = choose_difficulty(cfg)
                if mode is None:
                    clear()
                    continue
                # if custom returned from configuration, save it back
                if mode is not cfg.get("custom") and isinstance(mode, dict):
                    cfg["custom"] = mode
                    save_json(CONFIG_PATH, cfg)
                won, score = play_round(mode)
                if won and score > hs.get("score", 0):
                    name = input("New high score! Enter your name: ").strip() or "Player"
                    hs = {"name": name, "score": score}
                    save_json(HIGHSCORE_PATH, hs)
                input("Press Enter to continue...")
                clear()
            elif choice == "2":
                print("Settings menu:")
                print("1) View settings")
                print("2) Edit custom mode")
                print("3) Reset to defaults")
                print("4) Back")
                s = input("Select (1-4): ").strip()
                clear()
                if s == "1":
                    show_settings(cfg)
                    input("Enter to continue...")
                    clear()
                elif s == "2":
                    cfg["custom"] = configure_custom(cfg.get("custom", default_settings()["custom"]))
                    save_json(CONFIG_PATH, cfg)
                    input("Saved. Enter to continue...")
                    clear()
                elif s == "3":
                    if yesno("Reset all settings to defaults?", default=False):
                        cfg = default_settings()
                        save_json(CONFIG_PATH, cfg)
                        print("Settings reset.")
                        input("Enter to continue...")
                        clear()
                else:
                    clear()
            elif choice == "3":
                print("High Score:")
                if hs.get("name"):
                    print(f"  {hs['name']} - {hs['score']}")
                else:
                    print("  No high score yet.")
                input("Enter to continue...")
                clear()
            elif choice == "4":
                print("Goodbye.")
                break
            else:
                print("Invalid option.")
                clear()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting.")
        sys.exit(0)


if __name__ == "__main__":
    main()