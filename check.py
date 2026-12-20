import os
import sys
import requests
from playwright.sync_api import sync_playwright

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
TARGET_DATE = "20261224"
URL = f"https://in.bookmyshow.com/cinemas/trichy/la-cinema-thiruverumbur/buytickets/LATD/{TARGET_DATE}"

def send_telegram(msg: str):
    resp = requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        data={"chat_id": CHAT_ID, "text": msg},
        timeout=15,
    )
    resp.raise_for_status()

def main():
    if os.environ.get("TEST_MODE") == "true":
        send_telegram("✅ Test alert: Your BookMyShow Trichy Dec 24 tracker is connected and working!")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        )
        page.goto(URL, wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(3000)
        final_url = page.url
        body = page.inner_text("body").lower()
        browser.close()

    if "cloudflare" in body or "attention required" in body:
        print("Hit Cloudflare challenge on this run.")
        sys.exit(0)

    # 1. Confirm BookMyShow stopped redirecting 20261224 back to 20261220
    if TARGET_DATE not in final_url:
        print(f"Dec 24 not open yet (redirected to: {final_url})")
        return

    # 2. Once on the actual Dec 24 page, verify Doomsday + Dolby are listed
    if "doomsday" in body and "dolby" in body:
        send_telegram(
            f"🚨 Tickets OPEN for Avengers: Doomsday (Dolby Cinema 3D) on Dec 24 at LA Cinema: Thiruverumbur!\n{final_url}"
        )
    else:
        print(f"Reached {final_url}, waiting for Dolby Cinema 3D showtimes to appear.")

if __name__ == "__main__":
    main()