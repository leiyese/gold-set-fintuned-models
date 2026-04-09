def rolling_window_mean(values, window):
    if window <= 0 or window > len(values):
        raise ValueError("invalid window")
    out = []
    running = sum(values[:window])
    out.append(running / window)
    for i in range(window, len(values)):
        running += values[i] - values[i - window]
        out.append(running / window)
    return out
