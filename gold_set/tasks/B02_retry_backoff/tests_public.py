from client import request_with_retry, TransientError, PermanentError

sleeps = []
state = {"n": 0}
def send():
    state["n"] += 1
    if state["n"] == 1:
        raise TransientError("temp")
    return "ok"
assert request_with_retry(send, attempts=3, base_delay=0.1, sleep=sleeps.append) == "ok"
assert sleeps == [0.1]

def bad():
    raise PermanentError("perm")
try:
    request_with_retry(bad, attempts=3, sleep=sleeps.append)
    raise AssertionError("Expected PermanentError")
except PermanentError:
    pass
