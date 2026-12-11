def hashfunc(s: bytes, seed=86183) -> int:
    h = seed
    for b in s:
        h = (h*31+b) % (2**64)
    return h