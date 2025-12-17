"""
Qdrant vector store module for RAG Chatbot
Handles vector storage and retrieval using Qdrant Cloud
"""
import os
from typing import List, Optional
from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.models import Distance, VectorParams
from dotenv import load_dotenv

load_dotenv()

class QdrantManager:
    def __init__(self):
        self.client = QdrantClient(
            url=os.getenv("QDRANT_URL", ""),
            api_key=os.getenv("QDRANT_API_KEY", ""),
            prefer_grpc=True
        )
        self.collection_name = "book_content_chunks"
        self.vector_size = 1536  # Assuming Cohere embeddings which are 1536-dimensional
        
    def create_collection(self):
        """Create the collection for storing book content embeddings"""
        try:
            # Check if collection already exists
            collections = self.client.get_collections()
            collection_names = [c.name for c in collections.collections]
            
            if self.collection_name not in collection_names:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=self.vector_size,
                        distance=Distance.COSINE
                    )
                )
                print(f"Created Qdrant collection: {self.collection_name}")
            else:
                print(f"Qdrant collection {self.collection_name} already exists")
        except Exception as e:
            print(f"Error creating Qdrant collection: {e}")
            raise
    
    def store_embeddings(self, content_id: str, embedding: List[float], payload: dict):
        """Store a single embedding in the Qdrant collection"""
        try:
            self.client.upsert(
                collection_name=self.collection_name,
                points=[
                    models.PointStruct(
                        id=content_id,
                        vector=embedding,
                        payload=payload
                    )
                ]
            )
        except Exception as e:
            print(f"Error storing embedding: {e}")
            raise
    
    def search_similar(self, query_embedding: List[float], limit: int = 5) -> List[dict]:
        """Search for similar content based on embedding"""
        try:
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=limit
            )
            
            # Return the payload of the matched results
            return [{
                'id': result.id,
                'score': result.score,
                'payload': result.payload
            } for result in results]
        except Exception as e:
            print(f"Error searching in Qdrant: {e}")
            raise
    
    def delete_content(self, content_id: str):
        """Delete a specific content chunk from the collection"""
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=models.PointIdsList(
                    points=[content_id]
                )
            )
        except Exception as e:
            print(f"Error deleting content from Qdrant: {e}")
            raise