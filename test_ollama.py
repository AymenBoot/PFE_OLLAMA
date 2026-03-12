from src.generation import generate_response

from langchain_core.runnables import RunnableLambda

def mock_retriever_func(query):
    return "Ceci est un contexte de test concernant les pansements."

mock_retriever = RunnableLambda(mock_retriever_func)

def test_ollama_generation():
    print("--- Test de génération locale avec Ollama (Llama 3) ---")
    query = "Comment mettre un pansement ?"
    
    try:
        response = generate_response(query, mock_retriever)
        print("\nRéponse générée :")
        print(response)
        print("\n✅ Test terminé.")
    except Exception as e:
        print(f"\n❌ Erreur pendant le test : {e}")

if __name__ == "__main__":
    test_ollama_generation()
