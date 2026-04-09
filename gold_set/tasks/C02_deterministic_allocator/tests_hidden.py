from allocator import allocate

workers = ["b", "a"]
shards = [2, 2, 1, 3]
out1 = allocate(shards, workers)
out2 = allocate(shards, workers)
assert out1 == out2
assigned = sorted(out1["a"] + out1["b"])
assert assigned == [1, 2, 2, 3]  # duplicates preserved
