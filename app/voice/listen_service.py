import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def listen_and_transcribe():

    fs = 16000

    print("🎤 Gapiring...")

    recording = []

    def callback(indata, frames, time, status):
        recording.append(indata.copy())

    stream = sd.InputStream(
        samplerate=fs,
        channels=1,
        dtype="float32",
        callback=callback
    )

    stream.start()

    input("⏹ ENTER bosib to‘xtating...")

    stream.stop()
    stream.close()

    if not recording:
        print("❌ No audio")
        return ""

    audio = np.concatenate(recording, axis=0)

    # 🔥 защита от искажений
    audio = np.clip(audio, -1.0, 1.0)

    # 🔥 если слишком тихо → игнор
    if np.max(np.abs(audio)) < 0.01:
        print("❌ Too quiet")
        return ""

    # 🔥 конвертация в норм WAV
    audio_int16 = np.int16(audio * 32767)

    write("input.wav", fs, audio_int16)

    print("⏳ AI tinglayapti...")

    try:
        with open("input.wav", "rb") as f:
            transcript = client.audio.transcriptions.create(
                model="gpt-4o-transcribe",
                file=f,
                prompt="Bu o‘zbek tilidagi nutq. Faqat o‘zbekcha, lotin yozuvida aniq yozib bering. Boshqa til aralashtirmang."
            )

        text = transcript.text.strip().lower()

        # 🔥 нормализация символов
        text = text.replace("ı", "i")
        text = text.replace("ş", "sh")
        text = text.replace("ğ", "g")
        text = text.replace("ö", "o")
        text = text.replace("ü", "u")

        # 🔥 очистка мусора
        text = "".join(c for c in text if c.isalnum() or c.isspace())

        print("🗣 Siz dedingiz:", text)

    except Exception as e:
        print("❌ STT ERROR:", e)
        return ""

    if len(text) < 2:
        return ""

    return text