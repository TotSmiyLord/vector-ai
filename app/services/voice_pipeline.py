import shutil
import uuid
import os
from openai import OpenAI
import subprocess
import time
import random

from app.bank.service import start_bank_call, handle_bank_message, sessions
from app.voice.elevenlabs_service import speak

client = OpenAI()

last_bot_response = ""
last_interaction_time = 0


# =========================
# 🔒 SAFE AUDIO
# =========================
def safe_audio(path):
    fallback = "/tmp/silence.ulaw"

    if not os.path.exists(path):
        return fallback

    if os.path.getsize(path) < 100:
        return fallback

    return path


# =========================
# 🧹 CLEAN TEXT
# =========================
def clean_text(text: str):
    text = text.lower().strip()

    replacements = {
        "ı": "i", "ş": "sh", "ğ": "g",
        "ö": "o", "ü": "u"
    }

    for k, v in replacements.items():
        text = text.replace(k, v)

    return "".join(c for c in text if c.isalnum() or c.isspace())


# =========================
# 🔢 NUMBERS
# =========================
def normalize_numbers(text: str):
    numbers = {
        "nol": "0", "bir": "1", "ikki": "2",
        "uch": "3", "tort": "4", "besh": "5",
        "olti": "6", "yetti": "7",
        "sakkiz": "8", "toqqiz": "9",
    }

    for k, v in numbers.items():
        text = text.replace(k, v)

    return text


# =========================
# 🚫 NOISE (МЯГКИЙ)
# =========================
def is_noise(text: str):

    if any(c.isdigit() for c in text):
        return False

    if len(text) < 2:
        return True

    bad_patterns = [
        "uzbektilidagap",
        "faqatozbek",
        "tilidagi",
        "nutq",
        "faqat",
    ]

    if any(p in text for p in bad_patterns):
        return True

    return False


# =========================
# 🇺🇿 LANGUAGE (МЯГКИЙ)
# =========================
def is_uzbek(text: str):

    if len(text) <= 4:
        return True

    if any(c.isdigit() for c in text):
        return True

    vowels = set("aeiou")
    vowel_count = sum(1 for c in text if c in vowels)

    return vowel_count >= 2


# =========================
# 🔁 ECHO
# =========================
def is_echo(text):
    global last_bot_response

    if not last_bot_response:
        return False

    if len(text) < 5:
        return False

    return text in last_bot_response


# =========================
# 🎭 HUMAN TOUCH
# =========================
def add_human_touch(text: str):

    if "assalomu alaykum" in text.lower():
        return text

    fillers = [
        "Tushundim...",
        "Bir soniya...",
        "Hozir tekshiraman..."
    ]

    if random.random() < 0.2:
        return random.choice(fillers) + " " + text

    return text


# =========================
# ⏱ DELAY
# =========================
def human_delay(text):

    if len(text) < 20:
        time.sleep(0.2)
    elif len(text) < 60:
        time.sleep(0.5)
    else:
        time.sleep(0.8)


# =========================
# 📞 MAIN
# =========================
async def process_call(audio, phone, call_id):

    global last_bot_response, last_interaction_time

    session_id = call_id

    print("📞 SESSION:", session_id)

    # =========================
    # 🆕 СТАРТ СЕССИИ (БЕЗ RETURN)
    # =========================
    if session_id not in sessions:
        print("🆕 START SESSION")
        start_bank_call(phone, session_id)

    # =========================
    # 📥 СОХРАНЕНИЕ
    # =========================
    input_path = f"/tmp/{uuid.uuid4()}.wav"

    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(audio.file, buffer)

    if os.path.getsize(input_path) < 2000:
        return safe_audio("/tmp/silence.ulaw")

    # =========================
    # 🎧 CONVERT
    # =========================
    converted_path = f"/tmp/{uuid.uuid4()}_stt.wav"

    subprocess.run([
        "ffmpeg", "-y",
        "-i", input_path,
        "-ar", "16000",
        "-ac", "1",
        "-acodec", "pcm_s16le",
        converted_path
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    if not os.path.exists(converted_path):
        return safe_audio("/tmp/silence.ulaw")

    # =========================
    # 🎤 STT
    # =========================
    try:
        with open(converted_path, "rb") as f:
            transcript = client.audio.transcriptions.create(
                model="gpt-4o-transcribe",
                file=f,
                prompt="Uzbek tilida gap"
            )

        text = clean_text(transcript.text)
        text = normalize_numbers(text)

    except Exception as e:
        print("❌ STT ERROR:", e)
        return safe_audio("/tmp/silence.ulaw")

    print("🗣:", text)

    # =========================
    # 🚫 NOISE (НЕ БЛОКИРУЕМ)
    # =========================
    if is_noise(text):
        print("⚠️ NOISE DETECTED (ignored)")

    # =========================
    # 🔁 ECHO
    # =========================
    if is_echo(text):
        print("🔁 ECHO")
        return safe_audio("/tmp/silence.ulaw")

    # =========================
    # 🌐 LANGUAGE (НЕ БЛОКИРУЕМ)
    # =========================
    if not is_uzbek(text):
        print("⚠️ NON-UZBEK (allowed)")

    # =========================
    # 💬 DIALOG
    # =========================
    response = handle_bank_message(text, session_id)

    response = add_human_touch(response)

    print("🤖:", response)

    human_delay(response)

    last_bot_response = response.lower()

    out = "/tmp/output.ulaw"
    speak(response, out)

    return safe_audio(out)