import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore
from pinecone import Pinecone, ServerlessSpec

load_dotenv()

def run_ingestion():
    # Configuration
    raw_data_path = "data/raw"
    pinecone_api_key = os.getenv("PINECONE_API_KEY")
    index_name = os.getenv("PINECONE_INDEX_NAME", "pfe")

    # 1. Charger les PDFs
    print("--- Etape 1: Chargement des documents PDF ---")
    documents = []
    pdf_files = [f for f in os.listdir(raw_data_path) if f.endswith(".pdf")]
    
    if not pdf_files:
        print("Aucun fichier PDF trouve dans data/raw !")
        return

    for file in pdf_files:
        print(f"  Chargement: {file}")
        loader = PyPDFLoader(os.path.join(raw_data_path, file))
        documents.extend(loader.load())
    
    print(f"  {len(documents)} pages chargees au total.")

    # 2. Découpage en chunks
    print("--- Etape 2: Decoupage en segments (Chunking) ---")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, 
        chunk_overlap=100
    )
    final_docs = text_splitter.split_documents(documents)
    print(f"  Nombre de segments crees: {len(final_docs)}")

    # 3. Modèle d'embeddings
    print("--- Etape 3: Creation des vecteurs (Embeddings) ---")
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

    # 4. Connexion à Pinecone et création/vérification de l'index
    print("--- Etape 4: Connexion a Pinecone ---")
    pc = Pinecone(api_key=pinecone_api_key)

    existing_indexes = [idx.name for idx in pc.list_indexes()]
    
    if index_name not in existing_indexes:
        print(f"  Creation de l'index Pinecone: '{index_name}'...")
        pc.create_index(
            name=index_name,
            dimension=384,  # dimension pour all-MiniLM-L6-v2
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1")
        )
        print(f"  Index '{index_name}' cree avec succes.")
    else:
        print(f"  Index '{index_name}' deja existant, utilisation en cours...")

    # 5. Indexation des documents dans Pinecone
    print("--- Etape 5: Indexation des documents dans Pinecone ---")
    vectorstore = PineconeVectorStore.from_documents(
        documents=final_docs,
        embedding=embeddings,
        index_name=index_name,
        pinecone_api_key=pinecone_api_key
    )
    
    print(f"\nSucces ! {len(final_docs)} segments indexes dans Pinecone (index: '{index_name}').")

if __name__ == "__main__":
    run_ingestion()