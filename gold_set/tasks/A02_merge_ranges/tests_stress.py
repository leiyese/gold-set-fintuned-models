from solution import merge_ranges

data = [(i, i) for i in range(100)]
merged = merge_ranges(data)
assert merged == [(0, 99)]
