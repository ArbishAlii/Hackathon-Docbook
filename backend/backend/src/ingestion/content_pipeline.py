"""
Content ingestion pipeline for RAG Chatbot
Handles processing and ingestion of book content into the vector store
"""
import os
import asyncio
from typing import List, Dict, Any
from pathlib import Path
import markdown
from bs4 import BeautifulSoup
import re
from ..models.book_content_chunk import BookContentChunk
from ..vector_store.qdrant_manager import QdrantManager
from ..services.embeddings import EmbeddingService
from ..utils.logging import log_info, log_error


class ContentIngestionPipeline:
    def __init__(self):
        self.qdrant_manager = QdrantManager()
        self.embedding_service = EmbeddingService()
        self.qdrant_manager.create_collection()
    
    def extract_text_from_markdown(self, md_content: str) -> List[Dict[str, str]]:
        """
        Extract text from markdown content, preserving structure
        Returns list of chunks with metadata
        """
        # Convert markdown to HTML
        html_content = markdown.markdown(md_content)
        
        # Parse HTML
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Extract sections based on headers
        sections = []
        current_section = {"title": "", "content": "", "url": ""}
        
        for element in soup.descendants:
            if element.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                # Save previous section if it has content
                if current_section["content"].strip():
                    sections.append(current_section.copy())
                
                # Start new section
                current_section["title"] = element.get_text().strip()
                current_section["content"] = ""
            elif element.name == 'p':
                current_section["content"] += element.get_text().strip() + " "
        
        # Add the last section
        if current_section["content"].strip():
            sections.append(current_section)
        
        return sections
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 100) -> List[str]:
        """
        Split text into overlapping chunks
        """
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # If this isn't the last chunk, try to break at sentence boundary
            if end < len(text):
                # Look for sentence endings near the end
                search_start = end - 100  # Look back up to 100 chars
                if search_start < start:
                    search_start = start
                
                sentence_end = -1
                for i in range(end, search_start - 1, -1):
                    if text[i] in '.!?':
                        sentence_end = i + 1
                        break
                
                # If no sentence boundary found, break at word boundary
                if sentence_end == -1:
                    for i in range(end, search_start - 1, -1):
                        if text[i] in ' \t\n':
                            sentence_end = i
                            break
                
                # If still no good break point, force break at chunk_size
                if sentence_end == -1:
                    sentence_end = end
            
            chunks.append(text[start:sentence_end].strip())
            start = sentence_end - overlap if sentence_end - overlap > start else sentence_end
            
            # Avoid infinite loop if we can't make progress
            if start == sentence_end:
                break
        
        return [chunk for chunk in chunks if chunk.strip()]
    
    async def process_book_content(self, source_path: str, source_url: str = ""):
        """
        Process book content from a source path and ingest into vector store
        """
        try:
            log_info(f"Starting to process book content from: {source_path}")
            
            # Get all markdown files in the source path
            md_files = list(Path(source_path).rglob("*.md"))
            
            for md_file in md_files:
                log_info(f"Processing file: {md_file}")
                
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Extract sections from markdown
                sections = self.extract_text_from_markdown(content)
                
                for i, section in enumerate(sections):
                    # Break the section content into chunks
                    text_chunks = self.chunk_text(section["content"])
                    
                    for j, chunk_text in enumerate(text_chunks):
                        if not chunk_text.strip():
                            continue
                        
                        # Generate embedding for the chunk
                        embedding = await self.embedding_service.generate_embedding(chunk_text)
                        
                        # Create content chunk
                        content_chunk = BookContentChunk(
                            chapter=section["title"] or f"Chapter_{i}",
                            section=f"{section['title']}_part_{j}" if section["title"] else f"Section_{j}",
                            text_content=chunk_text,
                            source_url=f"{source_url}/{md_file.name}" if source_url else str(md_file),
                            embedding_vector=embedding,
                            metadata={
                                "file_path": str(md_file),
                                "section_index": i,
                                "chunk_index": j,
                                "original_length": len(chunk_text)
                            }
                        )
                        
                        # Store in Qdrant
                        self.qdrant_manager.store_embeddings(
                            content_id=str(content_chunk.id),
                            embedding=content_chunk.embedding_vector,
                            payload={
                                "chapter": content_chunk.chapter,
                                "section": content_chunk.section,
                                "text_content": content_chunk.text_content,
                                "source_url": content_chunk.source_url,
                                "metadata": content_chunk.metadata
                            }
                        )
            
            log_info("Book content ingestion completed successfully")
        except Exception as e:
            log_error("Error during book content ingestion", e)
            raise
    
    async def add_content_from_text(self, text: str, chapter: str = "Unknown", 
                                   section: str = "Unknown", source_url: str = ""):
        """
        Add content directly from text string
        """
        try:
            log_info(f"Adding content to chapter: {chapter}, section: {section}")
            
            # Chunk the text
            text_chunks = self.chunk_text(text)
            
            for i, chunk_text in enumerate(text_chunks):
                if not chunk_text.strip():
                    continue
                
                # Generate embedding for the chunk
                embedding = await self.embedding_service.generate_embedding(chunk_text)
                
                # Create content chunk
                content_chunk = BookContentChunk(
                    chapter=chapter,
                    section=f"{section}_part_{i}" if section != "Unknown" else f"Section_{i}",
                    text_content=chunk_text,
                    source_url=source_url,
                    embedding_vector=embedding,
                    metadata={
                        "section_index": i,
                        "original_length": len(chunk_text)
                    }
                )
                
                # Store in Qdrant
                self.qdrant_manager.store_embeddings(
                    content_id=str(content_chunk.id),
                    embedding=content_chunk.embedding_vector,
                    payload={
                        "chapter": content_chunk.chapter,
                        "section": content_chunk.section,
                        "text_content": content_chunk.text_content,
                        "source_url": content_chunk.source_url,
                        "metadata": content_chunk.metadata
                    }
                )
            
            log_info(f"Added {len(text_chunks)} chunks to vector store")
        except Exception as e:
            log_error("Error adding content from text", e)
            raise