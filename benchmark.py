"""
benchmark.py - SentinelPy HashTable performance benchmark.

1. Load factor impact: lookup time and probe count at alpha = 0.25, 0.50, 0.75, 0.90.
   Shows how linear probing clusters make searches slower as the table fills up.
2. Custom HashTable vs Python's built-in dict: average lookup time for a batch of
   IP address searches at several table sizes.

All times are measured with time.perf_counter().
"""
import random
import time

from hash_table import HashTable

LOAD_FACTORS = [0.25, 0.50, 0.75, 0.90]
FIXED_CAPACITY = 2 ** 15        # 32,768 slots for the load factor test
SIZES = [1_000, 10_000, 100_000]
NUM_LOOKUPS = 10_000
REPEATS = 5                     # time each batch several times and keep the fastest


class FixedHashTable(HashTable):
    """HashTable with resizing turned off, so we can fill it to any load factor.
    (The real HashTable resizes at 0.75, so it could never reach 0.90.)"""
    def _resize(self, new_capacity):
        pass


def make_ips(n, prefix="10"):
    """Generate n unique fake IPv4 addresses."""
    return [f"{prefix}.{i // 65536 % 256}.{i // 256 % 256}.{i % 256}" for i in range(n)]


def make_queries(blacklist):
    """Half the queries are blacklisted IPs (hits), half are clean IPs (misses)."""
    hits = random.choices(blacklist, k=NUM_LOOKUPS // 2)
    misses = make_ips(NUM_LOOKUPS // 2, prefix="192")
    return hits, misses


def us_per_lookup(lookup, queries):
    """Average microseconds per lookup, best of REPEATS runs."""
    best = float("inf")
    for _ in range(REPEATS):
        start = time.perf_counter()
        for ip in queries:
            lookup(ip)
        best = min(best, time.perf_counter() - start)
    return best / len(queries) * 1_000_000


def avg_probes(table, queries):
    """Average number of slots checked per lookup (follows the same path as get())."""
    total = 0
    for key in queries:
        index = table._hash(key)
        probes = 1
        while table.table[index] is not None and table.table[index][0] != key:
            index = (index + 1) % table.capacity
            probes += 1
        total += probes
    return total / len(queries)


def benchmark_load_factor():
    print(f"1) Load factor impact (linear probing, {FIXED_CAPACITY:,} slots, no resizing)")
    print("   Lookup times in microseconds per lookup; dict holds the same items for comparison.\n")
    print(f"   {'':>5}   {'':>6}   {'---- HashTable ----':^19}   {'------ dict ------':^19}   "
          f"{'-- HashTable probes --':^24}")
    print(f"   {'alpha':>5} | {'Items':>6} | {'Hit':>8} | {'Miss':>8} | {'Hit':>8} | {'Miss':>8} | "
          f"{'Hit':>10} | {'Miss':>11}")
    print("   " + "-" * 86)

    for alpha in LOAD_FACTORS:
        n = int(alpha * FIXED_CAPACITY)
        blacklist = make_ips(n)
        table = FixedHashTable(initial_capacity=FIXED_CAPACITY)
        builtin = {}
        for ip in blacklist:
            table.insert(ip, "BLOCKED")
            builtin[ip] = "BLOCKED"

        hits, misses = make_queries(blacklist)
        table_hit = us_per_lookup(table.get, hits)
        table_miss = us_per_lookup(table.get, misses)
        dict_hit = us_per_lookup(builtin.get, hits)
        dict_miss = us_per_lookup(builtin.get, misses)

        print(f"   {table.load_factor():>5.2f} | {n:>6,} | {table_hit:>8.3f} | {table_miss:>8.3f} | "
              f"{dict_hit:>8.3f} | {dict_miss:>8.3f} | "
              f"{avg_probes(table, hits):>10.2f} | {avg_probes(table, misses):>11.2f}")

    print("\n   Theory for linear probing (Knuth):")
    print("     hit  probes ~ 1/2 * (1 + 1/(1 - alpha))")
    print("     miss probes ~ 1/2 * (1 + 1/(1 - alpha)^2)")
    for alpha in LOAD_FACTORS:
        hit = 0.5 * (1 + 1 / (1 - alpha))
        miss = 0.5 * (1 + 1 / (1 - alpha) ** 2)
        print(f"     alpha = {alpha:.2f}:  hit ~ {hit:5.2f},  miss ~ {miss:6.2f}")


def benchmark_vs_dict():
    print(f"\n2) Custom HashTable vs Python dict ({NUM_LOOKUPS:,} lookups: half hits, half misses)")
    print("   Lookup times in microseconds per lookup (HashTable resizes normally at 0.75).\n")
    print(f"   {'':>10}   {'---- HashTable ----':^19}   {'------ dict ------':^19}")
    print(f"   {'Table size':>10} | {'Hit':>8} | {'Miss':>8} | {'Hit':>8} | {'Miss':>8} | "
          f"{'HT avg':>8} | {'dict avg':>8} | {'dict faster by':>14}")
    print("   " + "-" * 92)

    for n in SIZES:
        blacklist = make_ips(n)

        table = HashTable()
        builtin = {}
        for ip in blacklist:
            table.insert(ip, "BLOCKED")
            builtin[ip] = "BLOCKED"

        hits, misses = make_queries(blacklist)
        table_hit = us_per_lookup(table.get, hits)
        table_miss = us_per_lookup(table.get, misses)
        dict_hit = us_per_lookup(builtin.get, hits)
        dict_miss = us_per_lookup(builtin.get, misses)
        table_avg = (table_hit + table_miss) / 2
        dict_avg = (dict_hit + dict_miss) / 2

        print(f"   {n:>10,} | {table_hit:>8.3f} | {table_miss:>8.3f} | {dict_hit:>8.3f} | "
              f"{dict_miss:>8.3f} | {table_avg:>8.3f} | {dict_avg:>8.3f} | "
              f"{table_avg / dict_avg:>13.1f}x")


if __name__ == "__main__":
    random.seed(42)   # same query data every run
    print("SentinelPy HashTable Benchmark\n")
    benchmark_load_factor()
    benchmark_vs_dict()
    print("\nNotes:")
    print(" - Probe counts rise sharply above alpha = 0.75 as clusters form, which is why")
    print("   HashTable resizes at 0.75.")
    print(" - Both HashTable and dict stay roughly constant per lookup as size grows (O(1)).")
    print("   dict is faster because it is written in C; the gap is a constant factor.")
