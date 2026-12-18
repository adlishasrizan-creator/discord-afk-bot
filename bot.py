
import os
import asyncio
import discord
from discord.ext import commands, tasks
from discord import app_commands

TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID", "1511300382620385310"))
VOICE_CHANNEL_ID = int(os.getenv("VOICE_CHANNEL_ID", "1511300384612810826"))
AUTO_REPLY = os.getenv(
    "AUTO_REPLY",
    "I'm AFK right now. I'll reply when I'm back."
)

if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN is missing!")

intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

class AfkBot(commands.Bot):
    def __init__(self):
        super().__init__(
            command_prefix="!",
            intents=intents,
            status=discord.Status.idle,
            activity=discord.Game(name="AFK")
        )
        self.auto_join_enabled = True

    async def setup_hook(self):
        guild = discord.Object(id=GUILD_ID)
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)
        self.auto_voice_reconnect.start()

    async def on_ready(self):
        print(f"Logged in as {self.user}")

    @tasks.loop(seconds=30)
    async def auto_voice_reconnect(self):
        await self.wait_until_ready()

        if not self.auto_join_enabled:
            return

        channel = self.get_channel(VOICE_CHANNEL_ID)

        if channel is None:
            try:
                channel = await self.fetch_channel(VOICE_CHANNEL_ID)
            except discord.HTTPException as error:
                print(f"Channel error: {error}")
                return

        if not isinstance(channel, discord.VoiceChannel):
            return

        voice = discord.utils.get(
            self.voice_clients,
            guild=channel.guild
        )

        try:
            if voice and voice.is_connected():
                if voice.channel.id != channel.id:
                    await voice.move_to(channel)
            else:
                if voice:
                    await voice.disconnect(force=True)

                await channel.connect(
                    reconnect=True,
                    self_deaf=True
                )
                print("Connected to lobby!")

        except (discord.HTTPException, asyncio.TimeoutError) as error:
            print(f"Reconnect error: {error}")


bot = AfkBot()


@bot.event
async def on_message(message):
    if message.author.bot:
        return

    if bot.user in message.mentions:
        await message.reply(
            AUTO_REPLY,
            mention_author=False
        )

    await bot.process_commands(message)


@bot.tree.command(name="join", description="Enable AFK voice")
@app_commands.checks.has_permissions(manage_guild=True)
async def join(interaction: discord.Interaction):
    bot.auto_join_enabled = True
    await interaction.response.send_message(
        "AFK auto-join enabled!",
        ephemeral=True
    )


@bot.tree.command(name="leave", description="Leave AFK voice")
@app_commands.checks.has_permissions(manage_guild=True)
async def leave(interaction: discord.Interaction):
    bot.auto_join_enabled = False

    voice = discord.utils.get(
        bot.voice_clients,
        guild=interaction.guild
    )

    if voice:
        await voice.disconnect(force=True)

    await interaction.response.send_message(
        "Bot left the voice channel.",
        ephemeral=True
    )


@bot.tree.command(name="status", description="Check bot status")
async def status(interaction: discord.Interaction):
    voice = discord.utils.get(
        bot.voice_clients,
        guild=interaction.guild
    )

    connected = bool(voice and voice.is_connected())

    await interaction.response.send_message(
        f"AFK: ON\nVoice: {'Connected' if connected else 'Disconnected'}",
        ephemeral=True
    )


bot.run(TOKEN)
