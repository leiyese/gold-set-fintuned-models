from allocator import allocate

workers = [f"w{i}" for i in range(5)]
shards = list(range(1000))
out = allocate(shards, workers)
total = sum(len(v) for v in out.values())
assert total == 1000
max_len = max(len(v) for v in out.values())
min_len = min(len(v) for v in out.values())
assert max_len - min_len <= 1
