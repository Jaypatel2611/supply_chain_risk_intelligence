import requests
import pandas as pd
from geopy.geocoders import Nominatim
from datetime import datetime, UTC
from dotenv import load_dotenv

load_dotenv()

OPENSKY_ACCESS_TOKEN = os.getenv("OPENSKY_ACCESS_TOKEN")

headers = {
    "Authorization": f"Bearer {OPENSKY_ACCESS_TOKEN}"
}

# Red Sea bounding box
# Latitude: 10°N to 30°N
# Longitude: 32°E to 44°E

url = (
    "https://opensky-network.org/api/states/all"
    "?lamin=10"
    "&lamax=30"
    "&lomin=32"
    "&lomax=44"
)

response = requests.get(url, headers=headers)

print("Status Code:", response.status_code)

if response.status_code != 200:
    print(response.text)
    exit()

data = response.json()

print(f"Timestamp: {datetime.now(UTC)}")
print(f"Aircraft over Red Sea: {len(data['states'])}")

# ----------------------------------
# DataFrame Creation
# ----------------------------------

columns = [
    "icao24",
    "callsign",
    "origin_country",
    "time_position",
    "last_contact",
    "longitude",
    "latitude",
    "baro_altitude",
    "on_ground",
    "velocity",
    "true_track",
    "vertical_rate",
    "sensors",
    "geo_altitude",
    "squawk",
    "spi",
    "position_source"
]

df = pd.DataFrame(data["states"], columns=columns)

# ----------------------------------
# Reverse Geocoding
# ----------------------------------

geolocator = Nominatim(
    user_agent="supply-chain-risk-intelligence"
)

def get_location_details(lat, lon):

    try:

        if pd.isna(lat) or pd.isna(lon):
            return None, None, None

        location = geolocator.reverse(
            (lat, lon),
            language="en"
        )

        if location is None:
            return None, None, None

        address = location.raw.get("address", {})

        city = (
            address.get("city")
            or address.get("town")
            or address.get("village")
        )

        state = address.get("state")
        country = address.get("country")

        return city, state, country

    except Exception as e:

        print(f"Geocoding Error: {e}")

        return None, None, None

# New columns

df["city"] = None
df["state"] = None
df["country"] = None

# Reverse geocode first 10 aircraft
# (avoid rate limits)

for index, row in df.head(10).iterrows():

    city, state, country = get_location_details(
        row["latitude"],
        row["longitude"]
    )

    df.at[index, "city"] = city
    df.at[index, "state"] = state
    df.at[index, "country"] = country

# ----------------------------------
# Save CSV
# ----------------------------------

filename = (
    f"red_sea_aircraft_"
    f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
)

df.to_csv(
    filename,
    index=False
)

print(f"\nSaved: {filename}")

print(
    df[
        [
            "callsign",
            "latitude",
            "longitude",
            "city",
            "country"
        ]
    ].head(10)
)