import os
import discord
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
    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.tree.command(name="pricing", description="View Server Sorted's current starting prices.")
async def pricing(interaction: discord.Interaction):
    from embeds import make_embed, banner
    embed = make_embed("Server Sorted | Pricing", "Straightforward starting prices. Final quotes depend on the features and scope agreed before work begins.")
    embed.add_field(name="🖥️ Server Setup", value="Basic — **£5**\nStandard — **£10**\nAdvanced — **£15**\nCustom — **from £20**", inline=True)
    embed.add_field(name="🤖 Custom Bots", value="Simple — **£10**\nBasic — **£15**\nStandard — **£25**\nAdvanced — **from £35**", inline=True)
    embed.add_field(name="🌐 Bot Hosting", value="**£20/month**\nHosting is billed separately from bot development.", inline=False)
    embed.set_footer(text="Prices are indicative launch prices. Confirm your exact quote in a ticket.")
    banner(embed)
    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.tree.command(name="services", description="See what Server Sorted can build for you.")
async def services(interaction: discord.Interaction):
    from embeds import make_embed, banner
    embed = make_embed("Server Sorted | Our Services", "Choose the service that fits what you're looking for.")
    embed.add_field(name="🤖 Custom Discord Bots", value="Custom commands, moderation tools, logging, automation and other agreed features.", inline=False)
    embed.add_field(name="🖥️ Discord Server Setup", value="Channel and category structure, roles, permissions, bot configuration and a tidy member experience.", inline=False)
    embed.add_field(name="🌐 Bot Hosting", value="Managed bot hosting for **£20/month**. Availability and resource limits are confirmed before purchase.", inline=False)
    banner(embed)
    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.tree.command(name="hosting", description="View bot hosting information.")
async def hosting(interaction: discord.Interaction):
    from embeds import make_embed, banner
    embed = make_embed("Server Sorted | Bot Hosting", "Keep your custom bot running without managing the hosting yourself.")
    embed.add_field(name="Monthly price", value="**£20/month**", inline=True)
    embed.add_field(name="How it works", value="Hosting is a recurring service, separate from the one-off bot development cost.", inline=True)
    embed.add_field(name="Before ordering", value="We'll confirm resource requirements, what's included, payment timing and any limits with you in a ticket.", inline=False)
    banner(embed)
    await interaction.response.send_message(embed=embed, ephemeral=True)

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


@setup_panels.error
async def setup_panels_error(interaction: discord.Interaction, error):
    message = "You need the **Manage Server** permission to use this command."
    if interaction.response.is_done():
        await interaction.followup.send(message, ephemeral=True)
    else:
        await interaction.response.send_message(message, ephemeral=True)

bot.run(TOKEN)
