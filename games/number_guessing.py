#!/usr/bin/env python3
"""🎯 Number Guessing Game — playable entirely in the terminal."""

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
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
GREY = "\033[90m"

MAX_ATTEMPTS = 7

DIFFICULTIES = {
    "1": {"name": "Easy", "low": 1, "high": 50, "multiplier": 1, "colour": GREEN},
    "2": {"name": "Medium", "low": 1, "high": 100, "multiplier": 2, "colour": YELLOW},
    "3": {"name": "Hard", "low": 1, "high": 500, "multiplier": 4, "colour": RED},
}


def banner():
    print(CYAN + BOLD)
    print("╔══════════════════════════════════════════╗")
    print("║        🎯  NUMBER GUESSING GAME  🎯      ║")
    print("╚══════════════════════════════════════════╝" + RESET)


def choose_difficulty():
    print(f"\n{BOLD}Choose your difficulty:{RESET}")
    for key, d in DIFFICULTIES.items():
        print(f"  {d['colour']}{key}. {d['name']:<7}{RESET} "
              f"{GREY}(numbers {d['low']}–{d['high']}, score x{d['multiplier']}){RESET}")
    while True:
        choice = input(f"\n{BOLD}Your choice (1/2/3): {RESET}").strip()
        if choice in DIFFICULTIES:
            return DIFFICULTIES[choice]
        print(f"{RED}Please type 1, 2 or 3.{RESET}")


def get_guess(low, high):
    """Keep asking until the player types a valid whole number in range."""
    while True:
        raw = input(f"{BOLD}Enter your guess ({low}–{high}): {RESET}").strip()
        if not raw.lstrip("-").isdigit():
            print(f"{RED}That's not a number. Try again!{RESET}")
            continue
        guess = int(raw)
        if guess < low or guess > high:
            print(f"{RED}Stay between {low} and {high}, please!{RESET}")
            continue
        return guess


def temperature_hint(diff, span):
    """Hot/cold hint based on how far away the guess is, scaled to the range."""
    ratio = diff / span
    if ratio <= 0.02:
        return f"{RED}{BOLD}🔥 Scorching hot! You're practically touching it!{RESET}"
    if ratio <= 0.05:
        return f"{RED}🔥 Hot! Very close!{RESET}"
    if ratio <= 0.15:
        return f"{YELLOW}🌤️  Warm. Getting closer...{RESET}"
    if ratio <= 0.35:
        return f"{BLUE}❄️  Cold. Not near yet.{RESET}"
    return f"{CYAN}{BOLD}🧊 Freezing! Way off!{RESET}"


def extra_hint(secret, attempt, low, high):
    """A special hint that gets more revealing as attempts run out."""
    if attempt == 2:
        kind = "even" if secret % 2 == 0 else "odd"
        return f"The secret number is {kind}."
    if attempt == 4:
        for n in (3, 5, 7):
            if secret % n == 0:
                return f"The secret number is divisible by {n}."
        return "The secret number is NOT divisible by 3, 5 or 7."
    if attempt == 5:
        return f"The digits of the secret number add up to {sum(map(int, str(secret)))}."
    if attempt == 6:
        return f"Last chances! It has {len(str(secret))} digit(s) and ends in {secret % 10}."
    return None


def calculate_score(attempts_used, level):
    """Faster guess = more points. Harder level = bigger multiplier."""
    attempts_left = MAX_ATTEMPTS - attempts_used
    base = 100 + attempts_left * 100          # 100 to 700 points
    return base * level["multiplier"]


def rating(attempts_used):
    ratings = {
        1: "🤯 PSYCHIC! Were you cheating?!",
        2: "🧙 Wizard-level guessing!",
        3: "🏆 Brilliant!",
        4: "👏 Great job!",
        5: "👍 Nice work!",
        6: "😅 Phew, that was close!",
        7: "😬 Last-second victory!",
    }
    return ratings[attempts_used]


def play_round():
    level = choose_difficulty()
    low, high = level["low"], level["high"]
    span = high - low
    secret = random.randint(low, high)

    print(f"\n{level['colour']}{BOLD}{level['name']} mode!{RESET} "
          f"I'm thinking of a number between {BOLD}{low}{RESET} and {BOLD}{high}{RESET}.")
    print(f"You have {BOLD}{MAX_ATTEMPTS}{RESET} attempts. Good luck! 🍀\n")

    lo_bound, hi_bound = low, high   # narrowing range shown to the player
    guesses = []

    for attempt in range(1, MAX_ATTEMPTS + 1):
        left = MAX_ATTEMPTS - attempt + 1
        print(f"{MAGENTA}{BOLD}── Attempt {attempt}/{MAX_ATTEMPTS} "
              f"({left} left) ──{RESET}")
        guess = get_guess(low, high)

        if guess in guesses:
            print(f"{YELLOW}⚠️  You already guessed {guess}! (that still counts)"
                  f"{RESET}")
        guesses.append(guess)

        if guess == secret:
            score = calculate_score(attempt, level)
            print(f"\n{GREEN}{BOLD}🎉 CORRECT! The number was {secret}! 🎉{RESET}")
            print(f"{rating(attempt)}")
            print(f"{CYAN}Attempts used: {BOLD}{attempt}/{MAX_ATTEMPTS}{RESET}")
            print(f"{YELLOW}{BOLD}⭐ Score: {score} points ⭐{RESET}")
            return score

        # Wrong guess: higher / lower
        if guess < secret:
            print(f"{BLUE}{BOLD}⬆️  HIGHER!{RESET} The secret number is bigger than {guess}.")
            lo_bound = max(lo_bound, guess + 1)
        else:
            print(f"{RED}{BOLD}⬇️  LOWER!{RESET} The secret number is smaller than {guess}.")
            hi_bound = min(hi_bound, guess - 1)

        # Hints
        print(temperature_hint(abs(guess - secret), span))
        special = extra_hint(secret, attempt, low, high)
        if special:
            print(f"{MAGENTA}💡 Hint: {special}{RESET}")
        print(f"{GREY}📏 It's somewhere between {lo_bound} and {hi_bound}."
              f"  |  Attempts used: {attempt}/{MAX_ATTEMPTS}{RESET}\n")

    print(f"{RED}{BOLD}💀 Out of attempts! The number was {secret}.{RESET}")
    print(f"{CYAN}Attempts used: {BOLD}{MAX_ATTEMPTS}/{MAX_ATTEMPTS}{RESET}")
    print(f"{YELLOW}Score this round: 0 points. Better luck next time!{RESET}")
    return 0


def ask_play_again():
    while True:
        answer = input(f"\n{BOLD}Play again? (y/n): {RESET}").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print(f"{RED}Please type y or n.{RESET}")


def main():
    banner()
    print(f"\nWelcome, challenger! Can you read my mind in {MAX_ATTEMPTS} tries? 🧠")

    total_score = 0
    rounds = 0
    best = 0

    while True:
        score = play_round()
        rounds += 1
        total_score += score
        best = max(best, score)

        print(f"\n{CYAN}📊 Rounds played: {rounds}  |  "
              f"Total score: {total_score}  |  Best round: {best}{RESET}")

        if not ask_play_again():
            break
        print("\n" + "─" * 46)

    print(f"\n{GREEN}{BOLD}Thanks for playing! Final score: {total_score} 🏁{RESET}")
    print(f"{GREY}See you next time! 👋{RESET}\n")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print(f"\n\n{YELLOW}Game interrupted. Goodbye! 👋{RESET}\n")
