
import os
import requests
from dotenv import load_dotenv

load_dotenv()

account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
api_token = os.getenv("CLOUDFLARE_API_TOKEN")

if not account_id or not api_token:
    raise ValueError("Cloudflare credentials are missing from .env")

url = (
    f"https://api.cloudflare.com/client/v4/accounts/"
    f"{account_id}/ai/run/@cf/black-forest-labs/flux-1-schnell"
)

headers = {
    "Authorization": f"Bearer {api_token}",
    "Content-Type": "application/json"
}

print("Cloudflare credentials loaded.")
print("Testing Workers AI authentication...")

response = requests.post(
    url,
    headers=headers,
    json={"prompt": "A simple blue industrial metal bolt on a white background"},
    timeout=120
)

if response.status_code == 200:
    print("Cloudflare Workers AI connection successful!")
    print("Image generation endpoint is accessible.")
else:
    print("Request failed:", response.status_code)
    print(response.text[:1500])
