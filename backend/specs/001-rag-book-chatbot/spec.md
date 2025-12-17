# Feature Specification: Embedded RAG Chatbot for AI-Spec-Driven Book

**Feature Branch**: `001-rag-book-chatbot`
**Created**: 2025-12-17
**Status**: Draft
**Input**: User description: "Project: Embedded Retrieval-Augmented Generation (RAG) Chatbot for AI-Spec-Driven Book Target audience: - Readers of the published Docusaurus book - Evaluators reviewing AI-native, spec-driven software development - Developers learning RAG system integration Primary focus: - Accurate question answering strictly from book content - Seamless chatbot integration within Docusaurus - Selected-text–constrained question answering - Production-style RAG architecture using modern cloud services System components: - Frontend: Docusaurus site with embedded chat interface - Backend: FastAPI-based RAG service - Vector database: Qdrant Cloud (Free Tier) - Relational database: Neon Serverless Postgres - Embeddings & reranking: Cohere API - LLM orchestration: OpenAI Agents / ChatKit SDK Environment configuration (via environment variables only): neon_db_url : psql 'postgresql://neondb_owner:npg_eRVjQu8xd7oA@ep-lively-silence-a4cmhr7m-pooler.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require' QDRANT_URL= "https://06d69b3b-d443-4c3b-a4cb-15b60471836b.europe-west3-0.gcp.cloud.qdrant.io" QDRANT_API_KEY= "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.vbUHbs-h0NWXHJtxtEO_grTbUSGcs6pCpdSH3IddtEo" cluster id : 06d69b3b-d443-4c3b-a4cb-15b60471836b cohere api key: Gq4GXeGymGlt66MtHq1FH7Kxo7vPbj0oduo4iH89 Success criteria: - Chatbot answers are 100% grounded in retrieved book content - Each answer references the relevant chapter or section - Selected-text mode answers only from user-highlighted text - System clearly responds with "Not available in the book" when context is missing - Chatbot operates fully within the deployed GitHub Pages site - Backend API responds within acceptable latency (<3 seconds average) Functional scope: - Markdown ingestion and chunking of book content - Semantic embedding and storage in Qdrant - Context retrieval using vector similarity search - Prompt assembly with strict system constraints - Response generation using OpenAI Agents - Session logging in Neon Postgres Constraints: - No external web search or browsing - No answers based on model prior knowledge - No hallucinated or speculative responses - All secrets managed via environment variables - Stateless frontend with stateful backend persistence Not building: - General-purpose chatbot unrelated to the book - Fine-tuned LLM models - User authentication or payments - External knowledge base beyond the book - Analytics dashboard (optional future work) Completion definition: - Book deployed via GitHub Pages - RAG backend deployed and reachable - Chatbot embedded and functional inside Docusaurus - Documentation explains architecture, data flow, and limitations"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Ask Questions About Book Content (Priority: P1)

As a reader of the AI-Spec-Driven Book, I want to ask questions about the book content so that I can quickly find answers without manually searching through the entire book.

**Why this priority**: This is the core value proposition of the RAG chatbot - allowing readers to get answers to their questions directly from the book content. This provides the primary utility of the feature and enables the key use case.

**Independent Test**: Can be fully tested by entering questions about book content and verifying accurate, grounded responses with proper source references. Delivers immediate value by reducing the time needed to find specific information in the book.

**Acceptance Scenarios**:

1. **Given** I am viewing the book with the integrated chatbot, **When** I ask a question about the book content, **Then** I receive an answer that is 100% grounded in the book with source references indicating the relevant chapter or section.
2. **Given** I have asked a question, **When** the system cannot find relevant content in the book, **Then** it explicitly responds with "Not available in the book" without hallucinating or speculating.
3. **Given** I have asked a question, **When** I receive a response, **Then** the response includes a clear citation to the specific chapter or section where the information came from.

---

### User Story 2 - Ask Questions About Selected Text (Priority: P2)

As a reader studying specific sections of the book, I want to highlight text and ask questions only about that selected content so that I can get focused answers related to just my area of interest.

**Why this priority**: This allows readers to engage deeply with specific sections of the book, supporting focused study and detailed understanding of particular topics. Enhances the learning experience.

**Independent Test**: Can be fully tested by selecting text in the book, asking questions about that text, and verifying that the response comes only from the selected portion. Delivers value by enabling granular study of specific content.

**Acceptance Scenarios**:

1. **Given** I have highlighted specific text in the book, **When** I ask a question using the selected-text mode, **Then** the chatbot responds only based on the highlighted text, ignoring all other book content.
2. **Given** I am in selected-text mode with some highlighted content, **When** my question concerns information outside the selected text, **Then** the system explicitly states "Not available in the selected text" or similar.

---

### User Story 3 - Browse Chat History and Conversations (Priority: P3)

As a reader engaging with the book over time, I want to view my previous conversations with the chatbot so that I can continue my learning journey and reference past questions and answers.

**Why this priority**: Enables continued learning across sessions, helping readers build knowledge over time and review previous insights. Maintains continuity of the learning experience.

**Independent Test**: Can be fully tested by having a conversation with the chatbot, navigating away, returning, and verifying the previous conversation is accessible. Delivers value by providing persistent learning context.

**Acceptance Scenarios**:

1. **Given** I have had a conversation with the chatbot, **When** I return to the book later, **Then** I can view my previous questions and the chatbot's responses.
2. **Given** I am viewing the book, **When** I start a new conversation, **Then** I can still access previous conversations from the same session or earlier sessions.

---

### Edge Cases

- What happens when the backend is temporarily unavailable or responding slowly? How should the chatbot interface handle connection timeouts or errors?
- How does the system handle extremely long questions or queries that might exceed token limits?
- What occurs when users ask ambiguous questions that could relate to multiple parts of the book?
- How does the system handle questions that span multiple chapters or sections?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST store and index book content for semantic search and retrieval
- **FR-002**: System MUST retrieve relevant context from book content based on user questions
- **FR-003**: Users MUST be able to ask questions about the book content through the chat interface
- **FR-004**: System MUST generate responses that are 100% grounded in retrieved book content
- **FR-005**: System MUST include source references indicating the chapter or section for each response
- **FR-006**: System MUST allow users to select text in the book and ask questions constrained to that selected text only
- **FR-007**: System MUST respond with "Not available in the book" when no relevant context is found
- **FR-008**: System MUST log conversations for persistence across sessions
- **FR-009**: System MUST operate within the Docusaurus site environment
- **FR-010**: System MUST respond within 3 seconds on average
- **FR-011**: System MUST NOT perform external web searches or browse the internet
- **FR-012**: System MUST NOT rely on model prior knowledge when book content is insufficient
- **FR-013**: System MUST NOT generate hallucinated or speculative information
- **FR-014**: System MUST manage secrets via environment variables only

### Key Entities *(include if feature involves data)*

- **ChatSession**: Represents a conversation with the chatbot, including history of questions and responses
- **BookContentChunk**: Represents a semantically indexed segment of the book content stored in the vector database
- **RetrievedContext**: Represents the relevant portions of book content retrieved in response to a user query
- **QuestionResponsePair**: Represents a user question and the corresponding system response with source citations

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of chatbot answers are grounded in retrieved book content with proper source citations
- **SC-002**: 100% of cases where no relevant context exists result in "Not available in the book" responses without hallucination
- **SC-003**: Response time averages under 3 seconds per query
- **SC-004**: 90% of users report the chatbot helped them find information faster than manual searching
- **SC-005**: Selected-text mode correctly constrains responses to only the highlighted content in 100% of cases
- **SC-006**: The chatbot is seamlessly integrated into the Docusaurus site without disrupting the reading experience
- **SC-007**: System maintains 95% uptime during typical usage hours