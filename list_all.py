import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    api_key = os.getenv("OPENAI_API_KEY") # Backup au cas où

genai.configure(api_key=api_key)

print(f"--- Liste complète des modèles ---")
try:
    for m in genai.list_models():
        print(f"Name: {m.name} | Methods: {m.supported_generation_methods}")
except Exception as e:
    print(f"Erreur : {e}")
