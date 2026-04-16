from app.ai.openai_service import generate_uz_response
from app.config.db import SessionLocal
from app.models.message import Message


def process_user_input(text: str, session_id: str = "default"):

    if not text or len(text.strip()) < 2:
        return "Iltimos, yana takrorlang"

    text = text.strip()

    db = SessionLocal()

    try:
        # 🔥 выход
        if any(word in text.lower() for word in ["xayr", "bye", "пока"]):
            return "Xayr!"

        print(f"[USER]: {text}")

        # 🔥 получаем историю
        messages = (
            db.query(Message)
            .filter_by(session_id=session_id)
            .order_by(Message.id)
            .all()
        )

        history = [
            {"role": m.role, "content": m.content}
            for m in messages[-10:]
        ]

        # 🔥 добавляем user в историю
        history.append({"role": "user", "content": text})

        print("⏳ AI o‘ylayapti...")

        response = generate_uz_response(history)

        if not response:
            response = "Kechirasiz, tushunmadim."

        print(f"[AI]: {response}")

        # 🔥 сохраняем в БД
        db.add(Message(
            session_id=session_id,
            role="user",
            content=text
        ))

        db.add(Message(
            session_id=session_id,
            role="assistant",
            content=response
        ))

        db.commit()

        return response

    finally:
        db.close()