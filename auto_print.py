import os
import json
import time
import subprocess
import platform
import requests
from datetime import datetime, timezone

KEYSTRING = "YOUR_KEYSTRING"      # Replace with your Keystring
SHARED_SECRET = "YOUR_SECRET"    # Replace with your App's Shared Secret
SHOP_ID = "YOUR_SHOP_ID"             # Your numeric Etsy Shop ID
TRACKER_FILE = "printed_orders.txt"

# Set the time to your preferred date to start auto-print (In UTC to match Etsy)
SCRIPT_START_TIME = datetime.now(timezone.utc).timestamp()

def load_tokens():
    with open("tokens.json", "r") as f:
        return json.load(f)

def save_tokens(tokens):
    with open("tokens.json", "w") as f:
        json.dump(tokens, f, indent=4)

def refresh_access_token():
    tokens = load_tokens()
    token_url = "https://api.etsy.com/v3/public/oauth/token"
    data = {
        "grant_type": "refresh_token",
        "client_id": KEYSTRING,
        "refresh_token": tokens["refresh_token"]
    }
    resp = requests.post(token_url, data=data)
    if resp.status_code == 200:
        new_tokens = resp.json()
        save_tokens(new_tokens)
        return new_tokens["access_token"]
    else:
        print("Critical Error refreshing token:", resp.text)
        return None

def get_printed_orders():
    if not os.path.exists(TRACKER_FILE):
        return set()
    with open(TRACKER_FILE, "r") as f:
        return set(line.strip() for line in f)

def log_printed_order(receipt_id):
    with open(TRACKER_FILE, "a") as f:
        f.write(f"{receipt_id}\n")

def send_to_local_printer(text_content):
    temp_filename = "temp_packing_slip.txt"
    with open(temp_filename, "w", encoding="utf-8") as f:
        f.write(text_content)
        
    current_os = platform.system()
    try:
        if current_os == "Windows":
            subprocess.run(["powershell", "-Command", f"Start-Process -FilePath '{temp_filename}' -Verb Print -WindowStyle Hidden"], check=True)
        elif current_os in ["Darwin", "Linux"]:
            subprocess.run(["lp", temp_filename], check=True)
        print("Sent to default system printer successfully.")
    except Exception as e:
        print(f"Printing failed: {e}")

def check_and_print_orders():
    access_token = refresh_access_token()
    if not access_token:
        return

    headers = {
        "x-api-key": f"{KEYSTRING}:{SHARED_SECRET}",
        "Authorization": f"Bearer {access_token}"
    }
    
    url = f"https://api.etsy.com/v3/application/shops/{SHOP_ID}/receipts"
    params = {"was_paid": "true", "was_shipped": "false", "limit": 20}
    
    resp = requests.get(url, headers=headers, params=params)
    if resp.status_code != 200:
        print("Failed to fetch receipts:", resp.text)
        return
        
    orders = resp.json().get("results", [])
    printed_set = get_printed_orders()
    
    for order in orders:
        receipt_id = str(order["receipt_id"])
        order_created_timestamp = order.get("created_timestamp", 0)
        
        # --- TIME GATE SAFETY CHECK ---
        # If the order timestamp is older than when the script booted up, skip printing.
        if order_created_timestamp < SCRIPT_START_TIME:
            if receipt_id not in printed_set:
                # Mark it as 'printed' silently so we don't evaluate it again next loop
                log_printed_order(receipt_id)
            continue
            
        if receipt_id in printed_set:
            continue
            
        print(f"New Order Detected! Processing Receipt #{receipt_id}...")
        
        slip = f"========================================\n"
        slip += f"        ETSY PACKING SLIP              \n"
        slip += f"========================================\n"
        slip += f"Order ID: {receipt_id}\n"
        slip += f"Buyer: {order.get('name', 'N/A')}\n"
        slip += f"Date: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        slip += f"SHIP TO:\n"
        slip += f"{order.get('formatted_address', 'No Address Provided')}\n"
        slip += f"----------------------------------------\n"
        slip += f"ITEMS ORDERED:\n"
        
        for tx in order.get("transactions", []):
            slip += f"- {tx.get('title')} (Qty: {tx.get('quantity')})\n"
            if tx.get("variations"):
                for var in tx["variations"]:
                    slip += f"  * {var.get('formatted_name')}: {var.get('formatted_value')}\n"
                    
        slip += f"========================================\n\n\n"
        
        send_to_local_printer(slip)
        log_printed_order(receipt_id)
        time.sleep(2)

if __name__ == "__main__":
    print(f"Etsy Auto-Print Monitor Engine Started.")
    print(f"Safety Mode: Ignoring all orders placed before script launch.")
    print("Checking for brand new incoming orders every 5 minutes...")
    while True:
        try:
            check_and_print_orders()
        except Exception as e:
            print(f"Loop error encountered: {e}")
        time.sleep(300)
