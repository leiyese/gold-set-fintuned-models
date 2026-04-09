from client import request_with_retry, TransientError

sleeps = []
state = {"n": 0}
def send():
    state["n"] += 1
    if state["n"] < 8:
        raise TransientError("flaky")
    return 42
assert request_with_retry(send, attempts=8, base_delay=0.01, max_delay=0.02, sleep=sleeps.append) == 42
assert max(sleeps) <= 0.02
