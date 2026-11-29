import os
import asyncio
import discord
from aiohttp import web
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
if not TOKEN:
    raise RuntimeError("Missing DISCORD_TOKEN. Add it to your Render environment variables.")

intents = discord.Intents.default()
intents.members = True
intents.guilds = True

class ServerSortedBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.brand = None

    async def setup_hook(self):
        from bot_views import TicketPanelView, TicketControlView
        self.add_view(TicketPanelView(self))
        self.add_view(TicketControlView(self))
        guild_id = os.getenv("GUILD_ID")
        if guild_id:
            guild = discord.Object(id=int(guild_id))
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
            print(f"Synced commands to guild {guild_id}")
        else:
            await self.tree.sync()
            print("Synced global application commands")

bot = ServerSortedBot()

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")
    await bot.change_presence(activity=discord.Activity(
        type=discord.ActivityType.watching, name="Server Sorted orders"
    ))

@bot.event
async def on_member_join(member: discord.Member):
    channel_id = os.getenv("WELCOME_CHANNEL_ID")
    if not channel_id:
        return
    channel = member.guild.get_channel(int(channel_id))
    if channel:
        from embeds import make_embed, banner
        embed = make_embed(
            "Welcome to Server Sorted",
            f"Hey {member.mention}, welcome!\n\nNeed a custom Discord bot, a professionally set-up server, or bot hosting? Open a ticket and we'll help you get started.",
        )
        banner(embed)
        await channel.send(embed=embed)

@bot.tree.command(name="info", description="Learn about Server Sorted.")
async def info(interaction: discord.Interaction):
    from embeds import make_embed, banner
    embed = make_embed(
        "Server Sorted | About Us",
        "We make Discord simpler. Server Sorted provides custom Discord bots, tailored server setups and dependable bot hosting.",
    )
    embed.add_field(name="🖥️ Server Setup", value="Clean, organised servers with channels, roles, permissions and useful integrations.", inline=False)
    embed.add_field(name="🤖 Custom Bots", value="Bots built around the features and workflows you actually need.", inline=False)
    embed.add_field(name="🌐 Bot Hosting", value="Keep your bot online with our hosting service, currently **£20/month**.", inline=False)
    embed.add_field(name="📩 Get started", value="Use `/ticket` or the ticket panel to discuss your project.", inline=False)
    banner(embed)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="pricing", description="View Server Sorted's current starting prices.")
async def pricing(interaction: discord.Interaction):
    from embeds import make_embed, banner
    embed = make_embed("Server Sorted | Pricing", "Straightforward starting prices. Final quotes depend on the features and scope agreed before work begins.")
    embed.add_field(name="🖥️ Server Setup", value="Basic — **£5**\nStandard — **£10**\nAdvanced — **£15**\nCustom — **from £20**", inline=True)
    embed.add_field(name="🤖 Custom Bots", value="Simple — **£10**\nBasic — **£15**\nStandard — **£25**\nAdvanced — **from £35**", inline=True)
    embed.add_field(name="🌐 Bot Hosting", value="**£20/month**\nHosting is billed separately from bot development.", inline=False)
    embed.set_footer(text="Prices are indicative launch prices. Confirm your exact quote in a ticket.")
    banner(embed)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="services", description="See what Server Sorted can build for you.")
async def services(interaction: discord.Interaction):
    from embeds import make_embed, banner
    embed = make_embed("Server Sorted | Our Services", "Choose the service that fits what you're looking for.")
    embed.add_field(name="🤖 Custom Discord Bots", value="Custom commands, moderation tools, logging, automation and other agreed features.", inline=False)
    embed.add_field(name="🖥️ Discord Server Setup", value="Channel and category structure, roles, permissions, bot configuration and a tidy member experience.", inline=False)
    embed.add_field(name="🌐 Bot Hosting", value="Managed bot hosting for **£20/month**. Availability and resource limits are confirmed before purchase.", inline=False)
    banner(embed)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="hosting", description="View bot hosting information.")
async def hosting(interaction: discord.Interaction):
    from embeds import make_embed, banner
    embed = make_embed("Server Sorted | Bot Hosting", "Keep your custom bot running without managing the hosting yourself.")
    embed.add_field(name="Monthly price", value="**£20/month**", inline=True)
    embed.add_field(name="How it works", value="Hosting is a recurring service, separate from the one-off bot development cost.", inline=True)
    embed.add_field(name="Before ordering", value="We'll confirm resource requirements, what's included, payment timing and any limits with you in a ticket.", inline=False)
    banner(embed)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="ticket", description="Open a private ticket with Server Sorted.")
async def ticket(interaction: discord.Interaction):
    from bot_views import TicketTypeView
    from embeds import make_embed, banner
    embed = make_embed("Server Sorted | Open a Ticket", "Choose what you need help with using the menu below. A private channel will be created for you and our team.")
    banner(embed)
    await interaction.response.send_message(embed=embed, view=TicketTypeView(bot), ephemeral=True)

@bot.tree.command(name="setup-panels", description="Post the public Server Sorted service and ticket panels.")
@app_commands.checks.has_permissions(manage_guild=True)
async def setup_panels(interaction: discord.Interaction):
    from embeds import make_embed, banner
    from bot_views import TicketPanelView
    embed = make_embed("Server Sorted | How can we help?", "Professional Discord services, without the hassle.\n\n**🤖 Custom Bots**\nBots built around your requirements.\n\n**🖥️ Server Setup**\nA clean, organised server configured for your community.\n\n**🌐 Bot Hosting**\nKeep your bot online for **£20/month**.\n\nPress the button below to open a private enquiry ticket.")
    banner(embed)
    await interaction.channel.send(embed=embed, view=TicketPanelView(bot))
    await interaction.response.send_message("Service panel posted.", ephemeral=True)

@bot.tree.command(name="close", description="Close the current ticket and save a transcript.")
async def close(interaction: discord.Interaction):
    from bot_views import close_ticket
    await close_ticket(interaction, bot)

@bot.tree.command(name="review", description="Submit a review for Server Sorted.")
async def review(interaction: discord.Interaction, rating: discord.app_commands.Range[int, 1, 5], feedback: str):
    from embeds import make_embed, banner
    channel_id = os.getenv("REVIEW_CHANNEL_ID")
    if not channel_id:
        await interaction.response.send_message("Reviews aren't configured yet. Please contact staff.", ephemeral=True)
        return
    channel = interaction.guild.get_channel(int(channel_id)) if interaction.guild else None
    if not channel:
        await interaction.response.send_message("The review channel couldn't be found. Please contact staff.", ephemeral=True)
        return
    embed = make_embed("New Customer Review", f"**Customer:** {interaction.user.mention}\n**Rating:** {'⭐' * rating}\n\n{feedback[:1500]}")
    banner(embed)
    await channel.send(embed=embed)
    await interaction.response.send_message("Thanks! Your review has been submitted.", ephemeral=True)


def find_named_channel(guild: discord.Guild, suffix: str):
    """Find channels named like '🤖︱custom-bots' or simply 'custom-bots'."""
    for channel in guild.text_channels:
        normalised = channel.name.replace("｜", "|").replace("︱", "|")
        tail = normalised.split("|")[-1].strip().lower().replace("_", "-")
        if tail == suffix or channel.name.lower() == suffix:
            return channel
    return None

@bot.tree.command(name="setup-embeds", description="Post the branded embeds into the Server Sorted info and service channels.")
@app_commands.checks.has_permissions(manage_guild=True)
async def setup_embeds(interaction: discord.Interaction):
    from embeds import make_embed, banner
    from bot_views import TicketPanelView

    if interaction.guild is None:
        return await interaction.response.send_message("Use this command inside your server.", ephemeral=True)

    await interaction.response.defer(ephemeral=True, thinking=True)
    guild = interaction.guild
    posted = []
    missing = []

    # Pricing channel
    channel = find_named_channel(guild, "pricing")
    if channel:
        embed = make_embed(
            "💰 Server Sorted | Pricing",
            "Clear, affordable pricing for your Discord project. These are launch prices; custom requirements may receive a separate quote."
        )
        embed.add_field(name="🖥️ Server Setup", value="**Basic — £5**\nChannels, categories and starter roles.\n\n**Standard — £10**\nA more complete setup with permissions and useful bot configuration.\n\n**Advanced — £15**\nA more tailored setup with extra configuration.\n\n**Custom — from £20**\nFor larger or more specific server builds.", inline=False)
        embed.add_field(name="🤖 Custom Discord Bots", value="**Simple — £10**\n**Basic — £15**\n**Standard — £25**\n**Advanced — from £35**\n\nFinal pricing depends on the agreed features and complexity.", inline=False)
        embed.add_field(name="🌐 Optional Bot Hosting", value="**£20/month**\nAvailable when ordering a custom bot. Hosting is a separate recurring cost from the one-off bot build.", inline=False)
        banner(embed)
        await replace_brand_embed(channel, interaction.client.user, embed)
        posted.append(channel.mention)
    else:
        missing.append("#pricing")

    # Custom bots channel
    channel = find_named_channel(guild, "custom-bots")
    if channel:
        embed = make_embed(
            "🤖 Custom Discord Bots",
            "Need a bot that does exactly what you want? Server Sorted can build a custom Discord bot around your community, workflow or business."
        )
        embed.add_field(name="⚙️ What we can build", value="• Custom commands and interactions\n• Moderation and automod tools\n• Logging and staff utilities\n• Tickets and support workflows\n• Role and reaction systems\n• Custom features discussed with you", inline=False)
        embed.add_field(name="💷 Starting prices", value="Simple **£10** · Basic **£15** · Standard **£25** · Advanced **from £35**", inline=False)
        embed.add_field(name="🌐 Want us to host it too?", value="Optional bot hosting is **£20/month**. Mention in your ticket if you'd like us to host the bot after it's built. Hosting is separate from the development price.", inline=False)
        embed.add_field(name="📩 How to order", value="Go to **#open-a-ticket**, choose **Custom Bot**, and tell us what you want your bot to do. We'll discuss the features and confirm a price before starting.", inline=False)
        banner(embed)
        await replace_brand_embed(channel, interaction.client.user, embed)
        posted.append(channel.mention)
    else:
        missing.append("#custom-bots")

    # Server setup channel
    channel = find_named_channel(guild, "server-setup")
    if channel:
        embed = make_embed(
            "🖥️ Discord Server Setup",
            "Want a server that looks organised and is ready for your members? We'll help build and configure it to suit your community."
        )
        embed.add_field(name="🧩 What can be included", value="• Categories and channel layout\n• Roles and permission configuration\n• Welcome and information areas\n• Bot installation and basic configuration\n• Moderation and utility setup\n• Styling to match your server's theme", inline=False)
        embed.add_field(name="💷 Packages", value="**Basic — £5**\n**Standard — £10**\n**Advanced — £15**\n**Custom — from £20**", inline=False)
        embed.add_field(name="📩 How to order", value="Go to **#open-a-ticket**, choose **Server Setup**, and tell us what kind of server you need. We'll confirm exactly what's included before starting.", inline=False)
        banner(embed)
        await replace_brand_embed(channel, interaction.client.user, embed)
        posted.append(channel.mention)
    else:
        missing.append("#server-setup")

    # Open-a-ticket channel
    channel = find_named_channel(guild, "open-a-ticket")
    if channel:
        embed = make_embed(
            "🎫 Server Sorted | Open a Ticket",
            "Ready to get started? Open a private ticket and choose what you need. Our team will discuss your requirements and confirm the price before any work begins."
        )
        embed.add_field(name="🤖 Custom Bot", value="For new bots, custom commands, automation and other bot features. **Optional hosting: £20/month.**", inline=False)
        embed.add_field(name="🖥️ Server Setup", value="For channel layouts, roles, permissions, server configuration and more.", inline=False)
        embed.add_field(name="🎧 General Support", value="For questions about an existing order or anything else.", inline=False)
        banner(embed)
        await replace_brand_embed(channel, interaction.client.user, embed, view=TicketPanelView(bot))
        posted.append(channel.mention)
    else:
        missing.append("#open-a-ticket")

    summary = "Posted/updated embeds in: " + (", ".join(posted) if posted else "none")
    if missing:
        summary += "\nCouldn't find: " + ", ".join(missing) + ". Check the channel names."
    await interaction.followup.send(summary, ephemeral=True)

async def replace_brand_embed(channel, bot_user, embed, view=None):
    # Remove previous branded bot embed in this channel so rerunning /setup-embeds doesn't stack duplicates.
    async for message in channel.history(limit=30):
        if message.author == bot_user and message.embeds:
            if any(e.footer and e.footer.text.startswith("SERVER SORTED") for e in message.embeds):
                try:
                    await message.delete()
                except discord.HTTPException:
                    pass
    await channel.send(embed=embed, view=view)


@setup_panels.error
async def setup_panels_error(interaction: discord.Interaction, error):
    message = "You need the **Manage Server** permission to use this command."
    if interaction.response.is_done():
        await interaction.followup.send(message, ephemeral=True)
    else:
        await interaction.response.send_message(message, ephemeral=True)

async def health_check(request):
    """Render health endpoint. The Discord bot runs alongside this web server."""
    return web.json_response({
        "status": "ok",
        "service": "Server Sorted Discord Bot",
        "discord_connected": bot.is_ready(),
    })


async def run_services():
    # Render Web Services must bind to the PORT it provides.
    port = int(os.getenv("PORT", "10000"))

    app = web.Application()
    app.router.add_get("/", health_check)
    app.router.add_get("/health", health_check)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, host="0.0.0.0", port=port)
    await site.start()
    print(f"Health server listening on 0.0.0.0:{port}")

    try:
        # Keep the Discord Gateway connection and HTTP health server alive
        # in the same process.
        await bot.start(TOKEN)
    finally:
        await runner.cleanup()
        if not bot.is_closed():
            await bot.close()


if __name__ == "__main__":
    asyncio.run(run_services())
