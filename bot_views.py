import io
import os
import re
import discord
from discord import app_commands
from embeds import make_embed, banner

TICKET_TYPES = {
    "bot": ("🤖 Custom Bot", "custom-bot"),
    "server": ("🖥️ Server Setup", "server-setup"),
    "support": ("🎧 General Support", "support"),
}

def staff_role(guild: discord.Guild):
    role_id = os.getenv("STAFF_ROLE_ID")
    return guild.get_role(int(role_id)) if role_id and role_id.isdigit() else None

class TicketControlView(discord.ui.View):
    def __init__(self, bot):
        super().__init__(timeout=None)
        self.bot = bot

    @discord.ui.button(label="Close Ticket", style=discord.ButtonStyle.danger, emoji="🔒", custom_id="ss:close_ticket")
    async def close_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await close_ticket(interaction, self.bot)

class TicketPanelView(discord.ui.View):
    def __init__(self, bot):
        super().__init__(timeout=None)
        self.bot = bot

    @discord.ui.button(label="Open a Ticket", style=discord.ButtonStyle.success, emoji="🎫", custom_id="ss:open_ticket")
    async def open_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = make_embed("Server Sorted | New Enquiry", "Select the service you need below. We'll create a private ticket for you.")
        banner(embed)
        await interaction.response.send_message(embed=embed, view=TicketTypeView(self.bot), ephemeral=True)

class TicketTypeSelect(discord.ui.Select):
    def __init__(self, bot):
        self.bot = bot
        options = [
            discord.SelectOption(label="Custom Bot", value="bot", emoji="🤖", description="Discuss a custom Discord bot"),
            discord.SelectOption(label="Server Setup", value="server", emoji="🖥️", description="Get your Discord server built"),
            discord.SelectOption(label="General Support", value="support", emoji="🎧", description="Something else"),
        ]
        super().__init__(placeholder="Choose a service...", min_values=1, max_values=1, options=options, custom_id="ss:ticket_type")

    async def callback(self, interaction: discord.Interaction):
        await create_ticket(interaction, self.bot, self.values[0])

class TicketTypeView(discord.ui.View):
    def __init__(self, bot):
        super().__init__(timeout=180)
        self.add_item(TicketTypeSelect(bot))

async def create_ticket(interaction: discord.Interaction, bot, kind: str):
    guild = interaction.guild
    if guild is None:
        return await interaction.response.send_message("Tickets can only be opened inside the server.", ephemeral=True)

    existing = next((ch for ch in guild.text_channels if (ch.topic or "").split(" |", 1)[0] == f"server-sorted-ticket:{interaction.user.id}"), None)
    if existing:
        return await interaction.response.send_message(f"You already have an open ticket: {existing.mention}", ephemeral=True)

    category_id = os.getenv("TICKET_CATEGORY_ID")
    category = guild.get_channel(int(category_id)) if category_id and category_id.isdigit() else None
    if category_id and category is None:
        return await interaction.response.send_message("The configured ticket category wasn't found. Please tell staff.", ephemeral=True)

    label, slug = TICKET_TYPES[kind]
    safe_name = re.sub(r"[^a-z0-9-]", "", interaction.user.name.lower().replace(" ", "-"))[:18] or "customer"
    overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True, attach_files=True, embed_links=True),
        guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True, manage_channels=True),
    }
    role = staff_role(guild)
    if role:
        overwrites[role] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True, manage_channels=True)
    await interaction.response.defer(ephemeral=True, thinking=True)
    channel = await guild.create_text_channel(
        name=f"{slug}-{safe_name}"[:90],
        category=category if isinstance(category, discord.CategoryChannel) else None,
        overwrites=overwrites,
        topic=f"server-sorted-ticket:{interaction.user.id} | type:{kind}"
    )
    if kind == "bot":
        details = (
            f"Welcome {interaction.user.mention}!\n\n"
            "Tell us what you'd like your bot to do, including commands, features and any examples. "
            "We'll discuss the scope and confirm the one-off development price before starting.\n\n"
            "**🌐 Optional hosting:** Would you also like Server Sorted to host your bot? "
            "Hosting is **£20/month**, billed separately from bot development. Please say **yes or no** in this ticket.\n\n"
            "A team member will be with you as soon as possible."
        )
    else:
        details = (
            f"Welcome {interaction.user.mention}!\n\n"
            "Thanks for contacting **Server Sorted**. Please describe what you need, including any features, "
            "deadlines or requirements. We'll confirm what's included and the price before starting.\n\n"
            "A team member will be with you as soon as possible."
        )
    embed = make_embed(f"Ticket | {label}", details)
    banner(embed)
    await channel.send(content=f"{interaction.user.mention}" + (f" {role.mention}" if role else ""), embed=embed, view=TicketControlView(bot))
    await interaction.followup.send(f"Your private ticket has been created: {channel.mention}", ephemeral=True)

async def close_ticket(interaction: discord.Interaction, bot):
    channel = interaction.channel
    if not isinstance(channel, discord.TextChannel) or not (channel.topic or "").startswith("server-sorted-ticket:"):
        return await interaction.response.send_message("This command can only be used inside a Server Sorted ticket.", ephemeral=True)

    role = staff_role(interaction.guild) if interaction.guild else None
    is_owner = (channel.topic or "").split(" |", 1)[0] == f"server-sorted-ticket:{interaction.user.id}"
    is_staff = interaction.user.guild_permissions.manage_channels or (role in interaction.user.roles if role else False)
    if not (is_owner or is_staff):
        return await interaction.response.send_message("Only the ticket creator or staff can close this ticket.", ephemeral=True)

    await interaction.response.defer(ephemeral=True, thinking=True)
    lines = []
    async for message in channel.history(limit=500, oldest_first=True):
        content = message.content or ""
        if message.embeds:
            content += " " + " ".join(e.title or "" for e in message.embeds)
            content += " " + " ".join(e.description or "" for e in message.embeds)
        lines.append(f"[{message.created_at:%Y-%m-%d %H:%M UTC}] {message.author} ({message.author.id}): {content}")
    transcript = "\n".join(lines) or "No messages."
    file = discord.File(io.BytesIO(transcript.encode("utf-8")), filename=f"{channel.name}-transcript.txt")

    log_id = os.getenv("TICKET_LOG_CHANNEL_ID")
    log_channel = interaction.guild.get_channel(int(log_id)) if interaction.guild and log_id and log_id.isdigit() else None
    if log_channel:
        embed = make_embed("Ticket Closed", f"**Channel:** #{channel.name}\n**Closed by:** {interaction.user.mention}")
        banner(embed)
        await log_channel.send(embed=embed, file=file)

    await channel.send(embed=banner(make_embed("Ticket Closed", f"This ticket was closed by {interaction.user.mention}. A transcript was {'saved in the staff log' if log_channel else 'not configured; configure TICKET_LOG_CHANNEL_ID to save transcripts'}.")))
    # Make the channel read-only for the ticket creator and staff after closure.
    topic_parts = (channel.topic or "").split(" |", 1)[0].split(":")
    owner_id = int(topic_parts[1]) if len(topic_parts) == 2 and topic_parts[1].isdigit() else None
    if owner_id:
        owner = interaction.guild.get_member(owner_id)
        if owner:
            await channel.set_permissions(
                owner,
                overwrite=discord.PermissionOverwrite(view_channel=True, read_message_history=True, send_messages=False, attach_files=False)
            )
    if role:
        await channel.set_permissions(
            role,
            overwrite=discord.PermissionOverwrite(view_channel=True, read_message_history=True, send_messages=False)
        )
    await channel.set_permissions(
        interaction.guild.default_role,
        overwrite=discord.PermissionOverwrite(view_channel=False)
    )
    await channel.edit(name=f"closed-{channel.name}"[:100])
    await interaction.followup.send("Ticket closed and locked.", ephemeral=True)
