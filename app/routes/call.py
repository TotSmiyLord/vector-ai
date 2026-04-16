from fastapi import APIRouter
from app.services.conversation_service import process_user_input
from app.voice.elevenlabs_service import speak

router = APIRouter()

@router.get("/call-ai")
def call_ai(text: str = "Assalomu alaykum, qanday yordam kerak?"):

    response = process_user_input(text)
    speak(response)

    return {"ai": response}