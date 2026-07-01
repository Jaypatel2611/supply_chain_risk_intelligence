import websocket
import json
import os
from pathlib import Path
from dotenv import load_dotenv
import time

# Load environment variables
env_path = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(env_path)

AISSTREAM_API_KEY = os.getenv("AISSTREAM_API_KEY")

# Connect to AISStream
ws = websocket.create_connection(
    "wss://stream.aisstream.io/v0/stream"
)

subscribe = {
    "APIKey": AISSTREAM_API_KEY,
    "BoundingBoxes": [
        [[12.0, 32.0], [35.0, 45.0]]  # Mediterranean region
    ]
}

ws.send(json.dumps(subscribe))

# Data structures
ships = {}          # MMSI -> latest vessel info
ship_types = {}     # MMSI -> ship type (from StaticDataReport)
cargo = set()
tankers = set()
speeds = []

# Collect data for 20 seconds
start = time.time()

while time.time() - start < 20:
    try:
        message = json.loads(ws.recv())

        if "Message" not in message:
            continue

        metadata = message.get("MetaData", {})
        mmsi = metadata.get("MMSI")

        if mmsi is None:
            continue

        msg = message["Message"]

        # -------------------------------
        # Position Reports
        # -------------------------------
        if "PositionReport" in msg:
            position = msg["PositionReport"]

            speed = position.get("Sog")
            heading = position.get("TrueHeading")

            # AIS convention:
            # heading == 511 means unavailable
            if heading == 511:
                heading = None

            ships[mmsi] = {
                "ship_name": metadata.get("ShipName", "").strip(),
                "latitude": position.get("Latitude"),
                "longitude": position.get("Longitude"),
                "speed_knots": speed,
                "course": position.get("Cog"),
                "heading": heading,
                "nav_status": position.get("NavigationalStatus"),
                "timestamp": metadata.get("time_utc")
            }

            # Store speed
            if speed is not None and speed < 102.3:
                speeds.append(speed)

            # Classify if ship type already known
            ship_type = ship_types.get(mmsi)

            if ship_type is not None:
                if 70 <= ship_type <= 79:
                    cargo.add(mmsi)

                elif 80 <= ship_type <= 89:
                    tankers.add(mmsi)

        # -------------------------------
        # Static Vessel Information
        # -------------------------------
        elif "StaticDataReport" in msg:
            static = msg["StaticDataReport"]

            ship_type = static.get("TypeOfShipAndCargoType")

            if ship_type is not None:
                ship_types[mmsi] = ship_type

    except Exception as e:
        print("Error:", e)

ws.close()

# Statistics
avg_speed = sum(speeds) / len(speeds) if speeds else 0

print("\n===== AIS Statistics =====")
print(f"Ships detected: {len(ships)}")
print(f"Cargo ships: {len(cargo)}")
print(f"Tankers: {len(tankers)}")
print(f"Average speed: {avg_speed:.1f} knots")