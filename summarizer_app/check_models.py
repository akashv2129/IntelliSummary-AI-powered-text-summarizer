import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    raise ValueError("Google API key is missing!")

genai.configure(api_key=API_KEY)

print("\n🔍 AVAILABLE MODELS:\n")

models = genai.list_models()

for m in models:
    print(f"Model ID: {m.name}")
    print(f"Supported Methods: {m.supported_generation_methods}")
    print("-" * 50)
