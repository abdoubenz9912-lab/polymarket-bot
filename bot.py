import requests
import json
import time
from datetime import datetime

TELEGRAM_TOKEN ="8786817443:AAHB3ohfsHmSwitXZJ1sVjGwYOwFNEvyx8g "
CHAT_ID = "1364234085"

def send_telegram(msg):
    try:
        url = "https://api.telegram.org/bot" + TELEGRAM_TOKEN + "/sendMessage"
        requests.post(url, data={"chat_id": CHAT_ID, "text": msg}, timeout=10)
        print("تم ارسال اشعار")
    except:
        print("فشل ارسال")

def get_price(coin_id):
    try:
        r = requests.get("https://api.coingecko.com/api/v3/simple/price",
                         params={"ids": coin_id, "vs_currencies": "usd"}, timeout=10)
        return r.json()[coin_id]["usd"]
    except:
        return None

def get_polymarket():
    try:
        r = requests.get("https://gamma-api.polymarket.com/markets",
                         params={"limit":50,"active":"true","tag_slug":"crypto"}, timeout=10)
        result = {}
        for m in r.json():
            q = m.get("question","").lower()
            if "5" in q and "up" in q:
                outcomes = m.get("outcomePrices","[]")
                if isinstance(outcomes, str):
                    outcomes = json.loads(outcomes)
                up = round(float(outcomes[0])*100, 1) if outcomes else 50
                for coin in ["btc","eth","sol","xrp"]:
                    if coin in q:
                        result[coin.upper()] = up
        return result
    except:
        return {}

COINS = {"BTC":"bitcoin","ETH":"ethereum","SOL":"solana","XRP":"ripple"}
history = {c:[] for c in COINS}
prev_prices = {}
last_alert = {c:"" for c in COINS}

send_telegram("البوت بدأ العمل")
print("البوت يعمل...")

for i in range(1, 500):
    poly = get_polymarket()
    now = datetime.now().strftime("%H:%M:%S")
    print("فحص " + str(i) + " | " + now)

    for coin, coin_id in COINS.items():
        price = get_price(coin_id)
        up_pct = poly.get(coin, 50)
        if price is None:
            continue

        prev = prev_prices.get(coin, price)
        chg = ((price - prev) / prev) * 100
        prev_prices[coin] = price

        if chg >= 0.1 and up_pct < 55:
            raw = "UP"
        elif chg <= -0.1 and up_pct > 45:
            raw = "DOWN"
        else:
            raw = "WAIT"

        history[coin].append(raw)
        if len(history[coin]) > 3:
            history[coin].pop(0)

        h = history[coin]
        if len(h) == 3:
            if h.count("UP") == 3 and last_alert[coin] != "UP":
                msg = "SIGNAL\n" + coin + " = $" + str(round(price,2)) + "\nUP مؤكد - ادخل UP\nPoly: " + str(up_pct) + "%\n" + now
                send_telegram(msg)
                last_alert[coin] = "UP"
            elif h.count("DOWN") == 3 and last_alert[coin] != "DOWN":
                msg = "SIGNAL\n" + coin + " = $" + str(round(price,2)) + "\nDOWN مؤكد - ادخل DOWN\nPoly: " + str(up_pct) + "%\n" + now
                send_telegram(msg)
                last_alert[coin] = "DOWN"
            elif raw == "WAIT":
                last_alert[coin] = ""

    time.sleep(30)
