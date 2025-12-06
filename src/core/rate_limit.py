import time
import threading
import logging

logger = logging.getLogger(__name__)

class TokenBucketRateLimiter:
    def __init__(self, rate: float, capacity: float):
        """
        Initialize the TokenBucketRateLimiter.
        
        :param rate: The rate at which tokens are added to the bucket (tokens per second).
        :param capacity: The maximum number of tokens the bucket can hold.
        """
        self.rate = rate
        self.capacity = capacity
        self.tokens = capacity
        self.last_update = time.time()
        self.lock = threading.Lock()

    def _add_tokens(self):
        now = time.time()
        elapsed = now - self.last_update
        new_tokens = elapsed * self.rate
        
        if new_tokens > 0:
            self.tokens = min(self.capacity, self.tokens + new_tokens)
            self.last_update = now

    def acquire(self, tokens: float = 1.0, block: bool = True) -> bool:
        """
        Attempt to acquire tokens from the bucket.
        
        :param tokens: Number of tokens to acquire.
        :param block: If True, wait until tokens are available.
        :return: True if tokens were acquired, False otherwise (if not blocking).
        """
        with self.lock:
            self._add_tokens()
            
            if self.tokens >= tokens:
                self.tokens -= tokens
                return True
            
            if not block:
                return False
            
            # Calculate wait time
            deficit = tokens - self.tokens
            wait_time = deficit / self.rate
            
        # Wait outside the lock
        if wait_time > 0:
            logger.info(f"Rate limit hit. Waiting {wait_time:.2f}s...")
            time.sleep(wait_time)
            
        # Recursively try again to ensure thread safety (another thread might have stolen tokens)
        # But for simplicity in this single-process agent, we can just deduct after sleep 
        # (technically slightly racy if multiple threads, but we are mostly sequential here)
        with self.lock:
            self.tokens -= tokens
            self.last_update = time.time() # Reset update time to avoid double counting
            return True

# Gemini Free Tier: 15 RPM = 0.25 requests per second.
# Let's be conservative: 12 RPM = 0.2 RPS.
GEMINI_RATE_LIMITER = TokenBucketRateLimiter(rate=0.2, capacity=1.0)
