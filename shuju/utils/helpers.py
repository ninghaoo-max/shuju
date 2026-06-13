import time
import functools


def retry(max_tries=3, delay=1, backoff=2):
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            last_exc = None
            for attempt in range(1, max_tries + 1):
                try:
                    return fn(*args, **kwargs)
                except Exception as e:
                    last_exc = e
                    if attempt < max_tries:
                        wait = delay * (backoff ** (attempt - 1))
                        time.sleep(wait)
            raise last_exc
        return wrapper
    return decorator
