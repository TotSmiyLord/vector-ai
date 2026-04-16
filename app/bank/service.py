from app.config.db import SessionLocal
from app.models.client import Client
from app.models.transaction import Transaction
from app.ai.openai_service import generate_uz_response
from app.utils.number_to_uzbek import sum_to_text
from app.utils.uzbek_to_number import uzbek_to_number  # 🔥 ДОБАВИЛИ

import time

sessions = {}


# =========================
# 🧹 AUTO CLEAN
# =========================
def cleanup_sessions():
    now = time.time()

    to_delete = []

    for sid, s in sessions.items():
        if now - s["last_activity"] > 300:
            to_delete.append(sid)

    for sid in to_delete:
        sessions.pop(sid, None)
        print(f"🧹 CLEANED SESSION: {sid}")


def normalize_phone(phone: str):
    phone = phone.replace("+", "").replace(" ", "")

    if phone.startswith("998"):
        phone = phone[3:]

    return phone


def get_client_by_phone(db, phone: str):
    phone = normalize_phone(phone)

    for c in db.query(Client).all():
        if normalize_phone(c.phone) == phone:
            return c

    return None


def start_bank_call(phone: str, session_id: str):

    db = SessionLocal()

    try:
        client = get_client_by_phone(db, phone) if phone else None

        sessions[session_id] = {
            "client_id": client.id if client else None,
            "last_activity": time.time(),
            "awaiting_card": False,

            "intent": None,
            "credit_amount": None,
            "credit_term": None,
            "credit_confirm": False,

            "history": []
        }

        if client:
            return f"Assalomu alaykum, {client.name}! Sizga qanday yordam kerak?"
        else:
            return "Assalomu alaykum! Sizga qanday yordam kerak?"

    finally:
        db.close()


def handle_bank_message(text: str, session_id: str):

    cleanup_sessions()

    session = sessions.get(session_id)

    if not session:
        return start_bank_call("", session_id)

    db = SessionLocal()

    try:
        client = None

        if session.get("client_id"):
            client = db.query(Client).filter_by(id=session["client_id"]).first()

        text = text.strip().lower()

        print("🧠 AI:", text)

        # =========================
        # TTL
        # =========================
        if time.time() - session["last_activity"] > 120:
            print("⏰ SESSION RESET")
            return start_bank_call("", session_id)

        session["last_activity"] = time.time()

        history = session.get("history", [])

        # =========================
        # EXIT
        # =========================
        if text in ["xayr", "rahmat"]:
            sessions.pop(session_id, None)
            return "Rahmat! Yaxshi kun tilayman."

        # =========================
        # 💳 CARD FLOW
        # =========================
        if session.get("awaiting_card"):

            digits = "".join([c for c in text if c.isdigit()])

            if len(digits) == 4:

                if client and digits == client.card_last4.replace(" ", ""):
                    session["awaiting_card"] = False

                    # BALANCE
                    if session.get("intent") == "balance":
                        return f"Rahmat. Sizning balansingiz: {sum_to_text(client.balance)}"

                    # OPERATIONS
                    if session.get("intent") == "operations":

                        transactions = (
                            db.query(Transaction)
                            .filter_by(client_id=client.id)
                            .order_by(Transaction.created_at.desc())
                            .limit(5)
                            .all()
                        )

                        if not transactions:
                            return "Sizda operatsiyalar topilmadi."

                        result = []

                        for t in transactions:
                            result.append(f"{t.type} {sum_to_text(t.amount)}")

                        return "Oxirgi operatsiyalar: " + ", ".join(result)

                    return "Rahmat. Ma’lumot topildi."

                else:
                    return "Karta noto‘g‘ri. Yana urinib ko‘ring."

            return "Iltimos, 4 ta raqamni ketma-ket ayting."

        # =========================
        # 💰 BALANCE
        # =========================
        if "balans" in text:
            session["awaiting_card"] = True
            session["intent"] = "balance"

            return "Bir soniya... Kartangizning oxirgi 4 raqamini ayting."

        # =========================
        # 📊 OPERATIONS
        # =========================
        if "operats" in text:
            session["awaiting_card"] = True
            session["intent"] = "operations"

            return "Oxirgi operatsiyalarni ko‘rish uchun kartangizning oxirgi 4 raqamini ayting."

        # =========================
        # 💸 CREDIT FLOW
        # =========================
        if "kredit" in text:
            session["intent"] = "credit"
            return "Qancha summa kerak?"

        # =========================
        # 👉 СУММА (🔥 ФИКС ГЛАВНЫЙ)
        # =========================
        if session.get("intent") == "credit" and not session.get("credit_amount"):

            amount = uzbek_to_number(text)

            if amount:
                session["credit_amount"] = str(amount)
                return "Qancha muddatga olmoqchisiz? (3, 6, 12 oy)"

            return "Iltimos, summani ayting."

        # =========================
        # 👉 СРОК
        # =========================
        if session.get("intent") == "credit" and session.get("credit_amount") and not session.get("credit_term"):

            if "oy" in text or any(x in text for x in ["3", "6", "12"]):

                term = "".join([c for c in text if c.isdigit()])
                session["credit_term"] = term

                amount = int(session["credit_amount"])
                months = int(term)

                percent = 0.24 / 12
                monthly_payment = int((amount * percent) / (1 - (1 + percent) ** (-months)))

                return (
                    f"Siz {sum_to_text(amount)} kreditni {months} oyga olasiz.\n"
                    f"Oylik to‘lov: {sum_to_text(monthly_payment)}.\n"
                    f"Kredit 1-2 kun ichida tasdiqlanadi.\n"
                    f"Tasdiqlaysizmi?"
                )

            return "Iltimos, muddatni ayting. Masalan: 6 oy."

        # =========================
        # 👉 ПОДТВЕРЖДЕНИЕ
        # =========================
        if session.get("intent") == "credit" and session.get("credit_term"):

            if text in ["ha", "xa", "tasdiqlayman"]:
                session["credit_confirm"] = True
                return "Arizangiz qabul qilindi. Tez orada siz bilan bog‘lanamiz."

            if text in ["yoq", "yo‘q"]:
                session["intent"] = None
                return "Yaxshi, bekor qilindi."

        # =========================
        # 🤖 AI + MEMORY
        # =========================
        history.append({"role": "user", "content": text})

        messages = [
            {"role": "system", "content": f"Mijoz: {client.name if client else 'Noma’lum'}"}
        ] + history[-6:]

        response = generate_uz_response(messages)

        history.append({"role": "assistant", "content": response})

        session["history"] = history

        return response

    finally:
        db.close()