def splits(size, train, horizon, *, gap=0, step=None, expanding=True):
    """Yield pairs of half-open ranges, never slices of the actual data."""
    if step is None:
        step = horizon
    if not all(type(v) is int for v in (size, train, horizon, gap, step)):
        raise TypeError("integer row counts required")
    if min(size, gap) < 0 or min(train, horizon, step) < 1:
        raise ValueError("invalid fold length")
    for first in range(train + gap, size - horizon + 1, step):
        stop = first - gap
        yield (
            range(0 if expanding else stop - train, stop),
            range(first, first + horizon),
        )


def origins(times, **config):
    """Pair validation timestamps with training cutoffs for visual inspection."""
    if any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("times must increase")
    for left, right in splits(len(times), **config):
        yield times[left[-1]], times[right.start], times[right[-1]]
