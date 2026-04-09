def merge_ranges(ranges):
    if not ranges:
        return []
    normalized = []
    for start, end in ranges:
        if start > end:
            raise ValueError("invalid range")
        normalized.append((start, end))
    normalized.sort()
    out = [normalized[0]]
    for start, end in normalized[1:]:
        cur_start, cur_end = out[-1]
        if start <= cur_end + 1:
            out[-1] = (cur_start, max(cur_end, end))
        else:
            out.append((start, end))
    return out
