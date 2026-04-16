from fastapi import FastAPI
from dotenv import load_dotenv
from app.routes import ai
from app.bank import routes as bank_routes
from app.routes import call
from app.routes import voice

load_dotenv()

app = FastAPI()

app.include_router(ai.router)
app.include_router(bank_routes.router)
app.include_router(call.router)
app.include_router(voice.router)