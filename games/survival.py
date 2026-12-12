#!/usr/bin/env python3
"""
🌲  SURVIVAL: THE WILDERNESS  🌲
"One person. One forest. One mission. SURVIVE."

A complete terminal survival adventure. Pure Python, no external libraries.
Run it with:  python survival.py
"""

import json
import os
import random
import time

os.system("")  # makes ANSI colours work on Windows terminals (harmless elsewhere)

# ═══════════════════════════════════════════════════════════════
#  COLOURS, FILES & SMALL HELPERS
# ═══════════════════════════════════════════════════════════════
RESET = "\033[0m"
BOLD = "\033[1m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
GREY = "\033[90m"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_FILE = os.path.join(BASE_DIR, "survival_save.json")
BOARD_FILE = os.path.join(BASE_DIR, "survival_leaderboard.json")


class PlayerDied(Exception):
    """The player has died (see player['cause'])."""


class QuitToTitle(Exception):
    """The player left the current game."""


class Rescued(Exception):
    """The player survived long enough to be rescued."""


def c(text, *styles):
    return "".join(styles) + str(text) + RESET


def line(char="─", col=GREY, width=60):
    print(c(char * width, col))


def title_box(text, col=CYAN):
    line("═", col)
    print(c(text.center(60), col, BOLD))
    line("═", col)


def beat(seconds=0.5):
    time.sleep(seconds)


def pause(message="Press Enter to continue..."):
    input(c(f"\n{message}", GREY))


def ask(prompt, options):
    """Keep asking until the player types one of the valid options."""
    options = [str(o).lower() for o in options]
    while True:
        raw = input(c(prompt, BOLD)).strip().lower()
        if raw in options:
            return raw
        print(c(f"❌ Invalid choice. Please type one of: {', '.join(options)}", RED))


def clamp(value, low, high):
    return max(low, min(high, value))


def bar(current, maximum, width=16):
    maximum = max(1, maximum)
    current = clamp(current, 0, maximum)
    filled = int(round(width * current / maximum))
    ratio = current / maximum
    col = GREEN if ratio > 0.5 else YELLOW if ratio > 0.25 else RED
    return c("█" * filled, col) + c("░" * (width - filled), GREY)


# ═══════════════════════════════════════════════════════════════
#  GAME DATA
# ═══════════════════════════════════════════════════════════════
DIFFS = {
    "1": {"name": "EASY", "decay": 0.75, "damage": 0.6, "resources": 1.3,
          "weather": 0.7, "goal": 15,
          "desc": "Easier resources, weaker animals, slow hunger. Rescue on day 15."},
    "2": {"name": "NORMAL", "decay": 0.9, "damage": 0.8, "resources": 1.1,
          "weather": 0.9, "goal": 25,
          "desc": "A balanced survival experience. Rescue on day 25."},
    "3": {"name": "HARD", "decay": 1.15, "damage": 1.1, "resources": 0.85,
          "weather": 1.3, "goal": 30,
          "desc": "Rare resources, deadly animals, harsh weather. Rescue on day 30."},
    "4": {"name": "ENDLESS", "decay": 0.9, "damage": 0.8, "resources": 1.1,
          "weather": 0.9, "goal": None,
          "desc": "No rescue. Survive as long as you possibly can!"},
}

PERIODS = [("Morning", "🌅"), ("Afternoon", "☀️"), ("Evening", "🌇"), ("Night", "🌙")]

WEATHER = {
    "Sunny": {"emoji": "☀️", "weight": 25,
              "note": "Hot and dry. You get thirsty faster."},
    "Cloudy": {"emoji": "☁️", "weight": 25,
               "note": "Mild weather. Nothing special."},
    "Rainy": {"emoji": "🌧️", "weight": 20,
              "note": "Rain! Water is easy to find and you get thirsty slower."},
    "Stormy": {"emoji": "⛈️", "weight": 10,
               "note": "A violent storm! Weak shelters can be destroyed."},
    "Extremely Cold": {"emoji": "🥶", "weight": 8,
                       "note": "Freezing! Stay warm with a shelter, fire or fur coat."},
    "Foggy": {"emoji": "🌫️", "weight": 12,
              "note": "Thick fog. Exploring and hunting are more dangerous."},
}

BIOMES = {
    "Forest": {"emoji": "🌲", "unlock": 1, "wood": 1.2, "stone": 0.8, "water": 1.0,
               "food": 1.1, "danger": 1.0,
               "animals": ["Rabbit", "Deer", "Fox", "Wild Boar", "Wolf"],
               "desc": "Dense woods full of timber and small game."},
    "Riverlands": {"emoji": "🏞️", "unlock": 3, "wood": 0.9, "stone": 0.9, "water": 1.6,
                   "food": 1.2, "danger": 0.9,
                   "animals": ["Rabbit", "Deer", "Wild Boar", "Fox"],
                   "desc": "Fresh water and plentiful fish."},
    "Mountains": {"emoji": "⛰️", "unlock": 6, "wood": 0.6, "stone": 1.6, "water": 0.7,
                  "food": 0.7, "danger": 1.3,
                  "animals": ["Fox", "Wolf", "Bear", "Deer"],
                  "desc": "Rich in stone and iron, but home to bears."},
    "Frostlands": {"emoji": "❄️", "unlock": 10, "wood": 0.5, "stone": 1.0, "water": 1.0,
                   "food": 0.6, "danger": 1.5,
                   "animals": ["Wolf", "Bear", "Fox"],
                   "desc": "A frozen wasteland. Brutal, but full of rare treasure."},
}

ANIMALS = {
    "Rabbit": {"emoji": "🐇", "hp": 12, "atk": 2, "tier": "EASY", "food": 2, "hide": 0, "xp": 6, "coins": 0},
    "Deer": {"emoji": "🦌", "hp": 30, "atk": 5, "tier": "EASY", "food": 4, "hide": 1, "xp": 12, "coins": 0},
    "Wild Boar": {"emoji": "🐗", "hp": 45, "atk": 9, "tier": "MEDIUM", "food": 5, "hide": 1, "xp": 20, "coins": 5},
    "Fox": {"emoji": "🦊", "hp": 28, "atk": 7, "tier": "MEDIUM", "food": 3, "hide": 1, "xp": 16, "coins": 5},
    "Wolf": {"emoji": "🐺", "hp": 55, "atk": 13, "tier": "DANGEROUS", "food": 4, "hide": 2, "xp": 35, "coins": 15},
    "Bear": {"emoji": "🐻", "hp": 90, "atk": 20, "tier": "DANGEROUS", "food": 8, "hide": 3, "xp": 60, "coins": 30},
}

WEAPON_DAMAGE = {
    "Fists": 4, "Wooden Spear": 10, "Stone Spear": 16, "Hunting Bow": 20,
    "Iron Sword": 28, "Blade of the Ancients": 40,
}

ARMOUR_VALUE = {"Fur Coat": 3, "Iron Armour": 7}

LEGENDARY = ["Blade of the Ancients", "Eternal Flask", "Heart of the Forest"]

# cat: Tool / Weapon / Survival / Armour. kind controls how the item is stored.
RECIPES = {
    "Wooden Axe": {"cat": "Tool", "kind": "tool", "cost": {"wood": 6}, "day": 1,
                   "desc": "Collect 50% more wood."},
    "Stone Axe": {"cat": "Tool", "kind": "tool", "cost": {"wood": 4, "stone": 6}, "day": 2,
                  "desc": "Collect twice as much wood."},
    "Wooden Pickaxe": {"cat": "Tool", "kind": "tool", "cost": {"wood": 8}, "day": 1,
                       "desc": "Collect more stone and find iron."},
    "Wooden Spear": {"cat": "Weapon", "kind": "weapon", "cost": {"wood": 5}, "day": 1,
                     "desc": "Damage 10."},
    "Stone Spear": {"cat": "Weapon", "kind": "weapon", "cost": {"wood": 4, "stone": 6}, "day": 2,
                    "desc": "Damage 16."},
    "Hunting Bow": {"cat": "Weapon", "kind": "weapon", "cost": {"wood": 8, "hide": 2}, "day": 3,
                    "desc": "Damage 20, better critical chance."},
    "Iron Sword": {"cat": "Weapon", "kind": "weapon", "cost": {"wood": 4, "iron": 8}, "day": 6,
                   "desc": "Damage 28."},
    "Campfire": {"cat": "Survival", "kind": "consumable", "cost": {"wood": 5, "stone": 3}, "day": 1,
                 "desc": "Warmth, safer nights, tastier meals (one day)."},
    "Water Filter": {"cat": "Survival", "kind": "tool", "cost": {"wood": 8, "stone": 6}, "day": 3,
                     "desc": "Safe water and bigger water hauls."},
    "Basic Trap": {"cat": "Survival", "kind": "consumable", "cost": {"wood": 6, "stone": 2}, "day": 2,
                   "desc": "Set it today, check it tomorrow for food."},
    "Torch": {"cat": "Survival", "kind": "consumable", "cost": {"wood": 2}, "day": 1,
              "desc": "Light for caves and dangerous nights."},
    "Fur Coat": {"cat": "Armour", "kind": "armour", "cost": {"hide": 4, "wood": 2}, "day": 3,
                 "desc": "Reduces damage by 3 and keeps you warm."},
    "Iron Armour": {"cat": "Armour", "kind": "armour", "cost": {"hide": 4, "iron": 6}, "day": 8,
                    "desc": "Reduces damage by 7 and keeps you warm."},
}

SHELTERS = [
    {"name": "No Shelter", "cost": {}, "day": 1, "energy": 35, "regen": 0, "defence": 0},
    {"name": "Basic Tent", "cost": {"wood": 8, "hide": 1}, "day": 1, "energy": 50, "regen": 3, "defence": 1},
    {"name": "Wooden Shelter", "cost": {"wood": 20, "stone": 6}, "day": 2, "energy": 65, "regen": 6, "defence": 3},
    {"name": "Reinforced Cabin", "cost": {"wood": 35, "stone": 20, "hide": 3}, "day": 5, "energy": 80, "regen": 10, "defence": 5},
    {"name": "Advanced Survival Base", "cost": {"wood": 55, "stone": 40, "iron": 6}, "day": 10, "energy": 100, "regen": 15, "defence": 8},
]

HIDDEN_LOCATIONS = ["Hidden Waterfall", "Ancient Ruins", "Ranger Station", "Crashed Plane"]

ITEM_INFO = {
    "Fists": "Your bare hands. Damage 4.",
    "Eternal Flask": "🌟 LEGENDARY. A magical flask that refills one water bottle every morning.",
    "Heart of the Forest": "🌟 LEGENDARY. A glowing stone that heals you a little every time period.",
    "Blade of the Ancients": "🌟 LEGENDARY weapon. Damage 40.",
    "Treasure Map": "Lead you to guaranteed buried treasure when you explore.",
    "Medicinal Herbs": "Heals 25 health when used.",
    "Wood": "Used for crafting and building.",
    "Stone": "Used for crafting and building.",
    "Iron": "Rare metal for swords, armour and the best shelters.",
    "Hide": "Animal skin for bows, tents, armour and cabins.",
    "Food": "Eat to restore 25 hunger (35 beside a campfire).",
    "Water Bottles": "Drink to restore 30 thirst.",
}

NOTHING_FLAVOUR = [
    "You wander for a while, but find nothing but trees and birdsong.",
    "An empty trail. Only footprints of some animal that passed long ago.",
    "You find a quiet clearing. Nothing here, but the rest feels good.",
    "The wilderness is silent. Nothing happens.",
]

DEATH_TEXT = {
    "starvation": "Your body gave out from hunger. The forest keeps its secrets.",
    "dehydration": "Without water, the wilderness claimed you slowly.",
    "animal attack": "The wild proved stronger. Your story ends in teeth and claws.",
    "extreme weather": "The weather showed no mercy. Nature always wins.",
    "exhaustion": "You pushed yourself too far and collapsed for the last time.",
    "poison": "A fatal mistake: something you ate or drank was poisoned.",
    "a trap": "A hidden trap ended your journey in an instant.",
    "illness": "Sickness took hold and you could not recover.",
}

TITLE_ART = r"""
        /\            /\            /\
       /  \          /  \          /  \
      /    \        /    \        /    \
     /______\      /______\      /______\
        ||            ||            ||
                  (  )  (
                   )  (  )         🔥
"""

ACHIEVEMENTS = [
    ("first_night", "🌙 First Night", "Survive your first night", lambda p: p["nights"] >= 1),
    ("week", "📅 One Week Survivor", "Survive 7 days", lambda p: p["day"] >= 8),
    ("fortnight", "🏅 Two Week Veteran", "Survive 14 days", lambda p: p["day"] >= 15),
    ("hunter", "🏹 Hunter", "Defeat 10 animals", lambda p: p["animals_defeated"] >= 10),
    ("bear", "🐻 Bear Slayer", "Defeat a bear", lambda p: p["bears_defeated"] >= 1),
    ("crafter", "🔨 Master Crafter", "Craft 10 items", lambda p: p["items_crafted"] >= 10),
    ("home", "🏠 Home Sweet Home", "Build a Reinforced Cabin", lambda p: p["shelter"] >= 3),
    ("fortress", "🏰 Fortress", "Build the Advanced Survival Base", lambda p: p["shelter"] >= 4),
    ("explorer", "🗺️ Explorer", "Visit 3 different biomes", lambda p: len(p["visited"]) >= 3),
    ("treasure", "💰 Treasure Hunter", "Find 3 treasures", lambda p: p["treasures"] >= 3),
    ("angler", "🎣 Angler", "Catch 10 fish", lambda p: p["fish_caught"] >= 10),
    ("legend", "🌟 Legendary Find", "Obtain a legendary item", lambda p: has_legendary(p)),
    ("ironwill", "⚔️ Iron Will", "Craft the Iron Sword", lambda p: "Iron Sword" in p["weapons"]),
    ("rich", "🪙 Wealthy", "Hold 200 coins", lambda p: p["coins"] >= 200),
    ("rescued", "🚁 Rescued!", "Survive until rescue", lambda p: p.get("rescued", False)),
]

# ═══════════════════════════════════════════════════════════════
#  PLAYER
# ═══════════════════════════════════════════════════════════════


def new_player(name, mode):
    return {
        "name": name, "mode": mode, "goal": DIFFS[mode]["goal"],
        "day": 1, "period": 0, "weather": "Sunny", "biome": "Forest",
        "health": 100, "max_health": 100, "hunger": 100, "thirst": 100, "energy": 100,
        "wood": 0, "stone": 0, "iron": 0, "hide": 0,
        "food": 5, "water": 5, "coins": 0, "shelter": 0,
        "tools": [], "weapons": ["Fists"], "weapon": "Fists",
        "armours": [], "armour": None,
        "items": {"Campfire": 0, "Torch": 0, "Basic Trap": 0,
                  "Treasure Map": 0, "Medicinal Herbs": 0},
        "specials": [],
        "fire_lit": False, "traps_set": 0, "river_found": False, "herd_bonus": False,
        "xp": 0, "level": 1,
        "animals_defeated": 0, "bears_defeated": 0, "items_crafted": 0,
        "res_collected": 0, "fish_caught": 0, "treasures": 0, "nights": 0,
        "visited": ["Forest"], "hidden": [], "achievements": [],
        "cause": "", "rescued": False, "need_start": True,
    }


def diff(p):
    return DIFFS[p["mode"]]


def has_legendary(p):
    return any(n in p["weapons"] or n in p["specials"] for n in LEGENDARY)


def weapon_damage(p):
    return WEAPON_DAMAGE[p["weapon"]] + (p["level"] - 1)


def armour_value(p):
    return ARMOUR_VALUE.get(p["armour"], 0) if p["armour"] else 0


def xp_needed(p):
    return 50 * p["level"]


def add_res(p, kind, amount):
    amount = max(0, int(amount))
    p[kind] += amount
    p["res_collected"] += amount
    return amount


def add_item(p, name, amount=1):
    p["items"][name] += amount
    p["res_collected"] += amount


def add_coins(p, amount):
    amount = max(0, int(amount))
    p["coins"] += amount
    return amount


def hurt(p, amount, cause):
    """Damage the player. Health never drops below zero."""
    amount = max(0, int(amount))
    p["health"] = max(0, p["health"] - amount)
    if amount > 0:
        p["cause"] = cause
    if p["health"] <= 0:
        raise PlayerDied()
    return amount


def heal(p, amount):
    before = p["health"]
    p["health"] = min(p["max_health"], p["health"] + int(amount))
    return p["health"] - before


def gain_xp(p, amount):
    p["xp"] += amount
    print(c(f"   ✨ +{amount} XP", YELLOW))
    while p["xp"] >= xp_needed(p):
        p["xp"] -= xp_needed(p)
        p["level"] += 1
        p["max_health"] += 5
        heal(p, 15)
        print(c(f"\n🎊 SURVIVOR LEVEL UP! You are now level {p['level']}! "
                f"(+5 max health, +1 damage, +15 health)", YELLOW, BOLD))


def show_status(p):
    d = diff(p)
    pname, pemoji = PERIODS[p["period"]]
    w = WEATHER[p["weather"]]
    b = BIOMES[p["biome"]]
    goal = f"/{p['goal']}" if p["goal"] else " (∞)"
    print()
    line("═", YELLOW)
    print(c(f"📅 DAY {p['day']}{goal}   {pemoji} {pname}   {w['emoji']} {p['weather']}   "
            f"{b['emoji']} {p['biome']}", YELLOW, BOLD))
    line("═", YELLOW)
    print(c(f"   {w['note']}", GREY))
    if p["period"] < 3:
        print(c(f"   ⏳ Daylight actions left today: {3 - p['period']}", GREY))
    else:
        print(c("   🌙 NIGHT HAS FALLEN! Sleep now, or staying up will be dangerous!", RED, BOLD))
    print(c("┌──────────────── 🧍 SURVIVOR STATUS ────────────────┐", CYAN))
    print(f"  ❤️  Health: {p['health']:>3}/{p['max_health']:<3} {bar(p['health'], p['max_health'])}")
    print(f"  🍗 Hunger: {p['hunger']:>3}/100 {bar(p['hunger'], 100)}")
    print(f"  💧 Thirst: {p['thirst']:>3}/100 {bar(p['thirst'], 100)}")
    print(f"  ⚡ Energy: {p['energy']:>3}/100 {bar(p['energy'], 100)}")
    print(f"  🪵 Wood: {p['wood']}   🪨 Stone: {p['stone']}   ⛏️ Iron: {p['iron']}   🦌 Hide: {p['hide']}")
    print(f"  🍎 Food: {p['food']}   💧 Water Bottles: {p['water']}   🪙 Coins: {p['coins']}")
    print(f"  🏕️  Shelter: {SHELTERS[p['shelter']]['name']}"
          f"{'  🔥 Campfire lit' if p['fire_lit'] else ''}")
    print(f"  ⭐ Level {p['level']} (XP {p['xp']}/{xp_needed(p)})   "
          f"⚔️ {p['weapon']}   🛡️ {p['armour'] or 'No armour'}")
    print(c("└─────────────────────────────────────────────────────┘", CYAN))


# ═══════════════════════════════════════════════════════════════
#  TIME, HUNGER, THIRST & WEATHER
# ═══════════════════════════════════════════════════════════════
def apply_decay(p, factor=1.0):
    d = diff(p)
    scale = min(2.0, 1 + 0.02 * p["day"]) * d["decay"] * factor
    hunger_loss = 5 * scale
    thirst_loss = 7 * scale
    if p["weather"] == "Sunny":
        thirst_loss *= 1.3
    elif p["weather"] == "Rainy":
        thirst_loss *= 0.7
    elif p["weather"] == "Extremely Cold":
        hunger_loss *= 1.3
    p["hunger"] = clamp(int(round(p["hunger"] - hunger_loss)), 0, 100)
    p["thirst"] = clamp(int(round(p["thirst"] - thirst_loss)), 0, 100)

    if p["thirst"] <= 0:
        print(c("💀 You are DEHYDRATED! Your body is failing!", RED, BOLD))
        hurt(p, 10, "dehydration")
    elif p["thirst"] < 20:
        print(c("⚠️  You are dangerously thirsty!", YELLOW))
        hurt(p, 3, "dehydration")
    if p["hunger"] <= 0:
        print(c("💀 You are STARVING! Your strength is fading!", RED, BOLD))
        hurt(p, 8, "starvation")
    elif p["hunger"] < 20:
        print(c("⚠️  You are dangerously hungry!", YELLOW))
        hurt(p, 2, "starvation")
    if p["energy"] <= 0:
        print(c("😵 You are completely exhausted!", RED))
        hurt(p, 5, "exhaustion")

    if "Heart of the Forest" in p["specials"]:
        heal(p, 2)
    if p["hunger"] > 50 and p["thirst"] > 50 and p["energy"] > 30:
        heal(p, 2)


def advance_time(p, periods=1):
    for _ in range(periods):
        apply_decay(p)
        p["period"] += 1
        if p["period"] > 3:
            end_day(p, slept=False)
            return
        if p["period"] == 3:
            print(c("\n🌙 Darkness falls over the wilderness...", BLUE, BOLD))


def energy_cost(p, base):
    if p["weather"] in ("Stormy", "Extremely Cold"):
        base += 5
    return base


def can_act(p, cost):
    if p["energy"] < cost:
        print(c(f"😩 You're too exhausted! This needs {cost} energy but you only have "
                f"{p['energy']}. Sleep or rest first.", RED))
        return False
    return True


def pick_weather(p):
    d = diff(p)
    weights = {}
    for name, info in WEATHER.items():
        w = info["weight"]
        if name in ("Stormy", "Extremely Cold"):
            w *= d["weather"]
        if name == "Stormy" and p["biome"] == "Mountains":
            w *= 1.5
        if name == "Extremely Cold" and p["biome"] == "Frostlands":
            w *= 4
        weights[name] = w
    return random.choices(list(weights), list(weights.values()))[0]


def storm_damage(p):
    level = p["shelter"]
    print(c("⛈️  A violent storm batters the wilderness!", BLUE, BOLD))
    if level >= 3:
        print(c("🏠 Your sturdy shelter holds firm against the storm.", GREEN))
        return
    if level == 0:
        print(c("🌊 With no shelter, you're soaked and battered by the storm!", RED))
        hurt(p, int(10 * diff(p)["weather"]), "extreme weather")
        return
    chance = (0.6 if level == 1 else 0.3) * diff(p)["weather"]
    if random.random() < chance:
        p["shelter"] -= 1
        print(c(f"💥 The storm damages your shelter! It is now: {SHELTERS[p['shelter']]['name']}.", RED, BOLD))
    else:
        print(c("🛖 Your shelter creaks but survives the storm.", YELLOW))


def start_day(p, first=False):
    if first:
        p["weather"] = random.choice(["Sunny", "Cloudy"])
    else:
        p["weather"] = pick_weather(p)
    p["period"] = 0
    p["fire_lit"] = False
    p["herd_bonus"] = False
    print()
    title_box(f"🌅  DAY {p['day']} BEGINS  🌅", YELLOW)
    w = WEATHER[p["weather"]]
    print(c(f"Today's weather: {w['emoji']} {p['weather']} — {w['note']}", CYAN))

    if first:
        print(c("\nYou wake up alone in a vast wilderness after a plane crash... "
                "No signal. No help. Just you and the wild.", GREY))
        print(c("Survive until rescue arrives!" if p["goal"] else
                "There is no rescue in Endless mode. Survive as long as you can!", GREEN))
    else:
        # Unlock announcements
        for name, r in RECIPES.items():
            if r["day"] == p["day"] and p["day"] > 1:
                print(c(f"🔓 New recipe unlocked: {name}!", MAGENTA))
        for name, b in BIOMES.items():
            if b["unlock"] == p["day"] and p["day"] > 1:
                print(c(f"🗺️  New area discovered: {b['emoji']} {name}! (use Travel)", MAGENTA))
        for i, s in enumerate(SHELTERS):
            if i >= 3 and s["day"] == p["day"]:
                print(c(f"🔓 Shelter upgrade unlocked: {s['name']}!", MAGENTA))
        if p["day"] == 6:
            print(c("⚠️  The wilderness grows more dangerous: wolves and bears roam now.", RED))
        if "Eternal Flask" in p["specials"]:
            add_res(p, "water", 1)
            print(c("🌟 Your Eternal Flask refills a water bottle!", CYAN))
        if p["weather"] == "Stormy":
            storm_damage(p)
        check_traps(p)
        morning_event(p)


def check_traps(p):
    if p["traps_set"] <= 0:
        return
    print(c(f"\n🪤 You check your {p['traps_set']} trap(s)...", YELLOW))
    for _ in range(p["traps_set"]):
        if random.random() < 0.55:
            food = random.randint(2, 3)
            add_res(p, "food", food)
            print(c(f"   ✅ Caught a small animal! +{food} food", GREEN))
            if random.random() < 0.3:
                add_res(p, "hide", 1)
                print(c("   🦌 +1 hide", GREEN))
        else:
            print(c("   ❌ The trap is empty.", GREY))
    p["traps_set"] = 0


def morning_event(p):
    if random.random() > 0.30:
        return
    event = random.choice(["trader", "cache", "herd", "sickness", "lucky", "calm"])
    print()
    if event == "trader":
        print(c("🧙 A wandering trader appears at your camp!", MAGENTA, BOLD))
        trader(p)
    elif event == "cache":
        food, water = random.randint(1, 2), random.randint(1, 2)
        add_res(p, "food", food)
        add_res(p, "water", water)
        print(c(f"📦 A supply cache washed up near camp! +{food} food, +{water} water.", GREEN, BOLD))
    elif event == "herd":
        p["herd_bonus"] = True
        print(c("🦌 A migrating herd passes nearby! Hunting yields 50% more food today.", GREEN, BOLD))
    elif event == "sickness":
        print(c("🤒 You wake up feeling sick...", RED, BOLD))
        if p["items"]["Medicinal Herbs"] > 0:
            p["items"]["Medicinal Herbs"] -= 1
            print(c("🌿 You use a Medicinal Herb and recover quickly.", GREEN))
        else:
            hurt(p, 8, "illness")
            p["energy"] = clamp(p["energy"] - 10, 0, 100)
            print(c("   You lose 8 health and 10 energy.", RED))
    elif event == "lucky":
        coins = add_coins(p, random.randint(10, 40))
        print(c(f"🍀 You find a lost wallet on the ground! +{coins} coins.", YELLOW, BOLD))
    else:
        print(c("🐦 Birds sing in the morning light. A peaceful start to the day.", GREY))


def end_day(p, slept):
    """Resolve the night, then begin the next day."""
    print()
    title_box("🌙  THE NIGHT PASSES...  🌙", BLUE)
    level = p["shelter"]
    cold_protected = (level >= 2 or p["fire_lit"] or
                      (p["armour"] in ARMOUR_VALUE))
    if p["weather"] == "Extremely Cold" and not cold_protected:
        print(c("🥶 The freezing night bites into your bones!", RED, BOLD))
        hurt(p, int(15 * diff(p)["weather"]), "extreme weather")
    elif p["weather"] == "Stormy" and level == 0:
        print(c("⛈️  You spend the night soaked and shivering in the storm.", RED))
        hurt(p, 8, "extreme weather")

    night_event(p, slept)

    if slept:
        s = SHELTERS[level]
        gained = clamp(s["energy"], 0, 100)
        p["energy"] = clamp(p["energy"] + gained, 0, 100)
        print(c(f"\n😴 You sleep in your {s['name'].lower()}. Energy +{gained}.", GREEN))
        if p["hunger"] > 25 and p["thirst"] > 25 and s["regen"] > 0:
            healed = heal(p, s["regen"])
            if healed:
                print(c(f"❤️  Restful sleep heals you for {healed} health.", GREEN))
    else:
        print(c("\n😵 You stayed awake all night. You're exhausted and drained!", RED, BOLD))
        p["energy"] = clamp(p["energy"] - 25, 0, 100)
        hurt(p, 6, "exhaustion")

    p["nights"] += 1
    p["day"] += 1
    print(c(f"\n🎉 You survived another night! Days survived: {p['day'] - 1}", GREEN, BOLD))
    gain_xp(p, 15)
    if p["goal"] and p["day"] > p["goal"]:
        p["rescued"] = True
        raise Rescued()
    start_day(p)


# ═══════════════════════════════════════════════════════════════
#  COMBAT
# ═══════════════════════════════════════════════════════════════
def make_animal(p, name):
    base = ANIMALS[name]
    day = p["day"]
    hp = int(base["hp"] * min(1.8, 1 + 0.025 * (day - 1)))
    atk = base["atk"] * min(1.6, 1 + 0.015 * (day - 1)) * diff(p)["damage"]
    return {"name": name, "emoji": base["emoji"], "hp": hp, "cur": hp,
            "atk": max(1, int(atk)), "tier": base["tier"], "food": base["food"],
            "hide": base["hide"], "xp": base["xp"], "coins": base["coins"]}


def pick_hunt_animal(p):
    biome = BIOMES[p["biome"]]
    weights = []
    names = []
    for name in biome["animals"]:
        tier = ANIMALS[name]["tier"]
        if tier == "EASY":
            w = 5
        elif tier == "MEDIUM":
            w = 4 if p["day"] >= 3 else 0
        else:
            w = (2 + p["day"] // 5) if p["day"] >= 6 else 0
            if p["biome"] in ("Mountains", "Frostlands") and p["day"] >= 4:
                w = max(w, 3)
        if w > 0:
            names.append(name)
            weights.append(w)
    if not names:
        return "Rabbit"
    return random.choices(names, weights)[0]


def pick_danger_animal(p):
    if p["day"] < 4:
        return random.choice(["Fox", "Wild Boar"])
    pool = ["Wolf", "Wild Boar", "Fox"]
    if p["day"] >= 6 or p["biome"] in ("Mountains", "Frostlands"):
        pool += ["Bear", "Wolf"]
    return random.choice(pool)


def show_animal(p, a):
    col = {"EASY": GREEN, "MEDIUM": YELLOW, "DANGEROUS": RED}[a["tier"]]
    print(f"   {a['emoji']} {c(a['name'].upper(), col, BOLD)}  "
          f"Difficulty: {c(a['tier'], col)}")
    print(f"   ❤️ Health: {a['cur']}/{a['hp']}   ⚔️ Attack damage: {a['atk']}   "
          f"🍖 Food reward: {a['food']}")


def combat(p, a, extra_def=0, can_run=True, hunting=False):
    """Turn-based fight. Returns 'win' or 'fled'. Raises PlayerDied on death."""
    title_box(f"⚔️  FIGHT: {a['emoji']} {a['name'].upper()}  ⚔️", RED)
    fog = 0.15 if p["weather"] == "Foggy" else 0.0
    run_chance = {"EASY": 0.85, "MEDIUM": 0.65, "DANGEROUS": 0.45}[a["tier"]]

    while True:
        line("─", RED)
        print(f"{a['emoji']} {a['name']:<10} ❤️ {a['cur']:>3}/{a['hp']:<3} {bar(a['cur'], a['hp'])}  ⚔️ {a['atk']}")
        print(f"🧍 {'You':<10} ❤️ {p['health']:>3}/{p['max_health']:<3} {bar(p['health'], p['max_health'])}  "
              f"⚡ {p['energy']}")
        print(c(f"   Weapon: {p['weapon']} (damage {weapon_damage(p)})   "
                f"Armour: -{armour_value(p) + extra_def} damage", GREY))
        line("─", RED)
        print("  1. ⚔️  Attack")
        print("  2. 💥 Heavy Attack (strong but may miss, costs 6 energy)")
        print("  3. 🛡️  Defend (take half damage)")
        print("  4. 🏃 Run Away" + ("" if can_run else " (impossible!)"))
        choice = ask("\n👉 Choose your action (1-4): ", ["1", "2", "3", "4"])
        defending = False

        if choice in ("1", "2"):
            heavy = choice == "2"
            if heavy and p["energy"] < 6:
                print(c("😩 Too tired for a heavy attack!", RED))
                continue
            p["energy"] = clamp(p["energy"] - (6 if heavy else 3), 0, 100)
            hit_chance = (0.6 if heavy else 0.9) - fog
            if p["weapon"] == "Hunting Bow":
                hit_chance += 0.05
            if random.random() < hit_chance:
                dmg = weapon_damage(p) * (1.8 if heavy else 1.0) * random.uniform(0.8, 1.2)
                crit_chance = 0.20 if p["weapon"] == "Hunting Bow" else 0.10
                if random.random() < crit_chance:
                    dmg *= 2
                    print(c("⚡ CRITICAL HIT!", YELLOW, BOLD))
                dmg = max(1, int(dmg))
                a["cur"] = max(0, a["cur"] - dmg)
                print(c(f"{'💥' if heavy else '⚔️'}  You hit the {a['name']} for {dmg} damage!", GREEN))
            else:
                print(c("💨 You miss!", RED))
        elif choice == "3":
            defending = True
            print(c("🛡️  You brace yourself for the attack.", BLUE))
        else:
            if not can_run:
                print(c("❌ You can't escape this fight!", RED))
                continue
            if random.random() < run_chance:
                print(c("🏃 You got away safely!", GREEN))
                return "fled"
            print(c("🏃 You try to flee but the animal is too fast!", RED))

        if a["cur"] <= 0:
            print()
            line("★", GREEN)
            print(c(f"🏆 You defeated the {a['name']}! 🏆".center(58), GREEN, BOLD))
            line("★", GREEN)
            animal_rewards(p, a, hunting)
            return "win"

        # Animal's turn
        dmg = a["atk"] * random.uniform(0.8, 1.2)
        if random.random() < 0.07:
            dmg *= 1.6
            print(c(f"😱 The {a['name']} lands a SAVAGE blow!", RED, BOLD))
        dmg = max(1, int(dmg) - armour_value(p) - extra_def)
        if defending:
            dmg = max(1, dmg // 2)
        dealt = hurt(p, dmg, "animal attack")
        print(c(f"💢 The {a['name']} attacks you for {dealt} damage!", RED))


def animal_rewards(p, a, hunting):
    food = a["food"] * (1.5 if p["herd_bonus"] and hunting else 1.0) * diff(p)["resources"]
    food = max(1, int(round(food)))
    add_res(p, "food", food)
    print(c(f"🍖 +{food} food", GREEN))
    if a["hide"] > 0:
        add_res(p, "hide", a["hide"])
        print(c(f"🦌 +{a['hide']} hide", GREEN))
    if a["coins"] > 0 and random.random() < 0.6:
        coins = add_coins(p, a["coins"] + random.randint(0, 10))
        print(c(f"🪙 +{coins} coins", YELLOW))
    healed = heal(p, 6 if a["tier"] == "DANGEROUS" else 4)
    if healed:
        print(c(f"❤️  The adrenaline helps you recover {healed} health.", GREEN))
    p["animals_defeated"] += 1
    if a["name"] == "Bear":
        p["bears_defeated"] += 1
    gain_xp(p, a["xp"])


def ambush(p, tier_hint=None):
    name = pick_danger_animal(p) if tier_hint is None else tier_hint
    a = make_animal(p, name)
    print(c(f"\n⚠️  A {a['name']} attacks without warning!", RED, BOLD))
    show_animal(p, a)
    combat(p, a)


def random_encounter(p, chance):
    chance *= BIOMES[p["biome"]]["danger"] * diff(p)["damage"]
    if p["weather"] == "Foggy":
        chance *= 1.5
    if random.random() < chance:
        ambush(p)


def outdoor_hazard(p):
    if p["weather"] == "Stormy" and random.random() < 0.12 * diff(p)["weather"]:
        print(c("⚡ LIGHTNING strikes nearby!", YELLOW, BOLD))
        hurt(p, 15, "extreme weather")
        print(c("   You take 15 damage!", RED))


def confirm_night_action(p):
    """Doing things at night is dangerous. Returns True if the player continues."""
    if p["period"] < 3:
        return True
    print(c("\n🌙 It's the middle of the night! Staying awake is dangerous and "
            "you won't get any rest.", RED, BOLD))
    if ask("Stay up all night anyway? (y/n): ", ["y", "n"]) == "n":
        return False
    chance = 0.30 * diff(p)["damage"]
    if p["items"]["Torch"] > 0:
        p["items"]["Torch"] -= 1
        chance *= 0.5
        print(c("🔦 You light a torch to keep predators away. (-1 torch)", YELLOW))
    if p["fire_lit"]:
        chance *= 0.6
    if random.random() < chance:
        ambush(p)
    return True


# ═══════════════════════════════════════════════════════════════
#  NIGHT EVENTS
# ═══════════════════════════════════════════════════════════════
def night_event(p, slept):
    level = p["shelter"]
    chance = 0.55 - 0.10 * level + (0.0 if slept else 0.20)
    chance += min(0.2, 0.01 * p["day"])
    if p["fire_lit"]:
        chance -= 0.10
    chance = clamp(chance * diff(p)["damage"], 0.03, 0.85)

    if random.random() >= chance:
        msgs = ["Nothing happens. The night is calm and quiet. 🌌",
                "You hear distant owls but nothing comes near. 🦉",
                "You hear strange noises in the dark... but they fade away. 👂"]
        print(c(random.choice(msgs), GREY))
        return

    event = random.choices(["wolves", "storm", "thief", "noises"], [35, 20, 25, 20])[0]
    if event == "wolves":
        night_wolves(p)
    elif event == "storm":
        if level >= 3:
            print(c("⛈️  A storm rages overnight, but your sturdy shelter holds!", GREEN))
        else:
            print(c("⛈️  A sudden storm rips through your camp!", RED, BOLD))
            if level > 0 and random.random() < 0.5:
                p["shelter"] -= 1
                print(c(f"💥 Your shelter is damaged! Now: {SHELTERS[p['shelter']]['name']}.", RED))
            elif level == 0:
                hurt(p, 8, "extreme weather")
                print(c("   You are battered by the storm. -8 health.", RED))
            else:
                print(c("   Your shelter survives.", YELLOW))
    elif event == "thief":
        if level >= 3 or p["fire_lit"]:
            print(c("🦝 Something sniffs around your camp, but your defences scare it off.", GREEN))
        elif p["food"] > 0:
            lost = min(p["food"], random.randint(1, 3))
            p["food"] -= lost
            print(c(f"🦝 An animal sneaks in and steals {lost} food!", RED, BOLD))
        else:
            print(c("🦝 An animal sniffs around your camp, but you have no food to steal.", GREY))
    else:
        print(c("👂 Strange noises echo around your camp... you barely sleep.", YELLOW))
        if level < 2:
            p["energy"] = clamp(p["energy"] - 8, 0, 100)
            print(c("   You feel uneasy. -8 energy.", YELLOW))


def night_wolves(p):
    level = p["shelter"]
    print(c("\n🐺 WOLVES approach your camp, eyes glowing in the dark!", RED, BOLD))
    if level >= 4:
        print(c("🏰 Your fortified base keeps them out. The wolves lose interest.", GREEN))
        return
    wolf = make_animal(p, "Wolf")
    show_animal(p, wolf)
    print("  1. ⚔️  Fight them from your shelter")
    print("  2. 🤫 Stay hidden and hope they leave")
    if ask("\n👉 What do you do? (1-2): ", ["1", "2"]) == "1":
        combat(p, wolf, extra_def=SHELTERS[level]["defence"])
        return
    if random.random() < 0.30 + 0.15 * level:
        print(c("🤫 You hold your breath... and the wolves wander away.", GREEN))
    else:
        dmg = max(2, int(wolf["atk"] * 0.8) - armour_value(p) - SHELTERS[level]["defence"])
        print(c("🐺 The wolves find you!", RED, BOLD))
        hurt(p, dmg, "animal attack")
        print(c(f"   You are bitten for {dmg} damage before they flee!", RED))


# ═══════════════════════════════════════════════════════════════
#  BASIC ACTIONS
# ═══════════════════════════════════════════════════════════════
def action_collect_wood(p):
    cost = energy_cost(p, 15)
    if not can_act(p, cost) or not confirm_night_action(p):
        return
    p["energy"] -= cost
    mult = BIOMES[p["biome"]]["wood"] * diff(p)["resources"]
    tool_note = ""
    if "Stone Axe" in p["tools"]:
        mult *= 2.0
        tool_note = " (Stone Axe)"
    elif "Wooden Axe" in p["tools"]:
        mult *= 1.5
        tool_note = " (Wooden Axe)"
    amount = max(1, int(round(random.randint(3, 6) * mult)))
    add_res(p, "wood", amount)
    print(c(f"\n🪓 You chop down trees and gather {amount} wood{tool_note}!", GREEN, BOLD))
    gain_xp(p, 4)
    random_encounter(p, 0.08)
    outdoor_hazard(p)
    advance_time(p)


def action_collect_stone(p):
    cost = energy_cost(p, 18)
    if not can_act(p, cost) or not confirm_night_action(p):
        return
    p["energy"] -= cost
    b = BIOMES[p["biome"]]
    mult = b["stone"] * diff(p)["resources"]
    pick = "Wooden Pickaxe" in p["tools"]
    if pick:
        mult *= 1.5
    amount = max(1, int(round(random.randint(2, 5) * mult)))
    add_res(p, "stone", amount)
    print(c(f"\n🪨 You gather {amount} stone{' with your pickaxe' if pick else ''}!", GREEN, BOLD))
    if pick:
        chance = 0.15 + 0.01 * p["day"] + (0.20 if p["biome"] == "Mountains" else 0.0)
        chance *= diff(p)["resources"]
        if random.random() < chance:
            iron = random.randint(1, 2)
            add_res(p, "iron", iron)
            print(c(f"⛏️  You strike IRON ORE! +{iron} iron", CYAN, BOLD))
    else:
        print(c("   (A pickaxe would help you dig deeper and find iron.)", GREY))
    gain_xp(p, 4)
    random_encounter(p, 0.08)
    outdoor_hazard(p)
    advance_time(p)


def action_hunt(p):
    cost = energy_cost(p, 20)
    if not can_act(p, cost) or not confirm_night_action(p):
        return
    p["energy"] -= cost
    a = make_animal(p, pick_hunt_animal(p))
    print(c(f"\n🏹 After tracking for a while, you spot a {a['name']}!", YELLOW, BOLD))
    show_animal(p, a)
    if p["herd_bonus"]:
        print(c("   🦌 The migrating herd means extra food today!", GREEN))
    print("  1. ⚔️  Hunt it")
    print("  2. 🚶 Leave it alone")
    if ask("\n👉 What do you do? (1-2): ", ["1", "2"]) == "1":
        combat(p, a, hunting=True)
    else:
        print(c("You let the animal go and return empty-handed.", GREY))
    outdoor_hazard(p)
    advance_time(p)


def drink_unfiltered_risk(p):
    """Returns True if the water was safe."""
    if "Water Filter" in p["tools"]:
        return True
    if random.random() < 0.25:
        print(c("🤢 The water was contaminated! You feel sick. (-8 health, -10 energy)", RED, BOLD))
        hurt(p, 8, "poison")
        p["energy"] = clamp(p["energy"] - 10, 0, 100)
        return False
    return True


def collect_water(p, bonus=1.0):
    mult = BIOMES[p["biome"]]["water"] * diff(p)["resources"] * bonus
    if p["weather"] == "Rainy":
        mult *= 2
    if "Water Filter" in p["tools"]:
        mult *= 1.3
    amount = max(1, int(round(random.randint(2, 4) * mult)))
    safe = drink_unfiltered_risk(p)
    add_res(p, "water", amount)
    print(c(f"💧 You fill {amount} water bottle(s)!", CYAN, BOLD))
    if safe:
        p["thirst"] = clamp(p["thirst"] + 20, 0, 100)
        print(c("   You also drink your fill. (+20 thirst)", CYAN))


def action_water(p):
    cost = energy_cost(p, 10)
    if not can_act(p, cost) or not confirm_night_action(p):
        return
    p["energy"] -= cost
    print(c("\n💦 You search for a source of fresh water...", CYAN))
    if p["weather"] == "Rainy":
        print(c("🌧️  The rain makes collecting water much easier!", CYAN))
    collect_water(p)
    gain_xp(p, 4)
    random_encounter(p, 0.06)
    outdoor_hazard(p)
    advance_time(p)


def fish(p, casts=3):
    chance = 0.65 if p["biome"] == "Riverlands" else 0.45
    if "Wooden Spear" in p["weapons"] or "Stone Spear" in p["weapons"]:
        chance += 0.10
    caught = sum(1 for _ in range(casts) if random.random() < chance)
    caught = int(round(caught * diff(p)["resources"])) if caught else 0
    if caught:
        add_res(p, "food", caught)
        p["fish_caught"] += caught
        print(c(f"🎣 You catch {caught} fish! +{caught} food", GREEN, BOLD))
    else:
        print(c("🎣 The fish aren't biting today.", GREY))
    return caught


def action_food(p):
    can_fish = p["river_found"] or p["biome"] in ("Riverlands", "Frostlands")
    print(c("\n🍎 SEARCH FOR FOOD", YELLOW, BOLD))
    print("  1. 🌿 Forage for berries, roots and mushrooms")
    if can_fish:
        print("  2. 🎣 Go fishing")
    else:
        print(c("  2. 🎣 Go fishing (find a river first!)", GREY))
    print("  3. 🔙 Back")
    choice = ask("\n👉 Choose (1-3): ", ["1", "2", "3"])
    if choice == "3":
        return
    if choice == "2" and not can_fish:
        print(c("❌ You haven't found a river yet. Explore or travel to the Riverlands!", RED))
        return
    cost = energy_cost(p, 12)
    if not can_act(p, cost) or not confirm_night_action(p):
        return
    p["energy"] -= cost
    if choice == "2":
        print(c("\n🎣 You sit by the water and cast your line...", CYAN))
        fish(p)
    else:
        mult = BIOMES[p["biome"]]["food"] * diff(p)["resources"]
        result = random.choices(["berries", "roots", "mushrooms", "herbs", "nothing"],
                                [30, 25, 20, 10, 15])[0]
        print()
        if result == "berries":
            n = max(1, int(round(random.randint(2, 4) * mult)))
            add_res(p, "food", n)
            print(c(f"🫐 You find a patch of berries! +{n} food", GREEN, BOLD))
        elif result == "roots":
            n = max(1, int(round(random.randint(2, 3) * mult)))
            add_res(p, "food", n)
            print(c(f"🥔 You dig up edible roots! +{n} food", GREEN, BOLD))
        elif result == "mushrooms":
            n = max(1, int(round(random.randint(2, 3) * mult)))
            if random.random() < 0.20:
                print(c("🍄 You eat some mushrooms... they were POISONOUS!", RED, BOLD))
                hurt(p, 10, "poison")
                print(c("   -10 health.", RED))
            else:
                add_res(p, "food", n)
                print(c(f"🍄 You find safe mushrooms! +{n} food", GREEN, BOLD))
        elif result == "herbs":
            add_item(p, "Medicinal Herbs", 1)
            add_res(p, "food", 1)
            print(c("🌿 You find Medicinal Herbs and a little food! +1 herb, +1 food", GREEN, BOLD))
        else:
            print(c("🍂 You search for hours but find nothing edible.", GREY))
    gain_xp(p, 4)
    random_encounter(p, 0.06)
    outdoor_hazard(p)
    advance_time(p)


# ═══════════════════════════════════════════════════════════════
#  CRAFTING & SHELTER
# ═══════════════════════════════════════════════════════════════
def cost_text(cost):
    emoji = {"wood": "🪵", "stone": "🪨", "iron": "⛏️", "hide": "🦌"}
    return ", ".join(f"{emoji[k]} {v} {k}" for k, v in cost.items())


def can_afford(p, cost):
    return all(p[k] >= v for k, v in cost.items())


def pay(p, cost):
    for k, v in cost.items():
        p[k] -= v


def owned_recipe(p, name):
    r = RECIPES[name]
    if r["kind"] == "tool":
        return name in p["tools"]
    if r["kind"] == "weapon":
        return name in p["weapons"]
    if r["kind"] == "armour":
        return name in p["armours"]
    return False


def action_craft(p):
    names = list(RECIPES)
    while True:
        print()
        title_box("🔨  CRAFTING WORKBENCH", YELLOW)
        print(f"  🪵 Wood: {p['wood']}   🪨 Stone: {p['stone']}   ⛏️ Iron: {p['iron']}   🦌 Hide: {p['hide']}")
        last_cat = None
        for i, name in enumerate(names, 1):
            r = RECIPES[name]
            if r["cat"] != last_cat:
                last_cat = r["cat"]
                print(c(f"\n  {last_cat.upper()}", BOLD))
            if p["day"] < r["day"]:
                status = c(f"🔒 unlocks on day {r['day']}", GREY)
            elif owned_recipe(p, name):
                status = c("✅ owned", GREEN)
            else:
                status = c(cost_text(r["cost"]), YELLOW)
            print(f"  {i:>2}. {name:<15} {status}")
            print(c(f"      {r['desc']}", GREY))
        print("\n   0. 🔙 Back")
        choice = ask("\n👉 What do you want to craft? ", [str(i) for i in range(len(names) + 1)])
        if choice == "0":
            return
        name = names[int(choice) - 1]
        r = RECIPES[name]
        if p["day"] < r["day"]:
            print(c(f"🔒 You haven't learned this recipe yet. It unlocks on day {r['day']}.", RED))
            continue
        if owned_recipe(p, name):
            print(c(f"You already own the {name}.", YELLOW))
            continue
        if not can_afford(p, r["cost"]):
            missing = {k: v - p[k] for k, v in r["cost"].items() if p[k] < v}
            print(c(f"❌ Not enough resources! You still need: {cost_text(missing)}", RED))
            continue
        if not can_act(p, 5):
            return
        p["energy"] -= 5
        pay(p, r["cost"])
        p["items_crafted"] += 1
        kind = r["kind"]
        print(c(f"\n🔨 You crafted: {name}! ✨", GREEN, BOLD))
        if kind == "tool":
            p["tools"].append(name)
        elif kind == "weapon":
            p["weapons"].append(name)
            if WEAPON_DAMAGE[name] > WEAPON_DAMAGE[p["weapon"]]:
                p["weapon"] = name
                print(c(f"   Equipped {name} automatically.", GREEN))
        elif kind == "armour":
            p["armours"].append(name)
            if ARMOUR_VALUE[name] > armour_value(p):
                p["armour"] = name
                print(c(f"   Equipped {name} automatically.", GREEN))
        else:
            p["items"][name] += 1
        gain_xp(p, 8)
        check_achievements(p)


def action_shelter(p):
    level = p["shelter"]
    print()
    title_box("🏕️  SHELTER BUILDER", YELLOW)
    print(f"  Current shelter: {c(SHELTERS[level]['name'], GREEN, BOLD)}")
    for i in range(1, 5):
        s = SHELTERS[i]
        mark = "✅" if level >= i else ("🔒" if p["day"] < s["day"] else "  ")
        day_note = c("  (day " + str(s["day"]) + "+)", GREY) if s["day"] > 1 else ""
        print(f"  {mark} Level {i}: {s['name']:<24} {cost_text(s['cost'])}{day_note}")
    print(c("  Better shelters: safer nights, better sleep, storm protection, animal defence.", GREY))
    if level >= 4:
        print(c("\n🏰 You already have the best shelter possible!", GREEN))
        return
    nxt = SHELTERS[level + 1]
    if p["day"] < nxt["day"]:
        print(c(f"\n🔒 {nxt['name']} unlocks on day {nxt['day']}.", RED))
        return
    print(f"\n  Next upgrade: {c(nxt['name'], YELLOW, BOLD)} — {cost_text(nxt['cost'])}")
    print(f"  Resources: 🪵 {p['wood']}  🪨 {p['stone']}  ⛏️ {p['iron']}  🦌 {p['hide']}")
    if not can_afford(p, nxt["cost"]):
        missing = {k: v - p[k] for k, v in nxt["cost"].items() if p[k] < v}
        print(c(f"❌ Not enough resources! You still need: {cost_text(missing)}", RED))
        return
    if ask("\n👉 Build it? Takes time and energy. (y/n): ", ["y", "n"]) == "n":
        return
    cost = energy_cost(p, 20)
    if not can_act(p, cost) or not confirm_night_action(p):
        return
    p["energy"] -= cost
    pay(p, nxt["cost"])
    p["shelter"] = level + 1
    print(c(f"\n🔨 You work hard and build a {nxt['name']}! 🎉", GREEN, BOLD))
    gain_xp(p, 25)
    check_achievements(p)
    advance_time(p)


# ═══════════════════════════════════════════════════════════════
#  EXPLORATION
# ═══════════════════════════════════════════════════════════════
def trader(p):
    print(c('   "Care to trade, traveller? I buy and sell."', GREY))
    stock = [("Food", "food", 10), ("Water Bottle", "water", 8),
             ("Medicinal Herbs", "herbs", 15), ("Iron", "iron", 20),
             ("Torch", "torch", 6), ("Hide", "hide", 12)]
    while True:
        print()
        line("─", YELLOW)
        print(c(f"🛒 TRADER          🪙 Your coins: {p['coins']}", YELLOW, BOLD))
        line("─", YELLOW)
        for i, (label, _, price) in enumerate(stock, 1):
            print(f"  {i}. Buy 1 {label:<16} {price} 🪙")
        print("  7. Sell 5 wood for 8 🪙")
        print("  8. Sell 5 stone for 10 🪙")
        print("  0. 🚪 Leave")
        choice = ask("\n👉 Choose: ", [str(i) for i in range(9)])
        if choice == "0":
            print(c('   "Safe travels."', GREY))
            return
        if choice in ("7", "8"):
            kind, price = ("wood", 8) if choice == "7" else ("stone", 10)
            if p[kind] < 5:
                print(c(f"❌ You need at least 5 {kind} to sell.", RED))
                continue
            p[kind] -= 5
            add_coins(p, price)
            print(c(f"✅ Sold 5 {kind} for {price} coins.", GREEN))
            continue
        label, kind, price = stock[int(choice) - 1]
        if p["coins"] < price:
            print(c(f"❌ You can't afford that! You need {price - p['coins']} more coins.", RED))
            continue
        p["coins"] -= price
        if kind == "herbs":
            add_item(p, "Medicinal Herbs", 1)
        elif kind == "torch":
            add_item(p, "Torch", 1)
        else:
            add_res(p, kind, 1)
        print(c(f"✅ You bought 1 {label}.", GREEN))


def give_legendary(p):
    options = [n for n in LEGENDARY if not (n in p["weapons"] or n in p["specials"])]
    if not options:
        coins = add_coins(p, 150)
        print(c(f"💰 You find 150 coins instead! (+{coins})", YELLOW))
        return
    name = random.choice(options)
    print(c(f"\n🌟✨ LEGENDARY ITEM FOUND: {name}! ✨🌟", MAGENTA, BOLD))
    print(c(f"   {ITEM_INFO[name]}", MAGENTA))
    if name == "Blade of the Ancients":
        p["weapons"].append(name)
        p["weapon"] = name
        print(c("   Equipped automatically!", GREEN))
    else:
        p["specials"].append(name)


def ev_campsite(p):
    print(c("\n⛺ You discover an ABANDONED CAMPSITE!", YELLOW, BOLD))
    print("  1. 🔍 Search it thoroughly")
    print("  2. 🚶 Move on")
    if ask("\n👉 What do you do? (1-2): ", ["1", "2"]) == "2":
        return
    if random.random() < 0.15:
        print(c("🐻 Something was sleeping in the tent...", RED, BOLD))
        ambush(p)
        return
    add_res(p, "wood", random.randint(2, 5))
    add_res(p, "food", random.randint(1, 3))
    add_res(p, "water", random.randint(1, 2))
    print(c("📦 You find leftover supplies: some wood, food and water!", GREEN, BOLD))
    if random.random() < 0.25:
        add_item(p, "Medicinal Herbs", 1)
        print(c("🌿 You also find Medicinal Herbs!", GREEN))
    if random.random() < 0.15:
        add_item(p, "Treasure Map", 1)
        print(c("🗺️  You find a torn TREASURE MAP!", MAGENTA, BOLD))


def ev_treasure(p, guaranteed=False):
    if not guaranteed:
        print(c("\n💰 You spot freshly dug earth... HIDDEN TREASURE!", YELLOW, BOLD))
        print("  1. ⛏️  Dig it up")
        print("  2. 🚶 Leave it")
        if ask("\n👉 What do you do? (1-2): ", ["1", "2"]) == "2":
            return
    p["treasures"] += 1
    coins = add_coins(p, random.randint(40, 100) + 5 * p["day"])
    print(c(f"💰 You dig up a buried chest! +{coins} coins!", YELLOW, BOLD))
    if random.random() < 0.6:
        iron = random.randint(1, 3)
        add_res(p, "iron", iron)
        print(c(f"⛏️  Inside is also some iron! +{iron}", CYAN))
    legend_chance = 0.30 if guaranteed else 0.08
    if p["biome"] == "Frostlands":
        legend_chance += 0.10
    if random.random() < legend_chance:
        give_legendary(p)


def ev_supply(p):
    print(c("\n📦 You find a SUPPLY BOX half-buried in the dirt!", YELLOW, BOLD))
    print("  1. 🔓 Open it")
    print("  2. 🚶 Leave it")
    if ask("\n👉 What do you do? (1-2): ", ["1", "2"]) == "2":
        return
    if random.random() < 0.12:
        print(c("💣 BOOBY TRAP! The box explodes!", RED, BOLD))
        dmg = hurt(p, random.randint(10, 18), "a trap")
        print(c(f"   You take {dmg} damage!", RED))
        return
    print(c("📦 The box is full of supplies!", GREEN, BOLD))
    add_res(p, "food", random.randint(1, 3))
    add_res(p, "water", random.randint(1, 3))
    extra = random.choice(["Torch", "Medicinal Herbs", "iron", "Campfire"])
    if extra == "iron":
        add_res(p, "iron", random.randint(1, 2))
        print(c("   Plus some iron!", CYAN))
    else:
        add_item(p, extra, 1)
        print(c(f"   Plus a {extra}!", CYAN))
    print(c("   (+ food and water)", GREEN))


def ev_river(p):
    p["river_found"] = True
    print(c("\n🏞️  You find a clear RIVER!", CYAN, BOLD))
    print("  1. 💧 Collect water")
    print("  2. 🎣 Go fishing")
    print("  3. 🚶 Move on")
    choice = ask("\n👉 What do you do? (1-3): ", ["1", "2", "3"])
    if choice == "1":
        collect_water(p, 1.0)
    elif choice == "2":
        fish(p, 3)


def ev_cave(p):
    print(c("\n🕳️  You discover a dark CAVE!", YELLOW, BOLD))
    print("  1. 🔦 Enter the cave" + (" (you have a torch)" if p["items"]["Torch"] else " (no torch — risky!)"))
    print("  2. 🚶 Skip it")
    if ask("\n👉 What do you do? (1-2): ", ["1", "2"]) == "2":
        return
    danger = 0.35
    if p["items"]["Torch"] > 0:
        p["items"]["Torch"] -= 1
        danger = 0.15
        print(c("🔦 You light a torch. (-1 torch)", YELLOW))
    if random.random() < danger * diff(p)["damage"]:
        print(c("🐻 Something is living in this cave!", RED, BOLD))
        a = make_animal(p, "Bear" if p["day"] >= 6 else "Wolf")
        show_animal(p, a)
        combat(p, a)
    stone = random.randint(3, 8)
    add_res(p, "stone", stone)
    print(c(f"🪨 The cave walls are rich with stone! +{stone}", GREEN, BOLD))
    if random.random() < 0.6:
        iron = random.randint(1, 3)
        add_res(p, "iron", iron)
        print(c(f"⛏️  You find iron ore! +{iron}", CYAN, BOLD))
    if random.random() < 0.04:
        give_legendary(p)


def ev_berries(p):
    print(c("\n🫐 You find BERRY BUSHES full of fruit!", GREEN, BOLD))
    print("  1. 😋 Eat some now")
    print("  2. 🧺 Pick berries to carry")
    print("  3. 🚶 Leave them")
    choice = ask("\n👉 What do you do? (1-3): ", ["1", "2", "3"])
    if choice == "3":
        return
    if random.random() < 0.15:
        print(c("☠️  These berries are POISONOUS!", RED, BOLD))
        hurt(p, 10, "poison")
        print(c("   You feel terrible. -10 health.", RED))
        return
    if choice == "1":
        p["hunger"] = clamp(p["hunger"] + 20, 0, 100)
        print(c("😋 Sweet and juicy! Hunger +20.", GREEN))
    else:
        n = max(1, int(round(random.randint(2, 4) * diff(p)["resources"])))
        add_res(p, "food", n)
        print(c(f"🧺 You pick a basket of berries! +{n} food", GREEN, BOLD))


def ev_cabin(p):
    print(c("\n🏚️  You find an ABANDONED CABIN!", YELLOW, BOLD))
    print("  1. 🔍 Search inside")
    print(f"  2. 🏠 Claim it as your shelter (needs 6 wood, you have {p['wood']})")
    print("  3. 🚶 Leave")
    choice = ask("\n👉 What do you do? (1-3): ", ["1", "2", "3"])
    if choice == "2":
        if p["wood"] < 6:
            print(c("❌ You need 6 wood to repair the cabin.", RED))
        elif p["shelter"] >= 2:
            print(c("Your own shelter is already as good as this cabin.", GREY))
        else:
            p["wood"] -= 6
            p["shelter"] = 2
            print(c("🏠 You repair the cabin. You now have a Wooden Shelter!", GREEN, BOLD))
        return
    if choice == "3":
        return
    if random.random() < 0.20:
        print(c("🐺 Something is hiding inside!", RED, BOLD))
        ambush(p, tier_hint="Fox" if p["day"] < 4 else "Wolf")
        return
    add_res(p, "wood", random.randint(3, 6))
    add_res(p, "stone", random.randint(1, 4))
    add_res(p, "food", random.randint(1, 3))
    print(c("📦 You find wood, stone and food in the old cabin!", GREEN, BOLD))
    if random.random() < 0.20:
        add_item(p, "Treasure Map", 1)
        print(c("🗺️  A TREASURE MAP is pinned to the wall!", MAGENTA, BOLD))
    if random.random() < 0.25:
        add_item(p, "Medicinal Herbs", 1)
        print(c("🌿 You find Medicinal Herbs!", GREEN))


def ev_animal(p):
    a = make_animal(p, pick_danger_animal(p))
    print(c(f"\n⚠️  DANGER! A {a['name']} stalks you through the trees!", RED, BOLD))
    show_animal(p, a)
    print("  1. ⚔️  Fight it")
    print("  2. 🏃 Try to flee")
    if ask("\n👉 What do you do? (1-2): ", ["1", "2"]) == "1":
        combat(p, a)
        return
    chance = {"EASY": 0.85, "MEDIUM": 0.65, "DANGEROUS": 0.5}[a["tier"]]
    if random.random() < chance:
        print(c("🏃 You slip away safely.", GREEN))
    else:
        print(c("🏃 It catches you as you run!", RED, BOLD))
        dmg = max(1, a["atk"] - armour_value(p))
        hurt(p, dmg, "animal attack")
        print(c(f"   It bites you for {dmg} damage! You have to fight!", RED))
        combat(p, a)


def ev_hidden(p):
    options = [h for h in HIDDEN_LOCATIONS if h not in p["hidden"]]
    if not options:
        print(c(random.choice(NOTHING_FLAVOUR), GREY))
        return
    name = random.choice(options)
    p["hidden"].append(name)
    print(c(f"\n🗝️  You discovered a HIDDEN LOCATION: {name.upper()}!", MAGENTA, BOLD))
    if name == "Hidden Waterfall":
        p["thirst"] = 100
        add_res(p, "water", 4)
        heal(p, 20)
        print(c("🌊 Pure, magical water! Thirst fully restored, +4 water bottles, +20 health.", CYAN, BOLD))
    elif name == "Ancient Ruins":
        print(c("🏛️  Crumbling temples hide old secrets...", GREY))
        add_coins(p, random.randint(50, 120))
        print(c("💰 You find ancient coins!", YELLOW))
        if random.random() < 0.5:
            give_legendary(p)
    elif name == "Ranger Station":
        add_res(p, "food", 4)
        add_res(p, "water", 3)
        add_res(p, "iron", 2)
        add_item(p, "Medicinal Herbs", 2)
        add_item(p, "Torch", 2)
        print(c("📻 A stocked ranger station! +4 food, +3 water, +2 iron, +2 herbs, +2 torches.", GREEN, BOLD))
    else:
        add_res(p, "iron", random.randint(3, 6))
        add_res(p, "hide", random.randint(1, 3))
        add_coins(p, random.randint(30, 80))
        add_item(p, "Treasure Map", 1)
        print(c("✈️  A crashed plane with salvageable metal, supplies and a map!", YELLOW, BOLD))
    gain_xp(p, 20)


def ev_nothing(p):
    print(c("\n" + random.choice(NOTHING_FLAVOUR), GREY))
    if random.random() < 0.3:
        n = random.randint(1, 3)
        add_res(p, "wood", n)
        print(c(f"   You at least pick up {n} fallen branches. +{n} wood", GREEN))


def action_explore(p):
    b = BIOMES[p["biome"]]
    cost = energy_cost(p, 18)
    if p["weather"] == "Foggy":
        cost += 3
    if not can_act(p, cost) or not confirm_night_action(p):
        return
    p["energy"] -= cost
    print(c(f"\n🧭 You explore the {p['biome'].lower()} {b['emoji']}...", CYAN, BOLD))
    if p["weather"] == "Foggy":
        print(c("🌫️  The thick fog makes every step dangerous!", GREY))
    beat(0.4)

    if p["items"]["Treasure Map"] > 0:
        if ask("🗺️  Follow your Treasure Map? (y/n): ", ["y", "n"]) == "y":
            p["items"]["Treasure Map"] -= 1
            print(c("You follow the map to a large X marked in the dirt...", YELLOW))
            ev_treasure(p, guaranteed=True)
            gain_xp(p, 12)
            outdoor_hazard(p)
            advance_time(p)
            return

    weights = {"campsite": 14, "treasure": 6, "supply": 12, "river": 12, "cave": 10,
               "berries": 12, "cabin": 8, "animal": 15 * diff(p)["damage"] * b["danger"],
               "trader": 4, "hidden": 4 if p["day"] >= 3 else 0, "nothing": 8}
    if p["weather"] == "Foggy":
        weights["animal"] += 10
        weights["nothing"] = 3
    if p["biome"] == "Riverlands":
        weights["river"] += 10
    if p["biome"] == "Mountains":
        weights["cave"] += 10
    events = list(weights)
    event = random.choices(events, [weights[e] for e in events])[0]
    handlers = {"campsite": ev_campsite, "treasure": ev_treasure, "supply": ev_supply,
                "river": ev_river, "cave": ev_cave, "berries": ev_berries,
                "cabin": ev_cabin, "animal": ev_animal, "hidden": ev_hidden,
                "nothing": ev_nothing}
    if event == "trader":
        print(c("\n🧙 You meet a wandering trader on the trail!", MAGENTA, BOLD))
        trader(p)
    else:
        handlers[event](p)
    gain_xp(p, 8)
    outdoor_hazard(p)
    advance_time(p)


def action_travel(p):
    print()
    title_box("🗺️  TRAVEL", CYAN)
    names = list(BIOMES)
    for i, n in enumerate(names, 1):
        b = BIOMES[n]
        here = c(" ◄ you are here", GREEN) if n == p["biome"] else ""
        if p["day"] < b["unlock"]:
            print(c(f"  {i}. {b['emoji']} {n:<11} 🔒 unlocks on day {b['unlock']}", GREY))
        else:
            print(f"  {i}. {b['emoji']} {n:<11} {c(b['desc'], GREY)}{here}")
    print("  0. 🔙 Stay here")
    choice = ask("\n👉 Where to? ", [str(i) for i in range(len(names) + 1)])
    if choice == "0":
        return
    name = names[int(choice) - 1]
    b = BIOMES[name]
    if p["day"] < b["unlock"]:
        print(c(f"🔒 You haven't discovered that area yet. It unlocks on day {b['unlock']}.", RED))
        return
    if name == p["biome"]:
        print(c("You're already there!", YELLOW))
        return
    cost = energy_cost(p, 15)
    if not can_act(p, cost) or not confirm_night_action(p):
        return
    p["energy"] -= cost
    print(c(f"\n🚶 You journey to the {name} {b['emoji']}...", CYAN, BOLD))
    beat(0.4)
    p["biome"] = name
    if name not in p["visited"]:
        p["visited"].append(name)
        print(c(f"🌟 First time in the {name}! +20 XP", MAGENTA, BOLD))
        gain_xp(p, 20)
    random_encounter(p, 0.25)
    outdoor_hazard(p)
    advance_time(p)


# ═══════════════════════════════════════════════════════════════
#  SLEEP, INVENTORY, STATS
# ═══════════════════════════════════════════════════════════════
def action_sleep(p):
    if p["period"] < 2:
        print(c("☀️  It's still early. Sleeping now wastes valuable daylight.", YELLOW))
        if ask("Sleep until the next morning anyway? (y/n): ", ["y", "n"]) == "n":
            return
    print(c("\n😴 You settle down and close your eyes...", BLUE, BOLD))
    remaining = max(1, 4 - p["period"])
    for _ in range(remaining):
        apply_decay(p, 0.6)
    p["period"] = 3
    end_day(p, slept=True)


def eat_food(p):
    if p["food"] <= 0:
        print(c("❌ You have no food!", RED))
    elif p["hunger"] >= 100:
        print(c("You're not hungry.", YELLOW))
    else:
        p["food"] -= 1
        gain = 35 if p["fire_lit"] else 25
        p["hunger"] = clamp(p["hunger"] + gain, 0, 100)
        print(c(f"🍖 You eat some food. Hunger +{gain}"
                f"{' (cooked over the fire!)' if p['fire_lit'] else ''}. ({p['food']} left)", GREEN))


def drink_water(p):
    if p["water"] <= 0:
        print(c("❌ You have no water bottles!", RED))
    elif p["thirst"] >= 100:
        print(c("You're not thirsty.", YELLOW))
    else:
        p["water"] -= 1
        p["thirst"] = clamp(p["thirst"] + 30, 0, 100)
        print(c(f"💧 You drink a bottle of water. Thirst +30. ({p['water']} left)", CYAN))


def use_herbs(p):
    if p["items"]["Medicinal Herbs"] <= 0:
        print(c("❌ You have no medicinal herbs!", RED))
    elif p["health"] >= p["max_health"]:
        print(c("You're already at full health.", YELLOW))
    else:
        p["items"]["Medicinal Herbs"] -= 1
        healed = heal(p, 25)
        print(c(f"🌿 You apply the herbs. Health +{healed}.", GREEN))


def light_fire(p):
    if p["items"]["Campfire"] <= 0:
        print(c("❌ You don't have a campfire! Craft one first.", RED))
    elif p["fire_lit"]:
        print(c("🔥 Your fire is already burning.", YELLOW))
    else:
        p["items"]["Campfire"] -= 1
        p["fire_lit"] = True
        print(c("🔥 You light a campfire! Warmth, safer nights and better meals until morning.", YELLOW, BOLD))


def set_trap(p):
    if p["items"]["Basic Trap"] <= 0:
        print(c("❌ You don't have a trap! Craft one first.", RED))
    else:
        p["items"]["Basic Trap"] -= 1
        p["traps_set"] += 1
        print(c("🪤 You set a trap. Check back in the morning!", GREEN))


def inventory_menu(p):
    while True:
        print()
        title_box("🎒  INVENTORY", YELLOW)
        print(c("SUPPLIES", BOLD))
        print(f"  🍎 Food: {p['food']}   💧 Water Bottles: {p['water']}   🪙 Coins: {p['coins']}")
        print(f"  🪵 Wood: {p['wood']}   🪨 Stone: {p['stone']}   ⛏️ Iron: {p['iron']}   🦌 Hide: {p['hide']}")
        print(c("TOOLS", BOLD))
        print("  " + (", ".join(p["tools"]) if p["tools"] else "(none)"))
        print(c("WEAPONS", BOLD))
        for w in p["weapons"]:
            mark = c(" ◄ equipped", GREEN) if w == p["weapon"] else ""
            print(f"  • {w} (damage {WEAPON_DAMAGE[w]}){mark}")
        print(c("ARMOUR", BOLD))
        if p["armours"]:
            for a in p["armours"]:
                mark = c(" ◄ equipped", GREEN) if a == p["armour"] else ""
                print(f"  • {a} (-{ARMOUR_VALUE[a]} damage){mark}")
        else:
            print("  (none)")
        print(c("SURVIVAL ITEMS", BOLD))
        print("  " + ", ".join(f"{k}: {v}" for k, v in p["items"].items()) +
              f"   🪤 Traps set: {p['traps_set']}")
        print(c("SPECIAL ITEMS", BOLD))
        print("  " + (", ".join("🌟 " + s for s in p["specials"]) if p["specials"] else "(none)"))
        print(f"\n  ❤️ {p['health']}/{p['max_health']}   🍗 {p['hunger']}   💧 {p['thirst']}   ⚡ {p['energy']}")
        print("\n  1. 🍖 Eat food            5. 🪤 Set a trap")
        print("  2. 💧 Drink water         6. ⚔️  Equip weapon")
        print("  3. 🌿 Use medicinal herbs 7. 🛡️  Equip armour")
        print("  4. 🔥 Light campfire      8. 🔍 Inspect an item")
        print("  9. 🔙 Back")
        choice = ask("\n👉 Choose (1-9): ", [str(i) for i in range(1, 10)])
        if choice == "1":
            eat_food(p)
        elif choice == "2":
            drink_water(p)
        elif choice == "3":
            use_herbs(p)
        elif choice == "4":
            light_fire(p)
        elif choice == "5":
            set_trap(p)
        elif choice == "6":
            for i, w in enumerate(p["weapons"], 1):
                print(f"  {i}. {w} (damage {WEAPON_DAMAGE[w]})")
            print("  0. Cancel")
            pick = ask("👉 Equip which weapon? ", [str(i) for i in range(len(p["weapons"]) + 1)])
            if pick != "0":
                p["weapon"] = p["weapons"][int(pick) - 1]
                print(c(f"✅ Equipped {p['weapon']}!", GREEN))
        elif choice == "7":
            if not p["armours"]:
                print(c("You don't have any armour yet.", GREY))
                continue
            for i, a in enumerate(p["armours"], 1):
                print(f"  {i}. {a} (-{ARMOUR_VALUE[a]} damage)")
            print("  0. Cancel")
            pick = ask("👉 Equip which armour? ", [str(i) for i in range(len(p["armours"]) + 1)])
            if pick != "0":
                p["armour"] = p["armours"][int(pick) - 1]
                print(c(f"✅ Equipped {p['armour']}!", GREEN))
        elif choice == "8":
            inspect_item(p)
        else:
            return


def inspect_item(p):
    names = (["Food", "Water Bottles", "Wood", "Stone", "Iron", "Hide"] +
             list(p["tools"]) + list(p["weapons"]) + list(p["armours"]) +
             [k for k, v in p["items"].items() if v > 0] + list(p["specials"]))
    seen = []
    for n in names:
        if n not in seen:
            seen.append(n)
    for i, n in enumerate(seen, 1):
        print(f"  {i}. {n}")
    print("  0. Cancel")
    pick = ask("👉 Inspect which item? ", [str(i) for i in range(len(seen) + 1)])
    if pick == "0":
        return
    n = seen[int(pick) - 1]
    if n in ITEM_INFO:
        info = ITEM_INFO[n]
    elif n in RECIPES:
        info = RECIPES[n]["desc"]
    elif n in WEAPON_DAMAGE:
        info = f"Weapon. Damage {WEAPON_DAMAGE[n]}."
    else:
        info = "A useful survival item."
    print(c(f"🔍 {n}: {info}", CYAN))


def show_stats_screen(p):
    print()
    title_box("📊  PLAYER STATISTICS & ACHIEVEMENTS", MAGENTA)
    d = diff(p)
    print(f"  👤 {p['name']}   Mode: {d['name']}")
    print(f"  📅 Day: {p['day']}   ⭐ Level: {p['level']}   XP: {p['xp']}/{xp_needed(p)}")
    print(f"  🌙 Nights survived: {p['nights']}   🏕️ Shelter level: {p['shelter']}")
    print(f"  🐾 Animals defeated: {p['animals_defeated']}   🐻 Bears: {p['bears_defeated']}")
    print(f"  🔨 Items crafted: {p['items_crafted']}   📦 Resources collected: {p['res_collected']}")
    print(f"  🎣 Fish caught: {p['fish_caught']}   💰 Treasures: {p['treasures']}")
    print(f"  🗺️  Biomes visited: {', '.join(p['visited'])}")
    print(f"  🗝️  Hidden locations: {', '.join(p['hidden']) if p['hidden'] else 'none yet'}")
    print(c("\n  🏆 ACHIEVEMENTS", BOLD))
    for aid, name, desc, _ in ACHIEVEMENTS:
        if aid in p["achievements"]:
            print(c(f"   ✅ {name} — {desc}", GREEN))
        else:
            print(c(f"   🔒 {name} — {desc}", GREY))


def check_achievements(p):
    for aid, name, desc, test in ACHIEVEMENTS:
        if aid not in p["achievements"] and test(p):
            p["achievements"].append(aid)
            print(c(f"\n🏆 ACHIEVEMENT UNLOCKED: {name} — {desc}", MAGENTA, BOLD))


# ═══════════════════════════════════════════════════════════════
#  SAVE / LOAD / LEADERBOARD
# ═══════════════════════════════════════════════════════════════
def save_game(p):
    try:
        p["need_start"] = False
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(p, f, indent=2)
        print(c("💾 Game saved successfully!", GREEN, BOLD))
    except OSError:
        print(c("❌ Could not save the game (file error).", RED))


def load_game():
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return None
        mode = data.get("mode", "2")
        if mode not in DIFFS:
            mode = "2"
        p = new_player(str(data.get("name", "Survivor"))[:12], mode)
        for key in p:
            if key in data:
                p[key] = data[key]
        p["items"] = {k: int(data.get("items", {}).get(k, 0)) if isinstance(data.get("items"), dict) else 0
                      for k in p["items"]}
        # sanity checks so a damaged save cannot crash the game
        p["weapons"] = [w for w in p["weapons"] if w in WEAPON_DAMAGE]
        if "Fists" not in p["weapons"]:
            p["weapons"].insert(0, "Fists")
        if p["weapon"] not in p["weapons"]:
            p["weapon"] = "Fists"
        p["armours"] = [a for a in p["armours"] if a in ARMOUR_VALUE]
        if p["armour"] not in p["armours"]:
            p["armour"] = None
        p["tools"] = [t for t in p["tools"] if t in RECIPES]
        p["specials"] = [s for s in p["specials"] if s in LEGENDARY]
        if p["biome"] not in BIOMES:
            p["biome"] = "Forest"
        if p["weather"] not in WEATHER:
            p["weather"] = "Sunny"
        p["visited"] = [v for v in p["visited"] if v in BIOMES] or ["Forest"]
        p["shelter"] = clamp(int(p["shelter"]), 0, 4)
        p["period"] = clamp(int(p["period"]), 0, 3)
        p["day"] = max(1, int(p["day"]))
        p["max_health"] = max(1, int(p["max_health"]))
        p["health"] = clamp(int(p["health"]), 1, p["max_health"])
        for stat in ("hunger", "thirst", "energy"):
            p[stat] = clamp(int(p[stat]), 0, 100)
        for key in ("wood", "stone", "iron", "hide", "food", "water", "coins"):
            p[key] = max(0, int(p[key]))
        p["need_start"] = False
        return p
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return None


def calc_score(p):
    score = (p["day"] - 1) * 100 + p["animals_defeated"] * 15 + p["items_crafted"] * 5
    score += p["level"] * 25 + p["shelter"] * 50 + p["res_collected"] // 4
    if p.get("rescued"):
        score += 500
    return score


def record_score(p, result):
    entry = {"name": p["name"], "score": calc_score(p), "days": p["day"] - 1,
             "mode": diff(p)["name"], "result": result}
    try:
        try:
            with open(BOARD_FILE, "r", encoding="utf-8") as f:
                board = json.load(f)
            if not isinstance(board, list):
                board = []
        except (OSError, ValueError):
            board = []
        board.append(entry)
        board = sorted((e for e in board if isinstance(e, dict) and "score" in e),
                       key=lambda e: e["score"], reverse=True)[:10]
        with open(BOARD_FILE, "w", encoding="utf-8") as f:
            json.dump(board, f, indent=2)
    except OSError:
        pass
    return entry["score"]


def show_leaderboard():
    print()
    title_box("🏆  LEADERBOARD — TOP SURVIVORS", YELLOW)
    try:
        with open(BOARD_FILE, "r", encoding="utf-8") as f:
            board = json.load(f)
        board = [e for e in board if isinstance(e, dict)]
    except (OSError, ValueError):
        board = []
    if not board:
        print(c("  No scores yet. Be the first to survive!", GREY))
    for i, e in enumerate(board[:10], 1):
        medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(i, "  ")
        print(f"  {medal} {i:>2}. {str(e.get('name', '?')):<12} "
              f"{c(str(e.get('score', 0)).rjust(6), YELLOW)} pts  "
              f"{e.get('days', 0)} days  {e.get('mode', '?')}  {e.get('result', '')}")
    pause()


# ═══════════════════════════════════════════════════════════════
#  SCREENS & MAIN LOOP
# ═══════════════════════════════════════════════════════════════
def title_screen():
    print()
    print(c(TITLE_ART, GREEN))
    line("═", GREEN)
    print(c("🌲  S U R V I V A L :   T H E   W I L D E R N E S S  🌲".center(58), YELLOW, BOLD))
    print(c('"One person. One forest. One mission. SURVIVE."'.center(60), GREY))
    line("═", GREEN)
    print("  1. 🏕️  Start New Game")
    print("  2. 📖 How to Play")
    print("  3. 🚪 Exit")
    print("  4. 💾 Load Saved Game")
    print("  5. 🏆 Leaderboard")


def how_to_play():
    print()
    title_box("📖  HOW TO PLAY", CYAN)
    print("""  You are stranded in the wilderness. Survive until rescue arrives
  (or as long as you can in Endless mode)!

  📅 DAYS      Each day has Morning, Afternoon, Evening and Night.
               Most actions take one time period. Crafting and the
               inventory are free (crafting costs a little energy).
  🍗 NEEDS     Hunger and thirst drop over time. If they run out, or
               you get too tired, your health drains. Eat and drink
               from your Inventory!
  🌙 NIGHT     Sleep at night! Staying awake is dangerous and
               leaves you exhausted. A good shelter makes nights
               safer, restores more energy and heals you.
  🌦️  WEATHER   Rain helps with water. Storms wreck weak shelters.
               Extreme cold hurts unless you have shelter, fire or
               a fur coat. Fog makes exploring more dangerous.
  🏹 HUNTING   Fight animals for food and hides. Craft better weapons
               and armour to take on wolves and bears.
  🔨 CRAFTING  Gather wood, stone, iron and hide to craft tools,
               weapons, armour and survival items. New recipes,
               areas and shelters unlock as the days go by.
  🗺️  EXPLORE   Find campsites, caves, treasure, rivers, hidden
               locations, traders and legendary items. Beware of
               dangerous animals!
  💾 SAVING    Use option 13 in the daily menu to save your game.

  💡 TIP: Craft an axe and spear on day 1, build a shelter early,
  and always keep some food and water in reserve!""")
    pause()


def setup_new_game():
    print()
    title_box("🧍  NEW SURVIVOR", GREEN)
    raw = input(c("Enter your name (or press Enter for 'Survivor'): ", BOLD))
    name = "".join(ch for ch in raw if ch.isprintable()).strip()[:12] or "Survivor"
    print(c("\nChoose your difficulty:", BOLD))
    for key, d in DIFFS.items():
        col = {"1": GREEN, "2": YELLOW, "3": RED, "4": MAGENTA}[key]
        print(f"  {key}. {c(d['name'], col, BOLD):<18} {c(d['desc'], GREY)}")
    mode = ask("\n👉 Choose (1-4): ", ["1", "2", "3", "4"])
    return new_player(name, mode)


def game_over(p):
    cause = p["cause"] or "illness"
    score = record_score(p, "Died")
    print()
    line("█", RED)
    print(c("💀  G A M E   O V E R  💀".center(58), RED, BOLD))
    line("█", RED)
    print(c(DEATH_TEXT.get(cause, "The wilderness claimed another soul."), GREY))
    print(c(f"Cause of death: {cause}", RED))
    print(f"\n  📅 Total days survived:     {c(max(0, p['day'] - 1), YELLOW)}")
    print(f"  🐾 Animals defeated:        {c(p['animals_defeated'], YELLOW)}")
    print(f"  🔨 Items crafted:           {c(p['items_crafted'], YELLOW)}")
    print(f"  🏕️  Shelter level:           {c(p['shelter'], YELLOW)} ({SHELTERS[p['shelter']]['name']})")
    print(f"  ❤️  Final health:            {c(p['health'], YELLOW)}")
    print(f"  📦 Total resources collected: {c(p['res_collected'], YELLOW)}")
    print(f"  🏆 Final score:             {c(score, YELLOW)}")
    print("\n  1. 🔄 Restart (new game)")
    print("  2. 🚪 Exit game")
    return ask("\n👉 Choose (1-2): ", ["1", "2"])


def victory_screen(p):
    check_achievements(p)
    score = record_score(p, "Rescued")
    print()
    line("█", GREEN)
    print(c("🚁  R E S C U E D !  🚁".center(58), GREEN, BOLD))
    line("█", GREEN)
    print(c("\nA helicopter thunders over the trees! Rescuers spot your signal fire.", CYAN))
    print(c(f"After {p['goal']} days in the wilderness, YOU SURVIVED! 🎉", GREEN, BOLD))
    print(f"\n  📅 Days survived:    {c(p['goal'], YELLOW)}")
    print(f"  🐾 Animals defeated: {c(p['animals_defeated'], YELLOW)}")
    print(f"  🔨 Items crafted:    {c(p['items_crafted'], YELLOW)}")
    print(f"  🏕️  Shelter:          {c(SHELTERS[p['shelter']]['name'], YELLOW)}")
    print(f"  ⭐ Level:            {c(p['level'], YELLOW)}")
    print(f"  🏆 Final score:      {c(score, YELLOW)}")
    print("\n  1. ♾️  Keep surviving in Endless mode")
    print("  2. 🏠 Return to title screen")
    return ask("\n👉 Choose (1-2): ", ["1", "2"])


def daily_menu(p):
    b = BIOMES[p["biome"]]
    print(c("\nWhat will you do?", BOLD))
    print(f"   1. 🧭 Explore the {p['biome'].lower()} {b['emoji']}")
    print("   2. 🪵 Collect wood")
    print("   3. 🪨 Collect stone")
    print("   4. 🏹 Hunt animals")
    print("   5. 💧 Find water")
    print("   6. 🍎 Search for food")
    print("   7. 🔨 Craft items")
    print("   8. 🏕️  Build or upgrade shelter")
    print("   9. 🎒 Check inventory")
    print("  10. 😴 Sleep")
    print("  11. 🗺️  Travel to another biome")
    print("  12. 📊 Statistics & achievements")
    print("  13. 💾 Save game")
    print("  14. 🏠 Quit to title screen")
    return ask("\n👉 Choose an action (1-14): ", [str(i) for i in range(1, 15)])


def game_loop(p):
    actions = {"1": action_explore, "2": action_collect_wood, "3": action_collect_stone,
               "4": action_hunt, "5": action_water, "6": action_food,
               "7": action_craft, "8": action_shelter, "9": inventory_menu,
               "10": action_sleep, "11": action_travel}
    while True:
        show_status(p)
        choice = daily_menu(p)
        if choice in actions:
            actions[choice](p)
        elif choice == "12":
            show_stats_screen(p)
        elif choice == "13":
            save_game(p)
        else:
            if ask("Quit to the title screen? Unsaved progress will be lost. (y/n): ",
                   ["y", "n"]) == "y":
                raise QuitToTitle()
        check_achievements(p)


def play(p):
    """Run a game. Returns 'exit' if the whole program should close."""
    while True:
        try:
            if p["need_start"]:
                p["need_start"] = False
                start_day(p, first=True)
            game_loop(p)
        except PlayerDied:
            if game_over(p) == "1":
                p = setup_new_game()
                continue
            return "exit"
        except Rescued:
            if victory_screen(p) == "1":
                p["goal"] = None
                p["mode"] = "4"
                p["need_start"] = False
                # begin the next day inside the loop so any danger is handled
                try:
                    start_day(p)
                except PlayerDied:
                    if game_over(p) == "1":
                        p = setup_new_game()
                        continue
                    return "exit"
                continue
            return None
        except QuitToTitle:
            return None


def main():
    while True:
        title_screen()
        choice = ask("\n👉 Choose an option (1-5): ", ["1", "2", "3", "4", "5"])
        if choice == "1":
            if play(setup_new_game()) == "exit":
                break
        elif choice == "2":
            how_to_play()
        elif choice == "4":
            p = load_game()
            if p is None:
                print(c("❌ No valid saved game found. Start a new game first!", RED))
                continue
            print(c("💾 Game loaded!", GREEN, BOLD))
            if play(p) == "exit":
                break
        elif choice == "5":
            show_leaderboard()
        else:
            break
    print(c("\n👋 Thanks for playing SURVIVAL: THE WILDERNESS! Stay safe out there.\n", CYAN, BOLD))


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print(c("\n\n👋 Game interrupted. Stay safe out there, survivor!\n", YELLOW))
