import requests
from dotenv import load_dotenv

load_dotenv()

ACLED_URL = os.getenv("ACLED_URL")
ACLED_USERNAME = os.getenv("ACLED_USERNAME")
ACLED_PASSWORD = os.getenv("ACLED_PASSWORD")

payload = {
    "username": ACLED_USERNAME,
    "password": ACLED_PASSWORD,
    "grant_type": "password",
    "client_id": "acled",
    "scope": "authenticated"
}

response = requests.post(ACLED_URL, data=payload)

print(response.json())