import asyncio
import aiohttp
import aiosqlite
import pandas as pd
import smtplib
from email.mime.text import MIMEText
from datetime import datetime

# CONFIG
CSV_FILE = "websites.csv"
DB_FILE = "monitor.db"
TIMEOUT = 10
CONCURRENT_REQUESTS = 100

# Email Config
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_USER = "your_email@gmail.com"
EMAIL_PASS = "your_app_password"
ALERT_EMAIL = "alert_receiver@gmail.com"


async def send_email_alert(url, status):
    subject = f"ALERT: Website Down - {url}"
    body = f"Website {url} is DOWN.\nStatus: {status}\nTime: {datetime.now()}"

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL_USER
    msg["To"] = ALERT_EMAIL

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASS)
        server.send_message(msg)


async def check_website(session, url, db):
    try:
        async with session.get(url, timeout=TIMEOUT) as response:
            status = response.status
            is_up = 1 if status == 200 else 0
    except:
        status = "ERROR"
        is_up = 0

    timestamp = datetime.now()

    await db.execute(
        "INSERT INTO logs (url, status, is_up, timestamp) VALUES (?, ?, ?, ?)",
        (url, str(status), is_up, timestamp)
    )
    await db.commit()

    if not is_up:
        await send_email_alert(url, status)

    print(f"{url} → {status}")


async def main():
    df = pd.read_csv(CSV_FILE)
    urls = df["url"].tolist()

    async with aiosqlite.connect(DB_FILE) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT,
                status TEXT,
                is_up INTEGER,
                timestamp TEXT
            )
        """)

        connector = aiohttp.TCPConnector(limit=CONCURRENT_REQUESTS)
        timeout = aiohttp.ClientTimeout(total=TIMEOUT)

        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            tasks = [check_website(session, url, db) for url in urls]
            await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(main())