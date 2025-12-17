"""
Retry mechanisms for external service calls in RAG Chatbot
"""
import asyncio
import random
from typing import Callable, Type, Tuple, Any
from functools import wraps
from ..utils.logging import log_info, log_warning, log_error


def retry_async(
    max_retries: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    exceptions: Tuple[Type[Exception], ...] = (Exception,)
):
    """
    Decorator to retry async functions with exponential backoff
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            retries = 0
            current_delay = delay
            
            while retries < max_retries:
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    retries += 1
                    if retries >= max_retries:
                        log_error(f"Function {func.__name__} failed after {max_retries} retries: {str(e)}")
                        raise e
                    
                    log_warning(f"Function {func.__name__} failed (attempt {retries}), retrying in {current_delay}s: {str(e)}")
                    await asyncio.sleep(current_delay)
                    # Exponential backoff with jitter
                    current_delay = current_delay * backoff + random.uniform(0, 1)
            
        return wrapper
    return decorator


class RetryHandler:
    """
    Utility class for handling retries of external service calls
    """
    @staticmethod
    @retry_async(
        max_retries=3,
        delay=1.0,
        backoff=2.0,
        exceptions=(ConnectionError, TimeoutError, Exception)
    )
    async def call_external_api_with_retry(api_call_func, *args, **kwargs):
        """
        Call an external API with retry logic
        """
        log_info(f"Calling external API: {api_call_func.__name__}")
        result = await api_call_func(*args, **kwargs)
        log_info(f"Successfully called external API: {api_call_func.__name__}")
        return result
    
    @staticmethod
    async def retry_with_cool_down(
        operation: Callable,
        max_retries: int = 3,
        base_delay: float = 1.0,
        backoff_multiplier: float = 2.0,
        exceptions: Tuple[Type[Exception], ...] = (Exception,)
    ):
        """
        Execute an operation with increasing delays between retries
        """
        last_exception = None
        
        for attempt in range(max_retries):
            try:
                return await operation()
            except exceptions as e:
                last_exception = e
                if attempt < max_retries - 1:  # Don't wait after the last attempt
                    wait_time = base_delay * (backoff_multiplier ** attempt)
                    log_warning(f"Attempt {attempt + 1} failed: {str(e)}, retrying in {wait_time:.2f}s")
                    await asyncio.sleep(wait_time)
                else:
                    log_error(f"All {max_retries} attempts failed: {str(e)}")
        
        # If we've exhausted all retries, raise the last exception
        raise last_exception