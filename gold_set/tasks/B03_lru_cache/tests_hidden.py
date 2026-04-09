from cache import LRUCache

c = LRUCache(2)
c.put("x", 1)
c.put("y", 2)
assert c.get("x") == 1  # refresh x
c.put("z", 3)          # should evict y
assert c.get("y") is None
assert c.get("x") == 1
assert c.get("z") == 3

c.put("x", 9)          # update existing and refresh recency
c.put("q", 4)          # should evict z
assert c.get("z") is None
assert c.get("x") == 9
