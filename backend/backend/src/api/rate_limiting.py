"""
Rate limiting and throttling mechanisms for RAG Chatbot
"""
from fastapi import Request, HTTPException, status
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict
import time
import threading


class RateLimiter:
    def __init__(self, requests: int = 10, window: int = 60):
        """
        Initialize rate limiter
        :param requests: Number of requests allowed
        :param window: Time window in seconds
        """
        self.requests = requests
        self.window = window
        self.requests_log: Dict[str, list] = defaultdict(list)
        self.lock = threading.Lock()
    
    def is_allowed(self, identifier: str) -> bool:
        """
        Check if a request from the given identifier is allowed
        :param identifier: Unique identifier for the requester (IP, user ID, etc.)
        :return: True if allowed, False otherwise
        """
        with self.lock:
            now = time.time()
            # Remove old requests outside the window
            self.requests_log[identifier] = [
                req_time for req_time in self.requests_log[identifier]
                if now - req_time < self.window
            ]
            
            # Check if we're under the limit
            if len(self.requests_log[identifier]) < self.requests:
                # Add the current request
                self.requests_log[identifier].append(now)
                return True
            
            return False


# Create a global rate limiter instance
default_rate_limiter = RateLimiter(requests=30, window=60)  # 30 requests per minute


def rate_limit_check(identifier: str, rate_limiter: RateLimiter = default_rate_limiter):
    """
    Check if a request is allowed based on rate limiting
    :param identifier: Unique identifier for the requester
    :param rate_limiter: Rate limiter instance to use
    :return: True if allowed, raises HTTPException if not
    """
    if not rate_limiter.is_allowed(identifier):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Please try again later."
        )
    
    return True