from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from src.retrieval import get_retriever
from src.generation import generate_response
from src.safety_layer import check_emergency, get_medical_disclaimer

app = FastAPI(title="PFE RAG API", description="API pour l'Assistant Médical Intelligent")

# Configuration CORS pour autoriser le frontend React (par défaut sur 5173 avec Vite)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # À restreindre en production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Chargement du retriever au démarrage
retriever = None

@app.on_event("startup")
async def startup_event():
    global retriever
    try:
        retriever = get_retriever()
        print("✅ Système RAG initialisé avec succès.")
    except Exception as e:
        print(f"❌ Erreur lors de l'initialisation du RAG : {e}")

class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    if not retriever:
        raise HTTPException(status_code=500, detail="Retriever non initialisé.")
    
    try:
        # Vérification d'urgence (Safety Layer)
        is_emergency = check_emergency(request.message)
        
        # Génération RAG
        result = generate_response(request.message, retriever)
        
        return {
            "answer": result["answer"],
            "metrics": result["metrics"],
            "is_emergency": is_emergency,
            "disclaimer": get_medical_disclaimer()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/docs-list")
async def get_docs_list():
    raw_path = "data/raw"
    if os.path.exists(raw_path):
        files = [f for f in os.listdir(raw_path) if f.endswith('.pdf')]
        return {"files": files}
    return {"files": []}

@app.get("/health")
async def health_check():
    return {"status": "ok", "retriever_loaded": retriever is not None}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
