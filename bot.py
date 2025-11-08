import discord
from discord import app_commands, ui
from discord.ext import commands
import datetime
import os
from keep_alive import keep_alive # <-- Import the 24/7 hosting utility

# ==============================================================================
# ⚠️ CONFIGURATION: REPLACE THIS VALUE ⚠️
# ==============================================================================
# 1. The Channel ID where admin tickets will be sent (e.g., your #logging channel)
LOGGING_CHANNEL_ID = 1412734675709071463

# 2. BOT_TOKEN is loaded securely from Replit's secrets tool using os.environ.get()
BOT_TOKEN = os.environ.get("DISCORD_BOT_TOKEN") 
# ==============================================================================


# --- Bot Setup ---
intents = discord.Intents.default()
bot = commands.Bot(command_prefix='!', intents=intents)


# --- 1. Admin Help Modal (The Popup Form) ---
class AdminHelpModal(ui.Modal, title="Submit a Request to Admin"):
    subject = ui.TextInput(
        label='Subject',
        placeholder='e.g., Server ban appeal, broken command...',
        max_length=100,
        style=discord.TextStyle.short
    )

    message = ui.TextInput(
        label='Your Detailed Message',
        placeholder='Describe your issue clearly...',
        max_length=1000,
        style=discord.TextStyle.long
    )
    
    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.send_message(
            "✅ Your request has been successfully submitted to the admin team!",
            ephemeral=True
        )
        
        # --- Channel Lookup ---
        logging_channel = interaction.client.get_channel(LOGGING_CHANNEL_ID)
        
        # Fallback: If get_channel fails, try to fetch it directly from the API
        if logging_channel is None:
            try:
                logging_channel = await interaction.client.fetch_channel(LOGGING_CHANNEL_ID)
            except (discord.NotFound, discord.Forbidden):
                print(f"ERROR: Failed to find or access logging channel with ID {LOGGING_CHANNEL_ID}")
                return

        if logging_channel is None:
            print(f"CRITICAL ERROR: Failed to find logging channel: {LOGGING_CHANNEL_ID}")
            return
        
        # --- Message Formatting ---
        user = interaction.user
        current_time = datetime.datetime.now(datetime.timezone.utc)
        
        embed = discord.Embed(
            title=":ticket: New Admin Help Request",
            description=f"**User:** {user.mention}\n**Time Submitted:** <t:{int(current_time.timestamp())}:F>",
            color=discord.Color.red()
        )
        embed.set_author(name=user.display_name, icon_url=user.display_avatar.url)
        embed.set_thumbnail(url=user.display_avatar.url)

        embed.add_field(name="Subject", value=str(self.subject), inline=False)
        embed.add_field(name="Message", value=str(self.message), inline=False)
        
        embed.set_footer(text=f"User ID: {user.id}")
        
        # Send the final ticket message
        await logging_channel.send(
            content=f"New Admin Ticket from **{user.mention}**",
            embed=embed
        )


# --- 2. Help Panel View (The Buttons) ---
class HelpPanelView(ui.View):
    def __init__(self):
        super().__init__(timeout=180)

    # Button 1: Invite troubleshooting
    @ui.button(label="My invite isn't working!", style=discord.ButtonStyle.danger, emoji="🔗")
    async def invite_button_callback(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.defer(thinking=True, ephemeral=True)
        
        channel = interaction.channel
        member = interaction.user
        
        try:
            new_invite = await channel.create_invite(
                max_age=3600, 
                max_uses=1, 
                reason=f"Invite requested by {member.name} via Help Panel."
            )
            
            await member.send(
                f"Hello {member.name}! Here is your **new, single-use invite link** for the server: \n"
                f"🔗 **{new_invite.url}**\n"
                f"This link will expire in 1 hour."
            )
            
            await interaction.followup.send(
                "✅ A new, 1-hour invite link has been **sent to your DMs**!",
                ephemeral=True
            )
            
        except discord.Forbidden:
            await interaction.followup.send(
                "❌ Error: I do not have permission to create invite links in this channel.",
                ephemeral=True
            )
        except Exception as e:
            await interaction.followup.send(
                f"❌ An unexpected error occurred: {e}",
                ephemeral=True
            )

    # Button 2: Admin Help (Triggers the Modal)
    @ui.button(label="I need help from an Admin!", style=discord.ButtonStyle.secondary, emoji="🧑‍💻")
    async def admin_help_callback(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_modal(AdminHelpModal())


# --- 3. Events and Slash Command ---
@bot.event
async def on_ready():
    print(f'🤖 Logged in as {bot.user} (ID: {bot.user.id})')
    # Sync the slash commands globally when the bot starts
    await bot.tree.sync()
    print('✅ Slash Commands Synced!')
    print('------')

@bot.tree.command(name="help_panel", description="Displays the utility help panel with interactive buttons.")
async def help_panel_command(interaction: discord.Interaction):
    await interaction.response.send_message(
        "**👋 Welcome to the Utility Bot Help Panel!**\n"
        "Please select an option below:",
        view=HelpPanelView()
    )

# 4. Run the bot
if __name__ == "__main__":
    # Start the web server to keep the bot alive on Replit
    keep_alive() 
    
    # Check if token was successfully loaded before running
    if BOT_TOKEN:
        bot.run(BOT_TOKEN)
    else:

        print("ERROR: DISCORD_BOT_TOKEN environment variable not set. Please set it in Replit Secrets.")
