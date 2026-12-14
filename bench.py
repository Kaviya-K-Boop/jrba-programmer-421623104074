import random
import time
from algorithms import binary_search


def run_benchmark():
    sizes = [1_000, 10_000, 100_000, 1_000_000]
    random.seed(42)
    print(f"{'n':>10} | {'x in list (s)':>15} | {'binary_search (s)':>18} | {'x in set (s)':>15}")
    print("-" * 66)

    for n in sizes:
        sorted_list = list(range(0, n * 2, 2))
        lookup_set = set(sorted_list)
        queries = [random.randint(0, n * 2) for _ in range(500)]

        # 1. Linear scan: x in list
        t0 = time.perf_counter()
        for q in queries:
            _ = q in sorted_list
        t_list = time.perf_counter() - t0

        # 2. Binary search
        t0 = time.perf_counter()
        for q in queries:
            _ = binary_search(sorted_list, q)
        t_bin = time.perf_counter() - t0

        # 3. Hash lookup: x in set
        t0 = time.perf_counter()
        for q in queries:
            _ = q in lookup_set
        t_set = time.perf_counter() - t0

        print(f"{n:>10,} | {t_list:>15.6f} | {t_bin:>18.6f} | {t_set:>15.6f}")


if __name__ == "__main__":
    run_benchmark()