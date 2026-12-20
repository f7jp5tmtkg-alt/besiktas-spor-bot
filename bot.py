import json
import os
from pathlib import Path
import requests

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
CHANNEL_ID = os.environ.get("CHANNEL_ID", "").strip()
API_FOOTBALL_KEY = os.environ.get("API_FOOTBALL_KEY", "").strip()

TEAM_ID = 549  # Beşiktaş
STATE_FILE = Path("last_sent.json")
API_BASE = "https://v3.football.api-sports.io"


def load_state() -> dict:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}


def save_state(state: dict) -> None:
    STATE_FILE.write_text(
        json.dumps(state, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def send_telegram(text: str) -> None:
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    resp = requests.post(
        url,
        json={
            "chat_id": CHANNEL_ID,
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        },
        timeout=20,
    )
    print(resp.text)
    resp.raise_for_status()


def fetch_fixtures(params: dict) -> list:
    headers = {"x-apisports-key": API_FOOTBALL_KEY}
    resp = requests.get(f"{API_BASE}/fixtures", headers=headers, params=params, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    return data.get("response", [])


def format_fixture_message(item: dict, kind: str) -> str:
    fixture = item["fixture"]
    league = item["league"]
    teams = item["teams"]
    goals = item["goals"]

    home = teams["home"]["name"]
    away = teams["away"]["name"]
    league_name = league["name"]
    date_str = fixture["date"][:16].replace("T", " ")

    if kind == "last":
        h_goals = goals["home"] if goals["home"] is not None else "-"
        a_goals = goals["away"] if goals["away"] is not None else "-"
        return (
            f"🦅 <b>Beşiktaş Maç Sonucu</b>\n"
            f"🏆 {league_name}\n"
            f"⚽ <b>{home}</b> {h_goals} - {a_goals} <b>{away}</b>\n"
            f"🕒 {date_str} UTC"
        )

    return (
        f"🦅 <b>Sıradaki Beşiktaş Maçı</b>\n"
        f"🏆 {league_name}\n"
        f"📅 <b>{home}</b> vs <b>{away}</b>\n"
        f"🕒 {date_str} UTC"
    )


def main() -> None:
    if not TELEGRAM_BOT_TOKEN or not CHANNEL_ID or not API_FOOTBALL_KEY:
        raise RuntimeError("TELEGRAM_BOT_TOKEN, CHANNEL_ID veya API_FOOTBALL_KEY eksik.")

    state = load_state()
    sent_ids = set(state.get("sent_fixture_keys", []))
    messages_to_send = []

    last_items = fetch_fixtures({"team": TEAM_ID, "last": 1})
    if last_items:
        item = last_items[0]
        fid = item["fixture"]["id"]
        status = item["fixture"]["status"]["short"]
        key = f"last:{fid}:{status}"
        if status in {"FT", "AET", "PEN"} and key not in sent_ids:
            messages_to_send.append((key, format_fixture_message(item, "last")))

    next_items = fetch_fixtures({"team": TEAM_ID, "next": 1})
    if next_items:
        item = next_items[0]
        fid = item["fixture"]["id"]
        key = f"next:{fid}"
        if key not in sent_ids:
            messages_to_send.append((key, format_fixture_message(item, "next")))

    if not messages_to_send:
        print("Gönderilecek yeni maç bildirimi yok.")
        return

    for key, text in messages_to_send:
        send_telegram(text)
        sent_ids.add(key)

    state["sent_fixture_keys"] = sorted(sent_ids)[-50:]
    save_state(state)


if __name__ == "__main__":
    main()
