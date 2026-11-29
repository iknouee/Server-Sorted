# Server Sorted Bot

A branded Discord business bot for Server Sorted, built with Python and discord.py 2.x.

## Included

- Branded embeds using the configured Server Sorted banner and teal accent.
- Slash commands: `/info`, `/pricing`, `/services`, `/hosting`, `/ticket`, `/setup-panels`, `/close`, `/review`.
- Private ticket creation with categories: Custom Bot, Server Setup, Bot Hosting, General Support.
- Staff role access, ticket close controls and text transcripts to an optional log channel.
- Optional welcome message on member join.
- Render Background Worker Blueprint (`render.yaml`).

## 1. Create the Discord application

1. Open https://discord.com/developers/applications and create an application.
2. In **Bot**, create/reset the bot token. Keep it secret.
3. Enable the **Server Members Intent** if you want automatic welcome messages.
4. In **OAuth2 > URL Generator**, select `bot` and `applications.commands`.
5. Bot permissions: View Channels, Send Messages, Embed Links, Read Message History, Manage Channels, Attach Files, and Manage Roles only if you later add role automation.
6. Invite the bot to your server.

Do not share your bot token or commit it to GitHub.

## 2. Configure your server

Create:
- A staff role.
- A category for tickets.
- A private staff log channel for transcripts.
- (Optional) a welcome channel and a reviews channel.

Copy each ID (Discord Settings > Advanced > Developer Mode, then right-click > Copy ID).

## 3. Environment variables

Copy `.env.example` to `.env` for local development, then fill in:

| Variable | Required | Description |
|---|---|---|
| `DISCORD_TOKEN` | Yes | Bot token from Developer Portal |
| `GUILD_ID` | No | Your server ID; enables quick guild slash-command sync while testing |
| `STAFF_ROLE_ID` | Recommended | Staff role allowed to view tickets |
| `TICKET_CATEGORY_ID` | No | Category where tickets are created; omit to create tickets at server root |
| `TICKET_LOG_CHANNEL_ID` | No | Channel receiving closed-ticket transcripts |
| `WELCOME_CHANNEL_ID` | No | Channel for join messages |
| `REVIEW_CHANNEL_ID` | No | Channel for `/review` submissions |
| `BANNER_URL` | No | Defaults to your supplied Server Sorted banner |
| `BRAND_COLOR` | No | Hex colour without `#`; default `00D9A6` |

## 4. Deploy to Render

1. Push the contents of this folder to a GitHub repository.
2. In Render, create a **Background Worker** from that repository, or use the included Blueprint.
3. Build command: `pip install -r requirements.txt`
4. Start command: `python main.py`
5. Add the environment variables in Render's Environment tab.
6. Deploy and check the logs for `Logged in as ...`.

A Gateway-connected Discord bot should run as a continuously running Background Worker, not a sleeping web service. Render documents this deployment model at https://render.com/hosting/discord-bots.

## 5. Post the panel

Once the bot is online, run `/setup-panels` in the channel where you want the main service/ticket panel. You need Manage Server permission.

Customers can also use `/ticket`, `/pricing`, `/services`, `/hosting` and `/info`.

## Important notes

- Prices are launch prices currently configured in the bot: server setup £5/£10/£15/from £20, custom bots £10/£15/£25/from £35, hosting £20/month. Update the command fields in `main.py` if your prices change.
- Hosting is described as £20/month; the bot does not take payments or automatically renew subscriptions.
- The ticket transcript is a plain-text export of up to the latest 500 messages. Discord attachments are not downloaded into the transcript.
- Ticket channels are renamed `closed-...` after closure. Staff can retain access according to your server permissions.
- Slash commands may take a little while to appear when syncing globally. Set `GUILD_ID` to your server ID for fast testing.
