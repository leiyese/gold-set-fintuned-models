from cache import LRUCache

c = LRUCache(3)
for i in range(100):
    c.put(i, i)
# only last 3 should survive in some order but retrievable
assert c.get(99) == 99
assert c.get(98) == 98
assert c.get(97) == 97
