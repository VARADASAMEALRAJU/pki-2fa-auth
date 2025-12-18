import os
import base64
import time
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
import pyotp

# --- 1. INITIALIZE APP FIRST ---
app = FastAPI()

# --- 2. CONFIGURATION ---
SEED_FILE = "/data/seed.txt"
PRIVATE_KEY_PATH = "/app/student_private.pem"

class SeedRequest(BaseModel):
    encrypted_seed: str

class VerifyRequest(BaseModel):
    code: str

def get_private_key():
    with open(PRIVATE_KEY_PATH, "rb") as key_file:
        return serialization.load_pem_private_key(key_file.read(), None)

# --- 3. ENDPOINTS ---
@app.post("/decrypt-seed")
async def decrypt_seed_endpoint(request: SeedRequest):
    try:
        encrypted_data = base64.b64decode(request.encrypted_seed)
        private_key = get_private_key()
        decrypted_bytes = private_key.decrypt(
            encrypted_data,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        seed_hex = decrypted_bytes.decode('utf-8').strip()
        
        if len(seed_hex) != 64:
            raise ValueError("Invalid seed length")

        os.makedirs(os.path.dirname(SEED_FILE), exist_ok=True)
        with open(SEED_FILE, "w") as f:
            f.write(seed_hex)
        return {"status": "ok"}
    except Exception as e:
        print(f"Decryption error: {e}")
        raise HTTPException(status_code=500, detail="Decryption failed")

@app.get("/generate-2fa")
async def generate_2fa():
    if not os.path.exists(SEED_FILE):
        raise HTTPException(status_code=500, detail="Seed not decrypted yet")
    with open(SEED_FILE, "r") as f:
        seed_hex = f.read().strip()
    
    seed_bytes = bytes.fromhex(seed_hex)
    base32_seed = base64.b32encode(seed_bytes).decode('utf-8')
    totp = pyotp.TOTP(base32_seed)
    valid_for = 30 - (int(time.time()) % 30)
    return {"code": totp.now(), "valid_for": valid_for}
@app.post("/verify-2fa")
async def verify_2fa(request: VerifyRequest):
    if not os.path.exists(SEED_FILE):
        raise HTTPException(status_code=500, detail="Seed not decrypted yet")
    
    with open(SEED_FILE, "r") as f:
        seed_hex = f.read().strip()
    
    # Standard conversion required by specifications
    seed_bytes = bytes.fromhex(seed_hex)
    base32_seed = base64.b32encode(seed_bytes).decode('utf-8')
    
    totp = pyotp.TOTP(base32_seed)
    
    # IMPLEMENTING TOLERANCE: valid_window=1 allows current ± 30 seconds
    is_valid = totp.verify(request.code, valid_window=1)
    
    return {"valid": is_valid}