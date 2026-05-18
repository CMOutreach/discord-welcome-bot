"""
Discord Welcome & Roles Bot
============================

A clean, configurable Discord bot for community servers. Built as a portfolio
sample to demonstrate the kind of custom bot work I deliver on Fiverr.

Features
--------
- Rich-embed welcome messages for new members
- Reaction-role assignment (react to a message, get a role)
- Basic moderation: kick, mute (timeout), purge messages
- Slash commands: /ping, /serverinfo, /help
- Auto-role on join (configurable)
- Everything driven by config.json — no code changes needed for deployment

Designed for non-developers to deploy: edit config.json, run, done.

Setup
-----
1. Install dependencies:   pip install -r requirements.txt
2. Create a bot at:         https://discord.com/developers/applications
3. Copy config.json.example to config.json, fill in values
4. Run:                     python welcome_bot.py

Author: Cal M
"""

import json
import os
import sys
from datetime import timedelta
from pathlib import Path

import discord
from discord.ext import commands

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

CONFIG_PATH = Path(__file__).parent / "config.json"


def load_config() -> dict:
    """Load config.json, fail loudly if missing."""
    if not CONFIG_PATH.exists():
        print(
            "ERROR: config.json not found. "
            "Copy config.json.example to config.json and fill it in.",
            file=sys.stderr,
        )
        sys.exit(1)
    with CONFIG_PATH.open(encoding="utf-8") as f:
        return json.load(f)


config = load_config()

# ---------------------------------------------------------------------------
# Bot setup
# ---------------------------------------------------------------------------

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
intents.reactions = True

bot = commands.Bot(
    command_prefix=config.get("prefix", "!"),
    intents=intents,
    help_command=None,  # use our own /help slash command
)


# ---------------------------------------------------------------------------
# Welcome handler
# ---------------------------------------------------------------------------

@bot.event
async def on_member_join(member: discord.Member) -> None:
    """Send a rich-embed welcome when a new member joins."""
    channel_id = config.get("welcome_channel_id")
    if not channel_id:
        return

    channel = member.guild.get_channel(channel_id)
    if not channel:
        return

    welcome_template = config.get(
        "welcome_message",
        "Glad to have you here, {user}!",
    )
    embed = discord.Embed(
        title=f"Welcome to {member.guild.name}!",
        description=welcome_template.format(user=member.mention),
        color=discord.Color.blue(),
    )
    if member.avatar:
        embed.set_thumbnail(url=member.avatar.url)
    embed.set_footer(text=f"You're member #{member.guild.member_count}")

    await channel.send(embed=embed)

    # Optional auto-role on join
    auto_role_id = config.get("auto_role_id")
    if auto_role_id:
        role = member.guild.get_role(auto_role_id)
        if role:
            try:
                await member.add_roles(role, reason="Auto-role on join")
            except discord.Forbidden:
                print(f"Missing permission to assign role {role.name}", file=sys.stderr)


# ---------------------------------------------------------------------------
# Reaction roles
# ---------------------------------------------------------------------------

def _lookup_reaction_role(payload: discord.RawReactionActionEvent) -> int | None:
    """Return the role_id mapped to (message_id, emoji), or None."""
    role_map: dict = config.get("reaction_roles", {})
    message_entry = role_map.get(str(payload.message_id))
    if not message_entry:
        return None
    return message_entry.get(str(payload.emoji))


@bot.event
async def on_raw_reaction_add(payload: discord.RawReactionActionEvent) -> None:
    """Add a role when a user reacts to a configured message."""
    if payload.user_id == bot.user.id:
        return  # don't react to ourselves

    role_id = _lookup_reaction_role(payload)
    if not role_id:
        return

    guild = bot.get_guild(payload.guild_id)
    if not guild:
        return
    member = guild.get_member(payload.user_id)
    role = guild.get_role(role_id)
    if member and role:
        try:
            await member.add_roles(role, reason="Reaction role added")
        except discord.Forbidden:
            print(f"Cannot add role {role.name} (missing permissions)", file=sys.stderr)


@bot.event
async def on_raw_reaction_remove(payload: discord.RawReactionActionEvent) -> None:
    """Remove the role when the user un-reacts."""
    role_id = _lookup_reaction_role(payload)
    if not role_id:
        return

    guild = bot.get_guild(payload.guild_id)
    if not guild:
        return
    member = guild.get_member(payload.user_id)
    role = guild.get_role(role_id)
    if member and role:
        try:
            await member.remove_roles(role, reason="Reaction role removed")
        except discord.Forbidden:
            print(f"Cannot remove role {role.name} (missing permissions)", file=sys.stderr)


# ---------------------------------------------------------------------------
# Slash commands
# ---------------------------------------------------------------------------

@bot.tree.command(name="ping", description="Check the bot's latency.")
async def ping_command(interaction: discord.Interaction) -> None:
    latency_ms = round(bot.latency * 1000)
    await interaction.response.send_message(f"Pong — {latency_ms} ms")


@bot.tree.command(name="serverinfo", description="Display info about this server.")
async def serverinfo_command(interaction: discord.Interaction) -> None:
    g = interaction.guild
    if not g:
        await interaction.response.send_message("This must be run inside a server.", ephemeral=True)
        return

    embed = discord.Embed(title=g.name, color=discord.Color.blue())
    if g.icon:
        embed.set_thumbnail(url=g.icon.url)
    embed.add_field(name="Members", value=g.member_count, inline=True)
    embed.add_field(name="Channels", value=len(g.channels), inline=True)
    embed.add_field(name="Roles", value=len(g.roles), inline=True)
    embed.add_field(name="Created", value=g.created_at.strftime("%Y-%m-%d"), inline=True)
    if g.owner:
        embed.add_field(name="Owner", value=g.owner.mention, inline=True)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="help", description="Show available commands.")
async def help_command(interaction: discord.Interaction) -> None:
    embed = discord.Embed(
        title="Bot commands",
        description="Slash commands and message commands available.",
        color=discord.Color.blue(),
    )
    embed.add_field(name="/ping", value="Bot latency check", inline=False)
    embed.add_field(name="/serverinfo", value="Server statistics", inline=False)
    embed.add_field(name="/help", value="This message", inline=False)
    embed.add_field(
        name="!kick @user [reason]",
        value="Kick a member from the server (mod only)",
        inline=False,
    )
    embed.add_field(
        name="!mute @user [duration_mins]",
        value="Timeout a member for N minutes (mod only)",
        inline=False,
    )
    embed.add_field(
        name="!purge [count]",
        value="Delete the last N messages in the channel (mod only)",
        inline=False,
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


# ---------------------------------------------------------------------------
# Moderation commands (prefix-based, mod-only)
# ---------------------------------------------------------------------------

@bot.command(name="kick")
@commands.has_permissions(kick_members=True)
async def kick_command(
    ctx: commands.Context,
    member: discord.Member,
    *,
    reason: str = "No reason provided",
) -> None:
    """Kick a member from the server."""
    try:
        await member.kick(reason=f"{ctx.author}: {reason}")
        await ctx.send(f"Kicked **{member}** — {reason}")
    except discord.Forbidden:
        await ctx.send("I don't have permission to kick that user.")


@bot.command(name="mute")
@commands.has_permissions(moderate_members=True)
async def mute_command(
    ctx: commands.Context,
    member: discord.Member,
    duration_mins: int = 10,
) -> None:
    """Timeout a member for N minutes (default 10, max 10080 = 1 week)."""
    duration_mins = max(1, min(duration_mins, 10080))
    try:
        await member.timeout(
            timedelta(minutes=duration_mins),
            reason=f"Muted by {ctx.author}",
        )
        await ctx.send(f"Muted **{member}** for {duration_mins} minute(s).")
    except discord.Forbidden:
        await ctx.send("I don't have permission to mute that user.")


@bot.command(name="purge")
@commands.has_permissions(manage_messages=True)
async def purge_command(ctx: commands.Context, count: int = 10) -> None:
    """Delete the last N messages in the channel (1-100, default 10)."""
    count = max(1, min(count, 100))
    deleted = await ctx.channel.purge(limit=count + 1)  # +1 includes the command itself
    confirmation = await ctx.send(f"Deleted {len(deleted) - 1} messages.")
    await confirmation.delete(delay=5)


# ---------------------------------------------------------------------------
# Lifecycle
# ---------------------------------------------------------------------------

@bot.event
async def on_ready() -> None:
    print(f"Logged in as {bot.user} (id: {bot.user.id})")
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash commands.")
    except Exception as e:
        print(f"Slash command sync failed: {e}", file=sys.stderr)
    print("Bot is ready.")


def main() -> int:
    token = config.get("token") or os.getenv("DISCORD_BOT_TOKEN")
    if not token or token == "YOUR_BOT_TOKEN_HERE":
        print(
            "ERROR: bot token not set. "
            "Edit config.json or set DISCORD_BOT_TOKEN env var.",
            file=sys.stderr,
        )
        return 1
    bot.run(token)
    return 0


if __name__ == "__main__":
    sys.exit(main())
