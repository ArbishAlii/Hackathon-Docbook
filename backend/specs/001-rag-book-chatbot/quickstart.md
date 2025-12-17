# Quickstart Guide: AI-Spec-Driven Book with Embedded RAG Chatbot

## Prerequisites

- Python 3.11+
- Access to Cohere API (for embeddings)
- Access to OpenAI API (for response generation)
- Qdrant Cloud account and cluster
- Neon Serverless Postgres database
- Docusaurus project for the book

## Environment Setup

1. Create a `.env` file with the following environment variables:

```bash
# Database configuration
NEON_DB_URL="postgresql://username:password@ep-...us-east-1.aws.neon.tech/dbname?sslmode=require"

# Qdrant configuration
QDRANT_URL="https://your-cluster-id.europe-west3-0.gcp.cloud.qdrant.io"
QDRANT_API_KEY="your-api-key"

# Cohere API
COHERE_API_KEY="your-cohere-api-key"

# OpenAI API
OPENAI_API_KEY="your-openai-api-key"
```

## Backend Setup

1. Install dependencies:

```bash
pip install fastapi uvicorn python-dotenv cohere openai qdrant-client asyncpg
```

2. Initialize the backend service:

```bash
cd backend
uvicorn src.api.main:app --reload --port 8000
```

The backend will be available at `http://localhost:8000`.

## Data Ingestion

1. Prepare your book content as Markdown files organized by chapters/sections.

2. Run the ingestion script to convert Markdown content into vector embeddings:

```bash
python -m src.ingestion.ingest_content --source-path ./book-content/
```

This will chunk the content, generate embeddings using Cohere API, and store them in Qdrant Cloud.

## Frontend Integration

1. Install the chatbot component in your Docusaurus site:

```bash
# Add the chatbot widget to your Docusaurus pages
# The widget will communicate with your backend API
```

2. Configure the API endpoint in your frontend to point to your backend service.

## Testing the System

1. Start the backend service:

```bash
uvicorn src.api.main:app --reload --port 8000
```

2. Ask questions about your book content through the API:

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_token": "session-123",
    "message": "What are the key principles of RAG systems?"
  }'
```

3. Verify that responses are grounded in your book content and include proper citations.

## Selected-Text Mode

To test selected-text mode, include the `selected_text` parameter in your API call:

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_token": "session-123",
    "message": "Explain this concept in more detail",
    "selected_text": "The key concept of RAG systems is to retrieve relevant information from a knowledge base before generating responses."
  }'
```

This will restrict the response to only information from the provided text.

## Verification

1. Confirm all responses are grounded in book content (no hallucinations)
2. Verify citations point to correct chapters/sections
3. Test selected-text mode to ensure it restricts responses appropriately
4. Check that "Not available in the book" responses appear when no relevant context is found
5. Ensure session history is properly maintained