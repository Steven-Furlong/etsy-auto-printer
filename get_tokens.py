import secrets
import base64
import hashlib
import requests
import urllib.parse

# 1. Setup Configuration
CLIENT_ID = "YOUR APP's KEYSTRING"  # Replace with your App's Keystring
REDIRECT_URI = "http://localhost:8080"
SCOPE = "transactions_r"

# 2. Generate PKCE values
code_verifier = secrets.token_urlsafe(64)
code_challenge = base64.urlsafe_b64encode(hashlib.sha256(code_verifier.encode('utf-8')).digest()).decode('utf-8').replace('=', '')
state = secrets.token_urlsafe(16)

# 3. Build Auth URL
params = {
    "response_type": "code",
    "client_id": CLIENT_ID,
    "redirect_uri": REDIRECT_URI,
    "scope": SCOPE,
    "state": state,
    "code_challenge": code_challenge,
    "code_challenge_method": "S256"
}
auth_url = f"https://www.etsy.com/oauth/connect?{urllib.parse.urlencode(params)}"

print("=== STEP A ===")
print("Copy and paste this URL into your web browser:")
print(auth_url)
print("\n=== STEP B ===")

# 4. Exchange Code for initial Tokens
redirected_url = input("After logging in, your browser will fail to load a local page. Copy the ENTIRE URL from your address bar and paste it here: ")
parsed_url = urllib.parse.urlparse(redirected_url)
auth_code = urllib.parse.parse_qs(parsed_url.query).get('code')[0]

token_url = "https://api.etsy.com/v3/public/oauth/token"
token_data = {
    "grant_type": "authorization_code",
    "client_id": CLIENT_ID,
    "redirect_uri": REDIRECT_URI,
    "code": auth_code,
    "code_verifier": code_verifier
}

response = requests.post(token_url, data=token_data)
if response.status_code == 200:
    tokens = response.json()
    with open("tokens.json", "w") as f:
        import json
        json.dump(tokens, f, indent=4)
    print("\n[SUCCESS] tokens.json created successfully! You can delete this file now.")
else:
    print("\n[ERROR] Failed to obtain tokens:", response.text)
