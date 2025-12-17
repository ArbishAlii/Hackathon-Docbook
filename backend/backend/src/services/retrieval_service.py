"""
Vector retrieval service for RAG Chatbot
Handles searching for relevant content in the vector store
"""
from typing import List
from ..models.retrieved_context import RetrievedContext
from ..models.book_content_chunk import BookContentChunk
from ..vector_store.qdrant_manager import QdrantManager
from ..services.embeddings import EmbeddingService
from ..utils.logging import log_info, log_error


class RetrievalService:
    def __init__(self):
        self.qdrant_manager = QdrantManager()
        self.embedding_service = EmbeddingService()
    
    async def get_context_for_question(self, question: str, limit: int = 5) -> RetrievedContext:
        """
        Retrieve relevant context for a given question
        """
        try:
            log_info(f"Retrieving context for question: {question[:50]}...")
            
            # Generate embedding for the question
            question_embedding = await self.embedding_service.generate_embedding(question)
            
            # Search in Qdrant for similar content
            results = self.qdrant_manager.search_similar(
                query_embedding=question_embedding,
                limit=limit
            )
            
            # Convert results to BookContentChunk objects
            retrieved_chunks = []
            similarity_scores = []
            
            for result in results:
                payload = result['payload']
                
                chunk = BookContentChunk(
                    id=result['id'],  # Actually the Qdrant ID
                    chapter=payload.get('chapter'),
                    section=payload.get('section'),
                    text_content=payload.get('text_content', ''),
                    source_url=payload.get('source_url'),
                    embedding_vector=[],  # We don't need the embedding vector for the response
                    metadata=payload.get('metadata', {})
                )
                
                retrieved_chunks.append(chunk)
                similarity_scores.append(result['score'])
            
            context = RetrievedContext(
                query=question,
                retrieved_chunks=retrieved_chunks,
                similarity_scores=similarity_scores
            )
            
            log_info(f"Retrieved {len(retrieved_chunks)} relevant chunks")
            return context
        except Exception as e:
            log_error("Error retrieving context for question", e)
            raise
    
    async def get_context_for_selected_text(self, question: str, selected_text: str) -> RetrievedContext:
        """
        Retrieve context when the user provides specific text to search within
        """
        try:
            log_info("Retrieving context for selected text mode")
            
            # Generate embeddings for the selected text
            selected_text_embedding = await self.embedding_service.generate_embedding(selected_text)
            
            # Since we're working with selected text, we'll temporarily store it in Qdrant
            # and then perform the search against it.
            # For a true selected-text mode, we'd usually create a temporary embedding
            # rather than storing permanently, but for this implementation we'll 
            # simulate it by treating the selected text as if it were in the store.
            
            # In a real implementation, we might temporarily add the selected text
            # to the vector store, search against it, then remove it.
            # For now, we'll just create a context with the selected text as the only chunk.
            
            chunk = BookContentChunk(
                chapter="Selected Text",
                section="User Selected",
                text_content=selected_text,
                source_url="",
                embedding_vector=selected_text_embedding,
                metadata={"selected_text": True}
            )
            
            context = RetrievedContext(
                query=question,
                retrieved_chunks=[chunk],
                similarity_scores=[1.0]  # Perfect match score since it's the exact text
            )
            
            log_info("Created context from selected text")
            return context
        except Exception as e:
            log_error("Error retrieving context for selected text", e)
            raise