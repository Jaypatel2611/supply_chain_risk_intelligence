import requests

def get_active_disasters():
    url = "https://www.gdacs.org/gdacsapi/api/events/geteventlist/latest"
    params = {
        "eventlist": "EQ,FL,TC,WF,DR,VO",  # earthquake, flood, cyclone, wildfire, drought, volcano
        "alertlevel": "Green,Orange,Red",
        "limit": 50
    }
    response = requests.get(url, params=params)
    return response.json()

# Each event contains:
# event_type, event_name, severity_level (Green/Orange/Red),
# lat, lon, fromdate, todate, affected_population, economic_damage
active_disasters = get_active_disasters()
# print(active_disasters)
