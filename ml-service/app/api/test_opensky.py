import requests
import pandas as pd
from geopy.geocoders import Nominatim
from datetime import datetime, UTC


ACCESS_TOKEN = "eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lkIiA6ICJ0SVIwSDB0bmNEZTlKYmp4dFctWEtqZ0RYSWExNnR5eU5DWHJxUzJQNkRjIn0.eyJleHAiOjE3ODIyNDMwNTIsImlhdCI6MTc4MjI0MTI1MiwianRpIjoiYjY5NDA1ZmUtZjBmYy00Mzg5LTg4MjItNTM4ZWMxYzhjZGViIiwiaXNzIjoiaHR0cHM6Ly9hdXRoLm9wZW5za3ktbmV0d29yay5vcmcvYXV0aC9yZWFsbXMvb3BlbnNreS1uZXR3b3JrIiwiYXVkIjpbIndlYnNpdGUtdWkiLCJhY2NvdW50Il0sInN1YiI6ImUyNTliZGY1LTdlY2UtNDRhZC1hYWNmLTQ0NjlhZDNmZDAyYiIsInR5cCI6IkJlYXJlciIsImF6cCI6ImpheXBhdGVsMjYxMS1hcGktY2xpZW50IiwiYWNyIjoiMSIsInJlYWxtX2FjY2VzcyI6eyJyb2xlcyI6WyJvZmZsaW5lX2FjY2VzcyIsIk9QRU5TS1lfQVBJX0RFRkFVTFQiLCJ1bWFfYXV0aG9yaXphdGlvbiIsImRlZmF1bHQtcm9sZXMtb3BlbnNreS1uZXR3b3JrIl19LCJyZXNvdXJjZV9hY2Nlc3MiOnsid2Vic2l0ZS11aSI6eyJyb2xlcyI6WyJvcGVuc2t5X3dlYnNpdGVfdXNlciJdfSwiYWNjb3VudCI6eyJyb2xlcyI6WyJtYW5hZ2UtYWNjb3VudCIsIm1hbmFnZS1hY2NvdW50LWxpbmtzIiwidmlldy1wcm9maWxlIl19fSwic2NvcGUiOiJwcm9maWxlIGVtYWlsIiwiY2xpZW50SG9zdCI6IjQ5LjM2LjkwLjQwIiwiZW1haWxfdmVyaWZpZWQiOmZhbHNlLCJjbGllbnRJZCI6ImpheXBhdGVsMjYxMS1hcGktY2xpZW50IiwicHJlZmVycmVkX3VzZXJuYW1lIjoic2VydmljZS1hY2NvdW50LWpheXBhdGVsMjYxMS1hcGktY2xpZW50IiwiY2xpZW50QWRkcmVzcyI6IjQ5LjM2LjkwLjQwIn0.UREdddWdcAkO-I-BQAUeL48ymE1PAGQLk9HBEmxdb4oVhBVOyt600_lg3vtmt3ZduQ3LPCl7z5qJN9oxFynjHb1VtWTYBdUpeY6RKWOJMEg2rWx-WyDQUson-BY2nRXfY1SuOwj2SaCNA2kDuGVuHGpaVaJ0IbIOPwyNwksSim7dYdASGXlOFB6nTJDXKn-QGswawzKAyoZauTcZV8C1NbHREdc5bssmcI-oufdVo99sVyRXAAVu9ajNCReoFwc-Fu4Mu8Uyj36zzkhA6-VxoDod9ntex74ZumHNPQJMG3UjF4wxABIFBTIWmDdWz0nkfzCeIVKfgV5SDJC3afM4nA"

headers = {
    "Authorization": f"Bearer {ACCESS_TOKEN}"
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