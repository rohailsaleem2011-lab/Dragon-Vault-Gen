
import discord
from discord import app_commands
import os
import sqlite3

db = sqlite3.connect("stock.db")

db.execute("""
CREATE TABLE IF NOT EXISTS gifts (
    link TEXT PRIMARY KEY,
    kind TEXT NOT NULL,
    claimed INTEGER DEFAULT 0
)
""")
db.commit()

class DragonBot(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()

bot = DragonBot()

@bot.event
async def on_ready():
    print(f"Dragon Vault Online: {bot.user}")

@bot.tree.command(name="addstock")
@app_commands.choices(kind=[
    app_commands.Choice(name="Nitro", value="nitro"),
    app_commands.Choice(name="Promo", value="promo")
])
@app_commands.default_permissions(administrator=True)
@app_commands.guild_only()
async def addstock(interaction: discord.Interaction,
                   kind: app_commands.Choice[str],
                   link: str):

    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message(
            "Administrator only.", ephemeral=True
        )
        return

    if not link.startswith((
        "https://discord.gift/",
        "https://discord.com/gifts/",
        "https://discord.com/billing/promotions/"
    )):
        await interaction.response.send_message(
            "Invalid link format.", ephemeral=True
        )
        return

    result = db.execute(
        "INSERT OR IGNORE INTO gifts (link, kind) VALUES (?, ?)",
        (link, kind.value)
    )
    db.commit()

    await interaction.response.send_message(
        "Stock added!" if result.rowcount else "Link already added.",
        ephemeral=True
    )

async def distribute(interaction, kind):
    row = db.execute(
        "SELECT link FROM gifts WHERE kind=? AND claimed=0 LIMIT 1",
        (kind,)
    ).fetchone()

    if not row:
        await interaction.response.send_message(
            "Out of stock!", ephemeral=True
        )
        return

    db.execute(
        "UPDATE gifts SET claimed=1 WHERE link=?",
        (row[0],)
    )
    db.commit()

    await interaction.response.send_message(
        f"Your {kind} gift:\n{row[0]}",
        ephemeral=True
    )

@bot.tree.command(name="nitro")
async def nitro(interaction: discord.Interaction):
    await distribute(interaction, "nitro")

@bot.tree.command(name="promo")
async def promo(interaction: discord.Interaction):
    await distribute(interaction, "promo")

@bot.tree.command(name="stock")
async def stock(interaction: discord.Interaction):
    embed = discord.Embed(
        title="Dragon Vault Stock",
        color=0x9b59b6
    )

    for kind in ["nitro", "promo"]:
        count = db.execute(
            "SELECT COUNT(*) FROM gifts WHERE kind=? AND claimed=0",
            (kind,)
        ).fetchone()[0]

        embed.add_field(name=kind.upper(), value=str(count))

    await interaction.response.send_message(embed=embed)

bot.run(os.environ["DISCORD_TOKEN"])
