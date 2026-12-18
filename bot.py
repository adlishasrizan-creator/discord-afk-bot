import os
import asyncio
import discord
from discord import app_commands
from discord.ext import commands, tasks

TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = os.getenv("GUILD_ID")  # Optional: faster slash-command sync for one server
AUTO_REPLY = os.getenv(
    "AUTO_REPLY",
    "Aku sedang AFK sekarang. Nanti aku balas bila kembali. 🤖"
)

if not TOKEN:
    raise RuntimeError("Set the DISCORD_TOKEN environment variable first.")

intents = discord.Intents.default()
intents.message_content = True  # Enable Message Content Intent in the Developer Portal

class AfkBot(commands.Bot):
    def __init__(self):
        super().__init__(
            command_prefix="!",
            intents=intents,
            status=discord.Status.idle,
            activity=discord.Game(name="AFK • /status"),
        )
        self.afk_enabled = True
        self.voice_channel_id = None
        self.reconnect_task = None

    async def setup_hook(self):
        if GUILD_ID:
            guild = discord.Object(id=int(GUILD_ID))
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
        else:
            await self.tree.sync()
        self.voice_reconnect_loop.start()

    async def close(self):
        self.voice_reconnect_loop.cancel()
        await super().close()

    @tasks.loop(seconds=30)
    async def voice_reconnect_loop(self):
        if not self.voice_channel_id:
            return
        channel = self.get_channel(self.voice_channel_id)
        if channel is None:
            return
        voice = discord.utils.get(self.voice_clients, guild=channel.guild)
        if voice is None or not voice.is_connected():
            try:
                if voice:
                    await voice.disconnect(force=True)
                await channel.connect(reconnect=True, timeout=20)
            except (discord.Forbidden, discord.HTTPException, asyncio.TimeoutError):
                pass

    @voice_reconnect_loop.before_loop
    async def before_voice_reconnect_loop(self):
        await self.wait_until_ready()

bot = AfkBot()

def is_manager(interaction: discord.Interaction) -> bool:
    return bool(interaction.guild and interaction.user.guild_permissions.manage_guild)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")

@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return
    if bot.user and bot.user in message.mentions and bot.afk_enabled:
        try:
            await message.reply(AUTO_REPLY, mention_author=False)
        except discord.HTTPException:
            pass
    await bot.process_commands(message)

@bot.tree.command(name="join", description="Masukkan bot ke voice channel anda.")
async def join(interaction: discord.Interaction):
    if not interaction.guild:
        return await interaction.response.send_message("Command ini hanya boleh digunakan dalam server.", ephemeral=True)
    if not interaction.user.voice or not interaction.user.voice.channel:
        return await interaction.response.send_message("Masuk voice channel dahulu, kemudian cuba lagi.", ephemeral=True)
    channel = interaction.user.voice.channel
    if not channel.permissions_for(interaction.guild.me).connect:
        return await interaction.response.send_message("Bot tiada permission Connect untuk channel itu.", ephemeral=True)
    await interaction.response.defer(ephemeral=True)
    try:
        voice = discord.utils.get(bot.voice_clients, guild=interaction.guild)
        if voice and voice.is_connected():
            await voice.move_to(channel)
        else:
            await channel.connect(reconnect=True, timeout=20)
        bot.voice_channel_id = channel.id
        await interaction.followup.send(f"Bot sudah masuk **{channel.name}** dan akan cuba sambung semula jika terputus.")
    except (discord.Forbidden, discord.HTTPException, asyncio.TimeoutError) as exc:
        await interaction.followup.send(f"Gagal masuk voice channel: {exc}")

@bot.tree.command(name="leave", description="Keluarkan bot daripada voice channel.")
async def leave(interaction: discord.Interaction):
    if not interaction.guild:
        return await interaction.response.send_message("Command ini hanya boleh digunakan dalam server.", ephemeral=True)
    voice = discord.utils.get(bot.voice_clients, guild=interaction.guild)
    if voice and voice.is_connected():
        await voice.disconnect(force=True)
    bot.voice_channel_id = None
    await interaction.response.send_message("Bot sudah keluar voice channel.")

@bot.tree.command(name="afk", description="Hidupkan atau matikan auto-reply AFK.")
@app_commands.describe(enabled="True untuk hidupkan, False untuk matikan")
async def afk(interaction: discord.Interaction, enabled: bool):
    if not is_manager(interaction):
        return await interaction.response.send_message("Perlu permission Manage Server untuk guna command ini.", ephemeral=True)
    bot.afk_enabled = enabled
    await interaction.response.send_message(f"Mod AFK {'dihidupkan' if enabled else 'dimatikan'}.")

@bot.tree.command(name="status", description="Semak status bot.")
async def status(interaction: discord.Interaction):
    voice = discord.utils.get(bot.voice_clients, guild=interaction.guild) if interaction.guild else None
    voice_text = voice.channel.name if voice and voice.is_connected() else "Tidak berada dalam voice channel"
    await interaction.response.send_message(
        f"**AFK:** {'ON' if bot.afk_enabled else 'OFF'}\n"
        f"**Voice:** {voice_text}\n"
        f"**Bot:** Online"
    )

bot.run(TOKEN)
