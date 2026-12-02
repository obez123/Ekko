
import discord
from discord.ext import commands
import sqlite3
import os
import random
import time

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

db = sqlite3.connect("ekko.db")
cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id TEXT PRIMARY KEY,
    balance INTEGER DEFAULT 100
)
""")
db.commit()

def get_balance(user_id):
    cursor.execute(
        "SELECT balance FROM users WHERE user_id = ?",
        (str(user_id),)
    )
    result = cursor.fetchone()

    if result is None:
        cursor.execute(
            "INSERT INTO users (user_id, balance) VALUES (?, 100)",
            (str(user_id),)
        )
        db.commit()
        return 100

    return result[0]

def change_balance(user_id, amount):
    get_balance(user_id)
    cursor.execute(
        "UPDATE users SET balance = balance + ? WHERE user_id = ?",
        (amount, str(user_id))
    )
    db.commit()

@bot.event
async def on_ready():
    print(f"Ekko aktif: {bot.user}")

@bot.command()
async def bakiye(ctx):
    balance = get_balance(ctx.author.id)
    await ctx.send(f"💰 {ctx.author.mention}, bakiyen: **{balance} EKKO**")

@bot.command()
@commands.cooldown(1, 86400, commands.BucketType.user)
async def gunluk(ctx):
    reward = 500
    change_balance(ctx.author.id, reward)
    await ctx.send(f"🎁 Günlük ödülün: **{reward} EKKO**")

@bot.command()
@commands.cooldown(1, 60, commands.BucketType.user)
async def calis(ctx):
    reward = random.randint(50, 200)
    change_balance(ctx.author.id, reward)
    await ctx.send(f"🔨 Çalıştın ve **{reward} EKKO** kazandın!")

@bot.command()
@commands.cooldown(1, 120, commands.BucketType.user)
async def saldir(ctx, member: discord.Member):
    if member.bot or member.id == ctx.author.id:
        return await ctx.send("❌ Bu kişiye saldıramazsın!")

    get_balance(ctx.author.id)
    get_balance(member.id)

    attacker = random.randint(1, 100)

    if attacker <= 50:
        reward = min(random.randint(20, 150), get_balance(member.id))
        change_balance(member.id, -reward)
        change_balance(ctx.author.id, reward)
        await ctx.send(
            f"⚔️ Saldırı başarılı! {member.mention} oyuncusundan "
            f"**{reward} EKKO** çaldın!"
        )
    else:
        await ctx.send("💥 Saldırın başarısız oldu!")

@bot.command()
async def yardim(ctx):
    await ctx.send(
        "**🤖 EKKO KOMUTLARI**\n"
        "`!bakiye` - Bakiyeni gösterir\n"
        "`!gunluk` - Günlük ödül verir\n"
        "`!calis` - Para kazanırsın\n"
        "`!saldir @kişi` - Bir oyuncuya saldırırsın\n"
        "`!yardim` - Komutları gösterir"
    )

token = os.getenv("DISCORD_TOKEN")

if token:
    bot.run(token)
else:
    print("DISCORD_TOKEN bulunamadı!")
