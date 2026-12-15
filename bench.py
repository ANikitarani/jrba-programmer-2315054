"""Benchmark list membership, binary search and set membership."""

import random
import time

from algorithms import binary_search


SIZES = (1_000, 10_000, 100_000, 1_000_000)
LOOKUPS = 500


# AI-assisted (Codex), checked by me
def main():
    """Run 500 random lookups at each required list size."""
    random_source = random.Random(0)
    print("n, x in list, binary_search, x in set")
    for size in SIZES:
        values = list(range(size))
        value_set = set(values)
        targets = [random_source.randrange(size) for _ in range(LOOKUPS)]

        start = time.perf_counter()
        for target in targets:
            target in values
        list_time = time.perf_counter() - start

        start = time.perf_counter()
        for target in targets:
            binary_search(values, target)
        binary_time = time.perf_counter() - start

        start = time.perf_counter()
        for target in targets:
            target in value_set
        set_time = time.perf_counter() - start

        print(f"{size}, {list_time:.6f}, {binary_time:.6f}, {set_time:.6f}")


if __name__ == "__main__":
    main()
