from solution import merge_ranges

assert merge_ranges([]) == []
assert merge_ranges([(1, 3), (5, 8), (4, 4)]) == [(1, 8)]
assert merge_ranges([(10, 12), (1, 2), (3, 3), (8, 9)]) == [(1, 3), (8, 12)]

try:
    merge_ranges([(3, 1)])
    raise AssertionError("Expected ValueError")
except ValueError:
    pass
