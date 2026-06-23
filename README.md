# etsy-auto-printer
A lightweight Python background daemon that interfaces with Etsy Open API v3 to automatically send new incoming order packing slips directly to a local hardware default printer.

The system minimizes unnecessary server constraints by operating locally as an efficient pooling daemon:
1. **Authentication Handshake:** Uses OAuth 2.0 with Proof Key for Code Exchange (PKCE) to eliminate hardcoding user passwords. 
2. **Printed Orders Tracking File:** Uses a deterministic transactional ledger (`printed_orders.txt`) to deduplicate receipts, ensuring that physical hardware failures or script restarts never result in duplicate print jobs.
3. **OS-Agnostic Spooling:** Integrates directly with native kernel printing bindings via PowerShell (`Start-Process -Verb Print`) on Windows and CUPS (`lp`) on Unix/macOS environments.

---

## Repository File Tree

* `get_tokens.py` — One-time interactive OAuth 2.0 authentication script used to register application grants and safely export cryptographic credentials.
* `auto_print.py` — Continuous production daemon executing the background verification loop, cryptographic token updates, and layout mapping.
* `tokens.json` — (*Git Ignored*) Secure local payload storage housing structural OAuth tokens and programmatic rolling access targets.
* `printed_orders.txt` — (*Automatically Generated*) Persistent state file caching historical order hashes to block job duplication.

---

## Installation & Environment Configuration

### 1. Prerequisites
Ensure you have Python 3.14+ installed globally. Install the required network transport module: `pip install requests`

### 2. Etsy Developer App Provisioning
* Access the Etsy Developer Console and register a new Seller Tool application intended for private individual use.
* Navigate to your app dashboard configuration and append your callback routing environment with a local system listener: `http://localhost:8080`
* Extract your unique app parameters: Keystring (API Key) and Shared Secret.

### 3. Executing the One-Time Auth Handshake
* Execute the setup helper file to initialize your permission structure token matrix: `python get_tokens.py`
* Follow the command-line interface prompts to authenticate via your web browser, grant scope permissions to your shop data (`transactions_r`), and copy the loopback redirect string parameter back into the active prompt window to generate `tokens.json`.

---

## Usage Instructions
Configure the main tracking constants block inside auto_print.py with your respective app identities:

`KEYSTRING = "YOUR_KEYSTRING_HERE"` <br>
`SHARED_SECRET = "YOUR_SHARED_SECRET_HERE"` <br>
`SHOP_ID = "YOUR_NUMERIC_SHOP_ID_HERE"`

### Target Hardware Routing
The background daemon automatically outputs structural payloads directly onto your workstation's configured primary system device. Ensure that your target fulfillment thermal line or packing slip printer is explicitly mapped as the System Default Printer within your Windows Control Panel or macOS System Settings before launching.

### Launching the Daemon
Run the persistent monitoring daemon from your project root: `python auto_print.py` <br>

### Safety Operational Cutoffs
By default, the daemon features a hardcoded linear timestamp boundary filter designed to prevent the accidental consumption of deep storefront fulfillment backlogs. Modify the `SCRIPT_START_TIME` epoch variable within `auto_print.py` to match your targeted historical shift window boundaries.
