#!/usr/bin/env python3
"""
⚔️  DUNGEON ESCAPE  ⚔️
"Only the strongest survive."

A complete turn-based terminal RPG. Pure Python, no external libraries.
Run it with:  python dungeon_escape.py
"""

import json
import os
import random
import time

os.system("")  # makes ANSI colours work on Windows terminals (harmless elsewhere)

# ═══════════════════════════════════════════════════════════════
#  COLOURS & SMALL HELPERS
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

SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "dungeon_escape_save.json")

POTION_HEAL = 40


class PlayerDied(Exception):
    """Raised when the player's health reaches zero."""


class QuitToTitle(Exception):
    """Raised when the player leaves the current game from the pause menu."""


def c(text, *styles):
    return "".join(styles) + str(text) + RESET


def line(char="─", col=GREY, width=58):
    print(c(char * width, col))


def title_box(text, col=CYAN):
    line("═", col)
    print(c(text.center(58), col, BOLD))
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


# ═══════════════════════════════════════════════════════════════
#  GAME DATA
# ═══════════════════════════════════════════════════════════════
WEAPONS = {
    "Wooden Sword": {"damage": 5, "price": 0, "tier": 0, "legendary": False},
    "Iron Sword": {"damage": 12, "price": 50, "tier": 1, "legendary": False},
    "Steel Sword": {"damage": 20, "price": 120, "tier": 2, "legendary": False},
    "Fire Blade": {"damage": 30, "price": 220, "tier": 3, "legendary": False},
    "Dragon Slayer": {"damage": 45, "price": 400, "tier": 4, "legendary": True},
    "Void Reaver": {"damage": 60, "price": 0, "tier": 5, "legendary": True},
}

ARMOURS = {
    "Leather Armour": {"reduction": 3, "price": 40, "tier": 1},
    "Iron Armour": {"reduction": 6, "price": 100, "tier": 2},
    "Steel Armour": {"reduction": 10, "price": 200, "tier": 3},
    "Dragon Armour": {"reduction": 15, "price": 350, "tier": 4},
}

RELICS = {
    "Amulet of Life": "+20 maximum health",
    "Ring of Fury": "+15% critical hit chance",
    "Phoenix Feather": "revives you once if you would die",
    "Lucky Coin": "+25% coins from battles",
}


def _enemy(tier, emoji, hp, atk, xp, coins, special, special_name):
    return {"tier": tier, "emoji": emoji, "hp": hp, "atk": atk, "xp": xp,
            "coins": coins, "special": special, "special_name": special_name}


ENEMIES = {
    # EASY
    "Goblin": _enemy("easy", "👺", 30, 7, 25, 14, "steal", "Pickpocket"),
    "Giant Rat": _enemy("easy", "🐀", 26, 6, 22, 9, "poison", "Plague Bite"),
    "Skeleton": _enemy("easy", "💀", 36, 8, 28, 15, "double", "Bone Flurry"),
    # MEDIUM
    "Orc Warrior": _enemy("medium", "👹", 62, 12, 45, 28, "stun", "Skull Crusher"),
    "Dark Knight": _enemy("medium", "🗡️", 70, 13, 50, 32, "drain", "Soul Cleave"),
    "Poison Spider": _enemy("medium", "🕷️", 52, 11, 42, 24, "poison", "Venom Fang"),
    # HARD
    "Shadow Beast": _enemy("hard", "🐺", 95, 17, 70, 48, "drain", "Life Leech"),
    "Fire Demon": _enemy("hard", "😈", 100, 18, 75, 52, "burn", "Hellfire"),
    "Ice Monster": _enemy("hard", "🧊", 110, 16, 72, 50, "stun", "Flash Freeze"),
}

ENEMY_BY_TIER = {}
for _name, _stats in ENEMIES.items():
    ENEMY_BY_TIER.setdefault(_stats["tier"], []).append(_name)

# Which enemy tiers can appear on each dungeon level (0-4)
ENEMY_POOLS = {
    0: ["easy"],
    1: ["easy", "medium"],
    2: ["medium"],
    3: ["medium", "hard"],
    4: ["hard"],
}

SKULL_ART = r"""
        _______
      /         \
     |  O     O  |
     |     ^     |
      \  \___/  /
       \_|||||_/
"""

DRAGON_ART = r"""
        /\                 /\
       /  \_______________/  \
      /   (@)         (@)    \
      \         /\/\         /
       \_______/    \_______/
          |  VVVVVVVVVV  |
           \_^^^^^^^^^^_/
"""

BOSSES = [
    {"name": "Giant Skeleton", "emoji": "💀", "hp": 100, "atk": 11, "xp": 150,
     "coins": 100, "special": "poison", "special_name": "Cursed Bone Spear",
     "art": SKULL_ART,
     "intro": "Bones rattle across the floor and rise into a towering skeleton!",
     "defeat": "The Giant Skeleton collapses into a harmless pile of bones."},
    {"name": "Orc Warlord", "emoji": "👹", "hp": 180, "atk": 16, "xp": 250,
     "coins": 150, "special": "double", "special_name": "Berserk Rampage",
     "art": SKULL_ART,
     "intro": "The Orc Warlord slams his axe into the ground and ROARS at you!",
     "defeat": "The Orc Warlord crashes down. His war drums fall silent."},
    {"name": "Frost Titan", "emoji": "🥶", "hp": 260, "atk": 20, "xp": 350,
     "coins": 200, "special": "stun", "special_name": "Glacial Slam",
     "art": SKULL_ART,
     "intro": "The glacier cracks open. A Frost Titan rises, breathing freezing mist!",
     "defeat": "The Frost Titan shatters into a thousand shards of ice."},
    {"name": "Demon King", "emoji": "👿", "hp": 360, "atk": 26, "xp": 500,
     "coins": 300, "special": "drain", "special_name": "Soul Siphon",
     "art": SKULL_ART,
     "intro": "Flames roar as the Demon King steps from his throne. 'KNEEL, MORTAL!'",
     "defeat": "The Demon King screams as his throne burns to ash."},
    {"name": "Ancient Dragon", "emoji": "🐉", "hp": 520, "atk": 32, "xp": 800,
     "coins": 500, "special": "burn", "special_name": "Dragon's Breath",
     "art": DRAGON_ART,
     "intro": "The mountain shakes. The Ancient Dragon unfurls its wings and ROARS!",
     "defeat": "The Ancient Dragon lets out a final roar and crashes to the ground."},
]

DUNGEON = [
    {"name": "The Forgotten Cellars", "boss_room": "Throne of Bones",
     "rooms": ["Dark Entrance", "Goblin Cave", "Rat Tunnels", "Poison Chamber"],
     "intro": "Cold stone, dripping water and the smell of decay..."},
    {"name": "The Catacombs", "boss_room": "Warlord's Arena",
     "rooms": ["Skeleton Hall", "Forgotten Library", "Spider Nest", "Whispering Crypt"],
     "intro": "Ancient tombs line the walls. Something whispers your name..."},
    {"name": "The Frozen Depths", "boss_room": "Titan's Glacier",
     "rooms": ["Ice Cavern", "Frozen Armoury", "Crystal Hall", "Treasure Chamber"],
     "intro": "Your breath turns to mist. Ice glitters like a thousand eyes..."},
    {"name": "The Burning Pits", "boss_room": "Hellfire Throne",
     "rooms": ["Lava Room", "Ashen Bridge", "Demon Forge", "Obsidian Hall"],
     "intro": "The air shimmers with heat. Far below, lava bubbles and roars..."},
    {"name": "Dragon's Domain", "boss_room": "Dragon's Lair",
     "rooms": ["Hall of Ruins", "Bone Garden", "Dragon's Treasury", "The Last Gate"],
     "intro": "Mountains of gold glitter in the dark. The end is near..."},
]

ROOM_DESCRIPTIONS = {
    "Dark Entrance": "A crumbling archway. Torches flicker and die behind you.",
    "Goblin Cave": "Gnawed bones and stolen trinkets litter the damp cave floor.",
    "Rat Tunnels": "Narrow, slimy tunnels echo with squeaking and scratching.",
    "Poison Chamber": "Green mist hangs in the air. The walls are stained with toxin.",
    "Throne of Bones": "A throne built from skulls looms in the centre of the hall.",
    "Skeleton Hall": "Rows of empty armour stand guard along the long hall.",
    "Forgotten Library": "Dusty shelves of rotting books. Some pages glow faintly.",
    "Spider Nest": "Thick webs cover everything. Something skitters above you.",
    "Whispering Crypt": "Stone coffins line the walls. The whispers get louder...",
    "Warlord's Arena": "A bloodstained arena. Chains and broken weapons litter the sand.",
    "Ice Cavern": "Blue ice walls reflect your torchlight in eerie patterns.",
    "Frozen Armoury": "Weapons frozen in blocks of ice. Some look almost usable.",
    "Crystal Hall": "Giant crystals hum with a strange cold energy.",
    "Treasure Chamber": "Glittering coins spill from cracked urns. Is it a trap?",
    "Titan's Glacier": "A vast frozen cavern. The ice trembles beneath your feet.",
    "Lava Room": "Rivers of molten rock light the room a burning orange.",
    "Ashen Bridge": "A narrow stone bridge crosses a sea of fire.",
    "Demon Forge": "Giant anvils and hellish furnaces still glow red-hot.",
    "Obsidian Hall": "Black glass walls reflect your every move. You feel watched.",
    "Hellfire Throne": "A throne of fire. The air itself seems to burn.",
    "Hall of Ruins": "Collapsed pillars and shattered statues of forgotten kings.",
    "Bone Garden": "A garden where the plants grow out of ancient bones.",
    "Dragon's Treasury": "Gold and jewels pile up to the ceiling. Dragon claw marks are everywhere.",
    "The Last Gate": "A massive gate carved with dragon scales. Freedom is close.",
    "Dragon's Lair": "A colossal cavern lit by gold and lava. The Dragon awaits.",
}

NOTHING_MESSAGES = [
    "The room is eerily quiet. Nothing happens.",
    "You search the room but find only dust and cobwebs.",
    "A cold draft passes by. Nothing else stirs.",
    "You hear distant growls, but nothing comes for you... yet.",
    "Water drips from the ceiling. The room is empty.",
]

DEATH_MESSAGES = [
    "Your torch flickers out. The dungeon claims another soul...",
    "Darkness swallows you. Nobody will hear your final scream.",
    "Your adventure ends here, among the bones of the fallen.",
]

# ═══════════════════════════════════════════════════════════════
#  PLAYER
# ═══════════════════════════════════════════════════════════════
LAST_TICK = time.time()


def new_player():
    global LAST_TICK
    LAST_TICK = time.time()
    return {
        "health": 100, "max_health": 100,
        "weapon": "Wooden Sword", "armour": None,
        "coins": 50, "potions": 2,
        "level": 1, "xp": 0, "strength": 5,
        "weapons": ["Wooden Sword"], "armours": [], "relics": [],
        "enemies_defeated": 0, "bosses_defeated": 0, "coins_collected": 0,
        "chests": 0, "secrets": 0, "rooms_explored": 0, "fled": 0,
        "dungeon": 0, "room": 0, "merchant_seen": False,
        "play_seconds": 0.0,
    }


def tick(p):
    """Update the total play time."""
    global LAST_TICK
    now = time.time()
    p["play_seconds"] += now - LAST_TICK
    LAST_TICK = now


def format_time(seconds):
    seconds = int(seconds)
    return f"{seconds // 60}m {seconds % 60:02d}s"


def weapon_damage(p):
    return WEAPONS[p["weapon"]]["damage"]


def armour_reduction(p):
    return ARMOURS[p["armour"]]["reduction"] if p["armour"] else 0


def crit_chance(p):
    return 0.10 + (0.15 if "Ring of Fury" in p["relics"] else 0.0)


def xp_needed(p):
    return 50 + 50 * p["level"]


def add_coins(p, amount):
    amount = max(0, int(amount))
    p["coins"] += amount
    p["coins_collected"] += amount
    return amount


def health_bar(current, maximum, width=20):
    maximum = max(1, maximum)
    current = max(0, min(current, maximum))
    filled = int(width * current / maximum)
    ratio = current / maximum
    col = GREEN if ratio > 0.5 else YELLOW if ratio > 0.25 else RED
    return c("█" * filled, col) + c("░" * (width - filled), GREY)


def show_stats(p):
    print(c("╔════════════════ 🧑 YOUR STATS ════════════════╗", CYAN))
    print(f"  ❤️  Health: {p['health']}/{p['max_health']}  {health_bar(p['health'], p['max_health'])}")
    print(f"  ⚔️  Weapon: {p['weapon']} (+{weapon_damage(p)} damage)")
    print(f"  🛡️  Armour: {p['armour'] or 'None'}"
          f"{' (-' + str(armour_reduction(p)) + ' damage taken)' if p['armour'] else ''}")
    print(f"  💰 Coins:  {p['coins']}")
    print(f"  🧪 Potions: {p['potions']}")
    print(f"  ⭐ Level:  {p['level']}   XP: {p['xp']}/{xp_needed(p)}")
    print(c("╚═══════════════════════════════════════════════╝", CYAN))


def show_detailed_stats(p):
    tick(p)
    title_box("📊  DETAILED PLAYER STATISTICS", MAGENTA)
    show_stats(p)
    total_attack = weapon_damage(p) + p["strength"]
    print(f"  💪 Strength: {p['strength']}   🗡️ Base attack: {total_attack}")
    print(f"  🎯 Critical hit chance: {int(crit_chance(p) * 100)}%")
    print(f"  📍 Location: {DUNGEON[p['dungeon']]['name']} (Level {p['dungeon'] + 1}/5)")
    print(f"  ☠️  Enemies defeated: {p['enemies_defeated']}   👑 Bosses: {p['bosses_defeated']}")
    print(f"  💎 Total coins collected: {p['coins_collected']}")
    print(f"  🎁 Chests opened: {p['chests']}   🚪 Secret rooms: {p['secrets']}")
    print(f"  🏃 Times fled: {p['fled']}   🧭 Rooms explored: {p['rooms_explored']}")
    print(f"  ⏱️  Time played: {format_time(p['play_seconds'])}")
    if p["relics"]:
        print(f"  🔮 Relics: {', '.join(p['relics'])}")


def gain_xp(p, amount):
    p["xp"] += amount
    print(c(f"✨ +{amount} XP", YELLOW))
    while p["xp"] >= xp_needed(p):
        p["xp"] -= xp_needed(p)
        p["level"] += 1
        p["max_health"] += 15
        p["strength"] += 2
        p["health"] = min(p["max_health"], p["health"] + 30)
        print()
        line("★", YELLOW)
        print(c(f"🎊 LEVEL UP! You are now level {p['level']}! 🎊".center(56), YELLOW, BOLD))
        print(c("   ❤️ +15 max health   💪 +2 strength   💚 +30 health restored", GREEN))
        line("★", YELLOW)


def hurt_player(p, amount):
    """Damage the player. Health never drops below zero."""
    amount = max(0, int(amount))
    p["health"] = max(0, p["health"] - amount)
    if p["health"] <= 0:
        if "Phoenix Feather" in p["relics"]:
            p["relics"].remove("Phoenix Feather")
            p["health"] = max(1, p["max_health"] // 2)
            print(c("\n🔥🪶 The PHOENIX FEATHER blazes with light and pulls you back from death!", YELLOW, BOLD))
            print(c(f"   You are revived with {p['health']} health!", GREEN))
        else:
            raise PlayerDied()
    return amount


def heal_player(p, amount):
    before = p["health"]
    p["health"] = min(p["max_health"], p["health"] + amount)
    return p["health"] - before


def use_potion(p, in_combat=False):
    """Returns True if a potion was actually used."""
    if p["potions"] <= 0:
        print(c("❌ You have no potions left!", RED))
        return False
    if p["health"] >= p["max_health"]:
        print(c("💚 You're already at full health!", GREEN))
        return False
    p["potions"] -= 1
    healed = heal_player(p, POTION_HEAL)
    print(c(f"🧪 You drink a potion and recover {healed} health! "
            f"({p['potions']} left)", GREEN))
    return True


# ═══════════════════════════════════════════════════════════════
#  ITEMS
# ═══════════════════════════════════════════════════════════════
def weapon_label(name):
    w = WEAPONS[name]
    tag = " 🌟LEGENDARY" if w["legendary"] else ""
    return f"{name} (+{w['damage']} damage){tag}"


def give_weapon(p, name):
    w = WEAPONS[name]
    col = MAGENTA if w["legendary"] else YELLOW
    if name in p["weapons"]:
        value = max(15, w["price"] // 2)
        add_coins(p, value)
        print(c(f"You already own {name}. You sell the spare for {value} coins.", GREY))
        return
    p["weapons"].append(name)
    print(c(f"⚔️  You obtained: {weapon_label(name)}!", col, BOLD))
    if w["damage"] > weapon_damage(p):
        p["weapon"] = name
        print(c(f"   Equipped {name} automatically (it's stronger!).", GREEN))


def give_armour(p, name):
    a = ARMOURS[name]
    if name in p["armours"]:
        value = max(15, a["price"] // 2)
        add_coins(p, value)
        print(c(f"You already own {name}. You sell the spare for {value} coins.", GREY))
        return
    p["armours"].append(name)
    print(c(f"🛡️  You obtained: {name} (-{a['reduction']} damage taken)!", YELLOW, BOLD))
    if a["reduction"] > armour_reduction(p):
        p["armour"] = name
        print(c(f"   Equipped {name} automatically (it's stronger!).", GREEN))


def give_relic(p, name):
    if name in p["relics"]:
        add_coins(p, 60)
        print(c(f"You already have the {name}. You sell the duplicate for 60 coins.", GREY))
        return
    p["relics"].append(name)
    print(c(f"🔮 RARE MAGICAL ITEM: {name} — {RELICS[name]}!", MAGENTA, BOLD))
    if name == "Amulet of Life":
        p["max_health"] += 20
        p["health"] += 20


def random_weapon_reward(p):
    dungeon = p["dungeon"]
    if dungeon >= 3 and random.random() < 0.12:
        return "Dragon Slayer"
    top = min(dungeon + 1, 3)
    pool = [n for n, w in WEAPONS.items() if 1 <= w["tier"] <= top]
    return random.choice(pool)


def random_armour_reward(p):
    dungeon = p["dungeon"]
    if dungeon >= 3 and random.random() < 0.15:
        return "Dragon Armour"
    top = min(dungeon + 1, 3)
    pool = [n for n, a in ARMOURS.items() if a["tier"] <= top]
    return random.choice(pool)


def random_relic_reward():
    return random.choice(list(RELICS))


def give_gear_loot(p):
    if random.random() < 0.5:
        give_weapon(p, random_weapon_reward(p))
    else:
        give_armour(p, random_armour_reward(p))


# ═══════════════════════════════════════════════════════════════
#  ENEMIES & COMBAT
# ═══════════════════════════════════════════════════════════════
def make_enemy(name, dungeon):
    base = ENEMIES[name]
    hp_mult = 1 + 0.25 * dungeon
    atk_mult = 1 + 0.15 * dungeon
    reward_mult = 1 + 0.20 * dungeon
    hp = int(base["hp"] * hp_mult)
    return {
        "name": name, "emoji": base["emoji"], "hp": hp, "cur": hp,
        "atk": int(base["atk"] * atk_mult),
        "xp": int(base["xp"] * reward_mult), "coins": int(base["coins"] * reward_mult),
        "special": base["special"], "special_name": base["special_name"],
        "boss": False, "art": "", "intro": "", "defeat": "",
    }


def make_boss(dungeon):
    b = BOSSES[dungeon]
    return {
        "name": b["name"], "emoji": b["emoji"], "hp": b["hp"], "cur": b["hp"],
        "atk": b["atk"], "xp": b["xp"], "coins": b["coins"],
        "special": b["special"], "special_name": b["special_name"],
        "boss": True, "art": b["art"], "intro": b["intro"], "defeat": b["defeat"],
    }


def pick_enemy_name(dungeon, force_tier=None):
    tier = force_tier or random.choice(ENEMY_POOLS[dungeon])
    return random.choice(ENEMY_BY_TIER[tier])


def show_battle(p, e):
    line("─", RED)
    print(f"{e['emoji']} {c(e['name'].upper(), RED, BOLD)}   "
          f"❤️ {e['cur']}/{e['hp']} {health_bar(e['cur'], e['hp'])}   ⚔️ Attack: {e['atk']}")
    print(f"🧑 {c('YOU', GREEN, BOLD)}{' ' * (len(e['name']) - 1)}   "
          f"❤️ {p['health']}/{p['max_health']} {health_bar(p['health'], p['max_health'])}   "
          f"🛡️ -{armour_reduction(p)}")
    line("─", RED)


def player_attack_damage(p, multiplier=1.0):
    base = weapon_damage(p) + p["strength"]
    dmg = int(base * multiplier * random.uniform(0.85, 1.15))
    crit = random.random() < crit_chance(p)
    if crit:
        dmg *= 2
    return max(1, dmg), crit


def enemy_hit(p, e, multiplier=1.0):
    raw = e["atk"] * multiplier * random.uniform(0.85, 1.15)
    return max(1, int(raw) - armour_reduction(p))


def enemy_turn(p, e, defending):
    """The enemy attacks. Returns True if the player is stunned next turn."""
    stunned = False
    chance = 0.35 if e["boss"] else 0.22
    code = e["special"] if random.random() < chance else None

    if code:
        print(c(f"✨ {e['name']} uses {e['special_name'].upper()}!", MAGENTA, BOLD))

    base = 0
    true_damage = 0
    if code == "double":
        base = enemy_hit(p, e, 0.7) + enemy_hit(p, e, 0.7)
    elif code == "poison":
        base = enemy_hit(p, e)
        true_damage = max(3, int(e["atk"] * 0.4))
    elif code == "burn":
        base = enemy_hit(p, e, 0.8)
        true_damage = int(e["atk"] * 0.5)
    else:
        base = enemy_hit(p, e)

    total = base + true_damage
    if defending:
        total = max(1, (total + 1) // 2)
        print(c("🛡️  You brace yourself and block part of the blow!", BLUE))

    dealt = hurt_player(p, total)
    print(c(f"💥 {e['name']} hits you for {dealt} damage!", RED))

    if code == "poison":
        print(c("   ☠️ Poison seeps into your wounds!", GREEN))
    elif code == "burn":
        print(c("   🔥 Flames scorch you!", YELLOW))
    elif code == "steal":
        stolen = min(p["coins"], random.randint(5, 12) + 3 * 1)
        if stolen > 0:
            p["coins"] -= stolen
            print(c(f"   🪙 It snatches {stolen} of your coins!", YELLOW))
    elif code == "drain":
        heal = max(1, dealt // 2)
        e["cur"] = min(e["hp"], e["cur"] + heal)
        print(c(f"   🩸 {e['name']} drains your life and heals {heal} health!", MAGENTA))
    elif code == "stun":
        stunned = True
        print(c("   💫 You are STUNNED and will miss your next turn!", YELLOW))
    return stunned


def victory_rewards(p, e):
    coins = int(e["coins"] * random.uniform(0.85, 1.15))
    if "Lucky Coin" in p["relics"]:
        coins = int(coins * 1.25)
    add_coins(p, coins)
    p["enemies_defeated"] += 1
    if e["boss"]:
        p["bosses_defeated"] += 1
    print(c(f"💰 +{coins} coins", YELLOW))
    gain_xp(p, e["xp"])

    if e["boss"]:
        print(c("\n🎁 The boss dropped a treasure!", MAGENTA, BOLD))
        give_gear_loot(p)
        p["potions"] += 1
        print(c("🧪 You also found a health potion!", GREEN))
    else:
        roll = random.random()
        if roll < 0.12:
            p["potions"] += 1
            print(c("🧪 Loot: the enemy dropped a health potion!", GREEN))
        elif roll < 0.22:
            bonus = random.randint(10, 30)
            add_coins(p, bonus)
            print(c(f"🪙 Loot: you found a pouch with {bonus} extra coins!", YELLOW))
        elif roll < 0.30:
            print(c("🎁 Loot: the enemy dropped some gear!", MAGENTA))
            give_gear_loot(p)


def combat(p, e, can_run=True):
    """Turn-based fight. Returns 'win' or 'fled'. Raises PlayerDied on death."""
    title_box(f"⚔️  BATTLE: {e['emoji']} {e['name'].upper()} ⚔️", RED)
    stunned = False

    while True:
        show_battle(p, e)
        defending = False

        if stunned:
            print(c("💫 You are stunned and cannot act this turn!", YELLOW))
            stunned = False
        else:
            print("  1. ⚔️  Attack")
            print("  2. 💥 Heavy Attack  (stronger, but may miss)")
            print("  3. 🛡️  Defend       (take half damage this turn)")
            print(f"  4. 🧪 Use Potion    ({p['potions']} left)")
            print("  5. 🏃 Run Away" + ("" if can_run else "  (impossible!)"))
            choice = ask("\n👉 Choose your action (1-5): ", ["1", "2", "3", "4", "5"])

            if choice == "1":
                dmg, crit = player_attack_damage(p)
                e["cur"] = max(0, e["cur"] - dmg)
                if crit:
                    print(c(f"⚡ CRITICAL HIT! You deal {dmg} damage!", YELLOW, BOLD))
                else:
                    print(c(f"⚔️  You strike {e['name']} for {dmg} damage!", GREEN))
            elif choice == "2":
                if random.random() < 0.65:
                    dmg, crit = player_attack_damage(p, 1.7)
                    e["cur"] = max(0, e["cur"] - dmg)
                    if crit:
                        print(c(f"⚡💥 CRITICAL HEAVY STRIKE! {dmg} damage!", YELLOW, BOLD))
                    else:
                        print(c(f"💥 HEAVY ATTACK! You smash {e['name']} for {dmg} damage!", GREEN, BOLD))
                else:
                    print(c("💨 Your heavy swing misses completely!", RED))
            elif choice == "3":
                defending = True
                print(c("🛡️  You raise your guard and prepare for the next blow.", BLUE))
            elif choice == "4":
                if not use_potion(p, in_combat=True):
                    continue  # no turn used
            else:
                if not can_run:
                    print(c("❌ There is no escape from this battle!", RED))
                    continue
                if random.random() < 0.5:
                    p["fled"] += 1
                    print(c("🏃 You escaped successfully!", GREEN))
                    return "fled"
                print(c("🏃 You tried to run, but couldn't get away!", RED))

        if e["cur"] <= 0:
            print()
            line("★", GREEN)
            print(c(f"🏆 VICTORY! You defeated the {e['name']}! 🏆".center(56), GREEN, BOLD))
            line("★", GREEN)
            if e["boss"]:
                print(c(e["defeat"], YELLOW, BOLD))
            victory_rewards(p, e)
            return "win"

        print()
        stunned = enemy_turn(p, e, defending)
        print()


# ═══════════════════════════════════════════════════════════════
#  ROOM EVENTS
# ═══════════════════════════════════════════════════════════════
def event_enemy(p, forced_tier=None, ambush=False):
    e = make_enemy(pick_enemy_name(p["dungeon"], forced_tier), p["dungeon"])
    if ambush:
        print(c(f"\n⚠️  AMBUSH! A {e['name']} jumps out of the shadows!", RED, BOLD))
        print(c(f"{e['emoji']} Enemy health: {e['hp']}   ⚔️ Attack damage: {e['atk']}", RED))
        combat(p, e)
        return
    print(c(f"\n{e['emoji']} A {e['name']} appears!", RED, BOLD))
    print(f"   ❤️ Health: {e['hp']}   ⚔️ Attack damage: {e['atk']}")
    print("  1. ⚔️  Fight")
    print("  2. 🤫 Try to sneak past")
    if ask("\n👉 What do you do? (1-2): ", ["1", "2"]) == "2":
        if random.random() < 0.45:
            print(c("🤫 You slip past silently. The enemy never notices you.", GREEN))
            return
        print(c("😬 You're spotted! The enemy gets a free attack!", RED))
        enemy_turn(p, e, False)
    combat(p, e)


def open_chest(p):
    print(c("\n🎁 You discover a treasure chest!", YELLOW, BOLD))
    print("  1. 🔓 Open it")
    print("  2. 🚶 Leave it alone")
    if ask("\n👉 What do you do? (1-2): ", ["1", "2"]) == "2":
        print("You decide not to risk it and move on.")
        return
    p["chests"] += 1
    beat(0.6)
    if random.random() < 0.20:
        damage = random.randint(10, 20) + 5 * p["dungeon"]
        print(c("💣 IT'S A TRAP! Poison darts shoot out of the chest!", RED, BOLD))
        dealt = hurt_player(p, damage)
        print(c(f"   You take {dealt} damage!", RED))
        coins = add_coins(p, random.randint(10, 30))
        print(c(f"   Among the wreckage you find {coins} coins.", YELLOW))
        return
    kind = random.choices(["coins", "potion", "weapon", "armour", "relic"],
                          [35, 20, 15, 15, 10])[0]
    if kind == "coins":
        coins = add_coins(p, random.randint(30, 60) + 15 * p["dungeon"])
        print(c(f"💰 The chest is full of gold! +{coins} coins!", YELLOW, BOLD))
    elif kind == "potion":
        n = random.randint(1, 2)
        p["potions"] += n
        print(c(f"🧪 You found {n} health potion(s)!", GREEN, BOLD))
    elif kind == "weapon":
        give_weapon(p, random_weapon_reward(p))
    elif kind == "armour":
        give_armour(p, random_armour_reward(p))
    else:
        give_relic(p, random_relic_reward())


def event_potion(p):
    p["potions"] += 1
    print(c("\n🧪 You find a health potion lying in the corner!", GREEN, BOLD))
    print(c(f"   Potions: {p['potions']}", GREEN))


def event_secret(p):
    print(c("\n🚪 You notice a loose stone... a SECRET PASSAGE opens!", MAGENTA, BOLD))
    print("  1. 🕯️  Enter the secret passage")
    print("  2. 🚶 Ignore it")
    if ask("\n👉 What do you do? (1-2): ", ["1", "2"]) == "2":
        print("You decide not to risk it.")
        return
    p["secrets"] += 1
    print(c("\nYou squeeze through the dark tunnel into a SECRET ROOM...", MAGENTA))
    beat(0.6)
    if random.random() < 0.30:
        coins = add_coins(p, random.randint(100, 200) + 50 * p["dungeon"])
        print(c(f"💎 An abandoned vault! You collect {coins} coins!", YELLOW, BOLD))
        p["potions"] += 1
        print(c("🧪 There's also a health potion on a shelf!", GREEN))
        return

    print(c("⚠️  A powerful guardian protects the secret treasure!", RED, BOLD))
    tier = "medium" if p["dungeon"] < 2 else "hard"
    guardian = make_enemy(pick_enemy_name(p["dungeon"], tier), p["dungeon"])
    guardian["name"] = f"Guardian {guardian['name']}"
    guardian["xp"] *= 2
    guardian["coins"] *= 2
    if combat(p, guardian) != "win":
        print(c("You flee, leaving the secret treasure behind.", GREY))
        return
    print(c("\n🌟 The guardian's treasure is yours!", MAGENTA, BOLD))
    if p["dungeon"] >= 2:
        options = [n for n in ("Void Reaver", "Dragon Slayer") if n not in p["weapons"]]
        if options:
            give_weapon(p, random.choice(options))
            return
    relics = [r for r in RELICS if r not in p["relics"]]
    if relics:
        give_relic(p, random.choice(relics))
    else:
        coins = add_coins(p, 150)
        print(c(f"💰 +{coins} coins!", YELLOW))


# ═══════════════════════════════════════════════════════════════
#  MERCHANT
# ═══════════════════════════════════════════════════════════════
def build_stock(p):
    stock = [{"kind": "potion", "name": "Health Potion", "price": 25,
              "label": f"🧪 Health Potion (heals {POTION_HEAL})"}]
    weapon_pool = [n for n, w in WEAPONS.items()
                   if 0 < w["tier"] <= min(p["dungeon"] + 2, 4)
                   and n not in p["weapons"] and n != "Void Reaver"]
    for n in random.sample(weapon_pool, min(2, len(weapon_pool))):
        stock.append({"kind": "weapon", "name": n, "price": WEAPONS[n]["price"],
                      "label": "⚔️  " + weapon_label(n)})
    armour_pool = [n for n, a in ARMOURS.items()
                   if a["tier"] <= min(p["dungeon"] + 1, 4) and n not in p["armours"]]
    for n in random.sample(armour_pool, min(2, len(armour_pool))):
        stock.append({"kind": "armour", "name": n, "price": ARMOURS[n]["price"],
                      "label": f"🛡️  {n} (-{ARMOURS[n]['reduction']} damage taken)"})
    stock.append({"kind": "tonic", "name": "Vitality Tonic", "price": 80,
                  "label": "💚 Vitality Tonic (+15 max health)"})
    stock.append({"kind": "elixir", "name": "Elixir of Strength", "price": 90,
                  "label": "💪 Elixir of Strength (+3 strength)"})
    if "Phoenix Feather" not in p["relics"] and random.random() < 0.6:
        stock.append({"kind": "relic", "name": "Phoenix Feather", "price": 200,
                      "label": "🪶 Phoenix Feather (revives you once)"})
    return stock


def merchant(p):
    p["merchant_seen"] = True
    print(c("\n🧙 A MYSTERIOUS MERCHANT steps out of the shadows!", MAGENTA, BOLD))
    print(c('   "Heh heh... care to browse my wares, traveller?"', GREY))
    stock = build_stock(p)

    while True:
        print()
        line("─", YELLOW)
        print(c(f"🛒 MERCHANT SHOP        💰 Your coins: {p['coins']}", YELLOW, BOLD))
        line("─", YELLOW)
        for i, item in enumerate(stock, 1):
            print(f"  {i}. {item['label']:<48} {c(str(item['price']) + ' 💰', YELLOW)}")
        print("  0. 🚪 Leave the shop")
        choice = ask("\n👉 What would you like to buy? ", [str(i) for i in range(len(stock) + 1)])
        if choice == "0":
            print(c('   "Safe travels... you\'ll need it."', GREY))
            return
        item = stock[int(choice) - 1]
        if p["coins"] < item["price"]:
            print(c(f"❌ You can't afford that! You need {item['price'] - p['coins']} more coins.", RED))
            continue
        p["coins"] -= item["price"]
        print(c(f"✅ You bought {item['name']}!", GREEN))
        kind = item["kind"]
        if kind == "potion":
            p["potions"] += 1
        elif kind == "weapon":
            give_weapon(p, item["name"])
            stock.remove(item)
        elif kind == "armour":
            give_armour(p, item["name"])
            stock.remove(item)
        elif kind == "tonic":
            p["max_health"] += 15
            p["health"] += 15
            print(c("💚 Maximum health +15!", GREEN))
            stock.remove(item)
        elif kind == "elixir":
            p["strength"] += 3
            print(c("💪 Strength +3!", GREEN))
            stock.remove(item)
        elif kind == "relic":
            give_relic(p, item["name"])
            stock.remove(item)


# ═══════════════════════════════════════════════════════════════
#  MENUS (inventory, pause, save/load)
# ═══════════════════════════════════════════════════════════════
def inventory_menu(p):
    while True:
        print()
        title_box("🎒  INVENTORY", YELLOW)
        show_stats(p)
        print(c("\n⚔️  Weapons:", BOLD))
        for n in p["weapons"]:
            mark = c(" ◄ equipped", GREEN) if n == p["weapon"] else ""
            print(f"   • {weapon_label(n)}{mark}")
        print(c("🛡️  Armour:", BOLD))
        if p["armours"]:
            for n in p["armours"]:
                mark = c(" ◄ equipped", GREEN) if n == p["armour"] else ""
                print(f"   • {n} (-{ARMOURS[n]['reduction']} damage taken){mark}")
        else:
            print("   (none)")
        print(c("🔮 Relics:", BOLD))
        if p["relics"]:
            for n in p["relics"]:
                print(f"   • {n} — {RELICS[n]}")
        else:
            print("   (none)")
        print("\n  1. ⚔️  Equip a weapon")
        print("  2. 🛡️  Equip armour")
        print("  3. 🧪 Use a health potion")
        print("  4. 🔙 Back")
        choice = ask("\n👉 Choose (1-4): ", ["1", "2", "3", "4"])

        if choice == "1":
            for i, n in enumerate(p["weapons"], 1):
                print(f"  {i}. {weapon_label(n)}")
            print("  0. Cancel")
            pick = ask("👉 Equip which weapon? ", [str(i) for i in range(len(p["weapons"]) + 1)])
            if pick != "0":
                p["weapon"] = p["weapons"][int(pick) - 1]
                print(c(f"✅ You equipped {p['weapon']}!", GREEN))
        elif choice == "2":
            if not p["armours"]:
                print(c("You don't own any armour yet.", GREY))
                continue
            for i, n in enumerate(p["armours"], 1):
                print(f"  {i}. {n} (-{ARMOURS[n]['reduction']} damage taken)")
            print("  0. Cancel")
            pick = ask("👉 Equip which armour? ", [str(i) for i in range(len(p["armours"]) + 1)])
            if pick != "0":
                p["armour"] = p["armours"][int(pick) - 1]
                print(c(f"✅ You equipped {p['armour']}!", GREEN))
        elif choice == "3":
            use_potion(p)
        else:
            return


def save_game(p):
    tick(p)
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(p, f, indent=2)
        print(c("💾 Game saved successfully!", GREEN, BOLD))
    except OSError:
        print(c("❌ Could not save the game (file error).", RED))


def load_game():
    """Return a player dict from the save file, or None if unavailable."""
    global LAST_TICK
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return None
        p = new_player()
        for key in p:
            if key in data:
                p[key] = data[key]
        # Sanity checks so a damaged save can't crash the game
        if p["weapon"] not in WEAPONS:
            p["weapon"] = "Wooden Sword"
        if p["armour"] not in ARMOURS:
            p["armour"] = None
        p["weapons"] = [w for w in p["weapons"] if w in WEAPONS] or ["Wooden Sword"]
        if p["weapon"] not in p["weapons"]:
            p["weapons"].append(p["weapon"])
        p["armours"] = [a for a in p["armours"] if a in ARMOURS]
        if p["armour"] and p["armour"] not in p["armours"]:
            p["armours"].append(p["armour"])
        p["relics"] = [r for r in p["relics"] if r in RELICS]
        p["dungeon"] = max(0, min(int(p["dungeon"]), len(DUNGEON) - 1))
        p["room"] = max(0, min(int(p["room"]), 4))
        p["max_health"] = max(1, int(p["max_health"]))
        p["health"] = max(1, min(int(p["health"]), p["max_health"]))
        LAST_TICK = time.time()
        return p
    except (OSError, ValueError, TypeError, KeyError):
        return None


def pause_menu(p):
    while True:
        print()
        title_box("⏸️   PAUSE MENU", BLUE)
        print("  1. ▶️  Resume game")
        print("  2. 💾 Save game")
        print("  3. 📊 Detailed statistics")
        print("  4. 🏠 Quit to title screen")
        choice = ask("\n👉 Choose (1-4): ", ["1", "2", "3", "4"])
        if choice == "1":
            return
        if choice == "2":
            save_game(p)
        elif choice == "3":
            show_detailed_stats(p)
        else:
            if ask("Quit to the title screen? Unsaved progress will be lost. (y/n): ",
                   ["y", "n"]) == "y":
                raise QuitToTitle()


def room_menu(p, boss_room=False):
    while True:
        print()
        line("─", CYAN)
        print("  1. " + ("👑 Face the boss!" if boss_room else "🚶 Continue deeper into the dungeon"))
        print("  2. 🎒 Inventory & equipment")
        print("  3. 📊 Check health, XP & level")
        print("  4. 🧪 Use a health potion")
        print("  5. ⏸️  Pause menu (save / quit)")
        choice = ask("\n👉 What do you do? (1-5): ", ["1", "2", "3", "4", "5"])
        if choice == "1":
            return
        if choice == "2":
            inventory_menu(p)
        elif choice == "3":
            show_detailed_stats(p)
        elif choice == "4":
            use_potion(p)
        else:
            pause_menu(p)


# ═══════════════════════════════════════════════════════════════
#  DUNGEON EXPLORATION
# ═══════════════════════════════════════════════════════════════
def room_event(p, room_index):
    if room_index == 3 and not p["merchant_seen"]:
        event = "merchant"   # every dungeon level has at least one merchant
    else:
        event = random.choices(
            ["enemy", "chest", "potion", "merchant", "secret", "nothing"],
            [35, 20, 10, 12, 8, 15])[0]
    if event == "enemy":
        event_enemy(p)
    elif event == "chest":
        open_chest(p)
    elif event == "potion":
        event_potion(p)
    elif event == "merchant":
        merchant(p)
    elif event == "secret":
        event_secret(p)
    else:
        print(c("\n" + random.choice(NOTHING_MESSAGES), GREY))


def boss_fight(p):
    boss = make_boss(p["dungeon"])
    print()
    line("█", RED)
    print(c(f"☠️   BOSS BATTLE: {boss['name'].upper()}  ☠️".center(56), RED, BOLD))
    line("█", RED)
    print(c(boss["art"], RED))
    print(c(boss["intro"], YELLOW, BOLD))
    beat(0.8)
    print(f"   {boss['emoji']} Boss health: {boss['hp']}   ⚔️ Attack damage: {boss['atk']}")
    print(c(f"   ⚠️  Special attack: {boss['special_name']}", MAGENTA))
    pause("Press Enter to begin the battle...")
    combat(p, boss, can_run=False)


def level_complete(p):
    level = DUNGEON[p["dungeon"]]
    print()
    title_box(f"🎉  {level['name'].upper()} CONQUERED!  🎉", GREEN)
    healed = heal_player(p, p["max_health"] // 2)
    print(c(f"💚 You rest at a safe campfire and recover {healed} health.", GREEN))
    p["dungeon"] += 1
    p["room"] = 0
    p["merchant_seen"] = False
    pause()


def run_dungeon(p, resume=False):
    skip_event = resume
    while p["dungeon"] < len(DUNGEON):
        level = DUNGEON[p["dungeon"]]
        if not skip_event:
            print()
            title_box(f"🏰  LEVEL {p['dungeon'] + 1}: {level['name'].upper()}", MAGENTA)
            print(c(level["intro"], GREY))

        while p["room"] <= 4:
            index = p["room"]
            boss_room = index == 4
            name = level["boss_room"] if boss_room else level["rooms"][index]
            print()
            line("═", YELLOW)
            print(c(f"🚪 ROOM {index + 1}/5: {name.upper()}", YELLOW, BOLD))
            line("═", YELLOW)
            print(c(ROOM_DESCRIPTIONS[name], GREY))
            show_stats(p)

            if skip_event:
                skip_event = False
            else:
                p["rooms_explored"] += 1
                if not boss_room:
                    room_event(p, index)

            room_menu(p, boss_room)

            if boss_room:
                boss_fight(p)
                if p["dungeon"] == len(DUNGEON) - 1:
                    final_escape(p)
                    return
                level_complete(p)
                break

            # Random encounter while travelling to the next room
            if random.random() < 0.15:
                event_enemy(p, ambush=True)
            p["room"] += 1


# ═══════════════════════════════════════════════════════════════
#  ENDINGS & SCREENS
# ═══════════════════════════════════════════════════════════════
def final_escape(p):
    print()
    line("█", YELLOW)
    print(c("THE DUNGEON HAS FALLEN!".center(56), YELLOW, BOLD))
    line("█", YELLOW)
    print(c("\nThe Ancient Dragon is dead. The cavern trembles as the dungeon begins to collapse!", RED))
    print(c("Ahead, daylight pours through a crack in the rock. Freedom!\n", GREEN))
    print("  1. 💰 Grab the Dragon's hoard and run for the exit")
    print("  2. 💎 Destroy the Dungeon Heart so no one is ever trapped again")
    print("  3. 🚶 Walk out calmly, taking nothing")
    choice = ask("\n👉 What do you do? (1-3): ", ["1", "2", "3"])
    tick(p)

    if choice == "1":
        gold = add_coins(p, 1000)
        ending = "THE GOLDEN ESCAPE"
        text = (f"You stuff {gold} coins into your pack and sprint through the falling rocks. "
                "You escape rich beyond your wildest dreams... but is the dungeon truly gone?")
    elif choice == "2":
        ending = "THE LIBERATOR"
        text = ("You shatter the glowing Dungeon Heart. The curse is lifted and every prisoner "
                "is freed. Villages sing songs of your name for a thousand years.")
    else:
        ending = "THE QUIET LEGEND"
        text = ("You walk into the sunlight with nothing but your sword. "
                "Nobody believes your story... but you know the truth.")
    if any(WEAPONS[w]["legendary"] for w in p["weapons"]):
        text += " Your legendary weapon gleams proudly at your side."

    print()
    title_box("🌅  " + ending + "  🌅", YELLOW)
    print(c(text, CYAN))
    print()
    title_box("🏆  VICTORY — YOU ESCAPED!  🏆", GREEN)
    print(f"  ☠️  Total enemies defeated: {c(p['enemies_defeated'], YELLOW)}")
    print(f"  ⭐ Final player level:     {c(p['level'], YELLOW)}")
    print(f"  💰 Total coins collected:  {c(p['coins_collected'], YELLOW)}")
    print(f"  ⚔️  Final weapon:           {c(p['weapon'], YELLOW)}")
    print(f"  🛡️  Final armour:           {c(p['armour'] or 'None', YELLOW)}")
    print(f"  ⏱️  Total time played:      {c(format_time(p['play_seconds']), YELLOW)}")
    print(c("\nThank you for playing DUNGEON ESCAPE! 🏰", GREEN, BOLD))
    pause("Press Enter to return to the title screen...")


def game_over(p):
    tick(p)
    print()
    line("█", RED)
    print(c("💀  G A M E   O V E R  💀".center(56), RED, BOLD))
    line("█", RED)
    print(c(random.choice(DEATH_MESSAGES), GREY))
    print(f"\n  ⭐ Final level:         {c(p['level'], YELLOW)}")
    print(f"  ☠️  Enemies defeated:   {c(p['enemies_defeated'], YELLOW)}")
    print(f"  💰 Coins collected:    {c(p['coins_collected'], YELLOW)}")
    print(f"  🏰 Reached:            {c(DUNGEON[p['dungeon']]['name'], YELLOW)}")
    print("\n  1. 🔄 Restart (new game)")
    print("  2. 🚪 Exit game")
    return ask("\n👉 Choose (1-2): ", ["1", "2"])


def title_screen():
    print()
    print(c(SKULL_ART, RED))
    line("═", RED)
    print(c("⚔️   D U N G E O N   E S C A P E   ⚔️".center(56), YELLOW, BOLD))
    print(c('"Only the strongest survive."'.center(58), GREY))
    line("═", RED)
    print("  1. 🗡️  Start New Game")
    print("  2. 📖 How to Play")
    print("  3. 🚪 Exit Game")
    print("  4. 💾 Load Saved Game")


def how_to_play():
    print()
    title_box("📖  HOW TO PLAY", CYAN)
    print("""  You are trapped in a deadly dungeon with 5 levels. Each level has
  4 rooms and a boss. Defeat all 5 bosses (the last is the Ancient
  Dragon) to escape!

  🚪 ROOMS     Each room triggers a random event: enemies, chests,
               potions, merchants, secret passages... or nothing.
  ⚔️  COMBAT    Attack, Heavy Attack (stronger but can miss), Defend
               (half damage), use a Potion or Run Away. Beware: enemies
               have special attacks, and bosses cannot be escaped!
  ⭐ LEVELS    Defeat enemies to earn XP. Levelling up boosts your
               health and strength.
  🛒 MERCHANT  Spend coins on potions, weapons, armour and magic.
  🎁 CHESTS    Treasure awaits... but watch out for traps!
  🔮 RELICS    Rare magical items give powerful passive bonuses.
  💾 SAVING    Open the Pause menu in any room to save your game.

  💡 TIP: Buy better gear early and keep a few potions for boss fights!""")
    pause()


# ═══════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════
def play(p, resume=False):
    """Play until the player wins, quits to title, or chooses to exit.
    Returns 'exit' if the whole program should close."""
    while True:
        try:
            run_dungeon(p, resume)
            return None
        except PlayerDied:
            if game_over(p) == "1":
                p = new_player()
                resume = False
                continue
            return "exit"
        except QuitToTitle:
            return None


def main():
    while True:
        title_screen()
        choice = ask("\n👉 Choose an option (1-4): ", ["1", "2", "3", "4"])
        if choice == "1":
            if play(new_player()) == "exit":
                break
        elif choice == "2":
            how_to_play()
        elif choice == "4":
            p = load_game()
            if p is None:
                print(c("❌ No valid saved game found. Start a new game first!", RED))
                continue
            print(c("💾 Game loaded!", GREEN, BOLD))
            if play(p, resume=True) == "exit":
                break
        else:
            break
    print(c("\n👋 Thanks for playing DUNGEON ESCAPE! Farewell, adventurer.\n", CYAN, BOLD))


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print(c("\n\n👋 Game interrupted. Farewell, adventurer!\n", YELLOW))