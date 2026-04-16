from openai import OpenAI
import os
from dotenv import load_dotenv
import time
from app.bank.knowledge import BANK_KNOWLEDGE

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    timeout=30  # 🔥 увеличили таймаут
)


def generate_uz_response(history: list) -> str:
    system_prompt = BANK_KNOWLEDGE
    messages = [{"role": "system", "content": system_prompt}] + history

    # 🔥 RETRY ЛОГИКА
    for attempt in range(2):
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                temperature=0.7,
                max_tokens=150,
                messages=messages
            )

            text = response.choices[0].message.content.strip()

            if not text:
                return "Kechirasiz, tushunmadim."

            return text

        except Exception as e:
            print(f"❌ GPT ERROR (attempt {attempt+1}):", e)
            time.sleep(1)

    return "Kechirasiz, hozir javob bera olmayapman."