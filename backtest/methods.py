from statistics import mean


def persistence(values, steps, period):
    return [values[-1]] * steps


def seasonal(values, steps, period):
    if len(values) < period:
        raise ValueError("one full season required")
    return [values[i % period - period] for i in range(steps)]


def damped(values, steps, period, damping=0.9):
    """Continue the last season with a damped change in the seasonal mean."""
    if len(values) < period * 2:
        raise ValueError("two full seasons required")
    slope = (mean(values[-period:]) - mean(values[-2 * period : -period])) / period
    return [
        max(0, y + slope * (1 - damping ** (i + 1)) / (1 - damping))
        for i, y in enumerate(seasonal(values, steps, period))
    ]


def intermittent(values, steps, period, alpha=0.15):
    """Croston's separate magnitude and waiting-time estimates with SBA correction."""
    size = interval = None
    last = -1
    for i, y in enumerate(values):
        if y <= 0:
            continue
        if last < 0:
            size, interval = y, i + 1
        else:
            size += alpha * (y - size)
            interval += alpha * (i - last - interval)
        last = i
    rate = (1 - alpha / 2) * size / interval if last >= 0 else 0
    return [rate] * steps


METHODS = {
    "last": persistence,
    "seasonal": seasonal,
    "damped": damped,
    "sba": intermittent,
}
