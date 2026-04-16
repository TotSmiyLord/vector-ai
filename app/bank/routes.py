from fastapi import APIRouter
from app.bank.service import start_bank_call, handle_bank_message
import uuid

router = APIRouter(prefix="/bank")


# =========================
# 📞 СТАРТ ЗВОНКА
# =========================
@router.get("/start")
def start(phone: str):

    session_id = str(uuid.uuid4())  # 🔥 генерируем

    message = start_bank_call(phone, session_id)

    return {
        "session_id": session_id,
        "message": message
    }


# =========================
# 💬 ЧАТ
# =========================
@router.get("/chat")
def chat(text: str, session_id: str):
    return {
        "ai": handle_bank_message(text, session_id)
    }