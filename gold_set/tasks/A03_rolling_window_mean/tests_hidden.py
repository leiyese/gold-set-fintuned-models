from solution import rolling_window_mean

result = rolling_window_mean([1.0, 2.0, 10.0, 2.0], 3)
assert result == [13.0 / 3.0, 14.0 / 3.0]

for bad in [0, -1, 5]:
    try:
        rolling_window_mean([1, 2, 3], bad)
        raise AssertionError("Expected ValueError")
    except ValueError:
        pass
