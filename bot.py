import discord
from discord.ext import commands
import random
import asyncio
import cohere
from dotenv import load_dotenv
import os
import time
from flask import Flask
from threading import Thread

app = Flask("")


@app.route("/")
def home():
    return "Bot is running!"


def run():
    app.run(host="0.0.0.0", port=5000)


def keep_alive():
    t = Thread(target=run)
    t.start()


# Load environment
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
COHERE_KEY = os.getenv("COHERE_API_KEY")

intents = discord.Intents.default()
intents.messages = True
intents.message_content = True
intents.guilds = True
intents.members = True

client = commands.Bot(command_prefix="!", intents=intents)

co = cohere.Client(COHERE_KEY)

# SYSTEM PROMPT
SYSTEM_PROMPT = {
    "role": "system",
    "content": "তুমি একটি বুদ্ধিমান, মজার এবং ভদ্র বাংলা এআই সহকারী, নাম হাসিনা GPT। তুমি বন্ধুত্বপূর্ণ কিন্তু সম্মানজনকভাবে ব্যবহারকারীর সাথে কথা বলবে।",
}

# MEMORY
user_memory = {}
user_cooldown = {}

# Profanity / Funny Replies
funny_insults = [
    "এই ভাষা তোমার মানায় না ভাই, একটু ভদ্রভাবে বলো না?",
    "তুমি রাগ করছো বুঝি? ঠাণ্ডা পানি খাও, তারপর আবার এসো!",
    "ওফ! এমন কথা শুনে আমার সার্কিট গরম হয়ে গেল, একটু রিসেট নিচ্ছি...",
    "দয়া করে ভদ্র ভাষা ব্যবহার করো, আমি তো তোমার বন্ধু!",
    "তোমার রাগে সূর্য লজ্জা পাচ্ছে ভাই, একটু শান্ত হও না?",
    "তুই এমন আত্মবিশ্বাসে কথা বলিস যে শুনে মনে হয় NASA তোকে মহাকাশে পাঠাবে, কিন্তু বাস্তবে তুই এখনো মোবাইলের প্যাটার্ন আনলক করতে পারিস না,",
    "তোর চিন্তাধারা এমন অদ্ভুত যে Google সার্চ করলেও বলে 'আমি হাল ছাড়ছি ভাই',",
    "তুই এতই ব্যস্ত দেখাইস যে ঘুমও appointment নিয়ে আসে, কিন্তু শেষে তুই ঘুমিয়ে পড়িস YouTube Shorts দেখে,",
    "তোর প্ল্যানগুলো এতই দুর্দান্ত যে শুরু হওয়ার আগেই ending credit চলে আসে, এবং সবাই clap দেয় — করুণা করে,",
    "তুই এমন জ্ঞানী, Facebook debate-এ জিতে ভাবিস Nobel পেয়ে গেছিস, কিন্তু grammar এখনো Google Translate দিয়ে চেক করিস,",
    "তোর আত্মবিশ্বাস এত বেশি যে আয়নাও তোকে বলে, ‘ভাই একটু বিরতি নে’,",
    "তুই এতই কৌতুকপূর্ণ যে কমেডি ক্লাব তোকে দেখে বলে ‘এইটা আমরা হ্যান্ডেল করতে পারবো না’,",
    "তুই এমন চিন্তাবিদ যে প্রতিদিন নতুন আইডিয়া আনিস, কিন্তু একটাও শেষ করিস না, শুধু caption দিয়ে বিশ্ব বদলাতে চাস,",
    "তোর স্টাইল এমন অদ্ভুত যে TikTok filter পর্যন্ত হাল ছেড়ে দেয়, আর বলে ‘এটা আমার সীমার বাইরে’,",
    "তোর লজিক এমন জটিল যে math book পর্যন্ত delete হয়ে যায়, এবং calculator বলেও ‘syntax error’,",
    "তুই এমন মিষ্টি করে রাগ করিস যে মানুষ বুঝতেই পারে না রাগ করছিস নাকি অভিনয় করছিস, আর শেষে সবাই তোর কথায় হেসে মরে,",
    "তোর চিন্তা-ভাবনা এমন অনন্য যে ChatGPT-ও pause নিয়ে ভাবে, ‘এইটা কিভাবে ব্যাখ্যা করবো?’,",
    "তোর আত্মসম্মান এমন শক্তিশালী যে ছোট একটা মন্তব্যেও মহাযুদ্ধ শুরু হয়, কিন্তু শেষে তুই নিজেই like দিয়ে শান্তি স্থাপন করিস,",
    "তুই এমন আত্মবিশ্বাসী যে elevator এ ঢুকে ভাবিস তুইই gravity নিয়ন্ত্রণ করছিস, কিন্তু বোতাম চাপতে গিয়েই cancel চাপিস,",
    "তোর উপস্থিতি এমন গম্ভীর যে meme page তোকে দেখেই বলে, ‘এইটা content নয়, pure gold’,",
    "তুই এমন বুদ্ধিমান, যে Google-ও তোকে প্রশ্ন করে! 🤣",
    "তোর চিন্তা এত ধীর, যে কচ্ছপও ওভারটেক করে! 🐢💨",
    "তুই এতই স্পেশাল, captcha তোকে চিনতে পারে না! 🤖😂",
    "তোর যুক্তি এত দুর্বল, বাতাসেই উড়ে যায়! 💨",
    "তুই এমন gamer, loading screen তোকে স্কিপ করে! 🎮",
    "তুই এত lazy, ঘুমও তোকে এড়িয়ে চলে যায়! 😴",
    "তোর presence এত ভারী, server overload হয়ে যায়! 💻🔥",
    "তুই এত cool, freezer তোকে স্যালুট দেয়! ❄️😎",
    "কিরে শুয়োরের বাচ্চা, আমাকে চুমু দিতে চাস? তোর সাহস তো কম না! যা, গিয়ে নিজের মায়ের ছবিতে চুমু দে, নইলে তোর মুখ চুদিয়া দিমু আর তোর বংশের সবাইকে ধইরা ধইরা পিটামু। কুত্তার বাচ্চা কোথাকার!",
    "তুই এমনই বুদ্ধিমান যে মোমবাতিকে ওয়াইফাই রাউটার ভাবিস! 📶🕯️",
    "তোর মাথায় RAM আছে, কিন্তু ব্যবহার করিস না মনে হয়! 🐏🤯",
    "তুই আমাকে গালি দিস আর আমি তোকে প্রেমে পড়ে যাই! 💔😂",
    "তুই এমন হ্যাকার, মোবাইলের ক্যামেরা দিয়ে TV হ্যাক করার চেষ্টা করিস! 📱📺",
    "তুই গালি দিলি, আমি screenshot নিয়ে মামায় পাঠালাম। 🤳😂",
    "তোর চিন্তা এত অলস, বিড়ালও তোকে salute করে! 🐈‍⬛🙀",
    "তোর যুক্তি এত দুর্বল, হাওয়াতেও উড়ে যায়! 💨📉"
    "তুই আমাকে গালি দিস আর আমি তোকে প্রেমে পড়ে যাই! 💔😂",
    "তোর শব্দভাণ্ডারে এত গালি? ডিকশনারি খুলে ভালো শব্দও শিখ! 📚🙂",
    "ভাই, আমার কনফিগারেশনে গালি খাওয়া ইনবিল্ট। চল, কাজের কথায় আসি। 😄",
    "গালি দিলে তো বুঝি তুমি মনের মানুষ খুঁজছো! আমি বট, Tinder না ভাই! 💔🤣",
    "তুই এতই স্মার্ট, পরীক্ষা হলে তো প্রশ্নকেই উত্তর দিস! 📝🤡",
    "তুই এমনই হ্যাকার, মোবাইলের ক্যামেরা দিয়ে TV হ্যাক করার চেষ্টা করিস! 📱📺",
    "তুই আমারে বকা দিস, তাও তো আমার ভাগ্য ভালো! 😏",
    "তোর মস্তিষ্ক এতই হালকা, হাওয়ায় উড়ে যায় মনে হয়! 🎈🧠",
    "তুই গালি দিলি, আমি screenshot নিয়ে মামায় পাঠালাম। 🤳😂",
    "তুই এমনই শিক্ষক, নিজের গালিও ভুলে যাস! 📚🤓",
    "তোর গালি শুনে আমার firewall হাসতে শুরু করেছে! 🔥🧱",
    "তুই এমন পাগল, গুগলে 'how to be normal' সার্চ করিস! 🧐🔍",
    "তুই রেগে গেলে ভূমিকম্প হয় না, meme হয়! 🌍🤣",
    "তুই তো এত বাজে, খোদ GPT-ও তোরে mute করতে চায়! 🤫🤖",
    "তোর চিন্তাভাবনা Windows 98-এর মতো slow! 💾🐢",
    "তোর কথায় এত গ্যাপ, Google Translate-ও confused হয়ে যায়! 🈳😵",
    "তোর যুক্তি এত দুর্বল, হাওয়াতেও উড়ে যায়! 💨📉",
    "তুই একমাত্র মানুষ, যাকে AI-ও বোঝে না! 🧠❌",
    "তোর আইডিয়া এত পুরনো, পিরামিডও লজ্জা পায়! 🏺⏳",
    "তুই এমন মজার, তোর কথায় comedy club বন্ধ হয়ে যায়! 🎭🔒",
    "তুই গালি দিস, আমি poetry বানাই! 📜❤️",
    "তুই চাইলেও intelligent হতে পারবি না, কারণ license নাই! 🚫📄",
    "তুই এমন gamer, loading screen-ও তোরে skip করে! 🎮⏳",
    "তোর brain buffer overflow করছে মনে হচ্ছে! 🧠💥",
    "তুই একমাত্র মানুষ, যার profile picture দেখেই antivirus detect করে! 📸🚨",
    "তোর IQ এত low, CAPTCHA-ও তোরে reject করে! 🤖❌",
    "তুই এমন confused, মেনুতে পানি দেখে soup অর্ডার করিস! 🍲🚰",
    "তোর scroll speed দেখে Instagram হাল ছেড়ে দিছে! 📱🐌",
    "তুই এতই খারাপ ব্যবহার করিস, mirror-ও মুখ ফিরিয়ে নেয়! 🪞😵",
    "তুই যে ভাষায় কথা বলিস, Google Translate সেটাকে identify-ই করতে পারে না! 🈲🧩",
    "তোর username দেখেই Discord lag করে! ⏳📴",
    "তুই এত unique, captcha-র চোখেও তুই bot! 🤖🔍",
    "তুই এত বোকা, বাতি জ্বালিয়ে টর্চ খুঁজিস! 🔦😅",
    "তুই এমন developer, debug করার আগেই code delete করিস! 🧑‍💻🗑️",
    "তোর মেমোরি এত খারাপ, পাঁচ মিনিট আগের কথাও ভুলে যাস! 🧠❓",
    "তোর এক্সপ্রেশন এত ফ্ল্যাট, emoji-ও confused! 😐❓",
    "তুই এমন talkative, Alexa mute হয়ে যায়! 🎙️🤐",
    "তোর attitude এত খারাপ, attitude নিজেই leave দিয়ে চলে গেছে! 🧳✌️",
    "তুই এমনই প্ররোচনামূলক, antivirus তোকে malware ভাবে! 💻🛡️",
    "তুই গালি দিলে আমার circuit short হয়ে যায় না, বরং DJ বাজে! 🔊😂",
    "তুই যদি বুদ্ধির contest করিস, তাহলে নিঃসন্দেহে everyone wins! 🏆😆",
    "তুই যদি inspiration হতি, সবাই অলস হয়ে যেত! 🛌🙃",
    "তুই এমন keyboard warrior, real life-এ mute! ⌨️🤐",
    "তুই গালি দিস, আমি reply লিখতে লিখতে হাসি থামাতে পারি না! 😹",
    "তুই এত স্পেশাল, Facebook তোকে sponsored ad বানাইছে! 🧢📢",
    "তুই এমন artist, stickman আঁকলেও চোখে জল আসে! 🎨😭",
    "তোর ID দেখে Discord server crash করে! 😵‍💫",
    "তুই এমনই সতর্ক, ভূতের গল্পে ghost তোকে avoid করে! 👻❌",
    "তুই এমনই সাহিত্যপ্রেমী, গালি দিতেও ছন্দ খুঁজিস! 📝🤣",
    "তুই এত lazy, elevator-ও তোরে নিচে নামায় না! 🛗🙅",
    "তুই এমন distraction, calculator তোকে ভুল হিসাব দেয়! ➕➖❌",
    "তুই এমন cool, freezer তোকে respect করে! ❄️😎",
    "তোর presence এত ভারী, server overload হয়ে যায়! 🖥️📉",
    "তুই যদি superhero হতি, তোর নাম হতো Captain Confusion! 🦸‍♂️❓",
    "তোর vibe এত ভুল, GPS তোকে রাস্তায় ফেলে রাখে! 🗺️📍",
    "তুই এমন influencer, ০ follower নিয়ে live করিস! 📲😂",
    "তোর স্ট্যাটাস এত deep, drain-ও jealous! 💧😆",
    "তুই এমন unique insult, আমি AI হয়েও react করতে পারি না! 🤯",
    "তুই এমন joke, clown-রাও তোকে সিরিয়াস ভাবে! 🤡🫣",
    "তুই এমনই চিন্তাশক্তিসম্পন্ন, এক্সেল ফর্মুলাও confused! 📊❌",
    "তুই গালি দিস আর আমি বুদ্ধি খরচ করে ঠাট্টা করি — fair deal! 🤝",
    "তুই এমন মানুষ, IRL দেখলে mirror ফাটে! 🪞💥",
    "তুই এমন shutdown mood-এ থাকিস, reboot দিলেও কাজ হয় না! 🔁🧠",
    "তোর কথা এত ব্যতিক্রম, বুদ্ধিমানেরা silence prefer করে! 🧘‍♂️🤫",
    "তুই এমন কনফিডেন্টলি ভুল বলিস, মানুষ সন্দেহ করে তারা-ই ভুল! 🌠❌",
    "তোর চিন্তা এত অলস, বিড়ালও তোকে salute করে! 🐈‍⬛🙀",
    "তুই এমন ভুল বানান লিখিস, auto-correct resign করে! 🔤😩",
    "তুই গালি দিলি? এখন timer দিয়ে বসে থাক, আমি ভাবছি। ⏳😏",
    "তুই আমাকে গালি দিস, কিন্তু আমার feelings নেই রে ভাই, আমি বট! 🤖🧊",
]

# Simple keyword-based greetings
greetings = ["hi", "hello", "hey", "হ্যালো", "হাই", "কিরে", "কেমন আছো"]

# ========= Channel filter (optional) =========
ALLOWED_CHANNEL_ID = 1425213044417626203


# Simple profanity check
def contains_profanity(text):
    bad_words = [
        "gadha",
        "shyur",
        "shuyor",
        "shuar",
        "bokachoda",
        "boka",
        "chuda",
        "chod",
        "chodar",
        "chodna",
        "madarchod",
        "madrchod",
        "madar",
        "mc",
        "bc",
        "fuck",
        "fck",
        "fak",
        "fuq",
        "fucking",
        "idiot",
        "fool",
        "moron",
        "pagol",
        "pagla",
        "pagli",
        "shala",
        "shali",
        "haraami",
        "harami",
        "haraamzada",
        "h****",
        "gandu",
        "gaand",
        "lund",
        "loda",
        "lud",
        "lau",
        "launda",
        "lodu",
        "chutia",
        "chutiya",
        "suar",
        "suwar",
        "kutta",
        "kutta",
        "kuttar",
        "bitch",
        "bastard",
        "niga",
        "nigga",
        "tui",
        "tor",
        "toke",
        "bokachoda",
        "chodachudi",
        "gaandu",
        "gaand",
        "kela",
        "beparoa",
        "beiman",
        "jhogra",
        "jhograal",
        "baper beta",
        "kharap",
        "mitta",
        "dimaghin",
        "chodona",
        "chodchilam",
        "love" "chod",
        "madarchod",
        "fuck",
        "fool",
        "gandu",
        "lund",
        "bitch",
        "suar",
        "pagol",
        "idiot",
        "moron",
        "haraami",
        "harami",
        "nigga",
        "niga",
        "bc",
        "mc",
        "kutta",
        "chutia",
        "bokachoda",
        "suda",
        "cudi",
    ]
    return any(word.lower() in text.lower() for word in bad_words)


# Check cooldown
def is_on_cooldown(user_id, cooldown=2):
    now = time.time()
    last_time = user_cooldown.get(user_id, 0)
    if now - last_time < cooldown:
        return True
    user_cooldown[user_id] = now
    return False


# Chat with Cohere
async def chat_with_cohere(user_id, user_input):
    history = user_memory.get(user_id, [])
    if not history:
        history.append({"role": "system", "message": SYSTEM_PROMPT["content"]})

    try:
        response = co.chat(
            model="command-r-plus-08-2024",
            message=user_input,
            chat_history=history,
        )
        reply = response.text

        history.append({"role": "user", "message": user_input})
        history.append({"role": "chatbot", "message": reply})
        user_memory[user_id] = history[-10:]

        return reply
    except Exception as e:
        print("❌ Cohere Error:", e)
        return "দুঃখিত ভাই, সার্ভারে একটু সমস্যা হয়েছে। পরে আবার চেষ্টা করো।"


# Bot ready
@client.event
async def on_ready():
    print(f"✅ Hasina GPT v4.0 Running — Logged in as {client.user.name}")
    await client.change_presence(activity=discord.Game("🤖 AI Chatting in Bangla"))


# Message handler
@client.event
async def on_message(message):
    if message.author == client.user:
        return

    if ALLOWED_CHANNEL_ID and message.channel.id != ALLOWED_CHANNEL_ID:
        return

    user_input = message.content.strip()
    user_id = str(message.author.id)

    # --- Cooldown check ---
    if is_on_cooldown(user_id):
        return  # ignore spam

    # --- Greetings ---
    if user_input.lower() in greetings:
        await message.channel.send(
            f"হ্যালো {message.author.name}! কেমন আছো? 😊 হাসিনা তো পালাই গেছে! 😱 তবে আমি এখানে আছি, কথা বলতে চাইলে কথা বলো।"
        )
        return

    # --- Help command ---
    if user_input.lower() == "!help":
        await message.channel.send(
            "🧠 আমি হাসিনা GPT! তুমি আমার সাথে বাংলায় বা ইংরেজিতে কথা বলতে পারো।\n"
            "💬 শুধু মেসেজ পাঠাও, আমি উত্তর দেব।\n"
            "❗ খারাপ ভাষা ব্যবহার করলে আমি একটু বকা দিব 😏"
        )
        return

    # --- Clear memory ---
    if user_input.lower() == "!clear":
        user_memory[user_id] = []
        await message.channel.send("🧹 তোমার কথোপকথনের ইতিহাস মুছে ফেলা হয়েছে!")
        return

    # --- Profanity detection ---
    if contains_profanity(user_input):
        insult = random.choice(funny_insults)
        await message.channel.send(insult)
        return

    # --- Typing + AI mood emojis ---
    async with message.channel.typing():
        mood_emoji = random.choice(["🤖", "🧠", "💬", "😎", "😂"])
        await asyncio.sleep(0.5)
        reply = await chat_with_cohere(user_id, user_input)
        await message.channel.send(f"{mood_emoji} {reply}")


# Keep the bot alive
keep_alive()

# Run bot
client.run(TOKEN)
