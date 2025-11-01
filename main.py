# bujdi_bot.py
# Requires: python -m pip install "discord.py>=2.3"
# Place a UTF-8 'melleknevek.txt' next to this file, one adjective per line (e.g., "vidám", "gyors", ...)

import os
import random
import discord
from discord import app_commands
from pathlib import Path

INTENTS = discord.Intents.default()
CLIENT = discord.Client(intents=INTENTS)
TREE = app_commands.CommandTree(CLIENT)

ADJ_FILE = Path(__file__).with_name("melleknevek.txt")
ADJECTIVES: list[str] = []


# ---------- File loading ----------
def load_adjectives_from_file() -> list[str]:
    if not ADJ_FILE.exists():
        return []
    with ADJ_FILE.open("r", encoding="utf-8") as f:
        words = [line.strip() for line in f if line.strip()]
    # de-duplicate while preserving order
    seen, result = set(), []
    for w in words:
        if w not in seen:
            seen.add(w)
            result.append(w)
    return result


def ensure_adjectives_loaded() -> None:
    global ADJECTIVES
    if not ADJECTIVES:
        ADJECTIVES = load_adjectives_from_file()


# ---------- Phrase generator ----------
def make_bujdi_phrase(num_adjs: int) -> str:
    ensure_adjectives_loaded()
    if not ADJECTIVES:
        return "[Hiba] A 'melleknevek.txt' üres vagy nem található."

    # pick unique adjectives where possible
    num_adjs = max(1, min(num_adjs, len(ADJECTIVES) or 1))
    if len(ADJECTIVES) >= num_adjs:
        chosen = random.sample(ADJECTIVES, num_adjs)
    else:
        chosen = [random.choice(ADJECTIVES) for _ in range(num_adjs)]

    return " ".join(chosen) + " Bujdi"


# ---------- Commands ----------
@TREE.command(name="bujdi", description="Generálj rövid kifejezéseket a 'Bujdi' szóval (csak melléknevek).")
@app_commands.describe(
    darab="Hány melléknevet szeretnél Bujdinak?"
)
async def bujdi(interaction: discord.Interaction,
                darab: app_commands.Range[int, 1] = 2):
    ensure_adjectives_loaded()
    if not ADJECTIVES:
        await interaction.response.send_message(
            "Geci nem találom vagy üres az a kurva **melleknevek.txt** fájl.",
            ephemeral=True
        )
        return

    phrase = make_bujdi_phrase(darab)
    await interaction.response.send_message(phrase)


@TREE.command(name="reload_melleknevek", description="Olvasd be újra a 'melleknevek.txt' fájlt.")
async def reload_melleknevek(interaction: discord.Interaction):
    global ADJECTIVES
    ADJECTIVES = load_adjectives_from_file()
    if ADJECTIVES:
        await interaction.response.send_message(
            f"Sikeres újratöltés. Betöltött melléknevek: {len(ADJECTIVES)}."
        )
    else:
        await interaction.response.send_message(
            "Nem sikerült betölteni mellékneveket. Ellenőrizd a 'melleknevek.txt' fájlt.",
            ephemeral=True
        )


@CLIENT.event
async def on_ready():
    await TREE.sync()
    print(f"✅ Logged in as {CLIENT.user} (ID: {CLIENT.user.id})")


if __name__ == "__main__":
    TOKEN = os.getenv("DISCORD_TOKEN", "PUT-YOUR-TOKEN-HERE")
    CLIENT.run(TOKEN)
