class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.store = {}

    def get(self, key):
        return self.store.get(key)

    def put(self, key, value):
        self.store[key] = value
