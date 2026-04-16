import os
from langchain_community.document_loaders import DirectoryLoader, TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

def run_ingestion():
    print("🚀 Startar ingestion för text och PDF...")
    
    # Vi mappar filändelser till rätt laddare
    loader_mapping = {
        ".txt": TextLoader,
        ".pdf": PyPDFLoader
    }
    
    docs = []
    for ext, loader_cls in loader_mapping.items():
        loader = DirectoryLoader('./data', glob=f"*{ext}", loader_cls=loader_cls)
        docs.extend(loader.load())
    
    print(f"📄 Laddade totalt {len(docs)} dokument.")

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    splits = text_splitter.split_documents(docs)
    
    embeddings = OllamaEmbeddings(model="deepseek-coder-v2:lite")

    vectorstore = Chroma.from_documents(
        documents=splits, 
        embedding=embeddings, 
        persist_directory="./db"
    )
    print(f"✅ Ingestion klar! {len(splits)} textbitar sparade i /db")

if __name__ == "__main__":
    run_ingestion()