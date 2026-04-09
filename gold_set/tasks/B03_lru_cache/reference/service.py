from cache import LRUCache

_cache = LRUCache(capacity=2)

def fetch(key, loader):
    value = _cache.get(key)
    if value is not None:
        return value
    value = loader(key)
    _cache.put(key, value)
    return value
