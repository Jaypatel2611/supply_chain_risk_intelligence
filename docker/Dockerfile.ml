FROM python:3.11-slim

WORKDIR /app

# Install system dependencies required by some Python packages
RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc g++ libxml2-dev libxslt-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY ml-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download spaCy model during build (not at runtime)
RUN python -m spacy download en_core_web_sm

# Copy application code
COPY ml-service/ .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
