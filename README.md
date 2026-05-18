# Discord Welcome & Roles Bot

A clean, configurable Discord bot for community servers. Built as a portfolio sample to demonstrate the kind of custom Discord bot work I deliver on Fiverr.

## Features

- **Welcome messages** — rich-embed welcome for every new member, with avatar + member count
- **Reaction roles** — react to a message with a configured emoji, get the matching role
- **Auto-role on join** — optional default role assigned automatically to new members
- **Moderation commands** — `!kick`, `!mute` (timeout), `!purge` for moderators
- **Slash commands** — `/ping`, `/serverinfo`, `/help`
- **JSON-configurable** — non-developers can deploy without touching Python

## Setup

### 1. Install dependencies

```
pip install -r requirements.txt
```

### 2. Create your Discord bot

1. Go to https://discord.com/developers/applications
2. Click **New Application**, give it a name
3. Click **Bot** in the left sidebar → **Reset Token** → copy the token (save it carefully)
4. Under **Privileged Gateway Intents**, enable:
   - Server Members Intent
   - Message Content Intent
5. Go to **OAuth2 → URL Generator**:
   - Scopes: `bot`, `applications.commands`
   - Bot permissions: `Manage Roles`, `Kick Members`, `Moderate Members`, `Manage Messages`, `Send Messages`, `Embed Links`, `Read Message History`
6. Copy the generated URL, open it in a browser, invite the bot to your server

### 3. Configure

```
cp config.json.example config.json
```

Then edit `config.json`:

- `token` — paste the bot token from step 2
- `welcome_channel_id` — right-click your welcome channel in Discord (with developer mode on) → Copy Channel ID
- `welcome_message` — customise the text. `{user}` becomes a mention.
- `auto_role_id` — optional; the role given to every new member. Right-click the role name → Copy Role ID. Set to `null` to disable.
- `reaction_roles` — see below.

### 4. Configure reaction roles (optional)

In `config.json` under `reaction_roles`:

```json
"reaction_roles": {
    "MESSAGE_ID_HERE": {
        "🎨": ROLE_ID_FOR_ARTISTS,
        "💻": ROLE_ID_FOR_DEVS
    }
}
```

Post a message in your server like "React below to get a role: 🎨 for artists, 💻 for devs". Right-click that message → Copy Message ID. Paste that ID as the key. Then for each emoji, the value is the role ID to assign.

### 5. Run

```
python welcome_bot.py
```

You should see:

```
Logged in as YourBot#1234 (id: 1234567890)
Synced 3 slash commands.
Bot is ready.
```

## Commands

| Command | Type | Permission required |
|---|---|---|
| `/ping` | Slash | anyone |
| `/serverinfo` | Slash | anyone |
| `/help` | Slash | anyone |
| `!kick @user [reason]` | Prefix | Kick Members |
| `!mute @user [duration_mins]` | Prefix | Moderate Members |
| `!purge [count]` | Prefix | Manage Messages |

The prefix (`!`) is configurable in `config.json`.

## What this demonstrates

- **discord.py 2.x** with modern slash commands + classic prefix commands
- **Event handlers** for member join + reactions
- **Permission decorators** to lock moderation commands to staff
- **Clean separation** of config from code (no secrets in source)
- **Error handling** for missing permissions, missing config, invalid tokens
- **Production-ready** patterns: lazy config loading, graceful failures, logging to stderr

## Hosting

Run it locally for development. For 24/7 hosting:

- **Free:** Replit, Railway free tier, Fly.io free tier
- **Cheap:** £4/month VPS (Hetzner, DigitalOcean)
- **Always-on home server:** Raspberry Pi works fine

## Author

Cal M — Python automation developer.
Available for custom Discord and Telegram bot work on Fiverr.
