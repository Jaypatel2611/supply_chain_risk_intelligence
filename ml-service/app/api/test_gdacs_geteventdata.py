import requests
import json

event_type = "DR"
event_id = 1018431

url = (
    "https://www.gdacs.org/gdacsapi/api/Events/geteventdata"
)

params = {
    "eventtype": event_type,
    "eventid": event_id
}

response = requests.get(
    url,
    params=params
)

print("Status:", response.status_code)

data = response.json()

print(json.dumps(data, indent=4)[:5000])