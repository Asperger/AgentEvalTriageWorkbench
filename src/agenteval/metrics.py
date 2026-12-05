import math
from collections.abc import Iterable


def percentile(values: Iterable[float], percentile_rank: float = 95.0) -> float:
    """Return the nearest-rank percentile for a non-empty collection of samples."""
    samples = sorted(values)
    if not samples:
        raise ValueError("percentile requires at least one sample")
    if not 0 <= percentile_rank <= 100:
        raise ValueError("percentile rank must be between 0 and 100")
    index = max(0, math.ceil(percentile_rank / 100 * len(samples)) - 1)
    return samples[index]