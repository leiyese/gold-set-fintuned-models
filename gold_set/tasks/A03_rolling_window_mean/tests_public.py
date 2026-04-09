from solution import rolling_window_mean

assert rolling_window_mean([1, 2, 3, 4], 2) == [1.5, 2.5, 3.5]
assert rolling_window_mean([5, 5, 5], 3) == [5.0]
