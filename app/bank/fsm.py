# =========================
# 🧠 CREDIT FLOW (УЛУЧШЕННЫЙ)
# =========================
def credit_flow(session, text: str):

    # шаг 1
    if session.get("step") is None:
        session["step"] = "amount"
        return "Qancha summa kredit olmoqchisiz?"

    # шаг 2 — сумма
    if session["step"] == "amount":

        if not text.isdigit():
            return "Iltimos, summani raqam bilan kiriting"

        session["amount"] = int(text)
        session["step"] = "months"

        return "Necha oyga olmoqchisiz?"

    # шаг 3 — срок
    if session["step"] == "months":

        if not text.isdigit():
            return "Oylarni raqam bilan kiriting"

        months = int(text)
        amount = session["amount"]

        monthly = int((amount * 1.24) / months)

        # 🔥 СБРОС FLOW
        session["flow"] = None
        session["step"] = None

        return f"Oylik to‘lov: {monthly} so‘m. Kredit rasmiylashtiramizmi?"

    return "Yana qanday yordam kerak?"


# =========================
# 🧠 DETECT FLOW
# =========================
def detect_flow(text: str):
    text = text.lower()

    if "kredit" in text:
        return "credit"

    return None