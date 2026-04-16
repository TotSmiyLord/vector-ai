# =========================
# 🧠 BEHAVIOR TRACKING
# =========================
def update_behavior(client, action: str):

    if not client.behavior:
        client.behavior = {}

    client.behavior[action] = client.behavior.get(action, 0) + 1


# =========================
# ⚠️ RISK CALCULATION
# =========================
def calculate_risk(client):

    score = 50

    # мало денег → риск выше
    if client.balance < 20000:
        score += 20

    # часто смотрит баланс → подозрительно
    if client.behavior.get("balance", 0) > 5:
        score += 10

    # часто переводы → норм
    if client.behavior.get("transfer", 0) > 3:
        score -= 10

    return max(0, min(100, score))


# =========================
# 💸 CREDIT ELIGIBILITY
# =========================
def can_offer_credit(client):

    return client.risk_score < 70


# =========================
# 🎯 PERSONAL OFFERS
# =========================
def get_offer(client):

    if not can_offer_credit(client):
        return None

    # 🔥 логика
    if client.balance < 30000:
        return "Sizga qulay kredit taklifimiz bor"

    if client.behavior.get("balance", 0) > 3:
        return "Siz uchun maxsus karta mavjud"

    return None