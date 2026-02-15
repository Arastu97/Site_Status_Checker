import pandas as pd
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from openpyxl import Workbook
from openpyxl.styles import PatternFill

# Load CSV file
# Make sure your CSV has a column named 'website'
df = pd.read_csv("websites.csv")

# Function to check website status
def check_website(url):
    try:
        if not url.startswith("http"):
            url = "http://" + url
        response = requests.get(url, timeout=5)
        return response.status_code, response.reason
    except requests.exceptions.RequestException as e:
        return "Error", str(e)

# Use multithreading for speed
results = []

with ThreadPoolExecutor(max_workers=50) as executor:
    future_to_url = {executor.submit(check_website, url): url for url in df['website']}
    
    for future in as_completed(future_to_url):
        url = future_to_url[future]
        try:
            status, reason = future.result()
        except Exception as e:
            status, reason = "Error", str(e)
        results.append((url, status, reason))
        print(f"{url} -> {status} {reason}")

# Save results with colors
wb = Workbook()
ws = wb.active
ws.title = "Website Status"
ws.append(["Website", "Status Code", "Reason"])

# Define color mapping
color_map = {
    200: "90EE90",  # LightGreen
    301: "ADD8E6",  # LightBlue
    302: "ADD8E6",  # LightBlue
    404: "FFA07A",  # LightSalmon
    500: "FF6347",  # Tomato
    "Error": "D3D3D3"  # LightGray
}

for url, status, reason in results:
    ws.append([url, status, reason])
    fill_color = color_map.get(status, "FFFFE0")  # Default LightYellow
    for cell in ws[ws.max_row]:
        cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")

# Save Excel
wb.save("website_status_colored.xlsx")
print("✅ Done! Results saved to website_status_colored.xlsx")
