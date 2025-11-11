import os
import pickle
import shutil
from pathlib import Path
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes


# --- Configuration for secure deployment ---
CLIENT_BUNDLE_DIR = Path("client_bundle")
KEY_PATH = "Auth.txt" 
ENV_PATH = CLIENT_BUNDLE_DIR/".env"
CONFIG_FILE = CLIENT_BUNDLE_DIR / "assets" / "config.ini"

# Define paths for two encrypted model files
ENCRYPTED_MODEL_FILE = CLIENT_BUNDLE_DIR / "model" / "model.dat"
ENCRYPTED_SCALER_FILE = CLIENT_BUNDLE_DIR / "model" / "scaler.dat" 

# Define paths for model files
MODEL_FILE = Path('models\Wine_quality_pred.pkl')
SCALER_FILE = Path('models\scaler.pkl') 

def encrypt_file(input_path: Path, output_path: Path, key: bytes):
    """
    Helper function to read, encrypt, and save a single file using AES-GCM.
    """
    print(f"Encrypting '{input_path}' -> '{output_path}'...")
    try:
        # 1. Read the file as raw bytes
        with open(input_path, 'rb') as f:
            file_bytes = f.read()
        
        # 2. Encrypt the data with AES-GCM
        cipher = AES.new(key, AES.MODE_GCM)
        ciphertext, tag = cipher.encrypt_and_digest(file_bytes)
        
        # 3. Save the encrypted file (nonce + tag + ciphertext)
        output_path.parent.mkdir(parents=True, exist_ok=True) 
        with open(output_path, 'wb') as f:
            f.write(cipher.nonce)  # 16 bytes
            f.write(tag)           # 16 bytes
            f.write(ciphertext)
        print(f"Successfully encrypted '{input_path}'.")
        
    except Exception as e:
        print(f"ERROR encrypting '{input_path}': {e}")
        raise # Stop the process if one file fails

def encrypt_and_deploy():
    """
    Loads, encrypts multiple files, and hides the single key
    inside a fake config.ini file.
    """
    print("--- [Step 1: Starting Encryption Process] ---")
    
    # 1. Clean up old bundle if it exists
    if CLIENT_BUNDLE_DIR.exists():
        print(f"Cleaning up old '{CLIENT_BUNDLE_DIR}'...\n")
        shutil.rmtree(CLIENT_BUNDLE_DIR)
        
    # 2. Create the new client bundle directories
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    ENV_PATH.parent.mkdir(parents=True, exist_ok=True)
        
    # 3. Generate a 256-bit (32-byte) key
    key = get_random_bytes(32)
    key_hex = key.hex() # 64 characters
    print(f"Generated ONE AES-256 key for all assets.\n")

    # 4. Create Auth.txt file to store auth key for developers
    key_content = f"""
    # STRICTLY FOR DEVELOPER REFERNECE. 
    AUTH_KEY: {str(key)} \n
    HEX_KEY: {str(key_hex)}
    """
    with open(KEY_PATH, 'w') as f:
        f.write(key_content)
        print("'Auth.txt' File created")
        print("DO NOT SHIP THIS FILE TO CLIENT ---> 'Auth.txt'\n")

    # 5. Encrypt all the files using the same key
    try:
        encrypt_file(MODEL_FILE, ENCRYPTED_MODEL_FILE, key)
        encrypt_file(SCALER_FILE, ENCRYPTED_SCALER_FILE, key)
        print("\nAll assets encrypted successfully.\n")
    except Exception as e:
        print(f"\n--- [Encryption Process FAILED] ---")
        print(f"An error occurred during file encryption: {e}")
        return

    # 6. Hide the key in the fake config.ini file
    # Split 64-char hex key into 4 parts
    part_len = len(key_hex) // 4
    key_chunks = [key_hex[i:i + part_len] for i in range(0, len(key_hex), part_len)]
    print(f"Hiding key parts in '{CONFIG_FILE}' and '{ENV_PATH}...")
    
    #fake config file
    config_content = f"""

    [Performance]
    ; Settings for optimizing render performance
    gpu_acceleration = true
    render_thread_id = {key_chunks[1]}

    [Internal]
    ; Do not modify
    build_version = 1.7.4-prod
    service_guid = {key_chunks[3]}
    """
    
    with open(CONFIG_FILE, 'w') as f:
        f.write(config_content)
    
    env_content = f"""
    AUTH_KEY={key_chunks[2]}
    """

    with open(ENV_PATH, 'w') as f:
        f.write(env_content)
        
    print("\n--- [Encryption Process Complete] ---")
    print(f"Hardcode this key part in decrypt_utils.py -- key_parts: {key_chunks[0]}")
    print(f"The secure '{CLIENT_BUNDLE_DIR}' is ready for deployment.")
    print("-" * 40 + "\n")


if __name__ == "__main__":
    encrypt_and_deploy()

