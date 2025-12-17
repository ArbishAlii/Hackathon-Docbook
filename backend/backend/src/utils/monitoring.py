"""
Performance monitoring and response time tracking for RAG Chatbot
"""
import time
import functools
from typing import Callable, Any
from ..utils.logging import log_info


class PerformanceMonitor:
    """
    Utility class for monitoring performance and response times
    """
    def __init__(self):
        self.metrics = {}
    
    def track_response_time(self, name: str):
        """
        Decorator to track response time for functions
        """
        def decorator(func: Callable) -> Callable:
            @functools.wraps(func)
            async def wrapper(*args, **kwargs) -> Any:
                start_time = time.time()
                try:
                    result = await func(*args, **kwargs)
                    return result
                finally:
                    response_time = (time.time() - start_time) * 1000  # Convert to milliseconds
                    log_info(f"Performance metric: {name} took {response_time:.2f}ms")
                    
                    # Store metrics for potential aggregation
                    if name not in self.metrics:
                        self.metrics[name] = []
                    self.metrics[name].append(response_time)
            
            return wrapper
        return decorator
    
    def get_average_response_time(self, name: str) -> float:
        """
        Get the average response time for a specific function
        """
        if name in self.metrics and self.metrics[name]:
            return sum(self.metrics[name]) / len(self.metrics[name])
        return 0.0
    
    def get_p95_response_time(self, name: str) -> float:
        """
        Get the 95th percentile response time for a specific function
        """
        if name in self.metrics and self.metrics[name]:
            sorted_times = sorted(self.metrics[name])
            index = int(0.95 * len(sorted_times))
            return sorted_times[min(index, len(sorted_times) - 1)]
        return 0.0


# Global performance monitor instance
performance_monitor = PerformanceMonitor()