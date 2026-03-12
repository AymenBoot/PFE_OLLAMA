import time
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

def generate_response(query, retriever):
    try:
        # Configuration locale avec Ollama et Llama 3
        llm = ChatOllama(
            model="llama3",
            temperature=0
        )
        
        template = """Vous êtes un assistant médical spécialisé en premiers secours. 
        Utilisez les extraits de documents fournis pour répondre à la question de manière concise et précise. 
        
        Si la réponse n'est pas dans le contexte, dites que vous ne savez pas mais rappelez les numéros d'urgence (15 ou 112).
        
        Contexte: {context}
        
        Question: {question}
        
        Réponse:"""
        
        prompt = ChatPromptTemplate.from_template(template)

        # Mesure du temps de recherche (Retrieval)
        start_retrieval = time.perf_counter()
        context_docs = retriever.invoke(query)
        end_retrieval = time.perf_counter()
        retrieval_time = end_retrieval - start_retrieval

        # Préparation de la chaîne de génération
        # On utilise le contexte récupéré pour la suite
        start_generation = time.perf_counter()
        
        full_prompt = prompt.format(context=context_docs, question=query)
        response = llm.invoke(full_prompt)
        # Extraction du texte si c'est un objet message
        if hasattr(response, 'content'):
            answer = response.content
        else:
            answer = str(response)
            
        end_generation = time.perf_counter()
        generation_time = end_generation - start_generation

        # Calcul des métriques
        total_time = retrieval_time + generation_time
        word_count = len(answer.split())
        words_per_second = word_count / generation_time if generation_time > 0 else 0

        # Affichage des performances dans la console
        print(f"\n--- Statistiques de performance ---")
        print(f"Temps de recherche (Retrieval): {retrieval_time:.2f}s")
        print(f"Temps de génération (Ollama): {generation_time:.2f}s")
        print(f"Temps total: {total_time:.2f}s")
        print(f"Débit de génération: {words_per_second:.2f} mots/s")
        print(f"-----------------------------------\n")
        
        return answer

    except Exception as e:
        return f"Erreur lors de la génération de la réponse avec Ollama : {str(e)}"