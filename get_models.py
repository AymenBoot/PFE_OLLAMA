import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

with open("models_list.txt", "w") as f:
    for m in genai.list_models():
        f.write(f"{m.name} -> {m.supported_generation_methods}\n")

print("Liste des modèles sauvegardée dans models_list.txt")
