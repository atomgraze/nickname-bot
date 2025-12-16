import discord
from discord import ui
from discord.ext import commands
import os

# --- Configuration ---
TOKEN = os.environ.get('DISCORD_TOKEN')
MEMBER_ROLE_ID = 1450346946765262979  # Replace with the ID of the role to give after they set a name

# --- Bot Setup ---
intents = discord.Intents.default()
intents.members = True
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

# --- 1. The Popup Form (Modal) ---
class NicknameModal(ui.Modal, title='Set Your Nickname'):
    # The text box inside the popup
    name_input = ui.TextInput(
        label='What should we call you?',
        placeholder='e.g. John Doe, GamerTag123',
        min_length=2,
        max_length=32,
        style=discord.TextStyle.short
    )

    async def on_submit(self, interaction: discord.Interaction):
        # This runs when they click "Submit" on the popup
        new_nick = self.name_input.value
        user = interaction.user
        
        try:
            # 1. Change Nickname
            await user.edit(nick=new_nick)
            
            # 2. Give Role (Unlock the server)
            # We need to fetch the role object first
            role = interaction.guild.get_role(MEMBER_ROLE_ID)
            if role:
                await user.add_roles(role)
                response_msg = f"✅ Success! Your nickname is now **{new_nick}**. Welcome to the server!"
            else:
                response_msg = f"✅ Nickname set to **{new_nick}**, but I couldn't find the Member role to give you."

            # Respond only to the user (ephemeral=True makes it invisible to others)
            await interaction.response.send_message(response_msg, ephemeral=True)

        except discord.Forbidden:
            await interaction.response.send_message("❌ I don't have permission to change your nickname or role. Please contact an admin.", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(f"❌ Something went wrong: {e}", ephemeral=True)

# --- 2. The Button View ---
class SetupView(ui.View):
    def __init__(self):
        super().__init__(timeout=None) # Timeout=None ensures the button never stops working

    @ui.button(label="Set Nickname & Join", style=discord.ButtonStyle.green, emoji="📝", custom_id="persistent_nick_btn")
    async def open_modal_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        # When button is clicked, open the Modal
        await interaction.response.send_modal(NicknameModal())

# --- 3. Events & Commands ---
@bot.event
async def on_ready():
    # We add the view to the bot on startup so it listens for clicks even after a restart
    bot.add_view(SetupView()) 
    print(f'Logged in as {bot.user}')

@bot.command()
@commands.has_permissions(administrator=True)
async def setup(ctx):
    """
    Type !setup in your welcome channel to post the button.
    Only needs to be done once.
    """
    embed = discord.Embed(
        title="👋 Welcome to the Server!",
        description="To gain access to the rest of the channels, please click the button below to set your nickname.",
        color=discord.Color.blue()
    )
    await ctx.send(embed=embed, view=SetupView())

# --- Run ---
bot.run(TOKEN)