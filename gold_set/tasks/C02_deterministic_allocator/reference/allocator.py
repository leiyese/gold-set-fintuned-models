def allocate(shards, workers):
    buckets = {w: [] for w in workers}
    load = {w: 0 for w in workers}
    for shard in sorted(shards):
        target = sorted(workers, key=lambda w: (load[w], w))[0]
        buckets[target].append(shard)
        load[target] += 1
    for worker in buckets:
        buckets[worker].sort()
    return buckets
