from client import request_with_retry, TransientError

sleeps = []
state = {"n": 0}
def send():
    state["n"] += 1
    raise TransientError("again")
try:
    request_with_retry(send, attempts=4, base_delay=0.5, max_delay=0.6, sleep=sleeps.append)
    raise AssertionError("Expected TransientError")
except TransientError:
    pass
assert sleeps == [0.5, 0.6, 0.6]

try:
    request_with_retry(lambda: "x", attempts=0)
    raise AssertionError("Expected ValueError")
except ValueError:
    pass
