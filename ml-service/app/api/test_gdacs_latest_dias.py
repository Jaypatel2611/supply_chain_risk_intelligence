import requests
from dotenv import load_dotenv

load_dotenv()

GDACS_URL = os.getenv("GDACS_URL")

def get_active_disasters():
    params = {
        "eventlist": "EQ,FL,TC,WF,DR,VO",  # earthquake, flood, cyclone, wildfire, drought, volcano
        "alertlevel": "Green,Orange,Red",
        "limit": 50
    }
    
    response = requests.get(GDACS_URL, params=params)
    return response.json()

# Each event contains:
# event_type, event_name, severity_level (Green/Orange/Red),
# lat, lon, fromdate, todate, affected_population, economic_damage
active_disasters = get_active_disasters()
# print(active_disasters)