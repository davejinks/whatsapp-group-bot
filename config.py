from dotenv import load_dotenv
import os

load_dotenv()

GREEN_API_ID_INSTANCE = os.getenv("GREEN_API_ID_INSTANCE")
GREEN_API_TOKEN_INSTANCE = os.getenv("GREEN_API_TOKEN_INSTANCE")
GREEN_API_BASE_URL = f"https://api.green-api.com/waInstance{GREEN_API_ID_INSTANCE}"
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GREEN_API_ID_INSTANCE or not GREEN_API_TOKEN_INSTANCE:
    raise ValueError("Missing Green API credentials in .env file")

SILENT_GROUPS = {
    "120363202676726198@g.us",
}