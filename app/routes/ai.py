from fastapi import APIRouter
from app.controllers.ai_controller import handle_demo_ai

from fastapi.responses import FileResponse
from app.services.conversation_service import process_user_input
from app.voice.elevenlabs_service import speak
import os

router = APIRouter()

@router.get("/ai")
def ai(text: str):
    return handle_demo_ai(text)





@router.get("/ai-voice")
def ai_voice(text: str):
    response = process_user_input(text)

    # генерим mp3
    speak(response)

    # 🔥 конвертируем в wav (через ffmpeg)
    os.system("ffmpeg -y -i output.mp3 -ar 8000 -ac 1 /var/lib/asterisk/sounds/ai.wav")
    return FileResponse("/tmp/ai.wav", media_type="audio/wav")