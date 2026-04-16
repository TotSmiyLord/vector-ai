from fastapi import APIRouter, UploadFile, File, Form
from fastapi.responses import FileResponse
import asyncio
import os

from app.services.voice_pipeline import process_call

router = APIRouter()


# =========================
# 🔇 FALLBACK AUDIO
# =========================
def fallback_audio():
    path = "/tmp/silence.ulaw"

    if not os.path.exists(path):
        print("⚠️ creating silence...")
        os.system(
            "ffmpeg -f lavfi -i anullsrc=r=8000:cl=mono -t 1 -f mulaw /tmp/silence.ulaw"
        )

    return path


# =========================
# 📞 VOICE ENDPOINT
# =========================
@router.post("/voice")
async def voice(
    audio: UploadFile = File(...),
    phone: str = Form(...),
    call_id: str = Form(...)   # 🔥 ВОТ ЭТО ГЛАВНОЕ
):
    print("🔥 GOT REQUEST", audio.filename, phone)

    try:
        # ⏱ таймаут (очень важно)
        output_path = await asyncio.wait_for(
            process_call(audio, phone, call_id),
            timeout=10
        )

        # =========================
        # 🔍 ПРОВЕРКИ
        # =========================
        if not output_path:
            print("❌ EMPTY PATH")
            return FileResponse(fallback_audio(), media_type="audio/basic")

        if not os.path.exists(output_path):
            print("❌ FILE NOT FOUND:", output_path)
            return FileResponse(fallback_audio(), media_type="audio/basic")

        if os.path.getsize(output_path) < 100:
            print("❌ FILE TOO SMALL")
            return FileResponse(fallback_audio(), media_type="audio/basic")

        print("✅ RESPONSE READY:", output_path)

        return FileResponse(output_path, media_type="audio/basic")

    except asyncio.TimeoutError:
        print("⏱ TIMEOUT")
        return FileResponse(fallback_audio(), media_type="audio/basic")

    except Exception as e:
        print("❌ ENDPOINT ERROR:", e)
        return FileResponse(fallback_audio(), media_type="audio/basic")

@router.post("/call_end")
def end_call(call_id: str = Form(...)):

    from app.bank.service import sessions

    if call_id in sessions:
        sessions.pop(call_id)
        print(f"❌ SESSION CLOSED: {call_id}")

    return {"status": "ok"}