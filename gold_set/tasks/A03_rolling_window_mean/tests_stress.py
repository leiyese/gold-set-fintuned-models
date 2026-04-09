from solution import rolling_window_mean

values = [float(i) for i in range(1000)]
out = rolling_window_mean(values, 50)
assert len(out) == 951
assert abs(out[0] - 24.5) < 1e-9
assert abs(out[-1] - 974.5) < 1e-9
