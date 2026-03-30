import discord
from discord.ext import commands
import os
import asyncio
from dotenv import load_dotenv
from database import init_db

load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

class EconomyBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix='!', intents=discord.Intents.default())

    async def setup_hook(self):
        # 1. Initialize Database
        await init_db()
        print("Database initialized.")

        # 2. Load Cogs (Extensions)
        # Iterates through files in the 'cogs' folder
        for filename in os.listdir('./cogs'):
            if filename.endswith('.py'):
                try:
                    await self.load_extension(f'cogs.{filename[:-3]}')
                    print(f"Loaded extension: {filename}")
                except Exception as e:
                    print(f"Failed to load {filename}: {e}")

        # 3. Setup User Install Apps (use anywhere)
        # Must set on BOTH top-level commands/groups AND their subcommands
        if hasattr(discord, 'AppIntegrationType'):
            installs = discord.app_commands.AppInstallationType(guild=True, user=True)
            contexts = discord.app_commands.AppCommandContext(
                guild=True,
                dm_channel=True,
                private_channel=True
            )
            
            # Set on all top-level items (Commands AND Groups)
            for cmd in self.tree.get_commands():
                cmd.allowed_installs = installs
                cmd.allowed_contexts = contexts
                print(f"  Set user-install on: /{cmd.name}")
            
            # Also set on all subcommands inside groups
            for cmd in self.tree.walk_commands():
                cmd.allowed_installs = installs
                cmd.allowed_contexts = contexts
        
        # 4. Sync Slash Commands
        await self.tree.sync()
        print("Slash commands synced globally with User App support!")

    async def on_ready(self):
        print(f'Logged in as {self.user} (ID: {self.user.id})')

        # Instant sync: push commands to every guild the bot is in
        for guild in self.guilds:
            try:
                self.tree.copy_global_to(guild=guild)
                await self.tree.sync(guild=guild)
                print(f"  Synced commands to: {guild.name} ({guild.id})")
            except Exception as e:
                print(f"  Failed to sync to {guild.name}: {e}")
        
        print(f"Instant sync complete for {len(self.guilds)} guild(s)!")

bot = EconomyBot()

if __name__ == "__main__":
    if TOKEN:
        bot.run(TOKEN)
    else:
        print("Error: DISCORD_TOKEN not found in .env file.")