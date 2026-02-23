from dotenv import load_dotenv
import os

load_dotenv()

google_key = os.getenv("GOOGLE_API_KEY")
maps_key = os.getenv("GOOGLE_MAPS_API_KEY")

print(f"GOOGLE_API_KEY: {google_key[:20]}..." if google_key else "GOOGLE_API_KEY: NOT FOUND")
print(f"GOOGLE_MAPS_API_KEY: {maps_key[:20]}..." if maps_key else "GOOGLE_MAPS_API_KEY: NOT FOUND")

if google_key and maps_key:
    print("\n[OK] Both API keys loaded successfully!")
else:
    print("\n[ERROR] One or more API keys missing!")
    print("\nMake sure your .env file is in:", os.getcwd())
