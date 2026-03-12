import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key or "votre_cle" in api_key:
    # On essaie de voir si la clé est par erreur dans OPENAI_API_KEY
    alt_key = os.getenv("OPENAI_API_KEY")
    if alt_key and alt_key.startswith("AIza"):
        api_key = alt_key
        print("Note: Clé Google détectée dans OPENAI_API_KEY")

if not api_key:
    print("Erreur : Aucune clé API trouvée dans .env")
    exit(1)

genai.configure(api_key=api_key)

print(f"--- Modèles accessibles avec la clé ({api_key[:10]}...) ---")
try:
    models = genai.list_models()
    count = 0
    for m in models:
        methods = m.supported_generation_methods
        if 'generateContent' in methods:
            print(f"- {m.name} (ID court: {m.name.split('/')[-1]})")
            count += 1
    if count == 0:
        print("Aucun modèle de génération de contenu trouvé.")
except Exception as e:
    print(f"Erreur lors de la récupération des modèles : {e}")
