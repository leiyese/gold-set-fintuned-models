from allocator import allocate

out = allocate([3, 1, 2], ["w2", "w1"])
assert out == {"w2": [2], "w1": [1, 3]} or out == {"w1": [1, 3], "w2": [2]}
