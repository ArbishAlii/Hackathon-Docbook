"""
RAG orchestration service for RAG Chatbot
Coordinates retrieval and generation processes
"""
from typing import List, Optional
from ..models.retrieved_context import RetrievedContext
from ..models.source_reference import SourceReference
from ..services.retrieval_service import RetrievalService
from ..services.response_service import ResponseService
from ..utils.logging import log_info, log_error
from ..config.settings import settings


class RAGService:
    def __init__(self):
        self.retrieval_service = RetrievalService()
        self.response_service = ResponseService()
    
    async def answer_question(self, 
                            question: str, 
                            session_id: Optional[str] = None,
                            selected_text: Optional[str] = None) -> dict:
        """
        Answer a question based on the book content
        """
        try:
            log_info(f"Processing question: {question[:50]}...")
            
            # Validate input
            if not question or len(question.strip()) == 0:
                raise ValueError("Question cannot be empty")
            
            if len(question) > settings.max_query_length:
                raise ValueError(f"Question exceeds maximum length of {settings.max_query_length} characters")
            
            # If selected_text is provided, use it as the context
            if selected_text:
                log_info("Using selected-text mode for question answering")
                
                if len(selected_text) > settings.max_selected_text_length:
                    raise ValueError(f"Selected text exceeds maximum length of {settings.max_selected_text_length} characters")
                
                # For selected text mode, we'll create embeddings directly from the selected text
                retrieved_context = await self.retrieval_service.get_context_for_selected_text(
                    question, selected_text
                )
            else:
                # Standard mode - retrieve from the entire book
                retrieved_context = await self.retrieval_service.get_context_for_question(question)
            
            # Generate response based on retrieved context
            if retrieved_context.retrieved_chunks:
                response = await self.response_service.generate_response(
                    question=question,
                    context=retrieved_context,
                    session_id=session_id
                )
                
                # Create source references from the retrieved context
                sources = []
                for chunk in retrieved_context.retrieved_chunks:
                    source = SourceReference(
                        message_id=None,  # Will be set when the message is saved
                        chapter=chunk.chapter,
                        section=chunk.section,
                        url=chunk.source_url,
                        text_snippet=chunk.text_content[:200] + "..." if len(chunk.text_content) > 200 else chunk.text_content
                    )
                    sources.append(source)
                
                log_info("Question answered successfully with retrieved context")
                
                return {
                    "response": response,
                    "sources": sources,
                    "retrieval_details": {
                        "chunks_count": len(retrieved_context.retrieved_chunks),
                        "query": retrieved_context.query
                    }
                }
            else:
                # No context found - return the non-hallucination response
                log_info("No context found for the question, returning non-hallucination response")
                
                fallback_response = "This information is not available in the book."
                
                return {
                    "response": fallback_response,
                    "sources": [],
                    "retrieval_details": {
                        "chunks_count": 0,
                        "query": question
                    }
                }
        except Exception as e:
            log_error("Error in RAG service", e)
            raise
    
    async def validate_content_exists(self, content: str) -> bool:
        """
        Check if any content in the vector store matches the provided content
        """
        try:
            if not content or len(content.strip()) == 0:
                return False
            
            # Perform a search to see if there are similar chunks
            retrieved_context = await self.retrieval_service.get_context_for_question(content, limit=1)
            
            # If we found any results with reasonable similarity, content exists
            if retrieved_context.retrieved_chunks and retrieved_context.similarity_scores:
                # Check if the highest similarity score is above threshold
                max_similarity = max(retrieved_context.similarity_scores)
                return max_similarity >= settings.default_similarity_threshold
            
            return False
        except Exception as e:
            log_error("Error validating content existence", e)
            raise