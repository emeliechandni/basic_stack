import os
from fastapi import FastAPI
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

app = FastAPI(title="Projekt Fly MVP")

# 1. Setup - Här är den korrekta raden med både 'host' och portnumret
OLLAMA_BASE_URL = "http://host.docker.internal:11434"

embeddings = OllamaEmbeddings(
    model="deepseek-coder-v2:lite", 
    base_url=OLLAMA_BASE_URL
)
llm = ChatOllama(
    model="deepseek-coder-v2:lite", 
    base_url=OLLAMA_BASE_URL
)

db = Chroma(persist_directory="./db", embedding_function=embeddings)

#embeddings = OllamaEmbeddings(model="deepseek-coder-v2:lite")
#db = Chroma(persist_directory="./db", embedding_function=embeddings)
#llm = ChatOllama(model="deepseek-coder-v2:lite")

# 2. Skapa en retriever (sökmotor)
retriever = db.as_retriever(search_kwargs={"k": 1})

# 3. Definiera prompt-mallen
template = """Du är en hjälpsam assistent. Använd följande kontext för att svara på frågan.
Om du inte vet svaret, säg att du inte vet.

Kontext:
{context}

Fråga: {question}
"""
prompt = ChatPromptTemplate.from_template(template)

# 4. Bygg kedjan manuellt (Modern LCEL-standard)
# Detta kallas en "Chain". Vi skickar in kontext och fråga -> Prompt -> Modell -> Text
def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

rag_chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}

    | prompt
    | llm
    | StrOutputParser()
)

@app.get("/")
def status():
    return {"status": "Hjärtat slår!", "stack": "Modern LCEL"}

@app.get("/ask")
def ask_ai(question: str):
    # Vi hämtar dokumenten manuellt först för att se vad vi hittar
    docs = retriever.invoke(question)
    print(f"🔍 Hittade {len(docs)} relevanta textbitar")
    
    answer = rag_chain.invoke(question)
    return {
        "question": question,
        "answer": answer,
        "sources": [d.page_content for d in docs] # Detta visar vad AI:n fick läsa!
    }