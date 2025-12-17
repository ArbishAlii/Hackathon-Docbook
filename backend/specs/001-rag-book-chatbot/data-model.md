# Data Model: AI-Spec-Driven Book with Embedded RAG Chatbot

## Entities

### ChatSession
Represents a conversation with the chatbot, including history of questions and responses
- `id`: UUID (primary key)
- `session_token`: String (anonymous identifier stored in browser)
- `created_at`: DateTime 
- `updated_at`: DateTime
- `messages`: Array of Message objects
- `metadata`: JSON (additional session information)

### Message
Represents a single message in the conversation
- `id`: UUID (primary key)
- `session_id`: UUID (foreign key to ChatSession)
- `role`: String (either "user" or "assistant")
- `content`: Text (the actual message content)
- `timestamp`: DateTime
- `sources`: Array of SourceReference objects (for assistant messages)

### SourceReference
Represents the source of information in an assistant response
- `id`: UUID (primary key)
- `message_id`: UUID (foreign key to Message)
- `chapter`: String (chapter title where information originated)
- `section`: String (section title where information originated)
- `url`: String (URL to the specific part of the book)
- `text_snippet`: Text (the actual text that was used as context)

### BookContentChunk
Represents a semantically indexed segment of the book content stored in the vector database
- `id`: UUID (primary key)
- `chapter`: String (chapter title)
- `section`: String (section title)
- `text_content`: Text (the actual content)
- `source_url`: String (URL to the content in the book)
- `embedding_vector`: Array of floats (the vector representation of the content)
- `metadata`: JSON (additional information like page numbers, etc.)

### RetrievedContext
Represents the relevant portions of book content retrieved in response to a user query
- `id`: UUID (primary key)
- `query`: String (the original user query)
- `retrieved_chunks`: Array of BookContentChunk objects
- `retrieval_timestamp`: DateTime
- `similarity_scores`: Array of floats (scores for each retrieved chunk)