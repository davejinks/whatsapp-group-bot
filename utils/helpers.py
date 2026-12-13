import requests
from config import GREEN_API_BASE_URL, GREEN_API_TOKEN_INSTANCE


def send_whatsapp_message(chat_id: str, message: str):
    url = f"{GREEN_API_BASE_URL}/sendMessage/{GREEN_API_TOKEN_INSTANCE}"
    payload = {"chatId": chat_id, "message": message}
    response = requests.post(url, json=payload)

    print("STATUS CODE:", response.status_code)
    print("RAW RESPONSE:", response.text)

    return response.json()

def get_group_participants(group_id: str):
    url = f"{GREEN_API_BASE_URL}/getGroupData/{GREEN_API_TOKEN_INSTANCE}"
    response = requests.post(url, json={"groupId": group_id})
    return response.json()