from app.services.conversation_service import process_user_input


def handle_demo_ai(text: str):

    response = process_user_input(
        text,
        session_id="demo"
    )

    return {
        "user": text,
        "ai": response
    }