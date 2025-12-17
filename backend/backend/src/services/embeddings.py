"""
Embedding generation service for RAG Chatbot
Uses Cohere API to generate text embeddings
"""
import os
import cohere
from typing import List
from ..config.settings import settings
from ..utils.logging import log_info, log_error, ChatbotError
from fastapi import status


class EmbeddingService:
    def __init__(self):
        if not settings.cohere_api_key:
            raise ValueError("COHERE_API_KEY environment variable is required")

        self.client = cohere.Client(settings.cohere_api_key)
        self.model = "embed-multilingual-v2.0"  # Using multilingual model for broader coverage

    async def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text
        """
        try:
            log_info(f"Generating embedding for text of length {len(text)}")

            try:
                # Cohere's embed method is synchronous, but we'll keep the async signature
                # to maintain compatibility with other embedding services
                response = self.client.embed(
                    texts=[text],
                    model=self.model
                )

                embedding = response.embeddings[0]
                log_info(f"Generated embedding of dimension {len(embedding)}")

                return embedding
            except cohere.CohereAPIError as e:
                log_error(f"Cohere API error: {str(e)}")
                raise ChatbotError(
                    detail="External service error during embedding generation. Please try again later.",
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE
                )
            except cohere.CohereConnectionError:
                log_error("Failed to connect to Cohere API")
                raise ChatbotError(
                    detail="Failed to connect to the embedding service. Please try again later.",
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE
                )
        except ChatbotError:
            # Re-raise chatbot errors
            raise
        except Exception as e:
            log_error("Error generating embedding", e)
            raise

    async def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts
        """
        try:
            log_info(f"Generating embeddings for {len(texts)} texts")

            try:
                # Cohere allows up to 96 texts per request
                max_batch_size = 96
                all_embeddings = []

                for i in range(0, len(texts), max_batch_size):
                    batch = texts[i:i + max_batch_size]
                    response = self.client.embed(
                        texts=batch,
                        model=self.model
                    )
                    all_embeddings.extend(response.embeddings)

                log_info(f"Generated {len(all_embeddings)} embeddings")
                return all_embeddings
            except cohere.CohereAPIError as e:
                log_error(f"Cohere API error in batch: {str(e)}")
                raise ChatbotError(
                    detail="External service error during embedding generation. Please try again later.",
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE
                )
            except cohere.CohereConnectionError:
                log_error("Failed to connect to Cohere API in batch operation")
                raise ChatbotError(
                    detail="Failed to connect to the embedding service. Please try again later.",
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE
                )
        except ChatbotError:
            # Re-raise chatbot errors
            raise
        except Exception as e:
            log_error("Error generating embeddings batch", e)
            raise

    async def get_embedding_dimensions(self) -> int:
        """
        Get the dimension of the embeddings produced by this service
        """
        # This is a known value for Cohere's embed-multilingual-v2.0 model
        return 1536