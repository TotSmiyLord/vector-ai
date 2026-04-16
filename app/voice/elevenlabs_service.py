from elevenlabs.client import ElevenLabs
import os
import subprocess
from dotenv import load_dotenv

load_dotenv()

print("🔑 ELEVEN KEY:", os.getenv("ELEVEN_API_KEY")[:10])

client = ElevenLabs(api_key=os.getenv("ELEVEN_API_KEY"))

VOICE_ID = "9hYRPahFpMVRv4cXq6wi"


# =========================
# 🔢 NUMBERS → UZBEK
# =========================
def numbers_to_uzbek(text: str):
    replacements = {
        "0": "nol",
        "1": "bir",
        "2": "ikki",
        "3": "uch",
        "4": "to‘rt",
        "5": "besh",
        "6": "olti",
        "7": "yetti",
        "8": "sakkiz",
        "9": "to‘qqiz",
    }

    result = ""

    for c in text:
        if c in replacements:
            result += replacements[c] + " "
        else:
            result += c

    return result


# =========================
# 🔊 TTS
# =========================
def speak(text: str, output_path: str):

    try:
        text = numbers_to_uzbek(text)

        print("🎤 USING VOICE:", VOICE_ID)
        print("🗣 TEXT FULL:", text)

        audio = client.text_to_speech.convert(
            text=text,
            voice_id=VOICE_ID,
            model_id="eleven_turbo_v2",
            output_format="mp3_44100_128"
        )

        temp_mp3 = "/tmp/temp.mp3"

        with open(temp_mp3, "wb") as f:
            for chunk in audio:
                if isinstance(chunk, bytes):
                    f.write(chunk)

        if not os.path.exists(temp_mp3) or os.path.getsize(temp_mp3) < 1000:
            raise Exception("Empty audio")

        cmd = [
            "ffmpeg",
            "-y",
            "-i", temp_mp3,
            "-ar", "8000",
            "-ac", "1",
            "-f", "mulaw",
            output_path
        ]

        result = subprocess.run(cmd, capture_output=True)

        if result.returncode != 0:
            print("❌ FFMPEG ERROR:", result.stderr.decode())
            raise Exception("FFMPEG FAILED")

        print("✅ TTS READY:", output_path)

    except Exception as e:
        print("❌ TTS ERROR FULL:", repr(e))

        fallback = "/tmp/silence.ulaw"

        if os.path.exists(fallback):
            subprocess.run(["cp", fallback, output_path])
            print("🔇 FALLBACK: silence used")
        else:
            subprocess.run([
                "ffmpeg",
                "-f", "lavfi",
                "-i", "anullsrc=r=8000:cl=mono",
                "-t", "1",
                "-f", "mulaw",
                output_path
            ])