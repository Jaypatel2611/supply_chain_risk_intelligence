import requests
import json
from dotenv import load_dotenv

load_dotenv()

GDACS_URL = os.getenv("GDACS_URL")

event_type = "DR"
event_id = 1018431

params = {
    "eventtype": event_type,
    "eventid": event_id
}

response = requests.get(
    GDACS_URL,
    params=params
)

print("Status:", response.status_code)

data = response.json()

print(json.dumps(data, indent=4)[:5000])