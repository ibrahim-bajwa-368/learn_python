#!/usr/bin/env python3
"""🕵️ OPERATION CODEBREAKER — a secret-agent password cracking game.

Pure make-believe: the "password" is just a random number the game picks.
Nothing here touches real systems, files or networks.
"""

import os
import random

# Makes ANSI colours work on Windows terminals too (harmless elsewhere)
os.system("")

# ---------- ANSI colour helpers ----------
RESET = "\033[0m"
BOLD = "\033[1m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
MAGENTA = "\033[95m"
GREY = "\033[90m"

LEVELS = {
    "1": {"name": "ROOKIE AGENT", "label": "Easy", "digits": 3, "attempts": 8,
          "multiplier": 1, "target": "Local Police Database", "colour": GREEN},
    "2": {"name": "FIELD AGENT", "label": "Medium", "digits": 4, "attempts": 10,
          "multiplier": 2, "target": "Corporate Mainframe", "colour": YELLOW},
    "3": {"name": "ELITE AGENT", "label": "Hard", "digits": 5, "attempts": 12,
          "multiplier": 4, "target": "Fortress Vault Network", "colour": RED},
}


def banner():
    print(GREEN + BOLD)
    print("╔════════════════════════════════════════════════╗")
    print("║   🕵️   OPERATION CODEBREAKER  —  TOP SECRET   ║")
    print("╚════════════════════════════════════════════════╝" + RESET)


def briefing():
    print(f"\n{GREY}[ INCOMING TRANSMISSION ]{RESET}")
    print(f"{GREEN}Agent, enemy intel is locked behind a numeric passcode.")
    print("Crack it before the system locks you out.")
    print(f"{GREY}(All digits in the passcode are different.){RESET}")


def choose_level():
    print(f"\n{BOLD}SELECT CLEARANCE LEVEL:{RESET}")
    for key, lv in LEVELS.items():
        print(f"  {lv['colour']}{key}. {lv['name']:<13}{RESET}"
              f"{GREY} {lv['digits']}-digit code, {lv['attempts']} attempts, "
              f"score x{lv['multiplier']}{RESET}")
    while True:
        choice = input(f"\n{BOLD}Choose level (1/2/3): {RESET}").strip()
        if choice in LEVELS:
            return LEVELS[choice]
        print(f"{RED}ACCESS DENIED: choose 1, 2 or 3.{RESET}")


def make_password(length):
    """Random numeric password with no repeated digits."""
    digits = random.sample("0123456789", length)
    return "".join(digits)


def get_guess(length):
    while True:
        guess = input(f"{GREEN}{BOLD}root@mainframe:~$ {RESET}").strip()
        if not guess.isdigit():
            print(f"{RED}⚠️  Digits only, agent!{RESET}")
        elif len(guess) != length:
            print(f"{RED}⚠️  Passcode must be exactly {length} digits.{RESET}")
        elif len(set(guess)) != length:
            print(f"{RED}⚠️  No repeated digits allowed.{RESET}")
        else:
            return guess


def check_guess(secret, guess):
    """Return (pattern, correct_place, wrong_place).

    pattern uses G (right digit, right spot), Y (right digit, wrong spot)
    and X (digit not in the password).
    """
    pattern = []
    correct_place = 0
    wrong_place = 0
    for i in range(len(guess)):
        if guess[i] == secret[i]:
            pattern.append("G")
            correct_place += 1
        elif guess[i] in secret:
            pattern.append("Y")
            wrong_place += 1
        else:
            pattern.append("X")
    return pattern, correct_place, wrong_place


def show_clues(guess, pattern, correct_place, wrong_place):
    symbols = {"G": f"{GREEN}🟢{RESET}", "Y": f"{YELLOW}🟡{RESET}", "X": f"{GREY}⚫{RESET}"}
    digits_line = "  ".join(f"{BOLD}{d}{RESET}" for d in guess)
    symbols_line = " ".join(symbols[p] for p in pattern)
    print(f"\n   {digits_line}")
    print(f"   {symbols_line}")

    if correct_place == 0 and wrong_place == 0:
        print(f"{RED}💀 ZERO MATCHES — none of those digits are in the code!{RESET}")
    else:
        print(f"{GREEN}🟢 {correct_place} digit(s) correct and in the right position{RESET}")
        print(f"{YELLOW}🟡 {wrong_place} digit(s) correct but in the wrong position{RESET}")


def progress_bar(left, total):
    filled = "█" * left
    empty = "░" * (total - left)
    colour = GREEN if left > total * 0.5 else YELLOW if left > total * 0.25 else RED
    return f"{colour}{filled}{GREY}{empty}{RESET}"


def calculate_score(attempts_left, level):
    """More attempts left = higher score. Harder level = bigger multiplier."""
    return (attempts_left + 1) * 100 * level["multiplier"]


def play_round():
    level = choose_level()
    length = level["digits"]
    total = level["attempts"]
    secret = make_password(length)

    print(f"\n{level['colour']}{BOLD}>>> MISSION: BREACH THE {level['target'].upper()} <<<{RESET}")
    print(f"{GREEN}Target passcode: {BOLD}{'_ ' * length}{RESET}")
    print(f"{GREY}Legend: 🟢 right digit, right place | 🟡 right digit, wrong place | "
          f"⚫ not in code{RESET}\n")

    history = []

    for attempt in range(1, total + 1):
        left = total - attempt + 1
        print(f"{MAGENTA}{BOLD}[ ATTEMPT {attempt}/{total} ]{RESET} "
              f"Attempts left: {BOLD}{left}{RESET} {progress_bar(left, total)}")
        guess = get_guess(length)

        if guess == secret:
            attempts_left = total - attempt
            score = calculate_score(attempts_left, level)
            print(f"\n{GREEN}{BOLD}✅ ACCESS GRANTED ✅{RESET}")
            print(f"{GREEN}{BOLD}🎉 CONGRATULATIONS, AGENT! You cracked the code: {secret} 🎉{RESET}")
            print(f"{CYAN}The {level['target']} is yours. The agency is proud of you!{RESET}")
            print(f"{CYAN}Attempts used: {BOLD}{attempt}/{total}{RESET}")
            print(f"{YELLOW}{BOLD}⭐ MISSION SCORE: {score} points ⭐{RESET}")
            return score

        pattern, correct_place, wrong_place = check_guess(secret, guess)
        history.append((guess, pattern))
        show_clues(guess, pattern, correct_place, wrong_place)

        # Show previous attempts as a "log" so the player can think
        if len(history) > 1:
            print(f"{GREY}--- intercepted log ---{RESET}")
            for g, p in history:
                row = "".join({"G": "🟢", "Y": "🟡", "X": "⚫"}[c] for c in p)
                print(f"{GREY}   {g}  {row}{RESET}")
        print()

    print(f"{RED}{BOLD}🚨 ACCESS DENIED — SYSTEM LOCKED OUT 🚨{RESET}")
    print(f"{RED}Security has traced your connection. Mission failed!{RESET}")
    print(f"{YELLOW}The secret passcode was: {BOLD}{secret}{RESET}")
    print(f"{GREY}Mission score: 0 points.{RESET}")
    return 0


def ask_replay():
    while True:
        answer = input(f"\n{BOLD}Accept another mission? (y/n): {RESET}").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print(f"{RED}Type y or n, agent.{RESET}")


def main():
    banner()
    briefing()

    total_score = 0
    missions = 0
    wins = 0

    while True:
        score = play_round()
        missions += 1
        total_score += score
        if score > 0:
            wins += 1

        print(f"\n{CYAN}📁 AGENT FILE: missions {missions} | successes {wins} | "
              f"total score {total_score}{RESET}")

        if not ask_replay():
            break
        print("\n" + "═" * 50)

    print(f"\n{GREEN}{BOLD}Mission log closed. Final score: {total_score} 🏁{RESET}")
    print(f"{GREY}This message will self-destruct in 5... 4... 3... 💥{RESET}\n")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print(f"\n\n{YELLOW}Connection terminated. Stay safe out there, agent. 👋{RESET}\n")

