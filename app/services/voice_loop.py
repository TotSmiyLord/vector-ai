from app.voice.listen_service import listen_and_transcribe
from app.voice.elevenlabs_service import speak
from app.services.conversation_service import process_user_input


def start_voice_chat():

    print("🎙 Push-to-talk режим")
    print("👉 ENTER → gapirish boshlash")
    print("👉 ENTER → tugatish")
    print("👉 'exit' yozib chiqish mumkin\n")

    while True:

        cmd = input("⏺ Boshlash uchun ENTER bosing: ")

        if cmd.lower() == "exit":
            print("👋 Chiqildi")
            break

        print("🎤 Gapiring... (yana ENTER bosib to‘xtatasiz)")

        text = listen_and_transcribe()

        if not text:
            print("⚠️ Hech narsa aniqlanmadi\n")
            continue

        print(f"👤 Siz: {text}")

        response = process_user_input(text)

        print(f"🤖 AI: {response}")

        speak(response, lang="uz")

        print("\n----------------------\n")