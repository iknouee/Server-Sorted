import os
import discord

BANNER_URL = os.getenv(
    "BANNER_URL",
    "https://cdn.discordapp.com/attachments/1576615857616855160/1576615898138288269/Server_Sorted_Neon_Banner.png?ex=6b0d917a&is=6b0c3ffa&hm=83e175a7103933b14e09556a8717b688d0283a12c9d9f6fbc931e79685a22e31"
)
COLOR = int(os.getenv("BRAND_COLOR", "00D9A6").replace("#", ""), 16)

def make_embed(title: str, description: str = "") -> discord.Embed:
    embed = discord.Embed(title=title, description=description, color=COLOR, timestamp=discord.utils.utcnow())
    embed.set_footer(text="SERVER SORTED • Your Discord. Perfectly Sorted.")
    return embed

def banner(embed: discord.Embed) -> discord.Embed:
    if BANNER_URL:
        embed.set_image(url=BANNER_URL)
    return embed
