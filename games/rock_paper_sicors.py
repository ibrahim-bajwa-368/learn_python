#!/usr/bin/env python3
"""✊✋✌️ ROCK PAPER SCISSORS — ARENA EDITION (terminal game)."""

import os
import random
import time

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

CHOICES = {
    "rock": "🪨",
    "paper": "📄",
    "scissors": "✂️ ",
}

# What each move beats
BEATS = {
    "rock": "scissors",
    "paper": "rock",
    "scissors": "paper",
}

# Accepted inputs -> move name
ALIASES = {
    "1": "rock", "r": "rock", "rock": "rock",
    "2": "paper", "p": "paper", "paper": "paper",
    "3": "scissors", "s": "scissors", "scissors": "scissors",
}

# Session statistics (round-level and match-level)
stats = {
    "rounds_won": 0,
    "rounds_lost": 0,
    "rounds_drawn": 0,
    "matches_won": 0,
    "matches_lost": 0,
    "rock": 0,
    "paper": 0,
    "scissors": 0,
}


def welcome_screen():
    print(CYAN + BOLD)
    print("╔══════════════════════════════════════════════╗")
    print("║                                              ║")
    print("║   🪨  📄  ✂️    ROCK PAPER SCISSORS    🪨  📄  ✂️   ║")
    print("║              ★  ARENA EDITION  ★             ║")
    print("║                                              ║")
    print("╚══════════════════════════════════════════════╝" + RESET)
    print(f"\n{BOLD}How to play:{RESET}")
    print(f"  {YELLOW}🪨 Rock{RESET} crushes {YELLOW}✂️  Scissors{RESET}")
    print(f"  {YELLOW}✂️  Scissors{RESET} cut {YELLOW}📄 Paper{RESET}")
    print(f"  {YELLOW}📄 Paper{RESET} covers {YELLOW}🪨 Rock{RESET}")
    print(f"{GREY}Type rock/paper/scissors, or just r / p / s (or 1 / 2 / 3).{RESET}")


def show_menu():
    print(f"\n{MAGENTA}{BOLD}━━━━━━━━━━━━  MAIN MENU  ━━━━━━━━━━━━{RESET}")
    print(f"  {GREEN}1.{RESET} 🥉 Best of 3   {GREY}(first to win 2 rounds){RESET}")
    print(f"  {GREEN}2.{RESET} 🏆 First to 5  {GREY}(first to win 5 rounds){RESET}")
    print(f"  {GREEN}3.{RESET} 📊 Statistics")
    print(f"  {GREEN}4.{RESET} 🚪 Quit")


def get_menu_choice():
    while True:
        choice = input(f"\n{BOLD}Choose an option (1-4): {RESET}").strip()
        if choice in ("1", "2", "3", "4"):
            return choice
        print(f"{RED}❌ Invalid choice. Please enter 1, 2, 3 or 4.{RESET}")


def get_player_move():
    while True:
        raw = input(f"{BOLD}Your move (1. rock / 2. paper / 3. scissors): {RESET}").strip().lower()
        if raw in ALIASES:
            return ALIASES[raw]
        print(f"{RED}❌ '{raw}' isn't a valid move. Try rock, paper or scissors "
              f"(or r / p / s).{RESET}")


def countdown():
    for word, colour in (("ROCK...", RED), ("PAPER...", YELLOW),
                         ("SCISSORS...", BLUE), ("SHOOT!", GREEN)):
        print(f"   {colour}{BOLD}{word}{RESET}")
        time.sleep(0.6)


def decide_winner(player, computer):
    """Return 'player', 'computer' or 'tie'."""
    if player == computer:
        return "tie"
    if BEATS[player] == computer:
        return "player"
    return "computer"


def show_scoreboard(player_score, computer_score, ties):
    print(f"{CYAN}┌──────────────── SCOREBOARD ────────────────┐{RESET}")
    print(f"{CYAN}│{RESET} 🧑 You: {GREEN}{BOLD}{player_score}{RESET}    "
          f"🤖 Computer: {RED}{BOLD}{computer_score}{RESET}    "
          f"🤝 Ties: {YELLOW}{BOLD}{ties}{RESET}")
    print(f"{CYAN}└─────────────────────────────────────────────┘{RESET}")


def play_match(title, wins_needed):
    print(f"\n{BOLD}{MAGENTA}=== {title} ==={RESET}")
    print(f"{GREY}First to {wins_needed} round wins takes the match. "
          f"Ties don't count and are replayed.{RESET}")

    player_score = 0
    computer_score = 0
    ties = 0
    round_number = 0

    while player_score < wins_needed and computer_score < wins_needed:
        round_number += 1
        print(f"\n{YELLOW}{BOLD}━━━━━ ROUND {round_number} ━━━━━{RESET}")
        player = get_player_move()
        computer = random.choice(list(CHOICES))

        countdown()

        print(f"\n   🧑 You chose:      {BOLD}{CHOICES[player]} {player.upper()}{RESET}")
        print(f"   🤖 Computer chose: {BOLD}{CHOICES[computer]} {computer.upper()}{RESET}\n")

        stats[player] += 1
        result = decide_winner(player, computer)

        if result == "tie":
            ties += 1
            stats["rounds_drawn"] += 1
            print(f"   {YELLOW}{BOLD}🤝 It's a tie! Go again.{RESET}")
            round_number -= 1          # ties don't count as a round
        elif result == "player":
            player_score += 1
            stats["rounds_won"] += 1
            print(f"   {GREEN}{BOLD}🎉 You win this round! "
                  f"{player.capitalize()} beats {computer}!{RESET}")
        else:
            computer_score += 1
            stats["rounds_lost"] += 1
            print(f"   {RED}{BOLD}💥 Computer wins this round! "
                  f"{computer.capitalize()} beats {player}!{RESET}")

        print()
        show_scoreboard(player_score, computer_score, ties)

    # Match finished
    print()
    if player_score > computer_score:
        stats["matches_won"] += 1
        print(f"{GREEN}{BOLD}🏆🏆 YOU WON THE MATCH {player_score}-{computer_score}! "
              f"CHAMPION! 🏆🏆{RESET}")
    else:
        stats["matches_lost"] += 1
        print(f"{RED}{BOLD}💀 The computer won the match {computer_score}-{player_score}. "
              f"Revenge time!{RESET}")


def percent(part, whole):
    if whole == 0:
        return "0%"
    return f"{round(part / whole * 100)}%"


def show_statistics():
    total_rounds = stats["rounds_won"] + stats["rounds_lost"] + stats["rounds_drawn"]
    total_matches = stats["matches_won"] + stats["matches_lost"]

    print(f"\n{CYAN}{BOLD}╔═══════════════ 📊 STATISTICS 📊 ═══════════════╗{RESET}")
    if total_rounds == 0:
        print(f"{YELLOW}  No rounds played yet. Go play a match first!{RESET}")
    else:
        print(f"  {BOLD}Rounds played:{RESET} {total_rounds}")
        print(f"  {GREEN}✅ Wins:   {stats['rounds_won']:<4}{RESET}"
              f"{GREY}({percent(stats['rounds_won'], total_rounds)}){RESET}")
        print(f"  {RED}❌ Losses: {stats['rounds_lost']:<4}{RESET}"
              f"{GREY}({percent(stats['rounds_lost'], total_rounds)}){RESET}")
        print(f"  {YELLOW}🤝 Draws:  {stats['rounds_drawn']:<4}{RESET}"
              f"{GREY}({percent(stats['rounds_drawn'], total_rounds)}){RESET}")
        print(f"\n  {BOLD}Matches:{RESET} {stats['matches_won']} won, "
              f"{stats['matches_lost']} lost "
              f"{GREY}(of {total_matches}){RESET}")
        print(f"\n  {BOLD}Your move history:{RESET}")
        print(f"    🪨 Rock: {stats['rock']}   📄 Paper: {stats['paper']}   "
              f"✂️  Scissors: {stats['scissors']}")
        favourite = max(("rock", "paper", "scissors"), key=lambda m: stats[m])
        print(f"    {GREY}Favourite move: {favourite.capitalize()}{RESET}")
    print(f"{CYAN}{BOLD}╚════════════════════════════════════════════════╝{RESET}")


def ask_replay():
    while True:
        answer = input(f"\n{BOLD}Play again? (y/n): {RESET}").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print(f"{RED}❌ Please type y or n.{RESET}")


def main():
    welcome_screen()

    while True:
        show_menu()
        choice = get_menu_choice()

        if choice == "1":
            play_match("🥉 BEST OF 3", 2)
        elif choice == "2":
            play_match("🏆 FIRST TO 5", 5)
        elif choice == "3":
            show_statistics()
            continue
        else:
            break

        if not ask_replay():
            break

    show_statistics()
    print(f"\n{GREEN}{BOLD}Thanks for playing! See you in the arena! 👋{RESET}\n")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print(f"\n\n{YELLOW}Game interrupted. Goodbye! 👋{RESET}\n")
