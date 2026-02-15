import pandas as pd
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

# Load CSV file
# Make sure your CSV has a column named 'website'
df = pd.read_csv("websites.csv")

# Function to check website status
def check_website(url):
    try:
        if not url.startswith("http"):
            url = "http://" + url
        
        response = requests.get(url, timeout=5)
        return response.status_code
    except requests.exceptions.RequestException:
        return "Error"

# Use multithreading for speed
results = []

with ThreadPoolExecutor(max_workers=50) as executor:
    future_to_url = {executor.submit(check_website, url): url for url in df['website']}
    
    for future in as_completed(future_to_url):
        url = future_to_url[future]
        try:
            status = future.result()
        except Exception:
            status = "Error"
        
        results.append((url, status))
        print(f"{url} -> {status}")

# Convert results to DataFrame
result_df = pd.DataFrame(results, columns=["website", "status_code"])

# Save output
result_df.to_csv("website_status_results.csv", index=False)

print("✅ Done! Results saved to website_status_results.csv")
