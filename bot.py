import os
import requests

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")
API_KEY = os.getenv("API_FOOTBALL_KEY")

def send_message(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    response = requests.post(url, data={
        "chat_id": CHANNEL_ID,
        "text": message,
        "disable_web_page_preview": True
    })
    print(response.text)

def check_besiktas():
    url = "https://v3.football.api-sports.io/teams"
    headers = {"x-apisports-key": API_KEY}
    response = requests.get(
        url,
        headers=headers,
        params={"search": "Besiktas"}
    )
    data = response.json()

    if data.get("response"):
        team = data["response"][0]["team"]
        msg = f"Beşiktaş bulundu: {team['name']} (ID: {team['id']})"
        print(msg)
        send_message(msg)
    else:
        print("Beşiktaş bulunamadı:", data)

if __name__ == "__main__":
    check_besiktas()
