# Research: AI-Spec-Driven Book with Embedded RAG Chatbot

## Decision: RAG Architecture Components
**Rationale**: Based on the feature specification, we'll implement a RAG system using the specified technology stack:
- Frontend: Docusaurus integration with embedded chat widget
- Backend: FastAPI service for orchestration
- Vector database: Qdrant Cloud for semantic search
- Relational database: Neon Serverless Postgres for session persistence
- Embeddings: Cohere API for text embeddings
- LLM: OpenAI Agents for response generation

## Decision: Content Chunking Strategy
**Rationale**: To ensure effective retrieval, book content will be chunked at the paragraph or sub-section level with overlap to maintain semantic coherence. This balances retrieval precision with the need to maintain context for the LLM.

**Alternatives considered**: 
- Chunking by entire chapters: Too coarse for precise retrieval
- Sentence-level chunks: Might lose context needed for coherent responses
- Fixed-size character chunks: Risk of breaking semantic units

## Decision: Selected-Text Mode Implementation
**Rationale**: Selected-text mode will restrict the search context to only the highlighted text by creating temporary embeddings of the selected text and searching against these instead of the full book corpus. This ensures strict adherence to the requirement that responses only come from the selected text.

**Alternatives considered**:
- Filtering results post-retrieval: Less reliable as it doesn't prevent the LLM from having access to the full context
- Maintaining separate indexes: More complex but unnecessary since temporary embeddings can be efficiently created on demand

## Decision: Non-Hallucination Enforcement
**Rationale**: The system will implement strict guardrails to prevent hallucination:
- If no relevant context is retrieved, respond with "Not available in the book"
- Context will be explicitly injected into the system prompt with strict instructions
- LLM will be instructed to cite sources from the provided context only

**Alternatives considered**:
- Post-generation fact-checking: Higher latency and complexity
- Confidence scoring: Still allows potential hallucination if confidence threshold is not set properly

## Decision: Session Management
**Rationale**: Chat sessions will be persisted in Neon Postgres with anonymous session IDs stored in browser local storage. This balances the need for conversation continuity with privacy requirements (no user accounts needed).

## Decision: Error Handling
**Rationale**: The system will implement comprehensive error handling for external service failures (Qdrant, Cohere, OpenAI) with appropriate user-facing messages and fallback behaviors. This ensures a reliable user experience despite external dependencies.

**Alternatives considered**:
- Client-side only storage: Would lose history across devices/browsers
- Full account system: Adds unnecessary complexity for the core use case