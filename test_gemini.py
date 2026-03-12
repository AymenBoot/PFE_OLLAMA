import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

def test_gemini():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("Erreur: GOOGLE_API_KEY non trouvee dans le fichier .env")
        return

    print(f"Tentative de connexion a Gemini avec la cle: {api_key[:5]}...{api_key[-5:]}")
    
    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=api_key
        )
        response = llm.invoke("Bonjour, es-tu pret a m'aider pour mon PFE ?")
        print("\nReponse de Gemini:")
        print(response.content)
        print("\n✅ Verification reussie: L'API Gemini est fonctionnelle.")
    except Exception as e:
        print(f"\n❌ Erreur lors de l'appel a l'API Gemini: {e}")

if __name__ == "__main__":
    test_gemini()
