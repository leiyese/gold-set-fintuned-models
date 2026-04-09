def allocate(shards, workers):
    buckets = {w: [] for w in workers}
    load = {w: 0 for w in workers}
    for shard in set(shards):  # BUG: deduplicates and randomizes
        target = min(load, key=load.get)  # BUG: unstable tie-break
        buckets[target].append(shard)
        load[target] += 1
    return buckets
