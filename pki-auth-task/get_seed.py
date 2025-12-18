import requests
import json

# --- THESE TWO LINES ---
STUDENT_ID = "23MH1A4461" 
GITHUB_URL = "https://github.com/VARADASAMEALRAJU/pki-2fa-auth.git"
# ------------------------------

API_URL = "https://eajeyq4r3zljoq4rpovy2nthda0vtjqf.lambda-url.ap-south-1.on.aws"

def request_seed():
    # 1. Read your public key content
    with open("student_public.pem", "r") as f:
        public_key_pem = f.read()

    # 2. Prepare the payload
    # Note: The API needs the public key as a string with \n characters
    payload = {
        "student_id": STUDENT_ID,
        "github_repo_url": GITHUB_URL,
        "public_key": public_key_pem
    }

    print(f"Contacting Instructor API for {STUDENT_ID}...")
    
    try:
        response = requests.post(API_URL, json=payload)
        
        if response.status_code == 200:
            result = response.json()
            encrypted_seed = result.get("encrypted_seed")
            
            # Save the result to a text file
            with open("encrypted_seed.txt", "w") as f:
                f.write(encrypted_seed)
            
            print("SUCCESS! 'encrypted_seed.txt' has been created.")
            print("Keep this file safe; you will need it for the next step.")
        else:
            print(f"FAILED. Status Code: {response.status_code}")
            print(f"Error Message: {response.text}")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    request_seed()