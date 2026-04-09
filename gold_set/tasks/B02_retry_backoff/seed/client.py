import time

class TransientError(Exception):
    pass

class PermanentError(Exception):
    pass

def request_with_retry(send, attempts=3, base_delay=0.1, max_delay=1.0, sleep=time.sleep):
    delay = base_delay
    for i in range(attempts):
        try:
            return send()
        except Exception:
            if i == attempts - 1:
                raise
            sleep(delay)
            delay *= 2
