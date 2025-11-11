import os
import pickle
import configparser
from pathlib import Path
from Crypto.Cipher import AES
import numpy as np
import time
from dotenv import load_dotenv

class Decrypter:
    def __init__(self):
        """
        Initializes the decrypter and sets up all necessary paths correctly.
        """
       
        # --- Configuration (MUST match the encryption script) ---
        self.CLIENT_BUNDLE_DIR = Path("client_bundle")
        self.CONFIG_FILE = self.CLIENT_BUNDLE_DIR / "assets" / "config.ini"
        self.ENV_PATH = self.CLIENT_BUNDLE_DIR/".env"

        # Define paths for our two encrypted files
        self.ENCRYPTED_MODEL_FILE = self.CLIENT_BUNDLE_DIR / "model" / "model.dat"
        self.ENCRYPTED_SCALER_FILE = self.CLIENT_BUNDLE_DIR / "model" / "scaler.dat"
        
        print("--- [Decrypter Initialized] ---")
        print(f"Looking for bundle in: {self.CLIENT_BUNDLE_DIR}")


    def load_key_from_config(self):
        """
        It reads the config.ini file to reassemble the AES key.
        This is the "treasure map" logic that PyArmor protects.
        """
        print("... Loading application configuration ...")
        key_parts = ['ba3016408eb53062']
        
        try:
            if not self.CONFIG_FILE.exists():
                raise FileNotFoundError(f"Configuration file not found: {self.CONFIG_FILE}")
                
            config = configparser.ConfigParser()
            config.read(self.CONFIG_FILE)

            if not self.ENV_PATH.exists():
                raise FileNotFoundError(f"Environment file not found: {self.ENV_PATH}")
            
            # Load the .env file from the specific path
            load_dotenv(dotenv_path=self.ENV_PATH)

            key_parts.append(config['Performance']['render_thread_id'])
            key_parts.append(os.getenv("AUTH_KEY"))
            key_parts.append(config['Internal']['service_guid'])
                
            # Recombine the parts and convert from hex string back to raw bytes
            reassembled_key_hex = "".join(key_parts)
            key = bytes.fromhex(reassembled_key_hex)
            print("... Configuration loaded. Key reassembled in memory ...")
            
            return key

        except Exception as e:
            print(f"\nFATAL ERROR: Failed to load security module. {e}")
            print("Application may be tampered with. Exiting.")
            return None

    def decrypt_and_load_file(self, file_path: Path, key: bytes):
        """
        Helper function to read, decrypt, and deserialize a single file
        directly into RAM. Returns the in-memory object (model, scaler, etc.)
        """
        print(f"... Loading encrypted asset: {file_path.name}")
        try:
            # 1. Read the encrypted file (nonce + tag + ciphertext)
            with open(file_path, 'rb') as f:
                nonce = f.read(16)
                tag = f.read(16)
                ciphertext = f.read()

            # 2. Decrypt and verify in memory
            cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
            decrypted_bytes = cipher.decrypt_and_verify(ciphertext, tag)
            
            # 3. Deserialize from bytes directly into RAM
            in_memory_object = pickle.loads(decrypted_bytes)
            
            print(f"... Successfully loaded {file_path.name} into RAM.")
            return in_memory_object

        except ValueError:
            print(f"\nFATAL ERROR: DECRYPTION FAILED for {file_path.name}!")
            print("The file is corrupt or has been tampered with (GCM check failed).")
            return None
        except FileNotFoundError:
            print(f"\nFATAL ERROR: Asset file not found! {file_path}")
            return None
        except Exception as e:
            print(f"\nFATAL ERROR: Could not load asset {file_path.name}. {e}")
            return None


    def load_assets(self):
        """
        Main application logic to load and return assets.
        This is the primary method to be called from other scripts.
        """
        print("--- [Asset Loading Process Started] ---")
        start_time = time.time()
        
        # 1. Reassemble the key.
        key = self.load_key_from_config()
        
        if key is None:
            return None, None # Exit if key reassembly failed
        
        # 2. Decrypt and load BOTH files into RAM
        model = self.decrypt_and_load_file(self.ENCRYPTED_MODEL_FILE, key)
        scaler = self.decrypt_and_load_file(self.ENCRYPTED_SCALER_FILE, key)
        
        # Clear the key from memory as soon as it's no longer needed
        del key
        
        if not model or not scaler:
            print("Failed to load all required assets. Exiting.")
            return None, None

        load_time = time.time() - start_time
        print(f"\n--- [All Assets Loaded Successfully] ---")
        print(f"Secure load time: {load_time:.4f} seconds.")

        return model, scaler