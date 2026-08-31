import discord
from discord.ext import commands
from discord import app_commands, ui

# ==========================================
# CONFIGURATION
# ==========================================
# IMPORTANT: APNA NAYA REGENERATED BOT TOKEN YAHAN PASTE KAREIN
TOKEN = "MTU0Mzg5MDkwMDk1Mjk0NDczMA.GYFypd.qgAfOLGk-qybwmQdA5cZGJ19cx2e46klW1wxQw" 
ADMIN_CHANNEL_ID = 1543886943077662740  # Paste your copied #admin-orders Channel ID here[cite: 1]
VERIFIED_ROLE_ID = 1543914653569261639  # Replace with your actual Verified Role ID

# Base prices in INR[cite: 1]
PRICES = {
    "Single Page Landing Site": 4999,
    "Multi-Page Business Site": 9999,
    "Full E-Commerce Store": 14999
}

# Currency conversion rates per 1 INR[cite: 1]
RATES = {
    "Robux": 0.96,       # Approx 960 Robux per ₹1,000 INR[cite: 1]
    "V-Bucks": 1.20,     # Approx 1,200 V-Bucks per ₹1,000 INR[cite: 1]
    "Steam": 1.0         # 1:1 Value in INR[cite: 1]
}

# Replace CLIENT_ID and REDIRECT_URI with your Discord OAuth2 URL if needed
OAUTH2_VERIFY_URL = "https://discord.com/oauth2/authorize?client_id=1543890900952944730&response_type=code&redirect_uri=https%3A%2F%2Fdiscord.com&scope=identify+connections"

# ==========================================
# 1. VERIFICATION VIEW (FIXED)
# ==========================================
class VerifyView(ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        # Dynamic Link Button add karne ka sahi tareeka:
        self.add_item(ui.Button(
            label="🔑 Verify via Discord", 
            style=discord.ButtonStyle.link, 
            url=OAUTH2_VERIFY_URL
        ))

    @ui.button(label="✅ Complete Verification", style=discord.ButtonStyle.green, custom_id="claim_verify_role_btn")
    async def claim_role(self, interaction: discord.Interaction, button: ui.Button):
        role = interaction.guild.get_role(VERIFIED_ROLE_ID)
        if role:
            if role in interaction.user.roles:
                await interaction.response.send_message("Aap pehle se verified hain! 🎉", ephemeral=True)
            else:
                await interaction.user.add_roles(role)
                await interaction.response.send_message("Verification successful! AAPKO Verified Role de diya gaya hai. 🚀", ephemeral=True)
        else:
            await interaction.response.send_message("Verified Role ID sahi set nahi hai. Server admin se contact karein.", ephemeral=True)
# ==========================================
# 2. INTERACTIVE ORDER MODAL FORM
# ==========================================
class OrderModal(ui.Modal, title="🚀 Place Your Website Order"):
    client_name = ui.TextInput(
        label="Your Full Name",
        placeholder="e.g., John Doe",
        required=True
    )
    
    website_type = ui.TextInput(
        label="Website Type",
        placeholder="Single Page / Multi-Page / Full E-Commerce",
        required=True
    )

    payment_method = ui.TextInput(
        label="Payment Method",
        placeholder="INR Real Money / Robux / V-Bucks / Steam",
        required=True
    )

    special_requirements = ui.TextInput(
        label="Any Specific Requirements?",
        style=discord.TextStyle.paragraph,
        placeholder="Describe your project needs, design ideas, or reference links...",
        required=False
    )

    async def on_submit(self, interaction: discord.Interaction):
        inr_price = 0
        web_type_raw = self.website_type.value.strip().lower()

        # Match package type and select base price
        if "single" in web_type_raw:
            package_name = "Single Page Landing Site"
            inr_price = PRICES["Single Page Landing Site"]
        elif "ecommerce" in web_type_raw or "e-commerce" in web_type_raw or "full" in web_type_raw:
            package_name = "Full E-Commerce Store"
            inr_price = PRICES["Full E-Commerce Store"]
        else:
            package_name = "Multi-Page Business Site"
            inr_price = PRICES["Multi-Page Business Site"]

        # Calculate payment details
        payment_raw = self.payment_method.value.strip().lower()
        converted_payment_str = f"₹{inr_price:,} INR"

        if "robux" in payment_raw:
            amount = int(inr_price * RATES["Robux"])
            converted_payment_str = f"₹{inr_price:,} INR OR **{amount:,} Robux**"
        elif "vbuck" in payment_raw or "v-buck" in payment_raw:
            amount = int(inr_price * RATES["V-Bucks"])
            converted_payment_str = f"₹{inr_price:,} INR OR **{amount:,} V-Bucks**"
        elif "steam" in payment_raw:
            converted_payment_str = f"₹{inr_price:,} INR Steam Gift Card"

        # 1. Send confirmation back to the client (ephemeral message)
        user_embed = discord.Embed(
            title="✅ Order Submitted Successfully!",
            description="Thank you for choosing LaunchPulse! We have received your order details and an admin will DM you shortly.",
            color=discord.Color.blue()
        )
        user_embed.add_field(name="Selected Package", value=package_name, inline=False)
        user_embed.add_field(name="Total Estimated Price", value=converted_payment_str, inline=False)
        await interaction.response.send_message(embed=user_embed, ephemeral=True)

        # 2. Forward the order details to the private Admin Channel
        admin_channel = interaction.client.get_channel(ADMIN_CHANNEL_ID)
        if admin_channel:
            admin_embed = discord.Embed(
                title="🚨 NEW WEBSITE ORDER RECEIVED",
                color=discord.Color.green()
            )
            admin_embed.add_field(name="👤 Client Name", value=self.client_name.value, inline=True)
            admin_embed.add_field(name="🆔 Discord Tag", value=f"{interaction.user.mention} (`{interaction.user.id}`)", inline=True)
            admin_embed.add_field(name="📦 Requested Package", value=package_name, inline=False)
            admin_embed.add_field(name="💳 Preferred Payment Method", value=self.payment_method.value, inline=True)
            admin_embed.add_field(name="💰 Calculated Price", value=converted_payment_str, inline=True)
            
            if self.special_requirements.value:
                admin_embed.add_field(name="📝 Project Notes", value=self.special_requirements.value, inline=False)
            
            await admin_channel.send(content=f"Attention <@{interaction.guild.owner_id}>! New Order incoming!", embed=admin_embed)


# ==========================================
# 3. ORDER BUTTON VIEW
# ==========================================
class OrderButtonView(ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @ui.button(label="🛒 Place Order Now", style=discord.ButtonStyle.primary, custom_id="place_order_btn")
    async def open_order_modal(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_modal(OrderModal())


# ==========================================
# 4. BOT INITIALIZATION
# ==========================================
class LaunchPulseBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=discord.Intents.all())

    async def setup_hook(self):
        self.add_view(OrderButtonView())
        self.add_view(VerifyView())  # Registers persistent verification buttons

bot = LaunchPulseBot()

@bot.event
async def on_ready():
    print(f"✅ Logged in successfully as {bot.user.name}")
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash commands.")
    except Exception as e:
        print(f"Error syncing commands: {e}")

# Command 1: Setup Order Panel
@bot.command()
@commands.has_permissions(administrator=True)
async def setup_order_panel(ctx):
    """Admin command to post the order embed panel in #order-here"""
    embed = discord.Embed(
        title="🚀 LaunchPulse Web Studio - Order Panel",
        description="Ready to build your website? Click the button below to submit your details and select your preferred payment currency.",
        color=discord.Color.purple()
    )
    embed.add_field(
        name="💼 Package Pricing",
        value="• **Single Page Landing Site:** ₹4,999\n• **Multi-Page Business Site:** ₹9,999\n• **Full E-Commerce Store:** ₹14,999",
        inline=False
    )
    embed.add_field(
        name="🎮 Accepted Payment Currencies",
        value="• **Real Money / INR** (UPI, Card, Bank)\n• **In-Game Currencies** (Robux, V-Bucks, Steam Cards)",
        inline=False
    )
    await ctx.send(embed=embed, view=OrderButtonView())

# Command 2: Setup Verification Panel
@bot.command()
@commands.has_permissions(administrator=True)
async def setup_verify(ctx):
    """Admin command to post the verification panel in #verify"""
    embed = discord.Embed(
        title="🔒 Server Verification Required",
        description="Server ka full access unlock karne ke liye verification complete karein:\n\n1. **Verify via Discord** par click karke login/authorize karein.\n2. Authorization ke baad **Complete Verification** button dabayein role paane ke liye.",
        color=discord.Color.blue()
    )
    await ctx.send(embed=embed, view=VerifyView())

bot.run(TOKEN)