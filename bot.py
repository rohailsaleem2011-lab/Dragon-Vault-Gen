
import discord
from discord import app_commands
import secrets
import string
import os

class GenBot(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()

bot = GenBot()

def generate(length):
    chars = string.ascii_letters + string.digits
    return ''.join(secrets.choice(chars) for _ in range(length))

@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")

@bot.tree.command(name="nitro")
async def nitro(interaction: discord.Interaction):
    code = generate(16)
    await interaction.response.send_message(
        f"Demo Nitro: https://example.com/gift/{code}"
    )

@bot.tree.command(name="promo")
async def promo(interaction: discord.Interaction):
    code = generate(24)
    await interaction.response.send_message(
        f"Demo Promo: https://example.com/promo/{code}"
    )

bot.run(os.environ["DISCORD_TOKEN"])
