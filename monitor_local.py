import asyncio
import aiohttp
import pandas as pd
from datetime import datetime

CSV_FILE = "websites.csv"
OUTPUT_FILE = f"website_status_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
TIMEOUT = 10
CONCURRENT_REQUESTS = 50  # adjust depending on your PC speed

async def check_website(session, url):
    try:
        async with session.get(url, timeout=TIMEOUT) as response:
            status = response.status
    except Exception as e:
        status = "DOWN"
    return {"url": url, "status": status}

async def main():
    df = pd.read_csv(CSV_FILE)
    urls = df["url"].tolist()

    connector = aiohttp.TCPConnector(limit=CONCURRENT_REQUESTS)
    timeout = aiohttp.ClientTimeout(total=TIMEOUT)

    async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
        tasks = [check_website(session, url) for url in urls]
        results = await asyncio.gather(*tasks)

    # Save results to CSV
    result_df = pd.DataFrame(results)
    result_df.to_csv(OUTPUT_FILE, index=False)
    print(f"✅ Finished! Results saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    asyncio.run(main())
