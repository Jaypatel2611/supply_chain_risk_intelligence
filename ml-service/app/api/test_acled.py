import requests

url = "https://acleddata.com/oauth/token"

payload = {
    "username": "24002171410028@mail.ljku.edu.in",
    "password": "Dhrupadidi5711@",
    "grant_type": "password",
    "client_id": "acled",
    "scope": "authenticated"
}

response = requests.post(url, data=payload)

print(response.json())