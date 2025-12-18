#!/usr/bin/env python3
import os
import base64
import pyotp
from datetime import datetime

# Required paths for persistent storage
SEED_FILE = "/data/seed.txt"
LOG_FILE = "/cron/last_code.txt"

def log_code():
    try:
        # 1. Read the hex seed
        if not os.path.exists(SEED_FILE):
            return

        with open(SEED_FILE, "r") as f:
            seed_hex = f.read().strip()

        # 2. Generate TOTP (must match API logic: SHA1, 30s)
        seed_bytes = bytes.fromhex(seed_hex)
        base32_seed = base64.b32encode(seed_bytes).decode('utf-8')
        totp = pyotp.TOTP(base32_seed)
        code = totp.now()

        # 3. Use UTC timestamp in the specific required format
        timestamp = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')

        # 4. Log to the persistent volume
        log_entry = f"{timestamp} - 2FA Code: {code}\n"
        
        os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
        with open(LOG_FILE, "a") as f:
            f.write(log_entry)

    except Exception as e:
        print(f"Cron Error: {e}")

if __name__ == "__main__":
    log_code()