"""
Response generation service for RAG Chatbot
Generates answers based on context using OpenAI
"""
import openai
import asyncio
from typing import List
from ..models.retrieved_context import RetrievedContext
from ..config.settings import settings
from ..utils.logging import log_info, log_error, ChatbotError
from fastapi import status


class ResponseService:
    def __init__(self):
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")

        openai.api_key = settings.openai_api_key
        self.model = "gpt-3.5-turbo"  # Can be configured as needed

    async def generate_response(self,
                               question: str,
                               context: RetrievedContext,
                               session_id: str = None) -> str:
        """
        Generate a response based on the question and provided context
        """
        try:
            log_info(f"Generating response for question: {question[:50]}...")

            # Build the context string from retrieved chunks
            context_str = ""
            for i, chunk in enumerate(context.retrieved_chunks):
                context_str += f"Source {i+1} ({chunk.chapter} - {chunk.section}):\n"
                context_str += f"{chunk.text_content}\n\n"

            # Create the system message with instructions to follow the constitution
            system_message = f"""
You are an AI assistant that answers questions based only on the provided book content.
You must follow these rules strictly:
1. Only use information from the provided context to answer questions
2. If the context doesn't contain the information needed to answer, respond with: "This information is not available in the book."
3. Always cite the source of your information by referencing the chapter and section when providing answers
4. Do not make up, infer, or speculate information beyond what is in the provided context
5. Keep your answers concise and aligned with the book content

Here is the book content to use for answering questions:
{context_str}
"""

            # Create the user message with the question
            user_message = question

            # Call the OpenAI API with error handling
            try:
                response = openai.ChatCompletion.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_message},
                        {"role": "user", "content": user_message}
                    ],
                    max_tokens=settings.max_response_length,
                    temperature=0.3,  # Lower temperature for more consistent, fact-based responses
                )

                # Extract the generated text
                generated_text = response.choices[0].message['content'].strip()

                log_info(f"Generated response of length {len(generated_text)}")
                return generated_text
            except openai.error.RateLimitError:
                log_error("OpenAI API rate limit exceeded")
                raise ChatbotError(
                    detail="Service temporarily unavailable due to API rate limits. Please try again later.",
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS
                )
            except openai.error.AuthenticationError:
                log_error("OpenAI API authentication failed")
                raise ChatbotError(
                    detail="Service temporarily unavailable due to authentication issues.",
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE
                )
            except openai.error.APIConnectionError:
                log_error("Failed to connect to OpenAI API")
                raise ChatbotError(
                    detail="Failed to connect to the external service. Please try again later.",
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE
                )
            except openai.error.Timeout:
                log_error("OpenAI API request timed out")
                raise ChatbotError(
                    detail="Request to external service timed out. Please try again later.",
                    status_code=status.HTTP_408_REQUEST_TIMEOUT
                )
            except openai.error.APIError as e:
                log_error(f"OpenAI API error: {str(e)}")
                raise ChatbotError(
                    detail="External service error. Please try again later.",
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE
                )

        except ChatbotError:
            # Re-raise chatbot errors
            raise
        except Exception as e:
            log_error("Unexpected error generating response", e)
            raise

    async def validate_response_accuracy(self, question: str, response: str, context: RetrievedContext) -> bool:
        """
        Validate that the response is grounded in the provided context
        This is a simplified implementation - in production, you might use more sophisticated validation
        """
        try:
            # A basic check: see if key phrases from the context appear in the response
            # This is a simple heuristic and not a complete validation
            response_lower = response.lower()

            # Check if any significant terms from the context appear in the response
            for chunk in context.retrieved_chunks:
                # Check if at least some content from the context appears in the response
                chunk_preview = chunk.text_content[:100].lower()  # First 100 chars of chunk
                if len([word for word in chunk_preview.split() if word in response_lower]) > 2:
                    # Found some matching terms, assume it's grounded
                    return True

            # Additional check: if response contains the "not available" message, it's valid
            if "not available in the book" in response.lower():
                return True

            return False
        except Exception as e:
            log_error("Error validating response accuracy", e)
            # In case of error, return True to not block the response
            return True