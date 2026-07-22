from fastapi import FastAPI
from database import init_db
import webhook

app = FastAPI(title="WhatsApp Group Engagement Bot")

init_db()

app.include_router(webhook.router)