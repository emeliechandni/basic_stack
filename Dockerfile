# 1. Använd en stabil och lättviktig Python-image
FROM python:3.12-slim

# 2. Sätt arbetskatalog
WORKDIR /app

# 3. Installera systemberoenden som behövs för ChromaDB och PDF-hantering
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 4. Installera Poetry
RUN pip install poetry

# 5. Kopiera projektfiler (pyproject.toml och lock-filen)
COPY pyproject.toml poetry.lock* ./

# 6. Konfigurera Poetry att inte skapa virtuella miljöer inuti containern
RUN poetry config virtualenvs.create false && poetry install --no-interaction --no-ansi --no-root

# 7. Kopiera resten av koden
COPY . .

# 8. Exponera porten som FastAPI körs på
EXPOSE 8000

# 9. Starta appen
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
