import requests
from datetime import datetime, timedelta

APP_NAME = "ljku-supply-chain-risk-intelligenceiY6OUI1f"

today = datetime.utcnow()
month_ago = today - timedelta(days=30)

payload = {
    "filter": {
        "field": "date.created",
        "value": {
            "from": month_ago.strftime("%Y-%m-%dT00:00:00+00:00"),
            "to": today.strftime("%Y-%m-%dT23:59:59+00:00")
        }
    },
    "limit": 100,
    "preset": "latest"
}

url = f"https://api.reliefweb.int/v2/reports?appname={APP_NAME}"

response = requests.post(
    url,
    json=payload
)

data = response.json()

print("Reports:", len(data))