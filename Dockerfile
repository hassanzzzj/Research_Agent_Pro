FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip

# ADK ki missing dependencies
RUN pip install --no-cache-dir deprecated==1.2.14 pydantic==2.8.2

# litellm — Groq aur other providers ke liye zaroor chahiye
RUN pip install --no-cache-dir litellm

# Baki sari requirements
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8080

CMD ["python", "app.py"]