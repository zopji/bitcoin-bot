import discord
from discord import app_commands
import requests
import os
from datetime import datetime

# ==================== CONFIGURACIÓN ====================
GUILD_ID = 1496129217895731415  # ← Tu ID de servidor

intents = discord.Intents.default()
bot = discord.Client(intents=intents)
tree = app_commands.CommandTree(bot)

def get_btc_price():
    try:
        response = requests.get("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd")
        data = response.json()
        return float(data["bitcoin"]["usd"])
    except:
        return None

@bot.event
async def on_ready():
    print(f"✅ Bot conectado como {bot.user}")
    
    guild = discord.Object(id=GUILD_ID)
    tree.copy_global_to(guild=guild)
    await tree.sync(guild=guild)
    print(f"✅ Comando /bitcoin listo!")

@tree.command(name="bitcoin", description="Precio de Bitcoin + costo de salón")
async def bitcoin(interaction: discord.Interaction):
    if interaction.guild_id != GUILD_ID:
        await interaction.response.send_message("❌ Este bot solo funciona aquí.", ephemeral=True)
        return

    await interaction.response.defer()

    precio_btc = get_btc_price()
    if not precio_btc:
        await interaction.followup.send("❌ Error al obtener el precio.")
        return

    # Cálculos
    gpu_3090 = precio_btc * 0.5263
    gpu_2060 = precio_btc * 0.3158
    gpu_1660 = precio_btc * 0.2105

    salon_3090 = gpu_3090 * 5
    salon_2060 = gpu_2060 * 5
    salon_1660 = gpu_1660 * 10   # ← lo dejé como vos querías
    total = salon_3090 + salon_2060 + salon_1660
    reintegro = total * 0.15

    embed = discord.Embed(title="₿ Bitcoin - Costo Salón Minería", color=0xF7931A)
    embed.add_field(name="Precio Bitcoin", value=f"**${precio_btc:,.0f} USD**", inline=False)
    
    embed.add_field(name="Valor por GPU", 
                    value=f"RTX 3090 → **${gpu_3090:,.0f}**\n"
                          f"RTX 2060 → **${gpu_2060:,.0f}**\n"
                          f"GTX 1660 → **${gpu_1660:,.0f}**", inline=False)
    
    embed.add_field(name="Costo Salón Completo", 
                    value=f"3090 x5 → **${salon_3090:,.0f}**\n"
                          f"2060 x5 → **${salon_2060:,.0f}**\n"
                          f"1660 x10 → **${salon_1660:,.0f}**\n"
                          f"**TOTAL: ${total:,.0f}**", inline=False)
    
    embed.add_field(name="Reintegro 15%", 
                    value=f"**${reintegro:,.0f}**", inline=False)

    embed.set_footer(text="Datos de CoinGecko - SIDE Bot creado por nipper1337 - Los datos pueden variar en función a la cotización que use NG, como a la fluctuación del BTC, con lo cual, estos valores muy rara vez serán exactos. Nuestras sedes son: LS ID: 506 | LV: 502 - 132 - 623 | SF: 635")

    await interaction.followup.send(embed=embed)


bot.run(os.getenv("TOKEN"))