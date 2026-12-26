"""Fetch Tokyo weather and publish a key-free JSON file for the static homepage."""
import argparse
import json
import math
import os
from pathlib import Path
import sys
import time
from datetime import datetime, timezone, timedelta

import requests

URL = "https://api.openweathermap.org/data/2.5/weather"
OUTPUT = Path(__file__).resolve().parents[1] / "public" / "weather.json"
JST = timezone(timedelta(hours=9))


def fetch_weather(api_key):
    response = requests.get(URL, params={
        "lat": 35.6812,
        "lon": 139.7671,
        "appid": api_key,
        "units": "metric",
        "lang": "ja",
    }, timeout=10)
    # Avoid printing exception URLs, which include the API key.
    if not response.ok:
        raise ValueError(f"OpenWeather API: HTTP {response.status_code}")
    data = response.json()
    weather = {
        "conditionId": data["weather"][0]["id"],
        "description": data["weather"][0]["description"],
        "temperature": data["main"]["temp"],
        "observedAt": data["dt"],
        "sunrise": data["sys"]["sunrise"],
        "sunset": data["sys"]["sunset"],
    }
    for key in ("conditionId", "temperature", "observedAt", "sunrise", "sunset"):
        if isinstance(weather[key], bool) or not isinstance(weather[key], (int, float)) or not math.isfinite(weather[key]):
            raise ValueError("APIの天気データが不正です。")
    if not isinstance(weather["description"], str) or not weather["sunrise"] < weather["sunset"]:
        raise ValueError("APIの天気データが不正です。")
    return weather


def save_weather(weather):
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    # Replace atomically so a browser never reads a partially written JSON file.
    temporary = OUTPUT.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(weather, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(OUTPUT)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--watch", action="store_true", help="Refresh weather every 10 minutes until Ctrl+C")
    args = parser.parse_args()
    api_key = os.environ.get("OPENWEATHER_API_KEY")
    if not api_key:
        raise SystemExit("環境変数 OPENWEATHER_API_KEY を設定してください。")
    try:
        while True:
            try:
                weather = fetch_weather(api_key)
                save_weather(weather)
                print(weather["description"])
                print(weather["temperature"])
                observed_at = datetime.fromtimestamp(weather["observedAt"], tz=JST)
                print(observed_at.strftime("%Y/%m/%d %H:%M:%S JST"), flush=True)
            except (requests.RequestException, ValueError, KeyError, IndexError, TypeError, OSError) as error:
                message = str(error) if isinstance(error, ValueError) and not isinstance(error, requests.RequestException) else "通信・保存に失敗しました。APIキー、ネット接続、保存先を確認してください。"
                print(message, file=sys.stderr, flush=True)
                if not args.watch:
                    return 1
            if not args.watch:
                return 0
            time.sleep(600)
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    sys.exit(main())
